"""License buttons: create / renew / transfer (= keep the old data), yes and no (LIC_panel, LICrene010_panel, LICupdt010_panel), built from the game's layers.
The buttons of one row have the same artwork under different letters: each pixel is taken from the button itself or from a twin that
shows it; what every one of them hides is the empty frame and dark background of famille_ouinon2.py in the colours around. No erasing.
  python outils/famille_permis.py     -> travail/images/a-valider/{en,fr}/... + planche_permis.png"""
import os, csv
import numpy as np, cv2
from PIL import Image, ImageFilter
import style, famille_zselect as zs
from famille_ouinon2 import J, IMG, KDS, L, CADRE, vide
BOITE = (20, 50, 240, 112)      # visible box of the Japanese line, white rim included
zs.LIGNES = (BOITE,)
CARTE = [(78, 110), (207, 134), (185, 217), (60, 183)]      # corners of the card
X, PENTE = (130, 157), 1.0      # metal X of one LICrene010_panel_02: centre, slope of its arms
R = 'Resource_LIC_'
OUI = [R + 'LICrene010_panel_01_a_D8.efo/LICrene010_panel_01.png', R + 'LICupdt010_panel_01_a_D8.efo/LICupdt010_panel_01_a_D8.png', R + 'LIC_panel_01_a_D8.efo/LIC_panel_01_a_D8.png']
NON = [R + 'LIC_panel_02_a_D8.efo/LIC_panel_02_a_D8.png', R + 'LICupdt010_panel_02_a_D8.efo/LICupdt010_panel_02_a_D8.png', R + 'LICrene010_panel_02_a_D8.efo/LICrene010_panel_02.png']
MOTS = {'LIC_panel_01_a_D8': ('CREATE', 'CRÉER', OUI), 'LIC_panel_02_a_D8': ('SKIP', 'PASSER', NON),
        'LICrene010_panel_01': ('RENEW', 'OUI', OUI), 'LICrene010_panel_02': ('SKIP', 'NON', NON),
        'LICupdt010_panel_01_a_D8': ('KEEP', 'GARDER', OUI), 'LICupdt010_panel_02_a_D8': ('SKIP', 'PASSER', NON)}
# colours measured on the Japanese letters, from top to bottom: inside, rim
COULEURS = {'cuivre': ([(0, (4, 2, 4)), (0.15, (16, 0, 0)), (0.3, (58, 20, 20)), (0.4, (105, 63, 66)), (0.5, (150, 107, 111)), (0.58, (70, 43, 41)), (0.67, (4, 0, 0)), (1, (8, 2, 0))],
                       [(0, (107, 78, 66)), (0.2, (150, 111, 92)), (0.38, (194, 142, 122)), (0.5, (189, 140, 120)), (0.65, (144, 109, 91)), (0.8, (158, 121, 102)), (1, (196, 138, 111))]),
            'cyan': ([(0, (2, 6, 8)), (0.1, (0, 43, 55)), (0.3, (4, 99, 124)), (0.4, (44, 140, 163)), (0.5, (88, 192, 212)), (0.58, (20, 116, 138)), (0.67, (0, 36, 58)), (0.8, (0, 70, 92)), (0.9, (0, 50, 74)), (1, (4, 24, 38))],
                     [(0, (235, 245, 247)), (0.3, (255, 255, 255)), (0.6, (245, 253, 255)), (1, (239, 251, 251))])}
def ecrire(b, mot, c):
    """zs.poser with a rim that also has a gradient."""
    m, x, y = zs.caler(mot, 0, 4); g = Image.new('L', (m.width + 8, m.height + 8)); g.paste(m, (4, 4)); bord = style.calque(g.filter(ImageFilter.MaxFilter(9)), COULEURS[c][1], [(1, zs.NOIR)])
    o = Image.new('L', b.size); o.paste(bord.getchannel('A'), (x - 3, y - 2)); o = o.filter(ImageFilter.GaussianBlur(2)).point(lambda v: int(v * 0.8))
    b.alpha_composite(Image.merge('RGBA', [Image.new('L', b.size)] * 3 + [o])); b.alpha_composite(bord, (x - 5, y - 5)); b.alpha_composite(style.calque(m, COULEURS[c][0]), (x, y))
def bouton(im, k): return np.array(im.crop((k * 260, 0, k * 260 + 260, 260))).astype(np.float32)
def cadre(k): return np.array(CADRE[('cuivre', 'cyan')[k]].crop((0, 0, 260, 260))).astype(np.float32)
def lettres(im):
    """Letters of a sheet with rim and shadow, read on the cyan button (same place on the copper one)."""
    a, c = bouton(im, 1), cadre(1); v = a[..., :3].max(2); m = np.zeros((260, 260), bool); z = slice(BOITE[1] - 5, BOITE[3] + 2)
    sur = c[..., 3] > 200; m[z] = np.where(sur, np.abs(a[..., :3] - c[..., :3]).max(2) > 45, (v > 95) & (a[..., 3] > 120))[z]
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4); m[np.isin(lab, [i for i in range(1, n) if st[i, 4] < 700])] = 1      # inside of the rims
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); return np.maximum(m, np.roll(m, (3, 3), (0, 1))) > 0
def prolonger(r, c, demi, y0, n):
    """Arms of an X centred on c: the n rows from y0 are copied from the n rows below, moved along each arm."""
    src = r.copy()
    for y in range(y0, y0 + n):
        for sens in (-1, 1): x = np.arange(round(c[0] + sens * PENTE * (c[1] - y)) - demi, round(c[0] + sens * PENTE * (c[1] - y)) + demi + 1); r[y, x] = src[y + n, x - sens * round(PENTE * n)]
