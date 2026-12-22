"""Applique les traductions a la copie du jeu indiquee dans config.json (jamais a une borne).
  python -I outils/construire.py --langue fr     (ou en)
Les fichiers d'origine sont sauvegardes une fois pour toutes dans travail/orig/ et servent toujours
de source : on peut reconstruire autant de fois qu'on veut. --restaurer remet les originaux.
Pour l'instant : textes de l'exe, Shift-JIS puis UTF-16 (lignes avec statut fait, doute, relu ou brouillon ; --sans-brouillons : sans les brouillons)."""
import sys, os, csv, shutil, argparse, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun, exe, exe16, bulles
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
    print('originaux restaures'); sys.exit()
# exe
trad = {}
for p in sorted(glob.glob(os.path.join(R, 'traductions', 'exe', '*.tsv'))):
    for l in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
        if l['statut'] in STATUTS and l[args.langue]:
            trad[int(l['id'], 16)] = l[args.langue]
# un texte japonais identique recoit la meme traduction partout dans l'exe (sauf lignes « ignorer »)
src = original(cfg['exe'])
par_jp, ignores = {}, set()
E = {e['id']: e for p in glob.glob(os.path.join(R, 'extraits', 'exe', '*.tsv')) for e in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t')}
for t in sorted(glob.glob(os.path.join(R, 'traductions', 'exe', '*.tsv'))):      # par id : les lots ne suivent pas forcement l'extraction ligne a ligne
    for l in csv.DictReader(open(t, encoding='utf-8'), delimiter='\t'):
        e = E.get(l['id'])
        if e is None: continue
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
def brancher_sous_titres(chemin):
    """Charge id8sub.dll (sous-titres des monologues) au demarrage : petit appel a LoadLibraryA avant le point d'entree d'origine."""
    if not os.path.exists(os.path.join(J, 'id8sub.dll')): return 'id8sub.dll absent de la copie du jeu : pas de sous-titres'
    import struct
    with open(chemin, 'r+b') as f:
        b = f.read(); pe = struct.unpack_from('<I', b, 0x3c)[0]; ep = struct.unpack_from('<I', b, pe + 0x28)[0]
        STUB, CHAINE, ENTREE, LOADLIB = 0xA76740, 0xA76760, 0x9883B5, 0xF29180      # bourrage 0xCC en fin de .text ; IAT de LoadLibraryA
        if ep == STUB: return 'deja branches'
        if ep != ENTREE or b[STUB:STUB + 0x40] != b'\xcc' * 0x40: raise SystemExit('id8sub : autre version de l\'exe ?')
        code = b'\x68' + struct.pack('<I', 0x400000 + CHAINE) + b'\xff\x15' + struct.pack('<I', LOADLIB) + b'\xe9' + struct.pack('<i', ENTREE - (STUB + 16))
        f.seek(STUB); f.write(code); f.seek(CHAINE); f.write(b'id8sub.dll\0'); f.seek(pe + 0x28); f.write(struct.pack('<I', STUB))
    return 'id8sub.dll charge au demarrage'
print('exe, sous-titres :', brancher_sous_titres(os.path.join(J, cfg['exe'])))
if args.monologues:
    import mlg, sous_titres
    accents = sous_titres.present()
    print('monologues :', 'accents par id8sub.fnt' if accents else 'sans accents (lancer outils/sous_titres.py poser pour les avoir)')
    etats = ('fait', 'doute', 'relu') + (('brouillon',) if args.monologues == 'brouillon' else ()); tr = {}
    for p in glob.glob(os.path.join(R, 'traductions', 'monologues', '*.tsv')):
        for l in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
            if l['statut'] in etats and l[args.langue].strip():
                t = l[args.langue].replace('\r', '')
                t = sous_titres.coder(t) if accents else sous_titres.sans_accents(t)       # accents : codes 1-31 de id8sub.fnt
                if not t.isascii(): raise SystemExit(l['id'] + ' : caractere non ASCII')
                f, k = l['id'].split(':'); k, _, b = k.partition('.')   # 'n' ou 'n.2' (seconde voix)
                tr.setdefault(f, {})[(int(k), int(b or 1) - 1)] = t
    n = 0
    for f in sorted(os.listdir(os.path.join(J, 'data', 'MONOLOGUE'))):
        rel = os.path.join('data', 'MONOLOGUE', f); rep = mlg.lire(original(rel))
        for (k, b), t in tr.get(f, {}).items():
            (rep[k] if b == 0 else rep[k]['suite'][b - 1])['texte'] = t; n += 1
        mlg.ecrire(os.path.join(J, rel), rep)
    print('monologues :', n, 'repliques')
