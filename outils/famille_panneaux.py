"""Select panels: Kanto Project files (two faces, name of the area at the top left), tall course panels of the national battle (ZENmain010)."""
import numpy as np, cv2, sys
from PIL import Image
import lettrage as L, famille_modes as fm
from famille_boutons import lisse, M0
from famille_conseils import poser
from famille_hud import COURSES
arr, img, SS = L.arr, L.img, L.SS; NOM = 'XRKmain010_panel_%02d_a_D8'
ZONES = [('GUNMA', 'AREA'), ('TOCHIGI', 'AREA'), ('SAITAMA', 'AREA'), ('IBARAKI', 'AREA'), ('KANAGAWA', 'AREA'), ('FINAL', 'BATTLE')], [('ZONE', 'GUNMA'), ('ZONE', 'TOCHIGI'), ('ZONE', 'SAITAMA'), ('ZONE', 'IBARAKI'), ('ZONE', 'KANAGAWA'), ('DUEL', 'FINAL')]
def deux_lignes(l, k, z):
    """Mask 260 x 260 of the two brush lines at the top left."""
    from famille_boutons import mot as m; hs = ((8, 16, 150, 58), (34, 52, 138, 84)) if k == 0 or z == 5 else ((34, 12, 130, 44), (8, 42, 150, 82)); return Image.fromarray(np.maximum(*[np.array(m(t, b, 'pinceau', 3)) for t, b in zip(l, hs)])), (8, 14, 150, 84)
