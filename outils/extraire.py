"""Extrait les textes japonais du jeu dans extraits/ (local, jamais publie) et cree les fichiers de
traduction manquants dans traductions/ (meme id, colonnes en et fr vides).
  python -I outils/extraire.py
Les fichiers de traduction existants ne sont jamais ecrases : seules les lignes nouvelles sont ajoutees."""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun, exe, mlg
R = commun.RACINE; J = commun.jeu(); cfg = commun.config()
TAILLE_LOT = 250
def ecrire_tsv(p, entete, lignes):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='') as o:
        w = csv.writer(o, delimiter='\t', lineterminator='\n'); w.writerow(entete); w.writerows(lignes)
def lire_tsv(p):
    if not os.path.exists(p): return []
    return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
def preparer_traduction(p, ids):
    deja = {l['id']: l for l in lire_tsv(p)}
    lignes = [[i, deja.get(i, {}).get('en', ''), deja.get(i, {}).get('fr', ''),
               deja.get(i, {}).get('statut', ''), deja.get(i, {}).get('note', '')] for i in ids]
    ecrire_tsv(p, ['id', 'en', 'fr', 'statut', 'note'], lignes)
# exe : lots de 250 textes, id = offset hexadecimal dans l'exe
# toujours lire l'exe d'origine : la sauvegarde de construire.py si elle existe (la copie du jeu peut etre deja traduite)
orig = os.path.join(R, 'travail', 'orig', cfg['exe'])
d = open(orig if os.path.exists(orig) else os.path.join(J, cfg['exe']), 'rb').read()
cs = [c for c in exe.chaines(d) if c['refs'] and exe.est_texte(c['texte'])]
for k in range(0, len(cs), TAILLE_LOT):
    lot = cs[k:k + TAILLE_LOT]; nom = 'exe_%03d.tsv' % (k // TAILLE_LOT)
    ecrire_tsv(os.path.join(R, 'extraits', 'exe', nom), ['id', 'octets', 'japonais'],
               [['%x' % c['off'], c['place'], c['texte']] for c in lot])
    preparer_traduction(os.path.join(R, 'traductions', 'exe', nom), ['%x' % c['off'] for c in lot])
print('exe :', len(cs), 'textes,', (len(cs) + TAILLE_LOT - 1) // TAILLE_LOT, 'lots')
# monologues : un fichier par personnage, id = fichier.mlg:numero
M = os.path.join(J, 'data', 'MONOLOGUE'); par_perso = {}
MO = os.path.join(R, 'travail', 'orig', 'data', 'MONOLOGUE')
for f in sorted(os.listdir(M)):
    perso = f.split('_')[0]
    for n, r in enumerate(mlg.lire(os.path.join(MO if os.path.exists(os.path.join(MO, f)) else M, f))):
        for suffixe, v, t in mlg.textes(r):                     # suffixe '.2' : seconde voix d'un echange (duo)
            par_perso.setdefault(perso, []).append(['%s:%d%s' % (f, n, suffixe), v, t])
for perso, lignes in par_perso.items():
    ecrire_tsv(os.path.join(R, 'extraits', 'monologues', perso + '.tsv'), ['id', 'voix', 'japonais'], lignes)
    preparer_traduction(os.path.join(R, 'traductions', 'monologues', perso + '.tsv'), [l[0] for l in lignes])
print('monologues :', sum(map(len, par_perso.values())), 'repliques,', len(par_perso), 'personnages')
