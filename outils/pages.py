"""Review page of all translated textures: travail/pages/index.html (Japanese | English | French for each texture, by family, with a comment
box and a verdict for each one; the comments are kept in the browser and exported as a .tsv file to send back).
  python outils/pages.py      -> travail/pages/, and travail/pages_mobile.html: one file with smaller pictures inside, for a phone (game pictures inside: share it privately only, never in git)"""
import os, io, csv, glob, json, base64, hashlib, collections
from PIL import Image
import commun
R = commun.RACINE; IMG = os.path.join(R, 'travail', 'images'); OUT = os.path.join(R, 'travail', 'pages')
def copie(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src): Image.open(src).convert('RGBA').save(dst, 'WEBP', quality=93, method=4)
def petite(src, cote=800):  # laid on the purple ground: much lighter than with transparency
    im = Image.open(src).convert('RGBA'); im.thumbnail((cote, cote), Image.LANCZOS); f = Image.new('RGBA', im.size, '#46295a'); f.alpha_composite(im)
    b = io.BytesIO(); f.convert('RGB').save(b, 'WEBP', quality=55, method=4)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def main():
    lieux = collections.defaultdict(list)
    for p in glob.glob(IMG + '/jp/*/*.png'): lieux[os.path.basename(p)[:-4].split('__')[0]].append(p)
    T = []; n = 0; deja = set()
    for x in csv.DictReader(open(os.path.join(R, 'traductions', 'images', 'textures.tsv'), encoding='utf-8'), delimiter='\t'):
        if x['texture'] in deja: continue
        deja.add(x['texture'])
        fam = x['outil'][8:-3] if x['outil'].startswith('famille_') else 'left in Japanese'; vus = {}
        for p in sorted(lieux.get(x['texture'], [])):
            rel = os.path.relpath(p, IMG + '/jp'); en, fr = (os.path.join(IMG, 'a-valider', l, rel) for l in ('en', 'fr')); fait = os.path.exists(en) and os.path.exists(fr)
            if fam != 'left in Japanese' and not fait: continue
            h = hashlib.md5(open(p, 'rb').read() + (open(en, 'rb').read() if fait else b'')).hexdigest()
            if h in vus: vus[h]['ecrans'].append(os.path.dirname(rel)); continue
            cle = x['texture'] + ('' if not vus else '~%d' % (len(vus) + 1)); im = Image.open(p)
            for l, s in (('jp', p),) + ((('en', en), ('fr', fr)) if fait else ()): copie(s, os.path.join(OUT, 'img', l, cle + '.webp'))
            vus[h] = dict(id=cle, fam=fam, statut=x['statut'], w=im.width, h=im.height, tr=fait, ecrans=[os.path.dirname(rel)]); n += 1
        T += vus.values()
    T.sort(key=lambda t: (t['fam'] == 'left in Japanese', t['fam'], t['id']))
    page = open(os.path.join(R, 'outils', 'pages.html'), encoding='utf-8').read().replace('/*DONNEES*/[]', json.dumps(T, ensure_ascii=False))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
    images = {l + '/' + t['id']: petite(os.path.join(OUT, 'img', l, t['id'] + '.webp')) for t in T for l in (('jp', 'en', 'fr') if t['tr'] else ('jp',))}
    open(OUT + '_mobile.html', 'w', encoding='utf-8').write(page.replace('/*IMAGES*/{}', json.dumps(images)))
    print(n, 'textures,', len({t['fam'] for t in T}), 'families ->', OUT)
if __name__ == '__main__': main()
