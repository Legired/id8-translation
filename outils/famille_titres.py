"""Screen titles (silver metal, white glow copy below): *_headline_* textures, transparent background, nothing to rebuild.
The metal is not imitated: its colours are read on all the Japanese titles together, by height in the letter and distance to its edge
(apprendre), then laid on our letters. Same letter height as the Japanese title, centred on it.
  python outils/famille_titres.py     -> travail/images/a-valider/{en,fr}/... + planche_titres.png
Not done: NEW PARTNER!! / NEW RIVAL!! (already English), KDSmain010 (TeamSide...: brush captions), ADVrank, KAI010, CRSmain010_subheadline."""
import os, csv
import numpy as np, cv2
from PIL import Image, ImageDraw
import style
from famille_ouinon2 import J, IMG
SS = 4; NET = 'INITIAL D.NET'
MIN = 0.6      # narrowest letters allowed: beyond, choose a shorter wording
TT = np.linspace(0, 1, 15); DD = (1.5, 2.5, 3.5, 5, 6.5, 8)      # grid of the metal: height in the letter, distance to the edge
BORD = (50, 62, 62); OMBRE = ((0, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5), (255, 255, 245, 167, 108, 62, 33, 14, 3, 0))      # line around the letter, alpha of the black shadow by distance
# texture without _n_D8 / _a_D8: (en, fr); '/' = small line above; list = several titles in the texture
MOTS = {
    'CINmain010_headline': ('D COIN CHARGE', 'RECHARGE D COINS'), 'CNT_headline': ('CONTINUE', 'CONTINUER'), 'CNTmain020_T_headline': ('GHOST', 'FANTÔME'),
    'CRS_headline': ('COURSE', 'PARCOURS'), 'GARmain010_headline': ('GARAGE', 'GARAGE'), 'GARpart10_headline': ('SHOP SELECT', 'CHOIX BOUTIQUE'),
    'GARnewc010_headline': ('NEW CAR SELECT', 'NOUVELLE VOITURE'), 'GOVestc010_headline': ('EVENT STICKERS', "STICKERS D'EVENT"),
    'GOVmile010_headline': ('MILEAGE', 'KILOMÉTRAGE'), 'GOVpass010_headline': (NET + '/TEMP PASSWORD', NET + '/CODE PROVISOIRE'),
    'GOVscsh010_headline': ('SCREENSHOT', "CAPTURE D'ÉCRAN"), 'GOVstmp010_headline': ('PLAY STAMPS', 'TAMPONS DE JEU'),
    'LICeven020_headline': ('EVENT RESULTS', 'BILAN ÉVÉNEMENT'), 'LICeven070_headline': ('EVENT PRIZES', 'PRIX ÉVÉNEMENT'),
    'LICstar030_headline': ('INITIAL D LICENSE', 'PERMIS INITIAL D'), 'LICnewc_040_headline': ('CHARA SELECT', 'CHOIX PERSO'),
    'LICnewc_050_headline': ('NAME ENTRY', 'TON NOM'), 'LICnewc_060_headline': ('DONE!', 'VALIDÉ !'),
    'LICrene010_headline': ('LICENSE RENEWAL', 'RENOUVELLEMENT'), 'LICupdt010_headline': ('LICENSE TRANSFER', 'TRANSFERT PERMIS'),
    'LICupdt050_headline': ('TRANSFER BONUS', 'BONUS TRANSFERT'), 'MOD_headline': ('MODE SELECT', 'CHOIX DU MODE'), 'XRSmain070_headline': ('MODE SELECT', 'CHOIX DU MODE'),
    'PRTmain010_parts_headline': ('ACCESSORY SHOP', 'ACCESSOIRES'), 'PRTmain010_aero_headline': ('AERO SHOP', 'BOUTIQUE AÉRO'),
    'RSLmain010_headline': ('RESULTS', 'RÉSULTATS'), 'RSLmain020_headline': ('REWARDS', 'RÉCOMPENSES'), 'RSLmain021_headline_XZ': ('TAG LEVEL', 'NIVEAU DUO'),
    'RSLmain021_headline': ('RACER CLASS', 'CLASSE PILOTE'), 'RSLmain040_headline': ('TITLE SELECT', 'CHOIX DU TITRE'), 'RSLmain070_headline': ('MY CHARA GAUGE', 'JAUGE DU PERSO'),
    'TMLadvt010_headline': ('INITIAL D FACTORY', 'GARAGE INITIAL D'), 'TMLcnfg010_headline': ('CONFIG', 'CONFIGURATION'), 'TMLcstm010_headline': ('MY SLOT', 'MY SLOT'),
    'TMLdnet010_headline': (NET + '/BUY ACCESS', NET + "/ACHAT D'ACCÈS"), 'TMLmain010_headline': ('FACTORY MENU', 'MENU GARAGE'),
    'TMLslot010_headline_mych': ('MY CHARA', 'MON PERSO'), 'TMLslot010_headline_myfm': ('MY FRAME', 'MON CADRE'), 'TMLslot010_headline_000': ('TITLE', 'TITRE'),
    'TMLplad010_headline': ('PLAY DATA', 'DONNÉES DE JEU'), 'TUNmain010_headline': (['TUNING', 'STEP UP'], ['TUNING', 'ÉVOLUTION']),
    'XRKmain010_headline': ('STAGE SELECT', 'CHOIX DU STAGE'), 'XRSmain030_headline': ('ROUTE ENTRY', 'CHOIX DE ROUTE'),
    'XRZmain070_headline': ('BOOST SPLIT', 'RÉPARTITION BOOST'), 'ZENmain010_headline': ('SET BARRICADES', 'POSER BARRICADES'),
}
def cle(t): return t.rsplit('_', 2)[0]
def face(a):
    """Letters (inside the dark rim) of a silver title; a = float RGBA."""
    return (a[..., :3].max(2) > 88) & (a[..., 3] > 200)
