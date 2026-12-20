"""Octagon buttons (copper | cyan | mask): courses, directions, weather, time, shops, factory, tag battle, D.NET, pass.
The letters are found in the mask (what differs from the empty octagon); behind them the photo comes from the game's own complete picture when there is one
(PHOTOS), otherwise the plate is filled smoothly from its surroundings; frame and letters as in famille_modes.py."""
import numpy as np, cv2, os
from PIL import Image
import style, pinceau, lettrage as L, famille_modes as fm, famille_accueil as ac
from famille_ouinon2 import KDS
from famille_hud import COURSES
arr, img = L.arr, L.img; T = 260; M0 = KDS.crop((521, 1, 649, 129))
PHOTOS = {}      # texture: (complete picture, scale, box to match) ; none needed so far
def zone(im):
    """Letters of the button with their rim, read in its mask."""
    p = Image.new('RGBA', (128, 128), (0, 0, 0, 255)); q = p.copy(); p.alpha_composite(im.crop((521, 1, 649, 129))); q.alpha_composite(M0); d = np.abs(arr(p)[..., 0] - arr(q)[..., 0]) > 90
    d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(d); d = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 25]).astype(np.uint8)
    return cv2.dilate(cv2.resize(d, (T, T), interpolation=cv2.INTER_NEAREST), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
def lisse(cell, ma):
    """The button's own picture, the letters filled from what surrounds them."""
    a = arr(cell); F = fm.cadre('cuivre', T)[..., 3] > 20; hors = ma | F | (a[..., 3] < 250); p = cv2.inpaint(np.clip(a[..., :3], 0, 255).astype(np.uint8), hors.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32); q = cv2.GaussianBlur(p, (0, 0), 5); a[..., :3] = np.where(hors[..., None], q, p); a[..., 3] = 255; return a
def photo(t, ma):
    """The complete picture at the scale and place it has in the button, or None."""
    if t not in PHOTOS: return None
    nom, e0, z = PHOTOS[t]; p = fm.grad(arr(L.charger(t).crop((T, 0, 2 * T, T)).crop(z))); S = arr(L.charger(nom)); v = (-1,)
    for e in np.arange(e0 - 0.03, e0 + 0.03, 0.0025):
        g = fm.grad(cv2.resize(S, None, fx=e, fy=e, interpolation=cv2.INTER_AREA))
        if g.shape[0] >= p.shape[0] and g.shape[1] >= p.shape[1]: r = cv2.minMaxLoc(cv2.matchTemplate(g, p, cv2.TM_CCOEFF_NORMED)); v = max(v, (r[1], e, r[3]))
    _, e, (x, y) = v; return cv2.warpAffine(S, np.float32([[e, 0, z[0] - x], [0, e, z[1] - y]]), (T, T), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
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
for t, en, fr in (('01_supply', 'SUPPLIES', 'PRODUITS'), ('02_aero', 'AERO', 'AÉRO'), ('03_tuning', 'TUNING', 'TUNING'), ('04_stepup', 'STEP UP', 'STEP UP')): un('GARpart10_panel_%s_n_D8' % t, en, fr, (16, 143, 244, 201), 'rodin', garde=203)
DEUX = ((22, 26, 238, 78), (22, 74, 238, 126))
def deux(t, en, fr, b=DEUX, **o): R[t + '_a_D8'] = bouton(t + '_a_D8', [(q, x, y, 'rodin') for q, x, y in zip(b, en, fr)], **o)
deux('TMLmain010_panel_01', ('FACTORY', 'MENU'), ('MENU', 'FACTORY')); deux('TMLmain010_panel_09', ('INITIAL D.NET', 'BUY ACCESS'), ('INITIAL D.NET', 'ACHAT ACCÈS'))
un('TMLmain010_panel_02_a_D8', 'TEMP PASS', 'PASS TEMPO', (14, 26, 246, 84), 'rodin'); un('TMLmain010_panel_06_a_D8', 'MY SLOT', 'MON SLOT', (14, 50, 246, 108), 'rodin'); un('TMLmain010_panel_07_a_D8', 'PLAY DATA', 'DONNÉES', (14, 50, 246, 108), 'rodin')
un('TMLmain010_panel_08_a_D8', 'CONFIG', 'CONFIG', (14, 46, 246, 104), 'rodin'); un('TMLmain010_panel_10_a_D8', 'MODE SELECT', 'CHOIX MODE', (14, 46, 246, 104), 'rodin')
deux('XRSmode070_panel_01', ('KANTO', 'PROJECT'), ('PROJET', 'KANTO')); deux('XRSmode070_panel_02', ('NATIONAL', 'TAG BATTLE'), ('DUEL EN DUO', 'NATIONAL')); deux('XRSmode070_panel_03', ('STORE', 'TAG BATTLE'), ('DUEL EN DUO', 'EN SALLE'))
un('GOVpass010_panel_01_a_D8', 'ISSUE', 'CRÉER', (14, 34, 246, 92), 'rodin'); un('GOVpass010_panel_02_a_D8', "DON'T ISSUE", 'NE PAS CRÉER', (14, 34, 246, 92), 'rodin')
un('TMLdnet010_panel_01_a_D8', '30 DAYS', '30 JOURS', (18, 40, 242, 110), 'rodin')
P = dict(fond='grain', plancher=0.6); bulle = [((528, 144, 651, 161), 'BONUS DAYS!', 'JOURS OFFERTS !', dict(P, fond='lisse', large=114))]
un('TMLdnet010_panel_02_a_D8', '30+5 DAYS', '30+5 JOURS', (18, 40, 242, 110), 'rodin', apres=bulle)
deux('XRSmode070_panel_04', ('NATIONAL', 'TAG BATTLE'), ('DUEL EN DUO', 'NATIONAL'), gris='XRSmode070_panel_02_a_D8')
R['TMLmain010_panel_04_a_D8'] = bouton('TMLmain010_panel_04_a_D8', [((16, 32, 246, 100), 'GARAGE', 'GARAGE', 'rodin'), ((50, 92, 216, 136), '& SHOP', '& SHOP', 'rodin')],
    apres=[((340, 158, 444, 180), 'SUPPLIES', 'PRODUITS', P), ((346, 181, 438, 200), 'AERO', 'AÉRO', P), ((345, 201, 441, 220), 'TUNING', 'TUNING', P)])
noir = lambda z: z[..., :3].max(-1) < 75
R['TMLmain010_panel_05_a_D8'] = [dict(face=noir, fond='grain', ef=5, haut=0.8, plancher=0.6)] + [((x + a, y0, x + b, y1), en, fr) for x in (0, 260) for a, y0, b, y1, en, fr in ((46, 74, 220, 134, 'D COIN', 'ACHAT'), (46, 132, 220, 186, 'CHARGE', 'D COIN'))]
NOIR = np.zeros((1200, 700, 4), np.float32); NOIR[..., 3] = 255
def slot(en, fr, gris=False):
    """Slot buttons: the word lies on its own layer at the bottom, and once more in the mask."""
    l = [] if gris else [((524, 32, 646, 69), en, fr, dict(fond=NOIR, plat=[((255, 255, 255, 255), 2.6, 0, 0), ((0, 0, 0, 255), 0, 0, 0)], large=108, plancher=0.5))]
    def f(im, k):
        e = L.appliquer(im, l, k) if l else im.copy(); b = (18, 101, 242, 157)
        for i, c in enumerate(('gris', 'gris') if gris else ('cuivre', 'cyan')): d = Image.new('RGBA', (T, T)); fm.metal(d, mot((en, fr)[k], b, 'rodin', 4), b, c, 4); e.paste(d.crop((0, 80, T, 178)), (i * T, 665))
        return e
    return f
for i, (en, fr) in enumerate((('MY CHARA', 'MON PERSO'), ('MY FRAME', 'MON CADRE'), ('TITLE', 'TITRE'))): R['TMLcstm010_panel_0%d_a_D8' % (i + 1)] = slot(en, fr); R['TMLcstm010_panel_0%d_a_D8' % (i + 5)] = slot(en, fr, True)
R['TMLcstm010_no_dcoin_a_D8'] = [((34, 17, 202, 41), 'LOW D COINS', 'MANQUE D COIN', dict(fond='grain', plancher=0.55))]
S = dict(face='sombre', fond='grain', plancher=0.6, ita=0.15, large=118); TITRES = [((200, 308, 334, 338), 'TOP SPEED', 'LE PLUS VITE', S), ((200, 349, 334, 378), 'STREET ICON', 'ICÔNE DE RUE', S), ((200, 389, 334, 418), 'FULL THROTTLE!', 'PIED AU PLANCHER !', S), ((200, 429, 334, 458), 'STREET ICON', 'ICÔNE DE RUE', S), ((200, 469, 334, 497), 'STREET ICON', 'ICÔNE DE RUE', S)]
f3 = R['TMLcstm010_panel_03_a_D8']; R['TMLcstm010_panel_03_a_D8'] = lambda im, k: f3(L.appliquer(im, TITRES, k), k)
if __name__ == '__main__': import sys; L.produire(R, 'boutons', sys.argv[1:])
