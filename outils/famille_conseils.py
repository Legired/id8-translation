"""Driving tips shown before the story races (RACload_K_advise_01 to 18): two lines of text with words picked out in white, a brush title beside the photo, small labels in the photos."""
import numpy as np, cv2, sys
from PIL import Image
import lettrage as L
arr, img, SS = L.arr, L.img, L.SS; TOUT = lambda z: np.ones(z.shape[:2], bool)
ROSE, BLANC = (250, 130, 250, 255), (255, 255, 255, 255)
OMBRE = [((0, 0, 0, 70), 5, 1, 1), ((0, 0, 0, 130), 3, 1, 1), ((0, 0, 0, 220), 1.4, 0, 0)]
def halo(c, n=6, pas=1.5): return [((*c, 45), i * pas + 2, 0, 0) for i in range(n, 0, -1)]
STYLES = {'rose': halo((10, 0, 14), 4, 1.6) + [((190, 40, 200, 120), 6, 0, 0), ((200, 50, 210, 255), 3, 0, 0), (((255, 255, 255, 255), (255, 250, 255, 255), (250, 205, 250, 255)), 0, 0, 0)],
    'rouge': halo((20, 0, 0), 4, 1.6) + [((170, 20, 20, 130), 5.5, 0, 0), ((255, 235, 230, 255), 2.8, 0, 0), (((190, 60, 50, 255), (90, 10, 10, 255), (150, 20, 20, 255)), 0, 0, 0)],
    'bleu': halo((0, 8, 14), 4, 1.6) + [((90, 160, 180, 130), 5.5, 0, 0), ((240, 252, 255, 255), 2.8, 0, 0), (((90, 190, 225, 255), (20, 90, 130, 255), (60, 150, 190, 255)), 0, 0, 0)]}
def poser(a, m, X, Y, h, acc, plat): L.ligne(a, a.copy(), (int(X), int(max(Y, 0)), int(X + m.width / SS) + 1, int(Y + m.height / SS) + 1), '-', face=TOUT, fond=a.copy(), place=(m, X, Y, h, acc), plat=plat)
def phrase(a, x, y, large, txt, h=13.5, normal=ROSE, fort=BLANC, police='rodin', ita=0.2, al='g', ombre=OMBRE, mini=0.6):
    """One line, capitals h px high with their top at y ; *words* between stars in the other colour ; condensed to the width."""
    nu = txt.replace('*', ''); m, acc = L.masque(nu, h, police, ita); r = min(1, large * SS / m.width)
    if r < mini: raise L.TropLong('%s: %.2f' % (nu, r))
    w = round(m.width * r); m = m.resize((w, m.height), Image.LANCZOS); X = {'g': x, 'c': x + (large - w / SS) / 2, 'd': x + large - w / SS}[al]; Y = y - acc / SS; poser(a, m, X, Y, h, acc, ombre); n = 0; lu = ''
    for i, t in enumerate(txt.split('*')):      # the same mask shared out by colour, cut between the words
        if t.strip():
            g, d = (L.masque(s.rstrip(), h, police, 0)[0].width * r if s.strip() else 0 for s in (lu, lu + t)); g = g + 2 * SS if lu else -99; d = 1e6 if not nu[len(lu + t):].strip() else d + 2 * SS
            c = np.array(m, np.float32); yy, xx = np.mgrid[0:m.height, 0:w]; s = xx - ita * (m.height - yy) * r; c[(s < g) | (s >= d)] = 0; poser(a, Image.fromarray(c.astype(np.uint8)), X, Y, h, acc, [(fort if i % 2 else normal, 0, 0, 0)])
        lu += t
