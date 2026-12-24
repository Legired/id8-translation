"""Textes Shift-JIS de l'exe d'ID8 (PE 32 bits).
Une chaine n'est retenue que si son adresse (VA) apparait comme valeur 32 bits ailleurs dans l'exe :
ca elimine le bruit (donnees binaires qui ressemblent a du Shift-JIS) et donne les references a corriger
si la traduction ne tient pas en place."""
import os, struct, re, sys, csv, collections
def pe(d):
    e = struct.unpack_from('<I', d, 0x3C)[0]
    nsec = struct.unpack_from('<H', d, e + 6)[0]; opt = struct.unpack_from('<H', d, e + 20)[0]
    base = struct.unpack_from('<I', d, e + 24 + 28)[0]
    secs = []
    for k in range(nsec):
        s = e + 24 + opt + 40 * k
        nom = d[s:s + 8].rstrip(b'\0').decode()
        vsz, va, rsz, raw = struct.unpack_from('<IIII', d, s + 8)
        secs.append(dict(nom=nom, va=va, vsz=vsz, raw=raw, rsz=rsz, car=struct.unpack_from('<I', d, s + 36)[0]))
    return base, secs, e, opt
def off2va(base, secs, o):
    for s in secs:
        if s['raw'] <= o < s['raw'] + s['rsz']: return base + s['va'] + o - s['raw']
SJ = rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\x20-\x7e\t\n\r]|[\xa1-\xdf])+\x00'
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff00-\uffef]')
def chaines(d, plus=()):
    """plus : offsets a prendre meme sans japonais (textes anglais du jeu traduits en francais : traductions/exe/exe_latin.tsv)."""
    base, secs, _, _ = pe(d)
    refs = collections.defaultdict(list)
    for s in secs:
        if s['nom'] in ('.text',):
            seg = d[s['raw']:s['raw'] + s['rsz']]
            for k in range(len(seg) - 3):
                v = struct.unpack_from('<I', seg, k)[0]
                refs[v].append(s['raw'] + k)
    for s in secs:
        if s['nom'] not in ('.rdata', '.data'): continue
        seg = d[s['raw']:s['raw'] + s['rsz']]
        for k in range(len(seg) - 3):
            refs[struct.unpack_from('<I', seg, k)[0]].append(s['raw'] + k)
    out = []
    for s in secs:
        if s['nom'] not in ('.rdata', '.data'): continue
        for m in re.finditer(SJ, d[s['raw']:s['raw'] + s['rsz']]):
            o = s['raw'] + m.start(); b = m.group()[:-1]
            if off2va(base, secs, o) not in refs:   # 1 a 3 octets de bruit colles devant une vraie chaine (alignee sur 4)
                k = -o % 4
                if k and len(b) > k + 3 and off2va(base, secs, o + k) in refs: o += k; b = b[k:]
            try: t = b.decode('cp932')
            except UnicodeDecodeError: continue
            if not JP.search(t) and o not in plus: continue
            va = off2va(base, secs, o)
            # place sure : la chaine, son 0 final et le bourrage jusqu'au multiple de 4 suivant.
            # Les autres zeros qui suivent peuvent appartenir a d'autres donnees : on n'y touche pas.
            fin = o + len(b)
            while fin < len(d) and d[fin] == 0: fin += 1
            aligne = o + (len(b) + 1 + 3) // 4 * 4
            out.append(dict(off=o, va=va, texte=t, place=min(fin, aligne) - o - 1, refs=refs.get(va, [])))
    return out
if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    cs = chaines(d)
    ref = [c for c in cs if c['refs']]
    print('chaines japonaises', len(cs), 'dont referencees', len(ref), 'uniques', len({c['texte'] for c in ref}),
          'caracteres', sum(len(t) for t in {c['texte'] for c in ref}))
    if len(sys.argv) > 2:
        with open(sys.argv[2], 'w', encoding='utf-8', newline='') as o:
            w = csv.writer(o, delimiter='\t'); w.writerow(['offset', 'place', 'refs', 'japonais'])
            for c in ref: w.writerow(['%x' % c['off'], c['place'], len(c['refs']), c['texte']])

PLEIN = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def est_texte(t):
    """Vrai texte de jeu : au moins 2 caracteres japonais pleine chasse, et pas une majorite de demi-chasse."""
    pleins = len(PLEIN.findall(t)); demi = len(re.findall('[\uff61-\uff9f]', t))
    return pleins >= 2 and demi <= pleins

# zone de .data ou le compilateur a range les tables fixes : dialogues (0xe1f..-0xe22..), succes, boutique, titres (0xe56..-0xe5a..).
# Une ligne de dialogue isolee n'a qu'un seul pointeur voisin : sans cette exception elle restait en japonais.
TABLES = (0xe1f000, 0xe5b000)
def pointeur_de_table(d, r, base):
    """Une reference dans les donnees n'est retenue que si elle est alignee sur 4 octets et entouree
    d'au moins deux autres valeurs qui pointent dans l'image : c'est alors une vraie table de pointeurs,
    et pas une coincidence au milieu d'un texte ou d'une structure (le jeu plantait sinon)."""
    if r % 4: return False
    fin = base + 0x2000000
    if TABLES[0] <= r < TABLES[1]: return True
    voisins = sum(base + 0x1000 <= struct.unpack_from('<I', d, r + k)[0] < fin for k in (-8, -4, 4, 8))
    return voisins >= 2

