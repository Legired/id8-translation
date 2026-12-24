"""Racing display: mode names, gap and time labels, comments, course names of the navigator, TOP 10 heading."""
import numpy as np
import lettrage as L
BR = dict(police='pinceau', gras=1.35, haut=0.8, plancher=0.7)
blanc = lambda z: z[..., :3].min(-1) > 150
MODE = dict(BR, rayon=9, fond='h', face=blanc, haut=0.86)
COURSES = {'akinako': ('LAKE AKINA', 'LAC AKINA'), 'usui': ('USUI',) * 2, 'myogi': ('MYOGI',) * 2, 'akagi': ('AKAGI',) * 2, 'akina': ('AKINA',) * 2, 'iroha': ('IROHAZAKA',) * 2, 'hakone': ('HAKONE',) * 2, 'tsukuba': ('TSUKUBA',) * 2, 'sadamine': ('SADAMINE',) * 2,
           'tsuchisaka': ('TSUCHISAKA',) * 2, 'momiji': ('MOMIJI LINE',) * 2, 'happo': ('HAPPOGAHARA',) * 2, 'nana': ('NANAMAGARI',) * 2, 'nagao': ('NAGAO',) * 2, 'tsubaki': ('TSUBAKI LINE',) * 2, 'neige': ('AKINA (SNOW)', 'AKINA (NEIGE)'),
           'tsuchisaka2': ('TSUCHISAKA (SNOW)', 'TSUCHISAKA (NEIGE)'), 'tsukuba2': ('TSUKUBA (SNOW)', 'TSUKUBA (NEIGE)'), 'dh': ('DOWNHILL', 'DESCENTE'), 'hc': ('UPHILL', 'MONTÉE'), 'ccw': ('CCW', 'GAUCHE'), 'cw': ('CW', 'DROITE'),
           'aller': ('OUTBOUND', 'ALLER'), 'retour': ('INBOUND', 'RETOUR'), 'contre': ('REVERSE', 'INVERSE'), 'jour': ('DAY', 'JOUR'), 'nuit': ('NIGHT', 'NUIT'), 'sec': ('SUNNY', 'SEC'), 'pluie': ('RAIN', 'PLUIE'), 'hasard': ('RANDOM', 'HASARD')}
def grille(cols, x, y, dx, dy, w, h, **o):
    """cols = one list of names per column, '' = empty cell."""
    xs = x if isinstance(x, (list, tuple)) else [x + i * dx for i in range(len(cols))]; return [((xs[i], round(y + j * dy), xs[i] + w, round(y + j * dy) + h), *COURSES[n], o) for i, c in enumerate(cols) for j, n in enumerate(c) if n]
R = {
    'RAChud_mode_01_n_D8': [((48, 38, 345, 96), 'STREET LEGEND', 'LÉGENDE', MODE)], 'RAChud_mode_02_n_D8': [((48, 34, 345, 96), 'TIME ATTACK', 'TIME ATTACK', MODE)],
    'RAChud_mode_03_n_D8': [((66, 34, 335, 96), 'NATIONAL', 'DUEL NATIONAL', MODE)], 'RAChud_mode_04_n_D8': [((54, 38, 340, 96), 'RACER EVENT', 'ÉVÉNEMENT', MODE)],
    'RAChud_mode_05_n_D8': [((48, 32, 360, 96), 'KANTO PROJECT', 'PROJET KANTO', MODE)], 'RAChud_mode_06_n_D8': [((140, 34, 372, 96), 'TAG BATTLE', 'DUEL EN DUO', MODE)], 'RAChud_mode_07_n_D8': [((74, 34, 332, 96), 'STORE BATTLE', 'EN SALLE', MODE)],
    'RAChud_mode_06_opt_n_D8': [dict(BR), ((2, 2, 118, 58), 'NATIONAL', 'NATIONAL'), ((2, 60, 118, 118), 'STORE', 'SALLE')],
    'RAChud_mode_sub_n_D8': [((2, 122, 158, 152), 'FACE BUNTA', 'DÉFIE BUNTA', BR), ((2, 154, 158, 180), 'BATTLE', 'DUEL', dict(large=105, al='g')), ((2, 184, 158, 210), 'TIME ATTACK', 'TIME ATTACK'), ((2, 214, 158, 238), 'DRIFT', 'DRIFT', dict(al='g'))],
    'RAChud_mode_Ksub_base_n_D8': [dict(fond='grain', plancher=0.6)] + [((296, y, 336, y + 22), 'DRILL', 'EXOS', dict(face='sombre', ef=2, large=32, haut=0.75)) for y in (18, 138)] +
        [((24, 64, 158, 94), 'GOOSEBUMPS!', 'FRISSONS !', dict(face=lambda z: z[..., :3].max(-1) < 60, ef=2, large=136)), ((214, 70, 326, 90), 'COOL!', 'LA CLASSE !', dict(fond='h')), ((39, 140, 140, 160), "YOU'RE KIDDING..", 'TU RIGOLES..', dict(fond='h'))],
    'RAChud_advantage_bg_n_D8': [dict(fond='h'), ((84, 3, 176, 20), 'GAP TO RIVAL', 'ÉCART RIVAL'), ((84, 83, 176, 100), 'GAP TO RIVAL', 'ÉCART RIVAL')],
    'RAChud_advantage_ghost_bg_n_D8': [dict(fond='h', large=96), ((76, 5, 172, 13), '', ''), ((76, 13, 172, 32), 'GAP TO GHOST', 'ÉCART FANTÔME'), ((76, 95, 172, 103), '', ''), ((76, 103, 172, 122), 'GAP TO GHOST', 'ÉCART FANTÔME')],
    'RAChud_time_bg_n_D8': [dict(fond='h'), ((70, 12, 134, 25), 'TIME LEFT', 'TEMPS'), ((168, 26, 260, 41), 'TOTAL TIME', 'TEMPS TOTAL')],
    'ADVrank_E_headline02_a_D8': [((36, 19, 100, 35), 'LOCAL', 'RÉGIONAL', dict(fond='lisse')), ((76, 119, 180, 137), 'NATIONAL', 'NATIONAL', dict(fond='h'))] + [((12, y, 198, y + 50), 'TOP', 'TOP', dict(etire=1.4)) for y in (42, 142)] + [((10, 214, 98, 244), 'TOP', 'TOP', dict(fond='h', etire=1.4))],
    'RACmain_navi_crs_n_D8': grille([['', 'akinako', 'usui', 'myogi', 'akagi', 'akina', 'iroha', 'hakone', 'tsukuba', 'sadamine'], ['tsuchisaka', 'momiji', 'happo', 'nana', 'nagao', 'tsubaki', 'neige']], 2, 2, 78, 30, 78, 27, face='sombre', large=74, police='pinceau', gras=1.5, haut=0.85, plancher=0.6, plat=[((255, 255, 255, 110), 0, 1, 1), ((12, 12, 14, 225), 0, 0, 0)]),
}
if __name__ == '__main__': import sys; L.produire(R, 'hud', sys.argv[1:])
