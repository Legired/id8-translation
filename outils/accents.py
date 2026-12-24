"""Puts the accents back into French written without them (the monologues were written for Shift-JIS, without accents).
  python -I outils/accents.py            -> accents the fr column of traductions/monologues/*.tsv (only lines without any accent yet)
  python -I outils/accents.py --essai    -> prints the changes, writes nothing
Words come from outils/accents_fr.txt. a/à, la/là, ou/où, des/dès, du/dû, sur/sûr, cote/côté and the -e/-é verb forms
("arrete" -> arrête, "a arrete" -> a arrêté) are decided from the words around: always read the result again.
The subtitles of the race monologues (id8sub.dll) show the accents through id8sub.fnt, see outils/sous_titres.py."""
import sys, os, re, csv, glob, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE
MOTS = {}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'accents_fr.txt'), encoding='utf-8'):
    if l.strip() and not l.startswith('#'):
        a, b = l.split(); MOTS[a] = b.split('|')
AUX = set('ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez auront aurais aurait aurions auraient eu ayant '
          'suis es est sommes etes sont etais etait etions etiez etaient serai seras sera serons serez seront serais serait serions seraient ete etre soit sois'.split())
ADVERBES = set('pas jamais deja bien trop vraiment encore tout plus toujours completement enfin meme finalement carrement rien vite mal tellement si tres '
               'beaucoup peut-etre presque totalement juste aussi sans doute certainement probablement assez peu'.split())
SUJETS = set("il elle on y qui ca ce cela tout rien personne chacun l m t n quelqu un".split())
APRES_A = set('fait dit pris mis vu pu du su eu ete perdu compris appris reussi fini choisi battu rendu tenu voulu cru ouvert offert senti vecu survecu '
              'mordu suivi atteint failli grandi ralenti reagi reflechi saisi subi surpris permis promis vaincu deja bien pas jamais rien besoin raison '
              'tort peur envie beau toujours encore vraiment plus trop aucun aucune conduit fui gagne lu'.split())
INF = re.compile(r'(er|ir|re|oir)$')
PRON = set("me m te t se s le la l les lui y en leur nous vous".split())
DET = set("la le les l un une ma ta sa mon ton son ce cet cette mes tes ses nos vos leurs des du au aux".split())
PONCT = set('.,!?;:…') | {''}
TOK = re.compile(r"[A-Za-zÀ-ÿ]+|[^A-Za-zÀ-ÿ]")
def forme(mot, cible):
    """Same case as the word."""
    if mot.isupper() and len(mot) > 1: return cible.upper()
    if mot[0].isupper(): return cible[0].upper() + cible[1:]
    return cible