def titre(a, o, b, mot, style):
    """Brush title: the photo under it is freed (its right edge drawn again from the rows below), then the new word."""
    x0, x1, y0, y1 = b; xr = 300 + int(np.argmax(o[176, 300:, 3] < 250))
    q = np.clip(o[..., :3], 0, 255).astype(np.uint8); s = q.astype(np.float32); sty = {'rose': (s[..., 0] - s[..., 1] > 35) & (s[..., 2] - s[..., 1] > 35) | (s.min(-1) > 205), 'rouge': (s[..., 0] - s[..., 1] > 45) | (s.min(-1) > 190), 'bleu': (s[..., 2] - s[..., 0] > 30) | (s.min(-1) > 205)}[style]
    K = np.zeros((o.shape[0], xr - 4), np.uint8); K[y0 - 10:y1 + 10, x0 - 6:] = cv2.dilate(sty[y0 - 10:y1 + 10, x0 - 6:xr - 4].astype(np.uint8), np.ones((15, 15), np.uint8))
    lim = [y for y in range(85, 115) if (o[y, x0 - 60:x0 - 20, 3] > 250).mean() > 0.9][0]; K[:lim + 4] = 0
    s = cv2.inpaint(q[:, :xr - 4].copy(), K, 6, cv2.INPAINT_TELEA).astype(np.float32); s = np.where(K[..., None] > 0, cv2.GaussianBlur(s, (0, 0), 4), s); a[:, :xr - 4, :3] = np.where(K[..., None] > 0, s, a[:, :xr - 4, :3])
    a[y0 - 12:y1 + 14, xr + 14:] = 0; bord = np.median(o[170:176, xr - 4:xr + 14], 0); a[lim + 3:170, xr - 4:xr + 14] = bord
    ref = o[max(0, lim - 14):lim + 4, 330:331]; a[max(0, lim - 14):lim + 4, x0 - 12:xr - 1] = o[max(0, lim - 14):lim + 4, 400:401] if x0 > 420 else ref
    op = np.where(o[:, 340:400, 3].min(1) > 250)[0]; op = op[op > 84]; yt, yb = op[0], op[-1]; a[yt - 14:yt + 5, xr - 4:xr + 14] = o[yb - 4:yb + 15, xr - 4:xr + 14][::-1]; a[86:yt - 14, xr - 4:] = 0; a[86:y0 - 12, xr + 14:] = 0
    h = (y1 - y0) * 0.72; m, acc = L.masque(mot, h, 'pinceau', 0, 1.35); large = min(x1, 822) - x0; r = large * SS / m.width
    if r < 0.55: h *= max(r / 0.55, 0.75); m, acc = L.masque(mot, h, 'pinceau', 0, 1.35); r = large * SS / m.width
    if r < 0.5: raise L.TropLong('%s %.2f' % (mot, r))
    m = m.resize((round(m.width * min(r, 1.1)), m.height), Image.LANCZOS); Y = (y0 + y1 - h) / 2 - acc / SS; poser(a, m, (x0 + x0 + large - m.width / SS) / 2, max(Y, 2), h, acc, STYLES[style])
def conseil(b, style, titres, en, fr, petits=()):
    def f(im, k):
        o = arr(L.appliquer(im, list(petits), k)); a = o.copy(); titre(a, o, (b[0], b[1], 106, 168), titres[k], style); a[14:86, 280:] = 0
        for y, t in zip((32, 64), (en, fr)[k]): phrase(a, 288, y, 540, t)
        return img(a)
    return f
