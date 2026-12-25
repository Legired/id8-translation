"""Fabrique les donnees de l'installateur : seulement des DIFFERENCES entre le jeu d'origine et le jeu traduit.
  python -X utf8 fabriquer.py id7 fr <dossier du jeu d'origine> <copie du jeu traduite> <poses.txt> <traduction.dat> [autre original]
Aucun .exe ni fichier complet du jeu n'est mis dans le resultat : pour chaque fichier, on note ce qu'il faut recopier
depuis le fichier du joueur, et les octets nouveaux. traduction.dat est un zip : manifeste.txt + un fichier de differences par entree.
Manifeste (colonnes separees par des tabulations) : genre, chemin, taille et sha1 d'origine, taille et sha1 traduits, entree du zip
  F  fichier du jeu modifie sur place          X  l'executable
  A  ecran range dans ACROBATA.xaf : ecrit dans l'archive ET en fichier separe     V  pareil, mais en fichier separe seulement
  Z  l'archive ACROBATA.xaf elle-meme, une fois terminee (controle)     W  comme V, mais l'original est dans ACROBATA_PATCH.xaf
  N  fichier a nous (sous-titres d'ID8) : ajoute a cote de l'executable ; le .ini du joueur n'est jamais ecrase
  I  fichier a nous fabrique chez le joueur a partir de SON jeu (police et portraits des sous-titres) : l'entree du zip dit ou lire, puis quoi copier
  P  dossier dont les fichiers d'un autre patch sont mis de cote
Un meme fichier F ou X peut avoir plusieurs lignes : une par version connue de l'original ([autre original] : dossier de ces versions).
Initial D 8 : tout est en fichiers separes, les archives ne sont pas modifiees."""
import sys, os, struct, hashlib, zipfile, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outils')); import xaf
sha = lambda b: hashlib.sha1(b).hexdigest()
def lire(p):
    with open(p, 'rb') as f: return f.read()
def plages(a, b, trou=16):
    """[(debut, fin)] des zones differentes de deux contenus de meme longueur ; deux zones proches n'en font qu'une."""
    k = np.flatnonzero(np.frombuffer(a, 'u1') != np.frombuffer(b, 'u1'))
    if not len(k): return []
    c = np.flatnonzero(np.diff(k) > trou)
    return list(zip(k[np.r_[0, c + 1]].tolist(), (k[np.r_[c, len(k) - 1]] + 1).tolist()))
def copie(o, n): return struct.pack('<BII', 0, o, n)
def neuf(b): return struct.pack('<BI', 1, len(b)) + b if b else b''
def delta(a, b, N=12):
    r = bytearray()
    if len(a) == len(b):
        p = 0
        for d, f in plages(a, b):
            if d > p: r += copie(p, d - p)
            r += neuf(b[d:f]); p = f
        if p < len(b): r += copie(p, len(b) - p)
        return bytes(r)
    if len(a) > 5000000: raise SystemExit('gros fichier de taille differente')
    ou = {}
    for k in range(len(a) - N, -1, -1): ou[a[k:k + N]] = k
    p = q = 0; suite = 0                      # suite : endroit de l'original ou l'on s'attend a continuer
    while p < len(b):
        o = suite if b[p:p + N] == a[suite:suite + N] and len(b) - p >= N else ou.get(b[p:p + N], -1)
        if o < 0: p += 1; suite += 1; continue
        n = N
        while p + n < len(b) and o + n < len(a) and b[p + n] == a[o + n]: n += 1
        r += neuf(b[q:p]) + copie(o, n); p += n; q = p; suite = o + n
    return bytes(r + neuf(b[q:]))
def appliquer(a, d):
    r = bytearray(); p = 0
    while p < len(d):
        if d[p]: n, = struct.unpack_from('<I', d, p + 1); r += d[p + 5:p + 5 + n]; p += 5 + n
        else: o, n = struct.unpack_from('<II', d, p + 1); r += a[o:o + n]; p += 9
    return bytes(r)
def morceaux_exe(a, b):
    """Executable : par endroit modifie, position, longueur, crc32 des octets attendus chez le joueur, octets nouveaux ; puis la section ajoutee."""
    P = plages(a, b[:len(a)], 0); r = struct.pack('<III', len(a), len(b), len(P))
    for d, f in P: r += struct.pack('<III', d, f - d, zlib.crc32(a[d:f])) + b[d:f]
    return r + b[len(a):]
