"""Generic lettering: replaces one line of Japanese in a texture by ours, in the same look.
The look is read on the Japanese letters themselves: colour by height in the letter x distance to its edge (fill, rims, glow, shadow),
then laid on our letters, which have the height of the Japanese line and stay in its box.
  ligne(a, modele, boite, mot, ...)  a = float RGBA picture being redone, modele = the original, boite = rough box around ONE Japanese line
Backgrounds ('fond'):
  vide   transparent, the box is emptied            h / v   plain or graded plate: filled from the edges of the box, row by row / column by column
  grain  quiet plate: smooth fill under the letters only, with the grain of the plate next to it
  (x, y) clean piece of the same texture, same size as the box, starting at x, y              an array = clean background of the whole texture
produire(R, famille) : R = {texture: [(boite, en, fr, options), ...] or function(image, lang)}"""
import os, csv, sys, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw
import style, pinceau
IMG = os.path.join(style.commun.RACINE, 'travail', 'images').replace('\\', '/'); SS = 4; DM = 16; NT = 48; MIN = 0.55
style.POLICES.update(serif='C:/Windows/Fonts/georgiaz.ttf', serifd='C:/Windows/Fonts/georgiab.ttf')
arr = lambda i: np.array(i.convert('RGBA')).astype(np.float32)
img = lambda a: Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8))
class TropLong(Exception): pass
POSES = {}
def lum(z): return z[..., :3].max(-1)
def otsu(v): return cv2.threshold(np.clip(v, 0, 255).astype(np.uint8).reshape(1, -1), 0, 255, cv2.THRESH_OTSU)[0]
def visage(z, face):
    """Letters of the box z. face: clair, sombre, alpha, (r, g, b[, tolerance]) or a function."""
    op = z[..., 3] > min(150, 0.6 * max(z[..., 3].max(), 30))
    if callable(face): m = face(z) & op
    elif face == 'alpha': m = z[..., 3] > min(128, 0.6 * max(z[..., 3].max(), 30))
    elif isinstance(face, tuple): m = (np.abs(z[..., :3] - np.array(face[:3])).max(-1) < (face[3] if len(face) > 3 else 60)) & op
    else: l = lum(z) * (z[..., 3] / 255); s = otsu(l[z[..., 3] > 20] if (z[..., 3] > 20).any() else l); m = (l > s) & op if face == 'clair' else (l <= s) & op
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return np.isin(lab, [i for i in range(1, n) if st[i, 4] >= 4])
def distance(m):
    m = m.astype(np.uint8)
    if not m.any(): return np.full(m.shape, -99, np.float32)
    return cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) + np.where(m, -0.5, 0.5)
def boite(m):
    ys, xs = np.where(m)
    if not len(xs): raise TropLong('no letters found')
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
def lisser(S, N):
    """Average of S / N, empty cells filled from their neighbours."""
    R = None
    for e in ((0.5, 0.5), (1.5, 0.7), (4, 1.5), (12, 3), (40, 8)):
        num = cv2.GaussianBlur(S, (0, 0), sigmaX=e[1], sigmaY=e[0]); den = cv2.GaussianBlur(N, (0, 0), sigmaX=e[1], sigmaY=e[0]); q = num / np.maximum(den, 1e-9)[..., None]
        if R is None: R, ok = q, den > 0.8
        else: R = np.where(ok[..., None], R, q); ok = ok | (den > 0.3)
    return R
def apprendre(z, F, y0, y1, additif=False):
    """Table[height, distance * 2] of z (premultiplied RGBA, or difference with the clean background)."""
    d = distance(F); k = np.clip(np.round(d * 2) + 2 * DM, 0, 4 * DM).astype(int); yy = np.mgrid[0:z.shape[0], 0:z.shape[1]][0]
    t = np.clip(np.round(((yy + 0.5 - y0) / (y1 - y0) * 0.6 + 0.2) * NT), 0, NT - 1).astype(int); q = z.astype(np.float64).copy()
    if not additif: q[..., :3] *= q[..., 3:] / 255
    S = np.zeros((NT, 4 * DM + 1, 4)); N = np.zeros(S.shape[:2]); np.add.at(S, (t, k), q); np.add.at(N, (t, k), 1); return lisser(S, N).astype(np.float32)
