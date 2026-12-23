"""Applique les traductions a la copie du jeu indiquee dans config.json (jamais a une borne).
  python -I outils/construire.py --langue fr     (ou en)
Les fichiers d'origine sont sauvegardes une fois pour toutes dans travail/orig/ et servent toujours
de source : on peut reconstruire autant de fois qu'on veut. --restaurer remet les originaux.
Pour l'instant : textes de l'exe, Shift-JIS puis UTF-16 (lignes avec statut fait, doute, relu ou brouillon ; --sans-brouillons : sans les brouillons)."""
import sys, os, csv, shutil, argparse, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun, exe, exe16, bulles, soustitres
R = commun.RACINE; J = commun.jeu(); cfg = commun.config()
ORIG = os.path.join(R, 'travail', 'orig')
def original(rel):
    s = os.path.join(ORIG, rel)
    if not os.path.exists(s):
        os.makedirs(os.path.dirname(s), exist_ok=True); shutil.copyfile(os.path.join(J, rel), s)
    return s
a = argparse.ArgumentParser(); a.add_argument('--langue', choices=['en', 'fr'], default='fr')
a.add_argument('--restaurer', action='store_true')
a.add_argument('--code-seulement', action='store_true', help='diagnostic : ne corriger que les references dans le code')
a.add_argument('--sans-deplacement', action='store_true', help='diagnostic : ne pas deplacer les textes trop longs')
a.add_argument('--monologues', choices=['fait', 'brouillon'], help='pose aussi les monologues : relus seulement (fait), ou avec les brouillons pour un essai')
a.add_argument('--sans-brouillons', action='store_true', help='seulement les textes relus par quelqu\'un'); args = a.parse_args()
STATUTS = ('fait', 'doute', 'relu') + (() if args.sans_brouillons else ('brouillon',))
if args.restaurer:
    for r, _, fs in os.walk(ORIG):
        for f in fs:
            rel = os.path.relpath(os.path.join(r, f), ORIG); shutil.copyfile(os.path.join(r, f), os.path.join(J, rel))
    soustitres.retirer(); print('originaux restaures'); sys.exit()
# exe
trad = {}
for p in sorted(glob.glob(os.path.join(R, 'traductions', 'exe', '*.tsv'))):
    for l in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
        if l['statut'] in STATUTS and l[args.langue]:
            trad[int(l['id'], 16)] = l[args.langue]
# un texte japonais identique recoit la meme traduction partout dans l'exe (sauf lignes « ignorer »)
src = original(cfg['exe'])
par_jp, ignores = {}, set()
for p in sorted(glob.glob(os.path.join(R, 'extraits', 'exe', '*.tsv'))):
    t = os.path.join(R, 'traductions', 'exe', os.path.basename(p))
    for e, l in zip(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'), csv.DictReader(open(t, encoding='utf-8'), delimiter='\t')):
        if l['statut'] == 'ignorer': ignores.add(int(e['id'], 16))
        elif l['statut'] in STATUTS and l[args.langue]: par_jp.setdefault(e['japonais'].strip(), l[args.langue])
avant = len(trad)
for p in sorted(glob.glob(os.path.join(R, 'extraits', 'exe', '*.tsv'))):
    for e in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
        o = int(e['id'], 16)
        if o not in trad and o not in ignores and e['japonais'].strip() in par_jp:
            trad[o] = par_jp[e['japonais'].strip()]
print('textes identiques ailleurs dans l\'exe :', len(trad) - avant)
def filtre_refs():
    """Refs dans les donnees : toutes, aucune (--code-seulement), ou seulement la liste de ID8_REFS (diagnostic), moins travail/refs_interdites.txt."""
    if args.code_seulement: return False
    interdit = set()
    fi = os.path.join(commun.RACINE, 'outils', 'refs_interdites.txt')   # refs de donnees qui font planter le jeu (zone 0xDD), trouvees par dichotomie
    if os.path.exists(fi): interdit = {int(x, 16) for x in open(fi).read().split()}
    liste = os.environ.get('ID8_REFS')
    ok = {int(x, 16) for x in open(liste).read().split()} if liste else None
    return lambda off, r: r not in interdit and (ok is None or r in ok)
print('exe :', len(trad), 'textes', exe.injecter(src, os.path.join(J, cfg['exe']), trad, deplacer=not args.sans_deplacement, refs_donnees=filtre_refs()))
print('exe, UTF-16 :', exe16.injecter(os.path.join(J, cfg['exe']), args.langue, STATUTS))
print('exe, bulles :', bulles.patch_exe(os.path.join(J, cfg['exe'])))      # et outils/bulles.py poser pour les textes
print('exe, sous-titres :', soustitres.patch_exe(os.path.join(J, cfg['exe'])), '+', soustitres.poser(args.langue))      # monologues dans les courses
if args.monologues:
    import mlg
    etats = ('fait', 'doute', 'relu') + (('brouillon',) if args.monologues == 'brouillon' else ()); tr = {}
    for p in glob.glob(os.path.join(R, 'traductions', 'monologues', '*.tsv')):
        for l in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
            if l['statut'] in etats and l[args.langue].strip():
                if not l[args.langue].isascii(): raise SystemExit(l['id'] + ' : caractere non ASCII')
                f, k = l['id'].split(':'); tr.setdefault(f, {})[int(k)] = l[args.langue].replace('\r', '')
    n = 0
    for f in sorted(os.listdir(os.path.join(J, 'data', 'MONOLOGUE'))):
        rel = os.path.join('data', 'MONOLOGUE', f); rep = mlg.lire(original(rel))
        for k, t in tr.get(f, {}).items(): rep[k]['texte'] = t; n += 1
        mlg.ecrire(os.path.join(J, rel), rep)
    print('monologues :', n, 'repliques')
