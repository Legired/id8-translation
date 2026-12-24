"""Test de reperage (a lancer sur une COPIE du jeu, jamais sur une borne). Les originaux sont sauves dans travail/orig.
- exe : chaque texte japonais retenu est remplace par #<numero> (les %d, %s... sont gardes) ;
- monologues : chaque replique devient M<fichier>.<n> ;
- ecran d'avertissement (ADVmain010_warning) : bande 'ARCHIVE' dans ACROBATA.xaf, 'VRAC' dans data/ACROBATA.
La table des numeros est ecrite dans travail/test1_numeros.tsv."""
import sys, os, re, csv, struct, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exe, mlg, xaf, tex, commun
from PIL import Image, ImageDraw, ImageFont
J = commun.jeu(); T = os.path.join(commun.RACINE, 'travail'); os.makedirs(T, exist_ok=True)
def sauver(p):
    s = os.path.join(T, 'orig', os.path.relpath(p, J))
    if not os.path.exists(s):
        os.makedirs(os.path.dirname(s), exist_ok=True); shutil.copyfile(p, s)
    return s
# 1. exe
EXE = os.path.join(J, commun.config()['exe']); src = sauver(EXE)
d = open(src, 'rb').read()
cs = [c for c in exe.chaines(d) if c['refs'] and exe.est_texte(c['texte'])]
trad = {}
with open(os.path.join(T, 'test1_numeros.tsv'), 'w', encoding='utf-8', newline='') as o:
    w = csv.writer(o, delimiter='\t'); w.writerow(['numero', 'offset', 'japonais'])
    for k, c in enumerate(cs):
        fmt = ''.join(re.findall(r'%[-+ #0-9.]*[a-zA-Z]', c['texte']))
        t = '#%d%s' % (k, fmt)
        if len(t.encode()) > c['place']: t = t[:c['place']] if c['place'] else ''
        trad[c['off']] = t; w.writerow([k, '%x' % c['off'], c['texte']])
print('exe', exe.injecter(src, EXE, trad))
# 2. monologues
M = os.path.join(J, 'data', 'MONOLOGUE')
for i, f in enumerate(sorted(os.listdir(M))):
    p = os.path.join(M, f); s = sauver(p); r = mlg.lire(s)
    for n, x in enumerate(r):
        x['texte'] = 'M%d.%d' % (i, n)
        for b, y in enumerate(x['suite']): y['texte'] = 'M%d.%d.%d' % (i, n, b + 2)
    mlg.ecrire(p, r)
print('monologues', len(os.listdir(M)))
# 3. ecran d'avertissement
def marquer(donnees, mot, couleur):
    d = bytearray(donnees)
    for t in tex.textures(bytes(d)):
        if 'warning' not in t['nom'] or not t['fmt'].startswith('RGBA'): continue
        i = t['pos']; w, h = t['l'], t['h']
        im = Image.frombytes('RGBA', (w, h), bytes(d[i + 128:i + 128 + w * h * 4]), 'raw', 'BGRA')
        dr = ImageDraw.Draw(im); dr.rectangle([0, 0, w, h // 4], fill=couleur + (255,))
        dr.text((20, 10), mot, fill=(255, 255, 255, 255), font=ImageFont.truetype('arialbd.ttf', h // 6))
        d[i + 128:i + 128 + w * h * 4] = im.tobytes('raw', 'BGRA')
        print('marque', t['nom'], mot)
    return bytes(d)
CH = 'JP/ADVmain_n_D7.abr'
A = os.path.join(J, 'data', 'ACROBATA.xaf'); sa = sauver(A)
h, es = xaf.entrees(sa); cs2 = xaf.chemins(es); e = [e for e in es if cs2[e['i']] == CH][0]
xaf.remplacer(sa, A, {CH: marquer(xaf.lire_fichier(sa, e), 'ARCHIVE', (200, 0, 0))})
V = os.path.join(J, 'data', 'ACROBATA', CH); sv = sauver(V)
open(V, 'wb').write(marquer(open(sv, 'rb').read(), 'VRAC', (0, 0, 200)))
