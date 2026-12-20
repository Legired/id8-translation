"""Continue screen (CNT_panel_*), rebuilt without inpainting model: frame and metal letters of famille_modes.py, the photo filled from the button itself
(famille_boutons.py), captions on two lines. Texts: traductions/images/continuer.tsv (a title too long for its button is shortened in COURT).
  python outils/famille_continuer2.py [TEXTURE ...]     -> travail/images/a-valider/{en,fr}/... + planche_continuer.png"""
import csv, os, sys
import numpy as np, cv2
from PIL import Image
import lettrage as L, famille_modes as fm, famille_boutons as fb, famille_accueil as ac, commun
from famille_ouinon2 import KDS
T = 260; TITRE = (14, 60, 248, 128); LIGNES = ((146, 170), (179, 203)); LARGE = (184, 150)
COURT = {'MODE SELECT': 'MODES', 'CHOIX DU MODE': 'MODES', 'STAGE SELECT': 'STAGES', "CHOIX D'ÉTAPE": 'ÉTAPES', 'NEXT BATTLE': 'NEXT', 'DUEL SUIVANT': 'SUIVANT', 'EXPEDITION': 'AWAY', 'EXPÉDITION': 'AILLEURS'}
DEG = {'cyan': [(0, (255, 255, 255)), (0.55, (235, 247, 252)), (1, (150, 205, 225))], 'cuivre': [(0, (205, 130, 95)), (1, (135, 75, 52))]}
def couper(t):
    """The caption on two lines, the second one shorter: the octagon narrows there."""
    m = t.split(); return min(((' '.join(m[:i]), ' '.join(m[i:])) for i in range(1, len(m))), key=lambda c: max(len(c[0]) / LARGE[0], len(c[1]) / LARGE[1]))
def legende(t):
    g = Image.new('L', (T, T)); ls = [(L.masque(x, y1 - y0, 'rodin', 0.22, 1.2), y0) for x, (y0, y1) in zip(couper(t), LIGNES)]; r = min([1] + [l * L.SS / m.width for l, ((m, _), _) in zip(LARGE, ls)])
    for (m, acc), y0 in ls:
        q = m.resize((round(m.width * r / L.SS), round(m.height / L.SS)), Image.LANCZOS); g.paste(q, (131 - q.width // 2, round(y0 - acc / L.SS)))
    return g
def bouton(x):
    def f(im, k):
        lg = ('en', 'fr')[k]; tt = x[lg + '_titre']; e = im.copy(); ma = fb.zone(im); ma[:40] = False; ma = cv2.dilate(ma.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
        m = fb.mot(COURT.get(tt, tt), TITRE, 'rodin', 5); s = legende(x[lg + '_sous_titre'])
        for i, c in enumerate(('cuivre', 'cyan')):
            cell = im.crop((i * T, 0, i * T + T, T)); p = fb.lisse(cell, ma); d = fm.fond(cell, c, p, ma, (0, 0, 0, 230)); z = L.arr(d); z0 = fm.cadre('cuivre', T)[..., 3] < 20; g = ma & z0 & (z[..., 3] > 250); z[g] = p[g]; d = L.img(z)
            fm.metal(d, m, TITRE, c, 5); d.alpha_composite(ac.ombre(ac.grossir(s, 2), 1, 1, 0.9, 2, 1))
            for y0, y1 in LIGNES: b = Image.new('L', s.size); b.paste(s.crop((0, y0 - 5, T, y1 + 7)), (0, y0 - 5)); d.alpha_composite(ac.vertical(b, DEG[c], y0, y1))
            e.paste(d, (i * T, 0))
        p = Image.new('RGBA', (128, 128), (0, 0, 0, 255)); p.alpha_composite(KDS.crop((521, 1, 649, 129))); p = fm.masque(p, m, 5); p.alpha_composite(ac.couche(ac.grossir(s, 1).resize((128, 128), Image.LANCZOS), (255, 255, 255))); e.paste(p, (521, 1)); return e
    return f
R = {x['texture']: bouton(x) for x in csv.DictReader(open(os.path.join(commun.RACINE, 'traductions', 'images', 'continuer.tsv'), encoding='utf-8'), delimiter='\t')}
if __name__ == '__main__': L.produire(R, 'continuer', sys.argv[1:])
