"""Octagon buttons (copper | cyan | mask): courses, directions, weather, time, shops, factory, tag battle, D.NET, pass.
The letters are found in the mask (what differs from the empty octagon); behind them the photo comes from the game's own complete picture when there is one
(CALQUES: found by SIFT, or VOISINS: other buttons with the same photo), the plate filled smoothly only where no piece exists; frame and letters as in famille_modes.py."""
import numpy as np, cv2, os
from PIL import Image
import style, pinceau, lettrage as L, famille_modes as fm, famille_accueil as ac
from famille_ouinon2 import KDS
from famille_hud import COURSES
arr, img = L.arr, L.img; T = 260; M0 = KDS.crop((521, 1, 649, 129))
# Behind the old letters, pieces of the game's own pictures (never a blur over detail):
#   CALQUES = the complete picture or layer elsewhere in the game, found by SIFT (scale, rotation), colours fitted on what the button shows;
#   VOISINS = other buttons with the same photo at the same place and their letters elsewhere. What no source covers is filled smoothly (plain gradients only).
CRS = {i: 'CRS_bg_image_%02d_a_D8' % i for i in range(1, 17)}
CALQUES = {**{'CRSmain010_panel_%02d_a_D8' % i: [n] for i, n in CRS.items()}, 'TMLmain010_panel_10_a_D8': ['MODmain010_bg_image_01_a_D8'], 'TMLmain010_panel_02_a_D8': ['CMN_image_license_n_D8'], 'TMLmain010_panel_09_a_D8': ['TMLdnet010_exchange_a_D8'], 'GOVpass010_panel_01_a_D8': ['TMLdnet010_exchange_a_D8']}
VOISINS = {'CRSmain020_panel_01_a_D8': ['CRSmain020_panel_05_a_D8', 'CRSmain020_panel_03_a_D8'], 'CRSmain020_panel_03_a_D8': ['CRSmain020_panel_05_a_D8', 'CRSmain020_panel_01_a_D8'], 'CRSmain020_panel_05_a_D8': ['CRSmain020_panel_01_a_D8', 'CRSmain020_panel_03_a_D8'],
           **{'CRSmain020_panel_%02d_a_D8' % i: ['CRSmain020_panel_%02d_a_D8' % j for j in (2, 4, 6, 7) if j != i] for i in (2, 4, 6, 7)},
           'CRSmain030_panel_04_a_D8': ['CRSmain040_panel_02_a_D8'], 'CRSmain040_panel_02_a_D8': ['CRSmain030_panel_04_a_D8'], 'XRSmode070_panel_02_a_D8': ['XRSmode070_panel_03_a_D8'], 'XRSmode070_panel_03_a_D8': ['XRSmode070_panel_02_a_D8'],
           'XRSmode070_panel_04_a_D8': ['XRSmode070_panel_02_a_D8', 'XRSmode070_panel_03_a_D8'], 'GOVpass010_panel_01_a_D8': ['GOVpass010_panel_01_a_D8A'], 'TMLmain010_panel_09_a_D8': ['GOVpass010_panel_01_a_D8A', 'GOVpass010_panel_01_a_D8'],
           'TMLdnet010_panel_01_a_D8': ['TMLdnet010_panel_02_a_D8', 'TMLdnet010_panel_01_a_D8A', 'TMLdnet010_panel_02_a_D8A'], 'TMLdnet010_panel_02_a_D8': ['TMLdnet010_panel_01_a_D8', 'TMLdnet010_panel_01_a_D8A', 'TMLdnet010_panel_02_a_D8A'],
           'GARpart10_panel_03_tuning_n_D8': ['GARpart10_panel_04_stepup_n_D8'], 'GARpart10_panel_04_stepup_n_D8': ['GARpart10_panel_03_tuning_n_D8']}
