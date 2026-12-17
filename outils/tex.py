"""Textures DDS incluses dans les .abr / .efo d'ID8 (flux YABX).
Chaque DDS est un bloc [u32 taille][octets DDS]. On les remplace sur place, a taille identique
(meme format, memes dimensions, memes mipmaps) : la structure autour ne change pas."""
import struct, re, sys, os
def taille_dds(d, i):
    h, w = struct.unpack_from('<II', d, i + 12)
    mips = max(1, struct.unpack_from('<I', d, i + 28)[0])
    cc = d[i + 84:i + 88]; bpp = struct.unpack_from('<I', d, i + 88)[0]
    t = 128
    for m in range(mips):
        hh, ww = max(1, h >> m), max(1, w >> m)
        if cc in (b'DXT1', b'DXT5'):
            t += ((ww + 3) // 4) * ((hh + 3) // 4) * (8 if cc == b'DXT1' else 16)
        else:
            t += ww * hh * bpp // 8
    return t
def textures(d):
    """Liste (position, taille, largeur, hauteur, format, nom)."""
    out = []; i = 0
    while (i := d.find(b'DDS |', i)) >= 0:
        bloc = struct.unpack_from('<I', d, i - 4)[0]
        h, w = struct.unpack_from('<II', d, i + 12)
        cc = d[i + 84:i + 88]
        fmt = cc.decode() if cc.strip(b'\0') else 'RGBA%d' % struct.unpack_from('<I', d, i + 88)[0]
        m = re.search(rb'([\x20-\x7e]{3,})\.dds', d[i + bloc:i + bloc + 0x200])
        nom = m.group(1).decode() + '.dds' if m else ''
        out.append(dict(pos=i, taille=bloc, calc=taille_dds(d, i), l=w, h=h, fmt=fmt, nom=nom))
        i += bloc
    return out
if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    for t in textures(d): print(t)
