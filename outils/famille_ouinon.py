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
ANNEAU_INT = 31   # bord interieur du 2e cadre
YMIR = 186   # ligne sous le nouveau mot
ANNEAU = 38   # epaisseur des deux cadres emboites des gros boutons (px)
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
def masque_texte(o, k):
    """Pixels du texte d'un gros bouton : ecart entre l'original et un flou median (lettres contrastees), dilate."""
    import numpy as np, cv2
    a = np.array(o.convert('RGB')).astype(np.int16); g = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    x0, y0, x1, y1 = GROS[k]; m = np.zeros(g.shape, np.uint8)
    z = g[y0:y1, x0:x1]; fond = cv2.medianBlur(z, 31)
    m[y0:y1, x0:x1] = (np.abs(z.astype(int) - fond) > 28).astype(np.uint8) * 255
    hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV)[y0:y1, x0:x1]
    m[y0:y1, x0:x1] |= ((hsv[..., 2] > 150)).astype(np.uint8) * 255      # lettres claires (argent, cuivre, cyan)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 25: m[lab == i] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return Image.fromarray(cv2.dilate(m, np.ones((11, 11), np.uint8)))
def remplir_doux(a, zone, grain=0.6, flou=3):
    """Remplit zone par interpolation (Telea a basse resolution) + grain releve sur la partie propre du fond."""
    import numpy as np, cv2
    rgb = a[..., :3].copy(); m = zone.astype(np.uint8) * 255; H, W = m.shape; k = 4
    pt = cv2.resize(rgb, (W // k, H // k), interpolation=cv2.INTER_AREA); mt = cv2.resize(m, (W // k, H // k), interpolation=cv2.INTER_NEAREST)
    lisse = cv2.resize(cv2.inpaint(pt, cv2.dilate(mt, np.ones((3, 3), np.uint8)), 6, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)
    lisse = cv2.GaussianBlur(lisse, (0, 0), flou)
    propre = (cv2.erode((a[..., 3] > 128).astype(np.uint8), np.ones((51, 51), np.uint8)) > 0) & ~zone
    hp = rgb.astype(np.float32) - cv2.GaussianBlur(rgb, (0, 0), 3).astype(np.float32)
    ech = hp[propre]; rng = np.random.default_rng(0)
    g = ech[rng.integers(0, len(ech), H * W)].reshape(H, W, 3) if len(ech) else 0
    rempli = np.clip(lisse.astype(np.float32) + grain * g, 0, 255).astype(np.uint8)
    out = a.copy(); out[zone, :3] = rempli[zone]
    return out
TML = 'H:/outils-trad/id8/travail/images/jp/Resource_TML_panel_TMLcstm010_panel_0%d_a_D8.efo/TMLcstm010_panel_0%d_a_D8.png'
def fond_logo(couleur):
    """Vrai fond du bouton droit (D stylise) pris dans TMLcstm010 (1 = orange, 3 = bleu) ; plaque SLOT (y 120-170) comblee en douceur."""
    import numpy as np
    k = 1 if couleur == 'orange' else 3
    a = np.array(Image.open(TML % (k, k)).convert('RGBA'))[:260, 262:516].copy()
    zone = np.zeros(a.shape[:2], bool); zone[118:172, 30:224] = True
    zone &= np.array(Image.fromarray(a[..., 3]).point(lambda v: 255 if v > 128 else 0)) > 0
    import cv2
    zone &= cv2.erode((a[..., 3] > 128).astype(np.uint8), np.ones((2 * ANNEAU_INT + 1,) * 2, np.uint8)) > 0
    zone[118:172] = cv2.erode((a[..., 3] > 128).astype(np.uint8), np.ones((2 * ANNEAU_INT + 1,) * 2, np.uint8))[118:172] > 0
    return remplir_doux(a, zone)
def couleur_fond(o, cx0):
    """orange / bleu / autre selon la teinte du haut du fond (zone intacte)."""
    import numpy as np, cv2
    z = np.array(o.convert('RGB'))[30:70, cx0 + 60:cx0 + 200]; h = cv2.cvtColor(z, cv2.COLOR_RGB2HSV)
    sat = h[..., 1] > 120
    if sat.mean() < 0.3: return 'autre'
    t = np.median(h[..., 0][sat])
    return 'orange' if t < 25 else ('bleu' if 95 < t < 130 else 'autre')
def lettres_large(o, cx0, cx1):
    """Zone des lettres d'origine (YES/NO + japonais) d'un gros bouton, dilatee : rectangle englobant le masque des lettres."""
    import numpy as np
    m = np.array(masque_texte(o, 0 if cx0 == 0 else 1).crop((cx0, 0, cx1, 260))) > 0
    return m
PIECE = ((137, 98), (108, 128), -16)   # ellipse de la piece D Coin dans un gros bouton (centre, axes, angle), coord. du bouton
def finir_piece(a, zone):
    """Comble zone en finissant la piece : dedans l'ellipse rempli depuis la piece seule, dehors depuis le fond seul ; degrade doux + leger grain."""
    import numpy as np, cv2
    el = np.zeros(a.shape[:2], np.uint8); cv2.ellipse(el, PIECE, 1, -1); el = el > 0
    out = a.copy()
    for dedans in (True, False):
        partie = el if dedans else ~el
        autre = ~partie
        z = zone & partie
        if not z.any(): continue
        # on masque aussi l'autre cote pour que le remplissage ne prenne que les bons pixels
        r = remplir_doux(a, zone | autre, grain=0.12, flou=6)
        out[z] = r[z]
    # bord de la piece adouci dans la zone refaite
    bord = cv2.morphologyEx(el.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    flou = cv2.GaussianBlur(out, (0, 0), 1.2); sel = bord & zone
    out[sel] = flou[sel]
    return out
STD = 'H:/outils-trad/id8/travail/images/jp/JP_LICupdt050_a_D8.abr/CMN_select_panel_yes_n_D8.png'
ICONE = 'H:/outils-trad/id8/travail/images/jp/JP_CINmain_a_D8.abr/CINmain010_select_a_D8.png'
def piece_complete(a, cx0):
    """Piece D Coin entiere (icone propre de CINmain010, x2), alignee sur la piece du bouton ; recoloree d'apres sa partie visible.
    Renvoie (rgb, alpha) a la taille du bouton."""
    import numpy as np, cv2
    ic = np.array(Image.open(ICONE).convert('RGBA')).astype(np.float32)
    ox, oy = (428, 476) if cx0 == 0 else (429, 476)        # correspondance (gabarit y38-80) trouvee par recherche
    gx, gy = (108, 38) if cx0 == 0 else (370 - 262, 38)
    H, W = a.shape[:2]
    M = np.float32([[0.5, 0, ox - gx * 0.5], [0, 0.5, oy - gy * 0.5]])   # bouton -> icone
    Mi = cv2.invertAffineTransform(M)
    big = cv2.warpAffine(ic, Mi, (W, H), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    rgb, al = big[..., :3], np.clip(big[..., 3], 0, 255)
    # le halo blanc de l'icone (lueur) n'est pas la piece : ne garder que la piece (sature / pas blanc)
    hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    al = al * ((hsv[..., 1] > 40) | (hsv[..., 2] < 200))
    al = cv2.GaussianBlur((al > 128).astype(np.float32), (0, 0), 0.8)
    vis = (al > 0.9)[..., None].repeat(3, -1)
    # recoloration : stats de la piece visible (haut, y<80) vs icone au meme endroit
    zone = np.zeros((H, W), bool); zone[35:82] = True; zone &= al > 0.9
    src = rgb[zone]; dst = a[..., :3].astype(np.float32)[zone]
    if len(src) > 50:
        rgb = (rgb - src.mean(0)) / (src.std(0) + 1e-3) * dst.std(0) + dst.mean(0)
    return np.clip(rgb, 0, 255), al
def finir_piece2(a, zone, cx0):
    import numpy as np, cv2
    rgb, al = piece_complete(a, cx0)
    sur = al > 0.5
    dedans = cv2.erode((a[..., 3] > 128).astype(np.uint8), np.ones((2 * 30 + 1,) * 2, np.uint8)) > 0
    # degrade : couleur par colonne relevee sur le fond propre (y 50-90, hors piece), tres lissee, assombrie vers le bas
    H, W = zone.shape; ref = np.zeros((W, 3)); poids = np.zeros(W)
    el = np.zeros((H, W), np.uint8); cv2.ellipse(el, PIECE, 1, -1); el = cv2.dilate(el, np.ones((25, 25), np.uint8)) > 0
    for y in range(45, 82):                                # au-dessus du texte d'origine
        ok = dedans[y] & ~sur[y] & ~el[y]
        ref[ok] += a[y, ok, :3]; poids[ok] += 1
    xs = np.nonzero(poids)[0]
    ref = np.stack([np.interp(np.arange(W), xs, ref[xs, k] / poids[xs]) for k in range(3)], 1)
    ref = cv2.GaussianBlur(ref[None].astype(np.float32), (0, 0), 18)[0]
    ombre = np.clip(1.0 - 0.35 * np.clip((np.arange(H) - 90) / 140.0, 0, 1), 0, 1)
    fond = a.copy().astype(np.float32)
    fond[..., :3] = ref[None, :, :] * ombre[:, None, None]
    hp = a[..., :3].astype(np.float32) - cv2.GaussianBlur(a[..., :3], (0, 0), 3).astype(np.float32)
    pr = dedans & ~sur & ~el; pr[82:] = False
    ech = hp[pr]; rng = np.random.default_rng(1)
    fond[..., :3] += 0.35 * ech[rng.integers(0, len(ech), H * W)].reshape(H, W, 3)
    fond = np.clip(fond, 0, 255).astype(np.uint8)
    out = a.copy()
    f = cv2.GaussianBlur(zone.astype(np.float32), (0, 0), 3)[..., None]   # jonction adoucie
    f = np.maximum(f, zone[..., None].astype(np.float32) * 0.0)
    out[..., :3] = (a[..., :3] * (1 - f) + fond[..., :3] * f).astype(np.uint8)
    m = al[..., None] * f
    out[..., :3] = (out[..., :3] * (1 - m) + rgb * m).astype(np.uint8)
    return out
def rendre(src, mot, lang):
    o = Image.open(src).convert('RGBA')
    e = o.copy()
    import numpy as np, cv2
    for (cx0, cx1), (x0, y0, x1, y1) in zip(((0, 262), (262, 516)), GROS):   # chaque bouton isole : LaMa ne recopie pas le voisin
        c = o.crop((cx0, 0, cx1, 260)); a = np.array(c)
        opaque = (a[..., 3] > 128).astype(np.uint8)
        interieur = cv2.erode(opaque, np.ones((2 * ANNEAU + 1, 2 * ANNEAU + 1), np.uint8))
        # 1) bas du cadre refait par symetrie verticale du haut (le texte japonais le recouvrait)
        ys, xs = np.nonzero(opaque); cy = (ys.min() + ys.max()) / 2.0
        base = a if 'panel_01' not in src else np.array(Image.open(STD).convert('RGBA').crop((cx0, 0, cx1, 260)))   # piece : cadre pris sur le bouton standard
        miroir = a.copy()
        for y in range(int(cy) + 1, a.shape[0]):
            ys_ = int(round(2 * cy - y))
            if 0 <= ys_ < a.shape[0]: miroir[y] = base[ys_]
        anneau_bas = (opaque > 0) & (interieur == 0)
        anneau_bas[:int(cy) + 1] = False
        if 'panel_01' not in src: anneau_bas[YMIR:] |= opaque[YMIR:] > 0   # sous le nouveau mot : tout le bas refait par symetrie (pas pour la piece)
        a[anneau_bas] = miroir[anneau_bas]
        cotes = (opaque > 0) & ~(cv2.erode(opaque, np.ones((2 * ANNEAU_INT + 1,) * 2, np.uint8)) > 0)
        for y in range(92, 177):                           # cotes verticaux de l'octogone (y 88-176) : recopie de la ligne 90
            a[y, cotes[y]] = a[90, cotes[y]]
        # 2) interieur efface par LaMa (seulement dans la zone de texte, jamais le cadre)
        c = Image.fromarray(a, 'RGBA')
        lettres = np.array(masque_texte(o, 0 if cx0 == 0 else 1).crop((cx0, 0, cx1, 260))) > 0
        zone = cv2.erode(opaque, np.ones((2 * ANNEAU_INT + 1, 2 * ANNEAU_INT + 1), np.uint8)) > 0
        zone &= ~anneau_bas; zone[:66] = False
        coul = couleur_fond(o, cx0) if cx0 else 'autre'
        if 'panel_01' in src:                              # piece D Coin : on garde l'original, texte comble par un degrade doux
            piece = cv2.erode(opaque, np.ones((2 * ANNEAU_INT + 1,) * 2, np.uint8)) > 0
            piece = cv2.erode(opaque, np.ones((2 * 26 + 1,) * 2, np.uint8)) > 0        # jusqu'au biseau interieur
            zp = piece & (lettres_large(o, cx0, cx1) | (np.arange(a.shape[0])[:, None] >= 150))
            morceau = Image.fromarray(finir_piece2(a, zp, cx0), 'RGBA')
        elif coul in ('orange', 'bleu'):
            vrai = fond_logo(coul); a[opaque > 0] = vrai[opaque > 0]; morceau = Image.fromarray(a, 'RGBA')   # tout le bouton : meme cadre
        else:
            import fonds
            doux = remplir_doux(a, zone)
            rx = cx0 + 40
            pile = fonds.sources(src, (cx0, 0, cx1, 260), (rx, 25, rx + 180, 70), texte=(rx, 80, rx + 180, 235)) + [doux]
            large = cv2.erode(opaque, np.ones((2 * 20 + 1,) * 2, np.uint8)) > 0
            large &= ~anneau_bas; large[:60] = False
            morceau = Image.fromarray(fonds.composer(pile, doux, large), 'RGBA')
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