def accentuer(texte):
    """(accented text, words to check)."""
    t = TOK.findall(texte); mots = [i for i, x in enumerate(t) if x[0].isalpha()]; out = list(t); doute = []
    def low(k): return t[mots[k]].lower() if 0 <= k < len(mots) else ''
    def apres(k):
        """What follows word k: the next word, or the punctuation that comes first."""
        i = mots[k] + 1
        while i < len(t) and t[i] in " \u3000": i += 1
        if i >= len(t): return ''
        return t[i].lower() if t[i][0].isalpha() else (t[i] if t[i] in PONCT or t[i] == '-' else t[i])
    def avant(k):
        i = mots[k] - 1
        while i >= 0 and t[i] == ' ': i -= 1
        if i < 0: return ''
        return t[i].lower() if t[i][0].isalpha() else t[i]
    def debut(k):
        """First word of a sentence."""
        a = avant(k); return a == '' or a in '.!?…/' or a == '"'
    def lie(j):
        """Words j and j + 1 belong to the same sentence piece (only spaces, apostrophes or hyphens between)."""
        return all(x in " '-" for x in t[mots[j] + 1:mots[j + 1]])
    def aux_avant(k):
        j = k - 1
        while j >= 0 and lie(j) and (low(j) in ADVERBES or low(j).endswith('ment') and len(low(j)) > 6): j -= 1
        return j >= 0 and lie(j) and low(j) in AUX and not (low(j) == 'a' and low(j - 1) == 'jusqu')
    for k, i in enumerate(mots):
        m = t[i]; w = m.lower(); n = apres(k); p = avant(k); pw = low(k - 1) if p not in PONCT or p == "'" else ''
        if w == 'a':
            nx = low(k + 1) if n and n[0].isalpha() else ''
            if p == "'" and low(k - 1) == 'jusqu': c = 'à'
            elif nx and (nx in APRES_A or (nx in MOTS and len(MOTS[nx]) > 1)): c = 'a'
            elif pw in SUJETS and not debut(k): c = 'a'
            elif not debut(k) and p == ' ' and k > 0 and t[mots[k - 1]][0].isupper() and not debut(k - 1): c = 'a'
            else: c = 'à'
            if c == 'à' and pw and pw not in ('est', 'pret', 'prete', 'grace', 'face', 'jusqu', 'pas', 'droit', 'aller', 'va', 'vais', 'suis', 'es', 'sont'):
                doute.append(m)
            out[i] = forme(m, c)
        elif w == 'la':
            if n == '-' and low(k + 1) in ('bas', 'haut', 'dessus', 'dedans', 'dessous'): out[i] = forme(m, 'là')
            elif p == '-' and pw in ('celle', 'celui', 'ceux', 'celles') or p == '-' and any(low(j) in ('ce', 'cet', 'cette', 'ces') for j in range(max(0, k - 4), k - 1)):
                out[i] = forme(m, 'là')
            elif n in PONCT and p != '-' and pw not in ('de', 'a', 'par') or w == 'la' and low(k + 1) == 'ou' and n == 'ou': out[i] = forme(m, 'là')
            elif n in PONCT and p != '-': out[i] = forme(m, 'là'); doute.append(m)
        elif w == 'ou':
            if pw in ('d', 'par', 'jusqu', 'la', 'moment', 'jour', 'instant', 'endroit', 'point', 'cas', 'importe') or debut(k) and low(k + 1) in ('est', 'es', 'sont', 'va', 'vas', 'vont', 'il', 'elle', 'tu', 'ca', 'on', 'je', 'suis', 'etais', 'etait'):
                out[i] = forme(m, 'où')
        elif w == 'des':
            if low(k + 1) in ('que', 'qu', 'le', 'la', 'maintenant', 'lors', 'demain', 'aujourd', 'ce', 'cette', 'le') and n and n[0].isalpha(): out[i] = forme(m, 'dès')
        elif w == 'du':
            nx = low(k + 1)
            if aux_avant(k) and n and n[0].isalpha() and (INF.search(nx) or nx in PRON): out[i] = forme(m, 'dû')
        elif w == 'sur':
            nx = low(k + 1); nn = low(k + 2)
            if pw == 'bien' and nx not in DET or pw == 'pour' and n in PONCT or nx in ('de', 'd') and nn not in DET | {'la', 'le', 'les', 'l'} and n[0:1].isalpha() \
               or n in PONCT and pw in AUX | {'trop', 'tres', 'si', 'pas', 'plus', 'aussi', 'tout', 'bien'} or nx in ('que', 'qu') and pw in AUX | {'pas', 'bien', 'tres', 'si'}:
                out[i] = forme(m, 'sûr')
        elif w == 'cote':
            out[i] = forme(m, 'côte' if pw == 'en' else 'côté')
        elif w in MOTS:
            f = MOTS[w]; c = f[1] if len(f) > 1 and aux_avant(k) else f[0]
            out[i] = forme(m, c)
    return ''.join(out), doute
def lignes():
    for p in sorted(glob.glob(os.path.join(R, 'traductions', 'monologues', '*.tsv'))):
        yield p, list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding="utf-8"); a = argparse.ArgumentParser(); a.add_argument("--essai", action='store_true'); args = a.parse_args(); n = 0
    for p, L in lignes():
        for l in L:
            if l['fr'].isascii() and l['fr'].strip():
                f, d = accentuer(l['fr'])
                if f != l['fr']:
                    n += 1
                    if args.essai: print(l['id'], '|', f, '|', ' '.join(d))
                    l['fr'] = f
        if not args.essai:
            with open(p, 'w', encoding='utf-8', newline='') as o:
                w = csv.DictWriter(o, fieldnames=list(L[0].keys()), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(L)
    print(n, 'lines accented' + (' (test, nothing written)' if args.essai else ''))
