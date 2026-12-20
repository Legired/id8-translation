"""Speech bubbles of the story scenes (data/DEMO/*/*.bln): vertical Japanese text, typed letter by letter.
  python outils/bulles.py poser --langue en|fr   -> writes the bubble files and the font into the game copy (originals kept in travail/orig)
  python outils/bulles.py retirer                -> puts the originals back
  python outils/bulles.py planche --langue en    -> sheet of every bubble with its text (travail/images/a-valider/planche_bulles_en.png)
Translations: traductions/bulles/bulles.tsv (id = scene:number of the bubble, en, fr). Accents are allowed: they are drawn into the font.

The game can only write these texts in columns. `patch_exe` (called by construire.py) replaces its drawing routine (0x65a660) by one that
writes lines; the place of every letter is worked out here. Exe and bubble files go together: one without the other shows garbage.

.bln file: u32 0, u32 n shakes, u32 n bubbles, offsets; shakes; then for each bubble: u32 first frame, last frame, number of letters,
name of the bubble's texture (0x40), floats x, y, text x, text y, name of the voice (0x40), 4 u32 (?, n shakes, shout, mirrored), the letters,
then the shakes (16 bytes each). Letter: u32 frame, u16 code, u16 flags. What the new routine reads in a letter instead:
  code 10 (new line): frame | scale * 4096 << 16, flags = x | down << 10 (pixels of the bubble's texture)
  other codes:        frame | advance * 16 << 16"""
import sys, os, glob, csv, struct, argparse, subprocess, tempfile, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw
import commun, donnees, images, tex
J = commun.jeu(); R = commun.RACINE; DEMO = os.path.join(J, 'data', 'DEMO'); TSV = os.path.join(R, 'traductions', 'bulles', 'bulles.tsv')
# void dessiner(this = bubble, texture, float x, float y): for each letter whose frame has come: new line -> x, y, scale; else draw, x += advance
ADRESSE = 0x25a660; ANCIEN = bytes.fromhex('558bec83e4f883ec248b01'); CODE = bytes.fromhex('''5589e583ec0c53565789ce8b3d587e3a018b068d98ac0000008b40088945fc8b45108945f88b450c8945f4837dfc000f8e9a0000000fb7033b46340f8f8e00000066837b040a754a0fb7430689c125ff030000c1e90af30f2ac0f30f58450cf30f1145f4f30f2ac1f30f5845f8f30f1145f80fb74302f30f2ac0c7451000008039f30f594510f30f11472cf30f114730eb320fb74b0451ff75f8ff75f489f9e8bccb4c00ddd80fb74302f30f2ac0c745100000803df30f594510f30f5845f4f30f1145f483c308ff4dfce95cffffffb80000803f89472c8947305f5e5b89ec5dc20c00''')
def patch_exe(chemin):
    """Same place as the old routine (432 bytes)."""
    with open(chemin, 'r+b') as f:
        f.seek(ADRESSE); a = f.read(len(CODE))
        if a == CODE: return 'already there'
        if not a.startswith(ANCIEN): raise SystemExit('bubble routine not found: other version of the game?')
        f.seek(ADRESSE); f.write(CODE + b'\xcc' * (432 - len(CODE)))
    return 'lines instead of columns'
# ---- font: the Latin letters are there, the accented ones replace the circled numbers
ACCENTS = {c: (b, a) for c, b, a in ('éeʹ', 'ÉEʹ', 'èeˋ', 'ÈEˋ', 'àaˋ', 'ÀAˋ', 'ùuˋ', 'êe^', 'ÊE^', 'âa^', 'îi^', 'ôo^', 'ûu^', 'ïi¨', 'ëe¨', 'çc,', 'ÇC,')}
CIBLES = dict(zip(ACCENTS, range(0x2460, 0x2460 + len(ACCENTS))))
def glyphes(b):
    """{code: [offset, advance, page, origin x, origin y, x1, y1, x2, y2]}"""
    p = b.index(bytes.fromhex('03001e00000020000800')); G = {}
    while b[p:p + 2] == b'\x03\0' and b[p + 2:p + 6] == b'\x1e\0\0\0':
        v = struct.unpack_from('<HhhHhhhhhh', b, p + 6); G[v[0]] = [p + 6, v[1], v[3], *v[4:]]; p += 36
    return G
