"""Mode select: the three mode buttons with their lists and masks (MODmain010_panel), the buttons of the solo screen (MODmain020_panel),
their brush titles, captions and notices, and the mode name shown at the top right of most screens (HDEcmn000_mode).
Buttons: the photos behind the letters are complete textures of the game (bg_image), found again at their scale and toned to the
button; the frames are the empty ones of famille_ouinon2.py. No erasing. Lists and notices: plain gradients, filled row by row.
  python outils/famille_modes.py     -> travail/images/a-valider/{en,fr}/... + planche_modes.png"""
import os, csv, functools, glob
import numpy as np, cv2
from PIL import Image, ImageFilter
import style, pinceau, lettrage as lettrage_g, famille_accueil as ac, famille_permis as fp, famille_zselect as zs
from famille_ouinon2 import IMG, KDS, CADRE, vide
arr, couche, grossir, sur = ac.arr, ac.couche, ac.grossir, ac.sur
img = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
@functools.lru_cache(None)
def L(nom): return Image.open(sorted(glob.glob(IMG + '/jp/*/' + nom + '.png'))[0]).convert('RGBA')
GRIS = lambda deg, f: [(p, (int(sum(c) / 3 * f),) * 3) for p, c in deg]
COULEURS = dict(fp.COULEURS, gris=tuple(GRIS(d, 0.95) for d in fp.COULEURS['cuivre']))
# ---- letters of a button
def lettrage(T, mot, b, bord):
    """Mask of the word on a T x T button: height of the Japanese box b (rim included), condensed to its width at most (the Japanese letters are condensed too)."""
    m = ac.cadrer(ac.rodin(mot, b[3] - b[1] - 2 * bord, 0.14), b[2] - b[0] - 2 * bord, 0.54); return sur((T, T), m, (b[0] + b[2] - m.width) // 2, b[3] - bord - m.height)
def metal(im, m, b, c, bord):
    r = grossir(m, bord); im.alpha_composite(ac.ombre(r, 1, 2, 0.8, 2, 3)); im.alpha_composite(couche(grossir(m, bord + 1), zs.NOIR[:3]))
    im.alpha_composite(ac.vertical(r, COULEURS[c][1], b[1], b[3])); im.alpha_composite(ac.vertical(m, COULEURS[c][0], b[1] + bord, b[3] - bord))
def grad(a): g = cv2.GaussianBlur(a[..., :3].mean(2).astype(np.float32), (0, 0), 1.2); return np.hypot(cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1))
@functools.lru_cache(None)
def photo(nom, k, T, z, source):
    """The complete photo at the scale and place it has in button k of the texture nom (z = part of the button without letters)."""
    p = grad(arr(L(nom).crop((k * T, 0, k * T + T, T)).crop(z))); S = arr(L(source)); v = (-1,)
    for e in np.arange(0.35, 1.1, 0.005):
        g = grad(cv2.resize(S, None, fx=e, fy=e, interpolation=cv2.INTER_AREA))
        if g.shape[0] >= p.shape[0] and g.shape[1] >= p.shape[1]: r = cv2.minMaxLoc(cv2.matchTemplate(g, p, cv2.TM_CCOEFF_NORMED)); v = max(v, (r[1], e, r[3]))
    if v[0] < 0.8: raise SystemExit('photo not found: ' + nom)
    _, e, (x, y) = v; M = np.float32([[e, 0, z[0] - x], [0, e, z[1] - y]]); return cv2.warpAffine(S, M, (T, T), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
def cadre(c, T):
    f = arr(CADRE['cuivre' if c == 'gris' else c].crop((0, 0, 260, 260)).resize((T, T), Image.LANCZOS))
    if c == 'gris': f[..., :3] = f[..., :3].mean(2)[..., None]
    return f
def lettres(cell, b):
    """Japanese letters of a cyan button, rim and shadow included."""
    T = cell.width; s = 260 / T; f = Image.new('RGBA', (520, 260)); f.paste(cell.resize((260, 260), Image.LANCZOS), (260, 0)); fp.BOITE = tuple(int(v * s) for v in b)
    m = fp.lettres(f); m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)); return cv2.resize(m, (T, T), interpolation=cv2.INTER_NEAREST) > 0
