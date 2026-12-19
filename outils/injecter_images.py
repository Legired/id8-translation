"""Reinjecte les images validees dans la copie du jeu, en fichiers en vrac (data/ACROBATA/<chemin> ou data/SPRITEBG), archives intactes.
  python -I outils/injecter_images.py --langue fr|en [--essai] [--retirer]
- source : travail/images/valide/<langue>/<png> ; index.tsv relie le png a son fichier (.abr/.efo) et a son rang de texture ;
- PNG -> DDS au meme format, memes dimensions, meme nombre de mipmaps (texconv), taille identique verifiee ;
- le fichier d'origine est lu dans les archives (.xaf), jamais dans le dossier en vrac.
--essai : prend les rendus de travail/images/a-valider (test en jeu avant validation) au lieu de valide.
--retirer : supprime les fichiers en vrac poses par ce script et remet ceux qu'ils remplacaient."""
import sys, os, csv, argparse, subprocess, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun, xaf, tex, images
R = commun.RACINE; J = commun.jeu(); IMG = os.path.join(R, 'travail', 'images'); POSES = os.path.join(IMG, 'poses.txt')
TEXCONV = os.path.join(os.path.dirname(R), 'texconv.exe')
FMT = {'DXT1': 'BC1_UNORM', 'DXT3': 'BC2_UNORM', 'DXT5': 'BC3_UNORM', 'RGBA': 'B8G8R8A8_UNORM'}
a = argparse.ArgumentParser(); a.add_argument('--langue', choices=['en', 'fr']); a.add_argument('--essai', action='store_true'); a.add_argument('--retirer', action='store_true'); args = a.parse_args()
SAUVE = os.path.join(IMG, 'sauvegarde_vrac')   # fichiers en vrac deja presents (patch d'un tiers) que nous remplacons
def retirer():
    if not os.path.exists(POSES): return
    for l in open(POSES, encoding='utf-8').read().split():
        p = images.vrac(l); s = os.path.join(SAUVE, l)
        if os.path.exists(p): os.remove(p)
        if os.path.exists(s): os.makedirs(os.path.dirname(p), exist_ok=True); shutil.move(s, p)   # on remet l'ancien
    os.remove(POSES); print('fichiers en vrac retires (anciens remis)')
def dds(png, t):
    mips = 1
    d = tempfile.mkdtemp()
    try:
        f = FMT.get(t['fmt'], 'B8G8R8A8_UNORM')
        r = subprocess.run([TEXCONV, '-nologo', '-y', '-f', f,
                            '-m', str(t.get('mips', 1)), '-dx9', '-o', d, png], capture_output=True, text=True)
        out = os.path.join(d, os.path.splitext(os.path.basename(png))[0] + '.dds')
        return open(out, 'rb').read()
    finally: shutil.rmtree(d, ignore_errors=True)
def mips_de(bloc):
    n = int.from_bytes(bloc[28:32], 'little'); return max(1, n)
if args.retirer: retirer(); sys.exit()
if not args.langue: a.error('--langue en ou fr')
index = {}      # un png peut servir a plusieurs textures du meme nom dans un fichier : on garde tous les rangs
for x in csv.DictReader(open(os.path.join(IMG, 'index.tsv'), encoding='utf-8'), delimiter='\t'): index.setdefault(x['png'], []).append(x)
src = os.path.join(IMG, 'a-valider' if args.essai else 'valide', args.langue)
par_fichier = {}
for racine, _, fs in os.walk(src):
    for f in fs:
        if not f.endswith('.png'): continue
        rel = os.path.relpath(os.path.join(racine, f), src).replace('\\', '/')
        if rel in index: par_fichier.setdefault(index[rel][0]['fichier'], []).append((sorted(int(x['rang']) for x in index[rel]), os.path.join(racine, f)))
jp = images.fichiers_jp(); poses = []
retirer()
for fichier, liste in sorted(par_fichier.items()):
    p, e = jp[fichier]; d = bytearray(images.lire(p, e)); ts = tex.textures(bytes(d))
    for rangs, png in liste:
        t = ts[rangs[0]]; ancien = bytes(d[t['pos']:t['pos'] + t['taille']])      # le png extrait est celui du premier rang
        neuf = dds(png, dict(t, mips=mips_de(ancien)))
        if len(neuf) != len(ancien): raise SystemExit('taille differente %s %s : %d au lieu de %d' % (fichier, t['nom'], len(neuf), len(ancien)))
        if neuf[76:108] == ancien[76:108]: neuf = ancien[:128] + neuf[128:]      # meme format de pixels : on garde l'en-tete DDS d'origine
        for r in rangs:
            t = ts[r]
            if bytes(d[t['pos']:t['pos'] + t['taille']]) != ancien: print('attention : %s rang %d (%s) a un autre contenu, laisse tel quel' % (fichier, r, t['nom'])); continue
            d[t['pos']:t['pos'] + t['taille']] = neuf
    if e is None:      # fichier sans archive : l'original est garde une fois pour toutes
        o = os.path.join(R, 'travail', 'orig', 'data', fichier)
        if not os.path.exists(o): os.makedirs(os.path.dirname(o), exist_ok=True); shutil.copy2(p, o)
    dest = images.vrac(fichier); os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest):
        s = os.path.join(SAUVE, fichier); os.makedirs(os.path.dirname(s), exist_ok=True); shutil.copy2(dest, s)
    open(dest, 'wb').write(d); poses.append(fichier)
open(POSES, 'w', encoding='utf-8').write('\n'.join(poses))
print(len(poses), 'fichiers poses en vrac (%s)' % args.langue)
