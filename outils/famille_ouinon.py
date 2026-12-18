"""Famille OUI/NON : CMN_select_panel_yes/no et CNTmain020_T_panel_01/02 (atlas 660x260 : 2 gros boutons + 1 petit masque).
Un seul grand mot argente par bouton : YES/NO (en), OUI/NON (fr)."""
import os, sys, csv, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style
from PIL import Image
IMG = 'H:/outils-trad/id8/travail/images'
MOTS = {'yes': {'en': 'YES', 'fr': 'OUI'}, 'no': {'en': 'NO', 'fr': 'NON'}}
ARGENT = [(0, (255, 255, 255)), (0.45, (205, 210, 215)), (0.5, (120, 126, 132)), (0.75, (175, 180, 186)), (1, (240, 242, 245))]
GROS = [(28, 78, 228, 240), (288, 78, 488, 240)]       # zone de texte des 2 gros boutons (x0,y0,x1,y1)
PETIT = (535, 30, 640, 120)
def sorte(p):
    t = open(os.path.join(IMG, '..', '..', 'travail', 'images', 'tri.tsv'), encoding='utf-8')  # non utilise
def vider_petit(img, x0=516, y0=0, x1=660, y1=132):
    """Petit bouton (cadre blanc octogonal sur noir) : garde le cadre (plus grosse composante blanche), met le reste de l'interieur en noir."""
    import numpy as np, cv2
    a = np.array(img); z = a[y0:y1, x0:x1]
    z[65:130] = z[0:65][::-1]          # octogone symetrique (cadre y 9..120) : le bas est refait depuis le haut, propre
    z[130:] = z[129]
    lum = z[..., :3].mean(2) * (z[..., 3] / 255.0)
    n, lab, st, _ = cv2.connectedComponentsWithStats((lum > 60).astype(np.uint8))
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_WIDTH] * st[1:, cv2.CC_STAT_HEIGHT]))
    cadre = (lab == k).astype(np.uint8)
    z[(lum > 60) & (lab != k)] = (0, 0, 0, 255)
    pts = cv2.findNonZero(cadre); hull = cv2.convexHull(pts); dedans = np.zeros_like(cadre); cv2.fillPoly(dedans, [hull], 1)
    interieur = cv2.erode(dedans, np.ones((21, 21), np.uint8))   # anneau de ~10 px = cadre double
    noir = interieur > 0
    z[noir, :3] = 0; z[noir, 3] = 255
    a[y0:y1, x0:x1] = z; img.paste(Image.fromarray(a))
def rendre(src, mot, lang):
    o = Image.open(src).convert('RGBA')
    e = o.copy()
    for (cx0, cx1), (x0, y0, x1, y1) in zip(((0, 262), (262, 516)), GROS):   # chaque bouton isole : LaMa ne recopie pas le voisin
        morceau = style.effacer(o.crop((cx0, 0, cx1, 260)), [(x0 - cx0, y0, x1 - cx0, y1)])
        e.paste(morceau, (cx0, 0))
    vider_petit(e)
    f = style.police('rodin', 120)
    for k, (x0, y0, x1, y1) in enumerate(GROS):
        liseret = (150, 90, 70, 255) if k == 0 else (40, 150, 190, 255)
        c = style.calque(style.masque_txt(mot, f, 0.18), ARGENT, [(9, (20, 20, 24, 255)), (5, liseret), (2, (25, 25, 30, 255))], ombre=(4, 6, 4, 0.8))
        style.poser_centre(e, style.ajuster(c, (x1 - x0) * 0.92, (y1 - y0) * 0.52), (x0 + x1) / 2, 150)
    x0, y0, x1, y1 = PETIT
    c = style.calque(style.masque_txt(mot, f, 0.18), [(0, (255, 255, 255)), (1, (255, 255, 255))], [(8, (0, 0, 0, 255))])
    style.poser_centre(e, style.ajuster(c, 88, 44), 587, 78)
    return e
if __name__ == '__main__':
    tri = [x['png'] for x in csv.DictReader(open(os.path.join(IMG, 'tri.tsv'), encoding='utf-8'), delimiter='\t')]
    cibles = [p for p in tri if any(k in p for k in ('CMN_select_panel_yes', 'CMN_select_panel_no', 'CNTmain020_T_panel_01', 'CNTmain020_T_panel_02'))]
    fait = {}
    for p in cibles:
        mot = 'yes' if ('_yes_' in p or 'panel_01' in p) else 'no'
        h = hashlib.md5(open(os.path.join(IMG, 'jp', p), 'rb').read()).hexdigest()
        for lang in ('en', 'fr'):
            d = os.path.join(IMG, 'a-valider', lang, p); os.makedirs(os.path.dirname(d), exist_ok=True)
            if (h, lang) not in fait: fait[(h, lang)] = rendre(os.path.join(IMG, 'jp', p), MOTS[mot][lang], lang)
            fait[(h, lang)].save(d)
    print(len(cibles), 'textures,', len(fait), 'rendus uniques')
    # planche : jp | en | fr pour chaque rendu unique
    vus = []; rows = []
    for p in cibles:
        h = hashlib.md5(open(os.path.join(IMG, 'jp', p), 'rb').read()).hexdigest()
        if h in vus: continue
        vus.append(h); rows.append([Image.open(os.path.join(IMG, x, p)).convert('RGBA') for x in ('jp', 'a-valider/en', 'a-valider/fr')])
    W = 660 * 3 + 20; H = sum(260 + 10 for _ in rows)
    pl = Image.new('RGBA', (W, H), (70, 70, 70, 255)); y = 0
    for r in rows:
        for i, im in enumerate(r): pl.alpha_composite(im, (i * 670, y))
        y += 270
    pl.convert('RGB').save(os.path.join(IMG, 'planche_ouinon.png'))
