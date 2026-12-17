"""Chemins communs : le dossier du jeu (copie japonaise d'origine) est lu dans config.json, a la racine du depot."""
import json, os
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def config():
    p = os.path.join(RACINE, 'config.json')
    if not os.path.exists(p):
        raise SystemExit('config.json manquant : copiez config.example.json en config.json et indiquez le dossier du jeu.')
    return json.load(open(p, encoding='utf-8'))
def jeu():
    return config()['jeu']
