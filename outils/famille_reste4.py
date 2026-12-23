"""Textures of stage 7 still in the archives (names in _D7) that carried Japanese: legal note on the fonts, event ranking, Double Ace rules, round badges of the Kanto Project and of the tag modes."""
import numpy as np, cv2, sys
from PIL import Image
import lettrage as L
from famille_conseils import poser, phrase
from famille_reste1 import V, G, H, S, BR, OR, OMBRES, BLANC, textes
from famille_reste2 import phrase_plat
from famille_panneaux import ZONES, GRIS
arr, img, SS = L.arr, L.img, L.SS
def cercle(al, M):
    """Centre and radius of a round badge, from its edge where no letters cover it."""
    c = cv2.Canny((al > 128).astype(np.uint8) * 255, 50, 150); ys, xs = np.where((c > 0) & ~M)
    for _ in range(8):
        s = np.linalg.lstsq(np.c_[2 * xs, 2 * ys, np.ones(len(xs))], xs ** 2.0 + ys ** 2.0, rcond=None)[0]; r = np.sqrt(s[2] + s[0] ** 2 + s[1] ** 2); e = np.abs(np.hypot(xs - s[0], ys - s[1]) - r); g = e <= max(1.5, np.percentile(e, 85)); xs, ys = xs[g], ys[g]
    return s[0], s[1], r
