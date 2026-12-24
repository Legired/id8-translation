"""Last screens: Kanto Project lists and letter tiles, player data, results, boost, continue screens, member pages, small badges."""
import numpy as np, cv2, sys
from PIL import Image
import lettrage as L
from famille_conseils import phrase, poser, OMBRE
from famille_hud import COURSES
from famille_reste1 import V, G, H, S, BR, BLANC, OMBRES, OR, ROSE, GRISE, MODES, textes
arr, img, SS = L.arr, L.img, L.SS; SERIF = dict(V, police='serif', ita=0)
VERRE = np.zeros((1024, 1024, 4), np.float32); VERRE[..., 3] = 228
def encre(*c, e=0): return dict(plat=([((255, 255, 255, 235), e, 0, 0)] if e else []) + [((*c, 255), 0, 0, 0)])
def un(*l, **d): return [dict(V, **d)] + [(b, e, f, *o) for b, e, f, *o in l]
# ---- letter tiles: the twelve characters of the project are twelve sprites -> one letter in each
CH = OMBRES + [(((255, 250, 215, 255), (240, 205, 130, 255)), 0, 0, 0)]
TUILES = ('KANTO CLEAR!', 'KANTO VAINCU'); T_NOIR = [((255, 255, 255, 120), 1.5, 0, 0), ((12, 18, 24, 255), 0, 0, 0)]; T_ROUGE = [((255, 255, 255, 255), 2, 0, 0), (((214, 44, 12, 255), (120, 6, 40, 255), (44, 0, 110, 255)), 0, 0, 0)]
def tuiles(a, x0, pas, y0, y1, k, plat, bord=0.16):
    """x0 = centre of the first tile, pas = distance, y0..y1 = height of the tiles."""
    h = y1 - y0
    for i, c in enumerate(TUILES[k]):
        X = x0 + i * pas; u0, u1 = round(X - pas / 2 + pas * 0.07), round(X + pas / 2 - pas * 0.07); z = a[y0 + 2:y1 - 2, u0:u1]; l = z[..., :3].max(-1); fond = z[..., :3].min(-1) >= 105
        r = np.array([np.median(z[y][fond[y]], 0) if fond[y].sum() > 2 else [np.nan] * 4 for y in range(len(z))]); t = np.arange(len(z)); bon = ~np.isnan(r[:, 0])
        if bon.sum() < 3: continue
        r = np.stack([np.interp(t, t[bon], r[bon, n]) for n in range(4)], -1); m = cv2.dilate((~fond).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; z[m] = np.repeat(r[:, None], z.shape[1], 1)[m]
        if c == ' ': continue
        H_ = h * (1 - 2 * bord) ; q, acc = L.masque(c, H_, 'serif', 0, 1.3); w = min(q.width / SS, pas * 0.78); q = q.resize((round(w * SS), q.height), Image.LANCZOS); poser(a, q, X - w / 2, (y0 + y1 - H_) / 2 - acc / SS, H_, acc, plat)
def avec(lignes, *t):
    def f(im, k):
        a = arr(L.appliquer(im, lignes, k))
        for x in t: tuiles(a, *x[:4], k, *x[4:])
        return img(a)
    return f
# ---- tables of the player data
COL = [['akinako', 'usui', 'myogi', 'akagi', 'akina', 'iroha'], ['hakone', 'tsukuba', 'sadamine', 'tsuchisaka', 'momiji', 'happo'], ['nana', 'nagao', 'tsubaki', 'neige']]
TOUR, PENTE, AR, INV = (('CCW', 'GAUCHE'), ('CW', 'DROITE')), (('DH', 'DH'), ('HC', 'HC')), (('OUT', 'ALLER'), ('IN', 'RETOUR')), (('DH', 'DH'), ('REV', 'INV.'))
SENS = {'akinako': TOUR, 'usui': TOUR, 'tsukuba': AR, 'tsuchisaka': AR, 'happo': AR, 'iroha': INV}
TAB = dict(plancher=0.45, fond='grain', ef=4, police='pinceau', gras=1.3, plat=[((0, 0, 0, 170), 2, 1, 1), ((255, 255, 255, 255), 0, 0, 0)])
def tableau(titre, large=False, total=True):
    l = [((58, 42, 246 if large else 212, 78), *titre, dict(BR, fond='grain', ef=6, haut=0.9, plat=None, large=176))]
    if total: l.append(((650, 46, 692, 70), 'TOTAL', 'TOTAL', dict(G, haut=0.8, large=40)))
    for x, c in zip((76, 358, 640), COL):
        for j, n in enumerate(c):
            y = 84 + 54 * j; l.append(((x + 3, y + 8, x + (122 if large else 72), y + 44), *COURSES[n], dict(TAB, haut=0.78, large=112 if large else 68)))
            if not large: l += [((x + 78, y + 2 + 26 * i, x + 126, y + 24 + 26 * i), *d, dict(TAB, h=12, large=40)) for i, d in enumerate(SENS.get(n, PENTE))]
    return l
EPISODES = [('AKINA SPEEDSTARS',) * 2, ('MYOGI NIGHTKIDS',) * 2, ('AKAGI REDSUNS',) * 2, ('EMPEROR',) * 2, ('SEVEN STAR LEAF',) * 2, ('TODO SCHOOL', 'ÉCOLE TODO'), ('NW SAITAMA ALLIANCE', 'ALLIANCE SAITAMA N.-O.'), ('THE LAN EVO MEN', 'LES GARS EN LAN EVO'), ('PURPLE SHADOW',) * 2, ('FAKE PROJECT D', 'FAUX PROJET D'), ('TEAM 246',) * 2, ('R.T KATAGIRI S.V',) * 2, ('TEAM SPIRAL',) * 2, ('SIDEWINDER',) * 2, ('FUJIWARA TOFU SHOP', 'TOFU FUJIWARA'), ('INFINITY RANK',) * 2]
PISTES = [('akinako', 'sec', 'jour'), ('usui', 'sec', 'jour'), ('myogi', 'sec', 'nuit'), ('akagi', 'sec', 'nuit'), ('akina', 'sec', 'nuit'), ('neige',), ('iroha', 'sec', 'nuit'), ('happo', 'sec', 'nuit'), ('sadamine', 'sec', 'nuit'), ('tsuchisaka', 'sec', 'jour'), ('tsukuba', 'sec', 'nuit'), ('nana', 'sec', 'jour'), ('nagao', 'sec', 'nuit'), ('nana', 'pluie', 'nuit'), ('tsubaki', 'sec', 'nuit'), ('tsubaki', 'sec', 'nuit')]
NOMS = ['KENJI', 'KOICHIRO IKETANI', 'TAKESHI NAKAZATO', 'KEISUKE TAKAHASHI', 'KENJI', 'KEISUKE TAKAHASHI', 'SEIJI IWAKI', 'JUNRO KAWAI', 'SMILEY SAKAI', 'KYOKO IWASE', 'WATARU AKIYAMA', 'TAKUMI FUJIWARA', ('LAN EVO VI MAN', 'PILOTE EVO VI'), 'KOZO HOSHINO', 'KOBAYAKAWA', 'HIDEO MINAGAWA', 'RYUJI IKEDA', 'GO HOJO', 'KEISUKE TAKAHASHI',
        'ITSUKI TAKEUCHI', 'MAKO SATO & SAYUKI', 'SHINGO SHOJI', 'RYOSUKE TAKAHASHI', 'KOICHIRO IKETANI', 'TAKUMI FUJIWARA', 'KYOICHI SUDO', 'TORU SUETSUGU', 'DAIKI NINOMIYA', 'NOBUHIKO AKIYAMA', 'SAKAMOTO', 'KEISUKE TAKAHASHI', ('LAN EVO V MAN', 'PILOTE EVO V'), 'TOSHIYA JOSHIMA', 'SATOSHI OMIYA', 'KAI KOGASHIWA', 'HIROYA OKUYAMA', 'SHINJI INUI', 'TAKUMI FUJIWARA']
paire = lambda n: n if isinstance(n, tuple) else (n, n)
VICT = ('W', 'V'); STREAK = [((132, 386, 500, 416), 'NEW PARTNER BONUS!!', 'BONUS PARTENAIRE !!'), ((132, 428, 500, 458), 'NEW RIVAL BONUS!!', 'BONUS RIVAL !!'), ((132, 470, 500, 500), '2 NATIONAL TAG WINS!!', '2 VICT. DUO NATIONAL !!')]
def rang_parcours(im, k):
    EASY, MID, HARD, EXP = (('EASY', 'MID', 'HARD', 'EXPERT'), ('FACILE', 'MOYEN', 'DUR', 'EXPERT'))[k]; LG = ('LENGTH', 'LONGUEUR')[k]; l = []
    for x0, x1, r in ((22, 106, [EASY, MID, MID, MID, MID, HARD, HARD, HARD]), (228, 348, [HARD] * 3 + [EXP] * 5)):
        for i, n in enumerate(r):
            y = 102 + 50 * i; w = 70 if r[-1] == EXP and i < 3 else (72 if x0 < 200 else 98); l.append(((x0 if x0 < 200 or i > 2 else 242, y, x1 if x0 < 200 or i > 2 else 324, y + 46), n, n, dict(haut=0.84, large=w))); xs = 116 if x0 < 200 else 338 if i < 3 else 352
            l.append(((xs, y + 4, xs + 60, y + 20), ('1 LAP', '1 TOUR')[k] if x0 < 200 and i < 2 else LG, ('1 LAP', '1 TOUR')[k] if x0 < 200 and i < 2 else LG, dict(al='g', large=56)))
    l += [((200, 132 + 50 * i, 218, 150 + 50 * i), '', '') for i in (0, 1)]; return L.appliquer(im, l, k, V)
def rafraichi(im, k):
    """Stage select title screens of the license: the letters and their rim go, dark picture behind filled softly."""
    a = arr(im); o = a.copy()
    for b, s in (((76, 22, 360, 94), 0), ((516, 22, 806, 94), 0), ((56, 284, 396, 360), 0), ((496, 284, 834, 360), 0)):
        x0, y0, x1, y1 = b; z = o[y0:y1, x0:x1]; l = z[..., :3].max(-1); F = cv2.morphologyEx((l > 105).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)) > 0; F[:14] = False; L.fondre(a, o, b, F, 'grain', 3)
    ac = lambda c: [((0, 0, 0, 120), 7, 1, 2), ((0, 0, 0, 255), 5, 0, 0)] + c
    CY = ac([(((250, 255, 255, 255), (130, 225, 240, 255), (235, 255, 255, 255)), 4, 0, 0), (((10, 90, 110, 255), (4, 24, 40, 255), (20, 120, 140, 255)), 0, 0, 0)]); CU = ac([(((255, 235, 215, 255), (215, 150, 115, 255), (255, 225, 200, 255)), 4, 0, 0), (((110, 60, 40, 255), (40, 16, 10, 255), (125, 72, 50, 255)), 0, 0, 0)]); t = (('MODE SELECT', 'FACTORY MENU'), ('CHOIX DU MODE', 'MENU GARAGE'))[k]
    for x, y, w, h, n, p, pas in ((78, 40, 284, 42, 0, CY, 0), (518, 40, 284, 42, 0, CU, 0), (62, 300, 326, 42, 1, CY, 0), (502, 300, 326, 42, 1, CU, 0)): phrase_plat(a, x, y, w, t[n], h, p)
    for x0, x1, n in ((40, 182, 0), (248, 418, 1)):
        z = a[540:576, x0:x1]; z[:] = (0, 0, 0, 255); a[522:540, x0:x1] = o[522:540, (183, 419)[n]][:, None]
        phrase_plat(a, (39, 247)[n], 540, (142, 163)[n], t[n], 21, [((255, 255, 255, 110), 4, 0, 0), ((255, 255, 255, 255), 2.4, 0, 0), ((70, 70, 70, 255), 0, 0, 0)])
    e = arr(L.appliquer(img(a), [((x, y, x + 110, y + 34), 'STAMP', 'TAMPON', G) for x, y in ((150, 706), (588, 710))] + [((x, y, x + w, y + 36), 'BONUS!!', 'BONUS !!', dict(G, large=100)) for x, y, w in ((150, 740, 116), (588, 742, 104))] + [b for x in (430, 710) for b in (((x + 12, 690, x + 98, 710), 'STAMPS =', 'TAMPON =', G), ((x + 2, 712, x + 118, 746), 'D-COIN', 'D-COIN', G), ((x + 2, 746, x + 118, 776), 'BONUS!!', 'BONUS !!', G))] + [((x + dx, y, x + dx + w, y + 26), None, t, dict(fond='lisse', ef=3, plancher=0.6, al='g')) for dx in (0, 440) for x, y, w, t in ((70, 198, 188, 'LANCER LE JEU'), (84, 458, 162, 'GARAGE'))], k)); return img(e)
