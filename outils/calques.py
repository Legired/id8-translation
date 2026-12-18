"""Layer finder: for every texture with Japanese, looks in all the game's textures for pieces that share its frame/background
at a consistent offset, and tells whether that piece is clean (no text) where the target has text.
  python outils/calques.py masques      text masks of the targets (manga-image-translator detector, CUDA)
  python outils/calques.py chercher     the search itself (CPU, hours; resumable)
Writes travail/images/masques/*.png and travail/images/calques.tsv (texture, family, source, dx, dy, tiles, covers text, text corr.).
dx,dy = position in the source of the target's (0,0). 'propre' = the source covers the target's text area and differs there:
a clean layer candidate, best when 'bords' (edges there vs ours) is low. Read it, then check by eye: this is a lead, not a proof."""
import sys, os, csv, hashlib, collections, time, argparse
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
R = 'H:/outils-trad/id8'; IMG = R + '/travail/images/'; MASQ = IMG + 'masques/'; SORTIE = IMG + 'calques.tsv'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from familles import cle
import numpy as np, cv2


def cibles():
    idx = {x['png']: x for x in csv.DictReader(open(IMG + 'index.tsv', encoding='utf-8'), delimiter='\t')}
    vus = {}
    for x in csv.DictReader(open(IMG + 'tri.tsv', encoding='utf-8'), delimiter='\t'):
        if x['japonais'] == 'oui':
            vus.setdefault(hashlib.md5(open(IMG + 'jp/' + x['png'], 'rb').read()).hexdigest(), x['png'])
    return [(p, idx[p]['texture']) for p in vus.values()]


def masques():
    import asyncio
    MIT = 'H:/outils-trad/manga-image-translator'; sys.path.insert(0, MIT); os.chdir(MIT)
    from PIL import Image
    from manga_translator.detection import dispatch as detecter, prepare as prep_det
    from manga_translator.config import Detector

    async def run():
        await prep_det(Detector.default)
        for p, t in cibles():
            d = MASQ + p
            if os.path.exists(d): continue
            im = Image.open(IMG + 'jp/' + p).convert('RGBA'); w, h = im.size
            s = max(1, 1024 // max(w, h)) if max(w, h) < 512 else 1
            if s > 1: im = im.resize((w * s, h * s), Image.LANCZOS)
            f = Image.new('RGBA', im.size, (40, 40, 40, 255)); f.alpha_composite(im)
            boites, _, _ = await detecter(Detector.default, np.array(f.convert('RGB')), 1024, 0.5, 0.7, 2.3, False, False, False, False, 'cuda')
            m = np.zeros((h, w), np.uint8)
            for b in boites or []:
                pts = (np.array(b.pts, np.float32) / s).astype(np.int32)
                cv2.fillPoly(m, [pts], 255)
            m = cv2.dilate(m, np.ones((9, 9), np.uint8))
            os.makedirs(os.path.dirname(d), exist_ok=True); cv2.imwrite(d, m)
        print('masques faits', flush=True)
    asyncio.run(run())


def charge_toutes():
    out, vus = [], set()
    for x in csv.DictReader(open(IMG + 'index.tsv', encoding='utf-8'), delimiter='\t'):
        p = IMG + 'jp/' + x['png']
        if not os.path.exists(p): continue
        h = hashlib.md5(open(p, 'rb').read()).hexdigest()
        if h in vus: continue
        vus.add(h)
        a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if a is None or a.ndim < 3: continue
        g = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2GRAY)
        if a.shape[2] == 4: g = (g.astype(np.float32) * (a[..., 3] / 255.0)).astype(np.uint8)   # on black, as the game shows it
        out.append((x['png'], h, g))
    return out


