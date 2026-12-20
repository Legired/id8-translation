"""Story mode (KDS): episode panels, chapter numbers, rank badges.
Episode panels: all 16 have the same frame and almost the same dark background; under the letters the background is rebuilt from the panels that show it (no guessing)."""
import numpy as np, cv2, sys
from PIL import Image
import lettrage as L, famille_modes as fm
from famille_boutons import mot as capitales
from famille_conseils import poser
arr, img, SS = L.arr, L.img, L.SS; NOM = 'KDSmain010_select_ep_%02d_n_D8'
EP = {1: (('AKINA', 'SPEED STARS'),) * 2, 2: (('MYOGI', 'NIGHT KIDS'),) * 2, 3: (('AKAGI', 'RED SUNS'),) * 2, 4: (('EMPEROR',),) * 2, 5: (('SEVEN STAR', 'LEAF'),) * 2, 6: (('TODO', 'SCHOOL'), ('ÉCOLE', 'TODO')), 7: (('N-W SAITAMA', 'ALLIANCE'), ('ALLIANCE', 'SAITAMA N-O')),
    8: (('LAN EVO', 'CREW'), ('LES GARS', 'EN LAN EVO')), 9: (('PURPLE', 'SHADOW'),) * 2, 10: (('FAKE', 'PROJECT D'), ('FAUX', 'PROJET D')), 11: (('TEAM', '246'),) * 2, 12: (('R.T.', 'KATAGIRI S.V.'),) * 2, 13: (('TEAM', 'SPIRAL'),) * 2, 14: (('SIDE', 'WINDER'),) * 2, 15: (('FUJIWARA', 'TOFU SHOP'), ('TOFU', 'FUJIWARA')), 16: (('INFINITY', 'RANK'), ('RANG', 'INFINITY'))}
P = None
def panneaux():
    global P
    if P is None: P = np.stack([arr(L.charger(NOM % i)) for i in range(1, 17)])
    return P