def distance(m):
    """Signed distance to the edge, > 0 inside; m = boolean."""
    m = m.astype(np.uint8); return cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) + np.where(m, -0.5, 0.5)
def boite(m):
    ys, xs = np.where(m); return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
def mesurer(o, deux=False):
    """o = one title (180 rows), deux = two lines expected: (letter box of the main line, box of the small line or None, vertical shift of the glow copy)."""
    a = np.array(o).astype(np.float32); y = 91; f = face(a); f[y:] = False
    al = a[..., 3]
    dec = max(range(84, 98), key=lambda d: -al[d:d + 82][f[:82][:al[d:d + 82].shape[0]]].mean() if d + 82 <= al.shape[0] else -999)
    ligne = f.any(1); n = np.where(ligne)[0]; trous = [k for k in range(n[0], n[0] + 24) if not ligne[k]]
    if deux and not trous: trous = [min(range(n[0] + 10, n[0] + 26), key=lambda k: f[k].sum())]
    if trous: p = f.copy(); p[trous[0]:] = False; g = f.copy(); g[:trous[0]] = False; return boite(g), boite(p), dec
    return boite(f), None, dec
def apprendre(titres):
    """metal[height in the letter, distance to the edge] (RGB), median over the Japanese titles: white with two grey bands, stronger in the middle of the strokes.
    Read coarsely and from 1.5 px inside on, then interpolated: a fine table keeps the compression noise of the originals (streaks, green edges)."""
    P = []
    for o in titres:
        a = np.array(o).astype(np.float32); (x0, y0, x1, y1), p, _ = mesurer(o)
        if p: continue
        f = face(a); f[91:] = False; d = distance(f); yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]; z = d > 1; P.append(np.c_[((yy - y0) / (y1 - y0))[z], d[z], a[z][:, :3]])
    P = np.concatenate(P); S = np.full((len(TT), len(DD), 3), np.nan)
    for i, t in enumerate(TT):
        for k, d in enumerate(DD):
            v = P[(np.abs(P[:, 0] - t) < 0.035) & (np.abs(P[:, 1] - d) < 0.5), 2:]
            if len(v) > 20: c = np.median(v, 0); S[i, k] = c[0], c[1:].mean(), c[1:].mean()      # red lower than the two others = the light blue tint
            elif k: S[i, k] = S[i, k - 1]      # no stroke that thick at this height
    S[0] = S[1]; S[-1] = S[-2]; return S.astype(np.float32)
def lueur(o, dec):
    """(alpha by distance to the letter, colour) of the glow copy of one title: full at the edge, nothing inside the letter; its strength differs from title to title."""
    a = np.array(o).astype(np.float64); f = face(a.astype(np.float32)); f[91:] = False; b = a[dec:dec + 82]; n = b.shape[0]; w = b[..., 3]; d = distance(f)[:n]
    g = [np.median(w[np.abs(d + k) < 0.5]) for k in range(1, 12)]; return np.array([g[0] * 1.15] + g), (b[..., :3] * w[..., None]).sum((0, 1)) / w.sum()
def lettres(txt, taille, lmax):
    """Mask of txt x SS, capitals taille px high, condensed to lmax px if needed -> (mask, row of the capitals' top, condensing)."""
    f = next(f for f in (style.police('rodin', t) for t in range(20 * SS, 130 * SS)) if f.getbbox('H')[3] - f.getbbox('H')[1] >= taille * SS)
    m = style.masque_txt(txt, f, 0.2); r = min(1, lmax * SS / m.width)
    if r < MIN: raise SystemExit('too long for the Japanese size (%.2f): %s' % (r, txt))
    haut = f.getbbox('H')[1] - f.getbbox(txt)[1]; return (m.resize((round(m.width * r), m.height), Image.LANCZOS) if r < 1 else m), haut, r
