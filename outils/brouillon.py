"""Premier jet de traduction (en + fr) avec un modele local (serveur LM Studio, API compatible OpenAI).
  python -I outils/brouillon.py exe/exe_002 [--modele qwen/qwen3.5-9b] [--serveur http://127.0.0.1:1234]
Ne remplit que les lignes vides (statut vide) ; leur statut devient « brouillon », a relire.
Les codes %d/%s..., les sauts de ligne et l'absence d'accents sont verifies ; une ligne qui echoue reste vide."""
import sys, os, csv, json, re, argparse, unicodedata, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun
R = commun.RACINE
a = argparse.ArgumentParser(); a.add_argument('lot'); a.add_argument('--modele', default='qwen/qwen3.5-9b')
a.add_argument('--serveur', default='http://127.0.0.1:1234'); a.add_argument('--paquet', type=int, default=20)
a.add_argument('--max', type=int, default=0, help='limiter le nombre de lignes (essai)')
args = a.parse_args()
FMT = re.compile(r'%[-+ #0-9.]*[a-zA-Z]')
gloss = list(csv.DictReader(open(os.path.join(R, 'glossaire.tsv'), encoding='utf-8'), delimiter='\t'))
GLOSS = '\n'.join('%s = EN %s / FR %s' % (g['terme_jp'], g['en'], g['fr']) for g in gloss)
SYSTEME = """You translate Japanese UI and dialogue text from the arcade racing game Initial D Arcade Stage 8 Infinity (based on the Initial D manga) into English and French.
Rules:
- Keep printf codes (%d, %s, %u, %02u, %ld...) exactly, same order. Keep line breaks written as \\n where they are.
- Keep proper names in romaji (Takumi Fujiwara, Keisuke Takahashi, Akina, Myogi, Usui...), team names (SpeedStars, RedSuns, NightKids, Emperor), car names.
- Arcade style: short, punchy. Dialogue: casual, like the manga. Keep it about as short as the Japanese.
- French: NO accents at all (write e, a, c, u, o, i instead of accented letters; oe instead of the ligature). Plain ASCII only, in both languages. Use a space before ! ? : in French.
- Context: street racing on mountain passes (touge). 走る/走り/走り屋 = drive/driving/street racer (never "run"). 峠 = pass/touge, ダウンヒル = downhill, ヒルクライム = hillclimb, バトル = battle, 先行 = leading, 後追い = chasing, 公道最速伝説 = Legend of the Streets (FR: Legende des routes).
- Short labels with a slash (category/item) keep the slash: "Season/Pool".
- Use the glossary:
""" + GLOSS + """
Answer ONLY with a JSON array: [{"i": number, "en": "...", "fr": "..."}], one object per input line, same i."""
def ascii(t):
    t = t.replace('\u0153', 'oe').replace('\u0152', 'OE').replace('\u2019', "'").replace('\u2026', '...')
    return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
def appel(lignes):
    entree = '\n'.join(json.dumps({'i': i, 'jp': jp.replace('\n', '\\n')}, ensure_ascii=False) for i, jp in lignes)
    corps = dict(model=args.modele, temperature=0.2, max_tokens=4000, reasoning_effort='none',
                 messages=[{'role': 'system', 'content': SYSTEME}, {'role': 'user', 'content': entree}])
    rq = urllib.request.Request(args.serveur + '/v1/chat/completions', json.dumps(corps).encode(), {'Content-Type': 'application/json'})
    rep = json.load(urllib.request.urlopen(rq, timeout=600))['choices'][0]['message']['content']
    rep = re.sub(r'<think>.*?</think>', '', rep, flags=re.S)
    m = re.search(r'\[.*\]', rep, re.S)
    return {o['i']: o for o in json.loads(m.group())} if m else {}
src = list(csv.DictReader(open(os.path.join(R, 'extraits', args.lot + '.tsv'), encoding='utf-8'), delimiter='\t'))
p = os.path.join(R, 'traductions', args.lot + '.tsv')
tr = list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
# une seule demande par texte japonais distinct
vus = {}
for k, (s, t) in enumerate(zip(src, tr)):
    if not t['statut'] and s['japonais'].strip() not in vus: vus[s['japonais'].strip()] = k
todo = sorted(vus.values())[:args.max or None]
ok = ko = 0; resultats = {}
for d in range(0, len(todo), args.paquet):
    paquet = [(k, src[k]['japonais']) for k in todo[d:d + args.paquet]]
    try: rep = appel(paquet)
    except Exception as e: print('erreur', e); rep = {}
    for k, jp in paquet:
        o = rep.get(k)
        if not o: ko += 1; continue
        en, fr = ascii(str(o.get('en', ''))).replace('\\n', '\n'), ascii(str(o.get('fr', ''))).replace('\\n', '\n')
        if not en or not fr or any(FMT.findall(jp) != FMT.findall(x) for x in (en, fr)): ko += 1; continue
        resultats[jp.strip()] = (en, fr); ok += 1
    print('%s : %d/%d' % (args.lot, min(d + args.paquet, len(todo)), len(todo)), flush=True)
for s, t in zip(src, tr):
    if not t['statut'] and s['japonais'].strip() in resultats:
        t['en'], t['fr'] = resultats[s['japonais'].strip()]; t['statut'] = 'brouillon'
with open(p, 'w', encoding='utf-8', newline='') as o:
    w = csv.DictWriter(o, fieldnames=['id', 'en', 'fr', 'statut', 'note'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(tr)
print('fini :', ok, 'traduits,', ko, 'en echec (laisses vides)')
