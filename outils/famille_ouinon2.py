"""Famille OUI/NON, methode par calques (aucun effacement) :
fond vide + motif (X, D ou piece) + cadre vide (calques du jeu), puis le texte.
Calques : KDSmain010_select_st_base (cadres vides, fond sombre, fond orange->violet), XRKmain060_main (petit cadre vide),
TMLcstm010_panel_01/03 (fond orange/bleu au D, plaque SLOT a combler), CMN_image_coin (piece D Coin)."""
import os, sys, csv, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
import commun, style
IMG = os.path.join(commun.RACINE, 'travail', 'images').replace('\\', '/')
J = IMG + '/jp/'
def L(p): return Image.open(J + p).convert('RGBA')
KDS = L('JP_KDSmain010_n_D8.abr/KDSmain010_select_st_base_n_D8.png')
XRK = L('JP_XRKmain060_a_D8.abr/XRKmain060_main_a_D8.png')
TML = {'orange': L('Resource_TML_panel_TMLcstm010_panel_01_a_D8.efo/TMLcstm010_panel_01_a_D8.png'),
       'bleu': L('Resource_TML_panel_TMLcstm010_panel_03_a_D8.efo/TMLcstm010_panel_03_a_D8.png')}
COIN = L('JP_CNTmain020_T_a_D8.abr/CMN_image_coin_n_D8.png')
def _cadre(x0, x1):
    c = Image.new('RGBA', (262, 260)); c.paste(KDS.crop((x0, 0, x1, 260)), (0, 0)); return c
CADRE = {'cuivre': _cadre(0, 260), 'cyan': _cadre(260, 520)}       # jamais au-dela de x=520 : le petit masque commence en 521
FOND = {'sombre': KDS.crop((7, 267, 193, 453)), 'violet': KDS.crop((207, 267, 393, 453))}
MOTS = {'yes': {'en': 'YES', 'fr': 'OUI'}, 'no': {'en': 'NO', 'fr': 'NON'}}
ARGENT = [(0, (255, 255, 255)), (0.45, (205, 210, 215)), (0.5, (120, 126, 132)), (0.75, (175, 180, 186)), (1, (240, 242, 245))]
TEXTE = [(28, 78, 228, 240), (288 - 262, 78, 488 - 262, 240)]     # zone du texte dans chaque bouton (coord. du bouton)
def np_(im): return np.array(im).astype(np.float32)
def masque_lettres(o):
    """Lettres d'origine d'un bouton (clair ou contraste), dilate."""
    a = np.array(o.convert('RGB')); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    m = (np.abs(g.astype(int) - cv2.medianBlur(g, 31)) > 28) | (cv2.cvtColor(a, cv2.COLOR_RGB2HSV)[..., 2] > 150)
    m = m.astype(np.uint8) * 255; m[:72] = 0
    return cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), np.ones((9, 9), np.uint8)) > 0
def vide(fond):
    b = Image.new('RGBA', (262, 260)); b.alpha_composite(FOND[fond], (37, 37)); return b
CROIX = [((65.3, 63.6), (0.785, 0.619)), ((196.3, 62.5), (0.809, -0.587))]   # 2 bandes droites (mesurees sur CNTmain020_T_panel_02)
def _dist(x0, y0, vx, vy):
    yy, xx = np.mgrid[0:260, 0:262].astype(np.float32); return (xx - x0) * vy - (yy - y0) * vx
def _profil():
    """Profil d'intensite en travers d'une bande (version blanche tres visible de CNTmain020)."""
    q = np_(L('JP_CNTmain020_T_a_D8.abr/CNTmain020_T_panel_02_a_D8.png').crop((0, 0, 262, 260)))
    d = (q[..., :3] - np_(vide('sombre'))[..., :3]).mean(2); zone = np.zeros((260, 262), bool); zone[42:84, 42:220] = True
    bins = np.zeros(26); n = np.zeros(26)
    for (x0, y0), (vx, vy) in CROIX:
        dd = np.abs(_dist(x0, y0, vx, vy)); ok = zone & (dd < 25)
        k = dd[ok].astype(int); np.add.at(bins, k, d[ok]); np.add.at(n, k, 1)
    p = bins / np.maximum(n, 1); p = np.clip(p - p[18:].mean(), 0, None); return p / p.max()
