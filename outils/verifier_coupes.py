"""Looks for lettering cut off in the drafts (travail/images/a-valider): on the border of the texture, or on the border of a sprite cut-out read in the
structure file of the screen (.abd), wherever the Japanese picture leaves that border free.
  python outils/verifier_coupes.py [part of a texture name ...]      -> one line per doubt: language, file, cut-out, side, pixels"""
import sys, os, glob, functools, struct
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import images, lettrage as L
arr = lambda p: L.arr(Image.open(p))
@functools.lru_cache(None)
def rects(ecran, l, h):
    """Cut-outs of the sprites only: each one is written 8, address of the next word, 0, 0, x, y, w, h."""
    f = images.fichiers_jp(('.abd',)).get(ecran + '.abd')
    if not f: return []
    d = images.lire(*f); R = set()
    for p in range(0, len(d) - 32, 4):
        n, q = struct.unpack_from('<2I', d, p)
        if n == 8 and q == p + 8:
            x, y, w, t = struct.unpack_from('<4f', d, q + 8)
            if w >= 8 and t >= 8 and x >= 0 and y >= 0 and x + w <= l and y + t <= h and all(v == int(v) for v in (x, y, w, t)): R.add((int(x), int(y), int(w), int(t)))
    return R
def force(a): return a[..., :3].max(-1) * a[..., 3] / 255
def cotes(a, x, y, w, h): z = a[y:y + h, x:x + w]; return {'haut': z[0], 'bas': z[-1], 'gauche': z[:, 0], 'droite': z[:, -1]}
def examiner(lang, chemin, seuil=70, mini=4):
    """(cut-out, side, pixels) for each border where our letters touch and the Japanese ones do not."""
    rel = chemin.replace('\\', '/').split('/a-valider/' + lang + '/')[1]; o, a = arr(L.IMG + '/jp/' + rel), arr(chemin)
    if o.shape != a.shape: return [((0, 0) + a.shape[1::-1], 'taille', 0)]
    dif = np.abs(a - o).max(-1) > 40; H, W = dif.shape; fo, fa = force(o), force(a); R = []; ecran = 'JP/' + rel.split('/')[0][3:-4]
    for r in {(0, 0, W, H), *[x for x in rects(ecran, W, H) if x[2] >= 40 and x[3] >= 16]}:
        co, ca, cd = cotes(fo, *r), cotes(fa, *r), cotes(dif, *r); libres = {c: (v > seuil).sum() <= 2 for c, v in co.items()}
        if r != (0, 0, W, H) and sum(libres.values()) < 4: continue      # not a cut-out of this texture: the Japanese letters cross it too
        for c in co:
            n = int(((ca[c] > seuil) & cd[c]).sum())
            if libres[c] and n >= mini: R.append((r, c, n))
    return R
if __name__ == '__main__':
    n = 0
    for lang in ('en', 'fr'):
        vus = set()
        for p in sorted(glob.glob(L.IMG + '/a-valider/' + lang + '/*/*.png')):
            t = os.path.basename(p)[:-4]
            if sys.argv[1:] and not any(s in t for s in sys.argv[1:]): continue
            e = examiner(lang, p); k = (t, str(e))
            if e and k not in vus: vus.add(k); n += 1; print(lang, t, os.path.basename(os.path.dirname(p)), *['%s %s %d' % x for x in e[:6]], sep=' | ')
    print(n, 'doubts')