_SIFT = cv2.SIFT_create(4000)
def caler(cell, ok, src):
    """Layer src placed and coloured as in the button: similarity found by SIFT on the visible part (ok), colours by least squares. None when it does not hold."""
    S = arr(L.charger(src)); g = cv2.resize(cv2.cvtColor(np.clip(cell[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    k, d = _SIFT.detectAndCompute(g, cv2.resize(ok.astype(np.uint8) * 255, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
    K, D = _SIFT.detectAndCompute(cv2.cvtColor(np.clip(S[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), (S[..., 3] > 128).astype(np.uint8) * 255)
    if d is None or D is None: return None
    bon = [x for x, y in (q for q in cv2.BFMatcher().knnMatch(d, D, k=2) if len(q) == 2) if x.distance < 0.75 * y.distance]
    if len(bon) < 10: return None
    H, inl = cv2.estimateAffinePartial2D(np.float32([K[q.trainIdx].pt for q in bon]), np.float32([k[q.queryIdx].pt for q in bon]) / 3, ransacReprojThreshold=2)
    if H is None or inl.sum() < 10: return None
    w = cv2.warpAffine(S, H, (T, T), flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0)); dedans = cv2.erode((w[..., 3] > 250).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; vu = dedans & ok
    if vu.sum() < 400: return None
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float32) / T; X = np.concatenate([w[..., :3], np.ones((T, T, 1), np.float32), xx[..., None], yy[..., None], w[..., :3] * xx[..., None], w[..., :3] * yy[..., None]], -1); garde = vu.copy()
    for _ in range(3):      # what the button adds on purpose (a stamp, a glow) does not steer the colours
        c, *_ = np.linalg.lstsq(X[garde], cell[..., :3][garde], rcond=None); p = np.clip(X @ c, 0, 255); r = np.abs(p - cell[..., :3]).mean(-1); garde = vu & (r <= np.percentile(r[vu], 75))
    e = float(r[garde].mean()); print('   layer', src, int(inl.sum()), 'points, colour gap %.1f' % e)
    if e > 26: return None
    w[..., :3] = p; return w, dedans
def doux(a, m):
    """Plain gradient over m (harmonic fill, coarse to fine): no streaks, no blur over detail, for the plates the game has nowhere without letters."""
    v = a[..., :3].astype(np.float32).copy(); h, w = m.shape
    if min(h, w) <= 4: v[m] = v[~m].mean(0) if (~m).any() else 0; return np.dstack([v, a[..., 3:]])
    k = (~m).astype(np.float32); hs = ((w + 1) // 2, (h + 1) // 2); kw = cv2.resize(k, hs, interpolation=cv2.INTER_AREA)
    sv = cv2.resize(v * k[..., None], hs, interpolation=cv2.INTER_AREA) / np.maximum(kw, 1e-4)[..., None]; sm = kw < 0.02
    up = cv2.resize(doux(np.dstack([sv, np.full(sv.shape[:2] + (1,), 255, np.float32)]), sm)[..., :3], (w, h), interpolation=cv2.INTER_LINEAR); v[m] = up[m]
    K = np.float32([[0, .25, 0], [.25, 0, .25], [0, .25, 0]])
    for _ in range(60): f = cv2.filter2D(v, -1, K, borderType=cv2.BORDER_REPLICATE); v[m] = f[m]
    return np.dstack([v, a[..., 3:]])
_PH = {}
def photo(t, ma):
    if t not in _PH: _PH[t] = _photo(t, ma)
    return None if _PH[t] is None else _PH[t].copy()
def _photo(t, ma):
    """The button's own picture with the place of the letters rebuilt from CALQUES / VOISINS, or None when the game has no such piece."""
    im = L.charger(t); cell = arr(im.crop((T, 0, 2 * T, T))); F = fm.cadre('cuivre', T)[..., 3] > 20; reste = ma & ~F & (cell[..., 3] > 250); n0 = reste.sum()
    ok = ~cv2.dilate(ma.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool) & ~F & (cell[..., 3] > 250)
    for s in VOISINS.get(t, []):
        v = L.charger(s); c = arr(v.crop((T, 0, 2 * T, T))); z = reste & ~zone(v); cell[z] = c[z]; reste &= ~z
    for s in CALQUES.get(t, []):
        r = caler(cell, ok, s)
        if r: w, dedans = r; z = reste & dedans; cell[z, :3] = w[z, :3]; reste &= ~z
    if n0 and (t in CALQUES or t in VOISINS): print('  ', t, 'letters rebuilt from the game: %d %%' % round(100 * (1 - reste.sum() / n0)))
    if reste.any(): l = doux(cell, reste | F | (cell[..., 3] < 250)); cell[reste] = l[reste]
    cell[..., 3] = 255; return cell
def zone(im):
    """Letters of the button with their rim, read in its mask."""
    p = Image.new('RGBA', (128, 128), (0, 0, 0, 255)); q = p.copy(); p.alpha_composite(im.crop((521, 1, 649, 129))); q.alpha_composite(M0); d = np.abs(arr(p)[..., 0] - arr(q)[..., 0]) > 90
    d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(d); d = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 25]).astype(np.uint8)
    return cv2.dilate(cv2.resize(d, (T, T), interpolation=cv2.INTER_NEAREST), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
def lisse(cell, ma):
    """The button's own picture, the letters filled from what surrounds them."""
    a = arr(cell); F = fm.cadre('cuivre', T)[..., 3] > 20; hors = ma | F | (a[..., 3] < 250); p = cv2.inpaint(np.clip(a[..., :3], 0, 255).astype(np.uint8), hors.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32); q = cv2.GaussianBlur(p, (0, 0), 5); a[..., :3] = np.where(hors[..., None], q, p); a[..., 3] = 255; return a
def mot(txt, b, police, bord):
    """Mask T x T of one line: capitals as high as the box allows, condensed to its width, smaller when that is not enough."""
    h = b[3] - b[1] - 2 * bord; w = b[2] - b[0] - 2 * bord; l = L.masque(txt, h, police, 0.14, 1.45)[0].width / L.SS; mini = 0.62 if police == 'pinceau' else 0.56
    if w / l < mini: h *= max(w / l / mini, 0.6)
    m, acc = L.masque(txt, h, police, 0.14, 1.45); r = min(1, w * L.SS / m.width); g = Image.new('L', (T * L.SS,) * 2); m = m.resize((round(m.width * r), m.height), Image.LANCZOS); y = (b[1] + b[3] - h) / 2 - acc / L.SS
    g.paste(m, (round(((b[0] + b[2]) / 2 - m.width / L.SS / 2) * L.SS), round(max(y, 2) * L.SS))); return g.resize((T, T), Image.LANCZOS)
def bouton(t, lignes, bord=5, gris=None, garde=None, apres=None):
    """gris = button with the same letters whose mask is read (the grey ones have none) ; garde = row under which nothing changes ; apres = extra small lines."""
    def f(im, k):
        e = im.copy(); ma = zone(L.charger(gris) if gris else im); P = photo(t, ma); ms = [(mot((en, fr)[k], b, po, bord), b) for b, en, fr, po in lignes]; tout = ms[0][0]
        for m, _ in ms[1:]: tout = Image.fromarray(np.maximum(np.array(tout), np.array(m)))
        if garde: ma[garde:] = False
        bas = (0, 0, 0, max(b[3] for _, b in ms) + 30)
        for i, c in enumerate(('gris', 'gris') if gris else ('cuivre', 'cyan')):
            cell = im.crop((i * T, 0, i * T + T, T)); d = fm.fond(cell, c, P if P is not None else lisse(cell, ma), ma, bas)
            if P is None: z = arr(d); z0 = arr(cell); g = ma & (fm.cadre('cuivre', T)[..., 3] < 20) & (z[..., 3] > 250); z[g] = lisse(cell, ma)[g]; d = img(z)
            for m, b in ms: fm.metal(d, m, b, c, bord)
            e.paste(d, (i * T, 0))
        if garde: q = im.crop((521, 1, 649, 129))
        if not gris: p = Image.new('RGBA', (128, 128), (0, 0, 0, 255)); p.alpha_composite(M0); p = fm.masque(p, tout, bord); y = garde and round(garde * 128 / 260)
        if garde: p.paste(q.crop((0, y, 128, 128)), (0, y))
        if not gris: e.paste(p, (521, 1))
        return L.appliquer(e, apres, k) if apres else e
    return f
B1 = (14, 150, 246, 222); D1 = (86, 152, 250, 222); R = {}
def un(t, en, fr, b=B1, po='pinceau', **o): R[t] = bouton(t, [(b, en, fr, po)], **o)
for i, c in enumerate(('akinako', 'usui', 'myogi', 'akagi', 'akina', 'iroha', 'hakone', 'tsukuba', 'sadamine', 'tsuchisaka', 'momiji', 'happo', 'nana', 'nagao', 'tsubaki', 'neige', 'hasard')): un('CRSmain010_panel_%02d_a_D8' % (i + 1), *COURSES[c])
for i, c in enumerate(('dh', 'hc', 'ccw', 'cw', 'aller', 'retour', 'contre')): un('CRSmain020_panel_%02d_a_D8' % (i + 1), *COURSES[c], D1)
for t, c in (('CRSmain030_panel_01', 'sec'), ('CRSmain030_panel_02', 'pluie'), ('CRSmain030_panel_04', 'nuit'), ('CRSmain040_panel_01', 'jour'), ('CRSmain040_panel_02', 'nuit')): un(t + '_a_D8', *COURSES[c], (96, 152, 250, 222))
for t, en, fr in (('01_supply', 'SUPPLIES', 'ACCESSOIRES'), ('02_aero', 'AERO', 'AÉRO'), ('03_tuning', 'TUNING', 'TUNING'), ('04_stepup', 'STEP UP', 'ÉVOLUTION')): un('GARpart10_panel_%s_n_D8' % t, en, fr, (16, 143, 244, 201), 'rodin', garde=203)
DEUX = ((22, 26, 238, 78), (22, 74, 238, 126))
def deux(t, en, fr, b=DEUX, **o): R[t + '_a_D8'] = bouton(t + '_a_D8', [(q, x, y, 'rodin') for q, x, y in zip(b, en, fr)], **o)
deux('TMLmain010_panel_01', ('FACTORY', 'MENU'), ('MENU', 'GARAGE')); deux('TMLmain010_panel_09', ('INITIAL D.NET', 'BUY ACCESS'), ('INITIAL D.NET', 'ACHAT ACCÈS'))
_tp = (bouton('TMLmain010_panel_02_a_D8', [((14, 26, 246, 84), 'TEMP PASS', 'TEMP PASS', 'rodin')]), bouton('TMLmain010_panel_02_a_D8', [((22, 20, 238, 62), 'PERMIS', 'PERMIS', 'rodin'), ((22, 58, 238, 100), 'PROVISOIRE', 'PROVISOIRE', 'rodin')]))
R['TMLmain010_panel_02_a_D8'] = lambda im, k: _tp[k](im, k)      # French on two lines, English as before
un('TMLmain010_panel_06_a_D8', 'MY SLOT', 'PROFIL', (14, 50, 246, 108), 'rodin'); un('TMLmain010_panel_07_a_D8', 'PLAY DATA', 'DONNÉES', (14, 50, 246, 108), 'rodin')
un('TMLmain010_panel_08_a_D8', 'CONFIG', 'CONFIG', (14, 46, 246, 104), 'rodin'); un('TMLmain010_panel_10_a_D8', 'MODE SELECT', 'CHOIX DU MODE', (14, 46, 246, 104), 'rodin')
deux('XRSmode070_panel_01', ('KANTO', 'PROJECT'), ('PROJET', 'KANTO')); deux('XRSmode070_panel_02', ('NATIONAL', 'TAG BATTLE'), ('DUO', 'NATIONAL')); deux('XRSmode070_panel_03', ('STORE', 'TAG BATTLE'), ('DUO', 'EN SALLE'))
un('GOVpass010_panel_01_a_D8', 'ISSUE', 'CRÉER', (14, 34, 246, 92), 'rodin'); un('GOVpass010_panel_02_a_D8', "DON'T ISSUE", 'NE PAS CRÉER', (14, 34, 246, 92), 'rodin')
un('TMLdnet010_panel_01_a_D8', '30 DAYS', '30 JOURS', (18, 40, 242, 110), 'rodin')
P = dict(fond='grain', plancher=0.6); bulle = [((528, 144, 651, 161), 'BONUS DAYS!', 'JOURS OFFERTS !', dict(P, fond='lisse', large=114))]
un('TMLdnet010_panel_02_a_D8', '30+5 DAYS', '30+5 JOURS', (18, 40, 242, 110), 'rodin', apres=bulle)
deux('XRSmode070_panel_04', ('NATIONAL', 'TAG BATTLE'), ('DUO', 'NATIONAL'), gris='XRSmode070_panel_02_a_D8')
R['TMLmain010_panel_04_a_D8'] = bouton('TMLmain010_panel_04_a_D8', [((16, 32, 246, 100), 'GARAGE', 'GARAGE', 'rodin'), ((50, 92, 216, 136), '& SHOP', '& SHOP', 'rodin')],
    apres=[((340, 158, 444, 180), 'SUPPLIES', 'ACCESSOIRES', P), ((346, 181, 438, 200), 'AERO', 'AÉRO', P), ((345, 201, 441, 220), 'TUNING', 'TUNING', P)])
noir = lambda z: z[..., :3].max(-1) < 75
R['TMLmain010_panel_05_a_D8'] = [dict(face=noir, fond='grain', ef=5, haut=0.8, plancher=0.6)] + [((x + a, y0, x + b, y1), en, fr) for x in (0, 260) for a, y0, b, y1, en, fr in ((46, 74, 220, 134, 'D COIN', 'ACHAT'), (46, 132, 220, 186, 'CHARGE', 'D-COINS'))]
NOIR = np.zeros((1200, 700, 4), np.float32); NOIR[..., 3] = 255
def slot(en, fr, gris=False):
    """Slot buttons: the word lies on its own layer at the bottom, and once more in the mask."""
    l = [] if gris else [((524, 32, 646, 69), en, fr, dict(fond=NOIR, plat=[((255, 255, 255, 255), 2.6, 0, 0), ((0, 0, 0, 255), 0, 0, 0)], large=108, plancher=0.5))]
    def f(im, k):
        e = L.appliquer(im, l, k) if l else im.copy(); b = (18, 101, 242, 157)
        for i, c in enumerate(('gris', 'gris') if gris else ('cuivre', 'cyan')): d = Image.new('RGBA', (T, T)); fm.metal(d, mot((en, fr)[k], b, 'rodin', 4), b, c, 4); e.paste(d.crop((0, 80, T, 178)), (i * T, 665))
        return e
    return f
for i, (en, fr) in enumerate((('MY CHARA', 'AVATAR'), ('MY FRAME', 'CADRE'), ('TITLE', 'TITRE'))): R['TMLcstm010_panel_0%d_a_D8' % (i + 1)] = slot(en, fr); R['TMLcstm010_panel_0%d_a_D8' % (i + 5)] = slot(en, fr, True)
R['TMLcstm010_no_dcoin_a_D8'] = [((34, 17, 202, 41), 'LOW D COINS', 'PAS ASSEZ DE D-COINS', dict(fond='grain', plancher=0.55))]
S = dict(face='sombre', fond='grain', plancher=0.6, ita=0.15, large=118); TITRES = [((200, 308, 334, 338), 'TOP SPEED', 'LE PLUS VITE', S), ((200, 349, 334, 378), 'STREET ICON', 'ICÔNE DE RUE', S), ((200, 389, 334, 418), 'FULL THROTTLE!', 'PIED AU PLANCHER !', S), ((200, 429, 334, 458), 'STREET ICON', 'ICÔNE DE RUE', S), ((200, 469, 334, 497), 'STREET ICON', 'ICÔNE DE RUE', S)]
f3 = R['TMLcstm010_panel_03_a_D8']; R['TMLcstm010_panel_03_a_D8'] = lambda im, k: f3(L.appliquer(im, TITRES, k), k)
if __name__ == '__main__': import sys; L.produire(R, 'boutons', sys.argv[1:])