PROFIL = None
def croix(orig):
    """Croix du bouton cuivre redessinee : profil couleur en travers des bandes mesure sur le bouton lui-meme,
    en haut (bras visibles) et en bas (entre les lettres), interpole selon y."""
    o = np_(orig)[..., :3]; v = np_(vide('sombre'))[..., :3]; d = o - v
    hsv = cv2.cvtColor(o.astype(np.uint8), cv2.COLOR_RGB2HSV)
    propre = (np.abs(d).sum(2) < 160) & (hsv[..., 2] > 14) & ~masque_lettres(orig)
    propre[:, :40] = False; propre[:, 222:] = False
    dds = [np.abs(_dist(x0, y0, vx, vy)) for (x0, y0), (vx, vy) in CROIX]
    dmin = np.minimum(*dds)
    def prof(y0, y1):
        z = propre.copy(); z[:y0] = False; z[y1:] = False
        P = np.zeros((20, 3)); n = np.zeros(20); k = np.clip(dmin[z].astype(int), 0, 19)
        np.add.at(P, k, d[z]); np.add.at(n, k, 1); P = P / np.maximum(n, 1)[:, None]
        P = P - P[14:].mean(0)                     # fond -> 0
        P[12:] = 0; return P, n[:6].sum()
    haut, nh = prof(42, 84); bas, nb = prof(150, 232)
    if nb < 30: bas = haut
    t = np.clip((np.arange(260) - 70) / 120.0, 0, 1)[:, None, None]
    k = np.clip(dmin, 0, 19)
    kh = np.stack([np.interp(k, np.arange(20), haut[:, c]) for c in range(3)], -1)
    kb = np.stack([np.interp(k, np.arange(20), bas[:, c]) for c in range(3)], -1)
    return 1.35 * (kh * (1 - t) + kb * t)
