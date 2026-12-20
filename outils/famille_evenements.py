"""Racer event pages of the attract mode (ADVload020 = announced, ADVload030 = running; ET time attack, EV battle, ED drift contest)."""
import numpy as np, cv2, sys
from PIL import Image
import lettrage as L
from famille_conseils import poser
from famille_panneaux import vertical
arr, img, SS = L.arr, L.img, L.SS; BR = dict(police='pinceau', gras=1.35, plancher=0.6)
MODE = {'ET': (('TIME ATTACK', 'TIME ATTACK'), (0, 60, 10)), 'EV': (('BATTLE', 'DUEL'), (90, 0, 0)), 'ED': (('DRIFT CONTEST', 'CONCOURS DRIFT'), (0, 20, 100))}
LARGE = {'ET': (40, 420), 'EV': (80, 320), 'ED': (60, 420)}; CANAUX = {'ET': [1, 0, 2, 3], 'EV': [0, 1, 2, 3], 'ED': [2, 1, 0, 3]}
JAUNE = [(((255, 250, 90, 255), (255, 225, 0, 255), (235, 175, 0, 255)), 0, 0, 0)]
TAB = [((838, 290, 914, 314), 'SCALE', 'ÉCHELLE'), ((834, 318, 914, 342), 'COURSE', 'PARCOURS'), ((834, 348, 914, 374), 'DETAILS', 'DÉTAILS'), ((834, 404, 914, 428), 'PERIOD', 'PÉRIODE'), ((834, 432, 914, 456), 'PRIZE RULES', 'CONDITIONS')]
LOTS = [((940, 493, 1050, 511), 'QUALIFIER PRIZE', 'PRIX QUALIFIÉ'), ((1158, 493, 1276, 511), 'RANKING PRIZE', 'PRIX DE RANG'), ((930, 632, 1060, 652), 'CHOOSE ONE', '1 PRIX AU CHOIX'), ((1062, 556, 1116, 574), 'RANK IN', 'CLASSE-TOI'), ((1066, 574, 1150, 593), 'FOR EVEN', 'POUR PLUS'), ((1070, 593, 1147, 614), 'MORE…', 'ENCORE…')]
def barre(a, cas, fin):
    """Coloured bar without the word: rows read in the plain part, left end taken from the battle page (the shortest word), colours swapped."""
    y0, y1 = 132, 306; z = a[y0:y1]; rang = np.median(z[:, 640:800], 1); rang[:28] = np.median(z[:28, 1145:1212], 1); v = arr(L.charger('ADVload030_body_EV_n_D8'))[y0:y1, 84:134]; jaune = cv2.dilate(((v[..., 0] > 120) & (v[..., 1] > 90) & (v[..., 2] < 120)).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    z[:, :84] = 0; z[:, 134:fin] = rang[:, None]; g = v[..., CANAUX[cas]]; r = np.repeat(rang[:, None], 50, 1).copy(); r[..., 3] *= np.clip((np.arange(50) - 10) / 20, 0, 1)[None]; z[:, 84:134] = np.where(jaune[..., None], r, g)
def page(cas, en_cours):
    def f(im, k):
        t = (('RACER EVENT PREVIEW', 'RACER EVENT NOW ON'), ('ÉVÉNEMENT À VENIR', 'ÉVÉNEMENT EN COURS'))[k][en_cours]
        q = dict(fond='lisse', plancher=0.5); j = dict(plancher=0.6, haut=0.9, face='alpha'); d = (('STARTS IN', 'ENDS IN'), ('DÉBUT DANS', 'FIN DANS'))[k][en_cours]
        n_ = [((8, 8, 6, 255), 0.2, 0, 0)]; e0 = dict(q, face='sombre', plat=n_); j2 = dict(j, plat=[((0, 0, 0, 70), 8, 1, 1), ((0, 0, 0, 150), 5, 1, 1), ((16, 22, 18, 255), 2, 0, 0), (((250, 252, 250, 255), (205, 210, 205, 255), (255, 255, 255, 255)), 0, 0, 0)]) if en_cours else j
        l = [((745, 96, 1136, 156), d, d, j2), ((1222, 96, 1296, 156), 'DAYS', 'JOURS', dict(j2, al='g', large=94))] + [(b, e, r, q) for b, e, r in TAB] + [(b, e, r, dict(e0 if (i < 2) == bool(en_cours) else q, **({'fond': 'h'} if i < 2 else {}))) for i, (b, e, r) in enumerate(LOTS)]
        a = arr(L.appliquer(im, l, k)); o = arr(im); (n, c), (x, w) = MODE[cas], LARGE[cas]; n = n[k]
        if en_cours: barre(a, cas, 450); a[:160, 450:735] = 0; w0 = np.median(o[146:160, 1145:1212], 1); a[146:160, 450:735] = w0[:, None]; a[:132, :450] = 0
        else: a[:330, :735] = 0
        m, acc = L.masque(t, 66, 'pinceau', 0, 1.35); m = m.resize((round(min(m.width * 1.1, 640 * SS)), m.height), Image.LANCZOS); poser(a, m, 52, (62 if acc else 60) - acc / SS, 66, acc, [((0, 0, 0, 60), 10, 1, 2), ((0, 0, 0, 130), 7, 1, 1), ((20, 22, 16, 255), 3.5, 0, 0), (((255, 255, 250, 255), (214, 220, 205, 255)), 0, 0, 0), (((205, 210, 205, 255), (110, 122, 110, 255), (235, 240, 230, 255), (120, 130, 110, 255)), -2, 0, 0)])
        h = 92; m, acc = L.masque(n, h, 'pinceau', 0, 1.4); m = m.resize((round(m.width * min(1.1, w * SS / m.width)), m.height), Image.LANCZOS); y = 174 if en_cours else 178
        poser(a, m, x, y - acc / SS, h, acc, ([((0, 0, 0, 90), 11, 1, 2), ((0, 0, 0, 170), 7, 0, 1), ((50, 40, 0, 255), 3, 0, 0)] if en_cours else [((*c, 255), 11, 0, 0)]) + JAUNE)
        # tall plate: PRIZE from top to bottom
        u = a[506:642, 838:904]; s = o[506:642, 838:904]; fonce = s[..., :3].max(-1) < 70; r = np.array([np.median(s[i][fonce[i]], 0) if fonce[i].sum() > 4 else (20, 20, 14, 255) for i in range(len(s))]); B = cv2.GaussianBlur(r.astype(np.float32), (1, 31), 0); u[10:-10, 4:-4] = B[10:-10, None]
        vertical(a, ('PRIZES', 'PRIX')[k], 871, 514, 634, 34, ([((0, 0, 0, 255), 3, 1, 1)] + ([(((255, 255, 255, 255), (170, 176, 150, 255), (250, 250, 240, 255)), 0, 0, 0)] if en_cours else [((255, 235, 0, 255), 0, 0, 0)])), 'serif'); return img(a)
    return f
R = {'ADVload0%s_body_%s_n_D8' % (('20', '30')[e], c): page(c, e) for c in MODE for e in (0, 1)}
if __name__ == '__main__': L.produire(R, 'evenements', sys.argv[1:])
