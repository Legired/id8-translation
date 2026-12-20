"""YES / NO buttons of famille_ouinon2.py (not changed), with the word centred left and right in the frame and in the small mask.
  python outils/famille_ouinon3.py     -> travail/images/a-valider/{en,fr}/... + planche_ouinon3.png"""
import os, sys
import numpy as np
import lettrage as L, style, famille_ouinon2 as o2
def milieu(a): xs = np.where((a > 128).any(0))[0]; return (xs[0] + xs[-1] + 1) / 2
def poser(im, c, x, y):
    """style.poser_centre, but centred on the bright letters, not on the picture with its shadow."""
    a = L.arr(c); f = (a[..., :3].max(-1) > 100) & (a[..., 3] > 200); xs = np.where(f.sum(0) > 2)[0]; return POSER(im, c, x + c.width / 2 - (xs[0] + xs[-1] + 1) / 2, y)
POSER = style.poser_centre
CX = {k: milieu(L.arr(o2.CADRE[k])[..., 3]) for k in ('cuivre', 'cyan')}; PETIT = 5 + milieu(np.where(L.arr(o2.KDS.crop((521, 1, 649, 129)))[..., :3].max(-1) > 200, 255, 0))
o2.TEXTE = [(CX['cuivre'] - 98, 78, CX['cuivre'] + 98, 240), (CX['cyan'] - 98, 78, CX['cyan'] + 98, 240)]
def bouton(t, mot):
    vus = {}
    def f(im, k):
        if not vus:
            style.poser_centre = lambda p, c, x, y: poser(p, c, PETIT if x == 71 else x, y)
            try: vus.update(o2.rendre(o2.J + L.cibles(t)[0], mot))
            finally: style.poser_centre = POSER
        return vus[('en', 'fr')[k]]
    return f
R = {t: bouton(t, m) for t, m in (('CMN_select_panel_yes_n_D8', 'yes'), ('CMN_select_panel_no_n_D8', 'no'), ('CNTmain020_T_panel_01_a_D8', 'yes'), ('CNTmain020_T_panel_02_a_D8', 'no'))}
if __name__ == '__main__': print(CX, PETIT); L.produire(R, 'ouinon3', sys.argv[1:])
