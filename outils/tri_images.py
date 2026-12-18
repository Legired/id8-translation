"""Tri des textures : detection du texte + OCR (manga-image-translator), pour garder celles qui contiennent du japonais.
  python outils/tri_images.py [--device cpu|cuda] [--max N]
Ecrit travail/images/tri.tsv : png, nb_zones, texte_ocr (zones separees par ' / '), japonais (oui/non).
Les images identiques (meme contenu) ne sont analysees qu'une fois. Reprise possible."""
import sys, os, csv, asyncio, hashlib, argparse, re
MIT = 'H:/outils-trad/manga-image-translator'
sys.path.insert(0, MIT); os.chdir(MIT)
import numpy as np
from PIL import Image
from manga_translator.detection import dispatch as detecter, prepare as prep_det
from manga_translator.ocr import dispatch as lire, prepare as prep_ocr
from manga_translator.config import Detector, Ocr, OcrConfig
from manga_translator.utils import Quadrilateral
R = 'H:/outils-trad/id8'; IMG = os.path.join(R, 'travail', 'images')
a = argparse.ArgumentParser(); a.add_argument('--device', default='cpu'); a.add_argument('--max', type=int, default=0); args = a.parse_args()
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def charger(p):
    im = Image.open(p).convert('RGBA'); w, h = im.size
    s = max(1, 1024 // max(w, h)) if max(w, h) < 512 else 1
    if s > 1: im = im.resize((w * s, h * s), Image.LANCZOS)
    fond = Image.new('RGBA', im.size, (40, 40, 40, 255)); fond.alpha_composite(im)
    return np.array(fond.convert('RGB'))
async def main():
    await prep_det(Detector.default); await prep_ocr(Ocr.ocr48px, args.device)
    index = list(csv.DictReader(open(os.path.join(IMG, 'index.tsv'), encoding='utf-8'), delimiter='\t'))
    sortie = os.path.join(IMG, 'tri.tsv'); faits = {}
    if os.path.exists(sortie):
        for l in csv.DictReader(open(sortie, encoding='utf-8'), delimiter='\t'): faits[l['png']] = l
    par_hash = {}
    o = open(sortie, 'a', encoding='utf-8', newline=''); w = csv.writer(o, delimiter='\t', lineterminator='\n')
    if not faits: w.writerow(['png', 'zones', 'texte', 'japonais'])
    n = 0
    for x in index:
        if x['png'] in faits: continue
        p = os.path.join(IMG, 'jp', x['png'])
        if not os.path.exists(p): continue
        hsh = hashlib.md5(open(p, 'rb').read()).hexdigest()
        if hsh in par_hash: w.writerow([x['png'], *par_hash[hsh]]); continue
        img = charger(p)
        try:
            boites, masque, _ = await detecter(Detector.default, img, 1024, 0.5, 0.7, 2.3, False, False, False, False, args.device)
            zones = await lire(Ocr.ocr48px, img, boites, OcrConfig(), args.device) if boites else []
            textes = [z.text for z in zones if z.text.strip()]
        except Exception as e:
            textes = ['<<erreur %s>>' % e]
        res = (len(textes), ' / '.join(textes), 'oui' if any(JP.search(t) for t in textes) else 'non')
        par_hash[hsh] = res; w.writerow([x['png'], *res]); o.flush(); n += 1
        if n % 50 == 0: print(n, 'images analysees', flush=True)
        if args.max and n >= args.max: break
    print('fini,', n, 'images analysees')
asyncio.run(main())