def dds(png):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([images.TEXCONV, '-nologo', '-y', '-f', 'BC3_UNORM', '-m', '1', '-dx9', '-o', d, png], capture_output=True)
        return open(os.path.join(d, os.path.splitext(os.path.basename(png))[0] + '.dds'), 'rb').read()
def police():
    """Font with the accented letters: (file content, glyphs)."""
    b = bytearray(open(donnees.original(os.path.join(DEMO, 'balloon.rfo')), 'rb').read()); G = glyphes(b); t = tex.textures(bytes(b))[0]
    f = os.path.join(R, 'travail', 'images', 'bulles', 'police.png'); os.makedirs(os.path.dirname(f), exist_ok=True); images.png(bytes(b[t['pos']:t['pos'] + t['taille']]), f)
    a = np.array(Image.open(f).convert('RGBA')); K = 4
    for c, (base, acc) in ACCENTS.items():
        _, av, pg, ox, oy, x1, y1, x2, y2 = G[ord(base)]; o, _, p2, _, _, X1, Y1, X2, Y2 = G[CIBLES[c]]; assert pg == p2 == 0
        g = a[y1:y2, x1:x2, 3]; w, h = x2 - x1, y2 - y1; H = Y2 - Y1; bas = 0 if acc != ',' else 4
        if base == 'i': g = g[h - 16:]; oy -= h - 16; h = 16      # without its dot
        ch = 5; lh = min(h, H - ch - 1 if acc != ',' else H - bas); g = cv2.resize(g, (w, lh), interpolation=cv2.INTER_AREA); oy -= h - lh
        W = max(w, 8); dx = (W - w) // 2; z = np.zeros((H, W), np.uint8); haut = H - lh - bas; z[haut:haut + lh, dx:dx + w] = g
        d = Image.new('L', (W * K, H * K)); D = ImageDraw.Draw(d); m = W * K / 2; y = (haut - 1) * K; e = 8
        if acc == 'ʹ': D.line([(m - 5, y - 2), (m + 8, y - 15)], 255, e)
        if acc == 'ˋ': D.line([(m + 5, y - 2), (m - 8, y - 15)], 255, e)
        if acc == '^': D.line([(m - 13, y - 2), (m, y - 14), (m + 13, y - 2)], 255, e - 1, 'curve')
        if acc == '¨': [D.ellipse([m + s - 4, y - 12, m + s + 4, y - 4], 255) for s in (-9, 9)]
        if acc == ',': y = (haut + lh) * K; D.line([(m + 2, y - 4), (m + 2, y + 2), (m + 7, y + 6), (m + 3, y + 13), (m - 7, y + 13)], 255, e - 2, 'curve')
        z = np.maximum(z, np.array(d.resize((W, H), Image.LANCZOS))); a[Y1 - 1:Y2 + 1, X1 - 1:X2 + 1, 3] = 0; a[Y1:Y2, X1:X1 + W, 3] = z; a[Y1:Y2, X1:X1 + W, :3] = 255
        G[CIBLES[c]] = [o, max(av, W if base == 'i' else 0), 0, ox - dx + (1 if base == 'i' else 0), oy + haut, X1, Y1, X1 + W, Y2]
        struct.pack_into('<hhHhhhhhh', b, o + 2, G[CIBLES[c]][1], 0, 0, *G[CIBLES[c]][3:])
    Image.fromarray(a).save(f); b[t['pos']:t['pos'] + t['taille']] = nouvelle = dds(f); assert len(nouvelle) == t['taille']
    return bytes(b), G
# ---- layout
MARGE = 2; ASCENDANTE = 19; INTERLIGNE = 26; MESURES = {}
def interieur(nom, miroir=False):
    """White inside of a bubble, a little smaller: (mask, middle x, middle y)."""
    if nom not in MESURES:
        b = open(donnees.original(os.path.join(DEMO, 'balloon.efo')), 'rb').read(); t = next(t for t in tex.textures(b) if t['nom'].lower() == nom.lower()[:-4] + '.dds')
        f = os.path.join(R, 'travail', 'images', 'bulles', nom[:-4] + '.png'); os.makedirs(os.path.dirname(f), exist_ok=True)
        if not os.path.exists(f): images.png(b[t['pos']:t['pos'] + t['taille']], f)
        a = np.array(Image.open(f).convert('RGBA')).astype(int); m = ((a[..., 3] > 200) & (a[..., :3].min(2) > 225)).astype(np.uint8); e = 21 if nom[0] in 'NKM' else 11
        m = cv2.erode(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7))), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e)), borderValue=0); d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
        ys, xs = np.nonzero(d > d.max() * 0.55); MESURES[nom] = m, xs.mean(), ys.mean()
    m, cx, cy = MESURES[nom]
    return (m[:, ::-1], m.shape[1] - 1 - cx, cy) if miroir else (m, cx, cy)