def ref_code(d, r):
    """push / mov reg, imm32 / mov [memoire], imm32 (avec ou sans deplacement) ; pas les lectures directes de la chaine (copies en ligne)."""
    if d[r - 1] in OPCODES or d[r - 2] == 0xC7: return True
    if d[r - 4] == 0xC7 and d[r - 3] == 0x44: return True                     # mov [esp+x], imm32
    if d[r - 7] == 0xC7 and d[r - 6] == 0x84: return True                     # mov [esp+xxxx], imm32
    if d[r - 3] == 0xC7 and 0x40 <= d[r - 2] < 0x48 and d[r - 2] != 0x44: return True   # mov [reg+x], imm32
    return d[r - 6] == 0xC7 and (d[r - 5] == 5 or 0x80 <= d[r - 5] < 0x88 and d[r - 5] != 0x84)
def cibles_internes(d, infos, base, text):
    """{offset d'une chaine: plus petite distance visee par un autre pointeur a l'interieur de la chaine ou de son remplissage} : le compilateur
    reutilise le zero final d'une chaine comme chaine vide ; un texte plus long ecrit sur place apparaitrait a cet endroit."""
    vus = set(struct.unpack_from('<%dI' % ((TABLES[1] - TABLES[0]) // 4), d, TABLES[0]))
    for m in re.finditer(rb'(?s)(?=[\x68\xb8-\xbf](....))', bytes(d[text['raw']:text['raw'] + text['rsz']])): vus.add(struct.unpack('<I', m.group(1))[0])
    return {o: min(k for k in range(1, c['place'] + 1) if base + o + k in vus) for o, c in infos.items() if any(base + o + k in vus for k in range(1, c['place'] + 1))}

OPCODES = {0x68, 0xB8, 0xB9, 0xBA, 0xBB, 0xBC, 0xBD, 0xBE, 0xBF}
def ajouter_section(d, nom, taille):
    """Ajoute une section lisible a la fin de l'image ; renvoie (d, offset fichier, VA)."""
    d = bytearray(d)
    base, secs, e, opt = pe(d)
    falign = struct.unpack_from('<I', d, e + 24 + 36)[0]; salign = struct.unpack_from('<I', d, e + 24 + 32)[0]
    nsec = len(secs); h = e + 24 + opt + 40 * nsec
    assert not any(d[h:h + 40]), 'pas de place pour un en-tete de section'
    der = secs[-1]
    va = (der['va'] + der['vsz'] + salign - 1) // salign * salign
    raw = (len(d) + falign - 1) // falign * falign
    rsz = (taille + falign - 1) // falign * falign
    d[h:h + 40] = nom.encode().ljust(8, b'\0') + struct.pack('<IIIIIIHHI', taille, va, rsz, raw, 0, 0, 0, 0, 0x40000040)
    struct.pack_into('<H', d, e + 6, nsec + 1)
    struct.pack_into('<I', d, e + 24 + 56, (va + taille + salign - 1) // salign * salign)
    d += b'\0' * (raw + rsz - len(d))
    return d, raw, base + va

def injecter(src, dst, traductions, codage='cp932', deplacer=True, refs_donnees=True):
    """traductions : {offset de la chaine japonaise: texte}. Sur place si ca tient, sinon dans une
    section .trad ajoutee, et les references (push / mov imm32 dans .text, pointeurs dans les donnees) sont corrigees."""
    d = bytearray(open(src, 'rb').read())
    infos = {c['off']: c for c in chaines(bytes(d), traductions) if c['refs']}
    base, secs, _, _ = pe(d); text = [s for s in secs if s['nom'] == '.text'][0]; internes = cibles_internes(d, infos, base, text)
    dehors = []
    for off, t in traductions.items():
        b = t.encode(codage); c = infos[off]
        if len(b) <= internes.get(off, c['place']):
            d[off:off + c['place'] + 1] = b + b'\0' * (c['place'] + 1 - len(b))
        else:
            dehors.append((c, b))
    rapport = dict(sur_place=len(traductions) - len(dehors), deplacees=len(dehors), refs=0, refs_douteuses=0)
    if dehors and deplacer:
        taille = sum(len(b) + 1 for _, b in dehors)
        d, raw, va = ajouter_section(bytes(d), '.trad', taille)
        base, secs, _, _ = pe(d); text = [s for s in secs if s['nom'] == '.text'][0]
        p = 0
        for c, b in dehors:
            d[raw + p:raw + p + len(b)] = b
            faites = rapport['refs']
            for r in c['refs']:
                dans_code = text['raw'] <= r < text['raw'] + text['rsz']
                if dans_code and not ref_code(d, r):
                    rapport['refs_douteuses'] += 1; continue
                if not dans_code and (not refs_donnees or (callable(refs_donnees) and not refs_donnees(c['off'], r))):
                    rapport['refs_douteuses'] += 1; continue
                if not dans_code and not pointeur_de_table(d, r, base):
                    rapport['refs_douteuses'] += 1; continue
                if not dans_code and os.environ.get('ID8_DUMP'):
                    open(os.environ['ID8_DUMP'], 'a').write('%x\n' % r)
                struct.pack_into('<I', d, r, va + p); rapport['refs'] += 1
            if rapport['refs'] == faites: rapport.setdefault('sans_ref', []).append('%x' % c['off'])
            p += len(b) + 1
    open(dst, 'wb').write(d)
    return rapport
