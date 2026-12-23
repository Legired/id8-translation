"""Small titles of the story, reward and event screens: what was won (RSLmain020_type), areas of the Kanto Project, TeamSide / RivalSide lines, event modes, world battle."""
import numpy as np, cv2
from PIL import Image
import lettrage as L
from famille_bilans import ACIER
BR = dict(police='pinceau', gras=1.35, haut=0.78, plancher=0.6)
blanc = lambda z: z[..., :3].min(-1) > 150
TYPE = lambda en, fr, b=(345, 8, 655, 92), **o: [(b, en, fr, dict(o))]
ZONES = (('GUNMA AREA', 'ZONE GUNMA'), ('TOCHIGI AREA', 'ZONE TOCHIGI'), ('SAITAMA AREA', 'ZONE SAITAMA'), ('IBARAKI AREA', 'ZONE IBARAKI'), ('KANAGAWA AREA', 'ZONE KANAGAWA'), ('FINAL BATTLE', 'DUEL FINAL'))
PINCE = [((46, 46, 54, 255), 12, 0, 0), ((0, 0, 0, 255), 7, 0, 0)] + ACIER[2:3] + [(ACIER[3][0], -2.5, 0, 0)]
PINC2 = [((46, 46, 54, 255), 8, 0, 0), ((0, 0, 0, 255), 5, 0, 0)] + ACIER[2:3] + [(ACIER[3][0], -1.8, 0, 0)]
def zone(i): return [((0, 0, 900, 180), *ZONES[i], dict(BR, plat=PINCE, face='alpha', large=700, haut=0.7))]
JAUNE = [((0, 0, 0, 120), 5, 1, 1), ((60, 30, 0, 255), 2, 0, 0), (((255, 235, 60, 255), (255, 190, 10, 255)), 0, 0, 0)]
jaune = lambda z: (z[..., 0] > 170) & (z[..., 1] > 130) & (z[..., 2] < 110)
MODES3 = (('TIME ATTACK', 'TIME ATTACK'), ('BATTLE', 'DUEL'), ('DRIFT', 'DRIFT'))
def bandeaux(x0, x1, ys, propre):
    """Event bars: brush title in yellow over the coloured bar. propre = (x, width) of a piece of the bar without letters, repeated under them."""
    def f(im, k):
        o = L.arr(im); a = o.copy()
        for y, m in zip(ys, MODES3):
            z = o[y:y + 100, x0:x1]; F = cv2.dilate(L.visage(z, jaune).astype(np.uint8), np.ones((11, 11), np.uint8)) > 0; vide_x = [x for x in range(propre[0], propre[0] + propre[1])]; ref = np.median(o[y:y + 100, vide_x], 1); c = z.copy()
            rep = np.repeat(ref[:, None], x1 - x0, 1); F2 = F & (np.arange(x0, x1)[None, :] > x0 + 22); c[F2] = rep[F2]; g = F & ~F2
            if g.any(): c[g] = cadre_gauche(o, y, x0, x1)[g]
            b = o.copy(); b[y:y + 100, x0:x1] = c; a[y:y + 100, x0:x1] = c; L.ligne(a, o, (x0, y, x1, y + 100), m[k], fond=b, face=jaune, plat=JAUNE, **dict(BR, haut=0.62, large=178))
        return L.img(a)
    return f
def cadre_gauche(o, y, x0, x1):
    """Left end of the bar = its right end, turned round (the frame is the same on both sides)."""
    r = o[y:y + 100]; al = r[..., 3] > 200; xs = np.where(al.any(0))[0]; return r[:, ::-1][:, o.shape[1] - 1 - xs[-1] - xs[0] + x0:][:, :x1 - x0]
