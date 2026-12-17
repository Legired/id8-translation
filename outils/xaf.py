"""Archives .xaf d'ID8 (Sega, 'xaf0' v2).
En-tete de 0x100 octets : 'xaf0', version, taille de secteur, nb_entrees, nb_dossiers, nb_fichiers ; u64 a 0x18 : secteurs au total ;
titre a 0x30, copyright a 0x70.
Entrees de 0xB0 octets a partir de 0x100 : nom (0x80, cp932), puis 12 u32 :
  [0] drapeaux (bit 0 : fichier, bit 8 : compresse 'YS'), [1] parent, [2] frere suivant, [3] premier enfant (-1 = aucun),
  [5] taille decompressee, [6] taille stockee, [8] secteur (x taille de secteur)."""
import struct, sys
def entrees(p):
    f = open(p, 'rb'); h = f.read(0x100)
    assert h[:4] == b'xaf0'
    ver, secteur, n, nd, nf = struct.unpack_from('<5I', h, 4); sd = struct.unpack_from('<Q', h, 0x18)[0]
    out = []
    for i in range(n):
        e = f.read(0xB0)
        nom = e[:0x80].split(b'\0')[0].decode('cp932', 'replace')
        c = struct.unpack_from('<12I', e, 0x80)
        out.append(dict(i=i, nom=nom, drap=c[0], parent=c[1], suivant=c[2], enfant=c[3], taille=c[5], stock=c[6], secteur=c[8]))
    return dict(version=ver, secteur=secteur, n=n, dossiers=nd, fichiers=nf, secteurs=sd), out
def chemins(es):
    def ch(e):
        k = []
        while e['i'] != 0:
            k.append(e['nom']); e = es[e['parent']]
        return '/'.join(reversed(k))
    return {e['i']: ch(e) for e in es}
if __name__ == '__main__':
    h, es = entrees(sys.argv[1]); cs = chemins(es)
    print(h)
    for e in es[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]:
        print(e['i'], cs[e['i']], hex(e['drap']), e['taille'], e['stock'], hex(e['secteur']), e['suivant'], e['enfant'])

def lzw(donnees, taille=None):
    """Decompression 'YS' : LZW, codes de 9 a 12 bits lus poids fort d'abord.
    Dictionnaire remis a zero quand il est plein (pas de code de remise a zero)."""
    sortie = bytearray(); acc = nb = 0; larg = 9; pos = 0
    dico = [bytes([k]) for k in range(256)]; prec = None
    while True:
        while nb < larg:
            if pos >= len(donnees):
                return bytes(sortie[:taille] if taille else sortie)
            acc = (acc << 8) | donnees[pos]; pos += 1; nb += 8
        nb -= larg; code = acc >> nb; acc &= (1 << nb) - 1
        s = dico[code] if code < len(dico) else prec + prec[:1]
        sortie += s
        if prec is not None:
            dico.append(prec + s[:1])
        prec = s
        if len(dico) == (1 << larg) - 1:
            if larg < 12: larg += 1
            else: dico = [bytes([k]) for k in range(256)]; larg = 9; prec = None

def lire_fichier(p, e):
    with open(p, 'rb') as f:
        f.seek(e['secteur'] * 0x800); brut = f.read(e['stock'])
    return lzw(brut[4:], e['taille']) if brut[:2] == b'YS' else brut

def remplacer(src, dst, remplacements):
    """Copie l'archive src vers dst en remplacant des fichiers {chemin: octets}.
    Les nouveaux contenus sont ajoutes non compresses en fin d'archive (alignes sur un secteur),
    l'entree pointe vers eux ; en-tete : u64 a 0x18 = secteurs au total, u64 a 0x20 = secteurs
    d'en-tete et d'index, u64 a 0x28 = secteurs de donnees."""
    import shutil
    h, es = entrees(src); cs = chemins(es)
    par_chemin = {cs[e['i']]: e for e in es if e['drap'] & 1}
    manquants = set(remplacements) - set(par_chemin)
    if manquants:
        raise KeyError('absents de l\'archive : %s' % sorted(manquants)[:5])
    if src != dst:
        shutil.copyfile(src, dst)
    sz = h['secteur']
    with open(dst, 'r+b') as o:
        tete = bytearray(o.read(0x100))
        o.seek(0, 2); assert o.tell() % sz == 0
        for chemin in sorted(remplacements):
            data = remplacements[chemin]; e = par_chemin[chemin]
            secteur = o.tell() // sz
            o.write(data + b'\0' * (-len(data) % sz))
            fin = o.tell()
            champs = 0x100 + e['i'] * 0xB0 + 0x80
            o.seek(champs); o.write(struct.pack('<I', 1))
            o.seek(champs + 0x14); o.write(struct.pack('<II', len(data), len(data)))
            o.seek(champs + 0x20); o.write(struct.pack('<I', secteur))
            o.seek(fin)
        total = o.tell() // sz
        idx = struct.unpack_from('<Q', tete, 0x20)[0]
        struct.pack_into('<QQ', tete, 0x18, total, idx)
        struct.pack_into('<Q', tete, 0x28, total - idx)
        o.seek(0); o.write(tete)
