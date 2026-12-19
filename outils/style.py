"""Briques de rendu du texte des images (police du jeu, metal, contours, ombre, italique) + effacement LaMa d'une zone."""
import os, sys, asyncio
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import commun
# chemin de la police : cle facultative "police" de config.json, sinon l'emplacement par defaut
POLICES = {'rodin': commun.config().get('police', 'C:/Users/Legi/AppData/Local/Microsoft/Windows/Fonts/FOT-NewRodinProN-EB.ttf')}
if commun.config().get('police_kaku'): POLICES['kaku'] = commun.config()['police_kaku']      # SEGA KakuGothic DB (avertissements)
def police(nom, t): return ImageFont.truetype(POLICES.get(nom, nom), t)
def masque_txt(txt, f, italique=0.2, marge=40, espace=0):
    """Masque L du texte (italique par cisaillement), recadre avec marge."""
    l, t, r, b = f.getbbox(txt); w, h = r - l + marge * 2 + int((b - t) * italique) + espace * len(txt), b - t + marge * 2
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); x = marge
    if espace:
        for c in txt: d.text((x - l, marge - t), c, font=f, fill=255); x += f.getlength(c) + espace
    else: d.text((marge - l, marge - t), txt, font=f, fill=255)
    if italique: m = m.transform(m.size, Image.AFFINE, (1, italique, -italique * h, 0, 1, 0), Image.BICUBIC)
    return m.crop(m.getbbox())
def degrade(h, arrets):
    """Degrade vertical : arrets = [(0..1, (r,g,b)), ...] -> tableau (h,3)."""
    ys = np.linspace(0, 1, h); out = np.zeros((h, 3))
    for k in range(3): out[:, k] = np.interp(ys, [a for a, _ in arrets], [c[k] for _, c in arrets])
    return out
def calque(m, arrets, contours=(), ombre=None, pad=30):
    """m = masque du texte ; contours = [(epaisseur, (r,g,b,a)), ...] du plus exterieur au plus interieur ; ombre = (dx, dy, flou, opacite)."""
    W, H = m.size[0] + 2 * pad, m.size[1] + 2 * pad
    base = Image.new('L', (W, H)); base.paste(m, (pad, pad)); out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if ombre:
        dx, dy, fl, op = ombre; e = max([c[0] for c in contours] or [0])
        o = base.filter(ImageFilter.MaxFilter(2 * e + 1)) if e else base
        o = o.filter(ImageFilter.GaussianBlur(fl)).point(lambda v: int(v * op))
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(o); out.alpha_composite(sh, (dx, dy))
    for ep, coul in contours:
        c = base.filter(ImageFilter.MaxFilter(2 * ep + 1)) if ep else base
        lay = Image.new('RGBA', (W, H), coul[:3] + (0,)); lay.putalpha(c.point(lambda v: v * coul[3] // 255)); out.alpha_composite(lay)
    g = degrade(H, [(pad / H + a * (H - 2 * pad) / H, c) for a, c in arrets])
    rgb = np.repeat(g[:, None, :], W, 1).astype(np.uint8)
    lay = Image.fromarray(np.dstack([rgb, np.array(base)]), 'RGBA'); out.alpha_composite(lay)
    return out.crop(out.getbbox())
def ajuster(img, wmax, hmax):
    s = min(wmax / img.width, hmax / img.height, 1.0)
    return img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS) if s < 1 else img
def verifier_masque(grand, petit, zone, tol=1, rayon=8):
    """Verifie que le petit masque (agrandi a la taille du grand bouton) tombe sur le bouton, dans zone = (x0,y0,x1,y1). Renvoie (dx, dy, correlation)."""
    f = Image.new('RGBA', grand.size, (70, 70, 70, 255)); f.alpha_composite(grand)
    g = np.array(f.convert('L')).astype(float); m = np.array(petit.convert('L').resize(grand.size, Image.LANCZOS)).astype(float); x0, y0, x1, y1 = zone
    c, dx, dy = max((np.corrcoef(g[y0:y1, x0:x1].ravel(), m[y0 + v:y1 + v, x0 + u:x1 + u].ravel())[0, 1], u, v)
                    for u in range(-rayon, rayon + 1) for v in range(-rayon, rayon + 1))
    if max(abs(dx), abs(dy)) > tol or c < 0.6: raise SystemExit('le masque ne tombe pas sur le bouton : decalage (%d, %d), correlation %.2f' % (dx, dy, c))
    return dx, dy, c
def poser_centre(fond, c, cx, cy): fond.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
_lama = None
def effacer(rgba, boites, pad=4, passes=2, echelle=2, masque=None):
    """Efface (LaMa large, cuda) les rectangles boites=[(x0,y0,x1,y1)] ; garde l'alpha d'origine. Renvoie RGBA."""
    global _lama
    MIT = 'H:/outils-trad/manga-image-translator'
    if MIT not in sys.path: sys.path.insert(0, MIT)
    from manga_translator.inpainting import dispatch, prepare
    from manga_translator.config import Inpainter, InpainterConfig
    cwd = os.getcwd(); os.chdir(MIT)
    try:
        if not _lama: asyncio.run(prepare(Inpainter.lama_large, 'cuda')); _lama = True
        fond = Image.new('RGBA', rgba.size, (40, 40, 40, 255)); fond.alpha_composite(rgba)
        W, H = rgba.size; rgb = np.array(fond.convert('RGB').resize((W * echelle, H * echelle), Image.LANCZOS))
        m = np.zeros(rgb.shape[:2], np.uint8)
        for x0, y0, x1, y1 in boites: m[max(0, y0 - pad) * echelle:(y1 + pad) * echelle, max(0, x0 - pad) * echelle:(x1 + pad) * echelle] = 255
        if masque is not None:   # n'effacer que le texte (masque L de la taille de rgba), limite aux boites
            mm = np.array(masque.resize((W * echelle, H * echelle), Image.NEAREST)) > 0
            m = np.where(mm & (m > 0), 255, 0).astype(np.uint8)
        for _ in range(passes):
            rgb = asyncio.run(dispatch(Inpainter.lama_large, rgb, m, InpainterConfig(), 2048, 'cuda'))
        out = np.array(Image.fromarray(rgb).resize((W, H), Image.LANCZOS))
        m = np.array(Image.fromarray(m).resize((W, H), Image.NEAREST))
    finally: os.chdir(cwd)
    res = np.array(rgba).copy(); sel = m > 0; res[sel, :3] = out[sel]
    return Image.fromarray(res, 'RGBA')
