"""Monologues .mlg d'ID8 (data/MONOLOGUE, 48 personnages x 15 situations).
En-tete : u32 taille du fichier, u32 n, n x u32 position de chaque replique.
Replique : u32 m (nombre de blocs voix + texte : 1, ou 2 pour un echange entre deux voix, surtout en duo),
  u32 ?, u32 0x0C + 4 m, m x u32 position de chaque bloc, champs en plus (effets ? laisses tels quels).
Bloc : nom de la voix (0x40 octets, bourrage 0xCC), u32 ?, u32 a, u32 b (depuis le debut du bloc),
  texte Shift-JIS termine par 0 (b - a octets), puis un 0 de bourrage.
lire() rend pour chaque replique tete / texte / fin (premier bloc) et suite = les blocs suivants (tete / texte / fin) ;
ecrire() recalcule b de chaque bloc et la position des blocs suivants."""
import struct, sys, os, csv
def tete_len(r):
    return struct.unpack_from('<I', r, 12)[0] + 0x40 + 12
def bloc(r, o, fin):
    """(tete du bloc, texte, fin) du bloc a la position o ; fin = position ou s'arrete ce qui suit le texte."""
    a, b = struct.unpack_from('<II', r, o + 0x44)
    t = r[o + a:o + b]
    assert t.endswith(b'\0')
    return r[o:o + a], t[:-1].decode('cp932'), r[o + b:fin]
def lire(p):
    d = open(p, 'rb').read()
    taille, n = struct.unpack_from('<II', d, 0)
    assert taille == len(d)
    pos = list(struct.unpack_from('<%dI' % n, d, 8)) + [taille]
    rep = []
    for k in range(n):
        r = d[pos[k]:pos[k + 1]]
        m = struct.unpack_from('<I', r, 0)[0]
        o = list(struct.unpack_from('<%dI' % m, r, 12)) + [len(r)]
        T = tete_len(r)
        assert T == o[0] + 0x4C, (p, k)
        t0, x0, f0 = bloc(r, o[0], o[1])
        suite = [dict(zip(('tete', 'texte', 'fin'), bloc(r, o[i], o[i + 1]))) for i in range(1, m)]
        rep.append(dict(tete=r[:o[0]] + t0, texte=x0, fin=f0, suite=suite))
    return rep
def ecrire(p, rep, codage='cp932'):
    n = len(rep); corps = []
    for r in rep:
        blocs = [r] + r.get('suite', [])
        tete0 = bytearray(r['tete']); o0 = len(tete0) - 0x4C
        morceaux = []; pos = 0
        for i, b in enumerate(blocs):
            t = b['texte'].encode(codage) + b'\0'
            tete = tete0 if i == 0 else bytearray(b['tete'])
            if i: struct.pack_into('<I', tete0, 12 + 4 * i, pos)
            a =struct.unpack_from('<I', tete, len(tete) - 8)[0]
            struct.pack_into('<I', tete, len(tete) - 4, a + len(t))
            morceaux.append(tete); morceaux.append(t); morceaux.append(b['fin'])
            pos += len(tete) + len(t) + len(b['fin'])
        corps.append(b''.join(bytes(x) for x in morceaux))
    pos = 8 + 4 * n; offs = []
    for c in corps:
        offs.append(pos); pos += len(c)
    out = struct.pack('<II', pos, n) + struct.pack('<%dI' % n, *offs) + b''.join(corps)
    open(p, 'wb').write(out)
def voix(r):
    """Voix du premier bloc ; voix(r['suite'][0]) pour le bloc suivant."""
    t = r['tete']; return t[len(t) - 0x4C:len(t) - 0x0C].split(b'\0')[0].decode('ascii')
def textes(r):
    """[(suffixe d'id, voix, texte)] de tous les blocs : '' pour le premier, '.2' pour le second..."""
    return [('', voix(r), r['texte'])] + [('.%d' % (i + 2), voix(s), s['texte']) for i, s in enumerate(r.get('suite', []))]
if __name__ == '__main__':
    # extraction : mlg.py <dossier MONOLOGUE> <sortie.tsv>
    with open(sys.argv[2], 'w', encoding='utf-8', newline='') as o:
        w = csv.writer(o, delimiter='\t'); w.writerow(['fichier', 'n', 'voix', 'japonais'])
        for f in sorted(os.listdir(sys.argv[1])):
            for k, r in enumerate(lire(os.path.join(sys.argv[1], f))):
                for s, v, t in textes(r): w.writerow([f, '%d%s' % (k, s), v, t])
