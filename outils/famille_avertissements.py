"""Start-up warnings: card errors (red on black), cleaning card, traffic notice. Plain text on plain backgrounds.
  python outils/famille_avertissements.py     -> travail/images/a-valider/{en,fr}/... + planche_avertissements.png
Each line has the height of the Japanese line it replaces and stays in its box; lines of one block are condensed alike.
Not translated (legal notices): ADVmain010_warning (already English), ADVmain040_font."""
import os
import numpy as np
from PIL import Image, ImageDraw
import commun, style
IMG = os.path.join(commun.RACINE, 'travail', 'images').replace('\\', '/')
KAKU = 'kaku' if 'kaku' in style.POLICES else 'rodin'      # SEGA KakuGothic DB: key police_kaku of config.json
ROUGE, BLANC = (255, 0, 0), (255, 255, 255); SS = 8
MIN = 0.58      # narrowest letters allowed: beyond, choose a shorter wording
def largeur(txt, police, h):
    """(font, width at scale 1) of txt with capitals h px high."""
    f = style.police(police, 100); b = f.getbbox('H'); f = style.police(police, round(100 * h * SS / (b[3] - b[1])))
    return f, f.getlength(txt) / SS
def bloc(im, lignes, police, coul, x0, x1, centre=False):
    """lignes = [(text, top, bottom), ...]; same condensing for the whole block."""
    m = [(t, y0, y1) + largeur(t, police, y1 - y0) for t, y0, y1 in lignes]; r = min(1, *[(x1 - x0) / l for *_, l in m])
    if r < MIN: raise SystemExit('too long (%.2f): %s' % (r, [l[0] for l in lignes]))
    for t, y0, y1, f, l in m:
        c = Image.new('L', (int(l * SS) + 8 * SS, im.height * SS)); b = f.getbbox('H')
        ImageDraw.Draw(c).text((SS, y0 * SS - b[1]), t, font=f, fill=255)
        c = c.resize((max(1, round(c.width * r / SS)), im.height), Image.LANCZOS); bb = c.getbbox(); w = bb[2] - bb[0]
        x = round((x0 + x1 - w) / 2) if centre else x0
        if x < 0 or x + w > im.width or bb[3] >= im.height: raise SystemExit('outside the picture: ' + t)
        c = c.crop((bb[0], 0, bb[2], im.height)); a = np.array(im).astype(np.float32); k = np.zeros(a.shape[:2], np.float32); k[:, x:x + w] = np.array(c) / 255
        k = k[..., None]; a[..., :3] = a[..., :3] * (1 - k) + np.array(coul) * k if a[..., 3].any() else coul; a[..., 3:] = np.maximum(a[..., 3:], k * 255)
        im.paste(Image.fromarray(np.round(a).astype(np.uint8)))
    return r
def noir(im, *boite): im.paste((0, 0, 0, 255), boite)
L1, L2, L3, L4 = (12, 27), (40, 55), (76, 91), (104, 119)      # Japanese lines of the card errors
def carte(im, lignes):
    """Card error: the yellow marks (x < 40) stay, the red text is redone."""
    noir(im, 40, 0, im.width, im.height); r = [bloc(im, [(t,) + y for t, y in g], KAKU, ROUGE, 43, 252) for g in lignes]; return min(r)
def bandeau(im, parties, fin):
    """White text in the red-edged black band; fin = width of the band."""
    noir(im, 4, 4, fin - 4, 23); return min(bloc(im, [(t, 7, 20)], KAKU, BLANC, x0, x1) for t, x0, x1 in parties)
def nettoyage(im, titre, lignes):
    a = np.array(im); a[60:] = a[60:, :1]      # every row of the background has one colour
    if titre: a[:60] = a[:60, :1]
    im.paste(Image.fromarray(a)); r = [bloc(im, lignes, KAKU, BLANC, 20, 492, True)]
    if titre: bloc(im, [(titre, 26, 50)], KAKU, (255, 255, 0), 20, 492, True)
    return min(r)
