# Translating images: the method

Read this before touching an image. The goal is that every translated texture looks like SEGA made it in English or French.

## 0. Set up (once)
1. `python outils/images.py extraire`: every texture from the `.xaf` archives goes to `travail/images/jp/`, with `travail/images/index.tsv`.
2. `python outils/tri_images.py`: text detection + OCR gives `travail/images/tri.tsv` (needs manga-image-translator, CUDA).
3. `python outils/familles.py`: groups the 397 textures that have Japanese into families. It writes `travail/images/familles.txt` (local, with the Japanese) and refreshes `traductions/images/textures.tsv`.

Never use a loose `data/ACROBATA/` folder as a source: it is a third-party English patch. The originals are in the `.xaf` files.

## 1. Pick a family
- `traductions/images/textures.tsv` lists every texture, its family, its status (`a faire`, `a valider`, `valide`) and the script that renders it.
- Claim the family in `lots.md` (`images/<family>`, your name, date), commit and push that line **before** working, as for text batches.
- One family = one script `outils/famille_<name>.py`. Similar textures share one script.

## 2. Rebuild from the game's layers (the rule)
**No AI inpainting (LaMa), no mirroring, no blurry gradients to hide the text.** These were tried and rejected: they leave ghosts, wrong colours and smudges.

Instead, rebuild each texture from pieces that exist **without text** somewhere in the game:
1. **Empty frame**: look for the same frame in another texture. `outils/fonds.py` (`sources()`, `fond_propre()`) searches all extracted textures by template matching.
2. **Empty background**: the same, for the background behind the text.
3. **Motif**: logo, D, D Coin, X…, taken whole from a texture where it is clean, placed by template matching, recoloured if needed.
4. **Colour match**: compare to the original outside the text (Lab mean/std, see `accorder()` in `famille_ouinon2.py`). Ours must not be lighter, darker or greener than the original.
5. **Text**: last layer.

Layers already found (coordinates in the PNG of the texture):
| Layer | Source texture | Where |
|---|---|---|
| Empty copper and cyan octagon frames | `KDSmain010_select_st_base` | x 0-260 and 260-520 (never cut past 520: column 521 belongs to the next sprite) |
| Dark empty background, orange-to-violet empty background | `KDSmain010_select_st_base` | (7,267)-(193,453) and (207,267)-(393,453), placed at (37,37) in a button |
| Small empty frame | `KDSmain010_select_st_base` | (521,1)-(649,129) |
| Both buttons empty, no X | `XRKmain060_main` | whole |
| Orange / blue D logo background | `TMLcstm010_panel_01` / `_03` | SLOT plate at y 116-174 to cover |
| Whole D Coin | `CMN_image_coin_n_D8` (in CNT main020) | (160,10)-(290,170) |

If a piece really exists nowhere (for example a photo half hidden by the text), say so on the comparison sheet and ask the other person before inventing anything.

## 3. Text style
- Translate from the menus in Japanese **and** the original English wording when one exists. Short and punchy, arcade style.
- Keep logos, proper names, song titles, rank names, Bunta's calligraphy, onomatopoeia, scenery and legal notices.
- Images may have accents (unlike the exe and the monologues).
- Fonts: the game uses New Rodin B/EB, Matisse V B, New Cezanne B, SEGA Kaku/Maru Gothic, Rodin L. We use FOT-NewRodinProN-EB for titles. `outils/style.py` has the effects: `masque_txt` (italic by shearing), `degrade` (metal gradient), `calque` (stacked outlines + drop shadow), `ajuster` (fit to a box), `poser_centre`.
- Copy the original's look: same italic, same silver/metal gradient, same outline colours (dark, then copper or cyan rim), same position and size. Measure on the original, don't guess.
- **Same size as the Japanese**: measure its line boxes and set ours to the same height inside the same box. Running over the frame is fine, as in the original, but not further out than the Japanese. If a word does not fit, choose a shorter wording instead of shrinking it.
- Small and big versions of a button use the same text layout, only scaled. Compare the **visible** text height with the original: a black rim on a black background does not count.
- **Always check that a small mask image lies on its big button** (most likely the glow mask): `style.verifier_masque()` overlays them and stops the script if they are more than 1 px apart.
- Keep the layout: if the original subtitle is on two lines, ours is too, with the same size for both lines.

## 4. Validate
- The family script writes `travail/images/a-valider/{en,fr}/…png` and `travail/images/a-valider/planche_<family>.png` (columns: JP | EN | FR).
- Show the sheet to the other person (screenshot or file, not on GitHub: it contains game art). Fix until it is accepted.
- When accepted: move the renders to `travail/images/valide/{en,fr}/`, set `valide` in `textures.tsv`, commit the script and the `.tsv`.

## 5. Test in the game
`python outils/injecter_images.py --langue en` (or `fr`) converts the validated PNGs to DDS at the same format and size and writes loose `.abr`/`.efo` files in `data/ACROBATA/` of the test copy (never a cabinet). Existing loose files are backed up; `--retirer` puts them back.

## Families done so far
- `famille_ouinon2.py`: YES/NO buttons (validated). Reference for the layer method.
- `famille_avertissements.py`: start-up warnings from `data/SPRITEBG` + traffic notice, first draft, to validate. Plain text on plain backgrounds; optional font key `police_kaku` (SEGA KakuGothic DB) in `config.json`, NewRodin without it.
- `famille_titres.py`: the 46 silver screen titles, first draft, to validate. The metal colours are read on all the Japanese titles together (height in the letter x distance to its edge) and laid on our letters; the glow copy has its own strength in each title.
- `famille_permis.py`: license buttons, first draft, to validate. Same layers as `famille_zselect.py`; the old letters' shadow goes 16 px below them, replace the frame that far.
- `famille_continuer.py`: continue screen (photo buttons), first draft, to validate. The photos are found nowhere else in the game; open question.

## Never publish
PNGs, sheets, DDS, `.abr`/`.efo`, `familles.txt`, OCR'd Japanese. Only scripts and our `.tsv` go to git (`travail/` is ignored).
