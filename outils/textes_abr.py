"""Textes UTF-8 ranges dans les ecrans .abr / .efo (tables RuhunaTextTable) : avertissement du volant, aide de la licence...
  python -I outils/textes_abr.py extraire   -> extraits/abr/textes.tsv (japonais, local) + traductions/abr/textes.tsv (complete, sans rien effacer)
La pose se fait avec les images : injecter_images.py appelle poser() sur chaque ecran.
Table : u32 A, u32 B, u32 n, n x [u32 id, u16 longueur avec le 0 final, texte], puis valeurs par defaut et nom. B = 4 + entrees,
A = tout ce qui suit. Le bloc YABX garde sa taille (zeros a la fin) : rien ne bouge dans le reste du fichier.
Traduction '(vide)' = ligne volontairement vide (le jeu affiche deja l'anglais en dessous). Pas d'accents : glyphes non verifies."""
import sys, os, re, csv, struct, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE; EX = os.path.join(R, 'extraits', 'abr', 'textes.tsv'); TR = os.path.join(R, 'traductions', 'abr', 'textes.tsv')
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff]'); CODE = re.compile(r'\$[a-z](?:\[[^\]]*\])?')
LATIN = ('INSERT COIN(S)', 'INSERT MORE COIN(S)', '2 CREDIT(S) TO START', 'PRESS START BUTTON', 'FREE PLAY', 'SWIPE CARD TO PLAY', 'EXIT')      # anglais dans l'original, traduit en francais
PRETS = ('fait', 'doute', 'relu', 'brouillon')
def cle(s): return hashlib.sha1(s.encode('utf-8')).hexdigest()[:10]
def tables(d):
    """[(debut du texte, fin du bloc, [(id, octets)], suite)] de chaque table du fichier."""
    out = []; i = 0
    while (i := d.find(b'YABX', i)) >= 0:
        fin = i + 16 + struct.unpack_from('<I', d, i + 8)[0]
        if b'RuhunaTextTable' in d[i:i + 80]:
            q = d.index(b'_strName\0', i, fin) + 20; A, B, n = struct.unpack_from('<III', d, q); o = q + 12; T = []
            for _ in range(n): k, l = struct.unpack_from('<IH', d, o); T.append((k, d[o + 6:o + 6 + l])); o += 6 + l
            if o != q + 8 + B or any(d[q + 4 + A:fin]): raise ValueError('table inattendue a %x' % i)
            out.append((q, fin, T, d[o:q + 4 + A]))
        i += 4
    return out
def ecrire(T, suite):
    e = b''.join(struct.pack('<IH', k, len(t)) + t for k, t in T); c = struct.pack('<II', 4 + len(e), len(T)) + e + suite
    return struct.pack('<I', len(c)) + c
def poser(d, trad):
    """Remplace les textes connus de trad {japonais: traduction}. Renvoie (octets de meme taille, nombre de lignes changees)."""
    d = bytearray(d); n = 0
    for q, fin, T, suite in tables(bytes(d)):
        N = []
        for k, t in T:
            s = t[:-1].decode('utf-8')
            if s in trad: t = trad[s].encode('utf-8') + b'\0' if trad[s] else b''; n += 1
            N.append((k, t))
        b = ecrire(N, suite)
        if len(b) > fin - q: raise SystemExit('textes trop longs pour le bloc : %d octets de trop' % (len(b) - fin + q))
        d[q:fin] = b.ljust(fin - q, b'\0')
    return bytes(d), n
def lire(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)) if os.path.exists(p) else []
def traductions(langue):
    """{japonais: texte} ; controle les codes de mise en page et les caracteres."""
    jp = {l['id']: l['japonais'].replace('\\n', '\n') for l in lire(EX)}; out = {}
    for l in lire(TR):
        t = l[langue].replace('\\n', '\n')
        if l['statut'] not in PRETS or not t: continue
        s = jp[l['id']]
        if t == '(vide)': out[s] = ''; continue
        if CODE.findall(t) != CODE.findall(s): raise SystemExit('codes differents : %s %s' % (l['id'], t))
        if not t.isascii(): raise SystemExit('caractere non ASCII : %s %s' % (l['id'], t))
        out[s] = t
    return out
def extraire():
    import images
    vus = {}
    for c, (p, e) in sorted(images.fichiers_jp().items()):
        for q, fin, T, suite in tables(d := images.lire(p, e)):
            if d[q:q + 4 + struct.unpack_from('<I', d, q)[0]] != ecrire(T, suite): raise SystemExit('aller-retour faux : ' + c)
            for k, t in T:
                s = t[:-1].decode('utf-8')
                if JP.search(s) or s in LATIN or ('$' in s and re.search('[a-z]{4}', CODE.sub('', s))): vus.setdefault(s, []).append(c)
    for p in (EX, TR): os.makedirs(os.path.dirname(p), exist_ok=True)
    ligne = lambda v: '\t'.join(v) + '\n'
    with open(EX, 'w', encoding='utf-8', newline='') as o:
        o.write(ligne(['id', 'ecrans', 'japonais'])); [o.write(ligne([cle(s), ' '.join(sorted({os.path.basename(c)[:-4] for c in cs})), s.replace('\n', '\\n')])) for s, cs in vus.items()]
    a = {l['id']: l for l in lire(TR)}; cols = ['id', 'en', 'fr', 'statut', 'note']
    with open(TR, 'w', encoding='utf-8', newline='') as o:
        o.write(ligne(cols)); [o.write(ligne([cle(s)] + [a.get(cle(s), {}).get(c) or '' for c in cols[1:]])) for s in vus]
    print(len(vus), 'textes')
if __name__ == '__main__': {'extraire': extraire}[sys.argv[1]]()