def fond(im, k, jumeaux):
    """Button k (0 copper, 1 cyan) without letters -> (image, pixels taken from a button)."""
    A, c, v = bouton(im, k), cadre(k), np.array(vide('sombre').crop((0, 0, 260, 260))).astype(np.float32); un = np.ones((260, 260), np.float32)
    inter = v[..., 3] > 0; dans = cv2.erode((inter & (c[..., 3] < 20)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; large = np.ones((7, 7), np.uint8)
    cache = lambda i: cv2.dilate(lettres(i).astype(np.uint8), large) > 0
    ma = cache(im); r, vu = A.copy(), ~ma; v[..., :3] = np.maximum(v[..., :3], 3)
    for j in jumeaux:
        B, mb = bouton(j, k), cache(j); B[..., :3] = np.maximum(B[..., :3], 3); neuf = ~mb & ~vu & dans
        r[neuf] = zs.teinter(B, A, (~ma & ~mb & dans).astype(np.float32), [un])[neuf]; vu |= neuf
    carte = np.zeros((260, 260), np.uint8); cv2.fillPoly(carte, [np.array(CARTE)], 1); carte = cv2.dilate(carte, np.ones((17, 17), np.uint8)) > 0      # the card and its light are not the background
    T = zs.teinter(v, r, (vu & dans & ~carte).astype(np.float32), [un]); lisse = cv2.GaussianBlur(T[..., :3], (0, 0), 14); grain = v[..., :3].mean(2); grain = grain / np.maximum(cv2.GaussianBlur(grain, (0, 0), 14), 1)
    T[..., :3] = np.minimum(T[..., :3], lisse * np.clip(grain, 0.6, 1.5)[..., None])      # no stain brighter than the grain of the background
    p = np.clip(cv2.GaussianBlur(cv2.erode(vu.astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 1.5), 0, 1)[..., None]; r = np.where(dans[..., None], r * p + T * (1 - p), r)
    if im.getpixel((585, 80))[0] > 128:      # sheet with the metal X: its arms went on under the Japanese letters, their own pixels are moved up along them
        prolonger(r, X, 17, BOITE[3] + 2, 13)
    # frame: the empty layer (same frame, checked) on the whole height of the letters
    f = np.array(T); f[..., 3] = np.where(inter, 255, 0); f = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); f.alpha_composite(Image.fromarray(c.astype(np.uint8)))
    z = ~dans; z[:BOITE[1] - 8] = False; z[BOITE[3] + 16:] = False; r[z] = np.array(f).astype(np.float32)[z]
    return Image.fromarray(np.clip(r, 0, 255).astype(np.uint8)), vu
def rendre(im, mot, fonds):
    e = im.copy(); e.paste((0, 0, 0, 0), (0, 0, 520, 260))
    for k, c in enumerate(('cuivre', 'cyan')): b = fonds[k].copy(); ecrire(b, mot, c); e.alpha_composite(b, (k * 260, 0))
    p = e.crop((521, 1, 649, 129)); q = Image.new('RGBA', (128, 128), (0, 0, 0, 255)); q.alpha_composite(KDS.crop((521, 1, 649, 129))); z = (0, (BOITE[1] - 8) // 2, 128, (BOITE[3] + 16) // 2)
    p.paste(q.crop(z), z[:2])
    if im.getpixel((585, 80))[0] > 128: g = np.array(p); prolonger(g, (64, 78), 6, z[3] - 8, 8); p = Image.fromarray(g)
    t = Image.new('RGBA', (260, 260), (0, 0, 0, 0)); zs.poser(t, mot, 0, (zs.SOMBRE, (255, 255, 255, 255), 4, 2)); p.alpha_composite(t.resize((128, 128), Image.LANCZOS)); e.paste(p, (521, 1))
    return e, style.verifier_masque(e.crop((260, 0, 520, 260)), p, (30, 44, 230, 118))
if __name__ == '__main__':
    cibles = [(x['png'], x['texture']) for x in csv.DictReader(open(IMG + '/index.tsv', encoding='utf-8'), delimiter='\t') if x['texture'] in MOTS]; faits = {}; pl = []
    for p, t in cibles:
        im = L(p); h = im.tobytes()
        if h not in faits:
            en, fr, rangee = MOTS[t]; js = [j for j in map(L, rangee) if j.tobytes() != h]; fs = [fond(im, k, js) for k in (0, 1)]; faits[h] = [rendre(im, m, [f for f, _ in fs]) for m in (en, fr)]
            vide_ = im.copy(); vide_.paste((0, 0, 0, 0), (0, 0, 520, 260)); [vide_.alpha_composite(f, (k * 260, 0)) for k, (f, _) in enumerate(fs)]; pl.append((im, vide_, faits[h][0][0], faits[h][1][0]))
            print(t, 'hidden everywhere: %d px' % (~fs[1][1]).sum(), *['mask offset (%d, %d), match %.2f' % r[1] for r in faits[h]], sep=' | ')
        for lang, (i, _) in zip(('en', 'fr'), faits[h]): d = os.path.join(IMG, 'a-valider', lang, p); os.makedirs(os.path.dirname(d), exist_ok=True); i.save(d)
    s = Image.new('RGBA', (670 * 3, 266 * len(pl)), (70, 70, 110, 255)); v = Image.new('RGBA', (670, 266 * len(pl)), (70, 70, 110, 255))
    for y, (a, b, c, d) in enumerate(pl): v.alpha_composite(b, (0, y * 266)); [s.alpha_composite(i, (k * 670, y * 266)) for k, i in enumerate((a, c, d))]
    s.convert('RGB').save(IMG + '/a-valider/planche_permis.png'); v.convert('RGB').save(os.path.join(IMG, 'permis_vides.png')); print(len(cibles), 'textures')
