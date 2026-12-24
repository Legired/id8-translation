"""Result banners: promotion, prizes, ranking in, congratulations, challenger, unlocked... (transparent backgrounds and their glow masks)."""
import numpy as np, cv2
import lettrage as L
def dedans(z, blanc=170):
    """Dark or coloured letters closed in by a white rim."""
    m = z[..., :3].min(-1); W = (m > blanc) & (z[..., 3] > 150); n, lab = cv2.connectedComponents((~W).astype(np.uint8), connectivity=4); bords = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    s = z[..., :3].max(-1) - m; return ~W & ~np.isin(lab, list(bords)) & ((s > 60) | (z[..., :3].max(-1) < 90))
blanc = lambda z: z[..., :3].min(-1) > 200
D, V = dict(face=dedans), dict(fond='h', face=blanc)
def paires(boites, en, fr, **o): return [(boites, en, fr, o)]
ACIER = [((46, 46, 54, 255), 13, 0, 0), ((0, 0, 0, 255), 8, 0, 0), ((255, 255, 255, 255), 0, 0, 0), (((240, 240, 245, 255), (205, 203, 214, 255), (125, 123, 140, 255), (228, 228, 234, 255), (165, 163, 178, 255)), -3, 0, 0)]
def cadres(haut, bas): return dict(face='alpha', haut=0.62, large=164, plat=[((0, 0, 0, 70), 8, 0, 1), ((0, 0, 0, 130), 6, 0, 1), ((255, 255, 255, 255), 3.5, 0, 0), ((10, 10, 14, 255), 0.8, 0, 0), ((haut, bas), 0, 0, 0)])
def suite(x, y0, y1, larg, n, pas): return [(x + i * pas, y0, x + i * pas + larg, y1) for i in range(n)]
def rankin(im, k):
    o = L.arr(im); a = o.copy(); z = (20, 8, 480, 106); F = np.zeros(o.shape[:2], bool); F[8:106, 20:480] = L.visage(o[8:106, 20:480], 'clair'); propre = o.copy(); propre[:85] = 0
    for y in range(85, 108): r = o[y, 110:400]; l = r[:, :3].sum(1); propre[y, 60:450] = np.median(r[l <= np.percentile(l, 45)], 0)
    L.ligne(a, o, z, ('RANKED IN!', 'CLASSÉ !')[k], fond=propre, bord=9); a[:84] = np.where(a[:84, :, 3:] > 0, a[:84], 0)
    b = o.copy(); b[:] = 0; L.ligne(b, o, z, ('RANKED IN!', 'CLASSÉ !')[k], al='c'); p = L.img(propre); p.alpha_composite(L.img(b)); return suite_rankin(p, im, k)
PRIX = [((30, 215, 660, 345), 'PRIZE WON!', 'PRIX GAGNÉ !'), ((2, 362, 337, 436), 'PRIZE WON!', 'PRIX GAGNÉ !', dict(V, comme=(30, 215, 660, 345)))]
def suite_rankin(p, im, k):
    a = L.arr(p); o = L.arr(im)
    for b, en, fr, *op in PRIX: L.ligne(a, o, b, (en, fr)[k], **(op[0] if op else {}))
    return L.img(a)
def prochain(mots):
    """Next play: promotion / relegation: title between its flames, mask, burst."""
    def f(im, k):
        o = L.arr(im); a = o.copy(); m = mots[k]; H, W = o.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; doux = lambda v, e: np.clip(v / e, 0, 1)
        a = L.entre_flammes(im, m, 200, 26, face=dedans, etire=1.35, plancher=0.6); L.POSES[(325, 25, 1056, 172)] = L.POSES[max(L.POSES, key=lambda c: c[3] == 192)]
        # glow copy: same flames, same letters
        garde = np.maximum(doux(159 - xx, 4), np.maximum(doux(xx - 534, 4), doux(xx - 522, 3) * doux(yy - 258, 4))); bande = (yy >= 200) & (xx < 680); a[..., :3] = np.where(bande[..., None], o[..., :3] * garde[..., None], a[..., :3])
        b = np.zeros_like(o); L.ligne(b, o, (181, 204, 530, 296), m, comme=(325, 25, 1056, 172), face=dedans, plat=[((255, 255, 255, 60), 7, 0, 0), ((255, 255, 255, 110), 5.5, 0, 0), ((255, 255, 255, 255), 4, 0, 0), ((0, 0, 0, 255), 0, 0, 0)]); b = np.roll(b, -10, 1); z = np.s_[200:300, 150:560]; q = b[z][..., 3:] / 255; a[z][..., :3] = a[z][..., :3] * (1 - q) + b[z][..., :3] * q
        c = cv2.resize(a[200:300, 160:550, :3].mean(-1), None, fx=1, fy=1); q = np.zeros((100, 680), np.float32); q[:, 145:535] = np.where(c > 60, c, 0); s = L.rayons(np.repeat(q[..., None], 4, -1), 20, 0.6)[..., 0] * 1.1
        s = np.maximum(s, s[:, ::-1]); M, _ = L.masque(m, 62); h = M.height // L.SS; w = min(330, M.width // L.SS); M = np.array(M.resize((w, h))) / 255; x = 340 - w // 2; y = max(10, 85 - h); B = np.zeros_like(s); B[y:y + h, x:x + w] = M; s = np.maximum(s, 235 * np.clip(cv2.GaussianBlur(cv2.dilate(B, np.ones((7, 7), np.uint8)), (0, 0), 4) * 1.3, 0, 1)) * (1 - B); v, u = np.mgrid[0:100, 0:680]; s = s * np.clip((330 - np.abs(u - 340)) / 130, 0, 1) ** 1.5 * np.clip((50 - np.abs(v - 50)) / 22, 0, 1); a[200:300, 680:1360, :3] = np.clip(s, 0, 255)[..., None]; a[200:300, 680:1360, 3] = 255; return L.img(a)
    return f
