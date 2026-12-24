"""Accents in the race subtitles (id8sub.dll, which shows the monologues).
id8sub.dll reads the monologue text byte by byte and drops any line with a byte >= 0x80 (so no Shift-JIS), but its font
id8sub.fnt may hold any code from 1 to 255. The accented letters are drawn into the font on the unused control codes
(0x01-0x1F without tab, line feed and carriage return), and construire.py writes those codes in the French monologues.
  python -I outils/sous_titres.py poser      -> writes id8sub.fnt with the accents into the game copy (original kept in travail/orig)
  python -I outils/sous_titres.py retirer    -> puts the original id8sub.fnt back
  python -I outils/sous_titres.py planche    -> sheet of the accented letters and a sample line (travail/images/a-valider/planche_sous_titres.png)
id8sub.fnt: "ID8F", u32 atlas width, u32 atlas height, u32 n; n x (i16 code, advance, x offset, top above the base line, x, y, w, h); 8-bit atlas.
The accents are made from the font's own ` ^ . , glyphs."""
import sys, os, struct, shutil, unicodedata, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import commun
R = commun.RACINE; J = commun.jeu(); FNT = os.path.join(J, 'id8sub.fnt'); ORIG = os.path.join(R, 'travail', 'orig', 'id8sub.fnt')
CODES = [c for c in range(1, 32) if c not in (9, 10, 13)]
LETTRES = 'éèàùêâîôûëïçÉÈÀÊÇÂÎÔÛ'
TABLE = dict(zip(LETTRES, CODES))
def coder(texte):
    """Monologue text for the subtitles: accented letters -> their codes, other non-ASCII letters without their accent."""
    out = []
    for c in texte:
        if c in TABLE: out.append(chr(TABLE[c]))
        elif c.isascii(): out.append(c)
        else:
            s = {'œ': 'oe', 'Œ': 'OE', '…': '...', '’': "'", '«': '"', '»': '"', '\u00a0': ' '}.get(c) or unicodedata.normalize('NFD', c).encode('ascii', 'ignore').decode()
            out.append(s)
    return ''.join(out)
def sans_accents(texte):
    """Same text without accents (game copy without our font)."""
    return ''.join(c if c.isascii() else ({'œ': 'oe', 'Œ': 'OE', '…': '...', '’': "'"}.get(c) or unicodedata.normalize('NFD', c).encode('ascii', 'ignore').decode()) for c in texte)
def lire(b):
    assert b[:4] == b'ID8F'; w, h, n = struct.unpack_from('<3I', b, 4)
    G = {}
    for i in range(n):
        e = struct.unpack_from('<8h', b, 16 + 16 * i); G[e[0]] = list(e[1:])
    return w, h, G, np.frombuffer(b, np.uint8, w * h, 16 + 16 * n).reshape(h, w).copy()
def ecrire(w, h, G, a):
    return b'ID8F' + struct.pack('<3I', w, h, len(G)) + b''.join(struct.pack('<8h', c, *G[c]) for c in sorted(G)) + a.tobytes()
def morceau(a, g):
    adv, ox, oy, x, y, w, h = g; return a[y:y + h, x:x + w].astype(np.float32)
