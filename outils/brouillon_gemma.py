"""Brouillon complet EN + FR avec Gemma 4 26B-A4B (LM Studio), une requete par texte.
  python -I outils/brouillon_gemma.py [--lots exe,monologues] [--max N]
- remplace les lignes vides et les anciens brouillons (statut « brouillon » sans note gemma) ;
  ne touche jamais aux lignes fait / relu / doute / ignorer ;
- un texte japonais identique n'est traduit qu'une fois ;
- chaque lot est enregistre des qu'il est fini (reprise possible : les lots deja faits sont sautes) ;
- charge le modele seul au debut, le decharge toujours a la fin."""
import sys, os, csv, json, re, glob, time, subprocess, argparse, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE; LMS = os.path.expanduser('~/.lmstudio/bin/lms.exe'); MODELE = 'gemma-4-26b-a4b-it'
a = argparse.ArgumentParser(); a.add_argument('--lots', default='exe,monologues'); a.add_argument('--max', type=int, default=0)
a.add_argument('--fils', type=int, default=3); args = a.parse_args()
FMT = re.compile(r'%[-+ #0-9.]*[a-zA-Z]')
gloss = list(csv.DictReader(open(os.path.join(R, 'glossaire.tsv'), encoding='utf-8'), delimiter='\t'))
PERSOS = {'BUNTA': 'Bunta Fujiwara', 'TAKUMI': 'Takumi Fujiwara', 'KEISUKE': 'Keisuke Takahashi', 'RYOSUKE': 'Ryosuke Takahashi',
          'ITSUKI': 'Itsuki Takeuchi', 'IKETANI': 'Iketani', 'KENJI': 'Kenji', 'NAKAZATO': 'Takeshi Nakazato', 'SHINGO': 'Shingo Shoji',
          'KYOICHI': 'Kyoichi Sudo', 'SEIJI': 'Seiji Iwaki', 'WATARU': 'Wataru Akiyama', 'KYOKO': 'Kyoko Iwase', 'MAKO': 'Mako Sato',
          'SAYUKI': 'Sayuki', 'MINAGAWA': 'Hideo Minagawa', 'KUBO': 'Eiji Kubo', 'RIN': 'Rin Hojo', 'GOU': 'Go Hojo', 'TORU': 'Toru Suetsugu',
          'SAKAI': 'Smiley Sakai', 'SAKAMOTO': 'Sakamoto', 'HOSHINO': 'Kozo Hoshino', 'OKUYAMA': 'Hiroya Okuyama', 'KAI': 'Kai Kogashiwa',
          'TOMO': 'Tomoyuki Tachi', 'DAIKI': 'Daiki Ninomiya', 'NOBU': 'Nobuhiko Akiyama', 'KAWAI': 'Kawai', 'SHINIGAMI': 'Shinigami (Go Hojo)',
          'JOSHIMA': 'Toshiya Joshima', 'KENTA': 'Kenta Nakamura', 'MIKI': 'Miki', 'NATSUKI': 'Natsuki Mogi'}
def systeme(lang, locuteur):
    L = 'English' if lang == 'en' else 'French'
    g = '\n'.join('%s = %s' % (x['terme_jp'], x[lang]) for x in gloss)
    qui = ('This line is spoken by %s during a race (an in-race monologue or taunt).\n' % locuteur) if locuteur else ''
    return ("You translate text from the Japanese arcade racing game Initial D Arcade Stage 8 Infinity, based on the Initial D manga: "
            "street racers battle on Japanese mountain passes (touge).\n" + qui +
            "Translate into %s. Rules:\n- Output ONLY the translation, nothing else.\n"
            "- Keep printf codes (%%d %%s %%u %%02u %%ld...) exactly, in the same order. Keep the line breaks where they are.\n"
            "- Names in romaji. 走り/走る/走り屋 = driving/racing/street racer, never running.\n"
            "- Dialogue: casual, natural, like a manga translation; in French use tu between racers. UI: short and punchy.\n"
            "- Keep it about as long as needed, no longer.\nGlossary:\n%s" % (L, g))