OUV = ('OPEN!', 'DÉBLOQUÉ')
def deux(en, fr): return paires([(0, 160, 200, 320), (200, 160, 400, 320)], en, fr, pas=150, police='serifd', plein=True) + [([(0, 160, 200, 320), (200, 160, 400, 320)], L.eclats, [(400, 160, 600, 320), (600, 160, 800, 320)])]
R = {
    'RSLmain023_Z_pro_succeed_n_D8': [((8, 10, 676, 150), 'PROMOTED!!', 'PROMU !!', D)], 'RSLmain023_Z_pro_fail_n_D8': [((40, 10, 640, 150), 'NO PROMO', 'NON PROMU', dict(D, large=500, dx=-71, etire=1.25))],
    'RSLmain023_Z_dem_succeed_n_D8': [((8, 10, 676, 150), 'RANK KEPT!!', 'MAINTENU !!', D)], 'RSLmain023_Z_dem_fail_n_D8': [((40, 10, 640, 150), 'DEMOTED', 'RELÉGUÉ', D)],
    'RSLmain022_Z_promote_n_D8': prochain(('NEXT: PROMO', 'MATCH DE PROMOTION')), 'RSLmain022_Z_demote_n_D8': prochain(('RELEGATION!', 'MATCH DE MAINTIEN')),
    'RACopen010_status_a_D8': [dict(plancher=0.7), ((3, 2, 196, 70), 'RANK UP!', 'PROMOTION !', cadres((255, 80, 10, 255), (60, 4, 0, 255))), ((3, 74, 196, 142), 'AT RISK!', 'MAINTIEN !', cadres((50, 45, 130, 255), (110, 20, 45, 255))), ((200, 0, 304, 36), 'RANK UP!', 'PROMOTION !', dict(face='sombre', comme=(3, 2, 196, 70))),
                               ((200, 36, 304, 72), 'AT RISK!', 'MAINTIEN !', dict(face='sombre', comme=(3, 74, 196, 142))), ((200, 72, 304, 108), 'AT RISK!', 'MAINTIEN !', dict(face='alpha', comme=(3, 74, 196, 142))), ((200, 108, 304, 144), 'RANK UP!', 'PROMOTION !', dict(face='alpha', comme=(3, 2, 196, 70))), ((200, 72, 304, 108), L.flou, None), ((200, 108, 304, 144), L.flou, None)],
    'RSLmain010_win_fame_n_D8': [dict(police='pinceau', gras=1.35, plancher=0.6, haut=0.78), ((60, 2, 440, 50), 'CONGRATULATIONS', 'FÉLICITATIONS'), ((10, 50, 455, 112), '3 WINS IN A ROW!', '3 VICTOIRES DE SUITE'), ((60, 122, 440, 170), 'CONGRATULATIONS', 'FÉLICITATIONS'),
                                 ((10, 170, 455, 232), '2 WINS IN A ROW!', '2 VICTOIRES DE SUITE'), ((2, 244, 227, 268), 'CONGRATULATIONS', 'FÉLICITATIONS', dict(V, comme=(60, 2, 440, 50))), ((2, 268, 227, 296), '3 WINS IN A ROW!', '3 VICTOIRES DE SUITE', dict(V, comme=(10, 50, 455, 112))),
                                 ((232, 244, 457, 268), 'CONGRATULATIONS', 'FÉLICITATIONS', dict(V, comme=(60, 122, 440, 170))), ((232, 268, 457, 296), '2 WINS IN A ROW!', '2 VICTOIRES DE SUITE', dict(V, comme=(10, 170, 455, 232)))],
    'CMN_V_challenger_a_D8': [dict(police='pinceau', gras=1.3, plancher=0.6, haut=0.8), ((2, 4, 720, 172), 'CHALLENGER!', 'CHALLENGER !'), ((4, 184, 350, 270), 'CHALLENGER!', 'CHALLENGER !', dict(face='alpha', comme=(2, 4, 720, 172))), ((368, 184, 722, 268), 'CHALLENGER!', 'CHALLENGER !', dict(V, comme=(2, 4, 720, 172)))],
    'LICeven020_prize_n_D8': [dict(police='serifd', plein=True)] + paires([(0, 0, 340, 200), (340, 0, 680, 200)], 'PRIZE!', 'PRIX !', pas=280) + [((4, 204, 334, 294), 'PRIZE!', 'PRIMÉ !', dict(face='alpha', comme=(0, 0, 340, 200))), ((342, 203, 646, 296), 'PRIZE!', 'PRIMÉ !', dict(V, comme=(0, 0, 340, 200)))]
                             + [((20, 310, 676, 450), 'PRIZE WON!', 'PRIX GAGNÉ !'), ((2, 462, 337, 536), 'PRIZE WON!', 'PRIX GAGNÉ !', dict(V, comme=(20, 310, 676, 450)))],
    'LICeven040_rankin_n_D8': rankin,
    'RSLmain010_bunta_head1_n_D8': [((30, 5, 780, 165), 'FACE BUNTA', 'DÉFIE BUNTA', dict(police='pinceau', plein=True, gras=1.35, plancher=0.6, haut=0.72, dy=-6))] + deux(*OUV),
    'RSLmain010_rivalside_head1_n_D8': deux(*OUV), 'KDSmain220_head1_n_D8': deux('ADDED', 'BONUS'),
    'RSLmain010_bunta_head2_n_D8': [((240, 20, 960, 105), 'THE STRONGEST RACER APPEARS!!', 'LE MEILLEUR PILOTE EST LÀ !!', dict(police='serif', ita=0))],
    'RSLmain010_rivalside_head2_n_D8': [((215, 20, 970, 105), 'A NEW STAGE HAS APPEARED!!', 'UNE NOUVELLE ÉTAPE APPARAÎT !!', dict(police='serif', ita=0))],
    'KDSmain220_head2_n_D8': [((40, 15, 970, 105), 'YOUR LEGEND IS NOT OVER YET!!', "TA LÉGENDE N'EST PAS FINIE !!", dict(police='serif', ita=0))],
    'KDSmain010_bunta_n_D8': [dict(police='pinceau', gras=1.35, plancher=0.6, haut=0.68), ((6, 4, 674, 160), 'FACE BUNTA!!', 'DÉFIE BUNTA !!'), ((690, 8, 1018, 80), 'FACE BUNTA!!', 'DÉFIE BUNTA !!', dict(V, comme=(6, 4, 674, 160)))],
    'LICeve000_head_n_D7': [((16, 4, 690, 90), 'RACER EVENT RESULTS', 'BILAN ÉVÉNEMENT', dict(ita=0, plancher=0.7))],
    'XRKmain030_clear_cmn_n_D7': [dict(ita=0)] + paires([(0, 0, 256, 220), (256, 0, 512, 220)], 'DONE!', 'FINI !', pas=256, plat=ACIER) + paires([(0, 220, 256, 440), (256, 220, 512, 440)], 'CLEAR!', 'GAGNÉ !', pas=256, plat=ACIER) +
                                 [((4, 444, 254, 548), 'DONE!', 'FINI !', dict(fond='h', comme=(0, 0, 256, 220))), ((258, 444, 510, 548), 'CLEAR!', 'GAGNÉ !', dict(fond='h', comme=(0, 220, 256, 440)))],
    'LICeven020_bg_head2_n_D8': [dict(police='serifd', pas=200, plein=True)] + paires(suite(1, 0, 160, 198, 4, 200), 'RESULTS!', 'BILAN FINAL') + [(suite(0, 0, 160, 200, 4, 200), L.eclats, suite(0, 160, 320, 200, 4, 200))],
    'LICeven020_bg_head1_n_D8': [((5, 8, 755, 172), 'RACER EVENT', 'ÉVÉNEMENT', dict(police='pinceau', gras=1.35, plancher=0.6, haut=0.8))],
    'GOVmiso010_reward_title_n_D8': [((15, 4, 775, 98), 'MISSION COMPLETE', 'MISSION ACCOMPLIE')],
    'GOVestc010_title_n_D7': [((4, 4, 510, 90), 'EVENT STICKERS', 'STICKERS ÉVÉNEMENT', dict(ita=0, plancher=0.7))],
    'RACmain050_notice_wrongway_n_D7': [((2, 2, 298, 108), 'WRONG WAY', 'CONTRESENS', dict(plancher=0.55))],
    'XRSmain040_head_n_D8': [dict(pas=(140, 140, 160, 160), plein=True)] + paires(suite(0, 0, 160, 200, 5, 200), 'TAG UP!', 'DUO FORMÉ') + [(suite(0, 0, 160, 200, 5, 200), L.eclats, suite(0, 160, 320, 200, 5, 200))],
    'ADVrank_E_rank_top_a_D8': [dict(plancher=0.6, police='serifd'), ((4, 12, 370, 125), 'WINNER!', 'GAGNANT'), ((2, 142, 187, 206), 'WINNER!', 'GAGNANT', dict(V, comme=(4, 12, 370, 125))), ((194, 142, 379, 208), 'WINNER!', 'GAGNANT', dict(face='alpha', comme=(4, 12, 370, 125)))],
    'DIA_cmn_dcoin_n_D8': [((4, 2, 296, 100), 'D COIN', 'D-COIN')],
}
if __name__ == '__main__': import sys; L.produire(R, 'bilans', sys.argv[1:])
