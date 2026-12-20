"""Images d'interface d'ID8 : extraction des textures japonaises d'origine (archives .xaf, jamais le dossier en vrac).
  python -I outils/images.py extraire     -> travail/images/jp/<fichier>/<texture>.png + travail/images/index.tsv
ACROBATA_PATCH.xaf remplace ACROBATA.xaf pour un meme chemin.
data/SPRITEBG/*.efo (avertissements du demarrage...) n'existe qu'en vrac : chemin 'SPRITEBG/<fichier>', original garde dans travail/orig."""
import sys, os, csv, subprocess, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun, xaf, tex
from PIL import Image
R = commun.RACINE; J = commun.jeu()
TEXCONV = os.path.join(os.path.dirname(R), 'texconv.exe')
SORTIE = os.path.join(R, 'travail', 'images')
def fichiers_jp(ext=('.abr', '.efo')):
    """{chemin dans ACROBATA: (archive, entree)} ; PATCH prioritaire. ext=('.abd',) : la structure des ecrans."""
    out = {}
    for a in ('ACROBATA', 'ACROBATA_PATCH'):
        p = os.path.join(J, 'data', a + '.xaf'); h, es = xaf.entrees(p); cs = xaf.chemins(es)
        for e in es:
            if e['drap'] & 1 and cs[e['i']].lower().endswith(ext): out[cs[e['i']]] = (p, e)
    d = os.path.join(J, 'data', 'SPRITEBG')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.lower().endswith('.efo') and '.efo' in ext:
            o = os.path.join(R, 'travail', 'orig', 'data', 'SPRITEBG', f); out['SPRITEBG/' + f] = (o if os.path.exists(o) else os.path.join(d, f), None)
    return out
def lire(p, e):
    """Contenu d'origine d'une entree de fichiers_jp()."""
    return open(p, 'rb').read() if e is None else xaf.lire_fichier(p, e)
def vrac(chemin):
    """Emplacement du fichier en vrac lu par le jeu."""
    return os.path.join(J, 'data', *([] if chemin.startswith('SPRITEBG/') else ['ACROBATA']), chemin)
def png(dds, dest):
    """DDS -> PNG (RGBA non compresse directement, DXT via texconv)."""
    w, h = int.from_bytes(dds[16:20], 'little'), int.from_bytes(dds[12:16], 'little')
    if dds[84:88] == b'\0\0\0\0' and int.from_bytes(dds[88:92], 'little') == 32:
        Image.frombytes('RGBA', (w, h), dds[128:128 + w * h * 4], 'raw', 'BGRA').save(dest); return
    d = tempfile.mkdtemp()
    try:
        f = os.path.join(d, 't.dds'); open(f, 'wb').write(dds)
        subprocess.run([TEXCONV, '-nologo', '-y', '-ft', 'png', '-o', d, f], capture_output=True)
        if not os.path.exists(os.path.join(d, 't.png')):  # RGBA16 (B4G4R4A4) : texconv ne l'ecrit pas tel quel en PNG
            subprocess.run([TEXCONV, '-nologo', '-y', '-ft', 'png', '-f', 'R8G8B8A8_UNORM', '-o', d, f], capture_output=True)
        shutil.move(os.path.join(d, 't.png'), dest)
    finally: shutil.rmtree(d, ignore_errors=True)
def extraire():
    lignes = []
    for chemin, (p, e) in sorted(fichiers_jp().items()):
        d = lire(p, e); vus = {}
        for k, t in enumerate(tex.textures(d)):
            if t['l'] < 16 or t['h'] < 16: continue
            nom = (t['nom'][:-4] if t['nom'] else 'tex%02d' % k); bloc = d[t['pos']:t['pos'] + t['taille']]
            if vus.setdefault(nom, bloc) != bloc: nom += '__%d' % k      # meme nom mais autre image (AT / MT) : png a part
            rel = os.path.join(chemin.replace('/', '_'), nom + '.png')
            dest = os.path.join(SORTIE, 'jp', rel); os.makedirs(os.path.dirname(dest), exist_ok=True)
            if not os.path.exists(dest):
                try: png(d[t['pos']:t['pos'] + t['taille']], dest)
                except Exception as ex: print('echec', chemin, nom, ex); continue
            lignes.append([chemin, k, nom, t['l'], t['h'], t['fmt'], rel.replace('\\', '/')])
    with open(os.path.join(SORTIE, 'index.tsv'), 'w', encoding='utf-8', newline='') as o:
        w = csv.writer(o, delimiter='\t', lineterminator='\n'); w.writerow(['fichier', 'rang', 'texture', 'l', 'h', 'format', 'png']); w.writerows(lignes)
    print('textures extraites :', len(lignes))
if __name__ == '__main__':
    {'extraire': extraire}[sys.argv[1]]()
