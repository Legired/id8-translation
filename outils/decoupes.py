"""Cut-outs (x, y, w, h in pixels) that a screen takes from its textures, read in its structure file (.abd): shows how far a longer
word may go. A guess by pattern: four floats x y w h after one another, whole numbers, inside the texture.
  python -I outils/decoupes.py JP/CMN_inst_n_D8 400 400 [y0]"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import images
def decoupes(ecran, l, h, y0=0):
    d = images.lire(*images.fichiers_jp(('.abd',))[ecran + '.abd']); out = set()
    for o in range(0, len(d) - 15, 4):
        x, y, w, t = struct.unpack_from('<4f', d, o)
        if w >= 8 and t >= 8 and y >= y0 and 0 <= x and x + w <= l and y + t <= h and all(v == int(v) for v in (x, y, w, t)): out.add((int(y), int(x), int(w), int(t)))
    return [(x, y, w, t) for y, x, w, t in sorted(out)]
if __name__ == '__main__': print(*decoupes(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 0), sep='\n')
