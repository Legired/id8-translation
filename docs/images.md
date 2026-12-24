# Translating images: the method

Read this before touching an image. The goal is that every translated texture looks like SEGA made it in English or French.

## 0. Set up (once)
1. `python outils/images.py extraire`: every texture from the `.xaf` archives goes to `travail/images/jp/`, with `travail/images/index.tsv`.
2. `python outils/tri_images.py`: text detection + OCR gives `travail/images/tri.tsv` (needs manga-image-translator, CUDA).
3. `python outils/familles.py`: groups the 397 textures that have Japanese into families. It writes `travail/images/familles.txt` (local, with the Japanese) and refreshes `traductions/images/textures.tsv`.

4. `python outils/calques.py masques` then `python outils/calques.py chercher` (about 2 h, resumable): for every texture, lists in `travail/images/calques.tsv` the other textures that share its frame/background (offset `dx,dy`), and whether they are clean where ours has text (`couvre_texte = propre`, low `bords` = few edges there = probably no text). Start each family from there, then check by eye.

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
- **A word split over several sprites** (one kanji per sprite) must read as ONE word on screen: `lettrage.reparti()` with the distance between the sprites, read in the `.abd`. No cut through a letter: when it would happen, each sprite takes whole letters. Words fill the full height of the kanji.
- **Glow copies like the original**: small copies of the word at 60 % of its size, centred in each sprite, with the same rays (`lettrage.eclats()`; measured on four Japanese textures). Glow and word must say the same thing.
- **Nothing cut off**: run `verifier_coupes.py <part of the name>` on every new family, and look at accents and the bottom edge.
- Keep the layout: if the original subtitle is on two lines, ours is too, with the same size for both lines.

## 4. Validate
- The family script writes `travail/images/a-valider/{en,fr}/…png` and `travail/images/a-valider/planche_<family>.png` (columns: JP | EN | FR).
- Show the sheet to the other person (screenshot or file, not on GitHub: it contains game art). Fix until it is accepted.
- When accepted: move the renders to `travail/images/valide/{en,fr}/`, set `valide` in `textures.tsv`, commit the script and the `.tsv`.

## 5. Test in the game
`python outils/injecter_images.py --langue en` (or `fr`) converts the validated PNGs to DDS at the same format and size and writes loose `.abr`/`.efo` files in `data/ACROBATA/` of the test copy (never a cabinet). Existing loose files are backed up; `--retirer` puts them back.

A screen is two files: `.abr` (textures, texts) and `.abd` (structure). The game reads both from the same place, so a loose `.abr` without its `.abd` crashes at loading. `injecter_images.py` writes the original `.abd` next to it: ship both.

## Helpers
- `lettrage.py`: the lettering engine. `[(box, English, French, options), ...]` per texture; it finds the Japanese letters in the box, clears them (`fond`: vide, h, v, grain, or a picture), and lays our word at the same height with the colours learned from them. `plat` = fixed colours, `comme` = same lettering as another box (masks, glows). `produire(R, family, names)` renders, writes drafts and sheet.
- The box of a text must hold all of the Japanese letters and nothing else. If it touches a bright frame, the frame is wiped or runs into the plate as a gradient; if it cuts a letter, a rest of it stays. Use `fond='lisse'` (like `grain`, without added noise) on smooth plates, and look at every result enlarged beside the Japanese.
- Glow and mask copies (`comme=`): the scale between a word and its copy is read on the letters themselves (`coeur`), not on their halo, or the copy comes out too small. `(box, L.flou, None)` after an entry blurs a mask the way the game's soft masks are. Split words keep the measure of the whole word.
- `plein` (metal with no dull streaks), `groupes` (words kept together on split sprites) and `entre_flammes()` (text centred between whole flames) are in `lettrage.py`.
- `verifier_coupes.py`: lettering cut off at a sprite edge. Screens share cut-outs, so some alarms are false.
- The `*_D8A` archives hold SEGA's own English version of some screens: good reference for wording and layout.
- Many `_D7` / `_D6` textures are old versions replaced by a `_D8` file: `ignorer` in `textures.tsv`.
- The OCR list missed about 180 textures (counters, badges, brush lettering). They were found by looking at contact sheets of everything and added to `textures.tsv`.
- `decoupes.py JP/<screen> <width> <height>` reads the sprite cut-outs in the `.abd`: a word that leaves its cut-out is cut off in game.
- `produire()` in `famille_accueil.py` renders a family, writes the drafts and the comparison sheet.
- Textures with the same name but another picture are extracted as `<name>__<rank>`.

## Families done so far
- `famille_ouinon2.py`: YES/NO buttons (validated). Reference for the layer method. `famille_ouinon3.py` uses it and centres word and small mask.
- `famille_avertissements.py`: start-up warnings from `data/SPRITEBG` + traffic notice, first draft, to validate. Plain text on plain backgrounds; optional font key `police_kaku` (SEGA KakuGothic DB) in `config.json`, NewRodin without it.
- `famille_titres.py`: the 46 silver screen titles, first draft, to validate. The metal colours are read on all the Japanese titles together (height in the letter x distance to its edge) and laid on our letters; the glow copy has its own strength in each title. The colour table is kept coarse (median per cell) and the rim, the white and the glow are drawn clean: a fine table looked pixelised in game.
- `famille_permis.py`: license buttons, first draft, to validate. Same layers as `famille_zselect.py`; the old letters' shadow goes 16 px below them, replace the frame that far.
- `famille_accueil.py`: license and event screens, network icons, first draft, to validate. Brush titles use `pinceau.py`, capitals drawn by us stroke by stroke (no font needed).
- `famille_modes.py`, `famille_perso.py`, `famille_voiture.py`: mode select, character and license advert, car selection; first drafts, to validate. The photos behind the mode buttons are in the game without text (`MODmain0x0_bg_image_*`). Only exception to the layer method: the small label of the 38 driver cards (no clean card exists), letters filled with OpenCV inpaint.
- `famille_bilans`, `boutons`, `conseils`, `duels`, `evenements`, `hud`, `panneaux`, `parcours`, `recompenses`, `story`, `reste1` to `reste3`: everything else, first drafts, to validate. Where no clean layer exists, only the pixels under the old letters are filled (OpenCV inpaint), see the open point in `lots.md`.
- `famille_continuer.py`: continue screen (photo buttons), first draft, to validate. The photos are found nowhere else in the game; open question.
- `famille_continuer2.py`: the same buttons with the engine of `famille_boutons.py`, no LaMa: the photo is filled from its own surroundings, where our letters cover most of it.
- Pictures are not in git: after a `git pull`, run the scripts of the families done by the other person, or their screens stay Japanese in your build.

## Never publish
PNGs, sheets, DDS, `.abr`/`.efo`, `familles.txt`, OCR'd Japanese. Only scripts and our `.tsv` go to git (`travail/` is ignored).