def lettres(z, seuil): return cv2.dilate((z[..., :3].min(-1) > seuil).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
def propre(n, b, seuil):
    """The box b of panel n without its letters, from the other panels."""
    x0, y0, x1, y1 = b; Z = panneaux()[:, y0:y1, x0:x1]; F = np.stack([lettres(z, seuil) for z in Z]); N = np.where(F[..., None], np.nan, Z)
    with np.errstate(all='ignore'): import warnings; warnings.simplefilter('ignore'); m = np.nanmedian(N, 0)
    m = np.where(np.isnan(m), np.percentile(Z, 10, 0), m); z = Z[n - 1]; w = cv2.GaussianBlur(F[n - 1].astype(np.float32), (0, 0), 1.5)[..., None]; w = np.maximum(w, F[n - 1][..., None]); return z * (1 - w) + m * w
CLAIR = [((0, 0, 0, 110), 5, 2, 2), ((20, 40, 48, 255), 2, 0, 0), (((255, 255, 255, 255), (238, 242, 238, 255), (170, 196, 200, 255), (250, 250, 240, 255)), 0, 0, 0)]
SOMBRE = [((0, 0, 0, 120), 5, 2, 2), ((8, 14, 16, 255), 2, 0, 0), (((142, 160, 164, 255), (112, 130, 134, 255), (72, 92, 98, 255), (125, 142, 146, 255)), 0, 0, 0)]
LUEUR = [((255, 255, 255, 60), 2.2, 0, 0), ((255, 255, 255, 110), 1.1, 0, 0), ((255, 255, 255, 255), 0, 0, 0)]
def mots(a, lignes, b, plat, h1, h2):
    """One or two lines in the box b, serif italics, the longer one filling the width."""
    x0, y0, x1, y1 = b; H = y1 - y0; hs = [h1] if len(lignes) == 1 else [h2, h2]; e = (H - sum(hs)) / (len(hs) + 1)
    for i, t in enumerate(lignes):
        h = hs[i]; m, acc = L.masque(t, h, 'serif', 0.22); large = (x1 - x0) * SS; r = min(1.12, large / m.width)
        if r < 0.72: h *= max(r / 0.72, 0.8); m, acc = L.masque(t, h, 'serif', 0.22); r = min(1, large / m.width)
        m = m.resize((round(m.width * r), m.height), Image.LANCZOS); X = x0 + (x1 - x0 - m.width / SS) * (0.5 if len(lignes) == 1 else 0.3 if i == 0 else 0.7); Y = y0 + e * (i + 1) + sum(hs[:i]) + (hs[i] - h) / 2 - acc / SS + (3 if acc and not i else 0); poser(a, m, X, Y, h, acc, plat)
def episode(n):
    def f(im, k):
        a = arr(im)
        for dy, s, c in ((0, 88, SOMBRE), (150, 165, CLAIR)): b = (24, 24 + dy, 256, 127 + dy); a[b[1]:b[3], b[0]:b[2]] = propre(n, b, s); mots(a, EP[n][k], (34, 27 + dy, 248, 125 + dy), c, 46, 37)
        b = (13, 313, 127, 366); Z = panneaux()[:, b[1]:b[3], b[0]:b[2]]; z = Z.min(0); z[6:-6, 5:-5, :3] = 0; a[b[1]:b[3], b[0]:b[2]] = z; mots(a, EP[n][k], (17, 315, 123, 364), LUEUR, 23, 18.5); return img(a)
    return f
def chapitres(im, k):
    """EP. 1 ... : metal letters of the octagon buttons, one copper and one cyan per row."""
    e = Image.new('RGBA', im.size); o = arr(im); ys = [(y, y + 60) for y in range(105, 1160, 90)]
    for n, (y, _) in enumerate(ys):
        t = ('EPISODE %d', 'ÉPISODE %d')[k] % (n + 1) if n < 9 else (('FINALE', 'STREET LEGENDS', 'VS BUNTA'), ('FINAL', 'LÉGENDES', 'DÉFI BUNTA'))[k][n - 9]
        for x, c in ((14, 'cuivre'), (222, 'cyan')): d = Image.new('RGBA', (260, 260)); b = (6, 100, 182, 152); fm.metal(d, capitales(t, b, 'rodin', 4), b, c, 4); d = d.crop((0, 90, 194, 162)); e.paste(d, (x - 2, y - 5))
    return e
RG = (('ELITE', 'ÉLITE'), ('1ST', '1RE'), ('2ND', '2E')); BB = ('VS BUNTA', 'BUNTA')
ARGENT, OR, BRONZE, VERT, ROUGE = (((255, 255, 255), (170, 190, 190)), ((255, 250, 170), (215, 165, 30)), ((255, 170, 90), (200, 60, 20)), ((150, 185, 180), (70, 100, 96)), ((150, 30, 25), (50, 8, 8)))
def badge(a, b, mot, coul, fond, bord=(0, 0, 0)):
    """Rank badge b: the swoosh keeps its outline, inside a plain plate fond (top, bottom) with the brush word on it."""
    x0, y0, x1, y1 = b; z = a[y0:y1, x0:x1]; d = cv2.distanceTransform((z[..., 3] > 215).astype(np.uint8), cv2.DIST_L2, 5); t = np.linspace(0, 1, y1 - y0)[:, None, None]; w = np.clip((d - 2) / 2, 0, 1)[..., None]
    z[..., :3] = z[..., :3] * (1 - w) + (np.array(fond[0], float) * (1 - t) + np.array(fond[1], float) * t) * w; h = (y1 - y0) * 0.6; m, acc = L.masque(mot, h, 'pinceau', 0, 1.4); m = m.resize((round(m.width * min(1.15, (x1 - x0 - 14) * SS / m.width)), m.height), Image.LANCZOS)
    poser(a, m, (x0 + x1 - m.width / SS) / 2, max(y0 + 1, (y0 + y1 - h) / 2 + (3 if acc else 0) - acc / SS), h, acc, [((*bord, 120), 2.5, 1, 1), ((*bord, 255), 1.3, 0, 0), (tuple((*c, 255) for c in coul), 0, 0, 0)])
def badges(l):
    def f(im, k):
        a = arr(im)
        for b, n, *c in l: badge(a, b, n[k], *c)
        return img(a)
    return f
NUIT, BRUN, SANG, BLANC = ((20, 34, 36), (6, 10, 12)), ((62, 44, 12), (18, 12, 4)), ((56, 14, 8), (16, 4, 2)), ((250, 250, 246), (205, 208, 208))
def rangs_lueur(im, k):
    a = arr(badges([((10, 6, 182, 70), RG[0], ARGENT, NUIT), ((24, 92, 162, 148), RG[1], OR, BRUN), ((32, 174, 156, 226), RG[2], BRONZE, SANG)])(im, k))
    for (x0, y0, x1, y1), (u0, v0), c in (((10, 6, 182, 70), (204, 6), (232, 232, 240)), ((24, 92, 162, 148), (214, 92), (240, 225, 90)), ((32, 174, 156, 226), (222, 174), (235, 90, 60))):
        z = a[y0:y1, x0:x1]; q = a[v0:v0 + y1 - y0, u0:u0 + x1 - x0]; l = z[..., :3].max(-1); q[..., :3] = c; q[..., 3] = cv2.GaussianBlur(z[..., 3] / 255 * (70 + np.clip(l, 0, 255) * 0.55), (0, 0), 0.7)
    return img(a)
R = {NOM % n: episode(n) for n in EP}; R['KDSmain010_select_st_num_n_D8'] = chapitres
R['KDSmain010_select_ep_icon_n_D8'] = badges([((6, 148, 114, 202), RG[0], ARGENT, NUIT), ((126, 148, 234, 202), RG[0], ROUGE, BLANC, (255, 255, 255)), ((8, 218, 112, 270), BB, VERT, NUIT), ((128, 218, 232, 270), BB, ROUGE, BLANC, (255, 255, 255))])
R['KDSmain010_select_st_base_n_D8'] = badges([((402, 266, 532, 318), RG[0], ARGENT, NUIT), ((408, 332, 528, 382), RG[1], OR, BRUN), ((414, 400, 520, 446), RG[2], BRONZE, SANG)]); R['KDSmain010_select_st_rank_n_D8'] = rangs_lueur
if __name__ == '__main__': L.produire(R, 'story', sys.argv[1:])
