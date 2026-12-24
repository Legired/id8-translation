"""Textures missing from the first list: places and counters, event badges, auras and meters, shop loading screens, rank dragons, small labels."""
import numpy as np, cv2, sys
from PIL import Image
import lettrage as L
from famille_conseils import phrase, poser
from famille_reste2 import vider
from famille_reste1 import V, G, H, S, BR, BLANC, OMBRES, OR, GRISE, MODES
from famille_reste2 import incline
from famille_panneaux import vertical
from famille_story import RG
import famille_voiture as fv
arr, img, SS = L.arr, L.img, L.SS; NOIR = [((16, 16, 18, 255), 0, 0, 0)]; OREE = OMBRES + [(((255, 250, 225, 255), (225, 190, 120, 255), (255, 235, 180, 255)), 0, 0, 0)]
def un(*l, **d): return [dict(V, **d)] + [(b, e, f, *o) for b, e, f, *o in l]
SUFFIXE = lambda n: ({2: 'ND', 3: 'RD'}.get(n, 'TH'), 'E')
def places(premier, cols, **q): return [(premier, 'WINNER', 'GAGNANT', dict(q, haut=0.95))] + [(b, *SUFFIXE(n), dict(q, haut=0.8, al='g')) for b, n in cols]
def deux_moities(im, k):
    """Two sprites above each other, shown side by side 240 px apart; below them the same two at half size, white (flash)."""
    mots = (('TOO', 'BAD'), ('DOM', 'MAGE'))[k]; a = arr(im); a[:450, :190] = 0; a[:300, 190:] = 0; M = [L.masque(m, 96, 'pinceau', 0, 1.35) for m in mots]; f = min([1.15] + [(204 if k else 196) * SS / m.width for m, _ in M]); moities = []
    for n, (m, acc) in enumerate(M):      # each half keeps to its own sprite, close to the other one
        q = np.zeros((150, 256, 4), np.float32); m = m.resize((round(m.width * f), m.height), Image.LANCZOS); jeu = 12 if k else 22
        poser(q, m, 248 - jeu - m.width / SS if n == 0 else 8 + jeu, 24 - acc / SS, 96, acc, [((40, 130, 160, 150), 9, 0, 0), ((60, 10, 40, 255), 7, 0, 0), (((215, 60, 100, 255), (150, 60, 150, 255), (205, 40, 80, 255)), 5, 0, 0), (((40, 50, 110, 255), (24, 14, 40, 255), (60, 14, 40, 255)), 1.5, 0, 0)]); moities.append(q)
    for n, p in enumerate(moities):
        a[150 * n:150 * n + 150] = p; l = p.copy(); l[..., :3] = 255; l[..., 3] = np.where(p[..., :3].max(-1) > 130, p[..., 3], 0); l[..., 3] = np.maximum(l[..., 3], cv2.GaussianBlur(l[..., 3], (0, 0), 2)); a[300 + 75 * n:375 + 75 * n, :128] = cv2.resize(l, (128, 75), interpolation=cv2.INTER_AREA)
    return img(a)