def accorder(t, o, exclus):
    """Accorde les couleurs (Lab, moyenne + ecart-type, et un terme selon y) de la source t sur l'original o, hors zones exclues."""
    inter = np.array(vide('sombre'))[..., 3] > 0
    ok = inter & ~exclus & (cv2.erode(inter.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0)
    lt = cv2.cvtColor(np.clip(t[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    lo = cv2.cvtColor(np.clip(o[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    a, b_ = lt[ok], lo[ok]
    r = lt.copy()
    r[..., 0] = (lt[..., 0] - a[:, 0].mean()) / (a[:, 0].std() + 1e-3) * b_[:, 0].std() + b_[:, 0].mean()
    r[..., 1:] = (lt[..., 1:] - a[:, 1:].mean(0)) * 0.9 + b_[:, 1:].mean(0)
    out = t.copy(); out[..., :3] = cv2.cvtColor(np.clip(r, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return out
def bouton(orig, cadre, fond_type, cy=None):
    """Bouton reconstruit (RGBA 262x260) sans texte."""
    if fond_type == 'cuivreX':
        b = np_(vide('sombre')); b[..., :3] = np.clip(b[..., :3] + croix(orig), 0, 255)
    elif fond_type in ('orange', 'bleu'):
        t = np_(TML[fond_type].crop((262, 0, 524, 260))); o = np_(orig)
        plaque = np.zeros((260, 262), bool); plaque[116:174, 30:232] = True
        lettres = masque_lettres(orig)
        if fond_type == 'bleu': t = accorder(t, o, plaque | lettres)     # la source TML est plus claire que le bleu d'origine
        b = t.copy(); prendre = plaque & ~lettres; b[prendre] = o[prendre]
        reste = (plaque & lettres).astype(np.uint8) * 255
        b[..., :3] = cv2.inpaint(np.clip(b[..., :3], 0, 255).astype(np.uint8), reste, 5, cv2.INPAINT_TELEA)
        interieur = np.array(vide('sombre'))[..., 3] > 0                      # meme octogone que les fonds
        b[..., 3] = np.where(interieur, 255, 0)
    elif fond_type in ('piece_or', 'piece_cuivre'):
        b = np_(vide('violet' if fond_type == 'piece_or' else 'sombre'))
        b[..., :3] = np.clip(b[..., :3], 0, 255)
        b = Image.fromarray(b.astype(np.uint8)); b.alpha_composite(piece(orig, fond_type == 'piece_cuivre')); b = np_(b)
    res = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)); res.alpha_composite(CADRE[cadre])
    return res
def piece(orig, cuivre):
    """Piece D Coin entiere (CMN_image_coin), placee comme dans l'original (correspondance sur le haut visible), recoloree si cuivre."""
    c = COIN.crop((160, 10, 290, 170)); cn = np.array(c)
    o = cv2.cvtColor(np.array(orig.convert('RGB')), cv2.COLOR_RGB2BGR); g = cv2.cvtColor(cn[..., :3], cv2.COLOR_RGB2BGR)
    haut = g[10:60, 20:110]
    r = cv2.matchTemplate(o[:120], haut, cv2.TM_CCOEFF_NORMED); _, mx, _, (lx, ly) = cv2.minMaxLoc(r)
    if cuivre:   # recoloration : piece cuivre d'origine (haut visible) vs piece doree
        lab = cv2.cvtColor(cn[..., :3], cv2.COLOR_RGB2LAB).astype(np.float32)
        ol = cv2.cvtColor(np.array(orig.convert('RGB')), cv2.COLOR_RGB2LAB).astype(np.float32)
        zc = cn[10:60, 20:110, 3] > 200
        oo = np.array(orig.convert('RGB'))[ly:ly + 50, lx:lx + 90]; zc &= cv2.cvtColor(oo, cv2.COLOR_RGB2HSV)[..., 2] > 60   # pas le fond sombre
        zo = ol[ly:ly + 50, lx:lx + 90][zc]; zs = lab[10:60, 20:110][zc]
        lab[..., 0] = (lab[..., 0] - zs[:, 0].mean()) / (zs[:, 0].std() + 1e-3) * zo[:, 0].std() + zo[:, 0].mean()
        lab[..., 1:] = (lab[..., 1:] - zs[:, 1:].mean(0)) * 0.35 + zo[:, 1:].mean(0)      # teinte cuivre, peu saturee
        cn = np.dstack([cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB), cn[..., 3]])
    calque = Image.new('RGBA', (262, 260)); calque.alpha_composite(Image.fromarray(cn), (lx - 20, ly - 10))
    return calque
def petit(lang_mot):
    p = Image.new('RGBA', (144, 132)); p.alpha_composite(KDS.crop((521, 1, 649, 129)), (5, 1))   # petit cadre vide (KDS)
    f = style.police('rodin', 120)
    c = style.calque(style.masque_txt(lang_mot, f, 0.18), [(0, (255, 255, 255)), (1, (255, 255, 255))], [(8, (0, 0, 0, 255))])
    style.poser_centre(p, style.ajuster(c, 88, 44), 71, 78); return p
def rendre(src, mot):
    o = Image.open(src).convert('RGBA'); nom = os.path.basename(src)
    piece_v = 'panel_01' in src
    types = {}
    for k, (cx0, cadre) in enumerate(((0, 'cuivre'), (262, 'cyan'))):
        b = o.crop((cx0, 0, cx0 + 262, 260))
        if piece_v: t = 'piece_cuivre' if k == 0 else 'piece_or'
        elif k == 0: t = 'cuivreX'
        else:
            h = cv2.cvtColor(np.array(b.convert('RGB'))[30:70, 60:200], cv2.COLOR_RGB2HSV)
            t = 'orange' if np.median(h[..., 0][h[..., 1] > 120]) < 25 else 'bleu'
        types[k] = (b, cadre, t)
    sorties = {}
    for lang in ('en', 'fr'):
        e = o.copy(); txt = MOTS[mot][lang]
        for k, (b, cadre, t) in types.items():
            nb = bouton(b, cadre, t)
            f = style.police('rodin', 120); liseret = (150, 90, 70, 255) if k == 0 else (40, 150, 190, 255)
            c = style.calque(style.masque_txt(txt, f, 0.18), ARGENT, [(9, (20, 20, 24, 255)), (5, liseret), (2, (25, 25, 30, 255))], ombre=(4, 6, 4, 0.8))
            x0, y0, x1, y1 = TEXTE[k]
            style.poser_centre(nb, style.ajuster(c, (x1 - x0) * 0.92, (y1 - y0) * 0.52), (x0 + x1) / 2, 150)
            zone = Image.new('RGBA', (262, 260), (0, 0, 0, 0)); e.paste(zone, (k * 262, 0)); e.alpha_composite(nb, (k * 262, 0))
        e.paste(Image.new('RGBA', (144, 132), (0, 0, 0, 0)), (516, 0)); e.alpha_composite(petit(txt), (516, 0))
        sorties[lang] = e
    return sorties
if __name__ == '__main__':
    tri = [x['png'] for x in csv.DictReader(open(os.path.join(IMG, 'tri.tsv'), encoding='utf-8'), delimiter='\t')]
    cibles = [p for p in tri if any(k in p for k in ('CMN_select_panel_yes', 'CMN_select_panel_no', 'CNTmain020_T_panel_01', 'CNTmain020_T_panel_02'))]
    fait = {}; uniques = []
    for p in cibles:
        mot = 'yes' if ('_yes_' in p or 'panel_01' in p) else 'no'
        h = hashlib.md5(open(J + p, 'rb').read()).hexdigest()
        if h not in fait: fait[h] = rendre(J + p, mot); uniques.append(p)
        for lang in ('en', 'fr'):
            d = os.path.join(IMG, 'a-valider', lang, p); os.makedirs(os.path.dirname(d), exist_ok=True); fait[h][lang].save(d)
    print(len(cibles), 'textures,', len(fait), 'rendus uniques')
    pl = Image.new('RGBA', (660 * 3 + 20, 270 * len(uniques)), (70, 70, 70, 255))
    for i, p in enumerate(uniques):
        for j, x in enumerate(('jp', 'a-valider/en', 'a-valider/fr')): pl.alpha_composite(Image.open(os.path.join(IMG, x, p)).convert('RGBA'), (j * 670, i * 270))
    pl.convert('RGB').save(os.path.join(IMG, 'a-valider', 'planche_ouinon.png'))
