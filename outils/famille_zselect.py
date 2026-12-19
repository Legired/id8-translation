"""Z_select family: CHALLENGE / NOT NOW buttons (RSLmain023_Z_select_yes / _no), built from the game's layers.
The shop YES/NO buttons (CNTmain020_T_panel_01 / _02) have the same artwork at the same place under other letters: every pixel
free of letters in one of the two is taken as is. Where both have letters, the layers of famille_ouinon2.py (empty frame and
background, D Coin, X) are used, matched to the colours around. No erasing.
  python outils/famille_zselect.py     -> travail/images/a-valider/{en,fr}/... + planche_zselect.png"""
import os, csv
import numpy as np, cv2
from PIL import Image
import style
from famille_ouinon2 import J, IMG, COIN, KDS, L, CROIX, _dist, bouton
JUMEAU = {'yes': 'Resource_CNT_CNTmain020_T_panel_01_a_D8.efo/CNTmain020_T_panel_01_a_D8.png',
          'no': 'JP_CNTmain020_T_a_D8.abr/CNTmain020_T_panel_02_a_D8.png'}
MOTS = {'yes': {'en': ['CHALLENGE'], 'fr': ['RELEVER', 'LE DÉFI']},
        'no': {'en': ['NOT', 'NOW'], 'fr': ['PAS', 'MAINTENANT']}}
FONDS = {'yes': ('piece_cuivre', 'piece_or'), 'no': ('cuivreX', 'cuivreX')}     # fallback layer; its colours are matched afterwards
NOIR = (12, 10, 12, 255)
# line 1: silver, coloured rim; line 2: dark/bright metal, light rim (colours read on the originals)
HAUT = {'cuivre': ([(0, (190, 150, 150)), (0.4, (235, 225, 222)), (0.6, (160, 145, 142)), (1, (215, 215, 205))], (120, 30, 35, 255)),
        'cyan': ([(0, (200, 225, 230)), (0.4, (250, 250, 248)), (0.6, (150, 165, 165)), (1, (225, 228, 215))], (20, 130, 165, 255))}
BAS = {'cuivre': ([(0, (25, 5, 8)), (0.35, (70, 25, 28)), (0.52, (185, 140, 145)), (0.6, (30, 5, 8)), (1, (10, 0, 2))], (205, 145, 115, 255)),
       'cyan': ([(0, (0, 75, 105)), (0.35, (25, 170, 205)), (0.5, (95, 230, 250)), (0.6, (0, 55, 80)), (1, (0, 110, 145))], (240, 250, 252, 255))}
def ligne(txt, style_l, l, h):
    """One line of text, at most l x h; the outlines are drawn at final size so that they keep the same width on every button."""
    arrets, lis = style_l; t = 120
    while t > 10:
        m = style.masque_txt(txt, style.police('rodin', t), 0.18)
        if m.width > l - 8: m = m.resize((max(l - 8, int(m.width * 0.76)), m.height), Image.LANCZOS)      # long words: condensed rather than tiny
        if m.width <= l - 8 and m.height <= h - 8: break
        t -= 1
    return style.calque(m, arrets, [(4, NOIR), (3, lis)], ombre=(2, 3, 2, 0.8))
def textes(b, mots, cadre):
    if len(mots) == 1: style.poser_centre(b, ligne(mots[0], BAS[cadre], 220, 70), 131, 166); return
    style.poser_centre(b, ligne(mots[0], HAUT[cadre], 182, 62), 131, 120)
    style.poser_centre(b, ligne(mots[1], BAS[cadre], 220 if len(mots[1]) > 8 else 192, 62), 131, 186)
def petit(mots, piece):
    """Small greyscale button (glow mask), opaque black background as in the original."""
    p = Image.new('RGBA', (128, 128), (0, 0, 0, 255))
    p.alpha_composite(KDS.crop((521, 1, 649, 129)))
    if piece:      # the coin goes over the frame layer, whose inside is opaque black
        c = COIN.crop((160, 10, 290, 170)).resize((65, 80), Image.LANCZOS); g = c.convert('L').point(lambda v: int(v * 0.6))
        p.paste(Image.merge('RGB', (g, g, g)), (32, 12), c.getchannel('A'))
    blanc = ([(0, (235, 235, 235)), (1, (235, 235, 235))], NOIR); noir = ([(0, (0, 0, 0)), (1, (0, 0, 0))], (255, 255, 255, 255))
    def mot(txt, st, l, h, cy): style.poser_centre(p, style.ajuster(ligne(txt, st, l * 2, h * 2), l, h), 64, cy)
    if len(mots) == 1: mot(mots[0], noir, 112, 36, 78)
    else: mot(mots[0], blanc, 92, 31, 59); mot(mots[1], noir, 112, 31, 93)
    return p
