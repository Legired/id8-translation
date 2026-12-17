"""Banc d'essai d'un modele local sur travail/banc/phrases.tsv (EN + FR).
  python -I outils/banc.py <identifiant LM Studio> <etiquette> [--style generique|hymt]
Charge le modele seul (decharge tout avant), traduit, mesure, puis decharge toujours le modele."""
import sys, os, csv, json, time, re, subprocess, argparse, unicodedata, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LMS = os.path.expanduser('~/.lmstudio/bin/lms.exe')
a = argparse.ArgumentParser(); a.add_argument('modele'); a.add_argument('etiquette')
a.add_argument('--style', default='generique'); a.add_argument('--contexte', default='4096'); args = a.parse_args()
FMT = re.compile(r'%[-+ #0-9.]*[a-zA-Z]')
LANGUE = {'en': 'English', 'fr': 'French'}
REGLES = ("You translate text from the Japanese arcade racing game Initial D Arcade Stage 8 Infinity (Initial D manga: "
          "street racing on mountain passes). Translate into {L}. Keep printf codes like %d %s %u exactly. Keep line breaks. "
          "Keep names in romaji (Takumi, Keisuke, Ryosuke, Bunta, Akina, Myogi...). 走り/走る = driving/racing, never running. "
          "Casual manga tone for dialogue, short and punchy for UI. Output ONLY the translation.")
CONTEXTE = ("Initial D Arcade Stage 8 Infinity, an arcade racing game based on the Initial D manga: street racers battle on "
            "Japanese mountain passes (touge). Lines are UI messages or short taunts spoken by rivals during a race, in a casual manga tone.")
GLOSS_PLAMO = [('走り屋', 'street racer', 'pilote de rue'), ('走り', 'driving', 'conduite'), ('公道最速伝説', 'Legend of the Streets', 'Legende des routes'),
               ('東堂塾', 'Todo School', 'ecole Todo'), ('啓介', 'Keisuke', 'Keisuke'), ('涼介', 'Ryosuke', 'Ryosuke'), ('拓海', 'Takumi', 'Takumi'),
               ('入賞', 'prize', 'prix'), ('ランクイン', 'get ranked', 'etre classe'), ('予選通過', 'qualify', 'se qualifier')]
def lms(*x):
    return subprocess.run([LMS, *x], capture_output=True, text=True, encoding='utf-8', errors='replace')
def appel(texte, lang):
    if args.style == 'hymt':
        msgs = [{'role': 'user', 'content': 'Translate the following segment into %s, without additional explanation.\n\n%s' % (LANGUE[lang], texte)}]
    elif args.style == 'plamo':
        g = '\n'.join('glossary=%s => %s' % (j, e if lang == 'en' else f) for j, e, f in GLOSS_PLAMO)
        sysm = '[plamo-translate]\ntarget_lang=%s\nsource_lang=ja\n%s\n---\n%s' % (lang, g, CONTEXTE)
        msgs = [{'role': 'system', 'content': sysm}, {'role': 'user', 'content': texte}]
    else:
        msgs = [{'role': 'system', 'content': REGLES.format(L=LANGUE[lang])}, {'role': 'user', 'content': texte}]
    corps = dict(model=args.modele, temperature=0.2, max_tokens=400, reasoning_effort='none', messages=msgs)
    if args.style == 'plamo': corps.update(temperature=0, stop=['<|plamo:tag|>', '<|plamo:bos|>'])
    rq = urllib.request.Request('http://127.0.0.1:1234/v1/chat/completions', json.dumps(corps).encode(), {'Content-Type': 'application/json'})
    r = json.load(urllib.request.urlopen(rq, timeout=300))
    t = re.sub(r'<think>.*?</think>', '', r['choices'][0]['message']['content'] or '', flags=re.S).strip()
    return t, r.get('usage', {}).get('completion_tokens', 0)
phrases = list(csv.DictReader(open(os.path.join(R, 'travail', 'banc', 'phrases.tsv'), encoding='utf-8'), delimiter='\t'))
print('dechargement de tout modele :', lms('unload', '--all').stdout.strip())
sortie = os.path.join(R, 'travail', 'banc', args.etiquette + '.tsv'); jetons = 0; codes_faux = 0
try:
    t0 = time.time(); r = lms('load', args.modele, '--context-length', args.contexte, '-y')
    print('chargement (%.0f s) :' % (time.time() - t0), re.sub(r'[^\x20-\x7e\n]', '', r.stdout + r.stderr).strip()[-300:])
    t0 = time.time()
    with open(sortie, 'w', encoding='utf-8', newline='') as o:
        w = csv.writer(o, delimiter='\t', lineterminator='\n'); w.writerow(['n', 'en', 'fr'])
        for k, p in enumerate(phrases):
            res = []
            for lang in ('en', 'fr'):
                try: t, n = appel(p['japonais'], lang)
                except Exception as e: t, n = '<<erreur %s>>' % e, 0
                jetons += n; res.append(t)
                if FMT.findall(p['japonais']) != FMT.findall(t): codes_faux += 1
            w.writerow([p['n'], *res])
            if k % 25 == 0: print(k, '/', len(phrases), flush=True)
    duree = time.time() - t0
    print('RESULTAT %s : %.0f s pour %d phrases x 2 langues, %.1f jetons/s, codes %% faux : %d'
          % (args.etiquette, duree, len(phrases), jetons / max(duree, 1), codes_faux))
finally:
    print('dechargement :', lms('unload', '--all').stdout.strip())
