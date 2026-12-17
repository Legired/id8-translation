"""Monologues .mlg d'ID8 (data/MONOLOGUE, 48 personnages x 15 situations).
En-tete : u32 taille du fichier, u32 n, n x u32 position de chaque replique.
Replique : u32 1, u32 ?, u32 0x10, u32 q (position du nom : 0x14 ou 0x20, avec des champs en plus),
  nom de la voix a q (0x40 octets, bourrage 0xCC), u32 ?, u32 a, u32 b, texte Shift-JIS termine par 0 (b - a octets), puis 0 de bourrage."""
import struct, sys, os, csv
def tete_len(r):
    return struct.unpack_from('<I', r, 12)[0] + 0x40 + 12
def lire(p):
    d = open(p, 'rb').read()
    taille, n = struct.unpack_from('<II', d, 0)
    assert taille == len(d)
    pos = list(struct.unpack_from('<%dI' % n, d, 8)) + [taille]
    rep = []
    for k in range(n):
        r = d[pos[k]:pos[k + 1]]
        T = tete_len(r)
        a, b = struct.unpack_from('<II', r, T - 8)
        t = r[T:T + b - a]
        assert t.endswith(b'\0'), (p, k)
        rep.append(dict(tete=r[:T], texte=t[:-1].decode('cp932'), fin=r[T + b - a:]))
    return rep
def ecrire(p, rep, codage='cp932'):
    n = len(rep); corps = []
    for r in rep:
        t = r['texte'].encode(codage) + b'\0'
        tete = bytearray(r['tete']); T = len(tete)
        a = struct.unpack_from('<I', tete, T - 8)[0]
        struct.pack_into('<I', tete, T - 4, a + len(t))
        corps.append(bytes(tete) + t + r['fin'])
    pos = 8 + 4 * n; offs = []
    for c in corps:
        offs.append(pos); pos += len(c)
    out = struct.pack('<II', pos, n) + struct.pack('<%dI' % n, *offs) + b''.join(corps)
    open(p, 'wb').write(out)
def voix(r):
    q = struct.unpack_from('<I', r['tete'], 12)[0]
    return r['tete'][q:q + 0x40].split(b'\0')[0].decode('ascii')
if __name__ == '__main__':
    # extraction : mlg.py <dossier MONOLOGUE> <sortie.tsv>
    with open(sys.argv[2], 'w', encoding='utf-8', newline='') as o:
        w = csv.writer(o, delimiter='\t'); w.writerow(['fichier', 'n', 'voix', 'japonais'])
        for f in sorted(os.listdir(sys.argv[1])):
            for k, r in enumerate(lire(os.path.join(sys.argv[1], f))):
                w.writerow([f, k, voix(r), r['texte']])
