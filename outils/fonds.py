"""Fond propre d'un element d'interface par mediane de toutes les textures du jeu qui partagent le meme fond.
fond_propre(src_png, boite, ref_haut) : boite = (x0,y0,x1,y1) de l'element dans l'atlas ; ref_haut = (x0,y0,x1,y1) d'une zone
intacte (sans texte) servant a reconnaitre les autres textures au meme endroit. Renvoie (image RGBA de la boite, nb de sources)."""
import os, csv, hashlib, functools
import numpy as np, cv2
IMG = 'H:/outils-trad/id8/travail/images/'
@functools.lru_cache(None)
def _toutes():
    out, vus = [], set()
    for x in csv.DictReader(open(IMG + 'index.tsv', encoding='utf-8'), delimiter='\t'):
        p = IMG + 'jp/' + x['png']
        if not os.path.exists(p): continue
        h = hashlib.md5(open(p, 'rb').read()).hexdigest()
        if h in vus: continue
        vus.add(h); out.append((p, int(x['l']), int(x['h'])))
    return out
def fond_propre(src, boite, ref, seuil=0.93, texte=None, exclure=0.6):
    """texte = (x0,y0,x1,y1) zone du texte de la cible : les sources trop semblables la-dessus (meme texte) sont exclues."""
    a = cv2.imread(src, cv2.IMREAD_UNCHANGED); x0, y0, x1, y1 = boite; r0, s0, r1, s1 = ref
    gab = a[s0:s1, r0:r1, :3]; pile = []
    for p, w, h in _toutes():
        if w < x1 or h < y1: continue
        im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if im is None or im.ndim < 3 or im.shape[2] < 4: continue
        z = im[s0:s1, r0:r1, :3]
        if z.shape != gab.shape: continue
        c = cv2.matchTemplate(z, gab, cv2.TM_CCOEFF_NORMED)[0, 0]      # meme position exacte
        if c < seuil: continue
        if texte:
            t0, u0, t1, u1 = texte
            ct = cv2.matchTemplate(im[u0:u1, t0:t1, :3], a[u0:u1, t0:t1, :3], cv2.TM_CCOEFF_NORMED)[0, 0]
            if ct > exclure: continue
        pile.append(im[y0:y1, x0:x1])
    pile = np.stack(pile).astype(np.float32)
    return np.median(pile, 0).astype(np.uint8), len(pile)

def sources(src, boite, ref, seuil=0.93, texte=None, exclure=0.6):
    """Liste des morceaux (RGBA) des textures qui ont le meme fond a la meme place, hors celles au meme texte."""
    a = cv2.imread(src, cv2.IMREAD_UNCHANGED); x0, y0, x1, y1 = boite; r0, s0, r1, s1 = ref
    gab = a[s0:s1, r0:r1, :3]; out = []
    for p, w, h in _toutes():
        if w < max(x1, r1) or h < max(y1, s1): continue
        im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if im is None or im.ndim < 3 or im.shape[2] < 4: continue
        if cv2.matchTemplate(im[s0:s1, r0:r1, :3], gab, cv2.TM_CCOEFF_NORMED)[0, 0] < seuil: continue
        if texte:
            t0, u0, t1, u1 = texte
            if cv2.matchTemplate(im[u0:u1, t0:t1, :3], a[u0:u1, t0:t1, :3], cv2.TM_CCOEFF_NORMED)[0, 0] > exclure: continue
        out.append(cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGRA2RGBA))
    return out
def composer(pile, ref, zone, lissage=5):
    """Pour chaque pixel de zone, prend la source la plus proche de ref (fond attendu, flou) ; choix lisse pour eviter le bruit."""
    P = np.stack([q[..., :3].astype(np.float32) for q in pile])
    R = cv2.GaussianBlur(ref[..., :3].astype(np.float32), (0, 0), 6)
    d = np.stack([cv2.GaussianBlur(np.abs(q - R).sum(2), (0, 0), lissage) for q in P])
    k = d.argmin(0); out = ref.copy()
    choix = np.take_along_axis(P, k[None, ..., None].repeat(3, -1), 0)[0]
    out[zone, :3] = choix[zone].astype(np.uint8)
    return out