def phrase_plat(a, x, y, w, txt, h, plat, police='rodin', ita=0.2, al='c'):
    m, acc = L.masque(txt, h, police, ita); r = min(1, w * SS / m.width)
    if r < 0.5: raise L.TropLong(txt)
    m = m.resize((round(m.width * r), m.height), Image.LANCZOS); poser(a, m, x + (w - m.width / SS) / 2 if al == 'c' else x, y - acc / SS, h, acc, plat)
def rond(im, k):
    """Round badge 'right to choose the course' and its black and white copy."""
    a = arr(im); t = (('COURSE', 'CHOICE'), ('CHOIX DU', 'COL'))[k]
    for x, fond, plat in ((0, ((16, 96, 112, 255), (6, 40, 52, 255)), [((0, 0, 0, 255), 4.5, 0, 0), (((255, 255, 255, 255), (150, 225, 240, 255), (255, 255, 255, 255)), 2.6, 0, 0), (((10, 80, 100, 255), (2, 18, 30, 255)), 0, 0, 0)]), (128, ((255, 255, 255, 255),) * 2, [((255, 255, 255, 255), 3, 0, 0), ((0, 0, 0, 255), 0.2, 0, 0)])):
        yy, xx = np.mgrid[0:128, 0:128]; d = np.hypot(xx - 64, yy - 64); z = a[:128, x:x + 128]
        anneau = np.stack([np.median(z[(d > r - 0.7) & (d < r + 0.7) & ((yy < 22) | (yy > 108))], 0) if ((d > r - 0.7) & (d < r + 0.7) & ((yy < 22) | (yy > 108))).any() else (0, 0, 0, 0) for r in range(0, 92)]); m = (d >= 36) & (yy > 20) & (yy < 110); z[m] = anneau[np.clip(np.round(d[m]), 0, 91).astype(int)]
        c = np.array(fond, float); g = (yy / 127)[..., None]; i = d < 43; z[i] = (c[0] * (1 - g) + c[1] * g)[i]; dehors = (d > 64) & (yy > 20) & (yy < 110); z[dehors] = (0, 0, 0, 255 if x else 0)
        for j, (n, y) in enumerate(zip(t, (30, 69))): phrase_plat(a, x + 9, y, 110, n, 29, plat)
    return img(a)
