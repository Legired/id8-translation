"""Assemble les zips a telecharger (installateur + differences), un par jeu et par langue.
  python -X utf8 paquets.py id7 fr traduction.dat dossier_de_sortie
Refuse tout .exe ou fichier de jeu entier dans le zip."""
import sys, os, zipfile
jeu, langue, dat, sortie = sys.argv[1:]; ICI = os.path.dirname(os.path.abspath(__file__)); nom = 'InitialD%s-%s' % (jeu[2:], langue.upper())
with zipfile.ZipFile(dat) as z:
    tete = z.read('manifeste.txt').decode('utf-8').split('\n')[0].split('\t')
if tete != ['jeu', jeu, langue]: raise SystemExit('traduction.dat est pour %s, pas pour %s %s' % (tete[1:], jeu, langue))
aide = {'fr': "Initial D %s en français\r\n\r\n1. Ferme le jeu.\r\n2. Copie ce dossier dans le dossier du jeu (celui qui contient data).\r\n3. Double-clique sur Installer.bat.\r\n\r\nTes fichiers d'origine sont gardés dans sauvegarde-traduction. Desinstaller.bat les remet.\r\nIl faut le jeu japonais d'origine avec son exécutable déchiffré (dump). Aucun fichier du jeu n'est fourni ici.\r\n",
        'en': "Initial D %s in English\r\n\r\n1. Close the game.\r\n2. Copy this folder into the game folder (the one that contains data).\r\n3. Double-click Install.bat.\r\n\r\nYour original files are kept in sauvegarde-traduction. Uninstall.bat puts them back.\r\nYou need the original Japanese game with its decrypted executable (dump). No game file is provided here.\r\n"}[langue] % jeu[2:]
if jeu == 'id8': aide += {'fr': "Il faut aussi la mise à jour du jeu (data/ACROBATA_PATCH.xaf).\r\nSous-titres en course : réglages dans id8sub.ini, à côté de l'exécutable. window=0 : texte simple, sans fenêtre ni portrait. Pour les couper, supprime id8sub.dll.\r\n", 'en': "The game update (data/ACROBATA_PATCH.xaf) is needed too.\r\nRace subtitles: settings in id8sub.ini, beside the executable. window=0: plain text, without window and portrait. To turn them off, delete id8sub.dll.\r\n"}[langue]
bats = {'fr': ('Installer.bat', 'Desinstaller.bat'), 'en': ('Install.bat', 'Uninstall.bat')}[langue]; p = os.path.join(sortie, nom + '.zip')
with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z:
    for a, b in zip(('Installer.bat', 'Desinstaller.bat'), bats): z.write(os.path.join(ICI, a), nom + '/' + b)
    for f in ('installer.ps1', 'moteur.cs'): z.write(os.path.join(ICI, f), nom + '/' + f)
    if langue == 'fr': z.writestr(nom + '/langue-fr', '')
    z.writestr(nom + ('/LISEZMOI.txt' if langue == 'fr' else '/README.txt'), '\ufeff' + aide); z.write(dat, nom + '/traduction.dat', zipfile.ZIP_STORED)
    if any(n.lower().endswith(('.exe', '.xaf', '.abr', '.abd', '.efo', '.mlg', '.fnt', '.pic')) for n in z.namelist()): raise SystemExit('fichier de jeu dans le zip')
print(p, os.path.getsize(p) / 1e6, 'Mo')