def metal(im, txt, y0, y1, cx, dec, st, marge=8):
    """Draws a title (capitals from y0 to y1) and its glow copy dec px lower."""
    W, H = im.size; R, G, C = st; m, haut, r = lettres(txt, y1 - y0, min(cx, W - cx) * 2 - 2 * marge); g = Image.new('L', (W * SS, (y1 + 24 + dec) * SS))
    x = round(cx * SS - m.width / 2); y = y0 * SS - haut
    if y < 0: raise SystemExit('accent above the texture: ' + txt)
    g.paste(m, (x, y)); d = distance(np.array(g) > 127) / SS; yy = (np.mgrid[0:d.shape[0], 0:d.shape[1]][0] + 0.5) / SS
    t = (yy - y0) / (y1 - y0); t = np.where(t < 0, 0.1, t); e = cv2.GaussianBlur(np.maximum(d, 0).astype(np.float32), (0, 0), 0.9 * SS)      # accents stay white; blurred distance = no ridge in the middle of the strokes
    c = cv2.remap(R, np.interp(e, DD, range(len(DD))).astype(np.float32), np.interp(t, TT, range(len(TT))).astype(np.float32), cv2.INTER_LINEAR)
    c = np.where(d[..., None] > 0, c, np.where(d[..., None] > -1.4, BORD, 0)); f = np.dstack([c, np.interp(-d, OMBRE[0], OMBRE[1])]).astype(np.float32); f[..., :3] *= f[..., 3:] / 255
    l = np.where(d > 0, 0, np.interp(-d, range(len(G)), G, right=0)).astype(np.float32)
    f = cv2.resize(f, (W, d.shape[0] // SS), interpolation=cv2.INTER_AREA); l = cv2.resize(l, (W, d.shape[0] // SS), interpolation=cv2.INTER_AREA)
    a = np.array(im).astype(np.float32); a[..., :3] *= a[..., 3:] / 255      # premultiplied
    h = min(y1 + 14, H); a[:h] = f[:h] + a[:h] * (1 - f[:h, :, 3:] / 255)
    h = min(y1 + 14, H - dec); b = a[dec:dec + h]; s = np.maximum(b[..., 3], l[:h]); b[..., :3] = C * s[..., None] / 255; b[..., 3] = s
    a[..., :3] = np.where(a[..., 3:] > 0.5, a[..., :3] * 255 / np.maximum(a[..., 3:], 0.5), 0); return Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)), r
def parties(o): return [o.crop((0, y, o.width, y + 180)) for y in range(0, o.height, 180)]
def rendre(o, mots, lut):
    out = Image.new('RGBA', o.size, (0, 0, 0, 0)); rs = []
    for k, (p, mot) in enumerate(zip(parties(o), mots if isinstance(mots, list) else [mots])):
        g, s, dec = mesurer(p, '/' in mot); im = Image.new('RGBA', p.size, (0, 0, 0, 0)); st = (lut,) + lueur(p, dec); cx = (g[0] + g[2]) / 2
        if abs(cx - p.width / 2) < 12: cx = p.width / 2
        if '/' in mot: haut, mot = mot.split('/'); im, _ = metal(im, haut, s[1], s[3], (s[0] + s[2]) / 2, dec, st)
        elif s: g = (g[0], g[1] - 6, g[2], g[3] - 6)      # ruby above the Japanese word, not needed: the line moves up a little
        f = style.police('rodin', 400); H = f.getbbox('H'); acc = max(0, H[1] - f.getbbox(mot)[1]) / (H[3] - H[1])      # accents above the capitals
        y0, y1 = g[1] + (4 if '/' in (mots if isinstance(mots, str) else '') else 0), g[3]      # two lines: capitals are flat on top, unlike kanji
        while y0 - acc * (y1 - y0) < 4: y0 += 1; y1 = min(g[3] + 3, y0 + g[3] - g[1])      # they must stay in the texture: up to 3 px lower, then smaller
        im, r = metal(im, mot, y0, y1, cx, dec, st); rs.append((g[3] - g[1], y1 - y0, round(r, 2))); out.paste(im, (0, 180 * k))
    return out, rs
if __name__ == '__main__':
    cibles = [(x['png'], cle(x['texture'])) for x in csv.DictReader(open(IMG + '/index.tsv', encoding='utf-8'), delimiter='\t') if cle(x['texture']) in MOTS]
    im = {p: Image.open(J + p).convert('RGBA') for p, _ in cibles}; un = {}
    for p, c in cibles: un.setdefault(im[p].tobytes(), (p, c))
    lut = apprendre([q for p, _ in un.values() for q in parties(im[p])]); pl = Image.new('RGBA', (3 * 590, sum(im[p].height + 6 for p, _ in un.values())), (70, 70, 110, 255)); y = 0; faits = {}
    for p, c in un.values():
        r = [rendre(im[p], MOTS[c][k], lut) for k in (0, 1)]; faits[im[p].tobytes()] = r; print(c, 'height, width ratio:', r[0][1], r[1][1])
        for k, i in enumerate((im[p], r[0][0], r[1][0])): pl.alpha_composite(i, (k * 590, y))
        y += im[p].height + 6
    for p, c in cibles:
        for lang, (i, _) in zip(('en', 'fr'), faits[im[p].tobytes()]): d = os.path.join(IMG, 'a-valider', lang, p); os.makedirs(os.path.dirname(d), exist_ok=True); i.save(d)
    print(set(MOTS) - {c for _, c in cibles}, len(cibles), 'textures,', len(un), 'different'); pl.convert('RGB').save(IMG + '/a-valider/planche_titres.png')