def anneau(z, M, c, rin):
    """Badge z with the pixels of M drawn again: the ring by angle (each radius between its two free ends), the inside filled softly."""
    cx, cy, r = c; N = 1440; m = int(r + 24); pol = cv2.warpPolar(z.astype(np.float32), (m * 2, N), (cx, cy), m, cv2.WARP_POLAR_LINEAR); P = cv2.warpPolar(M.astype(np.float32), (m * 2, N), (cx, cy), m, cv2.WARP_POLAR_LINEAR) > 0.02
    for j in range(int(rin * 2) - 8, m * 2):
        b = ~P[:, j]
        if b.any() and not b.all():
            t = np.where(b)[0]; x = np.arange(N); pol[:, j] = np.stack([np.interp(x, np.r_[t - N, t, t + N], np.tile(pol[t, j, i], 3)) for i in range(4)], -1)
    yy, xx = np.mgrid[0:z.shape[0], 0:z.shape[1]].astype(np.float32); d = np.hypot(xx - cx, yy - cy); w = (np.arctan2(yy - cy, xx - cx) % (2 * np.pi)) / (2 * np.pi) * N; q = cv2.remap(pol, (d * 2).astype(np.float32), w.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    s = cv2.inpaint(np.clip(z[..., :3], 0, 255).astype(np.uint8), (M | (d > rin)).astype(np.uint8), 6, cv2.INPAINT_TELEA).astype(np.float32); s = cv2.GaussianBlur(s, (0, 0), 3); out = z.copy(); i = M & (d <= rin); out[i, :3] = s[i]; out[i, 3] = 255; e = M & (d > rin); out[e] = q[e]; return out
BOITES = ((4, 4, 146, 60), (34, 52, 134, 90)); MASQ = [((255, 255, 255, 255), 5, 0, 0), ((0, 0, 0, 255), 0, 0, 0)]
TONS = {(0, 0): ((196, 190, 160, 255), (20, 18, 12, 255)), (1, 0): ((255, 250, 225, 255), (20, 16, 8, 255)), (0, 1): ((196, 190, 160, 255), (20, 18, 12, 255))}
def lettres(z):
    """Letters of the badge with their pale rim."""
    M = np.zeros(z.shape[:2], bool)
    for x0, y0, x1, y1 in BOITES: M[y0:y1, x0:x1] = True
    return M
def fichier(zone):
    def f(im, k):
        a = arr(im); t = ZONES[k][zone]; T = 256; M = lettres(a[:T, :T]); c = cercle(a[:T, :T, 3], M); b = ((8, 17, 136, 31), (40, 56, 88, 20)) if k == 0 else ((40, 13, 88, 20), (8, 37, 136, 31))
        for (i, j) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            z = a[j * T:j * T + T, i * T:i * T + T]; z[:] = anneau(z, M, c, c[2] - 16); p = MASQ if (i, j) == (1, 1) else [((0, 0, 0, 110), 7, 1, 2), (TONS[i, j][0], 5, 0, 0), (TONS[i, j][1], 0, 0, 0)]; y = z.copy()
            for q in range(len(p)):      # all rims first, then the letters, so that the two lines never cut each other
                for m, (x, v, w, h) in zip(t, b): phrase_plat(y, x, v, w, m, h, p[q:q + 1], 'pinceau', 0)
            z[:] = y
        return img(a)
    return f
def medaille(l1, l2, com):
    """Round mode badge: copper, gold and half-size mask; two lines, with COM for the battles against the machine."""
    def f(im, k):
        a = arr(im)
        for n, (x0, e, ton) in enumerate(((0, 1, ((150, 140, 100, 255), (26, 24, 20, 255))), (200, 1, ((255, 248, 215, 255), (70, 66, 62, 255))), (400, 0.512, None))):
            t = round(200 * e); z = a[:t, x0:x0 + t]; M = np.zeros((t, t), bool); M[round(22 * e):round(124 * e)] = True
            if com: M[round(138 * e):round(174 * e), round(50 * e):round(150 * e)] = True
            hors = M.copy(); c = cercle(z[..., 3], M) if n < 2 else (c0[0] * e, c0[1] * e, c0[2] * e); c0 = c if n == 0 else c0; z[:] = anneau(z, M, c, c[2] - 15 * e)
            p = [((0, 0, 0, 130), 6, 1, 2), (ton[0], 4.5, 0, 0), (ton[1], 0, 0, 0)] if ton else [((255, 255, 255, 255), 2.4, 0, 0), ((0, 0, 0, 255), 0, 0, 0)]
            for q in range(len(p)):
                for m, (x, y, w, h) in zip((l1[k], l2[k]), ((28, 36, 144, 30) if len(l1[k]) < 9 else (22, 40, 156, 25), (12, 80, 176, 32) if len(l2[k]) < 10 else (12, 82, 176, 27))): phrase_plat(z, x * e, y * e, w * e, m, h * e, p[q:q + 1], ita=0.08)
            if com and ton: phrase_plat(z, 52, 146, 96, ('VS COM', 'VS CPU')[k], 18, [((0, 0, 0, 200), 2, 0, 0), ((150, 170, 205, 255), 0, 0, 0)], ita=0)
        return img(a)
    return f
def bulle(im, k):
    a = arr(im); a[34:104, 54:486, :3] = 255
    for y, t in ((41, ('THIS BATTLE PROVES OUR WORTH..', 'CE DUEL DIRA CE QUE NOUS VALONS..')), (77, ("WE'LL CRUSH YOU COMPLETELY!!", 'NOUS VOUS ÉCRASERONS !!'))): phrase_plat(a, 64, y, 400, t[k], 19, [((14, 14, 16, 255), 0, 0, 0)], 'serif', 0.12, 'g')
    return img(a)
def regle(im, k):
    a = arr(L.appliquer(im, [((60, 4, 756, 34), 'GRAB PANELS FOR POINTS! TOP SCORE WINS!', 'PRENDS LES PANNEAUX ! LE MEILLEUR SCORE GAGNE !', H), ((290, 94, 412, 126), 'DOUBLE ACE', 'DOUBLE ACE', dict(S, fond='grain', ita=0, haut=0.7, plat=[((255, 255, 255, 255), 3, 0, 0), ((10, 10, 10, 255), 0, 0, 0)]))], k)); o = a.copy()
    for b in ((290, 46, 482, 93), (576, 46, 772, 93)): L.fondre(a, o, b, L.visage(o[b[1]:b[3], b[0]:b[2]], 'clair'), 'grain', 3)
    C, B = (40, 235, 225, 255), (245, 248, 250, 255)
    for x, y, t in ((295, 51, ('*Same color* in the same', '*Même couleur*, même')), (295, 76, ('section makes...', 'section, ça fait...')), (582, 51, ('*FINISH* scores double:', '*FINISH* compte double :')), (582, 76, ('a chance to come back!', 'tout peut basculer !'))): phrase(a, x, y, 184, t[k], 14, B, C)
    return img(a)
RANGS = dict(BR, haut=0.9, plancher=0.5); CHIFFRES = dict(V, haut=0.85, ita=0.25); DORE = dict(H, large=70, haut=0.9, al='g', plancher=0.4); P = (245, 246, 250)
R = {
 'ADVmain040_font_n_D7': textes([((0, 0, 1024, 256), 'vide')], [(12, 9 + y, 980, t, 19, (255, 255, 255)) for y, t in ((0, ('This software uses fonts by Fontworks Inc.,', 'Ce logiciel utilise des polices de Fontworks Inc.,')), (44, ('adapted to match the design of the software.', 'adaptées à son graphisme.')), (88, ('The Fontworks name and the names of its fonts are', 'Le nom Fontworks et ceux de ses polices sont des')), (132, ('trademarks or registered trademarks of Fontworks Inc.', 'marques ou marques déposées de Fontworks Inc.')), (219, ('DynaFont is a registered trademark of DynaComware.', 'DynaFont est une marque déposée de DynaComware.')))]),
 'ADVrank_E_count_n_D7': [((160, 61, 271, 79), 'EVENT BEST', 'RECORD EVENT', H), ((160, 89, 271, 107), 'EVENT SCORE', 'SCORE EVENT', H)],
 'ADVrank_E_panel_n_D7': [((870, 90, 956, 108), 'HOME AREA', 'ZONE', dict(DORE, h=9, dy=1, large=80)), ((804, 294, 890, 312), 'HOME AREA', 'ZONE', dict(DORE, h=9, dy=1, large=80)), ((422, 158, 498, 180), 'CAR:', 'VOITURE :', DORE), ((857, 158, 914, 180), 'TEAM:', 'TEAM :', DORE), ((436, 360, 495, 377), 'CAR:', 'VOITURE :', dict(DORE, large=54)), ((797, 360, 841, 377), 'TEAM:', 'TEAM :', dict(DORE, large=44)),
    ((6, 424, 176, 488), 'WINNER', 'GAGNANT', RANGS), ((1068, 428, 1352, 526), 'WINNER', 'GAGNANT', RANGS), ((910, 426, 1054, 476), 'WINNER', 'GAGNANT', dict(RANGS, fond='h', plat=[((255, 255, 255, 90), 4, 0, 0), ((255, 255, 255, 255), 1, 0, 0)]))]
    + [(b, '%d%s' % (n, {2: 'ND', 3: 'RD'}.get(n, 'TH')), '%dE' % n, CHIFFRES) for n, b in zip(range(2, 11), ((214, 424, 354, 488), (377, 424, 534, 488), (565, 424, 714, 488), (749, 424, 894, 488), (32, 494, 174, 558), (215, 494, 354, 558), (389, 494, 534, 558), (573, 494, 714, 558), (732, 494, 914, 558)))],
 'ADVrank_E_title_n_D7': [((80, 98, 126, 130), 'BATTLE', 'DUEL', dict(G, face='sombre', large=42, haut=0.7, plancher=0.4, plat=[((70, 74, 80, 255), 0, 0, 0)])), ((10, 146, 304, 212), 'NATIONALS', 'NATIONAL', dict(V, haut=0.8)), ((318, 145, 464, 177), 'NATIONALS', 'NATIONAL', dict(V, fond='h', comme=(10, 146, 304, 212)))],
 'ADVrank_inst_n_D7': [((4, 74, 252, 98), 'TO TIME ATTACK RANKING', 'CLASSEMENT TIME ATTACK', H), ((302, 74, 392, 98), 'NATIONAL/STORE', 'NATIONAL/SALLE', dict(H, large=110, al='g')), ((2, 103, 98, 126), 'RANKING', 'CLASSEMENT', dict(H, al='g')), ((101, 103, 161, 126), 'COURSE', 'COL', dict(H, al='g')), ((202, 103, 294, 126), 'ROUTE', 'ROUTE', dict(H, al='g')), ((302, 103, 400, 126), 'MOVE CURSOR', 'CURSEUR', dict(H, al='g'))],
 'RACload010_XK_dialog_n_D7': bulle, 'RACload010_XK_rule_n_D7': regle,
 'RSLmain010_cmn_n_D7': [((62, 4, 344, 84), 'RESULTS', 'RÉSULTATS', dict(V, haut=0.8, plat=GRIS))],
 'XRSmode030_panel_01_n_D7': medaille(('KANTO', 'PROJET'), ('PROJECT', 'KANTO'), True), 'XRSmode030_panel_02_n_D7': medaille(('NATIONAL', 'DUEL EN DUO'), ('TAG BATTLE', 'NATIONAL'), False), 'XRSmode030_panel_03_n_D7': medaille(('STORE', 'DUEL EN DUO'), ('TAG BATTLE', 'EN SALLE'), False),
}
for z, l in enumerate(((1, 2, 3, 4, 5, 6), (7, 8), (9, 10), (11,), (12, 13, 14, 15))):      # area read on each medal: 群馬 1-6, 栃木 7-8, 埼玉 9-10, 茨城 11, 神奈川 12-15
    for n in l: R['XRKmain010_panel_%02d_n_D7' % n] = fichier(z)
if __name__ == '__main__': L.produire(R, 'reste4', sys.argv[1:])