def tuiles(g, m, n=6):
    """Up to n textured tiles with no text, spread over a 3x2 grid."""
    H, W = g.shape; T = int(max(24, min(64, W // 4, H // 3)))
    if W < T or H < T: return T, []
    best = {}
    for y in range(0, H - T + 1, T // 2):
        for x in range(0, W - T + 1, T // 2):
            if m[y:y + T, x:x + T].mean() > 5: continue
            s = g[y:y + T, x:x + T].std()
            if s < 10: continue
            k = (min(2, x * 3 // W), min(1, y * 2 // H))
            if s > best.get(k, (0,))[0]: best[k] = (s, x, y)
    return T, [(x, y) for _, x, y in sorted(best.values(), reverse=True)[:n]]


def chercher():
    t0 = time.time(); toutes = charge_toutes(); print(len(toutes), 'textures en memoire', flush=True)
    faits = set()
    if os.path.exists(SORTIE): faits = {l['texture'] for l in csv.DictReader(open(SORTIE, encoding='utf-8'), delimiter='\t')}
    o = open(SORTIE, 'a', encoding='utf-8', newline='\n')
    if not faits: o.write('texture\tfamille\tsource\tdx\tdy\ttuiles\tcouvre_texte\tcorr_texte\tbords\n')
    cs = cibles(); n = 0
    for p, t in cs:
        if t in faits: continue
        a = cv2.imread(IMG + 'jp/' + p, cv2.IMREAD_UNCHANGED); g = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2GRAY)
        if a.shape[2] == 4: g = (g.astype(np.float32) * (a[..., 3] / 255.0)).astype(np.uint8)
        m = cv2.imread(MASQ + p, 0) if os.path.exists(MASQ + p) else np.zeros_like(g)
        hs = hashlib.md5(open(IMG + 'jp/' + p, 'rb').read()).hexdigest()
        T, tl = tuiles(g, m)
        votes = collections.Counter()

        def un(src):
            nom, h, s = src; r = []
            if h == hs: return r
            for x, y in tl:
                if s.shape[0] < T or s.shape[1] < T: break
                c = cv2.matchTemplate(s, g[y:y + T, x:x + T], cv2.TM_CCOEFF_NORMED)
                _, mx, _, loc = cv2.minMaxLoc(c)
                if mx > 0.92: r.append((nom, loc[0] - x, loc[1] - y))
            return r
        with ThreadPoolExecutor(10) as ex:
            for r in ex.map(un, toutes):
                for k in r: votes[k] += 1
        lignes = []
        ys, xs = np.nonzero(m)
        for (nom, dx, dy), v in votes.most_common(8):
            if v < 2 and len(tl) > 1: continue
            s = next(q for q in toutes if q[0] == nom)[2]; cov, corr, bd = 'non', '', ''
            if len(xs):
                x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
                if dx + x0 >= 0 and dy + y0 >= 0 and dx + x1 <= s.shape[1] and dy + y1 <= s.shape[0]:
                    a_ = g[y0:y1, x0:x1].astype(np.float32); b_ = s[dy + y0:dy + y1, dx + x0:dx + x1].astype(np.float32)
                    cc = float(np.corrcoef(a_.ravel(), b_.ravel())[0, 1]) if a_.std() > 0 and b_.std() > 0 else 0.0
                    corr = '%.2f' % cc; cov = 'propre' if cc < 0.6 else 'meme_texte'
                    ea = (cv2.Canny(a_.astype(np.uint8), 80, 160) > 0).mean(); eb = (cv2.Canny(b_.astype(np.uint8), 80, 160) > 0).mean()
                    bd = '%.2f' % (eb / ea) if ea > 0 else ''      # edges in the source's text area / in ours: low = no text there
            lignes.append('%s\t%s\t%s\t%d\t%d\t%d/%d\t%s\t%s\t%s\n' % (t, cle(t), nom, dx, dy, v, len(tl), cov, corr, bd))
        if not lignes: lignes = ['%s\t%s\t\t\t\t0/%d\taucune\t\t\n' % (t, cle(t), len(tl))]
        o.writelines(lignes); o.flush(); n += 1
        if n % 10 == 0: print('%d/%d cibles, %.0f min' % (n + len(faits), len(cs), (time.time() - t0) / 60), flush=True)
    print('fini en %.0f min' % ((time.time() - t0) / 60), flush=True)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('etape', choices=['masques', 'chercher']); e = a.parse_args().etape
    masques() if e == 'masques' else chercher()