def finesse(T, z, F, y0, y1):
    """Small letters: hardly any pixel is free of smoothing, so the fill is read on the purest ones and the surroundings 1 px further out."""
    l = lum(z) * z[..., 3] / 255; clair = l[F].mean() > np.median(l[cv2.dilate(F.astype(np.uint8), np.ones((5, 5), np.uint8)) > F]) if (~F).any() else True
    v = l if clair else -l; yy = np.mgrid[0:z.shape[0], 0:z.shape[1]][0]; t = np.clip(((yy + 0.5 - y0) / (y1 - y0) * 0.6 + 0.2) * NT, 0, NT - 1).astype(int); C = np.zeros((NT, 1, 4)); N = np.zeros((NT, 1))
    for y in range(max(0, y0), y1):
        b = F & (np.abs(yy - y) <= 1)
        if b.sum() < 4: continue
        c = b & (yy == y) & (v >= np.percentile(v[b], 65))
        if c.any(): q = np.median(z[c], 0); C[t[y, 0], 0] += np.r_[q[:3] * q[3] / 255, q[3]]; N[t[y, 0], 0] += 1
    C = lisser(C, N)[:, :1]; R = T.copy(); R[:, 2 * DM:] = C; R[:, 2:2 * DM] = T[:, :2 * DM - 2]; return R.astype(np.float32)
def masque(mot, h, police='rodin', ita=0.2, gras=1.3, monte=0):
    """Mask x SS, capitals h px high -> (mask, rows above the top of the capitals)."""
    if police == 'pinceau':
        v = min(96, round(h * SS)); z = h * SS / v; m, s = (pinceau.mot(t, v, gras=gras, monte=monte) for t in (mot, pinceau.nu(mot))); return m.resize((round(m.width * z), round(m.height * z)), Image.LANCZOS), (m.height - s.height) * z
    lo, hi = 4, 1400
    while lo < hi:      # font size giving capitals of that height
        q = (lo + hi + 1) // 2; b = style.police(police, q).getbbox('H'); lo, hi = (q, hi) if b[3] - b[1] <= h * SS else (lo, q - 1)
    f = style.police(police, lo); m = style.masque_txt(mot, f, ita); return m, max(0, f.getbbox('H')[1] - f.getbbox(mot)[1])
