"""Groups the textures that carry Japanese into families (same layout = same script).
Reads travail/images/index.tsv + tri.tsv (made by images.py and tri_images.py).
Writes travail/images/familles.txt (local, with the OCR'd Japanese: never published)
and refreshes traductions/images/textures.tsv (published), keeping existing statuses."""
import csv, hashlib, re, collections, os, sys
sys.stdout.reconfigure(encoding='utf-8')
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
IMG = os.path.join(R, 'travail', 'images') + '/'
TSV = os.path.join(R, 'traductions', 'images', 'textures.tsv')


def cle(t):
    k = re.sub(r'^[A-Za-z]+\d*_?', '', t)          # drop the screen prefix (CNT, KDSmain010...)
    k = re.sub(r'_?\d+', '', k)
    k = re.sub(r'_(n|a|m|s)_D\d.*$', '', k)
    return re.sub(r'_D\d.*$', '', k)


if __name__ == '__main__':
    idx = {x['png']: x for x in csv.DictReader(open(IMG + 'index.tsv', encoding='utf-8'), delimiter='\t')}
    vus = {}
    for x in csv.DictReader(open(IMG + 'tri.tsv', encoding='utf-8'), delimiter='\t'):
        if x['japonais'] == 'oui':
            vus.setdefault(hashlib.md5(open(IMG + 'jp/' + x['png'], 'rb').read()).hexdigest(), x)
    fam = collections.defaultdict(list)
    for x in vus.values():
        t = idx[x['png']]['texture']
        fam[cle(t)].append((t, x['texte'][:40]))
    out = sorted(fam.items(), key=lambda kv: -len(kv[1]))
    with open(IMG + 'familles.txt', 'w', encoding='utf-8') as o:
        for k, v in out:
            o.write('%s (%d)\n' % (k, len(v)))
            for t, txt in v:
                o.write('    %s | %s\n' % (t, txt))
    old = {x['texture']: x for x in csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t')} if os.path.exists(TSV) else {}
    with open(TSV, 'w', encoding='utf-8', newline='\n') as o:
        o.write('texture\tfamille\tstatut\toutil\n')
        for k, v in out:
            for t, _ in v:
                p = old.get(t, {})
                o.write('%s\t%s\t%s\t%s\n' % (t, k, p.get('statut', 'a faire'), p.get('outil', '')))
    print(len(out), 'families,', sum(len(v) for _, v in out), 'textures')