def route(im, lignes):
    im.paste((255, 255, 255, 0), (0, 0) + im.size); return bloc(im, [(t,) + y for t, y in zip(lignes, ((35, 79), (104, 148), (173, 217)))], 'rodin', BLANC, 16, 1007)
C = 'SPRITEBG_adv_carderror.efo/'
TEXTES = {
    C + 'adv_cardempty': (carte, {'en': ([[('Licenses cannot be issued', L1), ('or renewed right now.', L2)], [('Please ask the staff', L3), ('to refill the cards.', L4)]],),
                                  'fr': ([[('Délivrance et renouvellement', L1), ('de permis indisponibles.', L2)], [('Demandez au personnel', L3), ('de recharger les cartes.', L4)]],)}),
    C + 'adv_cardnouse': (carte, {'en': ([[('Initial D licenses cannot', L1), ('be used right now.', L2)]],),
                                  'fr': ([[('Les permis Initial D sont', L1), ('inutilisables actuellement.', L2)]],)}),
    C + 'adv_cardnoresponse': (carte, {'en': ([[('Initial D licenses cannot', L1), ('be used right now.', L2)], [('The card reader is not responding', (76, 86))], [('Call the staff.', (93, 116))]],),
                                       'fr': ([[('Les permis Initial D sont', L1), ('inutilisables actuellement.', L2)], [('Le lecteur de cartes ne répond pas', (76, 86))], [('Appelez le personnel.', (93, 116))]],)}),
    # the game writes the minutes in the gap (x 36-66): it must stay where it is
    C + 'adv_close0': (bandeau, {'en': ([('In', 12, 34), ('min, license use and issuing will end.', 68, 418)], 426),
                                 'fr': ([('Dans', 6, 34), ('min, fin des permis (usage et délivrance).', 68, 418)], 426)}),
    C + 'adv_close1': (bandeau, {'en': ([('Licenses cannot be used or issued right now.', 7, 371)], 378),
                                 'fr': ([('Usage et délivrance de permis indisponibles.', 7, 371)], 378)}),
    'SPRITEBG_insertcleaner.efo/insertcleaner': (nettoyage, {'en': (None, [('Please insert', 112, 140), ('a cleaning card.', 166, 194)]),
                                                             'fr': ('[Entretien]', [('Veuillez insérer', 112, 140), ('une carte de nettoyage.', 166, 194)])}),
    'JP_ADVmain_n_D7.abr/ADVmain050_traffic_n_D7': (route, {'en': (['This game is fiction.', 'On real roads, obey the law', 'and drive safely.'],),
                                                            'fr': (['Ce jeu est une fiction.', 'Sur la route, respectez le code', 'et conduisez prudemment.'],)}),
}
if __name__ == '__main__':
    lignes = []
    for p, (f, t) in TEXTES.items():
        o = Image.open('%s/jp/%s.png' % (IMG, p)).convert('RGBA'); v = [o]
        for lang in ('en', 'fr'):
            im = o.copy(); r = f(im, *t[lang]); v.append(im); d = '%s/a-valider/%s/%s.png' % (IMG, lang, p); os.makedirs(os.path.dirname(d), exist_ok=True); im.save(d)
            print('%-22s %s  letter width %d %%' % (p.split('/')[1], lang, r * 100))
        lignes.append([i.crop((0, 0, min(i.width, i.getchannel('A').getbbox()[2] if i.width < 1000 else i.width), i.height)) for i in v])
    z = [520 / max(i.width for i in l) if l[0].width > 520 else (2 if l[0].width <= 260 else 1) for l in lignes]
    R = [[i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS) for i in l] for l, k in zip(lignes, z)]
    pl = Image.new('RGBA', (3 * 530 + 10, sum(max(i.height for i in l) + 12 for l in R) + 12), (70, 70, 110, 255)); y = 12
    for l in R:
        for k, i in enumerate(l): pl.alpha_composite(i, (10 + k * 530, y))
        y += max(i.height for i in l) + 12
    pl.convert('RGB').save(IMG + '/a-valider/planche_avertissements.png')