def lettres(o):
    """Letters of a sheet (rim and shadow included), read on its cyan button; the copper one has them at the same place."""
    h = cv2.cvtColor(np.array(o.crop((260, 0, 520, 260)).convert('RGB')), cv2.COLOR_RGB2HSV)
    m = ((h[..., 1] < 115) & (h[..., 2] > 115)).astype(np.uint8); m[:76] = 0
    yy, xx = np.mgrid[0:260, 0:260]; m[(np.abs(xx - 130) > 88) & (yy < 165)] = 0      # sides of the frame
    m[(yy > 222) & (np.abs(xx - 130) < 60) & (yy > 236)] = 0                            # bottom of the frame
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 60]).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, cs, -1, 1, -1)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    return np.maximum(m, np.roll(m, (4, 3), (0, 1))) > 0
def flou(v, s): return cv2.GaussianBlur(v, (0, 0), s)
def teinter(S, ref, w, zones):
    """Gives S the colours of ref (known where w > 0), zone by zone (inside / outside the X), from near to far."""
    out = np.zeros_like(S[..., :3]); tot = np.zeros(S.shape[:2], np.float32) + 1e-6
    for z in zones:
        wz = w * z; n = d = 0
        for sg, f in ((7, 1.0), (18, 0.05), (45, 0.002)):
            n = n + f * np.stack([flou(ref[..., c] * wz, sg) for c in range(3)], -1); d = d + f * np.stack([flou(S[..., c] * wz, sg) for c in range(3)], -1)
        out += S[..., :3] * np.clip((n + 1e-5) / (d + 1e-5), 0, 12) * z[..., None]; tot += z
    r = S.copy(); r[..., :3] = np.clip(out / tot[..., None], 0, 255); return r
def fond(o, j, mot, k):
    """Button k (0 copper, 1 cyan) without text, from the sheet o, its twin j and the fallback layers."""
    x = k * 260; A, B = (np.array(i.crop((x, 0, x + 260, 260))).astype(np.float32) for i in (o, j)); ma, mb = lettres(o), lettres(j)
    C = np.array(bouton(o.crop((x, 0, x + 262, 260)), ('cuivre', 'cyan')[k], FONDS[mot][k]).crop((0, 0, 260, 260))).astype(np.float32)
    dedans = np.zeros((260, 260), np.uint8); dedans[37:223, 37:223] = np.array(KDS.crop((7, 267, 193, 453)))[..., 3] > 0
    dedans = cv2.erode(dedans, np.ones((13, 13), np.uint8)) > 0; un = np.ones((260, 260), np.float32); zones = [un]
    if mot == 'no':      # the X has another colour in the twin
        base = np.zeros((260, 260, 4), np.uint8); base[37:223, 37:223] = np.array(KDS.crop((7, 267, 193, 453)))
        C[dedans] = base[dedans]; C[..., :3] = np.maximum(C[..., :3], 4)
        z = np.max([np.clip((13.5 - np.abs(_dist(x0, y0, vx, vy)[:, :260])) / 2, 0, 1) for (x0, y0), (vx, vy) in CROIX], 0); zones = [z, 1 - z]
    la, lb = ((~m & dedans).astype(np.float32) for m in (ma, mb))
    B2 = teinter(B, A, la * lb, zones)
    pa, pb = (np.clip(flou(cv2.erode(l, np.ones((5, 5), np.uint8)), 1.5), 0, 1)[..., None] for l in (la, lb))
    R = teinter(C, A * la[..., None] + B2 * (lb * (1 - la))[..., None], np.maximum(la, lb), zones)
    r = A * pa + (1 - pa) * (B2 * pb + R * (1 - pb))
    yy = np.mgrid[0:260, 0:260][0]; cadre = ~dedans; r[cadre] = np.where((yy < 74)[..., None], A, C)[cadre]      # frame: original on top, empty layer below
    return Image.fromarray(np.clip(r, 0, 255).astype(np.uint8))
def rendre(src, mot):
    o = Image.open(src).convert('RGBA'); j = L(JUMEAU[mot]); fonds = [fond(o, j, mot, k) for k in (0, 1)]
    out = {}
    for lang in ('en', 'fr'):
        e = Image.new('RGBA', o.size, (0, 0, 0, 0))
        for k, cadre in enumerate(('cuivre', 'cyan')):
            b = fonds[k].copy(); textes(b, MOTS[mot][lang], cadre); e.alpha_composite(b, (k * 260, 0))
        e.paste(petit(MOTS[mot][lang], mot == 'yes'), (521, 1)); out[lang] = e
    return out
if __name__ == '__main__':
    cibles = sorted({x['png'] for x in csv.DictReader(open(IMG + '/index.tsv', encoding='utf-8'), delimiter='\t')
                     if x['texture'].startswith(('RSLmain023_Z_select_yes', 'RSLmain023_Z_select_no'))})
    pl = Image.new('RGBA', (670 * 3, 270 * len(cibles)), (70, 70, 70, 255))
    for i, p in enumerate(cibles):
        r = rendre(J + p, 'yes' if '_yes_' in p.split('/')[-1] else 'no')
        for lang, im in r.items():
            d = os.path.join(IMG, 'a-valider', lang, p); os.makedirs(os.path.dirname(d), exist_ok=True); im.save(d)
        for j, im in enumerate((Image.open(J + p).convert('RGBA'), r['en'], r['fr'])): pl.alpha_composite(im, (j * 670, i * 270))
    pl.convert('RGB').save(IMG + '/a-valider/planche_zselect.png'); print(len(cibles), 'textures')