def appel(texte, lang, locuteur):
    corps = dict(model=MODELE, temperature=0.2, max_tokens=400, reasoning_effort='none',
                 messages=[{'role': 'system', 'content': systeme(lang, locuteur)}, {'role': 'user', 'content': texte}])
    rq = urllib.request.Request('http://127.0.0.1:1234/v1/chat/completions', json.dumps(corps).encode(), {'Content-Type': 'application/json'})
    t = json.load(urllib.request.urlopen(rq, timeout=600))['choices'][0]['message']['content'] or ''
    return re.sub(r'<think>.*?</think>', '', t, flags=re.S).strip().strip('"')
def ascii(t):
    t = t.replace('\u0153', 'oe').replace('\u0152', 'OE').replace('\u2019', "'").replace('\u2018', "'").replace('\u2026', '...')
    t = t.replace('\u201c', '"').replace('\u201d', '"').replace('\u00ab', '"').replace('\u00bb', '"').replace('\u2014', '-').replace('\u2013', '-')
    t = t.replace('\uff01', '!').replace('\uff1f', '?').replace('\u00a0', ' ').replace('\u202f', ' ')
    return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
def traduire(jp, locuteur):
    out = []
    for lang in ('en', 'fr'):
        res = ''
        for essai in range(2):
            try: t = ascii(appel(jp, lang, locuteur))
            except Exception as e: t = ''
            if t and FMT.findall(jp) == FMT.findall(t): res = t; break
        out.append(res)
    return out
def lms(*x): return subprocess.run([LMS, *x], capture_output=True, text=True, encoding='utf-8', errors='replace')
FAIT = os.path.join(R, 'travail', 'brouillon_gemma_fait.txt')
deja = set(open(FAIT, encoding='utf-8').read().split()) if os.path.exists(FAIT) else set()
lots = []
for genre in args.lots.split(','):
    lots += sorted(glob.glob(os.path.join(R, 'extraits', genre, '*.tsv')))
print('dechargement :', lms('unload', '--all').stdout.strip()[:80])
try:
    r = lms('load', MODELE, '--context-length', '8192', '-y'); print('modele charge' if r.returncode == 0 else r.stderr[-300:], flush=True)
    t0 = time.time(); total = 0
    for p in lots:
        nom = os.path.relpath(p, os.path.join(R, 'extraits')).replace('\\', '/')
        if nom in deja: continue
        t = p.replace(os.sep + 'extraits' + os.sep, os.sep + 'traductions' + os.sep)
        src = list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
        tr = list(csv.DictReader(open(t, encoding='utf-8'), delimiter='\t'))
        a_faire = lambda l: l['statut'] == '' or (l['statut'] == 'brouillon' and 'gemma' not in l['note'])
        uniques = {}
        for s, l in zip(src, tr):
            if a_faire(l): uniques.setdefault(s['japonais'].strip(), s)
        cles = list(uniques)[:args.max or None]
        perso = PERSOS.get(os.path.basename(p)[:-4], os.path.basename(p)[:-4].title()) if 'monologues' in nom else ''
        with ThreadPoolExecutor(args.fils) as ex:
            res = dict(zip(cles, ex.map(lambda k: traduire(uniques[k]['japonais'], perso), cles)))
        ok = 0
        for s, l in zip(src, tr):
            r_ = res.get(s['japonais'].strip())
            if a_faire(l) and r_ and r_[0] and r_[1]:
                l.update(en=r_[0], fr=r_[1], statut='brouillon', note='gemma'); ok += 1
        with open(t, 'w', encoding='utf-8', newline='') as o:
            w = csv.DictWriter(o, fieldnames=['id', 'en', 'fr', 'statut', 'note'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(tr)
        total += len(cles)
        if not args.max:
            open(FAIT, 'a', encoding='utf-8').write(nom + '\n')
        print('%s : %d lignes, %d textes uniques | total %d en %.0f min' % (nom, ok, len(cles), total, (time.time() - t0) / 60), flush=True)
finally:
    print('dechargement final :', lms('unload', '--all').stdout.strip()[:80], flush=True)