def FLAMMES(en, fr): return lambda im, k: L.img(L.entre_flammes(im, (en, fr)[k], im.height, plancher=0.5, etire=1.15))
def phrase(en, fr, b=(100, 0, 480, 26)): return [(b, en, fr, dict(police='serif', ita=0, plancher=0.5, haut=0.85))]
R = {
    'LICeven070_sub_n_D8': TYPE('PRIZE AWARDED', 'PRIX REMIS', (350, 15, 664, 92)), 'LICeven080_sub_n_D8': TYPE('RANKING PRIZE', 'PRIX DE RANG', (308, 12, 694, 92)),
    'RSLmain020_type_01_n_D8': FLAMMES("DRIVER'S POINTS", 'POINTS PILOTE'), 'RSLmain020_type_02_n_D8': FLAMMES('TITLE', 'TITRE'), 'RSLmain020_type_03_n_D8': FLAMMES('CHARA GAUGE', 'JAUGE PERSO'),
    'RSLmain020_type_04_n_D8': FLAMMES('RIVAL STICKER', 'STICKER RIVAL'), 'RSLmain020_type_05_n_D8': FLAMMES('PAPER CUP', 'GOBELET'), 'RSLmain020_type_06_n_D8': FLAMMES('TACHOMETER', 'COMPTE-TOURS'),
    'RSLmain020_type_07_n_D8': FLAMMES('AURA STYLES', "STYLES D'AURA"),
    'ADVrank_E_mode_a_D8': [((2, 1, 98, 19), 'EVENT SCORE', 'SCORE'), ((2, 21, 98, 41), 'EVENT BEST', 'RECORD')],
    'RACload010_XK_area_n_D7': [((0, y, 512, y + 100), *ZONES[i], dict(BR, plat=PINC2, face='alpha', large=400, haut=0.68)) for i, y in enumerate(range(0, 500, 100))],
    'XRKmain010_bg_area_a_D8': [((8, 84 + 80 * i, 298, 160 + 80 * i), *ZONES[i], dict(BR, large=210, face='alpha', haut=0.7, plat=[((0, 0, 0, 75), 3, 1, 1), ((0, 0, 0, 60), 1.2, 0, 0), ((255, 255, 255, 120), 0, 0, 0)])) for i in range(6)],
    'RSLmain010_drivetech_n_D8': [((210, 14, 392, 30), 'DRIFT SCHOOL PROGRAM', 'PROGRAMME PILOTAGE', dict(fond='h', face='sombre', plancher=0.5)), ((210, 94, 392, 110), 'DRIFT SCHOOL PROGRAM', 'PROGRAMME PILOTAGE', dict(fond='h', face='sombre', plancher=0.5))],
    'KDSmain010_bg_taskframe_n_D8': [((210, 13, 392, 30), 'DRIFT SCHOOL PROGRAM', 'PROGRAMME PILOTAGE', dict(fond='h', face='sombre', plancher=0.5)), ((210, 122, 392, 139), 'DRIFT SCHOOL PROGRAM', 'PROGRAMME PILOTAGE', dict(fond='h', face='sombre', plancher=0.5))],
    'RSLmain040_base_n_D8': [((318, 180, 692, 226), 'IS YOUR RACER NAME', 'EST TON NOM DE PILOTE', dict(police='serif', ita=0, plancher=0.6, haut=0.7))],
    'ADVrank_E_type_a_D8': bandeaux(10, 215, (0, 100, 200), (420, 60)), 'TMLplad010_event_base_a_D8': bandeaux(60, 255, (0, 100, 200), (420, 60)), 'RACopen010_event_a_D8': bandeaux(10, 215, (100, 200, 300), (420, 60)),
    'GOVmile050_title_base_n_D8': [((226, 60, 544, 146), 'OPEN!!', 'DISPO !!', dict(fond='h', haut=0.8))],
    'LICstar050_release_parts_n_D8': [((175, 248, 545, 284), 'CARS RELEASED!!', 'NOUVELLES AUTOS !!', dict(fond='h', plancher=0.6))],      # + liberes() below
    'KDSmain010_headline_01_n_D8': phrase('JOIN A TEAM AND TEAR UP THE STREETS!!', 'REJOINS UN TEAM ET FONCE SUR LA ROUTE !!'), 'KDSmain010_headline_02_n_D8': phrase('CARVE YOUR WAY INTO THE STREET SCENE!!', 'FAIS TA PLACE SUR LA SCÈNE DES PILOTES !!', (60, 0, 400, 26)),
    'KDSmain010_headline_03_n_D8': phrase('THE STAGES CHANGE EVERY MONDAY!!', 'LES STAGES CHANGENT CHAQUE LUNDI !!', (100, 0, 480, 26)), 'KDSmain010_headline_04_n_D8': phrase('THE KING OF THE STREETS: FACE HIS LEGEND!!', 'LE ROI DE LA ROUTE : DÉFIE LA LÉGENDE !!', (100, 0, 480, 26)),
    'TMLplad010_plate_scale_a_D8': [((0, 4, 74, 70), 'LOCAL', 'RÉGION', dict(face='alpha', plancher=0.5, haut=0.62)), ((76, 4, 154, 70), 'NATION', 'NATION', dict(face='alpha', plancher=0.5, haut=0.62))],
    'CRSmain010_subheadline_a_D8': [dict(BR, haut=0.42, face='alpha', plancher=0.4, plat=[((255, 255, 255, 26), 10, 0, 0), ((255, 255, 255, 34), 6, 0, 0), ((255, 255, 255, 50), 3, 1, 2), ((0, 0, 0, 165), 0, 0, 0)]), ((2, 4, 308, 218), 'TIME', 'HEURE'), ((320, 4, 610, 218), 'WEATHER', 'MÉTÉO'), ((2, 240, 308, 430), 'ROUTE', 'ROUTE'), ((350, 226, 590, 440), 'COURSE', 'PARCOURS')],
    'CMN_X_partner_font_a_D8': [((40, 4, 700, 176), 'TAG READY!', 'EN DUO !', dict(BR, haut=0.68)), ((20, 180, 350, 270), 'TAG READY!', 'EN DUO !', dict(BR, face='alpha', comme=(40, 4, 700, 176))), ((380, 180, 722, 270), 'TAG READY!', 'EN DUO !', dict(BR, face='alpha', comme=(40, 4, 700, 176)))],
    'RACpre010Z1_world_text_a_D8': [dict(pas=103, gras=1.2), ([(i * 95, 0, i * 95 + 95, 128) for i in range(4)], 'VS WORLD', 'VS MONDE', dict(groupes=(2, 2, 2, 1))), ([(i * 95, 0, i * 95 + 95, 128) for i in range(4)], L.eclats, [(380, 32, 427, 96), (428, 32, 475, 96), (475, 32, 522, 96), (522, 32, 569, 96)], dict(taille=0.48))],
}
R.update({'XRKmain030_clear_0%d_n_D7' % (i + 1): zone(i) for i in range(5)}); R['XRKmain030_clear_06_n_D7'] = [((0, 0, 1023, 180), 'KANTO PROJECT', 'PROJET KANTO', dict(BR, plat=PINCE, face='alpha', large=900, haut=0.7))]
LIBRE = (('NEW', 'CARS'), ('AUTOS', 'DISPO'))
def deux(mots, x0, y0, x1, y1, haut=0.8):
    """Two brush lines filling the box, one under the other (for two kanji written one under the other) -> mask 0..1 of the box size."""
    W, H = x1 - x0, y1 - y0; S = L.SS; g = Image.new('L', (W * S, H * S)); hl = H / 2 * haut
    for i, m in enumerate(mots):
        k, acc = L.masque(m, hl, 'rodin', 0.2, 1.3); r = min(1, W * S / k.width); h = hl * r
        if r < 1: k, acc = L.masque(m, h, 'rodin', 0.2, 1.3)
        g.paste(k, ((W * S - k.width) // 2, round((i * H / 2 + (H / 2 - h) / 2) * S - acc)), k)
    return np.array(g.resize((W, H), Image.BOX)) / 255
def liberes(im, k):
    """開放 twice: the white sprite (letters cut out of a white glow) and the dark badge (big black letters on grey grain inside the yellow star)."""
    a = L.arr(L.appliquer(im, R0, k)); o = L.arr(im)
    x0, y0, x1, y1 = 418, 540, 556, 718; m = deux(LIBRE[k], x0 + 14, y0 + 14, x1 - 14, y1 - 14, 0.98); M = np.zeros((y1 - y0, x1 - x0)); M[14:-14, 14:-14] = m
    d = cv2.distanceTransform((M < 0.5).astype(np.uint8), cv2.DIST_L2, 5); al = np.where(M >= 0.5, 0, 255 * np.clip(1 - d / 13, 0, 1) ** 1.3) * (1 - np.clip(M * 2 - 1, 0, 1))
    a[y0:y1, x0:x1] = 0; a[y0:y1, x0:x1, :3] = 255; a[y0:y1, x0:x1, 3] = al
    b = o[555:705, 10:200]; lu = b[..., :3].max(-1); ys, xs = np.mgrid[0:b.shape[0], 0:b.shape[1]]
    jaune_ = (b[..., 0] > 150) & (b[..., 2] < 100); hull = cv2.convexHull(np.c_[xs[jaune_], ys[jaune_]].astype(np.int32)); dedans = np.zeros(lu.shape, np.uint8); cv2.fillPoly(dedans, [hull], 1)
    dedans = cv2.erode(dedans, np.ones((5, 5), np.uint8)) & ~cv2.dilate(jaune_.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (b[..., 3] > 250); dedans = dedans.astype(bool)
    noir = dedans & (lu < 30); clair = dedans & (lu > 38); rng = np.random.default_rng(3)
    gr = b[..., :3] - cv2.GaussianBlur(b[..., :3], (0, 0), 1.5); sig = np.median(np.abs(gr[clair])) * 1.4      # new grey plate: colour of the grain, mottled, with its grain
    tache = cv2.GaussianBlur(rng.normal(0, 1, lu.shape).astype(np.float32), (0, 0), 6); tache /= tache.std() + 1e-6; fond = np.median(b[clair][:, :3], 0) * (1 + 0.12 * tache[..., None]) + rng.normal(0, sig, b[..., :3].shape)
    lettre = np.median(b[noir][:, :3], 0); bx = np.where(dedans.any(0))[0]; by = np.where(dedans.any(1))[0]; T = deux(LIBRE[k], bx[0] + 14, by[0] + 14, bx[-1] - 14, by[-1] - 2, 0.85)
    Tm = np.zeros(lu.shape); Tm[by[0] + 14:by[-1] - 2, bx[0] + 14:bx[-1] - 14] = T
    c = fond * (1 - Tm[..., None]) + (lettre + np.random.default_rng(4).normal(0, sig * 0.5, fond.shape)) * Tm[..., None]
    z = a[555:705, 10:200]; z[..., :3] = np.where(dedans[..., None], c, z[..., :3])
    return L.img(a)
R0 = R['LICstar050_release_parts_n_D8']; R['LICstar050_release_parts_n_D8'] = liberes
MONDE = R['RACpre010Z1_world_text_a_D8']
def egal(im, k, mot, pas=103, gras=1.2, marge=3):
    """VS WORLD: the four sprites stand 103 px apart on the screen (95 px wide). Eight even slots, two per sprite, 51.5 px apart on the screen
    (the word space takes one): each letter centred in its slot, whole in its own sprite; a letter too wide is narrowed up to 15 %."""
    o = L.arr(im); a = o.copy(); cases = MONDE[1][0]; X0 = [pas * i for i in range(len(cases))]; larg = [c[2] - c[0] for c in cases]
    B = [L.boite(L.visage(o[c[1]:c[3], c[0]:c[2]], 'clair')) for c in cases]; y0, y1 = min(b[1] for b in B), max(b[3] for b in B)
    assert len(mot) == 2 * len(cases); demi = larg[0] / 4 - marge      # room on each side of a slot centre
    for f in np.arange(1, 0.35, -0.01):
        h = (y1 - y0) * f; M = [L.masque(c, h, 'rodin', 0.2, gras) if c != ' ' else None for c in mot]
        if max(m.width / L.SS for m, _ in filter(None, M)) * 0.85 <= 2 * demi: break
    Y = y0 + (y1 - y0 - h) / 2; H, W = o.shape[0], X0[-1] + larg[-1]
    for c in cases: a[c[1]:c[3], c[0]:c[2]] = 0
    for j, q_ in enumerate(M):
        if q_ is None: continue
        m, ac = q_; n = j // 2; c = cases[n]
        if m.width / L.SS > 2 * demi: m = m.resize((round(2 * demi * L.SS), m.height), Image.LANCZOS)
        x = X0[n] + larg[n] / 4 * (1 + 2 * (j % 2)) - m.width / L.SS / 2
        z = np.zeros((H, W, 4), np.float32); L.ligne(z, o, c, 'x', fond='vide', place=(m, x, Y, h, ac))
        z = z[:c[3] - c[1], X0[n]:X0[n] + larg[n]]; q = a[c[1]:c[3], c[0]:c[2]]; q[:] = np.where(z[..., 3:] > q[..., 3:], z, q)
    L.eclats(a, MONDE[2][0], MONDE[2][2], **MONDE[2][3]); return a
def monde(im, k):
    """VS WORLD: the halo of each sprite fades at its left and right edges (the game leaves a gap between them)."""
    a = egal(im, k, MONDE[1][1 + k])
    for x0, x1 in [(95 * i, 95 * i + 95) for i in range(4)] + [(380, 427), (428, 475), (475, 522), (522, 569)]: x = np.arange(x0, x1); a[:, x0:x1, 3] *= np.clip((np.minimum(x - x0, x1 - 1 - x) + 0.5) / 5, 0, 1)
    return L.img(a)
R['RACpre010Z1_world_text_a_D8'] = monde
if __name__ == '__main__': import sys; L.produire(R, 'recompenses', sys.argv[1:])
