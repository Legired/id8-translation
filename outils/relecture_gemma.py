"""Review pass on the translations (exe + monologues). Changes nothing in traductions/: it only lists suspect lines.
  python -I outils/relecture_gemma.py [--sans-gemma] [--max N]
1. Mechanical checks on every translated line: printf codes, non-ASCII (Shift-JIS files), too long for the byte budget,
   glossary term not used, empty en/fr.
2. Gemma 4 (LM Studio) reads the 'brouillon' lines in batches of 15 (Japanese + EN + FR) and flags mistranslations.
Writes travail/relecture.tsv (fichier, id, langue, type, probleme). Resumable (travail/relecture_fait.txt).
Loads the model alone at start, always unloads it at the end."""
import sys, os, csv, json, re, glob, time, subprocess, argparse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE; LMS = os.path.expanduser('~/.lmstudio/bin/lms.exe'); MODELE = 'gemma-4-26b-a4b-it'
a = argparse.ArgumentParser(); a.add_argument('--sans-gemma', action='store_true'); a.add_argument('--max', type=int, default=0)
args = a.parse_args()
FMT = re.compile(r'%[-+ #0-9.]*[a-zA-Z]')
SORTIE = os.path.join(R, 'travail', 'relecture.tsv'); FAIT = os.path.join(R, 'travail', 'relecture_fait.txt')
gloss = [g for g in csv.DictReader(open(os.path.join(R, 'glossaire.tsv'), encoding='utf-8'), delimiter='\t') if g['terme_jp'] and g['en']]


def fichiers():
    for genre in ('exe', 'monologues'):
        for p in sorted(glob.glob(os.path.join(R, 'extraits', genre, '*.tsv'))):
            t = p.replace(os.sep + 'extraits' + os.sep, os.sep + 'traductions' + os.sep)
            if os.path.exists(t):
                yield genre + '/' + os.path.basename(p), list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t')), \
                    {l['id']: l for l in csv.DictReader(open(t, encoding='utf-8'), delimiter='\t')}


def mecanique(nom, src, tr, w):
    n = 0
    for s in src:
        l = tr.get(s['id'])
        if not l or l['statut'] in ('ignorer', ''): continue
        jp = s['japonais']
        for lang in ('en', 'fr'):
            t = l[lang]; pb = []
            if not t.strip(): pb.append(('vide', 'no translation'))
            elif FMT.findall(jp) != FMT.findall(t): pb.append(('printf', '%s vs %s' % (FMT.findall(jp), FMT.findall(t))))
            if any(ord(c) > 126 for c in t): pb.append(('accent', 'non-ASCII character (Shift-JIS file)'))
            if s.get('octets') and len(t.encode('ascii', 'replace')) > 2 * int(s['octets']) and len(t) > 12:
                pb.append(('longueur', '%d chars for %s bytes' % (len(t), s['octets'])))
            for g in gloss:
                v = g[lang].strip(); alt = [x.strip().lower() for x in re.split(r'[/,]', v) if x.strip()]
                if g['terme_jp'] in jp and alt and not any(x in t.lower() for x in alt) and len(v) > 2:
                    pb.append(('glossaire', '%s should be %s' % (g['terme_jp'], v)))
            for k, d in pb:
                w.writerow([nom, s['id'], lang, k, d]); n += 1
    return n


def appel(lot):
    txt = '\n\n'.join('#%d\nJP: %s\nEN: %s\nFR: %s' % (i, j, e, f) for i, (j, e, f) in enumerate(lot))
    sysm = ("You review translations of the Japanese arcade racing game Initial D Arcade Stage 8 Infinity (Initial D manga: street racing "
            "on mountain passes). For each numbered item, check that EN and FR say the same thing as the Japanese, are natural, and keep "
            "names in romaji. French has no accents on purpose (game font limit): never report missing accents. Short arcade UI style is fine. "
            "Answer ONLY a JSON array of the items with a real problem: "
            '[{"n": <number>, "lang": "en"|"fr"|"both", "problem": "<short explanation>", "fix": "<corrected text>"}]. '
            "Answer [] if all are fine.")
    corps = dict(model=MODELE, temperature=0.1, max_tokens=1500, reasoning_effort='none',
                 messages=[{'role': 'system', 'content': sysm}, {'role': 'user', 'content': txt}])
    rq = urllib.request.Request('http://127.0.0.1:1234/v1/chat/completions', json.dumps(corps).encode(), {'Content-Type': 'application/json'})
    t = json.load(urllib.request.urlopen(rq, timeout=900))['choices'][0]['message']['content'] or ''
    m = re.search(r'\[.*\]', re.sub(r'<think>.*?</think>', '', t, flags=re.S), re.S)
    return json.loads(m.group(0)) if m else []


def lms(*x): return subprocess.run([LMS, *x], capture_output=True, text=True, encoding='utf-8', errors='replace')


if __name__ == '__main__':
    deja = set(open(FAIT, encoding='utf-8').read().split()) if os.path.exists(FAIT) else set()
    neuf = not os.path.exists(SORTIE)
    o = open(SORTIE, 'a', encoding='utf-8', newline=''); w = csv.writer(o, delimiter='\t', lineterminator='\n')
    if neuf: w.writerow(['fichier', 'id', 'langue', 'type', 'probleme'])
    tous = list(fichiers())
    if 'mecanique' not in deja:
        n = sum(mecanique(nom, src, tr, w) for nom, src, tr in tous); o.flush()
        open(FAIT, 'a', encoding='utf-8').write('mecanique\n'); print('controles mecaniques :', n, 'problemes', flush=True)
    if args.sans_gemma: sys.exit()
    print('dechargement :', lms('unload', '--all').stdout.strip()[:80], flush=True)
    try:
        r = lms('load', MODELE, '--context-length', '8192', '-y'); print('modele charge' if r.returncode == 0 else r.stderr[-300:], flush=True)
        t0 = time.time(); total = 0
        for nom, src, tr in tous:
            if nom in deja: continue
            vus = {}
            for s in src:
                l = tr.get(s['id'])
                if l and l['statut'] == 'brouillon' and l['en'] and l['fr']: vus.setdefault(s['japonais'].strip(), (s['id'], l['en'], l['fr']))
            items = list(vus.items())[:args.max or None]
            for i in range(0, len(items), 15):
                lot = items[i:i + 15]
                try: res = appel([(j, e, f) for j, (_, e, f) in lot])
                except Exception as ex: res = []; print('  erreur', ex, flush=True)
                for x in res if isinstance(res, list) else []:
                    try:
                        k = int(x['n']); w.writerow([nom, lot[k][1][0], x.get('lang', ''), 'gemma', '%s | fix: %s' % (x.get('problem', ''), x.get('fix', ''))])
                    except Exception: pass
                o.flush()
            total += len(items)
            if not args.max: open(FAIT, 'a', encoding='utf-8').write(nom + '\n')
            print('%s : %d textes | total %d en %.0f min' % (nom, len(items), total, (time.time() - t0) / 60), flush=True)
    finally:
        print('dechargement final :', lms('unload', '--all').stdout.strip()[:80], flush=True)