def fondre(a, o, b, F, fond, ef, rng=np.random.default_rng(8)):
    """Clean background of the box b, written in a."""
    x0, y0, x1, y1 = b; z = a[y0:y1, x0:x1]
    if isinstance(fond, np.ndarray): z[:] = fond[y0:y1, x0:x1]
    elif isinstance(fond, tuple): z[:] = o[fond[1]:fond[1] + y1 - y0, fond[0]:fond[0] + x1 - x0]
    elif fond == 'vide': z[:] = 0
    elif fond == 'h': g, d = a[y0:y1, max(0, x0 - 2):x0 + 1].mean(1), a[y0:y1, x1 - 1:x1 + 2].mean(1); t = np.linspace(0, 1, x1 - x0)[None, :, None]; z[:] = g[:, None] * (1 - t) + d[:, None] * t
    elif fond == 'v': g, d = a[max(0, y0 - 2):y0 + 1, x0:x1].mean(0), a[y1 - 1:y1 + 2, x0:x1].mean(0); t = np.linspace(0, 1, y1 - y0)[:, None, None]; z[:] = g[None] * (1 - t) + d[None] * t
    elif fond in ('grain', 'lisse'):      # lisse = without the added grain, for smooth plates
        M = cv2.dilate(F.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ef + 1, 2 * ef + 1))); p = 12; X0, Y0, X1, Y1 = max(0, x0 - p), max(0, y0 - p), min(a.shape[1], x1 + p), min(a.shape[0], y1 + p)
        G = a[Y0:Y1, X0:X1]; K = np.zeros(G.shape[:2], np.uint8); K[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = M; s = cv2.inpaint(np.clip(G[..., :3], 0, 255).astype(np.uint8), K, 4, cv2.INPAINT_TELEA).astype(np.float32)
        s = np.where(K[..., None] > 0, cv2.GaussianBlur(s, (0, 0), 2), s); libre = K == 0
        if fond == 'grain' and libre.sum() > 50: gr = (G[..., :3] - cv2.GaussianBlur(G[..., :3], (0, 0), 1.5))[cv2.erode(libre.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0]; sig = np.median(np.abs(gr)) * 1.4 if len(gr) else 0; s = s + rng.normal(0, max(sig, 0.01), K.shape)[..., None]
        al = G[..., 3].copy(); r = np.where(K[..., None] > 0, s, G[..., :3]); a[Y0:Y1, X0:X1, :3] = r
    return a[y0:y1, x0:x1].copy()
def entre_flammes(im, mot, haut=200, marge=14, **q):
    """Title between its two flames (rows 0 to haut): flames kept whole with a soft shadow, the word centred between them, never wider than the free space."""
    o = arr(im); a = o.copy(); z = o[:haut]; n, lab, st, _ = cv2.connectedComponentsWithStats(((z[..., :3].max(-1) > 70) & (z[..., 3] > 150)).astype(np.uint8), connectivity=4)
    g = [i for i in range(1, n) if st[i, 4] > 150]; u, v = min(g, key=lambda i: st[i, 0]), max(g, key=lambda i: st[i, 0] + st[i, 2]); F = np.isin(lab, (u, v)); x0, x1 = int(st[u, 0] + st[u, 2]), int(st[v, 0])
    d = np.clip((20 - cv2.distanceTransform(1 - F.astype(np.uint8), cv2.DIST_L2, 5)) / 16, 0, 1); X = np.arange(o.shape[1]); d = np.maximum(d, np.clip(np.maximum(x0 - 30 - X, X - x1 - 30) / 70, 0, 1)[None]); d[cv2.dilate(np.isin(lab, [i for i in range(1, n) if i not in (u, v) and x0 - 12 < st[i, 0] < x1 + 6]).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~F] = 0
    a[:haut, :, 3] *= d; s = o.copy(); s[:haut][F] = 0; b = np.zeros_like(o); B = (x0 - 12, 8, x1 + 18, haut - 8); fx = boite(visage(s[B[1]:B[3], B[0]:B[2]], q.get('face', 'clair')))
    ligne(b, s, B, mot, large=x1 - x0 - 2 * marge, dx=(x0 + x1) / 2 - B[0] - (fx[0] + fx[2]) / 2, **q); p = img(a); p.alpha_composite(img(b)); return arr(p)
def coeur(o, b, seuil=0.3):
    """Extent of the letters themselves in the box b (their halo left out), in picture coordinates: the scale between a word and its glow copy is read on it."""
    z = o[b[1]:b[3], b[0]:b[2]]; v = lum(z) * z[..., 3] / 255 if z[..., 3].min() < 250 else lum(z); ys, xs = np.where(v > v.max() * seuil)
    return (b[0] + xs.min(), b[1] + ys.min(), b[0] + xs.max() + 1, b[1] + ys.max() + 1) if len(xs) else tuple(b)
def ligne(a, o, b, mot, face='clair', fond='vide', police='rodin', ita=0.2, al='c', large=None, h=None, ef=3, bord=0, gras=1.3, mini=MIN, marge=None, modele=None, dy=0, dx=0, halo=True, monte=0, haut=1.0, plancher=0.85, eclat=False, etire=1.0, cadre=None, rayon=6, plat=None, place=None, comme=None, plein=False):
    """bord = rim around the letters on a plate (px, taken as is) ; large = width allowed ; h = height of the capitals ; modele = (picture, box) to read the look elsewhere ; plein = inside the letters the colour follows the height only (no streaks)."""
    H, W = a.shape[:2]; x0, y0, x1, y1 = b; z = o[y0:y1, x0:x1]; F = visage(z, face) if not (place and plat) else np.ones(z.shape[:2], bool); fx0, fy0, fx1, fy1 = boite(F); vide = fond == 'vide' if isinstance(fond, str) else False
    propre = None if place else fondre(a, o, b, F, fond, ef)
    if not mot: return
    ici = (x0 + fx0, y0 + fy0, x0 + fx1, y0 + fy1)
    if comme:      # glow copy: the letters already laid in the box 'comme', at the scale the game has between its two copies
        m, X, Y, h, acc, la = POSES[tuple(comme)]; entier = la[0] >= comme[0] and la[2] <= comme[2]; ici, la = (coeur(o, b), coeur(o, comme)) if entier else (ici, la); kx, ky = (ici[2] - ici[0]) / (la[2] - la[0]), (ici[3] - ici[1]) / (la[3] - la[1]); kx = ky = min(kx, ky) if not entier else (ici[2] - ici[0]) / (la[2] - la[0]) if la[2] - la[0] >= la[3] - la[1] else (ici[3] - ici[1]) / (la[3] - la[1]); X, Y = (ici[0] + ici[2]) / 2 + (X - (la[0] + la[2]) / 2) * kx, (ici[1] + ici[3]) / 2 + (Y - (la[1] + la[3]) / 2) * ky; m = m.resize((round(m.width * kx), round(m.height * ky)), Image.LANCZOS); place = (m, X, Y, h * ky, acc * ky)
    if cadre: fy0, fy1 = cadre[0] - y0, cadre[1] - y0
    if modele: mo, mb = modele; zz = mo[mb[1]:mb[3], mb[0]:mb[2]]; FF = visage(zz, face); g = boite(FF)
    else: zz, FF, g = z, F, (fx0, fy0, fx1, fy1)
    T = None if plat else apprendre(zz, FF, g[1], g[3]); A = None if plat or vide or modele or not halo else apprendre(np.dstack([z[..., :3] - propre[..., :3], z[..., 3] - propre[..., 3]]), F, fy0, fy1, True)
    if not plat and g[3] - g[1] < 34: T = finesse(T, zz, FF, g[1], g[3])
    if plein: T[:, 2 * DM + 4:] = T[:, 2 * DM + 6:2 * DM + 15].mean(1, keepdims=True)
    if place: m, X, Y, h, acc = place; H, W = a.shape[:2]; w = m.width / SS
    else:
        h = h or (fy1 - fy0) * haut; m, acc = masque(mot, h, police, ita, gras, monte); dispo = (large or fx1 - fx0) * SS; r = min(1, dispo / m.width)
        if mini * plancher <= r < mini: h *= r / mini; m, acc = masque(mot, h, police, ita, gras, monte); r = min(1, dispo / m.width, 1)
        if r < mini * 0.98: raise TropLong('%s: %.2f (%d px for %d)' % (mot, r, m.width / SS, dispo / SS))
        r = min(etire, dispo / m.width) if etire > 1 and r == 1 else r
        if r != 1: m = m.resize((round(m.width * r), m.height), Image.LANCZOS)
        w = m.width / SS; X0, X1 = x0 + fx0, x0 + fx1; X = {'g': X0, 'd': X1 - w, 'c': (X0 + X1 - w) / 2}[al] + dx; Y = y0 + fy0 + dy + (fy1 - fy0 - h) / 2 - acc / SS
        X = min(max(X, 1), W - w - 1)
        bas = y0 + fy1 + dy; trop = (y0 + 2) - Y      # accents above the box: first down to the foot of the Japanese letters, then smaller
        if trop > 0:
            Y = min(y0 + 2, bas - m.height / SS)
            if Y < y0 + 2: f = max(0.5, (bas - y0 - 2) / (m.height / SS)); m = m.resize((m.width, max(1, round(m.height * f))), Image.LANCZOS); h *= f; acc *= f; Y = bas - m.height / SS
    if not place: POSES[tuple(b)] = (m, X, Y, h, acc, ici)
    px = DM + 2; U0, V0, U1, V1 = max(0, int(X) - px), max(0, int(Y) - px), min(W, int(X + w) + px + 1), min(H, int(Y + m.height / SS) + px + 1)
    g = Image.new('L', ((U1 - U0) * SS, (V1 - V0) * SS)); g.paste(m, (round((X - U0) * SS), round((Y - V0) * SS)))
    if plat:      # fixed colours: [(colour RGBA, growth in px, dx, dy), ...] from back to front
        i = img(a); hy = np.clip((np.arange(V1 - V0) + 0.5 + V0 - Y - acc / SS) / h, 0, 1)[:, None]
        for c, e, u, v in plat:      # colour = RGBA, or several RGBA from top to bottom; growth < 0 = inside the letters
            q = np.array(g); q = (cv2.dilate if e > 0 else cv2.erode)(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (round(2 * abs(e) * SS) + 1,) * 2)) if e else q; q = np.array(Image.fromarray(q).resize((U1 - U0, V1 - V0), Image.BOX)) / 255
            c = np.array(c if isinstance(c[0], tuple) else (c, c), float); w = np.zeros(q.shape + (4,)); w[:] = np.stack([np.interp(hy[:, 0], np.linspace(0, 1, len(c)), c[:, i]) for i in range(4)], -1)[:, None]; w[..., 3] *= q; k = Image.new('RGBA', i.size); k.paste(img(w), (U0 + u, V0 + v)); i.alpha_composite(k)
        a[:] = arr(i); return
    d = distance(np.array(g) > 127) / SS
    yy = (np.mgrid[0:d.shape[0], 0:d.shape[1]][0] + 0.5) / SS + V0; t = (np.clip((yy - (Y + acc / SS)) / h * 0.6 + 0.2, 0.01, 0.98) * NT).astype(np.float32); k = np.clip(d * 2 + 2 * DM, 0, 4 * DM).astype(np.float32)
    dim = (U1 - U0, V1 - V0); L = cv2.remap(T, k, t, cv2.INTER_LINEAR); D = a[V0:V1, U0:U1]
    if vide: L[d < -DM + 1.5] = 0; L = cv2.resize(L, dim, interpolation=cv2.INTER_AREA)
    else:
        dans = np.clip(d * SS + bord * SS + 0.5, 0, 1)
        if A is not None and D.size: q = cv2.remap(A, k, t, cv2.INTER_LINEAR); q *= np.clip((d + bord + rayon) / 3, 0, 1)[..., None]; D[:] = np.clip(D + cv2.resize(q * (1 - dans)[..., None], dim, interpolation=cv2.INTER_AREA), 0, 255)
        op = np.maximum(L[..., 3:], 1); L = L / op * 255 if not vide else L; L[..., 3] = np.clip(cv2.remap(T, np.maximum(k, 2 * DM + 1), t, cv2.INTER_LINEAR)[..., 3], 0, 255); L[..., :3] *= L[..., 3:] / 255; L = cv2.resize(L * dans[..., None], dim, interpolation=cv2.INTER_AREA)
    if eclat: L = rayons(L)
    s = D[..., 3:] / 255; p = D[..., :3] * s; l = L[..., 3:] / 255; p = L[..., :3] + p * (1 - l); na = l + s * (1 - l); D[..., :3] = np.where(na > 0.002, p / np.maximum(na, 0.002), 0); D[..., 3:] = na * 255
def reparti(a, o, cases, mot, pas, fond='vide', groupes=None, **q):
    """One word over several sprites (in the original each character moves on its own). cases = cut-outs x0, y0, x1, y1 in the texture, pas = distance from one to the next on the screen:
    the word is laid out on the screen as ONE word, then handed out: between two letters when both fit in their sprite, else cut where the sprites meet. groupes = letters wanted in each sprite when there are gaps between them."""
    police, ita, gras, monte = q.get('police', 'rodin'), q.get('ita', 0.2), q.pop('gras', 1.3), 0; pas = [pas] * (len(cases) - 1) if not isinstance(pas, (list, tuple)) else pas; X0 = np.r_[0, np.cumsum(pas)]; larg = [c[2] - c[0] for c in cases]
    B = [boite(visage(o[y0:y1, x0:x1], q.get('face', 'clair'))) for x0, y0, x1, y1 in cases]; G, D = X0[0] + B[0][0], X0[-1] + B[-1][2]; y0, y1 = min(b[1] for b in B), max(b[3] for b in B); h = (y1 - y0) * q.pop('haut', 1.0); mini = q.pop('mini', 0.5)
    m, acc = masque(mot, h, police, ita, gras); r = (D - G) * SS / m.width
    if r < mini: h *= r / mini; m, acc = masque(mot, h, police, ita, gras); r = (D - G) * SS / m.width
    if acc and y1 - h - acc / SS < 12: h *= (y1 - 12) / (h + acc / SS); m, acc = masque(mot, h, police, ita, gras); r = (D - G) * SS / m.width
    Y = y0 + (y1 - y0 - h) / 2 if not acc else y1 - h - acc / SS; W = int(X0[-1] + larg[-1]); H = max(c[3] - c[1] for c in cases); seul = [masque(c, h, police, ita, gras)[0].width / SS if c != ' ' else 0 for c in mot]; cum = [masque(mot[:i + 1], h, police, ita, gras)[0].width / SS if mot[:i + 1].strip() else 0 for i in range(len(mot))]
    def coupes(r, gx):
        """Where the word is shared out: ('lettre', after letter i) or ('colonne', x)."""
        R = []; lettres = [i for i, c in enumerate(mot) if c != ' ']
        for n in range(len(cases) - 1):
            u, v = X0[n + 1], X0[n] + larg[n]; best = min((max(gx + cum[i] * r - v + 5, u + 5 - (gx + (cum[j] - seul[j]) * r), 0), i) for i, j in zip(lettres, lettres[1:])); R.append(('lettre', best[1], (u + v) / 2) if best[0] <= 0 and v - u > 4 else ('colonne', None, int(round((u + v) / 2))))
        return R
    r0 = min(r, 1.15); essais = [(r0 * f, (G + D - m.width * r0 * f / SS) / 2 + dec) for f in (1, 0.96, 0.92, 0.88, 0.84) for dec in (0, -6, 6, -12, 12, -18, 18, -24, 24, -30, 30) if (f < 1 or dec == 0) and (dec == 0 or abs(dec) <= (D - G - m.width * r0 * f / SS) / 2 + 2)]
    r, gx = min(essais, key=lambda e: (sum(c[0] == 'colonne' for c in coupes(*e)), essais.index(e))) if any(X0[n] + larg[n] - X0[n + 1] > 4 for n in range(len(cases) - 1)) else essais[0]; coup = coupes(r, gx); l = [c * r for c in cum]
    POSES[tuple(cases[0])] = (m.resize((max(1, round(m.width * r)), m.height), Image.LANCZOS), gx, Y, h, acc, (G, y0, D, y1))
    def rendu(t, dec, n):
        z = np.zeros((H, W, 4), np.float32); k, ac = masque(t, h, police, ita, gras); k = k.resize((max(1, round(k.width * r)), k.height), Image.LANCZOS); ligne(z, o, cases[n], t, fond='vide', place=(k, dec, Y + (acc - ac) / SS, h, ac), **q); return z
    tout = [rendu(mot, gx, n) for n in range(len(cases))]
    seules = [i for i, c in enumerate(mot) if c != ' ']; chaque = len(seules) == len(cases) and any(c[0] == 'colonne' for c in coup)
    if chaque:      # as many letters as sprites: each letter whole in its own sprite, spaced evenly, never across a seam
        w = [seul[i] * r for i in seules]; pos = [gx + (cum[i] - seul[i]) * r for i in seules]; pos = [min(max(p, x + 16), x + la - 16 - u) for p, x, la, u in zip(pos, X0, larg, w)]
        for _ in range(40):      # even gaps inside the words
            for n in range(1, len(pos)):
                trou = 10 + (0.35 * h if seules[n] - seules[n - 1] > 1 else 0); e = pos[n] - pos[n - 1] - w[n - 1] - trou
                for m_, d_ in ((n, -e / 4), (n - 1, e / 4)): pos[m_] = min(max(pos[m_] + d_, X0[m_] + 16), X0[m_] + larg[m_] - 16 - w[m_])
        for n, (c, x) in enumerate(zip(cases, X0)):
            z = rendu(mot[seules[n]], pos[n], n)[:c[3] - c[1], int(x):int(x) + larg[n]]; a[c[1]:c[3], c[0]:c[2]] = 0; a[c[1]:c[1] + z.shape[0], c[0]:c[0] + z.shape[1]] = z
        return coup
    if any(X0[n] + larg[n] < X0[n + 1] for n in range(len(cases) - 1)):      # gaps between the sprites: groups of whole letters, wider spacing, nothing across a gap
        import itertools; N = len(seules); M = 5; best = None
        for f in np.arange(1, 0.5, -0.03):
            w = [seul[i] * r * f for i in seules]; esp = [0.30 * h if i and seules[i] - seules[i - 1] > 1 else 0 for i in range(N)]
            for coupe in [tuple(np.cumsum(groupes[:-1]))] if groupes else itertools.combinations(range(1, N), len(cases) - 1):
                g = list(zip((0,) + coupe, coupe + (N,))); libre = [larg[n] - 2 * M - sum(w[i:j]) - sum(esp[i + 1:j]) for n, (i, j) in enumerate(g)]
                if min(libre) < 0: continue
                pas_ = [l / max(j - i, 1) for l, (i, j) in zip(libre, g)]; e = max(pas_) - min(pas_) + 0.2 * sum(abs(p - 8) for p in pas_)
                if best is None or e < best[0]: best = (e, f, g, w, esp, libre)
            if best: break
        if not best: raise TropLong(mot + ': no room in the sprites')
        _, f, g, w, esp, libre = best
        for n, ((i, j), c) in enumerate(zip(g, cases)):
            z = np.zeros((H, W, 4), np.float32); t = min(libre[n] / max(j - i - (0 if 0 < n < len(cases) - 1 else 0.5), 1), 3 if groupes and j < N and seules[j] - seules[j - 1] > 1 else 12); tot = sum(w[i:j]) + sum(esp[i + 1:j]) + t * (j - i - 1); x = X0[n] + (M if n == len(cases) - 1 else larg[n] - M - tot if n == 0 and seules[j] - seules[j - 1] == 1 else M if n == 0 else (larg[n] - tot) / 2)
            for q_ in range(i, j):
                x += esp[q_] if q_ > i else 0; k, ac = masque(mot[seules[q_]], h, police, ita, gras); k = k.resize((max(1, round(k.width * r * f)), k.height), Image.LANCZOS); u = np.zeros_like(z); ligne(u, o, cases[n], mot[seules[q_]], fond='vide', place=(k, x, Y + (acc - ac) / SS, h, ac), **q); z = np.where(u[..., 3:] > z[..., 3:], u, z); x += w[q_] + t
            z = z[:c[3] - c[1], int(X0[n]):int(X0[n]) + larg[n]]; a[c[1]:c[3], c[0]:c[2]] = 0; a[c[1]:c[1] + z.shape[0], c[0]:c[0] + z.shape[1]] = z
        return coup
    for n, (c, x) in enumerate(zip(cases, X0)):
        x = int(x); g = coup[n - 1] if n else None; d = coup[n] if n < len(cases) - 1 else None; i0 = g[1] + 1 if g and g[0] == 'lettre' else 0; i1 = d[1] + 1 if d and d[0] == 'lettre' else len(mot)
        t = mot[i0:i1]; dg = len(t) - len(t.lstrip()); t = t.strip()
        z = tout[n] if i0 == 0 and i1 == len(mot) else rendu(t, gx + l[i0 + dg + len(t) - 1] - masque(t, h, police, ita, gras)[0].width * r / SS, n)
        if g and g[0] == 'colonne': z[:, :g[2]] = 0
        if d and d[0] == 'colonne': z[:, d[2]:] = 0
        z = z[:c[3] - c[1], x:x + larg[n]]; q0 = a[c[1]:c[3], c[0]:c[2]]
        if fond == 'vide': q0[:] = 0; q0[:, :z.shape[1]] = z
        else: al = z[..., 3:] / 255; q0[..., :3] = z[..., :3] * al; q0[..., 3] = 255      # mask on black
    return coup
def eclats(a, pieces, lueurs, taille=0.6, rayon=2, seuil=70):
    """Glow copies of the sprites, as measured in the Japanese textures: each one is its own sprite in white at 60 %, centred, with light rays (the game enlarges it)."""
    for (x0, y0, x1, y1), (u0, v0, u1, v1) in zip(pieces, lueurs):      # dark bands of the metal are filled
        z = a[y0:y1, x0:x1]; m = np.clip((z[..., :3].max(-1) * z[..., 3] / 255 - seuil) / 50, 0, 1) * 255; m = cv2.morphologyEx(m.astype(np.float32), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); w, h = u1 - u0, v1 - v0; M = np.float32([[taille, 0, w / 2 - taille * (x1 - x0) / 2], [0, taille, h / 2 - taille * (y1 - y0) / 2]])
        g = cv2.GaussianBlur(cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_AREA), (0, 0), rayon); g = np.maximum(g, rayons(np.repeat(g[..., None], 4, -1), 14, 0.35)[..., 0] * 0.8); a[v0:v1, u0:u1, :3] = 255; a[v0:v1, u0:u1, 3] = np.clip(g * 1.15, 0, 255)
def flou(a, b, rayon=1.7, force=1.3):
    """Soft copy: the box b blurred as the game's own soft masks are (white letters on alpha, or on black)."""
    z = a[b[1]:b[3], b[0]:b[2]]; alpha = z[..., 3].min() < 250; v = z[..., 3] if alpha else z[..., :3].max(-1)
    v = np.clip(cv2.GaussianBlur(cv2.dilate(v.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), rayon) * force, 0, 255)
    if alpha: z[..., :3] = 255; z[..., 3] = v
    else: z[..., :3] = v[..., None]
def rayons(L, n=14, force=0.45):
    """Light rays: the picture averaged with its own enlargements, like the glow copies of the game."""
    H, W = L.shape[:2]; c = (W / 2, H / 2); P = np.stack([cv2.warpAffine(L, cv2.getRotationMatrix2D(c, 0, 1 + force * i / n), (W, H)) for i in range(n)]); return np.clip(P.mean(0) * 1.5, 0, 255)
def appliquer(im, lignes, k, defaut={}):
    """k = 0 English, 1 French."""
    o = arr(im); a = o.copy(); err = []
    for b, en, fr, *op in lignes:
        if en is eclats: eclats(a, b, fr, **(op[0] if op else {})); continue      # (sprites, eclats, their glow copies)
        if en is flou: flou(a, b, **(fr or {})); continue      # (box, flou, options): after the entry that draws the box
        mot = (en, fr)[k]
        if isinstance(b, list): reparti(a, o, b, mot, **{**defaut, **(op[0] if op else {})}); continue
        if mot is None: continue
        try: ligne(a, o, b, mot, **{**defaut, **(op[0] if op else {})})
        except TropLong as e: err.append(str(e))
    if err: raise TropLong(' | '.join(err))
    return img(a)
_index = None
def cibles(t):
    global _index
    if _index is None: _index = list(csv.DictReader(open(IMG + '/index.tsv', encoding='utf-8'), delimiter='\t'))
    return [x['png'].replace('\\', '/') for x in _index if x['texture'] == t]
def charger(t, n=0): return Image.open(IMG + '/jp/' + cibles(t)[n]).convert('RGBA')
def produire(R, famille, seulement=None):
    """Drafts in a-valider/{en,fr} + sheet Japanese | English | French."""
    faits = []; n = 0; rates = {}
    for t, r in R.items():
        if seulement and not any(s in t for s in seulement): continue
        vus = {}
        for p in cibles(t):
            im = Image.open(IMG + '/jp/' + p).convert('RGBA'); c = hashlib.md5(im.tobytes()).hexdigest()
            if c not in vus:
                try:
                    if callable(r): v = r(im, 0), r(im, 1)
                    else: d, l = (r[0], r[1:]) if isinstance(r[0], dict) else ({}, r); v = appliquer(im, l, 0, d), appliquer(im, l, 1, d)
                    vus[c] = v; faits.append((t, im) + v)
                except (TropLong, Exception) as e:
                    if not isinstance(e, TropLong): import traceback; traceback.print_exc()
                    rates[t] = str(e); vus[c] = None
            if vus[c]:
                n += 1
                for lang, i in zip(('en', 'fr'), vus[c]): d = IMG + '/a-valider/' + lang + '/' + p; os.makedirs(os.path.dirname(d), exist_ok=True); i.save(d)
        if not vus: rates[t] = 'not in the index'
    if faits:
        faits.sort(key=lambda f: f[1].height); L = max(f[1].width for f in faits) + 8; s = Image.new('RGB', (3 * L, sum(f[1].height + 8 for f in faits)), (90, 90, 112)); y = 0
        for t, *v in faits: [s.paste(i, (k * L, y), i) for k, i in enumerate(v)]; y += v[0].height + 8
        s.save(IMG + '/a-valider/planche_%s.png' % famille); print(famille, s.size)
    print(n, 'files', len(faits), 'different'); [print('  FAILED', t, e) for t, e in rates.items()]; return not rates
