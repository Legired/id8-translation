"""Remplit traductions/<type>/<lot>.tsv a partir d'un fichier simple « numero|en|fr|statut|note »
(numero = rang de la ligne dans extraits, a partir de 0 ; \\n pour un saut de ligne).
Les lignes dont le japonais est identique (espaces de fin ignores) recoivent la meme traduction.
  python -I outils/remplir.py exe/exe_000 saisie.txt"""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE; lot = sys.argv[1]
src = list(csv.DictReader(open(os.path.join(R, 'extraits', lot + '.tsv'), encoding='utf-8'), delimiter='\t'))
p = os.path.join(R, 'traductions', lot + '.tsv')
tr = list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
assert [a['id'] for a in src] == [b['id'] for b in tr]
par_jp = {}
for ligne in open(sys.argv[2], encoding='utf-8'):
    ligne = ligne.rstrip('\n')
    if not ligne.strip() or ligne.startswith('#'): continue
    c = (ligne.split('|') + ['', '', '', ''])[:5]
    k = int(c[0]); v = dict(en=c[1].replace('\\n', '\n'), fr=c[2].replace('\\n', '\n'), statut=c[3] or 'fait', note=c[4])
    tr[k].update(v); par_jp[src[k]['japonais'].strip()] = v
for k, s in enumerate(src):
    if not tr[k]['en'] and tr[k]['statut'] != 'ignorer' and s['japonais'].strip() in par_jp:
        tr[k].update(par_jp[s['japonais'].strip()])
with open(p, 'w', encoding='utf-8', newline='') as o:
    w = csv.DictWriter(o, fieldnames=['id', 'en', 'fr', 'statut', 'note'], delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(tr)
manque = [k for k, t in enumerate(tr) if not t['statut']]
trop = [k for k, (s, t) in enumerate(zip(src, tr)) if 'octets' in s and t['statut'] != 'ignorer'
        and max(len(t['en'].encode('cp932', 'replace')), len(t['fr'].encode('cp932', 'replace'))) > int(s['octets'])]
import re
fmt = [k for k, (s, t) in enumerate(zip(src, tr)) if t['statut'] in ('fait', 'doute') and any(
    re.findall(r'%[-+ #0-9.]*[a-zA-Z]', s['japonais']) != re.findall(r'%[-+ #0-9.]*[a-zA-Z]', t[l]) for l in ('en', 'fr'))]
accents = [k for k, t in enumerate(tr) if any(ord(ch) > 127 for ch in t['en'] + t['fr'])]
print(lot, ': restant', len(manque), '| plus long que la place', len(trop), '| codes % differents', fmt, '| caracteres non ASCII', accents)