def alpha_dxt5(b, pos, l, h):
    """Transparence d'une texture DXT5 (pos : debut du DDS), un octet par point ; meme calcul dans moteur.cs."""
    d = np.frombuffer(b, 'u1', l * h, pos + 128).reshape(-1, 16).astype(np.uint64); a0, a1 = d[:, 0].astype(int), d[:, 1].astype(int); P = np.zeros((len(d), 8), int); P[:, 0] = a0; P[:, 1] = a1; P[:, 7] = 255; k = a0 > a1
    for i in range(1, 7): P[k, i + 1] = (((7 - i) * a0 + i * a1 + 3) // 7)[k]
    for i in range(1, 5): P[~k, i + 1] = (((5 - i) * a0 + i * a1 + 2) // 5)[~k]
    P[~k, 6] = 0; bits = sum(d[:, 2 + i] << np.uint64(8 * i) for i in range(6)); c = np.stack([P[np.arange(len(d)), ((bits >> np.uint64(3 * i)) & np.uint64(7)).astype(int)] for i in range(16)], 1)
    return c.reshape(h // 4, l // 4, 4, 4).swapaxes(1, 2).reshape(h, l).astype('u1').tobytes()
def recette(sources, d):
    """Entree d'un fichier I : longueur et liste des sources (une par ligne), puis les differences avec ces sources mises bout a bout."""
    t = '\n'.join(sources).encode('utf-8'); return struct.pack('<I', len(t)) + t + d
def police(orig, b):
    """id8sub.fnt : lettres de balloon.rfo (celles d'origine) recopiees point par point, seuls les accents sont neufs."""
    import tex; c = 'data/DEMO/balloon.rfo'; t = lire(os.path.join(orig, c)); T = tex.textures(t)[0]; a = alpha_dxt5(t, T['pos'], T['l'], T['h']); d = delta(a, b, 4)
    if appliquer(a, d) != b: raise SystemExit('difference mal calculee : id8sub.fnt')
    return recette(['alpha\t%s\t%d\t%d\t%d' % (c, T['pos'], T['l'], T['h'])], d)
def portraits(E, b):
    """id8sub.pic : table et noms a nous, chaque portrait est recopie depuis les archives du joueur. E : {chemin: (archive, entree)}."""
    n, q = struct.unpack_from('<2i', b, 4); fin = 12 + 20 * n + 80 * q; src = {}; d = neuf(b[:fin]); base = 0; p = fin
    for k in range(n):
        num, _, _, pos, t = struct.unpack_from('<5i', b, 12 + 20 * k); m = 'KDS_rivalportrait_%s_n_' % ('EX_%02d' % (num - 100) if num > 100 else '%02d' % num)
        c, = [x for x in E if x.endswith('.efo') and x.split('/')[-1].startswith(m)]; a = xaf.lire_fichier(*E[c]); o = a.find(b[pos:pos + t])
        if o < 0 or pos != p: raise SystemExit('portrait introuvable : ' + c)
        d += copie(base + o, t); src[c] = a; base += len(a); p += t
    if p != len(b) or len(src) != n or appliquer(b''.join(src.values()), d) != b: raise SystemExit('difference mal calculee : id8sub.pic')
    return recette(['archive\t' + c for c in src], d)
def faire(t):
    g, c, orig, trad, e = t; J = os.path.join
    if g == 'F': a, b = lire(J(orig, c)), lire(J(trad, c))
    else: a, b = xaf.lire_fichier(J(orig, 'data', 'ACROBATA_PATCH.xaf' if g == 'W' else 'ACROBATA.xaf'), e), lire(J(trad, 'data', 'ACROBATA', c))
    if g == 'F' and a == b: return None
    d = delta(a, b)
    if appliquer(a, d) != b: raise SystemExit('difference mal calculee : ' + c)
    return g, c, len(a), sha(a), len(b), sha(b), d
def main():
    jeu, langue, orig, trad, poses, sortie = sys.argv[1:7]; autre = sys.argv[7] if len(sys.argv) > 7 else None
    J = os.path.join; exes = {'id7': ['InitialD7_GLW_RE_SBYD.exe'], 'id6': ['id6_dump_.exe'], 'id8': ['InitialD8_GLW_RE_SBZZ_redumped_.exe', 'InitialD8_GLW_RE_SBZZ_dumped_.exe']}[jeu]; taches = []
    archive = J(orig, 'data', 'ACROBATA.xaf'); _, es = xaf.entrees(archive); cs = xaf.chemins(es); E = {cs[e['i']]: e for e in es if e['drap'] & 1}; patch = J(orig, 'data', 'ACROBATA_PATCH.xaf'); EP = {}
    if os.path.exists(patch): _, es = xaf.entrees(patch); cs = xaf.chemins(es); EP = {cs[e['i']]: e for e in es if e['drap'] & 1}
    P = [l for l in open(poses, encoding='utf-8').read().split() if not l.startswith('SPRITEBG/')]
    for c in P: taches.append(('W' if c in EP else 'V' if c.endswith('.abd') or jeu == 'id8' else 'A', c))
    poses_vrac = {('data/ACROBATA/' + c).lower() for c in P}
    for rac, _, fs in os.walk(J(trad, 'data')):
        for f in fs:
            c = os.path.relpath(J(rac, f), trad).replace('\\', '/')
            if c.lower() in poses_vrac or c == 'data/ACROBATA.xaf': continue
            s, t = os.stat(J(orig, c)) if os.path.exists(J(orig, c)) else None, os.stat(J(trad, c))
            if s is None: raise SystemExit('fichier inconnu dans la copie traduite : ' + c)
            if s.st_size != t.st_size or int(s.st_mtime) != int(t.st_mtime): taches.append(('F', c))
    base = [(g, c, orig, trad, (EP if g == 'W' else E).get(c)) for g, c in taches]
    if autre: base += [('F', c, autre, trad, None) for g, c in taches if g == 'F' and os.path.exists(J(autre, c)) and lire(J(autre, c)) != lire(J(orig, c))]
    lignes = []
    with zipfile.ZipFile(sortie + '.tmp', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z, ProcessPoolExecutor(8) as pool:
        def ajoute(g, c, n1, s1, n2, s2, d):
            nom = '%05d' % len(lignes); z.writestr(nom, d); lignes.append('\t'.join(map(str, (g, c, n1, s1, n2, s2, nom))))
        
        for exe in exes: a, b = lire(J(orig, exe)), lire(J(trad, exe)); ajoute('X', exe, len(a), sha(a), len(b), sha(b), morceaux_exe(a, b))
        if jeu == 'id8':
            for c in ('id8sub.dll', 'id8sub.txt', 'id8sub.ini'): b = lire(J(trad, c)); ajoute('N', c, 0, '-', len(b), sha(b), neuf(b))
            tout = {**{c: (archive, e) for c, e in E.items()}, **{c: (patch, e) for c, e in EP.items()}}
            for c, f in (('id8sub.fnt', lambda b: police(orig, b)), ('id8sub.pic', lambda b: portraits(tout, b))): b = lire(J(trad, c)); ajoute('I', c, 0, '-', len(b), sha(b), f(b))
            lignes.append('\t'.join(('P', 'data/ACROBATA', '0', '-', '0', '-', '-')))
        for r in pool.map(faire, base, chunksize=4):
            if r: ajoute(*r)
        if jeu != 'id8':
            x = J(trad, 'data', 'ACROBATA.xaf'); h = hashlib.sha1()
            with open(x, 'rb') as f:
                for m in iter(lambda: f.read(1 << 24), b''): h.update(m)
            lignes.append('\t'.join(('Z', 'data/ACROBATA.xaf', str(os.path.getsize(archive)), '-', str(os.path.getsize(x)), h.hexdigest(), '-')))
        z.writestr('manifeste.txt', '\n'.join(['jeu\t%s\t%s' % (jeu, langue)] + lignes) + '\n')
    os.replace(sortie + '.tmp', sortie); import collections
    print(jeu, langue, dict(collections.Counter(l[0] for l in lignes)), os.path.getsize(sortie) / 1e6, 'Mo')
if __name__ == '__main__': main()
