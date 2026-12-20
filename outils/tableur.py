"""Shared review table: travail/id8_review.xlsx, to open as a Google Sheet that both translators comment (one tab per family; picture Japanese /
English / French, verdict, one comment column each). Run pages.py first. Needs XlsxWriter. Game pictures inside: share it with named people only.
  python outils/tableur.py"""
import os, io, re, json
from PIL import Image, ImageDraw, ImageFont
import xlsxwriter
import commun
OUT = os.path.join(commun.RACINE, 'travail', 'pages'); LARG, HAUT, FOND = 760, 520, '#46295a'
VERDICTS = ['ok', 'to fix', 'fixed']; COL = ['Japanese / English / French', 'Texture', 'Verdict', 'Comment Endprodukt', 'Comment Legired', 'Claude']
def planche(t):
    """the two or three versions in one picture: stacked when wide, side by side otherwise; returns (file, scale to the display size)"""
    ims = [Image.open(os.path.join(OUT, 'img', l, t['id'] + '.webp')).convert('RGBA') for l in (('jp', 'en', 'fr') if t['tr'] else ('jp',))]
    n, w, h, m, e = len(ims), max(i.width for i in ims), max(i.height for i in ims), 6, 16
    def taille(nx, ny): return min((LARG - m * (nx + 1)) / (nx * w), (HAUT - (m + e) * ny - m) / (ny * h), 1)
    nx, ny = max(((n, 1), (1, n)), key=lambda c: taille(*c)); k = taille(nx, ny); z = min(1.5, 1 / k); kk = k * z
    W, H = nx * w * k + m * (nx + 1), ny * (h * k + e) + m * (ny + 1); f = Image.new('RGBA', (round(W * z), round(H * z)), FOND); d = ImageDraw.Draw(f)
    for i, (im, nom) in enumerate(zip(ims, ('JP', 'EN', 'FR'))):
        x, y = (m + (i if nx > 1 else 0) * (w * k + m)) * z, (m + (i if ny > 1 else 0) * (h * k + e + m)) * z
        d.text((x, y), nom, fill='#cdbfe0', font=ImageFont.load_default(round(12 * z)))
        f.alpha_composite(im.resize((max(1, round(im.width * kk)), max(1, round(im.height * kk))), Image.LANCZOS), (round(x), round(y + e * z)))
    b = io.BytesIO(); f.convert('RGB').save(b, 'JPEG', quality=82); return b, 1 / z, H
def main():
    T = json.loads(re.search(r'const DATA = (\[.*?\]);\n', open(OUT + '/index.html', encoding='utf-8').read(), re.S).group(1))
    p = os.path.join(commun.RACINE, 'travail', 'id8_review.xlsx'); wb = xlsxwriter.Workbook(p); f = lambda **k: wb.add_format(dict(valign='top', text_wrap=True, **k))
    tete, cell, petit, titre = f(bold=True, bg_color='#1f2229', font_color='white'), f(border=1, border_color='#cccccc'), f(font_size=8, border=1, border_color='#cccccc'), f(bold=True, font_size=14)
    coul = {'ok': f(bg_color='#c9efd8'), 'to fix': f(bg_color='#ffd9c2'), 'fixed': f(bg_color='#cfe6ff')}
    S = wb.add_worksheet('Start'); S.set_column(0, 0, 28); S.set_column(1, 4, 12); S.write(0, 0, 'ID8 textures', titre)
    for i, x in enumerate(('One tab per family. Choose a verdict and write in your own column.', "Un onglet par famille. Choisis un verdict et écris dans ta colonne.", 'Ein Tab pro Familie. Urteil wählen, in die eigene Spalte schreiben.',
                           'Do not sort or delete rows: the pictures would not follow. / Ne pas trier ni supprimer de lignes.', 'Private: game pictures. / Privé : images du jeu.')): S.write(1 + i, 0, x)
    S.write_row(7, 0, ['Family', 'Textures', *VERDICTS], tete); fams = list(dict.fromkeys(t['fam'] for t in T))
    for j, fam in enumerate(fams):
        L = [t for t in T if t['fam'] == fam]; w = wb.add_worksheet(fam); w.freeze_panes(1, 0); w.write_row(0, 0, COL, tete)
        w.set_column_pixels(0, 0, LARG + 8); w.set_column_pixels(1, 1, 190); w.set_column_pixels(2, 2, 80); w.set_column_pixels(3, 5, 260)
        for i, t in enumerate(L, 1):
            b, z, h = planche(t); w.set_row_pixels(i, max(60, round(h) + 8)); w.insert_image(i, 0, t['id'] + '.jpg', dict(image_data=b, x_scale=z, y_scale=z, x_offset=4, y_offset=4, object_position=1, description=t['id']))
            w.write(i, 1, t['id'], petit)
            for c in range(2, 6): w.write_blank(i, c, None, cell)
        w.data_validation(1, 2, len(L), 2, dict(validate='list', source=VERDICTS))
        for v, c in coul.items(): w.conditional_format(1, 2, len(L), 2, dict(type='cell', criteria='==', value='"%s"' % v, format=c))
        S.write_url(8 + j, 0, "internal:'%s'!A1" % fam, string=fam); S.write(8 + j, 1, len(L))
        for c, v in enumerate(VERDICTS): S.write_formula(8 + j, 2 + c, "=COUNTIF('%s'!C2:C%d,\"%s\")" % (fam, len(L) + 1, v), None, 0)
    wb.close(); print(len(T), 'textures,', len(fams), 'tabs ->', p, os.path.getsize(p) // 2 ** 20, 'MB')
if __name__ == '__main__': main()