def fichier(n, z):
    def f(im, k):
        e = im.copy(); T = 260; m, b = deux_lignes(ZONES[k][z], k, z); q = arr(im.crop((T, T, 2 * T, 2 * T))); boite = (slice(4, 90), slice(4, 205 if z == 5 else 162)); noir = np.zeros((T, T), np.uint8); l = q[..., :3].max(-1); blanc = (l > 60).astype(np.uint8); plein = cv2.morphologyEx(blanc, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        cad = arr(M0.resize((256, 256), Image.LANCZOS)); noir[boite] = ((plein > 0) & (l < 150))[boite]; ma = cv2.dilate(noir, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0; ma &= (np.arange(T)[:, None] < 92)
        for (x, y), c in (((0, 0), 'cuivre'), ((T, 0), 'cyan'), ((0, T), 'cuivre')):
            cell = im.crop((x, y, x + T, y + T)); p = lisse(cell, ma); d = arr(cell); F = arr(fm.cadre(c, T) if not isinstance(fm.cadre(c, T), np.ndarray) else img(fm.cadre(c, T)))
            oct_ = cv2.morphologyEx((F[..., 3] > 128).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); dedans = np.zeros((T + 2, T + 2), np.uint8); g = oct_.copy(); cv2.floodFill(g, dedans, (0, 0), 2); inter = g != 2
            dehors = arr(Image.new('RGBA', (T, T))); ombre = cv2.GaussianBlur(inter.astype(np.float32), (0, 0), 4) * 200; dehors[..., 3] = np.roll(ombre, (2, 2), (0, 1)); v = np.where(inter[..., None], p, dehors); v = img(v); v.alpha_composite(img(F)); d[ma] = arr(v)[ma]; d = img(d); fm.metal(d, m, b, c, 3); e.paste(d, (x, y))
        if z == 5:      # the third character stands in front of the hair: copper = the cyan picture in grey, silhouette = filled
            g = arr(e); w = np.zeros((T, T), np.float32); w[40:68, 154:200] = 1; w = cv2.GaussianBlur(w, (0, 0), 2)[..., None]; g[:T, :T, :3] = g[:T, :T, :3] * (1 - w) + g[:T, T:2 * T, :3].mean(-1, keepdims=True) * (0.95, 0.9, 0.86) * w; B = (slice(T + 38, T + 70), slice(152, 202)); g[B] = np.median(g[T + 72:T + 76, 160:196], (0, 1)); e = img(g)
        M = arr(M0.resize((T, T), Image.LANCZOS)); r = q.copy(); r[ma, :3] = np.where(M[ma, 3:] > 0, M[ma, :3], 0); r[ma, 3] = 255; r = img(r); r = fm.masque(r, m, 3); e.paste(r, (T, T)); return e
    return f
P = None
def colonnes():
    global P
    if P is None: P = np.stack([arr(L.charger('ZENmain010_panel_%02d_n_D8' % n)) for n in range(1, 17)])
    return P
VERRE = {'cuivre': [((120, 50, 10, 60), 7, 0, 0), ((150, 70, 20, 90), 4.5, 0, 0), ((196, 140, 112, 255), 2.2, 0, 0), (((30, 12, 12, 255), (95, 55, 58, 255), (20, 6, 6, 255)), 0, 0, 0)], 'cyan': [((0, 190, 220, 80), 7, 0, 0), ((20, 220, 240, 130), 4.5, 0, 0), ((250, 255, 255, 255), 2.2, 0, 0), (((4, 30, 44, 255), (60, 170, 185, 255), (4, 40, 56, 255)), 0, 0, 0)]}
MASQUE = [((255, 255, 255, 60), 4, 0, 0), ((255, 255, 255, 130), 2.5, 0, 0), ((255, 255, 255, 255), 1.3, 0, 0), ((130, 130, 130, 255), 0, 0, 0)]
def vertical(a, mot, xc, y0, y1, h, plat, police='pinceau'):
    """Word from top to bottom, turned a quarter, like on the back of a book; xc = middle of the column."""
    r = np.rot90(a, 1).copy(); yc = r.shape[0] - xc; m, acc = L.masque(mot, h, police, 0 if police == 'pinceau' else 0.15, 1.35); m = m.resize((round(m.width * min(1.1, (y1 - y0) * SS / m.width)), m.height), Image.LANCZOS)
    poser(r, m, (y0 + y1 - m.width / SS) / 2, yc - h / 2 - acc / SS + (2 if acc else 0), h, acc, plat); a[:] = np.rot90(r, -1)
def tranche(en, fr):
    """Tall panel: black at the top (read in the 16 panels), photo of the course at the bottom, filled under the letters."""
    def f(im, k):
        a = arr(im); Z = colonnes(); q = a[:142, 201:253, :3].max(-1); g = np.zeros(q.shape, np.uint8); g[18:122, 14:40] = q[18:122, 14:40] > 50; bas = 2 * max(np.where((q[:108, 18:36] > 110).any(1))[0]) + 8; g = cv2.resize(g, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
        for x0, c in ((0, 'cuivre'), (100, 'cyan')):
            y0, y1, u, v = 34, 250, x0 + 25, x0 + 76; z = a[y0:y1, u:v]; noir = np.percentile(Z[:, y0:y1, u:v], 15, 0); G = cv2.dilate(g[y0:y1, 25:76], np.ones((9, 9), np.uint8)); G[bas - y0:] = 0; p = cv2.inpaint(np.clip(z[..., :3], 0, 255).astype(np.uint8), G, 5, cv2.INPAINT_TELEA).astype(np.float32); p = np.where(G[..., None] > 0, cv2.GaussianBlur(p, (0, 0), 3), p)
            t = np.clip((np.arange(y0, y1) - 125) / 45, 0, 1)[:, None, None]; b = np.where(G[..., None] > 0, noir[..., :3] * (1 - t) + p * t, z[..., :3]); z[..., :3] = b; vertical(a, (en, fr)[k], x0 + 50, 40, 186, 33, VERRE[c])
        M = np.percentile(Z[:, :142, 201:253], 10, 0); M[24:116, 15:39, :3] = 0; a[:142, 201:253] = M; vertical(a, (en, fr)[k], 227, 22, 94, 16, MASQUE); return img(a)
    return f
R = {NOM % n: fichier(n, z) for z, l in enumerate((range(1, 7), range(7, 10), range(10, 14), (14,), range(15, 19), (19,))) for n in l}
for i, c in enumerate(('akinako', 'usui', 'myogi', 'akagi', 'akina', 'iroha', 'hakone', 'tsukuba', 'sadamine', 'tsuchisaka', 'momiji', 'happo', 'nana', 'nagao', 'tsubaki', 'neige')): R['ZENmain010_panel_%02d_n_D8' % (i + 1)] = tranche(*COURSES[c])
def vers_match(im, k):
    a = arr(L.appliquer(im, [((x, 34, x + 46, 244), None, None) for x in (28, 128)], k)); t = ('FIND A MATCH', 'TROUVER UN DUEL')[k]
    for x0 in (0, 100):
        z = a[40:240, x0 + 27:x0 + 74]; l = z[..., :3].mean(-1); G = cv2.dilate((l < np.median(l) - 45).astype(np.uint8), np.ones((7, 7), np.uint8)); G[:14] = 0; G[188:] = 0; p = cv2.inpaint(np.clip(z[..., :3], 0, 255).astype(np.uint8), G, 5, cv2.INPAINT_TELEA).astype(np.float32); z[..., :3] = np.where(G[..., None] > 0, cv2.GaussianBlur(p, (0, 0), 3), p)
        vertical(a, t, x0 + 50, 50, 230, 25, [((255, 255, 255, 120), 2, 0, 0), ((24, 8, 8, 255) if not x0 else ((10, 45, 60, 255), (25, 110, 130, 255), (8, 40, 55, 255)), 0, 0, 0)], 'rodin')
    a[24:118, 215:239, :3] = 0; vertical(a, t, 227, 27, 115, 12, MASQUE[:2] + [((0, 0, 0, 255), 0, 0, 0)], 'rodin'); m = a[24:118, 215:239]; m[..., :3] = np.maximum(m[..., :3], 0); return img(a)
R['ZENmain010_panel_00_n_D8'] = vers_match
G = dict(fond='grain', plancher=0.5); R['ZENmain010_panel_parts_n_D8'] = [((32, 230, 68, 264), 'LOCK', 'LOCK', dict(face=lambda z: np.pad(np.ones((z.shape[0] - 20, z.shape[1] - 8), bool), ((10, 10), (4, 4))), fond='grain', plat=[((255, 225, 150, 150), 0.6, 1, 1), ((52, 34, 10, 235), 0, 0, 0)], plancher=0.5))]
PIL = dict(fond='h', plancher=0.5, haut=0.9); SA = dict(face='sombre', fond='grain', plancher=0.5, ita=0.2)
DHA, DHP, HCA, HCP = ('DOWNHILL ACE', 'AS DE LA DESCENTE'), ('DOWNHILL / CCW / OUTBOUND', 'DESCENTE / GAUCHE / ALLER'), ('HILLCLIMB ACE', 'AS DE LA MONTÉE'), ('UPHILL / CW / INBOUND / REVERSE', 'MONTÉE / DROITE / RETOUR / INVERSE')
R['XRSmain030_panel_n_D8'] = [((152, 89, 306, 108), *DHA, SA), ((200, 111, 400, 129), *DHP, dict(PIL, large=190)), ((146, 268, 314, 288), *HCA, SA), ((200, 291, 400, 309), *HCP, dict(PIL, large=194)), ((76, 404, 154, 415), *DHA, dict(SA, fond='h')), ((100, 415, 200, 425), *DHP, dict(PIL, large=96)), ((312, 404, 398, 415), *HCA, dict(SA, fond='h')), ((338, 415, 440, 425), *HCP, dict(PIL, large=96))]
ENCRE = [((0, 0, 0, 255), 0.3, 0, 0)]; GRIS = [((50, 50, 60, 255), 10, 0, 0), ((28, 28, 36, 255), 5.5, 0, 0), ((255, 255, 255, 255), 0, 0, 0), (((188, 186, 196, 255), (225, 223, 230, 255), (150, 148, 160, 255), (236, 236, 242, 255)), -1.8, 0, 0)]
def gratuit(a, t, cx=326, cy=187, R=52):
    """Round FREE sticker: the disc is rebuilt from its colour at each distance from the centre (read above and below the letters)."""
    Y, X = np.mgrid[130:245, 262:392]; d = np.hypot(X - cx, Y - cy); z = a[130:245, 262:392]; bon = (np.abs(Y - cy) > 33); q = z.copy(); haut = Y < cy
    for r in range(0, 64):
        c = (d >= r) & (d < r + 1)
        for m in (haut, ~haut):
            v = c & bon & m
            if v.any() and r > 33: q[c & m & ~bon] = np.median(z[v], 0)
    ref = {m: np.median(z[(d > 34) & (d < 38) & bon & (haut if m else ~haut)], 0) for m in (True, False)}; t2 = np.clip((Y - cy + 33) / 66, 0, 1)[..., None]; i = (d <= 34) & ~bon; q[i] = (ref[True] * (1 - t2) + ref[False] * t2)[i]; a[130:245, 262:392] = q
    m, acc = L.masque(t, 30, 'rodin', 0.15); m = m.resize((round(min(m.width, 96 * SS)), m.height), Image.LANCZOS); poser(a, m, cx - m.width / SS / 2, cy - 15 - acc / SS, 30, acc, [((90, 10, 0, 255), 4.5, 0, 0), ((255, 110, 20, 255), 3, 0, 0), ((120, 20, 0, 255), 1.2, 0, 0), (((255, 255, 255, 255), (215, 212, 222, 255), (255, 255, 255, 255)), 0, 0, 0)])
NOIRS = dict(face='sombre', fond=None, police='serif', ita=0, plancher=0.5)
def choix(im, k):
    o = arr(im); p = o.copy()
    for x0, y0, x1, y1 in ((50, 435, 206, 466), (306, 406, 456, 472)): p[y0:y1, x0:x1] = (255, 255, 255, 255)
    g = lambda **q: dict(NOIRS, **{**q, 'fond': p}); e = arr(L.appliquer(im, [((50, 435, 206, 466), 'MAYBE NOT..', 'JE PASSE..', g(police='rodin', haut=0.8)), ((306, 406, 386, 440), 'BRING', 'QUAND', g(large=110, dx=6, plat=ENCRE)), ((316, 440, 456, 472), 'IT ON!!', 'TU VEUX !!', g(plat=ENCRE)), ((24, 262, 478, 340), 'NATIONAL CHALLENGE', 'DÉFI NATIONAL', dict(plancher=0.6, plat=GRIS, haut=0.85))], k)); gratuit(e, ('FREE!', 'GRATUIT')[k]); return img(e)
R['XRKmain060_panel_n_D7'] = choix; R['MYCmain010_panel_n_D7'] = [((8, 2, 296, 84), 'MY CHARA', 'MON PERSO', dict(plancher=0.6, plat=GRIS, haut=0.8))] + [((540, 18 * i, 704, 18 + 18 * i), None, t, dict(plancher=0.6, ita=0, al='g', large=158, plat=[((255, 255, 255, 255), 0, 0, 0)])) for i, t in enumerate(('VISAGE', 'TENUE', 'YEUX', 'BOUCHE', 'ACCESSOIRES', 'LUNETTES', 'CHEVEUX'))]
SO = dict(face='sombre', fond='grain', ita=0.12, plancher=0.5, plat=[((0, 0, 0, 255), 0.2, 0, 0)]); R['RSLmain025_panel_n_D8'] = [((368, 188, 451, 202), 'TAG BATTLE', 'DUEL EN DUO', SO), ((378, 272, 453, 287), 'STORE BATTLE', 'DUEL EN SALLE', SO)]
def verrou(im, k):
    e = L.appliquer(im, [((28, 207, 172, 232), 'YOU CAN PLAY THIS', 'JOUABLE UNE FOIS', dict(G, ita=0)), ((60, 232, 140, 252), 'ONCE ONLINE!', 'EN LIGNE !', dict(G, ita=0, large=130)), ((232, 207, 372, 232), 'PLAY IT AS A TAG WITH', 'JOUABLE EN DUO AVEC', dict(G, ita=0)), ((206, 232, 396, 252), 'INITIAL D LICENSES!', 'LE PERMIS INITIAL D !', dict(G, ita=0))], k); a = arr(e)
    for x0, z, s in ((0, 1, ((128, 124, 110, 255), (34, 32, 28, 255))), (200, 1, ((232, 230, 220, 255), (30, 28, 26, 255))), (400, 0.512, ((255, 255, 255, 255), (0, 0, 0, 255)))):
        for (y0, y1, u, v), t in zip(((34, 72, 24, 176), (80, 116, 10, 190)), (('NATIONAL', 'TAG BATTLE'), ('DUEL EN DUO', 'NATIONAL'))[k]):
            h = (y1 - y0) * z - 6 * z; m, acc = L.masque(t, h, 'rodin', 0.1, 1.3); m = m.resize((round(m.width * min(1.1, (v - u) * z * SS / m.width)), m.height), Image.LANCZOS); b = (int(x0 + u * z), int((y0 - 3) * z), int(x0 + v * z), int((y1 + 3) * z)); w = a[b[1]:b[3], b[0]:b[2]]; q = cv2.GaussianBlur(w[..., :3], (0, 0), 6) if z == 1 else None
            poser(a, m, x0 + (u + v) / 2 * z - m.width / SS / 2, y0 * z + 3 * z, h, acc, [((0, 0, 0, 120), 6 * z, 1, 1), (s[0], 5 * z, 0, 0), (s[1], 0, 0, 0)])
    return img(a)
R['XRSmode030_panel_04_n_D7'] = verrou
if __name__ == '__main__': L.produire(R, 'panneaux', sys.argv[1:])