def donnees(im, k):
    a = arr(im); o = a.copy()
    for b in ((30, 10, 316, 100), (34, 124, 340, 302)): L.fondre(a, o, b, L.visage(o[b[1]:b[3], b[0]:b[2]], 'clair'), 'grain', 2)
    J, R_, O = (250, 190, 70, 255), (226, 84, 60, 255), (190, 110, 74, 255)
    def t(x, y, w, p, h, c): phrase(a, x, y, w, p[k], h, c, c, mini=0.5)
    t(36, 18, 270, ('DATA CARRIED OVER', 'DONNÉES CONSERVÉES'), 20, J); t(50, 58, 260, ('・GARAGE (3 CARS)', '・GARAGE (3 VOITURES)'), 12, J); t(50, 78, 260, ('・KANTO PROJECT CLEARS', '・TOURS DU PROJET KANTO'), 12, J); t(40, 127, 190, ('DATA NOT CARRIED OVER', 'DONNÉES NON CONSERVÉES'), 11, R_)
    G_ = [('DRIVER NAME', 'NOM DE PILOTE'), ('MY CHARA', 'AVATAR'), ('MY FRAME', 'CADRE'), ("DRIVER'S POINTS", 'POINTS PILOTE'), ('RACER CLASS', 'CLASSE PILOTE'), ('MATCHING GROUP', 'GROUPE DE MATCH')]; D = [('PROJECT D MISSION', 'MISSION PROJET D'), ('TUNING',) * 2, ('EXTERIOR PARTS', 'PIÈCES EXTÉRIEURES'), ('CROSS EMBLEM',) * 2, ('RESULTS (WINS, TIMES)', 'BILANS (VICT., TEMPS)'), ('PRIDE', 'FIERTÉ'), ('EVENT STICKERS', 'STICKERS ÉVÉNEMENT')]
    for i, p in enumerate(G_): t(48, 149 + 14 * i, 120, tuple('・' + s for s in p), 8, O)
    for i, p in enumerate(D): t(174, 149 + (0, 14, 28, 42, 53, 64, 75)[i], 130, tuple('・' + s for s in p), 8, O)
    t(44, 244, 140, ('(D.NET MEMBERS)', '(MEMBRES D.NET)'), 8, O)
    for i, p in enumerate([('PARTS STOCKER', 'STOCK DE PIÈCES'), ('MY CHARA CLOSET', "GARDE-ROBE DE L'AVATAR"), ('RACER TEAM', 'ÉQUIPE DE PILOTES')]): t(48, 255 + 11 * i, 140, tuple('・' + s for s in p), 8, O)
    return img(a)
