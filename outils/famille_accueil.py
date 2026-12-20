"""License screen and the event screen behind it: LICENSE / NO LICENSE, event headings and types (brush), countdowns, LAST DAY!, and the small
network icons (CMN_allnet). All on transparent backgrounds except the icons: their empty tiles come from the same tile under other letters.
  python outils/famille_accueil.py     -> travail/images/a-valider/{en,fr}/... + planche_accueil.png"""
import os, csv
import numpy as np, cv2
from PIL import Image, ImageFilter
import style, pinceau
IMG = os.path.join(style.commun.RACINE, 'travail', 'images'); MIN = 0.62      # narrowest condensing
arr = lambda i: np.array(i).astype(np.float32)
def plein(t, coul): return Image.new('RGBA', t, coul + (0,))
def couche(alpha, coul): i = plein(alpha.size, coul); i.putalpha(alpha); return i
def grossir(m, n): return Image.fromarray(cv2.dilate(np.array(m), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)))) if n else m
def cadrer(m, l, mini=MIN):
    """Condenses the mask to l pixels at most ; never below mini."""
    if m.width * mini > l: raise SystemExit('too long for the Japanese size (%d for %d), choose a shorter wording' % (m.width, l))
    return m.resize((l, m.height), Image.LANCZOS) if m.width > l else m
def rodin(txt, h, italique=0.2, accents=0):
    """Mask whose capitals are h pixels high."""
    t = next(t for t in range(250, 8, -1) if (lambda b: b[3] - b[1])(style.police('rodin', t).getbbox('H')) <= h); return style.masque_txt(txt, style.police('rodin', t), italique)
def sur(taille, m, x, y): o = Image.new('L', taille); o.paste(m, (int(x), int(y))); return o
def vertical(m, arrets, y0, y1):
    g = style.degrade(y1 - y0, arrets); g = np.vstack([np.repeat(g[:1], y0, 0), g, np.repeat(g[-1:], max(0, m.height - y1), 0)])[:m.height]
    return Image.fromarray(np.dstack([np.repeat(g[:, None], m.width, 1).astype(np.uint8), np.array(m)]), 'RGBA')
def ombre(m, n, flou, op, dx=0, dy=0): o = Image.new('L', m.size); o.paste(grossir(m, n).filter(ImageFilter.GaussianBlur(flou)), (dx, dy)); return couche(o.point(lambda v: int(min(255, v * op))), (0, 0, 0))
# ---- LICENSE / NO LICENSE: boxes of the Japanese lines (rim included), colours read on them
TENIR = [((48, 4, 332, 72), [(0, (0, 20, 50)), (0.1, (0, 53, 99)), (0.3, (8, 105, 140)), (0.5, (60, 170, 195)), (0.57, (66, 190, 197)), (0.64, (0, 40, 90)), (0.75, (0, 32, 82)), (0.85, (0, 69, 115)), (1, (0, 34, 80))]),
         ((23, 87, 357, 155), [(0, (40, 0, 0)), (0.1, (74, 0, 0)), (0.3, (132, 34, 16)), (0.5, (195, 100, 82)), (0.57, (203, 116, 96)), (0.64, (90, 0, 0)), (0.8, (85, 3, 0)), (1, (72, 0, 0))])]
