"""Textes UTF-16 de l'exe (astuces, evenements, boutique...) : exe.py ne voit que le Shift-JIS.
  python -I outils/exe16.py extraire   -> extraits/exe16/exe16.tsv (japonais, local) + traductions/exe16/exe16.tsv (complete, sans rien effacer)
La pose se fait par construire.py. Un texte trop long va dans une section .trad16 ; ses references sont corrigees si elles sont
sures (push / mov du code, mot aligne des donnees), sinon il doit tenir sur place."""
import sys, os, re, csv, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun, exe
from textes_abr import lire, PRETS
R = commun.RACINE; EX = os.path.join(R, 'extraits', 'exe16', 'exe16.tsv'); TR = os.path.join(R, 'traductions', 'exe16', 'exe16.tsv')
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff]'); KANA = re.compile('[\u3041-\u30fa]|現在'); PRINTF = re.compile(r'%[-0-9.]*l*[a-zA-Z]|\$[a-z](?:\[[^\]]*\])?')
def japonais(s):
    """Japonais et pas chinois ni bruit : au moins un kana, et tout existe en cp932 (les mots tout en kanji, « 全国大会 », viennent de la liste des traductions)."""
    try: s.encode('cp932')
    except UnicodeEncodeError: return False
    return len(JP.findall(s)) >= 2 and bool(KANA.search(s))
def references(d, offs):
    base, secs, _, _ = exe.pe(d); refs = {exe.off2va(base, secs, o): [] for o in offs}
    for s in secs:
        if s['nom'] not in ('.text', '.rdata', '.data'): continue
        for dep in range(4):
            seg = d[s['raw'] + dep:s['raw'] + s['rsz']]; seg = seg[:len(seg) // 4 * 4]
            for k, (v,) in enumerate(struct.iter_unpack('<I', seg)):
                if v in refs: refs[v].append(s['raw'] + dep + 4 * k)
    return {o: refs[exe.off2va(base, secs, o)] for o in offs}
def sure(d, r, secs, base):
    """Reference qu'on peut corriger : push / mov imm32 dans le code, ou mot aligne de .rdata / .data egal a l'adresse du texte (tables de
    pointeurs, fiches de 0x78 octets des messages). Dans le code, les memes quatre octets a cheval sur deux instructions ne comptent pas."""
    S = {s['nom']: s for s in secs}; t = S['.text']
    if t['raw'] <= r < t['raw'] + t['rsz']:
        return d[r - 1] in exe.OPCODES or d[r - 2] == 0xC7 or (d[r - 3] == 0xC7 and d[r - 2] in (0x45, 0x46, 0x47, 0x43, 0x41)) or d[r - 4:r - 1] == b'\xc7\x44\x24' or d[r - 7:r - 4] == b'\xc7\x84\x24' or d[r - 6:r - 4] in (b'\xc7\x85', b'\xc7\x05', b'\xc7\x86')
    return r % 4 == 0 and any(S[n]['raw'] <= r < S[n]['raw'] + S[n]['rsz'] for n in ('.rdata', '.data'))
def relever(d, plus=()):
    """Vraies chaines : alignees sur 4 octets, precedees d'un zero, japonaises et referencees. plus : offsets a prendre sans test de kana
    (mots tout en kanji, reperes a la main : le japonais et le chinois y sont impossibles a distinguer)."""
    c = {}; base, secs, _, _ = exe.pe(d)
    for s in secs:
        if s['nom'] not in ('.rdata', '.data'): continue
        a = s['raw']; b = a + s['rsz']; o = a
        while o < b - 4:
            if d[o:o + 2] != b'\0\0' and (o == a or d[o - 2:o] == b'\0\0'):
                e = o
                while e < b and d[e:e + 2] != b'\0\0': e += 2
                t = d[o:e].decode('utf-16-le', 'replace')
                if '\ufffd' not in t and (o in plus or japonais(t)): c[o] = (t, ((e - o) // 2 + 2) // 2 * 2 - 1)
                o = e
            o = o + 4 - o % 4
    r = references(d, c); return {o: (t, p, r[o]) for o, (t, p) in c.items() if r[o]}
def extraire():
    src = os.path.join(R, 'travail', 'orig', commun.config()['exe']); src = src if os.path.exists(src) else os.path.join(commun.jeu(), commun.config()['exe'])
    c = relever(open(src, 'rb').read(), {int(l['id'], 16) for l in lire(TR)} if os.path.exists(TR) else ())
    for p in (EX, TR): os.makedirs(os.path.dirname(p), exist_ok=True)
    ligne = lambda v: '\t'.join(v) + '\n'
    with open(EX, 'w', encoding='utf-8', newline='') as o:
        o.write(ligne(['id', 'place', 'japonais'])); [o.write(ligne(['%x' % k, str(p), t.replace('\n', '\\n').replace('\t', '\\t').replace('\r', '\\r')])) for k, (t, p, r) in sorted(c.items())]
    a = {l['id']: l for l in lire(TR)}; cols = ['id', 'en', 'fr', 'statut', 'note']
    with open(TR, 'w', encoding='utf-8', newline='') as o:
        o.write(ligne(cols)); [o.write(ligne(['%x' % k] + [a.get('%x' % k, {}).get(x) or '' for x in cols[1:]])) for k in sorted(c)]
    print(len(c), 'textes')
def injecter(chemin, langue, statuts=PRETS):
    """Pose les traductions dans l'exe deja construit (chemin). Les offsets sont ceux de l'original : construire.py n'y deplace rien."""
    trad = {int(l['id'], 16): l[langue].replace('\\n', '\n') for l in lire(TR) if l['statut'] in statuts and l[langue]}
    d = bytearray(open(chemin, 'rb').read()); jp = {int(l['id'], 16): l for l in lire(EX)}; refs = references(bytes(d), trad); dehors = []; rap = dict(sur_place=0, deplaces=0)
    base, secs, _, _ = exe.pe(d)
    for o, t in trad.items():
        s = jp[o]['japonais'].replace('\\n', '\n').replace('\\t', '\t').replace('\\r', '\r'); n = int(jp[o]['place'])
        if d[o:o + 2 * len(s)] != s.encode('utf-16-le'): raise SystemExit('%x : ce n\'est pas le texte attendu' % o)
        if PRINTF.findall(t) != PRINTF.findall(s): raise SystemExit('%x : codes differents' % o)
        if not t.isascii(): raise SystemExit('%x : caractere non ASCII' % o)
        if s.endswith(' ') and not t.endswith(' '): t += ' '
        if len(t) <= n: d[o:o + 2 * n + 2] = t.encode('utf-16-le').ljust(2 * n + 2, b'\0'); rap['sur_place'] += 1; continue
        refs[o] = [r for r in refs[o] if sure(d, r, secs, base)]      # le texte d'origine reste en place : une reference manquee montre le japonais, sans plus
        if not refs[o]: print('%x : %d caracteres au plus (aucune reference sure), laisse en japonais' % (o, n)); rap['laisses'] = rap.get('laisses', 0) + 1; continue
        dehors.append((o, t.encode('utf-16-le') + b'\0\0'))
    if dehors:
        d, raw, va = exe.ajouter_section(bytes(d), '.trad16', sum(len(b) for _, b in dehors)); p = 0
        for o, b in dehors:
            d[raw + p:raw + p + len(b)] = b
            for r in refs[o]: struct.pack_into('<I', d, r, va + p)
            p += len(b); rap['deplaces'] += 1
    open(chemin, 'wb').write(d); return rap
if __name__ == '__main__': {'extraire': extraire}[sys.argv[1]]()
