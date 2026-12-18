"""Effacement du texte (detection + affinage du masque + LaMa large), images avec japonais selon tri.tsv.
  python outils/efface_images.py   (depuis n'importe ou ; cuda)
Ecrit travail/images/lama/<png> (RGB efface, taille d'origine) et travail/images/masque/<png>. Reprise possible.
L'alpha d'origine n'est pas touche ici : le texte pose sur fond transparent se traite dans les familles."""
import sys, os, csv, asyncio, hashlib, shutil
MIT = 'H:/outils-trad/manga-image-translator'; sys.path.insert(0, MIT); os.chdir(MIT)
import numpy as np, cv2
from PIL import Image
from manga_translator.detection import dispatch as detecter, prepare as prep_det
from manga_translator.inpainting import dispatch as peindre, prepare as prep_inp
from manga_translator.config import Detector, Inpainter, InpainterConfig
IMG = 'H:/outils-trad/id8/travail/images'
async def main():
    await prep_det(Detector.default); await prep_inp(Inpainter.lama_large, 'cuda')
    lignes = [x for x in csv.DictReader(open(os.path.join(IMG, 'tri.tsv'), encoding='utf-8'), delimiter='\t') if x['japonais'] == 'oui']
    vus = {}; n = 0
    for x in lignes:
        src = os.path.join(IMG, 'jp', x['png']); dl = os.path.join(IMG, 'lama', x['png']); dm = os.path.join(IMG, 'masque', x['png'])
        if os.path.exists(dl): continue
        os.makedirs(os.path.dirname(dl), exist_ok=True); os.makedirs(os.path.dirname(dm), exist_ok=True)
        h = hashlib.md5(open(src, 'rb').read()).hexdigest()
        if h in vus: shutil.copy(vus[h][0], dl); shutil.copy(vus[h][1], dm); continue
        im = Image.open(src).convert('RGBA'); w0, h0 = im.size
        s = max(1, 1024 // max(w0, h0)) if max(w0, h0) < 512 else 1
        big = im.resize((w0 * s, h0 * s), Image.LANCZOS) if s > 1 else im
        fond = Image.new('RGBA', big.size, (40, 40, 40, 255)); fond.alpha_composite(big); rgb = np.array(fond.convert('RGB'))
        try:
            boites, brut, _ = await detecter(Detector.default, rgb, 1024, 0.5, 0.7, 2.3, False, False, False, False, 'cuda')
            m = np.zeros(rgb.shape[:2], np.uint8)
            if boites:
                zone = np.zeros_like(m)
                for b in boites: cv2.fillPoly(zone, [np.int32(b.pts)], 255)
                zone = cv2.dilate(zone, np.ones((9, 9), np.uint8))
                brut = (brut * 255).astype(np.uint8) if brut.dtype != np.uint8 and brut.max() <= 1.0 else brut.astype(np.uint8)
                br = cv2.resize(brut, (m.shape[1], m.shape[0])) if brut.shape[:2] != m.shape else brut
                m = np.where((br > 60) & (zone > 0), 255, 0).astype(np.uint8)
                m = cv2.dilate(m, np.ones((7, 7), np.uint8), iterations=2)
            out = await peindre(Inpainter.lama_large, rgb, m, InpainterConfig(), 1024, 'cuda') if m.any() else rgb
        except Exception as e:
            print('echec', x['png'], e, flush=True); continue
        Image.fromarray(out).resize((w0, h0), Image.LANCZOS).save(dl)
        Image.fromarray(m).resize((w0, h0), Image.NEAREST).save(dm)
        vus[h] = (dl, dm); n += 1
        if n % 25 == 0: print(n, 'effacees', flush=True)
    print('fini,', n, 'images effacees')
asyncio.run(main())
