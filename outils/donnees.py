"""Loose data files of the game (data/.../utf8_jp_*.txt): body colours and drivers' car labels (car_color_info),
tuning parts (car_tuning_info), body parts and sets (car_parts_info, car_partsset_info, shop_parts_info), part makers, Project D missions
(utf8_MISSION_DATA.ini), events (EVENT_NAME_TABLE), rivals (RIVAL_DATA), texts after each area (AREA_CLEAR_TEXT, Shift-JIS).
  python -I outils/donnees.py poser --langue en|fr     -> writes the translated files into the game copy (originals kept in travail/orig)
  python -I outils/donnees.py retirer                  -> puts the originals back
Translations: traductions/donnees/*.tsv (id = md5 of the Japanese text, en, fr). Plain ASCII, no comma (the files are comma
separated), codes such as $u[2161] kept. The numbers of the files are never touched."""
import sys, os, csv, glob, hashlib, shutil, argparse, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE; J = commun.jeu(); ORIG = os.path.join(R, 'travail', 'orig'); TSV = sorted(glob.glob(os.path.join(R, 'traductions', 'donnees', '*.tsv')))
cle = lambda t: hashlib.md5(t.encode('utf-8')).hexdigest()[:6]
COLONNES = {'color': (0, 3, 5), 'tuning': (3, 4, 5, 6, 11), 'car_parts_': (1,), 'partsset': (1,), 'shop_parts': (3, 5), 'maker': (1,)}
INI = {'MISSION': r'Text0\d', 'AREA_CLEAR': r'Text0\d', 'RIVAL_DATA': r'Name|Team|SubTitle|Title', 'EVENT_NAME': r'\d+', 'COURSE_DATA': r'Name|DirName[01]'}
def champs(p, ligne):
    """Splits a line and gives the indexes of its texts: colour files (name, two driver labels), tuning files (part, effect in two lines,
    removed, label), parts (name), .ini files (value of the keys in INI)."""
    n = os.path.basename(p)
    if p.endswith('.ini'):
        c = re.split(r'(?<= = )', ligne, maxsplit=1); cles = next(v for k, v in INI.items() if k in n)
        return c, [1] if len(c) == 2 and re.match(r'\s*(%s) +=' % cles, ligne) and c[1].strip() and (not c[1].isascii() or re.match('(%[a-z])+', c[1])) else []
    c = ligne.split(',')
    if ligne.startswith('//') or len(c) < 7: return c, []
    return c, [k for k in next(v for x, v in COLONNES.items() if x in n) if k < len(c) and c[k].strip() and not c[k].isascii()]
def fichiers():
    d = os.path.join(J, 'data')
    L = [f for k in ('*_car_color', '*_car_tuning', '*_car_parts', '*_car_partsset', '*_shop_parts', 'parts_maker') for f in glob.glob(d + '/CAR/info_csv/utf8_jp_%s_info.txt' % k)]
    L += [d + '/GAME/' + f for f in ('utf8_MISSION_DATA.ini', 'utf8_jp_EVENT_NAME_TABLE.ini', 'utf8_jp_RIVAL_DATA.ini', 'AREA_CLEAR_TEXT.ini')]
    L.append(d + '/COURSE/utf8_jp_COURSE_DATA.ini')
    # the game also reads the Shift-JIS twin of each file (the race screen takes the rival's name from RIVAL_DATA.ini)
    return sorted(L + [x for x in (p.replace('utf8_jp_', '').replace('utf8_', '') for p in L if 'utf8_' in p) if os.path.exists(x)])
def codage(p): return 'utf-8' if os.path.basename(p).startswith('utf8_') else 'cp932'
def original(p):
    """Original content, saved once."""
    o = os.path.join(ORIG, os.path.relpath(p, J))
    if not os.path.exists(o): os.makedirs(os.path.dirname(o), exist_ok=True); shutil.copy2(p, o)
    return o
CODES = re.compile(r'\$u\[\w+\]|\$n|%[a-z]')
def poser(langue):
    T = {}
    for x in (x for t in TSV for x in csv.DictReader(open(t, encoding='utf-8'), delimiter='\t')):
        t = x[langue]
        if not t.isascii() or ';' in t: raise SystemExit('not allowed here: ' + t)
        T[x['id']] = t
    n = reste = 0; manque = set()
    for p in fichiers():
        s = open(original(p), encoding=codage(p), newline='').read(); out = []
        for l in s.split('\n'):
            fin = '\r' if l.endswith('\r') else ''; c, ks = champs(p, l[:len(l) - len(fin)])
            for k in ks:
                t = T.get(cle(c[k])) or T.get(cle(c[k].strip()))
                if t is None: reste += 1; manque.add(c[k]); continue
                if CODES.findall(c[k]) != CODES.findall(t): raise SystemExit('codes differ: ' + t)
                if ',' in t and not p.endswith('.ini'): raise SystemExit('no comma here: ' + t)
                c[k] = t; n += 1
            out.append(('' if p.endswith('.ini') else ',').join(c) + fin)
        open(p, 'w', encoding=codage(p), newline='').write('\n'.join(out))
    print(len(fichiers()), 'files,', n, 'texts written (%s),' % langue, reste, 'without translation', *sorted(manque)[:20])
def retirer():
    for p in fichiers(): shutil.copy2(original(p), p)
    print('originals put back')
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('action', choices=['poser', 'retirer']); a.add_argument('--langue', choices=['en', 'fr']); a = a.parse_args()
    if a.action == 'poser' and not a.langue: raise SystemExit('--langue en|fr')
    poser(a.langue) if a.action == 'poser' else retirer()
