"""Subtitles of the race monologues (the game only plays the voice; the translated text is in the .mlg files put in by construire.py).
  python outils/soustitres.py dll      -> builds outils/soustitres/id8sub.dll from id8sub.c (llvm-mingw, i686; the built DLL is kept in git)
  python outils/soustitres.py poser [en|fr] -> writes id8sub.dll, id8sub.fnt, id8sub.txt (passenger lines, from traductions/voix/), id8sub.pic (names and portraits of the talk window) and (if missing) id8sub.ini beside the exe of the game copy (construire.py does it too)
  python outils/soustitres.py retirer  -> removes them
How it works: see the top of outils/soustitres/id8sub.c. patch_exe (called by construire.py) makes the exe load id8sub.dll before
anything else: a few bytes in a gap of the code (LoadLibraryA, then the normal start). Without the DLL the game starts as before.
id8sub.fnt = the printable ASCII letters of the game's bubble font (data/DEMO/balloon.rfo), cut out: game data, never in git."""
import sys, os, csv, struct, subprocess, shutil, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import commun, images, tex, bulles, donnees
R = commun.RACINE; J = commun.jeu(); ICI = os.path.join(R, 'outils', 'soustitres'); DLL = os.path.join(ICI, 'id8sub.dll')
BASE = 0x400000; ENTREE = 0x9883b5; TROU = 0xa76740; LOADLIBRARY = 0xf29180      # RVA of the start, RVA of a gap of int3 (192 bytes), VA of the import
def stub():
    nom = b'id8sub.dll\0'; s = TROU + BASE; t = s + 0x20
    c = b'\x68' + struct.pack('<I', t) + b'\xff\x15' + struct.pack('<I', LOADLIBRARY) + b'\xe9' + struct.pack('<i', (ENTREE + BASE) - (s + 16))
    return c + b'\xcc' * (0x20 - len(c)) + nom
def patch_exe(chemin):
    """Entry point -> the stub (file offset = RVA in this exe)."""
    with open(chemin, 'r+b') as f:
        d = f.read(0x400); pe = struct.unpack_from('<I', d, 0x3c)[0]; ep = pe + 0x28; e = struct.unpack_from('<I', d, ep)[0]; c = stub()
        f.seek(TROU); a = f.read(len(c))
        if e == TROU and a == c: return 'already there'
        if e != ENTREE or a != b'\xcc' * len(c): raise SystemExit('start of the exe not as expected: other version of the game?')
        f.seek(TROU); f.write(c); f.seek(ep); f.write(struct.pack('<I', TROU))
    return 'loads id8sub.dll'
def police():
    """Printable ASCII of the bubble font -> bytes of id8sub.fnt (see charger_police in id8sub.c)."""
    b = open(donnees.original(os.path.join(J, 'data', 'DEMO', 'balloon.rfo')), 'rb').read(); G = bulles.glyphes(b); T = tex.textures(b)
    f = os.path.join(R, 'travail', 'images', 'bulles', 'police_orig.png'); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): images.png(b[T[0]['pos']:T[0]['pos'] + T[0]['taille']], f)
    a = np.array(Image.open(f).convert('RGBA'))[..., 3]; W, m = 512, 2; x = y = m; hl = 0; out = []; cases = []
    for c in range(32, 127):
        if c not in G: continue
        _, av, pg, ox, oy, x1, y1, x2, y2 = G[c]
        if x1 < 0 or pg != 0: out.append((c, av, 0, 0, 0, 0, 0, 0)); continue
        w, h = x2 - x1, y2 - y1
        if x + w + m > W: x = m; y += hl + m; hl = 0
        cases.append((x, y, a[y1:y2, x1:x2])); out.append((c, av, ox, oy, x, y, w, h)); x += w + m; hl = max(hl, h)
    H = 1 << (y + hl + m - 1).bit_length(); z = np.zeros((H, W), np.uint8)
    for x, y, g in cases: z[y:y + g.shape[0], x:x + g.shape[1]] = g
    return struct.pack('<4i', 0x46384449, W, H, len(out)) + b''.join(struct.pack('<8h', *o) for o in out) + z.tobytes()
def voix(langue):
    """traductions/voix/*.tsv (id = voice name, ms = length of the voice) -> id8sub.txt: the passenger lines of the "make them faint" races, voice only in the game."""
    out = []
    for p in sorted(glob.glob(os.path.join(R, 'traductions', 'voix', '*.tsv'))):
        for l in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
            t = l[langue].strip()
            if l['statut'] not in ('fait', 'doute', 'relu') or not t: continue
            if not t.isascii(): raise SystemExit(l['id'] + ' : caractere non ASCII')
            out.append('%s\t%s\t%s\n' % (l['id'], l['ms'], t))
    return ''.join(out)