def largeur(t, G): return sum(G[CIBLES.get(c, ord(c))][1] for c in t)
def place(m, cx, y0, y1):
    """Half width free on both sides of the middle between two heights."""
    if y0 < 0 or y1 > m.shape[0]: return 0
    l = m[int(y0):int(y1) + 1].all(0); c = int(cx); k = 0
    while 0 <= c - k and c + k < len(l) and l[c - k] and l[c + k]: k += 1
    return k
def composer(texte, nom, G, miroir=False):
    """Breaks the text into lines inside the bubble, as large as possible: (scale, top, [(x, line)])."""
    m, cx, cy = interieur(nom, miroir); mots = re.split(r' (?![!?:%])(?!D\b)', texte)      # never a lone ! or D at the start of a line
    for e in np.arange(1.2, 0.58, -0.04):
        for n in range(1, 14):
            h = INTERLIGNE * e; y0 = cy - n * h / 2; dispo = [2 * place(m, cx, y0 + i * h + 2, y0 + (i + 1) * h - 3) / e for i in range(n)]
            def couper(f):
                lignes, i, l = [], 0, ''
                for mot in mots:
                    while True:
                        if i >= n: return None
                        if largeur((l + ' ' + mot).strip(), G) <= dispo[i] * f: l = (l + ' ' + mot).strip(); break
                        if not l and i: return None
                        lignes.append(l); l = ''; i += 1
                return lignes + [l] if i == n - 1 and lignes.count('') == 0 else None
            if min(dispo) <= 0 or not couper(1): continue
            f = next(f for f in np.arange(0.4, 1.01, 0.02) if couper(min(f, 1)))          # lines of about the same length
            return e, y0, [(cx - largeur(l, G) * e / 2, l) for l in couper(f)]
    raise SystemExit('too long for its bubble (%s): %s' % (nom, texte))
def lire(b):
    nv, n = struct.unpack_from('<2I', b, 4); L = []
    for k in range(n):
        o = struct.unpack_from('<I', b, 12 + 4 * k)[0]; c = struct.unpack_from('<I', b, o + 8)[0]; s = struct.unpack_from('<I', b, o + 160)[0]
        L.append(dict(tete=b[o:o + 172], lettres=[struct.unpack_from('<IHH', b, o + 172 + 8 * i) for i in range(c)], fin=b[o + 172 + 8 * c:o + 172 + 8 * c + 16 * s], nom=b[o + 12:o + 76].split(b'\0')[0].decode('ascii')))
    return b[12 + 4 * n:12 + 4 * n + 12 * nv], L
