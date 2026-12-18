"""Famille « continuer » (CNT_panel_*) : boutons octogonaux a photo de fond.
Fond : photo d'origine, texte efface par LaMa (bouton isole, masque = lettres) ; cadre vide du jeu repose par-dessus ; titre + sous-titre."""
import os, sys, csv, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
import style
from famille_ouinon2 import J, IMG, KDS, CADRE, np_
TXT = {x['texture']: x for x in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'traductions', 'images', 'continuer.tsv'), encoding='utf-8'), delimiter='\t')}
def lettres(b):
    """Masque des lettres (titre metallique + sous-titre blanc + contours sombres) dans un bouton isole."""
    a = np.array(b.convert('RGB')); hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    clair = (hsv[..., 2] > 170) & (hsv[..., 1] < 90)
    cyan = (hsv[..., 0] > 80) & (hsv[..., 0] < 105) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
    cuivre = (hsv[..., 0] < 20) & (hsv[..., 1] > 60) & (hsv[..., 2] > 140)
    m = (clair | cyan | cuivre).astype(np.uint8)
    inter = cv2.erode((np.array(b)[..., 3] > 128).astype(np.uint8), np.ones((51, 51), np.uint8))
    m &= inter
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    return cv2.dilate(m, np.ones((11, 11), np.uint8)) > 0
def titre(txt, couleur):
    f = style.police('rodin', 120)
    deg = [(0, (255, 255, 255)), (0.45, (215, 225, 232)), (0.55, (150, 160, 170)), (1, (235, 240, 245))]
    lis = (40, 150, 190, 255) if couleur == 'cyan' else (150, 90, 70, 255)
    return style.calque(style.masque_txt(txt, f, 0.15), deg, [(8, (15, 15, 20, 255)), (5, lis), (2, (20, 20, 25, 255))], ombre=(3, 5, 3, 0.8))
def sous_titre(txt):
    f = style.police('rodin', 60)
    return style.calque(style.masque_txt(txt, f, 0.12), [(0, (255, 255, 255)), (1, (225, 230, 235))], [(5, (10, 10, 15, 255))], ombre=(2, 3, 2, 0.7))
def bouton(o, k, tt, st):
    b = o.crop((k * 262, 0, k * 262 + 262, 260))
    inter = cv2.erode((np.array(b)[..., 3] > 128).astype(np.uint8), np.ones((41, 41), np.uint8)) > 0
    bandes = np.zeros((260, 262), bool); bandes[40:122] = True; bandes[128:214] = True
    m = (inter & bandes) | lettres(b)
    e = style.effacer(b, [(0, 0, 262, 260)], masque=Image.fromarray(m.astype(np.uint8) * 255), passes=2, echelle=2)
    e.alpha_composite(CADRE['cuivre' if k == 0 else 'cyan'])
    c = titre(tt, 'cuivre' if k == 0 else 'cyan'); style.poser_centre(e, style.ajuster(c, 252, 80), 131, 86)
    mots = st.split(); best = None
    for i in range(1, len(mots)):                         # sous-titre sur 2 lignes equilibrees, comme l'original
        l1, l2 = ' '.join(mots[:i]), ' '.join(mots[i:]); d = abs(len(l1) - len(l2))
        if best is None or d < best[0]: best = (d, l1, l2)
    lignes = [best[1], best[2]] if best and len(st) > 14 else [st]
    cs = [sous_titre(l) for l in lignes]
    k_ = min(min(186 / c.width, 32 / c.height, 1.0) for c in cs)        # meme echelle pour toutes les lignes
    for j, c in enumerate(cs):
        c = c.resize((max(1, int(c.width * k_)), max(1, int(c.height * k_))), Image.LANCZOS)
        style.poser_centre(e, c, 131, 168 if len(cs) == 1 else 152 + j * 34)
    return e
if __name__ == '__main__':
    noms = sys.argv[1:] or list(TXT)
    idx = [x for x in csv.DictReader(open(os.path.join(IMG, 'index.tsv'), encoding='utf-8'), delimiter='\t') if x['texture'] in noms]
    vus = {}; rows = []
    for x in idx:
        p = x['png']; h = hashlib.md5(open(J + p, 'rb').read()).hexdigest(); t = TXT[x['texture']]
        if h not in vus:
            o = Image.open(J + p).convert('RGBA'); vus[h] = {}
            for lang in ('en', 'fr'):
                e = o.copy()
                for k in (0, 1):
                    nb = bouton(o, k, t[lang + '_titre'], t[lang + '_sous_titre'])
                    e.paste(Image.new('RGBA', (262, 260)), (k * 262, 0)); e.alpha_composite(nb, (k * 262, 0))
                vus[h][lang] = e
            rows.append(p)
        for lang in ('en', 'fr'):
            d = os.path.join(IMG, 'a-valider', lang, p); os.makedirs(os.path.dirname(d), exist_ok=True); vus[h][lang].save(d)
    pl = Image.new('RGBA', (524 * 3 + 20, 270 * len(rows)), (70, 70, 70, 255))
    for i, p in enumerate(rows):
        for j, x in enumerate(('jp', 'a-valider/en', 'a-valider/fr')): pl.alpha_composite(Image.open(os.path.join(IMG, x, p)).convert('RGBA').crop((0, 0, 524, 260)), (j * 534, i * 270))
    pl.convert('RGB').save(os.path.join(IMG, 'a-valider', 'planche_continuer.png')); print(len(rows), 'rendus')