def portraits(langue):
    """traductions/portraits.tsv (voix = start of the voice names, portraits = numbers of KDS_rivalportrait, the usual one first,
    101 and up = KDS_rivalportrait_EX_01...) -> id8sub.pic: names and portraits of the talk window. The pictures come from the .xaf: game data, never in git."""
    F = images.fichiers_jp(('.efo',)); Q = []; P = {}
    for l in csv.DictReader(open(os.path.join(R, 'traductions', 'portraits.tsv'), encoding='utf-8'), delimiter='\t'):
        n = [int(x) for x in l['portraits'].split()]; v, t = l['voix'].encode('ascii'), l[langue].encode('ascii')
        if len(v) > 15 or len(t) > 31 or not 0 < len(n) < 9: raise SystemExit('portraits.tsv : ' + l['voix'])
        Q.append(struct.pack('<16s32s8i', v, t, *(n + [0] * (8 - len(n))))); P.update(dict.fromkeys(n))
    for n in P:
        m = 'KDS_rivalportrait_%s' % ('EX_%02d' % (n - 100) if n > 100 else '%02d' % n); c = [x for x in sorted(F) if os.path.basename(x).startswith(m + '_n_')]
        if len(c) != 1: raise SystemExit(m + ' : %d files' % len(c))
        d = images.lire(*F[c[0]]); t = max(tex.textures(d), key=lambda t: t['l'] * t['h'])
        if t['fmt'] not in ('DXT5', 'RGBA32'): raise SystemExit(m + ' : ' + t['fmt'])
        P[n] = (t['l'], t['h'], d[t['pos'] + 128:t['pos'] + 128 + (t['l'] * t['h'] * 4 if t['fmt'] == 'RGBA32' else ((t['l'] + 3) // 4) * ((t['h'] + 3) // 4) * 16)])
    pos = 12 + 20 * len(P) + 80 * len(Q); T = b''
    for n, (w, h, d) in P.items(): T += struct.pack('<5i', n, w, h, pos, len(d)); pos += len(d)
    return struct.pack('<3i', 0x50384449, len(P), len(Q)) + T + b''.join(Q) + b''.join(d for _, _, d in P.values())
def poser(langue='en'):
    if not os.path.exists(DLL): raise SystemExit('outils/soustitres/id8sub.dll missing: python outils/soustitres.py dll')
    shutil.copyfile(DLL, os.path.join(J, 'id8sub.dll')); open(os.path.join(J, 'id8sub.fnt'), 'wb').write(police())
    open(os.path.join(J, 'id8sub.txt'), 'w', encoding='ascii', newline='\n').write(voix(langue))
    open(os.path.join(J, 'id8sub.pic'), 'wb').write(portraits(langue))
    ini = os.path.join(J, 'id8sub.ini')      # settings (size, position, colours): never overwrite the player's own
    if not os.path.exists(ini): shutil.copyfile(os.path.join(ICI, 'id8sub.ini'), ini)
    return 'id8sub.dll + id8sub.fnt + id8sub.txt + id8sub.pic + id8sub.ini'
def retirer():
    for f in ('id8sub.dll', 'id8sub.fnt', 'id8sub.txt', 'id8sub.pic', 'id8sub.ini'):
        p = os.path.join(J, f)
        if os.path.exists(p): os.remove(p)
def dll():
    cc = shutil.which('i686-w64-mingw32-clang') or next(iter(glob.glob(os.path.expanduser('~/.local/share/retcomm/toolchains/*/latest/bin/i686-w64-mingw32-clang.exe'))), None)
    if not cc: raise SystemExit('no i686 mingw compiler found (llvm-mingw)')
    subprocess.run([cc, '-shared', '-O2', '-Wall', '-s', '-static', '-o', DLL, os.path.join(ICI, 'id8sub.c'), '-lopengl32', '-lgdi32'], check=True); print(DLL)
if __name__ == '__main__':
    q = sys.argv[1] if len(sys.argv) > 1 else ''
    if q == 'dll': dll()
    elif q == 'poser': print(poser(*sys.argv[2:3]))
    elif q == 'retirer': retirer()
    else: print(__doc__)
