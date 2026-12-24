"""Car selection and header: gearbox buttons (GARnewc040_transmission), the 38 driver cards (GARnewc010_bg_chara), gears, notes, scrap label
(GARnewc010 / GARmain010), table of the passes (HDEprov010_base), invitations of the header (HDEpair010, HDEpair020).
Plain gradients are filled row by row. Driver cards: there is no card without its name in the game, so only the pixels of the small
letters are closed from the clothes around them (cv2), and the new name covers the same place.
  python outils/famille_voiture.py     -> travail/images/a-valider/{en,fr}/... + planche_voiture.png"""
import numpy as np, cv2
from PIL import Image
import famille_accueil as ac, famille_modes as fm, pinceau
arr, couche, grossir, sur, img = ac.arr, ac.couche, ac.grossir, ac.sur, fm.img
def vers(m, taille, x, y): return sur(taille, m, round(x - m.width / 2), y - m.height)
# ---- AT / MT: the line under the big letters
def boite(im, mot):
    a = arr(im); fm.remplir(a, (63, 190, 195, 215), 2); fm.remplir(a, (323, 190, 455, 215), 2); fm.remplir(a, (552, 93, 617, 106), 1); e = img(a); m = ac.cadrer(ac.rodin(mot, 16, 0.2), 124)
    for x, c in ((129, 'cuivre'), (389, 'cyan')):
        q = vers(m, e.size, x, 210); e.alpha_composite(couche(ac.ombre(grossir(q, 1), 1, 1, 0.9).getchannel('A'), fm.COULEURS[c][1][3][1])); e.alpha_composite(ac.vertical(q, fm.COULEURS[c][0], 194, 210))
    e.alpha_composite(couche(vers(m.resize((m.width // 2, m.height // 2), Image.LANCZOS), e.size, 584, 105), (0, 0, 0))); return e
# ---- driver cards
NOMS = [('Takumi Fujiwara',), ('Keisuke Takahashi',), ('Ryosuke Takahashi',), ('Itsuki Takeuchi',), ('Koichiro Iketani',), ('Kenji',), ('Takeshi Nakazato',), ('Shingo Shoji',), ('Mako & Sayuki',), ('Kenta Nakamura',), ('Kyoichi Sudo',), ('Seiji Iwaki',), ('Wataru Akiyama',),
        ('Kai Kogashiwa',), ('Kai Kogashiwa',), ('Daiki Ninomiya',), ('Smiley Sakai',), ('The Tokyo Duo', 'Le duo de Tokyo'), ('Kyoko Iwase',), ('Toshiya Joshima',), ('Kozo Hoshino',), ('Bunta Fujiwara',), ('Tomoyuki Tachi',), ('Kobayakawa',), ('Satoshi Omiya',), ('Hideo Minagawa',),
        ('Ryuji Ikeda',), ('Hiroya Okuyama',), ('Go Hojo',), ('Rin Hojo',), ('Shinji Inui',), ('Toru Suetsugu',), ('Nobuhiko Akiyama',), ('Sakamoto',), ('Miki',), ('Junro Kawai',), ('Lan Evo V Guy', 'Pilote Evo V'), ('Lan Evo VI Guy', 'Pilote Evo VI')]
def carte(im, mots):
    a = np.array(im); z = a[158:198, 24:157].astype(int); v, mn = z[..., :3].max(2), z[..., :3].min(2); yy = np.arange(40)[:, None]
    m = ((mn > 120) & (yy < 22)) | ((z[..., 2] > 95) & (z[..., 0] > 95) & (z[..., 1] < z[..., [0, 2]].min(2) - 18) & (yy >= 19)); n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 2]).astype(np.uint8)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)); m[:2] = 0; m[-2:] = 0; a[158:198, 24:157, :3] = cv2.inpaint(a[158:198, 24:157, :3].copy(), m, 3, cv2.INPAINT_TELEA); e = Image.fromarray(a); nom, voiture = mots
    for mot, h, y, c in ((nom, 13, 177, (255, 255, 255)), (voiture, 9, 192, (206, 146, 206))): q = ac.rodin(mot, h, 0.2); d = q.height - ac.rodin('H', h, 0.2).height if any(k in mot for k in 'gjpqy') else 0; q = vers(ac.cadrer(q, 126), e.size, 90, y + d); e.alpha_composite(ac.ombre(q, 1, 1, 0.85, 1, 1)); e.alpha_composite(couche(q, c))
    return e
# ---- small labels
def blanc(e, mot, b, h):
    e.paste((0, 0, 0, 0), b); m = ac.cadrer(ac.rodin(mot, h, 0.2), b[2] - b[0] - 2, 0.55); e.alpha_composite(couche(vers(m, e.size, (b[0] + b[2]) / 2, b[3] - 3), (255, 255, 255)))
def donnees(im, mots): e = im.copy(); blanc(e, mots[0], (49, 201, 95, 219), 12); blanc(e, mots[1], (49, 221, 95, 238), 12); return e
def garage(im, mots):
    e = im.copy(); blanc(e, mots[0], (54, 544, 98, 563), 12); blanc(e, mots[1], (54, 570, 98, 589), 12); blanc(e, mots[2], (54, 622, 112, 641), 13); a = arr(e); b = (172, 619, 328, 643); fm.remplir(a, b, 2); e = img(a)
    e.alpha_composite(couche(vers(ac.cadrer(ac.rodin(mots[3], 17, 0.2), 146), e.size, 250, 639), (0, 0, 0))); return e
def lignes(im, mots, b, h, pas, coul):
    """Small sentences on a dark panel, at the left of the Japanese boxes."""
    a = arr(im); [fm.remplir(a, x, 2) for x in b]; e = img(a)
    for mot, x in zip(mots, b): m = ac.rodin(mot, h, 0.2); d = m.height - ac.rodin('H', h, 0.2).height if any(k in mot for k in 'gjpqy') else 0; m = ac.cadrer(m, pas); m = sur(e.size, m, x[0] + 2, x[3] - 3 - m.height + d); e.alpha_composite(ac.ombre(m, 1, 1, 0.8, 1, 1)); e.alpha_composite(couche(m, coul))
    return e
# ---- table of the passes: the columns are 30 px wide, the names are turned
COLS = ['Usui', 'Myogi', 'Akagi', 'Akina', 'Irohazaka', 'Hakone', 'Tsukuba', 'Sadamine', 'Tsuchisaka', 'Momiji Line', 'Happogahara', 'Nanamagari', 'Nagao', 'Tsubaki Line']
def cols(im, mots):
    a = arr(im)
    for k in range(16): fm.remplir(a, (46 + 30 * k, 24, 70 + 30 * k, 88), 1)
    fm.remplir(a, (22, 26, 40, 106), 1); e = img(a)
    for k, mot in enumerate([mots[2]] + COLS + [mots[0]]):
        m = ac.rodin(mot, 12, 0); d = m.height - ac.rodin('H', 12, 0).height if any(c in mot for c in 'gjpqy(') else 0; m = ac.cadrer(m, 62, 0.5).rotate(-90, expand=True); m = sur(e.size, m, 58 + 30 * k - 5 - d, 26); e.alpha_composite(ac.ombre(m, 1, 1.5, 0.9, 1, 1)); e.alpha_composite(couche(m, (196, 212, 220)))
    m = ac.cadrer(ac.rodin(mots[1], 12, 0), 76).rotate(-90, expand=True); e.alpha_composite(couche(sur(e.size, m, 25, 66 - m.height // 2), (20, 20, 20))); return e
ICONES = [(50, 6, 244, 24), (50, 36, 244, 54)] + [(7, 150 + 22 * k, 134, 164 + 22 * k) for k in range(5)]
def icones(im, mots):
    a = arr(im)
    for k, (b, mot) in enumerate(zip(ICONES, mots)): c = fm.vif(a[b[1]:b[3], b[0]:b[2]]); fm.remplir(a, b, 2); fm.ecrire(a, (b[0] + 6, b[1] + 1, b[2] - 6, b[3] - (3 if k < 2 else 1)), mot, c, 13 if k < 2 else 10, ita=0 if k > 1 else 0.1)
    return img(a)
# ---- black bursts of the header, brush letters in one colour
BULLES = [((33, 452, 158, 484), (62, 486, 182, 514)), ((35, 572, 165, 602), (62, 605, 185, 633))]
def bulles(im, mots):
    e = im.copy()
    for bs, ms in zip(BULLES, mots):
        a = arr(e); z = a[bs[0][1] - 4:bs[1][3] + 4, 28:188]; c = fm.vif(z[z[..., :3].max(2) > 150]); z[(z[..., 3] > 250) & (z[..., :3].max(2) > 0), :3] = 0; e = img(a)
        for b, mot in zip(bs, ms): m = ac.cadrer(pinceau.mot(mot, 25, gras=1.4), b[2] - b[0]); x = b[0] if b is bs[0] else b[2] - m.width; e.alpha_composite(couche(sur(e.size, m, x, b[3] - m.height), c))
    return e
V = ('Car', 'Voiture')
R = {'GARnewc040_transmission_01_n_D8': (boite, 'AUTOMATIC', 'AUTOMATIQUE'), 'GARnewc040_transmission_02_n_D8': (boite, 'MANUAL', 'MANUELLE'),
     'GARnewc010_bg_data_n_D8': (donnees, ('5MT', '6MT'), ('BV5', 'BV6')), 'GARmain010_panel_n_D8': (garage, ('5MT', '6MT', 'FULL', 'CAR TO SCRAP'), ('BV5', 'BV6', 'PLEIN', 'À LA CASSE')),
     'GARnewc010_bg_note_n_D8': (lambda i, m: lignes(i, m, ((18, 14, 163, 30), (18, 30, 163, 46)), 9, 138, (214, 240, 250)), ("Aero parts can't be", 'fitted to this car.'), ('Pas de pièces aéro', 'sur cette voiture.')),
     'GARnewc010_bg_location_n_D8': (lambda i, m: lignes(i, m, ((60, 32, 200, 60),), 17, 134, (160, 178, 188)), ('Location:',), ('Lieu :',)),
     'HDEprov010_base_n_D8': (cols, ('Akina(snow)', 'MASTERY', 'Lake Akina'), ('Akina(neige)', 'MAÎTRISE', 'Lac Akina')),
     'HDEpair010_n_D8': (bulles, (('TEAM', 'UP!'), ('STORE', 'BATTLE!')), (('JOUEZ', 'EN DUO!'), ('DUEL', 'EN SALLE!'))),
     'HDEpair020_n_D7': (icones, ('Store battle invitation!', 'Tag invitation!', 'Store: waiting', 'Tag: waiting', 'Tag battle: waiting', 'Nat. battle: waiting', 'Event: waiting'), ('Invitation : duel en salle', 'Invitation : duo', 'Salle : attente', 'Duo : attente', 'Duel en duo : attente', 'National : attente', 'Event : attente'))}
R.update({'GARnewc010_bg_chara_%02d_n_D8' % (k + 1): (carte, (n[0], V[0]), (n[-1], V[1])) for k, n in enumerate(NOMS)})
if __name__ == '__main__': ac.produire(R, 'voiture')