G = dict(fond='grain', plancher=0.6, haut=0.75); T = dict(G, haut=1, fond='h')
C = {
 1: ((490, 797), 'rose', ('PULL AWAY!!', 'DISTANCE-LE !!'), ("You *don't have to match* your rival's pace..", 'What counts is how high you can push your top speed!!'), ("*Inutile de suivre* le rythme de l'adversaire..", 'Tout se joue sur ta vitesse de pointe !!'), [((340, 108, 450, 130), 'GAP', 'ÉCART', G)]),
 2: ((490, 778), 'rose', ('HANG ON!!', 'ACCROCHE-TOI !!'), ('*Let your rival pull you along* and make that speed your own..', 'Can you react in an instant, even in unknown territory!!'), ("*Laisse-toi tirer* par l'adversaire et fais tienne sa vitesse..", "Il faut du talent pour réagir d'instinct en zone inconnue !!"), [((340, 108, 450, 130), 'GAP', 'ÉCART', G)]),
 3: ((487, 811), 'rose', ('HOLD THEM OFF!!', 'NE CÈDE RIEN !!'), ('Stick to slow in, fast out and you become easy prey..', '*Watch your rival* and go for a high-speed approach!!'), ('Entrer lentement, sortir vite : tu deviens une proie facile..', "*Observe l'adversaire* et attaque le virage à haute vitesse !!")),
 4: ((490, 720), 'rouge', ('WALL HIT!?', 'LE MUR !?'), ("Lose control and a racer's pride is shattered..", '*Slowing down* before the corner is the only answer!!'), ("Perds le contrôle et ta fierté de pilote vole en éclats..", "*Ralentir* avant le virage est la seule solution !!")),
 5: ((440, 805), 'rose', ("DON'T SPILL IT!!", 'PAS UNE GOUTTE !!'), ('At high speed, *hitting a wall* empties the cup fast!', 'Rough driving spills the water, so keep it smooth!!'), ('À haute vitesse, *toucher un mur* vide vite le gobelet !', "Une conduite brutale renverse l'eau : reste souple !!")),
 6: ((433, 815), 'rose', ('DRIFT K.O.!!', 'DRIFT K.O. !!'), ('*Brake* firmly as you enter the corner!', '*Turn the wheel*, then step on the *accelerator*!!'), ('*Freine* franchement en entrant dans le virage !', "*Tourne le volant*, puis enfonce *l'accélérateur* !!")),
 7: ((485, 820), 'rose', ('EASY ON THE WHEEL!!', 'BRAQUE MOINS !!'), ('Is it faster to corner with *as little steering* as possible..!?', 'The trick here is to let the tires slide!!'), ('Tourner en *braquant le moins possible*, est-ce plus rapide..!?', "L'astuce, c'est de faire glisser les pneus !!")),
 8: ((509, 745), 'rouge', ('BRAKES!?', 'FREINER !?'), ('How long can you drive *without touching the brakes*..', 'Judge your corner entry speed with the accelerator!!'), ('Combien de temps rouleras-tu *sans freiner*..', "Dose ta vitesse d'entrée en virage à l'accélérateur !!")),
 9: ((467, 820), 'rose', ('FASTEST FINISH!!', 'CHRONO RECORD !!'), ("You won't *beat your time* by following common sense!", 'Think as you drive and your options become endless!!'), ('Impossible de *battre ton temps* en suivant les règles !', 'Réfléchis en roulant et ta palette devient infinie !!'), [((348, 106, 408, 118), 'TOTAL TIME', 'TEMPS TOTAL', T), ((342, 149, 406, 162), 'SECTION TIME', 'SECTEUR', T)]),
 10: ((463, 812), 'rose', ('GRAB THE WIN!!', 'VISE LA VICTOIRE !!'), ("A *dogfight* is all about ruining each other's line!", 'Break your rival\'s rhythm and go for the pass!!'), ("Dans un *duel serré*, chacun détruit la ligne de l'autre !", "Casse le rythme de l'adversaire et double-le !!")),
 11: ((480, 735), 'bleu', ('GUTTER RUN!!', 'LA RIGOLE !!'), ('*Hook your tires in the gutter* beside the course!', "You'll turn in without any understeer!!"), ('*Accroche tes pneus dans la rigole* au bord de la route !', 'Tu entreras dans le virage sans sous-virer !!'), [((58, 82, 108, 106), 'GUTTER', 'RIGOLE', G)]),
 12: ((427, 820), 'rose', ('LATE OVERTAKE!!', 'DOUBLE À LA FIN !!'), ('*Choose your overtaking spot* in advance and close in..', 'Pass your rival in the second half!!'), ("*Choisis d'avance où doubler* et mets la pression..", "Dépasse l'adversaire dans la seconde moitié !!")),
 13: ((485, 795), 'bleu', ('INSIDE THE INSIDE!!', 'ENCORE PLUS À LA CORDE !!'), ('Inside even the inside line: *the line drawn in mid-air*!', 'Jump the hairpins with a big drop in height!!'), ("Plus à la corde que la corde : *la ligne tracée dans l'air* !", 'Saute dans les épingles à fort dénivelé !!'), [((36, 90, 104, 108), 'JUMP!', 'SAUT !', G)]),
 14: ((503, 812), 'bleu', ('SHORTCUT!!', 'RACCOURCI !!'), ('Master the *uncovered gutters* by shifting the weight!', 'On the gas at a *steady speed*, you can cut the corner!!'), ('Passe les *rigoles ouvertes* grâce au transfert de masse !', 'Pied au plancher, à *vitesse constante*, tu peux couper !!')),
 15: ((485, 812), 'bleu', ('BLIND ATTACK!!', 'BLIND ATTACK !!'), ('Hold the start button to *turn off your headlights*!', 'Vanish from your rival\'s view and blow right past!!'), ('Maintiens le bouton start pour *éteindre tes phares* !', "Disparais de la vue de l'adversaire et dépasse-le !!"), [((171, 110, 234, 133), 'HOLD!', 'TIENS !', dict(G, large=62))]),
 16: ((451, 818), 'bleu', ('IN-WHEEL LIFT!!', 'IN-WHEEL LIFT !!'), ('At the right speed your car can *clear the gutter*!', 'It takes razor-sharp speed control!!'), ('À la bonne vitesse, ta voiture peut *franchir la rigole* !', 'Il faut un contrôle de la vitesse au millimètre !!'), [((38, 90, 112, 114), 'GUTTER', 'RIGOLE', G)]),
 17: ((437, 810), 'rose', ('HOOKED ON DRIFT!!', 'ACCRO AU DRIFT !!'), ('Use inertia drift to get a *bigger angle*!', 'Show off and aim for a flashy super drift!!'), ("Le drift à l'inertie te donne *plus d'angle* !", 'Fais le spectacle et vise un super drift !!')),
 18: ((436, 818), 'rose', ('AMAZING DRIFT!!', 'DRIFT SUBLIME !!'), ('A perfect braking drift is *nothing short of art*..', 'Hone your feel until it beats ABS!!'), ("Un drift au freinage parfait, *c'est de l'art*..", "Affine ton toucher jusqu'à surpasser l'ABS !!"))}
R = {'RACload_K_advise_%02d_n_D8' % i: conseil(*c) for i, c in C.items()}
if __name__ == '__main__': L.produire(R, 'conseils', sys.argv[1:])