def tenir(im, mots):
    e = im.copy(); e.paste((0, 0, 0, 0), (0, 0, 385, 160)); R = 9
    for (b, deg), mot in zip(TENIR, mots):
        m = cadrer(rodin(mot, b[3] - b[1] - 2 * R, 0.12), b[2] - b[0] - 2 * R + 8); m = sur((385, 160), m, (b[0] + b[2] - m.width) // 2, b[3] - R - m.height)
        bord = grossir(m, R); e.alpha_composite(ombre(bord, 0, 3, 0.95, 3, 4).crop((0, 0, 385, 160)))
        e.alpha_composite(couche(bord, (238, 250, 250))); e.alpha_composite(vertical(grossir(m, R - 2), [(0, (190, 208, 214)), (0.35, (232, 246, 246)), (0.6, (205, 226, 226)), (1, (178, 192, 194))], b[1], b[3]))
        e.alpha_composite(couche(grossir(m, 4), (248, 255, 255))); e.alpha_composite(vertical(m, deg, b[1] + R, b[3] - R))
    return e
# ---- event heading (brush, pale gold)
TITRES = [(68, 30, 521, 89), (68, 147, 535, 209)]
def bruit(h, l, s, graine): b = cv2.GaussianBlur(np.random.default_rng(graine).standard_normal((h, l)).astype(np.float32), (0, 0), s); return b / b.std()
def titre(im, mots):
    e = plein(im.size, (0, 0, 0))
    for k, (b, mot) in enumerate(zip(TITRES, mots)):
        m = pinceau.mot(mot, 46, gras=1.3); m = cadrer(m, b[2] - b[0]); y = b[3] - 6 - m.height; m = sur(im.size, m, b[0] + (b[2] - b[0] - m.width) // 2, y)
        e.alpha_composite(ombre(m, 7, 5, 1.35)); olive = sur(im.size, grossir(m, 1), -2, 0); e.alpha_composite(couche(olive, (104, 98, 52))); e.alpha_composite(couche(sur(im.size, m, -1, 0), (30, 26, 6)))
        n = np.clip(0.5 + 0.42 * bruit(im.height, im.width, 7, k), 0, 1)[..., None]; c = np.array((250, 252, 222)) * n + np.array((178, 186, 122)) * (1 - n)
        a = arr(m) / 255; lum = cv2.GaussianBlur(a, (0, 0), 1.6); c = c + (np.clip(1 - lum, 0, 1) * 110)[..., None] * a[..., None]      # lighter along the edges
        e.alpha_composite(Image.fromarray(np.dstack([np.clip(c, 0, 255).astype(np.uint8), np.array(m)]), 'RGBA'))
    return e
# ---- event types (brush, yellow): flat with a coloured rim, then shiny with a shadow
TYPES = [(29, 25, 228, 107), (55, 143, 211, 220), (50, 265, 230, 336), (28, 385, 228, 467), (55, 503, 211, 580), (50, 625, 230, 696)]
def type_(im, mots):
    e = plein(im.size, (0, 0, 0)); src = np.array(im)
    for k, b in enumerate(TYPES):
        mot = mots[k % 3]; l, h = b[2] - b[0], b[3] - b[1]
        if len(mot) == 2:      # two staggered lines, as in Japanese
            c, d = (pinceau.mot(x, 38, monte=0.06, gras=1.4) for x in mot); d = cadrer(d, int(l * 0.94)); m = Image.new('L', (l, h + 4)); m.paste(c, (0, 0)); q = Image.new('L', m.size); q.paste(d, (l - d.width, m.height - d.height)); m = Image.fromarray(np.maximum(np.array(m), np.array(q)))
        else: m = cadrer(pinceau.mot(mot[0], 54, monte=0.08, gras=1.4), l)
        m = sur(im.size, m, (b[0] + b[2] - m.width) // 2, (b[1] + b[3] - m.height) // 2)
        if k < 3:
            z = src[b[1] - 12:b[3] + 12, b[0] - 8:b[2] + 8].reshape(-1, 4); z = z[(z[:, 3] > 250) & (z[:, :3].max(1) < 120)]; bord = tuple(int(v) for v in np.median(z[:, :3], 0))
            e.alpha_composite(couche(grossir(m, 10), bord)); e.alpha_composite(couche(m, (205, 182, 0)))
            e.alpha_composite(couche(Image.fromarray(np.minimum(np.array(m), np.roll(np.array(m), (-2, -1), (0, 1)))), (253, 228, 0)))
        else:
            e.alpha_composite(ombre(m, 5, 5, 0.9, 4, 5)); e.alpha_composite(couche(grossir(m, 2), (92, 88, 14))); n = np.clip(0.75 + 0.3 * bruit(im.height, im.width, 5, k), 0, 1)[..., None]
            e.alpha_composite(Image.fromarray(np.dstack([(np.array((255, 252, 10)) * n + np.array((226, 196, 0)) * (1 - n)).astype(np.uint8), np.array(m)]), 'RGBA'))
    return e
# ---- countdowns: the game writes the number between the two parts; the number covers the end of the Japanese line, so ours stops before it
def jours(im, debut, mots):
    """Starts in x days: three colours."""
    e = plein(im.size, (0, 0, 0)); src = np.array(im)
    for k in range(3):
        z = src[k * 60:k * 60 + 60].reshape(-1, 4).astype(int); z = z[(z[:, 3] > 250) & (z[:, :3].max(1) - z[:, :3].min(1) > 40) & (z[:, :3].max(1) < 110)]; coul = tuple(int(v) for v in np.median(z[:, :3], 0))
        for mot, x0, x1 in ((mots[0], 8, debut), (mots[1], 280, 308)):
            if not mot: continue
            m = cadrer(rodin(mot, 23), x1 - x0); m = sur(im.size, m, x0, 43 + k * 60 - m.height); h = grossir(m, 1).filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: int(min(255, v * 0.9)))
            e.alpha_composite(couche(h, (255, 255, 180))); e.alpha_composite(couche(m, coul))
    return e
def fin(im, debut, mots):
    e = plein(im.size, (0, 0, 0))
    for mot, x0, x1 in ((mots[0], 47, debut), (mots[1], 326, 355)):
        if not mot: continue
        m = cadrer(rodin(mot, 23), x1 - x0); m = sur(im.size, m, x0, 51 - m.height); e.alpha_composite(ombre(m, 4, 4, 1.2)); e.alpha_composite(couche(grossir(m, 1), (66, 84, 88)))
        e.alpha_composite(vertical(m, [(0, (203, 205, 186)), (0.2, (239, 239, 227)), (0.45, (247, 248, 247)), (0.6, (189, 196, 188)), (0.75, (211, 223, 207)), (0.9, (250, 251, 254)), (1, (225, 230, 232))], 28, 51))
    return e
# ---- LAST DAY!: the frame is the original one, only the letters change
def dernier(im, mot):
    a = np.array(im); rouge = ((a[..., 0] > 120) & (a[..., 3] > 128)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(rouge); cadre = lab == max(range(1, n), key=lambda i: st[i, 2])
    xs = np.where(rouge.astype(bool) & ~cadre); y0, y1, x0, x1 = xs[0].min(), xs[0].max() + 1, xs[1].min(), xs[1].max() + 1
    h = y1 - y0 - 6; m = rodin(mot, h, 0)
    if m.height > h + 13: q = Image.new('L', (m.width, h + 13)); q.paste(m.crop((0, 0, m.width, m.height - h)).resize((m.width, 13), Image.LANCZOS)); q.paste(m.crop((0, m.height - h, m.width, m.height)), (0, 13)); m = q      # flatter accent, it would touch the frame
    m = cadrer(m, x1 - x0); m = arr(sur(im.size, m, (x0 + x1 - m.width) // 2, y1 - 3 - m.height))
    m = Image.fromarray(m.astype(np.uint8))
    c = Image.fromarray((cadre * 255).astype(np.uint8)); o = ombre(Image.fromarray(np.maximum(np.array(c), np.array(m))), 4, 7, 1.1)
    e = np.array(o); ys, xs = np.where(cadre); dehors = np.ones(cadre.shape, np.uint8); cv2.floodFill(v := cadre.astype(np.uint8).copy(), None, (0, 0), 2); dehors = v == 2; e[dehors | cadre] = a[dehors | cadre]
    e = Image.fromarray(e); e.alpha_composite(couche(m, (255, 4, 8))); e.alpha_composite(couche(Image.fromarray(cv2.erode(np.array(m), np.ones((3, 3), np.uint8))), (200, 20, 38))); return e
# ---- network icons: tiles of 16 x 28, letters drawn pixel by pixel
G = {'D': '#####.. ##..##. ##...## ##...## ##...## ##..##. #####..', 'U': '##...## ##...## ##...## ##...## ##...## ##...## .#####.',
     'N': '##...## ###..## ####.## ##.#### ##..### ##...## ##...##', 'A': '.#####. ##...## ##...## ####### ##...## ##...## ##...##', 'T': '######## ######## ...##... ...##... ...##... ...##... ...##...',
     'G': '.#####. ##...## ##..... ##.#### ##...## ##...## .#####.', 'E': '####### ##..... ##..... ######. ##..... ##..... #######', 'V': '##...## ##...## ##...## ##...## .##.##. ..###.. ...#...',
     'L': '##..... ##..... ##..... ##..... ##..... ##..... #######', 'O': '.#####. ##...## ##...## ##...## ##...## ##...## .#####.', 'C': '.#####. ##...## ##..... ##..... ##..... ##...## .#####.',
     's': '.#### ##... ##... ##... .###. ...## ...## ...## ...## ####.', 'h': '##.## ##.## ##.## ##.## ##### ##.## ##.## ##.## ##.## ##.##', 'o': '.###. ##.## ##.## ##.## ##.## ##.## ##.## ##.## ##.## .###.', 'p': '####. ##.## ##.## ##.## ##.## ####. ##... ##... ##... ##...'}
TUILES = {'bleu': [(3, 4), (99, 42), (99, 80)], 'vert': [(51, 4), (3, 42), (75, 42), (3, 80), (75, 80)], 'gris': [(27, 42), (27, 80)]}
ICONES = [(0, 3, 4, 'bleu'), (0, 27, 4, 'barre'), (1, 51, 4, 'vert'), (1, 75, 4, 'barre'), (3, 3, 42, 'vert'), (3, 27, 42, 'gris'), (3, 51, 42, 'barre'), (2, 75, 42, 'vert'), (2, 99, 42, 'bleu'), (2, 123, 42, 'barre')]
def reseau(im, mots):
    a = np.array(im); case = lambda x, y, l=16, h=28: a[y:y + h, x:x + l].astype(int); vides = {}
    for c, ts in TUILES.items():      # same empty tile under different white letters: the darkest of the twins, then the darkest colour of each row
        p = np.stack([case(x, y) for x, y in ts]); i = p[..., :3].sum(-1).argmin(0); v = np.take_along_axis(p, i[None, ..., None], 0)[0]; w = v.copy()
        for y in range(2, 26):
            b = 4 if y in (2, 25) else 2; r = v[y, 3:13]; r = r[r[:, :3].sum(1).argsort()[1]]; z = w[y, b:16 - b]; z[(z[:, :3].sum(1) > r[:3].sum() + 24) | (np.arange(b, 16 - b) % 13 > 2)] = r
        vides[c] = w
    x, y = 51, 42; barre = np.abs(case(x, y, 22, 32) - case(27, 42, 22, 32)).max(-1) > 24; trait = case(x, y, 22, 32)      # red stroke = crossed tile - same tile not crossed
    e = a.copy()
    for k, x, y, c in ICONES:
        t = vides['gris' if c == 'barre' else c].copy(); mot = mots[k]; gl = []
        if len(mot) == 4: gl = [(mot[0], 2, 3), (mot[1], 9, 3), (mot[2], 2, 15), (mot[3], 9, 15)]
        else: gl = [(l, 4, 3 + 8 * i) for i, l in enumerate(mot)]
        bl = np.zeros((28, 16), bool)
        for l, gx, gy in gl:
            g = np.array([[p == '#' for p in r] for r in G[l].split()]); gx = 4 if l == 'T' else gx; bl[gy:gy + g.shape[0], gx:gx + g.shape[1]] |= g
        o = np.roll(bl, (1, 1), (0, 1)) & ~bl; t[o, :3] = t[o, :3] * 0.72; t[bl] = (255, 255, 255, 255); e[y:y + 28, x:x + 16] = t
        if c == 'barre': z = e[y:y + 32, x:x + 22]; s = a[y:y + 32, x:x + 22]; z[barre] = trait[barre]
    return Image.fromarray(e.astype(np.uint8))
R = {'LICstar030_hold_a_D8': (tenir, ('LICENSE', 'NO LICENSE'), ('PERMIS', 'SANS PERMIS')),
     'LICload020_E_head_a_D8': (titre, ('RACER EVENT SOON', 'RACER EVENT ON NOW'), ('ÉVÉNEMENT BIENTÔT', 'ÉVÉNEMENT EN COURS')),
     'LICload020_E_type_a_D8': (type_, (('TIME', 'ATTACK'), ('BATTLE',), ('DRIFT',)), (('TIME', 'ATTACK'), ('DUEL',), ('DRIFT',))),
     'LICload020_E_day_a_D8': (lambda i, m: jours(i, 163, m), ('DAYS TO GO', ''), ('DÉBUT DANS', 'J')),
     'LICload030_E_day_a_D8': (lambda i, m: fin(i, 202, m), ('DAYS LEFT', ''), ('FIN DANS', 'J')),
     'ADVload030_lastday_n_D8': (dernier, 'LAST DAY!', 'CLÔTURE !'),
     'CMN_allnet_n_D7': (reseau, ('shop', 'NAT', 'TAG', 'EVT'), ('LOC', 'NAT', 'DUO', 'EVT'))}
def produire(R, famille, partie=lambda i: i):
    """R = {texture: (function(image, words), words en, words fr)} -> drafts + comparison sheet (Japanese, en, fr)."""
    cibles = [(x['png'], x['texture']) for x in csv.DictReader(open(IMG + '/index.tsv', encoding='utf-8'), delimiter='\t') if x['texture'] in R]; faits = {}
    for p, t in cibles:
        im = Image.open(os.path.join(IMG, 'jp', p)).convert('RGBA'); cle = (t, im.tobytes())
        if cle not in faits: f, en, fr = R[t]; faits[cle] = (im, f(im, en), f(im, fr))
        for lang, i in zip(('en', 'fr'), faits[cle][1:]): d = os.path.join(IMG, 'a-valider', lang, p); os.makedirs(os.path.dirname(d), exist_ok=True); i.save(d)
    lignes = [[partie(i) for i in v] for v in faits.values()]; L = max(r[0].width for r in lignes) + 10; y = 0
    s = Image.new('RGBA', (3 * L, sum(r[0].height + 10 for r in lignes)), (70, 70, 110, 255))
    for r in lignes: [s.alpha_composite(i, (k * L, y)) for k, i in enumerate(r)]; y += r[0].height + 10
    s.convert('RGB').save(IMG + '/a-valider/planche_%s.png' % famille); print(len(cibles), 'textures,', len(faits), 'different', s.size)
if __name__ == '__main__': produire(R, 'accueil', lambda i: i.crop((0, 0, i.width, 114)).resize((i.width * 3, 342), Image.NEAREST) if i.width == 256 else i)