def touches(im, k):
    """Name entry: the four function keys (hiragana, katakana, letters, end); the key of the page shown is dim. The kana keys type kana and stay.
    Empty keys: the rim stays untouched, the inside is a smooth surface fitted to the pixels that no sign or shadow covers, read from all keys of the same colour."""
    o = arr(im); p = o.copy(); X0, X1, Y = 738, 782, (98, 142, 186); z = lambda a, y: a[y:y + 40, X0:X1]; tout = [arr(L.charger('LICnewc050_key0%d_a_D8' % i)) for i in (1, 2, 3)]; vif = lambda a, y: np.percentile(z(a, y)[..., 1], 90) > 170
    yy, xx = np.mgrid[0:40, 0:X1 - X0]; u, v = (xx - 21.5) / 15, (yy - 20) / 15; B = np.stack([u ** m * v ** n for m in range(5) for n in range(5 - m)], -1); I = np.zeros(xx.shape, np.float32); I[5:35, 8:38] = 1; dedans = I > 0; doux = cv2.GaussianBlur(I, (0, 0), 0.8)[..., None] * I[..., None]
    def vide(cles, signe):
        P, C = [], []
        for c in cles: libre = dedans & (cv2.dilate((signe(c) & dedans).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0); P.append(B[libre]); C.append(c[libre][:, :3])
        P, C = np.concatenate(P), np.concatenate(C); w = np.ones(len(P), bool)
        for _ in range(6): M = np.linalg.lstsq(P[w], C[w], rcond=None)[0]; e = np.abs(P @ M - C).max(-1); w = e < max(12, 1.5 * np.median(e))
        return np.clip(B @ M, 0, 255)
    def pose(y, s): zz = z(p, y); zz[..., :3] = zz[..., :3] * (1 - doux) + s * doux
    for e, f in ((True, lambda c: c[..., 1] > 170), (False, lambda c: c[..., 0] > 38)):
        s = vide([z(a, y) for a in tout for y in Y if vif(a, y) == e], f); [pose(y, s) for y in Y if vif(o, y) == e]
        if e: rouge = s[..., 1:2] * (0.8, 0.24, 0.12)      # the red key has one sign only: the green surface in its colour
    pose(230, rouge)
    q = dict(G, fond=p, ita=0, face=lambda z: np.ones(z.shape[:2], bool), haut=1, h=13, plancher=0.5, large=29)
    vert = lambda y: dict(q, plat=[((0, 40, 24, 255), 1.5, 0, 0), ((60, 235, 160, 255), 0, 0, 0)] if vif(o, y) else [((0, 13, 13, 255), 1.5, 0, 0), ((83, 126, 113, 255), 0, 0, 0)])
    return L.appliquer(im, [((742, y + 4, 778, y + 36), t, t, vert(y)) for y, t in zip(Y, ('HIRA', 'KATA', 'ABC'))] + [((742, 234, 778, 266), 'END', 'FIN', dict(q, plat=[((60, 10, 0, 255), 1.5, 0, 0), ((255, 110, 70, 255), 0, 0, 0)]))], k)
def appel(im, k):
    """Ring around the arrows before an online battle: the words follow the circle, twice, as in the original."""
    a = arr(im); X, Y, r0, r1 = 215, 115, 30.6, 38.2; yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; d = np.hypot(xx - X, yy - Y); m = d < 42
    cote = m & (np.abs(yy - Y) < 9); pic = [max(np.arange(u, v, 0.1), key=lambda g: a[cote & (np.abs(d - g) < 0.35), 3].mean()) for u, v in ((27, 31), (38, 41.5))]; a[m, 3] = 0; a[m, :3] = 255      # both circles again, where the sides without letters show them
    a[m, 3] = 255 * np.clip(np.max([1.15 - np.abs(d[m] - g) for g in pic], 0), 0, 1)
    C = 2 * np.pi * (r0 + r1) / 2; q, acc = L.masque(('BATTLE TALK', 'PARLE AU RIVAL')[k], 5.6, 'rodin', 0, 1.3); n = 4; H = 8 * SS * n
    b = Image.new('L', (round(C * SS), 8 * SS)); w = min(q.width, round(C * SS * 0.36)); q = q.resize((w, q.height), Image.LANCZOS); [b.paste(q, (round(C * SS * u - w / 2), round(1.2 * SS - acc))) for u in (0.25, 0.75)]; b = np.array(b, np.float32)
    Z = 4; yy, xx = (np.mgrid[0:84 * Z, 0:84 * Z] + 0.5) / Z - 42; t = np.arctan2(yy, xx) / (2 * np.pi) + 0.5; e = (r1 + 0.2 - np.hypot(xx, yy)) * SS      # 0.25 = top of the circle
    c = cv2.resize(cv2.remap(b, (t * b.shape[1]).astype(np.float32), e.astype(np.float32), cv2.INTER_LINEAR, borderValue=0), (84, 84), interpolation=cv2.INTER_AREA); z = a[Y - 42:Y + 42, X - 42:X + 42]; v = c > z[..., 3]; z[v, :3] = 255; z[..., 3] = np.maximum(z[..., 3], c)
    return img(a)
def vider(im, *boites):
    """Sprites left empty on purpose (counter words that no other language needs), shadow included."""
    a = arr(im)
    for x0, y0, x1, y1 in boites: a[y0:y1, x0:x1] = 0
    return img(a)
def capture(im, k):
    """Screen shot bubbles: white one, blue one (each row filled from its own free columns)."""
    q = dict(S, fond='h', haut=0.9, large=150, al='g', plat=[((20, 20, 24, 255), 0, 0, 0)]); a = arr(L.appliquer(im, [((32, 113, 202, 130), 'TAKE A SCREEN SHOT', 'PRENDRE UNE PHOTO', q), ((32, 131, 202, 147), 'OF THIS RACE', 'DE CETTE COURSE', q)], k)); B = [((255, 255, 255, 255), 0, 0, 0)]
    for y in range(174, 208): x = 224 if y < 191 else 220; a[y, 27:x] = np.median(a[y, 223:226] if y < 191 else a[y, 170:212], 0)
    for x, y, t in ((31, 177, ('SCREEN SHOT TAKEN', 'PHOTO PRISE')), (28, 193, ('(CHOOSE AFTER THE GAME)', '(CHOIX EN FIN DE PARTIE)'))): phrase_plat(a, x, y, 186, t[k], 10.5, B, al='g')
    return img(a)
def gratuit(im, k):
    a = arr(im); o = a.copy(); b = (70, 44, 645, 92); L.fondre(a, o, b, L.visage(o[b[1]:b[3], b[0]:b[2]], 'clair'), 'grain', 5); B = OMBRES + [((255, 255, 255, 255), 0, 0, 0)]
    for x, w, t, p in (((78, 92, 'FREE:', OR), (182, 452, 'TRY A NATIONAL TAG BATTLE', B)), ((78, 128, 'GRATUIT :', OR), (216, 420, 'TENTE LE DUO NATIONAL', B)))[k]: phrase_plat(a, x, 58, w, t, 22, p, al='g')
    return img(a)
R = {
 'GARnewc010_bg_main_n_D8': [((396, 547, 507, 561), 'DEFAULT COLORS', 'COULEURS DE BASE', dict(G, fond='grain', haut=0.95))],
 'ADVrank_E_top02_a_D8': [((x0, 172, x1, 194), *t, dict(G, fond='grain', al='g', haut=0.85, large=w)) for x0, x1, w, t in ((389, 458, 76, ('CAR:', 'VOITURE :')), (758, 832, 74, ('HOME AREA:', 'RÉGION :')), (906, 962, 60, ('TEAM:', 'ÉQUIPE :')))],
 'XRSmain030_base_n_D8': [((327, 720, 451, 733), 'TAG GROUP', 'GROUPE DUO', dict(G, face='sombre', fond='h', h=8.5, large=110, plat=[((8, 22, 60, 255), 0, 0, 0)])), ((524, 756, 586, 776), 'CAR:', 'VOITURE :', dict(G, face='alpha', fond='vide', al='g', haut=0.8, large=64, plat=[((0, 0, 0, 255), 0, 1, 1), ((84, 132, 152, 255), 0, 0, 0)])), ((26, 705, 110, 735), None, 'TOI', dict(V, ita=0.1)), ((142, 705, 246, 735), None, 'PARTENAIRE', dict(V, ita=0.1))],
 'ZENmain080_appeal_n_D8': appel,
 'XRKmain050_progress_n_D7': avec([((4, 88, 307, 124), 'TWO GENIUSES UNITE..', 'DEUX GÉNIES RÉUNIS...', dict(SERIF, haut=0.85)), ((314, 88, 922, 124), 'AND THE PROJECT ENTERS A NEW STAGE..!!', 'LE PROJET ENTRE DANS UNE NOUVELLE ÈRE... !!', dict(SERIF, haut=0.85))], (32.5, 64, 3, 59, T_NOIR)),
 'XRKmain050_succeeded_n_D7': lambda im, k: succes(im, k),
 'XRKmain010_circuit_a_D8': avec([], (28, 42.05, 9, 44, T_NOIR), (28, 42.05, 67, 103, T_ROUGE)), 'TMLplad010_other_a_D8': lambda im, k: profil(im, k),
 'XRKmain010_plate_n_D7': avec([((586, 236, 820, 301), 'STAGE', 'CHOIX DE', dict(V, large=180)), ((600, 301, 800, 370), 'SELECT', "L'ÉTAPE", dict(V, large=170))], (21, 28.05, 481, 503, T_NOIR), (366, 28.3, 481, 504, T_ROUGE)),
 'XRKmain010_course_n_D7': [((10, 34 + 32 * i, 206 if i < 2 else 254, 62 + 32 * i), *[' / '.join(COURSES[c][k] for c in p) for k in (0, 1)], dict(BR, al='d', large=196 if i < 2 else 240, haut=0.85, plancher=0.45)) for i, p in enumerate(PISTES)] + [((214, 40 + 32 * i, 245, 55 + 32 * i), '2 LAPS', '2 TOURS', dict(H, fond=VERRE, ita=0, haut=0.8, plancher=0.4, plat=[((255, 255, 255, 255), 0, 0, 0)])) for i in (0, 1)],
 'XRKmain010_bg_name_a_D8': [((2, 30 + 30 * i, 158, 58 + 30 * i), *paire(n), dict(V, al='d' if i < 19 else 'g', large=140, h=13)) for i, n in enumerate(NOMS)],
 'TMLplad010_frame_T_a_D8': tableau(MODES[1], total=False), 'TMLplad010_frame_Z_a_D8': tableau(MODES[2]), 'TMLplad010_frame_XV_a_D8': tableau(MODES[6]), 'TMLplad010_frame_ZX_a_D8': tableau(MODES[5], large=True),
 'TMLplad010_frame_E_a_D8': [((58, 42, 222, 78), *MODES[3], dict(BR, fond='grain', ef=6, haut=0.9, large=176))],
 'TMLplad010_episode_a_D8': [((10 + 280 * (i % 3), 7 + 40 * (i // 3), 202 + 280 * (i % 3), 33 + 40 * (i // 3)), *n, dict(BR, face='sombre', fond='grain', ef=4, al='g', large=196, haut=0.9, plancher=0.5, plat=[((255, 255, 255, 200), 2, 0, 0), ((14, 8, 20, 255), 0, 0, 0)])) for i, n in enumerate(EPISODES)],
 'TMLplad010_cnt_plofile_a_D8': un(((300, 2, 324, 28), 'x', 'x')), 'TMLplad010_cnt_M_a_D8': un(((221, 2, 242, 24), *VICT, dict(dx=2))), 'TMLplad010_cnt_L_a_D8': un(((364, 2, 392, 40), *VICT, dict(dx=2))), 'TMLplad010_rankin_cnt_a_D8': lambda im, k: vider(im, (502, 0, 552, 60)), 'RACopen010_V_count_a_D8': un(((260, 4, 286, 30), *VICT)),
 'TUNmain010_change_n_D8': [((60, 56, 206, 78), 'CHANGE PAYMENT', 'MODE DE PAIEMENT', dict(H, face='sombre', haut=0.8))],
 'TUNmain010_select_n_D8': lambda im, k: tuning(im, k),
 'XRSmain030_title_n_D7': un(((0, 0, 284, 74), 'ROUTE', 'CHOIX DE'), ((0, 74, 284, 136), 'ENTRY', 'ROUTE'), ((284, 0, 512, 77), 'TAG', 'EN'), ((284, 77, 512, 168), 'UP', 'DUO'), ((186, 168, 512, 256), 'MODE SELECT', 'CHOIX DU MODE')),
 'XRSmode070_notice_a_D8': [((26, 20, 176, 39), 'YOU CAN PLAY THIS', 'JOUABLE UNE FOIS', H), ((26, 40, 106, 58), 'ONCE ONLINE!', 'EN LIGNE !', dict(H, al='g', large=130)), ((18, 102, 180, 120), 'PLAY IT AS A TAG WITH', 'JOUE EN DUO AVEC', H), ((18, 121, 184, 138), 'INITIAL D LICENSES', 'DES PERMIS INITIAL D', H)],
 'XRVmain070_gauge_body_n_D7': un(((404, 402, 876, 484), 'BOOST BALANCE', 'PARTAGE DU BOOST', dict(haut=0.9))),
 'ZENmain060_indicate_parts_n_D8': rond,
 'ZENmain070_record_n_D8': un(((198, 2, 222, 20), *VICT), ((18, 76, 106, 92), 'DOWN/CCW/OUT', 'DH/GAUCHE/ALLER'), ((124, 76, 240, 92), 'UP/CW/IN/REVERSE', 'HC/DROITE/RETOUR/INV.')) + [((336, 161 + 20 * i, 426, 179 + 20 * i), *COURSES[c], dict(G, haut=0.78, large=74)) for i, c in enumerate(sum(COL, []))],
 'ZENmain020_search_text_n_D8': un(((74, 10, 386, 48), 'SEARCHING FOR RIVAL', 'RECHERCHE DE RIVAL')),
 'ZENmain080_boost_parts_n_D8': un(((50, 4, 460, 70), 'BOOST SELECT', 'CHOIX DU BOOST', dict(haut=0.88)), ((270, 172, 480, 218), 'BOOST ON', 'BOOST ON'), ((260, 224, 490, 270), 'BOOST OFF', 'BOOST OFF'), ((22, 274, 432, 332), 'BATTLE: BOOST ON', 'DUEL : BOOST ON', dict(haut=0.88)), ((4, 338, 444, 396), 'BATTLE: BOOST OFF', 'DUEL : BOOST OFF', dict(haut=0.88))),
 'ZENmain060_vs_ace_n_D8': lambda im, k: as_sega(im, k),
 'RSL010_ET_best_n_D6': [((3, 5, 171, 25), 'NEW EVENT BEST!', 'NOUVEAU RECORD ÉVÉNEMENT !', dict(H, plat=[((255, 255, 255, 255), 0, 0, 0)], haut=0.82, large=160))],
 'PRTload_04_stepup_n_D8': [((420, 438, 940, 502), 'STEP UP', 'ÉVOLUTION', dict(H, haut=0.9))],
 'Common_inst_dialog_temp_m': [((106, y, 146, y + 22), 'SELECT', 'CHOISIR', dict(H, ita=0, haut=0.8, al='g', large=62)) for y in (12, 76)] + [((242, y, 282, y + 22), 'OK', 'OK', dict(H, ita=0, haut=0.8, al='g')) for y in (12, 76)] + [((386, 76, 426, 98), 'BACK', 'RETOUR', dict(H, ita=0, haut=0.8, al='g', large=62))],
 'RAC000_wait_sync_m': un(((44, 0, 480, 64), 'PREPARING NATIONAL BATTLE', 'DUEL NATIONAL EN PRÉPARATION')),
 'XRKmain060_wording_a_D8': gratuit,
 'RACload010_XK_rule_a_D8': lambda im, k: regle(im, k),
 'RACload010_XK_dialog_a_D8': lambda im, k: bulle(im, k),
 'XRVmain040_base_DDH_n_D7': [((502, 316, 648, 333), 'TAG GROUP', 'GROUPE DUO', dict(H, h=10.5, large=120))],
 'RSLmain010_event_ED_n_D8': lambda im, k: fleche(im, k),
 'RACmain020_start_accel_a_D8': [((150, 156, 360, 198), 'GAS ON!', 'GAZ ON !', dict(H, haut=0.9)), ((150, 448, 360, 490), 'GAS ON!', 'GAZ ON !', dict(V, face='alpha', comme=(150, 156, 360, 198)))],
 'RSLmain010_dpoint_n_D8': un(((54, 74, 270, 106), "DRIVER'S POINTS", 'POINTS PILOTE'), ((62, 218, 168, 252), 'TOTAL', 'TOTAL', dict(H)), ((2, 284, 130, 306), 'RACE POINTS', 'POINTS DE COURSE'), ((172, 284, 326, 306), 'DRIFT BONUS', 'BONUS DE DRIFT'), ((2, 314, 168, 336), '2-WIN STREAK BONUS', 'BONUS 2 VICTOIRES'), ((170, 314, 340, 336), '3-WIN STREAK BONUS', 'BONUS 3 VICTOIRES')),
 'RSLmain010_event_EZ_n_D8': [((48, 10, 140, 27), 'TOTAL TIME', 'TEMPS TOTAL', H), ((80, 124, 162, 142), 'SCORE WON', 'SCORE GAGNÉ', H), ((96, 176, 198, 195), 'SECTION SCORE', 'SCORE SECTEUR', G), ((104, 216, 188, 235), 'WIN SCORE', 'SCORE VICT.', G), ((26, 256, 104, 273), 'STREAK BONUS', 'BONUS SÉRIE', H)],
 'RSLmain010_time_rankin_n_D8': [((160, 138, 244, 172), 'STORE', 'SALLE', dict(G, large=110, al='g')), ((470, 138, 522, 172), '', '', H), ((160, 198, 244, 232), 'NATIONAL', 'NATIONAL', dict(G, large=124, al='g')), ((470, 198, 522, 232), '', '', H)],
 'RSLmain010_screenshot_n_D8': lambda im, k: capture(im, k),
 'RSLmain021_pride_base_n_D8': [((364, 6, 626, 72), 'PRIDE', 'FIERTÉ', dict(G, plat=[((0, 0, 0, 120), 6, 2, 2), ((20, 26, 34, 255), 4, 0, 0), (((255, 255, 255, 255), (205, 222, 226, 255), (140, 166, 176, 255), (250, 255, 255, 255)), 0, 0, 0)], ef=7)), ((8, 256, 178, 294), *MODES[2], dict(V, face='alpha', haut=0.72, large=158, plat=[((255, 255, 255, 110), 4.5, 0, 0), ((255, 255, 255, 255), 2.5, 0, 0), (((190, 20, 16, 255), (90, 0, 0, 255), (170, 20, 16, 255)), 0, 0, 0)])), ((180, 256, 354, 294), *MODES[5], dict(V, face='alpha', haut=0.72, large=158, plat=[((255, 255, 255, 110), 4.5, 0, 0), ((255, 255, 255, 255), 2.5, 0, 0), (((10, 130, 130, 255), (0, 60, 70, 255), (10, 120, 120, 255)), 0, 0, 0)]))],
 'RSLmain070_mychara_gauge_n_D7': [((80, 32, 546, 108), 'MY CHARA GAUGE', "JAUGE D'AVATAR", dict(H, haut=0.9)), ((70, 200, 562, 230), 'TEAM UP OR BATTLE TO FILL THE GAUGE!', 'DUOS ET DUELS REMPLISSENT LA JAUGE !', dict(H, plat=BLANC, haut=0.75)), ((88, 232, 540, 264), 'FILL IT TO GET MY CHARA PARTS!', 'REMPLIS-LA POUR GAGNER DES PIÈCES !', H)] + [(b, e, f, V) for b, e, f in STREAK] + [((284, 520, 520, 560), 'MY CHARA GAUGE', "JAUGE D'AVATAR", V), ((8, 572, 440, 636), 'SLOT CHANCE!!', 'SLOT CHANCE !!', V)],
 'RSLmain070_base_n_D8': [((154, 164, 856, 194), 'BATTLES AND TAG BATTLES FILL THE MY CHARA GAUGE!', 'DUELS ET DUELS EN DUO REMPLISSENT LA JAUGE !', G), ((108, 198, 904, 266), 'FILL THE GAUGE AND GET MY CHARA PARTS!', 'REMPLIS LA JAUGE ET GAGNE DES PIÈCES !', dict(BR, fond='grain', ef=5, haut=0.7, plancher=0.5)), ((52, 380, 452, 416), 'FILL THE GAUGE AND GET MY CHARA PARTS!', 'REMPLIS LA JAUGE ET GAGNE DES PIÈCES !', dict(BR, fond='h', haut=0.7, plancher=0.5)), ((52, 432, 452, 466), 'FILL THE GAUGE AND GET MY CHARA PARTS!', 'REMPLIS LA JAUGE ET GAGNE DES PIÈCES !', dict(BR, fond='h', haut=0.7, plancher=0.5, plat=[((255, 255, 255, 90), 5, 0, 0), ((255, 255, 255, 255), 0.5, 0, 0)]))]
   + [((516, 286 + 50 * i, 968, 324 + 50 * i), *t, V) for i, t in enumerate([('NEW PARTNER BONUS!!', 'BONUS PARTENAIRE !!'), ('NEW RIVAL BONUS!!', 'BONUS RIVAL !!'), ('2 NATIONAL TAG WINS BONUS!!', 'BONUS 2 VICT. DUO NATIONAL !!'), ('3 NATIONAL WINS BONUS!!', 'BONUS 3 VICT. NATIONALES !!')])] + [((34, 494, 952, 588), 'SLOT CHANCE!!', 'SLOT CHANCE !!', dict(V, haut=0.92))],
 'TMLdnet010_info_a_D8': [b for y in (0, 300) for b in (((30, 22 + y, 130, 44 + y), 'MEMBER UNTIL', "MEMBRE JUSQU'AU", G), ((310, 46 + y, 362, 70 + y), '', '', G), ((380, 46 + y, 426, 70 + y), 'LEFT', 'RESTE', G), ((486, 46 + y, 514, 70 + y), 'D.', 'J.', G))] + [((78, 184, 472, 216), "YOU ARE NOT A D.NET MEMBER", "TU N'ES PAS MEMBRE DU D.NET", G), ((48, 476, 500, 508), 'REGISTERED BY MOBILE PHONE OR PC', 'INSCRIT VIA MOBILE OU PC', G)],
 'TMLslot010_icon_mych_n_D8': [((62 if i == 4 else 90, 124 + 80 * i, 146, 148 + 80 * i), *t, dict(G, police='serif', al='d', large=66, haut=0.82)) for i, t in enumerate([('FACE', 'VISAGE'), ('OUTFIT', 'TENUE'), ('EYES', 'YEUX'), ('MOUTH', 'BOUCHE'), ('ACCESSORY', 'ACCESSOIRE'), ('GLASSES', 'LUNETTES'), ('HAIR', 'CHEVEUX')])],
 'TMLslot020_stock_n_D8': [((124, 126, 296, 154), 'STOCKED!', 'MIS EN STOCK !', H)], 'TMLslot010_cmn_notice_n_D8': [((32, 20, 200, 42), 'PRESS TO STOP!!', 'APPUIE : STOP !!', dict(H, face='sombre', haut=0.9))],
 'CNTmain020_T_img_a_D8': [((30, 50, 530, 102), 'YOUR LAST RUN APPEARS..!!', 'TON DERNIER PASSAGE REVIENT...!!', dict(G, police='serif', ef=8, plat=[((0, 160, 90, 120), 6, 0, 0), ((0, 200, 120, 200), 4, 0, 0), ((255, 255, 255, 255), 0, 0, 0)])), ((66, 328, 514, 350), 'KEEP RETRYING AND THE GHOST STAYS.', 'LE GHOST RESTE TANT QUE TU RÉESSAIES.', dict(V, plat=[((0, 0, 0, 120), 3.5, 1, 1), ((0, 30, 14, 255), 1.6, 0, 0), (((90, 255, 150, 255), (20, 225, 110, 255)), 0, 0, 0)])), ((66, 351, 424, 372), 'USE A D-COIN NEXT TIME TO OVERWRITE IT.', 'UN D-COIN PERMETTRA DE LE REMPLACER.', dict(V, al='g', large=448, plat=[((0, 0, 0, 120), 3.5, 1, 1), ((0, 30, 14, 255), 1.6, 0, 0), (((90, 255, 150, 255), (20, 225, 110, 255)), 0, 0, 0)]))],
 'CNTmain040_victories_n_D6': [((50, 32, 362, 64), 'CONGRATULATIONS!', 'FÉLICITATIONS !', dict(G, police='serif', plat=CH)), ((160, 76, 574, 120), 'WINS IN A ROW!', 'VICTOIRES DE SUITE !', dict(G, police='serif', plat=CH)), ((722, 192, 892, 211), 'CONGRATULATIONS!', 'FÉLICITATIONS !', dict(H, police='serif', ef=2)), ((782, 212, 990, 240), 'WINS IN A ROW!', 'VICTOIRES DE SUITE !', dict(H, police='serif'))],
 'CRSmain010_panel_courserank_a_D8': rang_parcours, 'LICstar050_select_panel_n_D8': rafraichi, 'LICupdt050_date_a_D8': donnees, **{'LICnewc050_key0%d_a_D8' % i: touches for i in (1, 2, 3)},
}
for t in ('rival', 'rival_light'): R['kex01001_extra_bannar_%s_s_D6' % t] = un(((190, 4, 830, 124), 'A RIVAL APPEARS!', 'UN RIVAL APPARAÎT !', dict(police='serif', haut=0.8, **({'fond': 'h'} if 'light' in t else {}))))
for t in ('extra', 'extra_light'): R['kex01001_extra_bannar_%s_s_D6' % t] = un(((76, 6, 440, 120), 'SIDE STORY!', 'HORS-SÉRIE !', dict(police='serif', haut=0.8, **({'fond': 'h'} if 'light' in t else {}))))
for t, n in (('04_thum_01', 'AKINA SPEEDSTARS'), ('04_thum_02', 'MYOGI NIGHTKIDS'), ('04_thum_03', 'AKAGI REDSUNS'), ('04_thum_04', 'EMPEROR'), ('05_thum_02', ('COLORFUL', 'COLORÉ')), ('05_thum_03', ('TEACUP', 'TASSE À THÉ')), ('06_thum_04', 'DOUBLE ACE CROSS')): R['RSLmain020_%s_D8' % t] = [((26, 26, 270, 60), *paire(n), dict(G, al='g', large=250, haut=0.9))]
def succes(im, k):
    L2 = [((4, 172, 558, 208), 'TWO HEARTS, ONE PURE LOVE OF THE PASSES..', "DEUX CŒURS, UN MÊME AMOUR DES COLS..", dict(SERIF, haut=0.85)), ((4, 212, 558, 250), 'THEIR PASSION WILL BE TOLD AS A LEGEND.', 'LEUR PASSION DEVIENDRA UNE LÉGENDE.', dict(SERIF, haut=0.85))]
    a = arr(avec(L2, (44, 64, 14, 68, T_ROUGE))(im, k)); z = a[96:162, 14:780]; z[z[..., :3].max(-1) < 252] = (255, 255, 255, 255)
    for i, c in enumerate(TUILES[k]):
        if c != ' ': m, acc = L.masque(c, 38, 'serif', 0, 1.3); w = min(m.width / SS, 50); m = m.resize((round(w * SS), m.height), Image.LANCZOS); poser(a, m, 44 + 64 * i - w / 2, 110 - acc / SS, 38, acc, [((120, 120, 120, 255), 0, 0, 0)])
    return img(a)
def profil(im, k):
    E = encre(50, 60, 70); D = dict(fond='lisse', ef=2); l = [((x, 10, x + 90, 26), 'TAG LEVEL', 'NIVEAU DUO', G) for x in (12, 292)] + [((104, 44, 161, 60), 'PRIDE', 'FIERTÉ', dict(S, **E, **D)), ((177, 44, 241, 57), 'NAT. TAG', 'DUO NAT.', dict(S, **E, **D)), ((104, 153, 168, 168), 'PRIDE', 'FIERTÉ', dict(S, **E, **D)), ((177, 154, 231, 167), 'NATIONAL', 'NATIONAL', dict(S, **E, **D)), ((22, 248, 160, 268), 'RENEW LICENSE IN', 'RENOUVELER DANS', dict(G, plat=BLANC)), ((186, 248, 268, 266), 'MILEAGE', 'TOTAL KM', dict(S, **encre(30, 36, 44)))]
    return avec(l, (28, 42.05, 339, 374, T_NOIR), (28, 42.05, 397, 433, T_ROUGE))(im, k)
SORTIE = dict(face='sombre', fond='grain', ef=3, large=114, haut=0.9, plat=[((20, 12, 6, 255), 0, 0, 0)])      # EXIT next to its arrow
def sortie(*coins): return [((x, y, x + 122, y + 44), None, 'SORTIE', SORTIE) for x, y in coins]
def tuning(im, k):
    a = arr(im); o = a.copy(); t = (('D-COIN', 'CHARGE'), ('ACHAT DE', 'D-COINS'))[k]
    for x, f, n in ((0, (90, 200, 215), (6, 40, 56)), (400, (200, 160, 100), (56, 34, 12))):
        for (x0, y0, x1, y1) in ((x + 14, 292, x + 188, 358), (x + 18, 358, x + 188, 412)): z = o[y0:y1, x0:x1]; L.fondre(a, o, (x0, y0, x1, y1), z[..., :3].max(-1) < 110, 'grain', 5)
        for y, s in ((303, t[0]), (361, t[1])): phrase_plat(a, x + 18, y, 164, s, 40, [((255, 255, 255, 120), 5, 0, 0), ((255, 255, 255, 255), 3, 0, 0), (((n[0] + 20, n[1] + 40, n[2] + 40, 255), (*n, 255)), 0, 0, 0)])
    l = [((x, y, x + 180, y + 38), *s, dict(V, large=170)) for x in (412, 612) for y, s in zip((864, 914, 964, 1014), [('POWER TUNE', 'TUNING MOTEUR'), ('SUSPENSION TUNE', 'TUNING CHÂSSIS'), ('BODY TUNE', 'TUNING CAISSE'), ('ELECTRIC TUNE', 'TUNING ÉLEC.')])] + [((660, 2, 798, 18), 'D.NET MEMBER PRICE', 'PRIX MEMBRE D.NET', dict(H, ita=0))] + sortie((220, 327), (620, 327)) + [((432, 208, 454, 232), 'PCS', 'PCS', dict(fond='h', face=lambda z: z[..., :3].max(-1) > 58, large=24, haut=0.6, plancher=0.5, plat=[((74, 64, 56, 255), 0, 0, 0)]))]
    return L.appliquer(img(a), l, k)
def regle(im, k):
    a = arr(L.appliquer(im, [((124, 60, 822, 96), 'GRAB PANELS FOR POINTS! TOP SCORE WINS!', 'PRENDS LES PANNEAUX ! LE MEILLEUR SCORE GAGNE !', H), ((346, 172, 502, 204), 'DOUBLE ACE', 'DOUBLE ACE', dict(S, fond='grain', ita=0, plat=[((255, 255, 255, 255), 3, 0, 0), ((10, 10, 10, 255), 0, 0, 0)]))], k)); o = a.copy()
    for b in ((352, 116, 548, 162), (640, 116, 832, 162)): L.fondre(a, o, b, L.visage(o[b[1]:b[3], b[0]:b[2]], 'clair'), 'grain', 3)
    C, B = (40, 235, 225, 255), (245, 248, 250, 255)
    for x, y, t in ((356, 121, ('*Same color* in the same', '*Même couleur*, même')), (356, 146, ('section makes...', 'section, ça fait...')), (643, 121, ('*FINISH* scores double:', '*FINISH* compte double :')), (643, 146, ('a chance to come back!', 'tout peut basculer !'))): phrase(a, x, y, 186, t[k], 14, B, C)
    return img(a)
def bulle(im, k):
    a = arr(im); z = a[38:108, 40:446]; z[:, :, :3] = 255; a[60:106, 440:462, :3] = 255
    for y, t in ((41, ('THIS BATTLE PROVES OUR WORTH..', 'CE DUEL DIRA CE QUE NOUS VALONS...')), (77, ("WE'LL CRUSH YOU COMPLETELY!!", 'NOUS VOUS ÉCRASERONS !!'))): phrase_plat(a, 46, y + 2, 372, t[k], 19, [((14, 14, 16, 255), 0, 0, 0)], 'serif', 0.12, 'g')
    return img(a)
def fleche(im, k):
    from famille_panneaux import vertical
    a = arr(L.appliquer(im, un(((24, 8, 250, 34), 'RACE SCORE TOP 5', 'TOP 5 SCORE COURSE'), ((202, 96, 240, 114), 'OUT', 'HORS', dict(plat=OMBRES + [((240, 242, 246, 255), 0, 0, 0)])))[1:], k, V)); z = a[106:140, 442:461]; z[(z[..., :3].max(-1) < 190) & (z[..., 3] > 120)] = (236, 236, 238, 255); vertical(a, 'TOTAL', 451.5, 107, 138, 10, [((40, 42, 50, 255), 0, 0, 0)]); return img(a)
def usine(im, k):
    a = arr(im); o = a.copy(); r = np.median(o[18:76, 468:479], 1)[:, None]; a[18:76, 302:470] = r; z = a[18:76, 278:302]; yy, xx = np.mgrid[18:76, 278:302]; m = (xx > 300 - np.clip(yy - 34, 0, 40) * 0.62) & (yy > 30); z[m] = np.repeat(r, 24, 1)[m]
    h = 38; m, acc = L.masque(('FACTORY', 'GARAGE')[k], h, 'pinceau', 0, 1.3); m = m.resize((round(min(m.width, 170 * SS)), m.height), Image.LANCZOS); poser(a, m, 292, 30 - acc / SS, h, acc, [((0, 0, 0, 255), 3, 0, 0), ((110, 140, 145, 255), 1.2, 0, 0), ((255, 255, 250, 255), 0, 0, 0)]); return img(a)
R['HDEcmn000_mode_TML_n_D8'] = usine
R['Lvup010_verup_instruction_m_D5A'] = lambda im, k: consigne(im, k)
def consigne(im, k):
    a = arr(im); o = a.copy(); N, RG = (40, 40, 44, 255), (200, 20, 30, 255); z = a[318:424, 100:860]; z[:] = np.median(z[:6].reshape(-1, 4), 0); a = arr(L.appliquer(img(a), [((36, 288, 440, 310), 'THE UPGRADE BRINGS..', 'LA MISE À NIVEAU..', dict(H, plat=BLANC, haut=0.85, al='g')), ((246, 230, 400, 252), 'NEW: RACER CLASSES!', 'CLASSES PILOTE !', dict(H, face='clair', plat=[((255, 255, 255, 255), 2, 0, 0), ((0, 130, 60, 255), 0, 0, 0)])), ((456, 230, 600, 250), 'MY CHARA CAN NOW', 'TON PERSO DEVIENT', dict(H, plat=[((255, 255, 255, 255), 2, 0, 0), ((0, 130, 60, 255), 0, 0, 0)])), ((456, 251, 600, 270), 'BE CUSTOMIZED!', 'PERSONNALISABLE !', dict(H, plat=[((255, 255, 255, 255), 2, 0, 0), ((0, 130, 60, 255), 0, 0, 0)])), ((126, 486, 808, 504), 'WITHOUT THE UPGRADE, THIS LICENSE CAN NO LONGER BE USED.', 'SANS MISE À NIVEAU, CE PERMIS NE FONCTIONNERA PLUS.', V)], k))
    for i, t in enumerate((('It adds *My Chara customizing* and *racer classes*.', 'Elle ajoute la *personnalisation de ton avatar* et les *classes pilote*.'), ('Your cars, tuning parts, time attack records and', 'Tes voitures, pièces de tuning, chronos et autres'), ('other license data can still be used.', 'données du permis restent utilisables.'), ('(However, your *store battle record is cleared*.)', '(Attention : ton *bilan des duels en salle est effacé*.)'))): phrase(a, 124, 326 + 26 * i, 680, t[k], 14, N, RG, ombre=[((255, 255, 255, 255), 0.5, 0, 0)])
    return img(a)
R['TMLdnet010_exchange_a_D8'] = lambda im, k: membre(im, k)
def incline(a, cx, cy, w, t, h, ang, plat):
    m, acc = L.masque(t, h, 'rodin', 0.2); r = min(1, w * SS / m.width); m = m.resize((round(m.width * r), m.height), Image.LANCZOS).rotate(ang, Image.BICUBIC, expand=True); poser(a, m, cx - m.width / SS / 2, cy - m.height / SS / 2, m.height / SS, 0, plat)
def as_sega(im, k):
    a = arr(im); o = a.copy(); O = lambda z, t: np.abs(z[..., :3] - (250, 90, 10)).max(-1) < t
    for b in ((171, 38, 230, 92), (62, 205, 175, 309)): z = o[b[1]:b[3], b[0]:b[2]]; yy, xx = np.mgrid[b[1]:b[3], b[0]:b[2]]; L.fondre(a, o, b, O(z, 80) & ((xx + yy < 464) | (b[1] < 100)), 'lisse', 4)      # both words cleaned together: no orange left to run into the plate
    q = dict(fond=a.copy(), ita=0, face=lambda z: O(z, 80), plancher=0.5); l = [((171, 40, 228, 65), 'SEGA', 'SEGA', dict(q, haut=0.8)), ((171, 65, 230, 92), 'OFFICIAL', 'OFFICIEL', dict(q, haut=0.6, large=54, al='g')), ((62, 205, 173, 257), 'SEGA', 'SEGA', dict(q, haut=0.8)), ((62, 257, 175, 309), 'OFFICIAL', 'OFFICIEL', dict(q, haut=0.62, large=100, al='g'))]
    b = arr(L.appliquer(im, l, k)); return img(b)
def membre(im, k):
    NO_ = np.zeros((im.height, im.width, 4), np.float32); NO_[..., 3] = 255; N = dict(H, fond=NO_)
    l = [((202, 40, 392, 82), 'MEMBER SERVICE', 'SERVICE MEMBRE', dict(H, haut=0.9, plat=OR)), ((248, 130, 376, 151), 'AS A MEMBER...', 'EN MEMBRE...', dict(G, plat=OR, ef=4)), ((46, 160, 446, 202), 'ENJOY INITIAL D8 TO THE FULL!', "PROFITE D'INITIAL D8 À FOND !", dict(G, plat=OR, ef=5)), ((786, 48, 1000, 71), 'INITIAL D.NET TERMS OF USE', "CONDITIONS D'INITIAL D.NET", H),
         ((1206, 66, 1327, 88), 'BUY A PASS!', 'ACHÈTE UN PASS !', dict(N, plat=OR)), ((1216, 162, 1318, 179), 'AT GAME END, GET', 'EN FIN DE PARTIE,', dict(N, plat=OR)), ((1206, 178, 1327, 195), 'YOUR PASSWORD!', 'REÇOIS UN CODE !', dict(N, plat=OR)), ((1208, 260, 1324, 278), 'LOG IN TO', 'CONNECTE-TOI', dict(N, large=106, plat=OR)), ((1228, 276, 1306, 294), 'D.NET!', 'AU D.NET !', dict(N, plat=OR))]
    a = arr(L.appliquer(im, l, k)); o = a.copy(); ROUGE = [((90, 14, 0, 255), 3, 0, 0), (((255, 245, 120, 255), (255, 190, 20, 255)), 0, 0, 0)]; BL = [((10, 10, 10, 255), 2, 0, 0), ((255, 255, 255, 255), 0, 0, 0)]; NO = [((12, 12, 12, 255), 0, 0, 0)]
    F = np.zeros(a.shape[:2], np.uint8)
    for quad in (((272, 262), (494, 236), (560, 250), (564, 282), (278, 316), (276, 264)), ((52, 350), (172, 328), (330, 312), (336, 386), (60, 426)), ((305, 378), (572, 334), (576, 352), (540, 410), (312, 434))): cv2.fillPoly(F, [np.array(quad, np.int32)], 255)
    s = cv2.inpaint(np.clip(a[..., :3], 0, 255).astype(np.uint8), cv2.dilate(F, np.ones((3, 3), np.uint8)), 5, cv2.INPAINT_TELEA).astype(np.float32); s = cv2.GaussianBlur(s, (0, 0), 4); q = cv2.GaussianBlur(F, (0, 0), 2)[..., None] / 255.0; a[..., :3] = a[..., :3] * (1 - q) + s * q * 0.55
    bul = np.zeros_like(F); [cv2.fillPoly(bul, [np.array(b, np.int32)], 255) for b in (((113, 232), (236, 232), (238, 264), (116, 266)), ((46, 272), (92, 262), (94, 290), (50, 300)), ((178, 302), (290, 312), (288, 328), (176, 318)))]; a[bul > 0, :3] = 255
    T = (('AIM FOR THE TOP TEAM TOGETHER!', 'VISE LE SOMMET ENTRE AMIS !'), ('FORM A RACER TEAM!', 'FORME TON ÉQUIPE !'), ('STAND OUT WITH YOUR COMMENTS!', 'DÉMARQUE-TOI EN DUEL !'), ('MORE CUSTOMIZING!', 'PERSONNALISE TOUT !'), ('LICENSE LOST OR DAMAGED?', 'PERMIS PERDU OU ABÎMÉ ?'), ('LICENSE REISSUE!', 'NOUVEAU PERMIS !'), ("LET'S GO WILD!!", 'ON Y VA À FOND !!'), ('SOON OVER', 'VITE FINI'), ('JOIN D.NET!', 'REJOINS D.NET !'))
    for n, (x, y, w, h, g, p) in enumerate(((398, 262, 230, 11, 7, BL), (418, 289, 270, 20, 7, ROUGE), (190, 356, 260, 11, 8, BL), (194, 384, 260, 20, 8, ROUGE), (454, 370, 210, 11, 9, BL), (440, 397, 180, 20, 9, ROUGE), (177, 249, 100, 12, 3, NO), (71, 281, 40, 7, 12, NO), (233, 315, 104, 9, -6, NO))): incline(a, x, y, w, T[n][k], h, g, p)
    return img(a)
if __name__ == '__main__': L.produire(R, 'reste2', sys.argv[1:])