def ecrire(secousses, L):
    n = len(L); o = 12 + 4 * n + len(secousses); t = []; corps = b''
    for x in L: t.append(o + len(corps)); corps += x['tete'] + b''.join(struct.pack('<IHH', *l) for l in x['lettres']) + x['fin']
    return struct.pack('<3I', 0, len(secousses) // 12, n) + struct.pack('<%dI' % n, *t) + secousses + corps
def habiller(x, texte, G):
    """Puts a translated text into a bubble, typed in the time of the Japanese."""
    e, y0, lignes = composer(texte, x['nom'], G, x['tete'][168] & 1); t = [l[0] for l in x['lettres'] if l[1] != 10] or [0]; N = sum(len(l) for _, l in lignes); out = []; k = 0
    for i, (px, l) in enumerate(lignes):
        f = t[0] + (t[-1] - t[0]) * k // max(1, N - 1); h = 0 if i == 0 else round(y0 + i * INTERLIGNE * e) - round(y0 + (i - 1) * INTERLIGNE * e)
        out.append((f | round(e * 4096) << 16, 10, round(px) | h << 10))
        for c in l: f = t[0] + (t[-1] - t[0]) * k // max(1, N - 1); g = CIBLES.get(c, ord(c)); out.append((f | round(G[g][1] * e * 16) << 16, g, 0)); k += 1
    x['lettres'] = out; b = bytearray(x['tete']); struct.pack_into('<I', b, 8, len(out)); struct.pack_into('<2f', b, 84, 0, round(y0) + DECALAGE * e); x['tete'] = bytes(b)
DECALAGE = 0      # from the top of a line to the pen of the game, at scale 1
def traductions(langue): return {x['id']: x[langue] for x in csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t')}
def fichiers(): return sorted(glob.glob(os.path.join(DEMO, '*', '*.bln')))
def poser(langue):
    T = traductions(langue); b, G = police(); open(os.path.join(DEMO, 'balloon.rfo'), 'wb').write(b); n = 0; vus = set()
    for p in fichiers():
        s, L = lire(open(donnees.original(p), 'rb').read()); scene = os.path.basename(p)[:-4]
        for i, x in enumerate(L):
            cle = '%s:%d' % (scene, i)
            if cle in T: habiller(x, T[cle], G); n += 1; vus.add(cle)
            elif x['lettres']: x['lettres'] = []; h = bytearray(x['tete']); h[8:12] = bytes(4); x['tete'] = bytes(h)      # a sound drawn as a picture: its text is a blank
        open(p, 'wb').write(ecrire(s, L))
    print(len(fichiers()), 'scenes,', n, 'bubbles (%s)' % langue, sorted(set(T) - vus) or '')
def retirer():
    for p in fichiers() + [os.path.join(DEMO, 'balloon.rfo')]: open(p, 'wb').write(open(donnees.original(p), 'rb').read())
    print('originals put back')
def planche(langue):
    T = traductions(langue); _, G = police(); a = np.array(Image.open(os.path.join(R, 'travail', 'images', 'bulles', 'police.png')).convert('RGBA'))[..., 3]; V = []
    for p in fichiers():
        for i, x in enumerate(lire(open(donnees.original(p), 'rb').read())[1]):
            cle = '%s:%d' % (os.path.basename(p)[:-4], i)
            if cle not in T: continue
            e, y0, lignes = composer(T[cle], x['nom'], G, x['tete'][168] & 1); im = Image.open(os.path.join(R, 'travail', 'images', 'bulles', x['nom'][:-4] + '.png')).convert('RGBA'); im = im.transpose(Image.FLIP_LEFT_RIGHT) if x['tete'][168] & 1 else im; f = Image.new('RGBA', im.size, (90, 120, 90, 255)); f.alpha_composite(im)
            for k, (px, l) in enumerate(lignes):
                for c in l:
                    _, av, _, ox, oy, x1, y1, x2, y2 = G[CIBLES.get(c, ord(c))]
                    if x1 >= 0: g = Image.fromarray(a[y1:y2, x1:x2]); g = g.resize((max(1, round(g.width * e)), max(1, round(g.height * e))), Image.LANCZOS); f.paste((0, 0, 0), (round(px + (ox - MARGE) * e), round(y0 + (k * INTERLIGNE + ASCENDANTE + 2 - oy) * e)), g)
                    px += av * e
            ImageDraw.Draw(f).text((2, 2), '%s %.2f' % (cle, e), fill=(255, 255, 0)); V.append(f.convert('RGB'))
    W = 12; l, h = max(v.width for v in V), max(v.height for v in V)
    for n in range(0, len(V), W * 5):
        M = Image.new('RGB', (W * l, h * -(-len(V[n:n + W * 5]) // W)), (40, 40, 40))
        for i, v in enumerate(V[n:n + W * 5]): M.paste(v, (i % W * l, i // W * h))
        q = os.path.join(R, 'travail', 'images', 'a-valider', 'planche_bulles_%s_%02d.png' % (langue, n // (W * 5) + 1)); M.resize((M.width // 2, M.height // 2), Image.LANCZOS).save(q)
    print(len(V), 'bubbles')
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('action', choices=['poser', 'retirer', 'planche']); a.add_argument('--langue', choices=['en', 'fr']); a = a.parse_args()
    if a.action != 'retirer' and not a.langue: raise SystemExit('--langue en|fr')
    retirer() if a.action == 'retirer' else globals()[a.action](a.langue)
