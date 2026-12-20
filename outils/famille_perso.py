"""No license -> character: license advert (LICnewc020_advertising_license), continue ticket, BOY / GIRL buttons (LIC_panel_mychara),
help panel (LICnewc040_explanation), key bar of every menu (CMN_inst), points and coins (CMN_point).
Most texts lie on transparent backgrounds; how far a word may go comes from the cut-outs of the screen (decoupes.py).
  python outils/famille_perso.py     -> travail/images/a-valider/{en,fr}/... + planche_perso.png"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import famille_accueil as ac, famille_modes as fm
from famille_ouinon2 import KDS
arr, couche, grossir, sur, img = ac.arr, ac.couche, ac.grossir, ac.sur, fm.img
def efface(im, b): im.paste((0, 0, 0, 0), b)
# ---- license advert: gold with a dark halo, white halo at half size, white, black in the balloon
OR = [(0, (255, 246, 160)), (0.35, (255, 226, 128)), (0.55, (255, 190, 90)), (0.75, (250, 152, 58)), (1, (255, 186, 92))]
def dore(e, mot, b, centre=False, ita=0.2, h=None):
    """Gold line at the left (or in the middle) of the box."""
    h = h or b[3] - b[1]; m = ac.cadrer(ac.rodin(mot, h, ita), b[2] - b[0]); x = (b[0] + b[2] - m.width) // 2 if centre else b[0]; m = sur(e.size, m, x, b[3] - m.height)
    e.alpha_composite(couche(ac.ombre(m, 3, 3, 1.0).getchannel('A'), (0, 8, 18))); e.alpha_composite(ac.vertical(m, OR, b[1], b[3])); return m
def pub(im, mots):
    titre, l1, l2, l3, bulle = mots; e = im.copy(); [efface(e, b) for b in ((0, 0, 824, 90), (584, 90, 824, 180), (584, 180, 704, 225), (584, 230, 824, 255))]
    dore(e, titre, (88, 22, 772, 68), True); m = np.maximum(arr(dore(e, l1, (594, 105, 806, 124))), arr(dore(e, l2, (594, 133, 808, 164))))
    g = Image.fromarray(m.astype(np.uint8)).crop((584, 90, 824, 180)).resize((120, 45), Image.LANCZOS); t = Image.new('L', e.size); t.paste(g, (584, 180)); e.alpha_composite(couche(ac.ombre(t, 2, 1.5, 1.0).getchannel('A'), (255, 255, 255))); e.alpha_composite(couche(grossir(t, 1), (255, 255, 255)))
    m = ac.cadrer(ac.rodin(l3, 16, 0.2), 226); m = sur(e.size, m, 590, 251 - m.height); e.alpha_composite(ac.ombre(m, 1, 1.5, 0.9, 1, 1)); e.alpha_composite(couche(m, (255, 255, 255)))
    a = arr(e); z = a[400:630, 340:824]; n, lab, st, _ = cv2.connectedComponentsWithStats(((z[..., :3].max(2) < 252) | (z[..., 3] < 250)).astype(np.uint8)); z[(lab > 0) & (lab != 1 + st[1:, 4].argmax()), :3] = 255; e = img(a)      # balloon: everything white but the rim
    for k, l in enumerate(bulle): m = ac.cadrer(ac.rodin(l, 24, 0.2), 310); m = sur(e.size, m, 565 - m.width // 2, 502 + 34 * k - m.height + (max(0, m.height - 24) if any(c in l for c in 'gjpqy') else 0)); e.alpha_composite(couche(ac.ombre(m, 0, 1, 0.5, 1, 2).getchannel('A'), (120, 120, 120))); e.alpha_composite(couche(m, (0, 0, 0)))
    return e
def ticket(im, mot):
    a = arr(im); b = (26, 106, 106, 123); fm.remplir(a, b, 2); e = img(a); m = ac.cadrer(ac.rodin(mot, 11, 0.2), 78); m = sur(e.size, m, 27, 121 - m.height); e.alpha_composite(couche(m, (40, 128, 70))); return e
# ---- BOY / GIRL: sprites of 138 x 100, masks of 168 x 168 with the same word at half size
def perso(im, mots):
    e = im.copy()
    for k, (mot, x, cm) in enumerate(zip(mots, (0, 340), (682 + 87, 682 + 86))):
        x2 = x + (138 if k == 0 else 137); efface(e, (x, 340, x2 + 138, 440)); t = Image.new('RGBA', (138, 100)); b = (5, 11, 133, 93); m = ac.cadrer(ac.rodin(mot, 82 - 14, 0.1), 120, 0.48); m = sur(t.size, m, (138 - m.width) // 2, 86 - m.height)
        for c, px in (('cyan', x), ('cuivre', x2)): s = t.copy(); fm.metal(s, m, b, c, 7); e.alpha_composite(s, (px, 340))
        y = k * 170 + 1; q = Image.new('RGBA', (168, 168), (0, 0, 0, 255)); q.alpha_composite(KDS.crop((521, 1, 649, 129)).resize((168, 168), Image.LANCZOS)); z = (0, 112, 168, 167); e.paste(q.crop(z), (682, y + 112))
        g = Image.new('RGBA', (138, 100)); g.alpha_composite(couche(grossir(m, 9), (0, 0, 0))); g.alpha_composite(couche(grossir(m, 7), (255, 255, 255))); g.alpha_composite(couche(m, (0, 0, 0))); g = g.resize((69, 50), Image.LANCZOS); e.alpha_composite(g, (cm - 35, y + 112))
    return e
# ---- help panel: yellow word, white end of the sentence; at half size, white with a yellow halo
def aide(im, mots):
    a = arr(im); fm.remplir(a, (44, 262, 268, 310), 3); e = img(a); M = Image.new('L', im.size)
    for (j, w), y in zip(mots, (283, 307)):
        mj = ac.rodin(j, 17, 0.2); mw = ac.rodin(w, 14, 0.2); l = mj.width + 8 + mw.width; f = min(1, 222 / l)
        if f < 0.7: raise SystemExit('too long: ' + w)
        mj, mw = (m.resize((int(m.width * f), m.height), Image.LANCZOS) for m in (mj, mw)); p = int(mj.width + 8 * f); base = y
        for m, x, c in ((mj, 47, (255, 208, 0)), (mw, 47 + p, (240, 240, 240))):
            d = sum(m.height - ac.rodin('H', h, 0.2).height for h in (17 if m is mj else 14,)); q = sur(e.size, m, x, base - m.height + (max(0, d) if any(k in (j if m is mj else w) for k in 'gjpqy,') else 0)); e.alpha_composite(ac.ombre(q, 1, 1.5, 1.0, 1, 1)); e.alpha_composite(couche(q, c)); M = Image.fromarray(np.maximum(np.array(M), np.array(q)))
    efface(e, (16, 466, 140, 500)); g = M.crop((44, 262, 274, 312)).resize((115, 25), Image.LANCZOS); t = Image.new('L', e.size); t.paste(g, (21, 472)); e.alpha_composite(couche(ac.ombre(t, 1, 1.5, 1.0).getchannel('A'), (255, 226, 90))); e.alpha_composite(couche(t, (255, 255, 230))); return e
# ---- key bar: cells of 100 x 30
TOUCHES = [(x, y) for y in (210, 240, 270, 300) for x in (0, 100, 200, 300)]
# width of the Japanese word of each cell: the next button starts right after it
LARGEURS = {(0, 240): 74, (100, 240): 48, (200, 240): 63, (300, 240): 90, (0, 270): 91, (100, 270): 58, (0, 300): 45, (100, 300): 61}
def etroit(mot, h, large):
    """Condensed italic letters, cap height h: the bar leaves the width of two kanji."""
    k = 6; f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', 200); f.set_variation_by_axes([700, 75]); b = f.getbbox('H'); f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', round(200 * h * k / (b[3] - b[1]))); f.set_variation_by_axes([700, 75])
    g = Image.new('L', (round(f.getlength(mot)) + 12 * k, round(h * k * 1.6))); ImageDraw.Draw(g).text((4 * k, round(h * k * 1.45)), mot, 255, f, anchor='ls'); c = 0.2
    g = g.transform((g.width + round(c * g.height), g.height), Image.AFFINE, (1, c, -c * g.height, 0, 1, 0), Image.BICUBIC); g = g.crop(g.getbbox()); w, hh = g.width / k, round(g.height / k)
    return g.resize((round(min(w, large)), hh), Image.LANCZOS)
def touches(im, mots):
    e = im.copy(); efface(e, (0, 208, 400, 332))
    for (x, y), mot in zip(TOUCHES, mots):
        if not mot: continue
        m = etroit(mot, 17, LARGEURS.get((x, y), 43)); m = sur(e.size, m, x + 4, y + 23 - m.height); e.alpha_composite(ac.ombre(m, 1, 1.5, 0.75, 1, 2)); e.alpha_composite(ac.vertical(m, [(0, (196, 226, 233)), (0.5, (214, 235, 240)), (1, (232, 243, 246))], y + 7, y + 23))
    return e
def touches7(im, mots):
    """Older bar: cells side by side, white letters with a dark rim."""
    a = arr(im); e = im.copy(); coul = (255, 255, 255); efface(e, (0, 74, 270, 126))
    for mot, (x0, x1, y) in zip(mots, ((6, 45, 95), (56, 95, 95), (106, 145, 95), (156, 235, 95), (6, 88, 122), (98, 146, 122), (156, 255, 122))):
        m = ac.cadrer(ac.rodin(mot, 14, 0), x1 - x0, 0.5); m = sur(e.size, m, x0, y - m.height); e.alpha_composite(ac.ombre(m, 1, 1, 1.0)); e.alpha_composite(couche(m, coul))
    return e
def pieces(im, mot):
    """Counter of coins behind the number: orange, then the white halo version."""
    e = im.copy()
    for x, c in ((35, (255, 160, 40)), (99, None)):
        z = (x - 1, 136, x + 20, 162); efface(e, z); m = ac.cadrer(ac.rodin(mot, 12, 0.2), 17, 0.5); m = sur(e.size, m, x, 156 - m.height); e.alpha_composite(ac.ombre(m, 1, 1, 0.9, 1, 1) if c else couche(ac.ombre(m, 2, 1, 1.0).getchannel('A'), (255, 255, 255))); e.alpha_composite(couche(m, c or (255, 255, 255)))
    return e
R = {'LICnewc020_advertising_license_a_D8': (pub, ('MORE FUN WITH A LICENSE!', 'INITIAL D LICENSE', 'BONUS!', 'Free continue ticket!', ('Save the car', 'and character', 'you just used!')),
                                             ('PERMIS = PLUS DE FUN !', 'PERMIS INITIAL D', 'BONUS !', 'Un ticket continue offert !', ('Garde la voiture', 'et le perso de', 'cette partie !'))),
     'CMN_image_ticket_n_D8': (ticket, 'Valid until:', 'Expire le :'),
     'LIC_panel_mychara_a_D8': (perso, ('BOY', 'GIRL'), ('LUI', 'ELLE')),
     'LICnewc040_explanation_a_D8': (aide, (('ARROWS', 'to select,'), ('START', 'to confirm')), (('FLÈCHES', 'pour choisir,'), ('START', 'pour valider'))),
     'CMN_inst_n_D8': (touches, ('SELECT', 'OK', 'NEXT', 'BACK', 'CATEGORY', 'PARTS', 'VIEW', 'MODES', 'ON/OFF', 'MAKER', 'CAR', '', 'TEAM', 'STAGE'), ('CHOIX', 'OK', 'SUITE', 'RETOUR', 'CATÉGORIE', 'PIÈCES', 'VUE', 'MODES', 'ON/OFF', 'MARQUE', 'MODÈLE', '', 'ÉQUIPE', 'STAGE')),
     'CMN_inst_n_D7': (touches7, ('SELECT', 'OK', 'NEXT', 'VIEW', 'CATEGORY', 'PARTS', 'MODES'), ('CHOIX', 'OK', 'SUITE', 'VUE', 'CATÉGORIE', 'PIÈCES', 'MODES')),
     'CMN_point_n_D8': (pieces, 'pcs', 'pcs')}
if __name__ == '__main__': ac.produire(R, 'perso')
