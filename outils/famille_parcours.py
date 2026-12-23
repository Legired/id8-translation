"""Course, direction, time and weather names: the big plates (loading, decision, time ranking) and their glow copies.
The clean plates are rebuilt from the atlas itself: each pixel is read in the rows where no letter covers it."""
import numpy as np, cv2, functools
import lettrage as L
from famille_hud import COURSES, grille
C8 = (['', 'akinako', 'usui', 'myogi', 'akagi', 'akina', 'iroha', 'hakone', 'tsukuba', 'sadamine'], ['tsuchisaka', 'momiji', 'happo', 'nana', 'nagao', 'tsubaki', 'neige', '', 'sec', 'pluie'], ['', 'dh', 'hc', 'ccw', '', 'jour', 'nuit'], ['cw', 'aller', 'retour', 'contre'])
C7 = (['', 'akinako', 'usui', 'myogi', 'akagi', 'akina', 'iroha', 'happo', 'tsukuba', 'nagao'], ['tsubaki', 'sadamine', 'tsuchisaka', 'nana', 'neige', 'tsuchisaka2', 'tsukuba2', '', 'sec', 'pluie'], C8[2], C8[3])
XC = ((0, 280), (292, 572), (600, 880), (880, 1160)); LARGE = (190, 190, 130, 130); CH = 100
@functools.lru_cache(None)
def halos():
    """Shape of every Japanese name, read in the glow copy: {name: alpha of its cell}."""
    g = L.arr(L.charger('CRSmain010_decision_glow_n_D8'))[..., 3]; return {n: np.pad(g[j * CH:(j + 1) * CH, XC[c][0]:XC[c][1]], ((0, 0), (0, 12)))[:, :280] for c, col in enumerate(C8) for j, n in enumerate(col) if n}