def fond(cell, c, P, ma, b):
    """Button without letters."""
    T = cell.width; A = arr(cell); F = cadre(c, T); inter = cv2.resize(arr(vide('sombre').crop((0, 0, 260, 260)))[..., 3], (T, T)) > 128; un = np.ones((T, T), np.float32)
    dans = cv2.erode((inter & (F[..., 3] < 20)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; vu = dans & ~ma; S = P.copy(); S[..., 3] = 255; S[..., :3] = np.maximum(S[..., :3], 4)
    if c != 'cyan': S[..., :3] = S[..., :3].mean(2)[..., None]
    X = zs.teinter(S, np.maximum(A, 1), vu.astype(np.float32), [un]); p = np.clip(cv2.GaussianBlur(cv2.erode(vu.astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 1.5), 0, 1)[..., None]
    f = np.where(inter[..., None], A * p + X * (1 - p), 0); f[..., 3] = np.where(inter, 255, 0); f = img(f); f.alpha_composite(img(F)); f = arr(f)
    r = A.copy(); z = ma & (np.arange(T)[:, None] < b[3] + 14); z = cv2.dilate(z.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; r[z] = f[z]; return img(r)
# ---- solo screen: 2 buttons of 260 + mask
B2 = {'1': (10, 37, 249, 108), '2': (12, 37, 249, 108), '3': (22, 36, 236, 107), '4': (9, 37, 250, 108)}
SOLO = {1: ('1', ('cuivre', 'cyan'), 'LEGEND', 'LÉGENDE'), 2: ('2', ('cuivre', 'cyan'), 'TIME', 'CHRONO'), 3: ('3', ('cuivre', 'cyan'), 'ONLINE', 'RÉSEAU'), 4: ('4', ('cuivre', 'cyan'), 'EVENT', 'EVENT'),
        5: ('3', ('gris', 'gris'), 'ONLINE', 'RÉSEAU'), 6: ('4', ('gris', 'gris'), 'EVENT', 'EVENT'), 7: ('4', ('gris', 'gris'), 'EVENT', 'EVENT')}
def solo(im, n, mot):
    i, cs = SOLO[n][:2]; b = B2[i]; base = 'MODmain020_panel_0%s_a_D8' % i; e = im.copy(); ma = lettres(L(base).crop((260, 0, 520, 260)), b)
    P = photo(base, 1, 260, (52, 116, 208, 170), 'MODmain010_bg_image_01_a_D8' if i == '1' else 'MODmain020_bg_image_0%s_a_D8' % i); m = lettrage(260, mot, b, 5)
    for k, c in enumerate(cs): f = fond(im.crop((k * 260, 0, k * 260 + 260, 260)), c, P, ma, b); metal(f, m, b, c, 5); e.paste(f, (k * 260, 0))
    p = Image.new('RGBA', (128, 128), (0, 0, 0, 255)); p.alpha_composite(KDS.crop((521, 1, 649, 129))); e.paste(masque(p, m, 5), (521, 1))
    print(n, mot, 'mask offset (%d, %d), match %.2f' % style.verifier_masque(e.crop((260, 0, 520, 260)), p, (30, 34, 230, 112)) if n < 5 else '')
    if mot == 'LÉGENDE': S = dict(fond='lisse', ef=4, large=140, h=17, plancher=0.6); e = lettrage_g.appliquer(e, [((54, 170, 210, 204), None, 'Mode Histoire', dict(S, face=lambda z: z[..., :3].max(-1) < 88)), ((316, 170, 468, 204), None, 'Mode Histoire', dict(S, face=lambda z: z[..., 2] > 190))], 1)
    return e
def masque(p, m, bord):
    t = Image.new('RGBA', m.size); t.alpha_composite(couche(grossir(m, bord + 2), (0, 0, 0))); t.alpha_composite(couche(grossir(m, bord), (255, 255, 255))); t.alpha_composite(couche(m, (0, 0, 0))); p.alpha_composite(t.resize(p.size, Image.LANCZOS)); return p
# ---- first screen: 3 buttons of 400, cyan then copper; two masks of 200 each; lists
B4 = [(36, 40, 362, 122), (50, 42, 350, 122), (46, 42, 350, 122)]; LISTES = [(1000, 200), (1000, 600), (1000, 1000)]
def remplir(a, b, marge=3):
    """Fills the box row by row, from the colours on its left to those on its right."""
    x0, y0, x1, y1 = b; g, d = a[y0:y1, x0 - marge:x0].mean(1), a[y0:y1, x1:x1 + marge].mean(1); t = np.linspace(0, 1, x1 - x0)[None, :, None]; a[y0:y1, x0:x1] = g[:, None] * (1 - t) + d[:, None] * t
def vif(z):
    """Colour of small letters: the most frequent bright pixels."""
    q = z.reshape(-1, 4); q = q[q[:, 3] > 200]; v = q[:, :3].max(1); return tuple(int(c) for c in np.median(q[v >= np.percentile(v, 93)], 0)[:3])
def ecrire(a, b, mot, coul, h=None, cx=None, ita=0.25, large=None, opacite=1.0, halo=1.0):
    """Small italic line in the box of the Japanese one."""
    i = img(a); h = h or b[3] - b[1]; m = ac.cadrer(ac.rodin(mot, h, ita), large or b[2] - b[0]); cx = cx or (b[0] + b[2]) / 2; m = sur(i.size, m, round(cx - m.width / 2), b[3] - m.height + (max(0, m.height - h) if any(c in mot for c in 'gjpqy') else 0))
    i.alpha_composite(ac.ombre(m, 1, 1, 0.9 * halo, 1, 1)); i.alpha_composite(couche(m.point(lambda v: int(v * opacite)), coul)); a[:] = arr(i)
def trois(im, mots, listes, avis):
    e = im.copy(); B = [arr(im.crop((p * 400 + 201, 801, p * 400 + 399, 999))) for p in range(3)]; Bv = np.max(B, 0)
    for p, (mot, b) in enumerate(zip(mots, B4)):
        cell = lambda k: im.crop((p * 400, k * 400, p * 400 + 400, k * 400 + 400)); ma = lettres(cell(0), b); bg = 'MODmain010_bg_image_0%d_a_D8' % (p + 1)
        P = photo('MODmain010_panel_a_D8', p, 400, (90, 130, 330, 200) if p == 0 else (80, 130, 320, 270), bg); m = lettrage(400, mot, b, 8)
        for k, c in enumerate(('cyan', 'cuivre')): f = fond(cell(k), c, P, ma, b); metal(f, m, b, c, 8); e.paste(f, (p * 400, k * 400))
        q = Image.new('RGBA', (200, 200), (0, 0, 0, 255)); q.alpha_composite(KDS.crop((521, 1, 649, 129)).resize((200, 200), Image.LANCZOS)); q = masque(q, m, 8); o = im.crop((p * 400, 800, p * 400 + 200, 1000)); z = (1, 1, 199, 74); o.paste(q.crop(z), z[:2]); e.paste(o, (p * 400, 800))
        v = img(Bv if p == 0 else np.where((np.arange(198) < 72)[:, None, None], Bv, B[p])); r = grossir(m, 10).resize((200, 200), Image.LANCZOS).crop((1, 1, 199, 199)); v.paste((0, 0, 0, 255), (0, 0), r); e.paste(v, (p * 400 + 201, 801))
        print(mot, 'mask offset (%d, %d), match %.2f' % style.verifier_masque(e.crop((p * 400, 0, p * 400 + 400, 400)), o, (45, 40, 355, 124)))
    a = arr(e)
    for (y, cx), ls in zip(LISTES, listes):
        for n, mot in enumerate(ls):
            if not mot: continue
            y0 = y + n * 20; l = 94; z = a[y0 + 1:y0 + 19, cx - l:cx + l]; verrou = mot[0] == '*'; coul = vif(np.delete(z, slice(l - 8, l + 8), 1) if verrou else z); cad = a[y0:y0 + 20, cx - 8:cx + 8].copy()
            remplir(a, (cx - l, y0, cx + l, y0 + 20), 2); t = a[y0:y0 + 20].copy(); ecrire(t, (cx - 88, 3, cx + 88, 16), mot.strip('*'), coul, 12); a[y0:y0 + 20] = t
            if verrou: j = (cad[..., 0] > 90) & (cad[..., 0] > cad[..., 2] + 50); j = cv2.dilate(j.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; a[y0:y0 + 20, cx - 8:cx + 8][j] = cad[j]
    for y, mot in zip((1054, 1114), avis):
        b = (904, y + 8, 1126, y + 24); c = vif(a[b[1]:b[3], b[0]:b[2]]); remplir(a, b, 2); t = a[y:y + 32].copy(); ecrire(t, (908, 9, 1122, 22), mot, c, 12); a[y:y + 32] = t
    return img(a)
# ---- brush titles and captions
def bruite(m, clair, fonce, graine, s=7):
    n = np.clip(0.5 + 0.42 * ac.bruit(m.height, m.width, s, graine), 0, 1)[..., None]; return img(np.dstack([np.array(clair) * n + np.array(fonce) * (1 - n), np.array(m)]))
def halo(z):
    """Colour of the glow around brush letters: the most saturated pixels."""
    q = z.reshape(-1, 4); q = q[(q[:, 3] > 60)]; s = q[:, :3].max(1) - q[:, :3].min(1); return tuple(int(c) for c in np.median(q[s >= np.percentile(s, 75)], 0)[:3])
def trait(taille, mot, b, h, gras=1.3, droite=False):
    m = ac.cadrer(pinceau.mot(mot, h, gras=gras), b[2] - b[0]); return sur(taille, m, b[2] - m.width if droite else b[0], b[3] - 2 - m.height)
MODES = [(20, 22, 462, 82), (24, 122, 462, 180), (22, 219, 462, 278), (24, 319, 466, 378)]
def titres(im, mots):
    e = ac.plein(im.size, (0, 0, 0)); a = arr(im)
    for b, mot in zip(MODES, mots): c = halo(a[b[1]:b[3], b[0]:b[2]]); m = trait(im.size, mot, b, 46); e.alpha_composite(couche(ac.ombre(m, 5, 5, 0.6).getchannel('A'), c)); e.alpha_composite(couche(grossir(m, 1), tuple(int(v * 0.6) for v in c))); e.alpha_composite(couche(m, (30, 30, 30)))
    return e
PHRASES = [(28, 11, 455, 38), (80, 39, 577, 65), (57, 88, 530, 119), (33, 139, 578, 170)]
def phrases(im, mots):
    e = ac.plein(im.size, (0, 0, 0)); a = arr(im)
    for k, (b, mot) in enumerate(zip(PHRASES, mots)):
        c = vif(a[b[1]:b[3], b[0]:b[2]]); m = trait(im.size, mot, b, 20 if k < 2 else 24, 1.25); e.alpha_composite(ac.ombre(m, 3, 2, 1.3)); e.alpha_composite(couche(grossir(m, 1), tuple(v // 4 for v in c))); e.alpha_composite(bruite(m, [min(255, v + 25) for v in c], [v * 0.8 for v in c], k))
    return e
AVIS = [(48, 13, 378, 28), (44, 53, 216, 68), (276, 53, 374, 68), (48, 93, 270, 108), (44, 133, 216, 148), (272, 133, 402, 148), (48, 173, 152, 188)]
def avis(im, mots):
    a = arr(im)
    for b, mot in zip(AVIS, mots): c = vif(a[b[1]:b[3], b[0]:b[2]]); remplir(a, b, 2); ecrire(a, (b[0] + 4, b[1] + 1, b[2] - 4, b[3] - 2), mot, c, 12)
    return img(a)
def entete(im, mot):
    """Mode name at the top right: black gradient above a coloured bar, both fading to the left (fade read on the bar, gradient at the right end)."""
    a = arr(im); f = a[74, :, 3]; f = np.maximum.accumulate(np.minimum(f, 245)) / 245; x0, y1 = 60, 75; g = a[:y1, 470:478].mean(1); r = a[74].copy(); c = halo(a[10:60, 120:460]); n = a.copy()
    n[:y1, x0:470, 3] = g[:, None, 3] * f[None, x0:470]; barre = a[:y1, 470:478, :3].max((1, 2)) > 40; n[:y1, x0:470, :3] = np.where(barre[:, None, None], r[None, x0:470, :3] * (g[:, None, :3].max(2, keepdims=True) / max(1, g[74, :3].max())), 0)
    e = img(n); b = (90, 18, 455, 70); m = trait(im.size, mot, b, 43 if pinceau.nu(mot) == mot else 38, 1.35, True); e.alpha_composite(couche(ac.ombre(m, 4, 3, 1.1).getchannel('A'), tuple(int(v * 0.8) for v in c))); e.alpha_composite(couche(sur(im.size, grossir(m, 1), 1, 1), tuple(int(v * 0.35) for v in c)))
    e.alpha_composite(bruite(m, (255, 255, 255), [min(255, int(150 + v * 0.35)) for v in c], 3, 6)); return e
H = {'01': ('STREET LEGEND', 'LÉGENDE'), '02': ('TIME ATTACK', 'TIME ATTACK'), '03': ('NATIONAL BATTLE', 'DUEL NATIONAL'), '04': ('RACER EVENT', 'ÉVÉNEMENT'), '05': ('KANTO PROJECT', 'PROJET KANTO'), '06': ('TAG BATTLE', 'DUEL EN DUO'), '07': ('STORE BATTLE', 'DUEL EN SALLE')}
R = {'MODmain010_panel_a_D8': (lambda i, m: trois(i, *m),
        (('1 PLAYER', 'CO-OP', 'VERSUS'), (('NATIONAL BATTLE', 'RACER EVENT', '*NATIONAL BATTLE', '*RACER EVENT', 'RACER EVENT', 'STREET LEGEND', 'TIME ATTACK', '', '*KANTO PROJECT', '*NATIONAL TAG'),
            ('KANTO PROJECT', 'NATIONAL TAG', 'KANTO PROJECT', '*NATIONAL TAG', 'KANTO PROJECT', 'NATIONAL TAG', 'STORE TAG', 'KANTO PROJECT', '*NATIONAL TAG', 'STORE TAG'), ('STORE BATTLE', '*STORE BATTLE')), ('Start as a pair to play!', 'Not open right now')),
        (('SOLO', 'COOP', 'DUEL'), (('DUEL NATIONAL', 'ÉVÉNEMENT', '*DUEL NATIONAL', '*ÉVÉNEMENT', 'ÉVÉNEMENT', 'LÉGENDE', 'TIME ATTACK', '', '*PROJET KANTO', '*DUO NATIONAL'),
            ('PROJET KANTO', 'DUO NATIONAL', 'PROJET KANTO', '*DUO NATIONAL', 'PROJET KANTO', 'DUO NATIONAL', 'DUO EN SALLE', 'PROJET KANTO', '*DUO NATIONAL', 'DUO EN SALLE'), ('DUEL EN SALLE', '*DUEL EN SALLE')), ('À deux, en même temps !', 'Fermé pour le moment'))),
     'MODmain020_mode_a_D8': (titres, ('STREET LEGEND', 'TIME ATTACK', 'NATIONAL BATTLE', 'RACER EVENT'), ('LÉGENDE', 'TIME ATTACK', 'DUEL NATIONAL', 'ÉVÉNEMENT')),
     'MODmain020_mode_caption_a_D8': (phrases, ('TAKE ON NEW RIVALS AND', 'BUILD YOUR RACING THEORY!', 'SET THE WORLD RECORD!', 'RACE THE WORLD ONLINE!'), ('DE NOUVEAUX RIVAUX !', 'CRÉE TA THÉORIE DE COURSE !', 'BATS LE RECORD DU MONDE !', 'DÉFIE LE MONDE EN LIGNE !')),
     'MODmain020_mode_notice_a_D8': (avis, ('Data goes to Initial D.NET once online', 'Playable when online!', 'Not started yet', 'Make a license to play!', 'Requirements not met', 'Already ended', 'Not held now'),
                                     ('Envoi vers Initial D.NET une fois en ligne', 'Jouable en ligne !', 'Pas commencé', 'Crée un permis pour jouer !', 'Conditions non remplies', 'Déjà terminé', 'Pas en cours'))}
R.update({'MODmain020_panel_0%d_a_D8' % n: (lambda i, m, n=n: solo(i, n, m), v[2], v[3]) for n, v in SOLO.items()}); R.update({'HDEcmn000_mode_%s_n_D8' % n: (entete, *v) for n, v in H.items()})
if __name__ == '__main__': ac.produire(R, 'modes')