DRAGONS = (((56, 34, 462, 146), 400, (464, 8, 686, 74), (470, 276, 690, 356), [(((255, 255, 255, 255), (170, 190, 190, 255)), 0, 0, 0)], (20, 34, 36)), ((116, 218, 430, 322), 290, (464, 98, 686, 168), (470, 366, 690, 446), [(((255, 250, 170, 255), (225, 175, 40, 255)), 0, 0, 0)], (48, 32, 6)), ((116, 400, 406, 498), 270, (464, 186, 686, 258), (470, 456, 690, 534), [(((255, 150, 80, 255), (205, 50, 14, 255)), 0, 0, 0)], (44, 8, 4)))
def dragons(im, k):
    a = arr(im); o = a.copy(); z = a[270:540, 450:]; z[..., :3] = np.where(z[..., 3:] > 0, 0, z[..., :3])
    for n, (b, w, e, m, c, n_) in enumerate(DRAGONS):
        x0, y0, x1, y1 = b; z = o[y0:y1, x0:x1]; cl = z[..., :3].max(-1) > 165; F = cv2.morphologyEx(cl.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); F = cv2.dilate(F, np.ones((9, 9), np.uint8)) > 0; F &= z[..., 3] > 0
        s = cv2.inpaint(np.clip(z[..., :3], 0, 255).astype(np.uint8), F.astype(np.uint8), 5, cv2.INPAINT_TELEA); s = cv2.GaussianBlur(s, (0, 0), 5); g = cv2.GaussianBlur(F.astype(np.float32), (0, 0), 3); g[:, :14] *= np.linspace(0, 1, 14)[None]; g = np.where(cl, np.maximum(g, np.clip((np.arange(x1 - x0) / 6), 0, 1)[None]), g)[..., None]; a[y0:y1, x0:x1, :3] = z[..., :3] * (1 - g) + s * 0.7 * g; h = (y1 - y0) * 0.78; t, acc = L.masque(RG[n][k], h, 'pinceau', 0, 1.4); t = t.resize((round(t.width * min(1.6, w * SS / t.width)), t.height), Image.LANCZOS)
        X, Y = (x0 + x1 - t.width / SS) / 2, (y0 + y1 - h) / 2 - acc / SS + (6 if acc else 0); poser(a, t, X, Y, h, acc, [((0, 0, 0, 150), 11, 2, 2), ((*n_, 255), 8, 0, 0), ((0, 0, 0, 255), 3, 0, 0)] + c)
        B = np.zeros_like(o); poser(B, t, X, Y, h, acc, [((255, 255, 255, 255), 0, 0, 0)]); q = B[y0:y1, x0:x1]; ew, eh = e[2] - e[0], e[3] - e[1]; r = np.zeros((eh, ew, 4), np.float32); w_, h_ = min(ew - 40, round((x1 - x0) * 0.42)), min(eh - 16, round((y1 - y0) * 0.42)); r[(eh - h_) // 2:(eh - h_) // 2 + h_, (ew - w_) // 2:(ew - w_) // 2 + w_] = cv2.resize(q, (w_, h_), interpolation=cv2.INTER_AREA)
        r = np.maximum(L.rayons(r), r); r[..., 3] *= np.clip(np.minimum(np.arange(ew), np.arange(ew)[::-1]) / 12, 0, 1)[None]; r[..., :3] = 255; a[e[1]:e[3], e[0]:e[2]] = r
        mw, mh = m[2] - m[0], m[3] - m[1]; M = o[m[1]:m[3], m[0]:m[2], :3].max(-1); ys, xs = np.where(M > 40); u0, v0, u1, v1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        al = (a[..., 3] > 200); zone = np.zeros_like(al); zone[(0, 184, 372)[n]:(184, 372, 540)[n], :458] = True; Y_, X_ = np.where(al & zone); p = a[Y_.min():Y_.max() + 1, X_.min():X_.max() + 1]; t_ = p[..., 3] / 255 * (45 + p[..., :3].max(-1) * 0.82); t_ = cv2.resize(t_, (int(u1 - u0), int(v1 - v0)), interpolation=cv2.INTER_AREA); z = a[m[1]:m[3], m[0]:m[2]]; z[..., :3] = 0; z[..., 3] = 255; z[v0:v1, u0:u1, :3] = np.clip(t_, 0, 255)[..., None]
    return img(a)
def choix_stage(im, k):
    """Gold medal 'right to choose the stage' and its black and white mask."""
    a = arr(im); o = a.copy(); t = (('STAGE', 'PICK'), ('CHOIX', 'DU COL'))[k]; yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for x, plat in ((63.5, [((70, 46, 0, 255), 4.5, 0, 0), ((255, 214, 70, 255), 3, 0, 0), ((20, 14, 4, 255), 1.5, 0, 0), (((255, 255, 255, 255), (225, 220, 210, 255)), 0, 0, 0)]), (193.5, [((0, 0, 0, 255), 0, 0, 0)])):
        r = np.hypot(xx - x, yy - 63.5); d = np.array([np.median(o[:, :, c][(abs(r - 57) < 2) & (yy < 24)]) for c in range(3)]); cote = (r < 61) if x > 128 else (r <= 61); f = np.clip(1 - abs(yy - 40) / 90, 0.55, 1)[..., None]; bande = (np.abs(xx - x) < 66) & (yy < 127)
        if x < 128: a[bande & (r > 62.5)] = 0; a[cote & (r < 53), :3] = (d * f)[cote & (r < 53)]; a[cote & (r >= 53), :3] = (d * (0.82 + 0.18 * f))[cote & (r >= 53)]; a[cote, 3] = 255
        else: a[bande & (r > 61), :3] = 0; a[cote, :3] = 255
        for w, y in ((t[0], 42), (t[1], 84)): h = 31; m, acc = L.masque(w, h, 'rodin', 0, 1.3); m = m.resize((round(m.width * min(1.1, 104 * SS / m.width)), m.height), Image.LANCZOS); poser(a, m, x - m.width / SS / 2, y - h / 2 - acc / SS, h, acc, plat)
    return img(a)
def prime(im, k):
    a = arr(im); F = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(F, [np.array(((82, 92), (172, 48), (186, 76), (240, 108), (232, 152), (116, 234), (76, 228), (58, 205), (56, 130)), np.int32)], 255); lab, st = cv2.connectedComponentsWithStats(((a[..., :3].max(-1) > 90) & (a[..., 3] > 60)).astype(np.uint8))[1:3]; cyan = (a[..., 1] > 50) & (a[..., 0] < 0.42 * a[..., 1]); lab, st = cv2.connectedComponentsWithStats(cyan.astype(np.uint8))[1:3]; cyan &= np.isin(lab, [i for i in range(1, len(st)) if st[i, 2] > 120]); F = cv2.dilate(F, np.ones((25, 25), np.uint8)); cl = (cv2.dilate(((a[..., :3].max(-1) > 72) & (a[..., 3] > 200) & ~cyan).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & (F > 0) & ~cv2.dilate(cyan.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool); c = np.median(a[(F > 0) & ~cl & ~cyan], 0)[:3]; a[cl, :3] = c + np.random.default_rng(5).normal(0, 4, (int(cl.sum()), 1))
    B = [((0, 0, 0, 120), 3, 1, 1), (((255, 255, 255, 255), (235, 255, 255, 255), (110, 250, 250, 255)), 0, 0, 0)]; t = (('WIN', 'BONUS!'), ('BONUS', 'VICTOIRE !'))[k]; incline(a, 130, 112, 112, t[0], 46, 28, B); incline(a, 156, 162, 142, t[1], 34, 28, B); return img(a)
def barriere(im, k):
    a = arr(im); o = a.copy(); z = a[136:364, 97:131]; z[:] = np.median(np.concatenate([o[122:134, 97:131], o[366:376, 97:131]]), 0)[None]; z[..., :3] += np.random.default_rng(3).normal(0, 2.5, z.shape[:2])[..., None]; vertical(a, ('NO ENTRY', 'INTERDIT')[k], 114, 142, 358, 26, [((120, 138, 144, 255), 0, -1, -1), ((8, 12, 14, 255), 0, 1, 1), ((38, 48, 52, 255), 0, 0, 0)], 'rodin'); return img(a)
def medailles(im, k):
    a = arr(im); o = a.copy()
    for x in (170, 246, 322, 398):
        for y0, y1, n, t in ((902, 926, 0, ('LAST', 'MOIS')), (984, 1002, 1, ('STORE', 'SALLE'))):
            z = a[y0:y1, x - 20:x + 20]; z[:] = np.median(np.concatenate([o[y0:y1, x - 24:x - 20], o[y0:y1, x + 21:x + 25]], 1), 1)[:, None]; m, acc = L.masque(t[k], 13, 'rodin', 0, 1.3); m = m.resize((round(min(m.width, 40 * SS)), m.height), Image.LANCZOS); poser(a, m, x - m.width / SS / 2, (y0 + y1 - 13) / 2, 13, acc, [((0, 0, 0, 255), 1.6, 0, 0), ((255, 255, 255, 255), 0, 0, 0)])
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; a[(yy >= 970) & (yy < 984) & (((xx - x) / 20) ** 2 + ((yy - 953) / 29.5) ** 2 < 1)] = np.median(np.concatenate([o[966:970, x - 12:x - 9], o[966:970, x + 9:x + 12]], 1), (0, 1))
    return img(a)
STAMP = [((255, 0, 0, 255), 0, 0, 0)]; DOUBLE = [((0, 0, 0, 90), 2, 1, 2), ((14, 14, 16, 255), 0, 0, 0)]
def zones(im, k):
    a = arr(im); o = a.copy()
    for (x0, y0, x1, y1), h in (((169, 8, 231, 19), 8.5), ((164, 73, 217, 83), 7.5), ((156, 121, 196, 129), 6)):
        z = a[y0:y1, x0:x1]; z[:] = np.median(o[y0:y1, x1 + 4:x1 + 14], 1)[:, None]; m, acc = L.masque(('HOME AREA', 'ZONE')[k], h, 'rodin', 0.2, 1.2); m = m.resize((round(min(m.width, (x1 - x0) * SS)), m.height), Image.LANCZOS); poser(a, m, x0 + 1, (y0 + y1 - h) / 2, h, acc, [((110, 205, 245, 255), 0, 0, 0)])
    return img(a)
def double(y): return [((308, y + 112, 500, y + 164), 'DOUBLE', 'DOUBLE', dict(BR, face='alpha', plat=DOUBLE, haut=0.85)), ((308, y + 164, 500, y + 208), 'ACE', 'ACE', dict(BR, face='alpha', plat=DOUBLE, haut=0.9))]
STYLE = ('RACER STYLE', 'STYLE PILOTE'); NACRE = [((0, 0, 0, 130), 4, 1, 2), ((60, 78, 72, 255), 2, 0, 0), (((255, 255, 255, 255), (205, 222, 214, 255), (250, 255, 250, 255)), 0, 0, 0)]
def unite(b, h):
    """Counter word of the coins: PCS, at the place and in the look of the Japanese one."""
    def f(im, k):
        o = arr(im); a = o.copy(); x0, y0, x1, y1 = b; F = L.visage(o[y0:y1, x0:x1], 'clair'); g = L.boite(F); L.ligne(a, o, b, 'PCS', **dict(V, h=h * 0.62, large=g[2] - g[0] + 6, dy=(g[3] - g[1] - h * 0.62) / 2)); return img(a)
    return f
def monnaie(im, k):
    e = unite((398, 396, 460, 460), 24)(im, k)
    return e if not k else L.appliquer(e, [((x + 20, 338, x + 142, 382), '', 'SORTIE', dict(face='sombre', fond='grain', ef=3, large=114, haut=0.9, plat=[((20, 12, 6, 255), 0, 0, 0)])) for x in (0, 200)], k)
R = {
 'ADVload020_parts_n_D7': un(((10, 194, 500, 254), 'EVENT PREVIEW', 'ÉVÉNEMENT À VENIR', dict(police='serif', ita=0, haut=0.85))),
 'ADVload020_icon_n_D7': un(((16, 460, 172, 490), 'LAST DAY!', 'DERNIER JOUR !', dict(H, fond='vide', face='alpha', ita=0, plat=STAMP))), 'LICload020_event_icon_n_D7': un(((10, 300, 150, 332), 'LAST DAY!', 'DERNIER JOUR !', dict(H, fond='vide', face='alpha', ita=0, plat=STAMP))),
 'ADVrank_E_rank_top10_a_D8': un(*places((4, 78, 206, 148), [((111, 157 + 72 * i, 182, 213 + 72 * i), i + 2) for i in range(4)] + [((317, 14 + 72 * i, 390, 70 + 72 * i), i + 6) for i in range(4)] + [((337, 301, 412, 357), 10)], police='serif', ita=0.1)),
 'LICeven040_rankin_top10_n_D8': un(*places((10, 130, 356, 240), [((183, 262 + 120 * i, 306, 358 + 120 * i), i + 2) for i in range(4)] + [((528, 22 + 120 * i, 655, 118 + 120 * i), i + 6) for i in range(4)] + [((549, 502, 680, 598), 10)], police='serif', ita=0.1)),
 'TMLplad010_plate_a_D8': [((20, 84, 118, 127), 'WINNER', 'GAGNANT', dict(H, police='serif', ita=0.1, plat=OR, haut=0.75, large=84, plancher=0.5))] + [((80, 154 + 70 * i, 114, 196 + 70 * i), *SUFFIXE(i + 2), dict(H, police='serif', ita=0.1, plat=OR, haut=0.75, large=28, al='g', plancher=0.4)) for i in range(9)] + [((18, 786, 118, 826), 'PRIZE', 'PRIX', dict(H, police='serif', ita=0.1, haut=0.85, plat=[((0, 0, 0, 255), 2, 0, 0), (((245, 255, 255, 255), (170, 195, 205, 255)), 0, 0, 0)]))],
 'LICeven040_rankin_cnt_n_D8': lambda im, k: vider(im, (200, 200, 300, 300)), 'CINmain010_cnt_a_D8': unite((200, 216, 300, 324), 34), 'CINmain010_select_a_D8': monnaie, 'TMLcstm010_dcoin_count_a_D8': unite((880, 0, 960, 80), 22), 'TUNmain010_select_cnt_02_n_D8': unite((60, 60, 90, 90), 9), 'GOVmain010_teampoint_cnt_n_D8': [([(100, 300, 200, 400), (200, 300, 300, 400)], 'PTS', 'PTS', dict(V, pas=80, haut=0.9, groupes=(2, 1)))],
 'ADVrank_T_list_icons_a_D8': zones,
 'ADVlive020_style_n_D8': [((6, 652, 356, 745), *STYLE, dict(BR, fond='vide', face='alpha', plat=NACRE, haut=0.72, plancher=0.5)), ((6, 750, 356, 838), *STYLE, dict(H, plat=[((255, 255, 255, 110), 5, 0, 0), ((255, 255, 255, 255), 1.5, 0, 0)], comme=(6, 652, 356, 745)))],
 'LICnewc050_window_n_D7': un(((4, 102, 508, 186), 'INITIAL D LICENSE', 'PERMIS INITIAL D', dict(ita=0, haut=0.85))),
 'LICeven030_unprize_n_D8': deux_moities,
 'RAChud_face_X_main_comment_n_D8': double(0), 'RACmain025_X_face_n_D7': double(776),
 'RSLmain010_infinityrank_n_D8': [((298, 164, 548, 218), 'INFINITY RANK', 'INFINITY RANK', dict(BR, fond='vide', face='alpha', haut=0.75, plat=[((90, 0, 90, 130), 5, 1, 1), ((255, 255, 255, 255), 3, 0, 0), (((200, 20, 150, 255), (110, 20, 190, 255)), 0, 0, 0)]))],
 'RSLmain010_kodo_result_n_D8': dragons,
 'RSLmain021_bg_panel_n_D8': [((34, 20, 168, 58), 'POINTS WON', 'POINTS GAGNÉS', dict(H, haut=0.8, plat=BLANC, al='g', large=128))],
 'VSSmain040_indicate_n_D7': choix_stage, 'XRKmain060_bonus_a_D8': prime, 'ZENmain010_bg_shutter_n_D8': barriere, 'X000_cmn_panel_n_D6': medailles,
 'E000_event_graph_graphlabel_m_D5': un(((6, 28, 46, 46), 'RACERS', 'PILOTES', dict(ita=0, large=44, plancher=0.5, haut=0.8)), ((68, 56, 104, 76), 'RANK', 'RANG', dict(ita=0, large=38, plancher=0.5, haut=0.8))), 'Kmain100_buttonhelp_n_D6': un(((96, 4, 172, 28), 'BATTLE', 'DUEL', dict(ita=0, al='g', h=14, large=72, gras=0))),
 'CRSmain010_frame_dnet_a_D8': [((46, 204, 128, 222), 'TEAM RECORD', "RECORD D'ÉQUIPE", dict(H, face='sombre', plat=[((255, 240, 180, 120), 1, 0, 0), ((40, 24, 0, 255), 0, 0, 0)], h=11, large=78)), ((409, 101, 462, 116), 'TEAM RECORD', "RECORD D'ÉQUIPE", dict(H, face='clair', plat=[((40, 40, 40, 255), 0, 0, 0)], h=7, large=44))],
 'RACmain040_final_lap_main_n_D8': [((16, 153, 124, 174), 'SECTION SCORE', 'SCORE SECTEUR', dict(H, plat=BLANC, haut=0.9, al='g', large=98))],
 'TMLdnet010_other_a_D8': un(((36, 0, 120, 15), 'TERMS OF USE', 'CONDITIONS', dict(face='alpha', plat=NOIR, haut=0.8, large=76, plancher=0.5)), ((58, 15, 102, 30), 'NEXT', 'SUITE', dict(face='alpha', plat=NOIR, haut=0.8, large=44, plancher=0.5))),
 'TMLplad010_frame_K_a_D8': [((44, 38, 236, 80), *MODES[0], dict(BR, fond='grain', ef=6, haut=0.85, plat=None, large=176)), ((254, 56, 312, 76), 'WINS', 'VICT.', dict(G, haut=0.8, al='g', large=46)), ((40, 304, 238, 346), *MODES[4], dict(BR, fond='grain', ef=6, haut=0.85, plat=None, large=176)), ((254, 322, 312, 342), 'WINS', 'VICT.', dict(G, haut=0.8, al='g', large=46))],
 'kex01001_extra_bannar_extra_red_s_D6': [((2, 4, 254, 76), 'EXTRA!', 'HORS-SÉRIE !', dict(V, police='serif', ita=0, face='alpha', haut=0.62, plat=[((230, 10, 10, 110), 6, 0, 0), ((240, 20, 20, 255), 3, 0, 0), ((255, 255, 255, 255), 0, 0, 0)]))],
 'XRZmain040_parts_n_D8': [((24, 143, 78, 154), 'PRIDE', 'FIERTÉ', dict(H, face='sombre', plat=NOIR, h=7, large=48)), ((16, 153, 86, 163), 'NAT. TAG', 'DUO NAT.', dict(H, face='sombre', plat=NOIR, h=7, large=54))],
 'GARnewc040_transmission_03_n_D8': lambda im, k: fv.boite(im, ('MANUAL', 'MANUELLE')[k]),
 'PRTload_01_parts_n_D8': [((420, 433, 960, 505), 'ACCESSORY SHOP', 'ACCESSOIRES', dict(H, haut=0.85))], 'PRTload_02_aero_n_D8': [((390, 433, 980, 505), 'AERO SHOP', 'BOUTIQUE AÉRO', dict(H, haut=0.85))], 'PRTload_03_tuning_n_D8': [((470, 433, 910, 505), 'TUNING', 'TUNING', dict(H, haut=0.85))]}
for t, n in (('05_thum_01', ('WHITE', 'BLANC')), ('06_thum_01', ('INFINITY',) * 2), ('06_thum_02', ('FORMULA', 'FORMULE')), ('06_thum_03', ('FUTURE', 'FUTUR')), ('06_thum_05', ('INITIAL D5',) * 2), ('06_thum_06', ('INITIAL D VER.3',) * 2), ('06_thum_07', ('CLASSIC', 'CLASSIQUE')), ('06_thum_08', ('CYBER',) * 2), ('06_thum_09', ('SINGLE', 'SIMPLE')), ('06_thum_10', ('WIDE', 'LARGE'))): R['RSLmain020_%s_D8' % t] = [((26, 26, 270, 60), *n, dict(G, al='g', large=225, haut=0.9))]
for i, n in enumerate((('NORMAL', 'NORMALE'), ('BLAZE', 'BRASIER'), ('WHIRLWIND', 'TORNADE'), ('LIGHTNING', 'ÉCLAIR'), ('EVIL', 'MALÉFICE'), ('OVERLORD', 'SUPRÊME'), ('SOARING', 'ENVOL'))): R['RSLmain020_07_thum_0%d_D8' % (i + 1)] = [((76, 22, 344, 118), *n, dict(BR, fond='grain', ef=7, haut=0.85, large=250, plancher=0.6, plat=[((0, 0, 0, 170), 5, 2, 2), ((30, 8, 0, 255), 2.5, 0, 0)] + OREE[2:]))]
if __name__ == '__main__': L.produire(R, 'reste3', sys.argv[1:])
