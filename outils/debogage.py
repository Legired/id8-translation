"""Marque « ignorer » les textes de debogage de l'exe (jamais vus par le joueur), pour ne pas les traduire.
Ne touche qu'aux lignes vides ou au statut « brouillon »."""
import os, sys, csv, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE
MOTIF = re.compile(r'\*\*\*|->|::|\.(ini|fx|txt|dat|bin|efo|abd|abr|xaf|csv|cg|dds|tga)\b|シェーダ|ロード(して|でき|に失敗)|読み込み|失敗しました|初期化|デバッグ|'
                   r'[A-Za-z_]+\(|[A-Za-z]+_[A-Za-z]+|%[sd]\s*[,=]|\[[A-Z]+\]\s{3,}|正式海外版|ロケテ|^\s*[A-Z0-9]{2,}\s{3,}')
def debug(j):
    if MOTIF.search(j): return True
    lettres = len(re.findall('[A-Za-z]', j))
    return lettres >= 8 and lettres > len(j) * 0.35
n = 0
for p in sorted(glob.glob(os.path.join(R, 'extraits', 'exe', '*.tsv'))):
    t = os.path.join(R, 'traductions', 'exe', os.path.basename(p))
    src = list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
    tr = list(csv.DictReader(open(t, encoding='utf-8'), delimiter='\t'))
    for s, l in zip(src, tr):
        if l['statut'] in ('', 'brouillon') and debug(s['japonais']):
            l.update(en='', fr='', statut='ignorer', note='debogage (auto)'); n += 1
    with open(t, 'w', encoding='utf-8', newline='') as o:
        w = csv.DictWriter(o, fieldnames=['id', 'en', 'fr', 'statut', 'note'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(tr)
print('textes de debogage marques :', n)