def redim(m, w, h): return np.array(Image.fromarray(m.astype(np.uint8)).resize((w, h), Image.LANCZOS)).astype(np.float32)
def police():
    """(file content, glyphs, atlas) of the font with the accented letters."""
    w, h, G, a = lire(open(ORIG, 'rb').read())
    occupe = max(g[4] + g[6] for g in G.values()); px, py, haut = 2, occupe + 3, 0
    grave = morceau(a, G[ord('`')]); aigu = grave[:, ::-1]; circ = morceau(a, G[ord('^')]); point = morceau(a, G[ord('.')]); virgule = morceau(a, G[ord(',')])
    circ = redim(circ, max(7, round(circ.shape[1] * 0.7)), max(5, round(circ.shape[0] * 0.5)))
    for c in LETTRES:
        d = unicodedata.normalize('NFD', c); base, acc = d[0], d[1]
        adv, ox, oy, x, y, gw, gh = G[ord(base)]; m = morceau(a, G[ord(base)])
        if base == 'i':
            coupe = G[ord('i')][2] - G[ord('n')][2] if ord('n') in G else 5; m = m[coupe:]; oy -= coupe; gh = m.shape[0]
        if acc == '\u0327':                                     # cedilla, under the letter
            v = virgule; W = max(gw, v.shape[1]); H = gh + v.shape[0] - 2; z = np.zeros((H, W), np.float32)
            dx = (W - gw) // 2; z[:gh, dx:dx + gw] = m; vx = (W - v.shape[1]) // 2 + 1; z[H - v.shape[0]:, vx:vx + v.shape[1]] = np.maximum(z[H - v.shape[0]:, vx:vx + v.shape[1]], v)
            nouv = z; nox = ox - dx; noy = oy
        else:
            mark = {'\u0301': aigu, '\u0300': grave, '\u0302': circ}.get(acc)
            if acc == '\u0308':
                e = 2; mark = np.zeros((point.shape[0], point.shape[1] * 2 + e), np.float32); mark[:, :point.shape[1]] = point; mark[:, point.shape[1] + e:] = point
            ecart = 2; W = max(gw, mark.shape[1]); H = gh + mark.shape[0] + ecart; z = np.zeros((H, W), np.float32)
            dx = (W - gw) // 2; z[H - gh:, dx:dx + gw] = m
            mx = min(W - mark.shape[1], (W - mark.shape[1]) // 2 + (1 if base in 'iI' else 0)); z[:mark.shape[0], mx:mx + mark.shape[1]] = np.maximum(z[:mark.shape[0], mx:mx + mark.shape[1]], mark)
            nouv = z; nox = ox - dx; noy = oy + mark.shape[0] + ecart
        H, W = nouv.shape
        if px + W + 2 > w: px, py, haut = 2, py + haut + 3, 0
        assert py + H <= h, 'no room left in the atlas'
        a[py:py + H, px:px + W] = np.clip(nouv, 0, 255).astype(np.uint8)
        G[TABLE[c]] = [adv, nox, noy, px, py, W, H]; px += W + 3; haut = max(haut, H)
    return ecrire(w, h, G, a), G, a
def poser():
    if not os.path.exists(FNT) and not os.path.exists(ORIG): raise SystemExit('id8sub.fnt not found in the game copy: copy id8sub.dll, id8sub.fnt and id8sub.ini there first')
    if not os.path.exists(ORIG):
        os.makedirs(os.path.dirname(ORIG), exist_ok=True); shutil.copyfile(FNT, ORIG)
    b, G, a = police(); open(FNT, 'wb').write(b); print('id8sub.fnt:', len(LETTRES), 'accented letters')
def present():
    """True when the game copy has a subtitle font with our accents."""
    if not os.path.exists(FNT): return False
    w, h, G, a = lire(open(FNT, 'rb').read()); return all(TABLE[c] in G for c in LETTRES)
def planche():
    b, G, a = police(); texte = coder("À fond ! Ça, c'était génial... Où es-tu ? Être déjà là, à côté : être sûr, très tôt. Noël, maïs, çà et là, Écoute, Évite, Île, Âme, Ôte")
    lignes = [coder(LETTRES), texte[:60], texte[60:]]; S = 3; img = np.zeros((40 * len(lignes) + 20, 1100), np.float32)
    for k, l in enumerate(lignes):
        px, base = 10, 34 + 40 * k
        for ch in l:
            g = G.get(ord(ch))
            if not g: px += 8; continue
            adv, ox, oy, x, y, w, h = g; y0 = base - oy; x0 = px + ox
            if w and h and 0 <= y0 and x0 + w < img.shape[1]: img[y0:y0 + h, x0:x0 + w] = np.maximum(img[y0:y0 + h, x0:x0 + w], a[y:y + h, x:x + w])
            px += adv
    f = os.path.join(R, 'travail', 'images', 'a-valider', 'planche_sous_titres.png'); os.makedirs(os.path.dirname(f), exist_ok=True)
    Image.fromarray(img.astype(np.uint8)).resize((img.shape[1] * S // 2, img.shape[0] * S // 2), Image.LANCZOS).save(f); print(f)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('action', choices=['poser', 'retirer', 'planche']); x = p.parse_args()
    if x.action == 'poser': poser()
    elif x.action == 'planche':
        if not os.path.exists(ORIG): poser()
        planche()
    else:
        if os.path.exists(ORIG): shutil.copyfile(ORIG, FNT); print('original id8sub.fnt put back')