@functools.lru_cache(None)
def meteo_lettres():
    """Exact shape of 晴れ and 雨 (with their rim): where the cell differs from the empty weather plate of row 7 (identical elsewhere in the body atlas)."""
    o = L.arr(L.charger('CRSmain010_decision_body_n_D8')).astype(np.float64); x0, x1 = XC[1]; v = o[700:800, x0:x1]
    return {n: cv2.dilate((np.abs(o[r:r + CH, x0:x1] - v).max(-1) > 10).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0 for r, n in ((800, 'sec'), (900, 'pluie'))}
def traits(z, n):
    """Strokes of 晴れ / 雨 in this copy of the atlas (the copies do not all put them at the same place): dark letter pixels near the glow zone, with their rim."""
    xs = np.where(zone(n).any(0))[0]; dark = (L.lum(z) < 110) & (z[..., 3] > 128); dark[:, :max(xs[0] - 25, 0)] = False; dark[:, xs[-1] + 5:] = False
    if dark.sum() < 300 and z is not None and not getattr(traits, 'dedans', False):      # white letters: same place as in the dark copy 'last'
        traits.dedans = True; o = L.arr(L.charger('CRSmain010_decision_last_n_D8')); r = {'sec': 800, 'pluie': 900}[n]; m = traits(o[r:r + CH, XC[1][0]:XC[1][1]], n); traits.dedans = False; return m
    return cv2.dilate(dark.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
def zone(n):
    """Cell covered by the letters of n (rough for the two names the glow copy does not have)."""
    h = halos()
    if n in h: return h[n] > 12
    m = np.zeros((CH, 280), bool); m[4:96, 20:210] = True; return m
def plaques(o, noms, c, vides):
    """Clean plates of the column c, one per row."""
    x0, x1 = XC[c]; cel = {j: o[j * CH:(j + 1) * CH, x0:x1] for j, n in enumerate(noms[c]) if n}; R = {}
    groupes = [[j for j in cel if noms[c][j] not in ('sec', 'pluie', 'jour', 'nuit')], [j for j in cel if noms[c][j] in ('sec', 'pluie', 'jour', 'nuit')]]
    for gr in groupes:
        if not gr: continue
        src = [(cel[j], (cv2.dilate(zone(noms[c][j]).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0) & ~(traits(cel[j], noms[c][j]) if c == 1 and noms[c][j] in ('sec', 'pluie') else np.zeros(cel[j].shape[:2], bool))) for j in gr]
        if vides and c in (0, 2) and noms[c][gr[0]] != 'jour' and o[:CH, x0:x1, 3].mean() > 40: src.append((o[:CH, x0:x1], np.ones((CH, x1 - x0), bool)))
        if vides and c == 2 and noms[c][gr[0]] == 'jour' and o[400:500, x0:x1, 3].mean() > 40: src.append((o[400:500, x0:x1], np.ones((CH, x1 - x0), bool)))
        S = np.zeros((CH, x1 - x0, 4)); N = np.zeros((CH, x1 - x0))
        for z, libre in src: p = z.copy(); p[..., :3] *= p[..., 3:] / 255; S[libre] += p[libre]; N += libre
        ok = N > 0; P = S / np.maximum(N, 1)[..., None]
        for y in range(CH):
            if ok[y].any() and not ok[y].all(): xs = np.arange(x1 - x0); P[y] = np.stack([np.interp(xs, xs[ok[y]], P[y, ok[y], i]) for i in range(4)], -1)
        for j in gr: R[j] = P
        if c == 1 and noms[c][gr[0]] in ('sec', 'pluie') and len(noms[c]) > 7 and not noms[c][7] and o[700:800, x0:x1, 3].sum() > 1000:      # the empty weather plate of row 7: same plate without letters
            vide = o[700:800, x0:x1].astype(np.float64); vide[..., :3] *= vide[..., 3:] / 255
            for (z, libre), j in zip(src, gr): p = z.astype(np.float64); p[..., :3] *= p[..., 3:] / 255; R[j] = np.where(libre[..., None], p, vide) if np.median(np.abs(p - vide)[libre]) < 1 else np.where(libre[..., None], p, P)      # other plate shape: own pixels, the mean plate under the old letters
        if c in (2, 3) and noms[c][gr[0]] not in ('jour', 'nuit') and not noms[2][0] and o[:CH, XC[2][0]:XC[2][1], 3].mean() > 15:      # directions: the empty plate at the top of column 2 is the same plate
            vide = o[:CH, XC[2][0]:XC[2][1]].astype(np.float64); vide[..., :3] *= vide[..., 3:] / 255
            for (z, libre), j in zip(src, gr): p = z.astype(np.float64); p[..., :3] *= p[..., 3:] / 255; R[j] = np.where((libre & (np.abs(p - vide).max(-1) < 12))[..., None], p, vide)
    return R
def aspect(cellules):
    """Colour of the letters and of their rim, by height: median over all the names of the column (premultiplied RGBA)."""
    Q = [[[] for _ in range(L.NT)] for _ in range(2)]
    for z, h, sombre in cellules:
        d = cv2.distanceTransform((h > 240).astype(np.uint8), cv2.DIST_L2, 5); v = L.lum(z) * z[..., 3] / 255; s = L.otsu(v[d > 5]); F = (d > 5) & ((v <= s) if sombre else (v > s)); b = L.boite(F); e = L.distance(F); p = z.copy(); p[..., :3] *= p[..., 3:] / 255
        t = np.clip(((np.mgrid[0:z.shape[0], 0:z.shape[1]][0] + 0.5 - b[1]) / (b[3] - b[1]) * 0.6 + 0.2) * L.NT, 0, L.NT - 1).astype(int)
        for q, m in zip(Q, (e > 1.8, (e < -1.5) & (e > -3.5) & (d > 1))):
            for y in np.unique(t[m]): q[y].append(p[m & (t == y)])
    R = []
    for q in Q: S = np.zeros((L.NT, 1, 4)); N = np.zeros((L.NT, 1)); [(S.__setitem__((y, 0), np.median(np.concatenate(c), 0)), N.__setitem__((y, 0), 1)) for y, c in enumerate(q) if c and sum(map(len, c)) > 20]; R.append(L.lisser(S, N)[:, 0].astype(np.float32))
    return R
def pose(n, c, k, cx, haut, bord):
    """Our name in its cell: distance to the edge of the letters, height in the letter, distance as a column of the table."""
    meteo = n in ('sec', 'pluie'); h = haut if c < 2 and not meteo else haut * 0.82; lg = 130 if meteo else LARGE[c]
    lim = None
    if n in halos(): xs = np.where(zone(n).any(0))[0]; lim = (xs[0] + 7.5, xs[-1] - 8.5); lg = min(lg, lim[1] - lim[0])      # no wider than the Japanese word (with its rim): the game shows the cells side by side
    m, acc = L.masque(COURSES[n][k], h, 'pinceau', gras=1.35); r = lg * L.SS / m.width
    if r < 0.75: h *= max(r / 0.75, 0.75); m, acc = L.masque(COURSES[n][k], h, 'pinceau', gras=1.35); r = lg * L.SS / m.width
    if r < 1: m = m.resize((round(m.width * r), m.height), L.Image.LANCZOS)
    X = max((np.mean([np.where(zone(v).any(0))[0].mean() for v in ('sec', 'pluie')]) if meteo else cx) - m.width / L.SS / 2, bord + 2); Y = max(50 - h / 2 - acc / L.SS, bord)
    if lim: X = min(max(X, lim[0]), lim[1] - m.width / L.SS)
    g = L.Image.new('L', (280 * L.SS, CH * L.SS)); g.paste(m, (round(X * L.SS), round(Y * L.SS))); d = L.distance(np.array(g) > 127) / L.SS; yy = (np.mgrid[0:d.shape[0], 0:d.shape[1]][0] + 0.5) / L.SS
    return d, (np.clip((yy - Y - acc / L.SS) / h * 0.6 + 0.2, 0.01, 0.98) * L.NT).astype(np.float32), np.clip(d * 2 + 2 * L.DM, 0, 4 * L.DM).astype(np.float32)
def centre(noms): return np.median([(b[0] + b[-1]) / 2 for b in (np.where(zone(n).any(0))[0] for n in noms if n in halos())])
def atlas(im, k, noms, sombre=True, bord=4.5, vides=False, haut=52):
    o = L.arr(im); a = o.copy()
    for c, col in enumerate(noms):
        x0, x1 = XC[c]; P = plaques(o, noms, c, vides); js = [j for j in P if col[j] in halos()]
        face, lisere = aspect([(o[j * CH:(j + 1) * CH, x0:x1], halos()[col[j]], sombre) for j in js]); cx = centre([col[j] for j in js])
        for j in P:
            d, t, e = pose(col[j], c, k, cx, haut, bord)
            V = P[j].copy(); dim = (x1 - x0, CH); petit = lambda q: cv2.resize(q.astype(np.float32), dim, interpolation=cv2.INTER_AREA)
            if sombre: V = V * np.array([1, 1, 1, 0]) * (1 - petit(np.clip((d + bord + 4) / 4, 0, 1) * 0.45))[..., None] + V * np.array([0, 0, 0, 1]); om = petit(np.clip((d + bord + 4) / 4, 0, 1) * 0.45) * 255; V[..., 3] = om + V[..., 3] * (1 - om / 255)
            ty = np.clip(t.astype(int), 0, L.NT - 1)
            for c4, g in ((lisere, bord), (face, 0)): m = np.clip((d + g) * L.SS + 0.5, 0, 1); V = V * (1 - petit(m))[..., None] + petit(c4[ty] * m[..., None])
            q = V; al = q[..., 3:]; a[j * CH:(j + 1) * CH, x0:x1] = np.concatenate([np.where(al > 0.5, q[..., :3] / np.maximum(al, 0.5) * 255, 0), al], -1)
    return L.img(a)
def halo(im, k):
    """Glow copy: white body 5 px around the letters, then fading."""
    o = L.arr(im); a = np.zeros_like(o); a[..., :3] = 255
    for c, col in enumerate(C8):
        for j, n in enumerate(col):
            if not n: continue
            d = cv2.resize(pose(n, c, k, centre([v for v in col if v]), 52, 6)[0], (280, CH), interpolation=cv2.INTER_AREA); a[j * CH:(j + 1) * CH, XC[c][0]:XC[c][1], 3] = np.clip((d + 13) / 7, 0, 1) * 255
    return L.img(a)
VR = dict(police='pinceau', gras=1.4, haut=0.64, plancher=0.6)
def couches(haut, bas, blanc=False):
    """Layers of the time ranking names: shadow or glow, white rim, letters."""
    return [((255, 255, 255, 70), 7, 0, 0), ((255, 255, 255, 120), 5, 0, 0), ((255, 255, 255, 255), 3, 0, 0), ((haut, bas), 0, 0, 0)] if blanc else [((0, 0, 0, 60), 6, 0, 0), ((0, 0, 0, 100), 4.5, 0, 0), (((245, 250, 250, 255), (190, 205, 205, 255)), 2.5, 0, 0), ((haut, bas), 0, 0, 0)]
def classement(blanc):
    n = dict(plat=couches((165, 165, 165, 255), (205, 205, 205, 255), True) if blanc else couches((16, 24, 24, 255), (20, 80, 66, 255))); v = dict(VR, **n); g = dict(plancher=0.6, haut=0.75)
    na = dict(g, haut=0.62, large=108, plat=couches((255, 170, 60, 255), (255, 120, 20, 255), True) if blanc else couches((60, 20, 8, 255), (225, 95, 20, 255))); st = dict(g, plat=couches((60, 150, 255, 255), (20, 90, 230, 255), True) if blanc else couches((95, 80, 235, 255), (40, 20, 150, 255)))
    return grille([['akinako', 'usui', 'myogi', 'akagi', 'akina', 'iroha', 'hakone', 'tsukuba']], 12, 1, 0, 60, 148, 58, large=112, **v) + grille([['tsuchisaka', 'momiji', 'happo', 'nana', 'nagao', 'tsubaki', 'neige', 'sadamine']], 196, 1, 0, 60, 150, 58, large=116, **v) + \
        grille([['dh', 'hc', 'ccw', 'cw', 'aller', 'retour', 'contre']], 390, 1, 0, 60, 100, 58, large=80, **v) + [((30, 481, 150, 538), 'NATIONAL', 'NATIONAL', na), ((30, 541, 150, 598), 'STORE', 'SALLE', st)] + [((215, y, 490, y + 57), *t, dict(g, **n)) for y, t in ((481, ('OVERALL RANKING', 'CLASSEMENT')), (541, ('TOP BY CAR A', 'TOP VOITURE A')), (601, ('TOP BY CAR B', 'TOP VOITURE B')))]
ETAPES = [('akinako', 'sec', 'jour'), ('usui', 'sec', 'jour'), ('myogi', 'sec', 'nuit'), ('akagi', 'sec', 'nuit'), ('akina', 'sec', 'nuit'), ('neige',), ('iroha', 'sec', 'nuit'), ('momiji', 'sec', 'nuit'), ('happo', 'sec', 'nuit'), ('sadamine', 'sec', 'nuit'), ('sadamine', 'pluie', 'nuit'), ('tsuchisaka', 'sec', 'jour'),
          ('tsuchisaka', 'sec', 'nuit'), ('tsukuba', 'sec', 'nuit'), ('nana', 'sec', 'jour'), ('nagao', 'sec', 'nuit'), ('nana', 'pluie', 'nuit'), ('tsubaki', 'sec', 'nuit'), ('tsubaki', 'sec', 'nuit')]
R = {'XRKmain010_title_course_a_D8': [((4, 44 + 40 * i, 256, 76 + 40 * i), *[' / '.join(COURSES[c][k] for c in e) for k in (0, 1)], dict(al='g', large=236, plancher=0.5, haut=0.85)) for i, e in enumerate(ETAPES)],
     'CRSmain010_decision_glow_n_D8': halo, 'CRSmain010_decision_body_n_D8': lambda i, k: atlas(i, k, C8, vides=True), 'CRSmain010_decision_last_n_D8': lambda i, k: atlas(i, k, C8), 'CRSmain010_decision_grow_n_D8': lambda i, k: atlas(i, k, C8, sombre=False),
     'CRSmain010_decision_n_D7': lambda i, k: atlas(i, k, C7, sombre=False), 'RACopen010_course_body_n_D7': lambda i, k: atlas(i, k, C7),
     'ADVrank_decision_body_a_D8': [dict(face='alpha')] + classement(False), 'ADVrank_decision_bodygrow_a_D8': [dict(face='alpha')] + classement(True)}
if __name__ == '__main__': import sys; L.produire(R, 'parcours', sys.argv[1:])
