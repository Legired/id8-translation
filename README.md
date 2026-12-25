# ID8 translation: English + French

Fan translation project for **Initial D Arcade Stage 8 Infinity** (SBZZ, Japanese version, 2014), into **English and French** (German maybe later). Two people work on it, each with their own Claude Code session.

Everything here is written from scratch. No code or translation is taken from other patches.

**This repository contains no game data**: only our tools and our translations. Everyone works from their own copy of the game.

## Play it: the installer
**No game file and no .exe is shared.** The downloads in [Releases](../../releases) hold only the differences and the subtitle plugin: the installer changes your own copy, including the .exe, and takes the subtitle font and the portraits of the talk window from it.

1. Close the game, download the zip of your language (`InitialD8-EN.zip` or `InitialD8-FR.zip`) and unzip it.
2. Copy the unzipped folder into the game folder (the one that contains `data`).
3. Double-click `Install.bat` (French: `Installer.bat`). It takes a minute or two. `Uninstall.bat` (`Desinstaller.bat`) puts the original game back.

You need the Japanese game (SBZZ) **with its update** (`data/ACROBATA_PATCH.xaf`) and its **decrypted** executable, under any name: 25,677,824 bytes (SHA-1 `b8177c07fee38e51ad9c4275fb9e6cf8a496a549`) or 25,673,728 bytes (SHA-1 `51cf31263d25126154afd5470cdf3652063bec7b`). About 1 GB of free space. The installer checks everything first and stops without changing anything if a file is not one it knows. Pictures of another patch in `data/ACROBATA` are set aside, and come back when you uninstall.

**En français :** aucun .exe ni fichier du jeu n'est partagé, l'installateur modifie ton propre jeu. Dézippe `InitialD8-FR.zip`, copie le dossier dans celui du jeu (à côté de `data`) et double-clique sur `Installer.bat`. `Desinstaller.bat` remet le jeu d'origine. Il faut le jeu japonais avec sa mise à jour et un exécutable déchiffré.

How the packages are built: `installateur/fabriquer.py` (differences between the original and the translated copy), then `installateur/paquets.py` (the zip).

## Setup
1. Make a **copy** of the game somewhere (never work on a cabinet or a folder that syncs to one).
2. Copy `config.example.json` to `config.json` and set `"jeu"` to that copy's folder. `config.json` stays local.
3. Install Python 3.10+ and Pillow (`pip install pillow`).
4. Extract the Japanese text locally:
   ```
   python -I outils/extraire.py
   ```
   This fills `extraits/` (Japanese source, local only, ignored by git) and creates any missing files in `traductions/`.

## Layout
| Path | What |
|---|---|
| `CLAUDE.md` | Rules and workflow for Claude (read it first) |
| `lots.md` | Who works on which batch. Claim a batch before starting. |
| `glossaire.tsv` | Shared glossary: names, places, game terms, what stays untranslated |
| `traductions/exe/exe_NNN.tsv` | Texts stored in the game executable, 26 batches |
| `traductions/exe16/`, `traductions/abr/`, `traductions/donnees/` | UTF-16 texts of the exe, texts inside the screens, loose data files (parts, missions, rivals, events...) |
| `traductions/monologues/<CHARACTER>.tsv` | In-race monologues, one file per character (43) |
| `outils/` | Tools (Python) |
| `extraits/` | Japanese source text, generated locally, **not committed** |

Translation files are TSV (tab-separated, UTF-8) with columns `id | en | fr | statut | note`. The Japanese text and the byte budget come from `extraits/` with the same `id`.

## Tools (`outils/`)
| File | Format | State |
|---|---|---|
| `xaf.py` | `.xaf` archives (`ACROBATA.xaf`, `ACROBATA_PATCH.xaf`): listing, LZW 'YS' decompression, file replacement | validated: 1,125 files byte-identical to loose copies |
| `mlg.py` | `data/MONOLOGUE/*.mlg` in-race monologues (Shift-JIS) | validated: 720/720 files rebuilt byte-identical |
| `tex.py` | DDS textures inside `.abr` / `.efo` (YABX streams), replaced in place at the same size | 3,495 textures located, sizes 100% predictable |
| `exe.py` | Shift-JIS texts in the executable: extraction (only strings referenced by code or data) and injection (in place, or moved to a new `.trad` section with references fixed) | tested in game: the game boots and shows injected text |
| `extraire.py` | Builds `extraits/` and the translation files (always reads the original exe saved in `travail/orig/`) | |
| `textes_abr.py` | UTF-8 text tables inside `.abr` screens: extraction, and injection by `injecter_images.py` (block size unchanged) | 173/173 tables rebuilt byte-identical, tested in game |
| `exe16.py` | UTF-16 texts of the exe: extraction, and injection by `construire.py` | see `lots.md` |
| `donnees.py` | Courses, colours, parts, tuning, missions, rivals, events and makers in the loose data files (`poser --langue en`, `retirer`) | see `lots.md` |
| `bulles.py` | Speech bubbles of the story scenes (`poser --langue en`, `retirer`, `planche`); needs the exe built by `construire.py` | tested in game |
| `decoupes.py` | Lists the sprite cut-outs of an `.abd` (x y w h): shows how far a word may go | |
| `pages.py` | Review page of all textures (`travail/pages/index.html`: Japanese, English, French side by side, by family, verdict and comment for each, exported as `.tsv`); template `pages.html`. Private: game pictures inside | |
| `tableur.py` | Shared review table (`travail/id8_review.xlsx`, after `pages.py`): opened as a private Google Sheet, both translators write verdicts and comments in it; needs XlsxWriter | used for the first review round |
| `lettrage.py` | Image lettering engine: reads the metal, rims and glow of the Japanese letters and lays them on ours; all `famille_*.py` since `bilans` use it | |
| `verifier_coupes.py` | Finds lettering cut off at the edge of a sprite or texture (some false alarms) | |
| `sous_titres.py` | Accented letters in the race subtitles: draws them into `id8sub.fnt` (`poser`, `retirer`, `planche`); `construire.py` also makes the exe load `id8sub.dll` when it is in the game copy | |
| `accents.py` | Puts the accents back into French monologues written without them (`--essai` to preview), with the word list `accents_fr.txt` | to read again after |
| `construire.py` | Applies translations to the game copy (`--langue en` or `fr`, `--restaurer`). Same Japanese text gets the same translation everywhere in the exe | tested in game |
| `debogage.py` | Marks debug strings (never seen by players) as `ignorer` | |
| `brouillon_gemma.py` | Local first draft (EN + FR) with Gemma 4 26B-A4B in LM Studio; lines get `statut` = `brouillon`, `note` = `gemma` | |
| `banc.py` | Benchmark a local model on 150 hard lines | |
| `remplir.py` | Fill a batch from a numbered `n\|en\|fr\|statut\|note` input, with checks | |
| `reperage.py` | Debug test on a game **copy**: replaces every exe text with `#number`, every monologue with `M<file>.<n>`, and marks the warning screen, to see where each on-screen text comes from | |

## Build everything (game closed)
```
python outils/construire.py --langue en --monologues fait
python outils/bulles.py poser --langue en
python outils/donnees.py poser --langue en
python outils/injecter_images.py --langue en --essai
```
Same with `fr`. `--essai` takes the image drafts of `travail/images/a-valider` (run the `famille_*.py` scripts first: pictures are not in git). Undo: `construire.py --restaurer`, `bulles.py retirer`, `donnees.py retirer`, `injecter_images.py --retirer`.

## Numbers (Japanese source)
- Executable: 6,197 texts (4,601 unique, ~42,000 characters). Some are debug strings: mark them `ignorer`.
- Monologues: 9,772 lines (8,971 unique, ~205,000 characters). **The game does not display them** (seen in game, 2026-12-19): only the voice is played, see `STATUS.md`.
- UI images: ~3,900 textures in `ACROBATA` (`.abr`, `.efo`), 397 unique ones carry Japanese text. See the image pipeline below.

## Images: where the Japanese originals are
- The **original Japanese UI textures are inside `data/ACROBATA.xaf` and `data/ACROBATA_PATCH.xaf`**. A clean SBZZ 1.00.00 install has no `data/ACROBATA/` folder.
- Some copies have a third-party **English patch as loose files in `data/ACROBATA/`**: the game reads loose files **before** the archives. Never use those as a source (we redo everything from scratch).
- So: extract images from the `.xaf` archives, and ship our translated `.abr` / `.efo` as **loose files** in `data/ACROBATA/` (archives untouched).

## Image pipeline
Full method, layers already found and style rules: [`docs/images.md`](docs/images.md). Families: `python outils/familles.py`.

Images are rebuilt **from the game's own layers**, never by AI inpainting or mirroring: empty frames and empty backgrounds found in other textures, then the motif (D logo, D Coin, X) in the right colour, then the text. Colours are matched to the original (Lab). Each family goes through a comparison sheet (JP | EN | FR) and is validated before injection.

1. `outils/images.py extraire`: every texture from the `.xaf` archives to `travail/images/jp/` + `index.tsv`.
2. `outils/tri_images.py`: text detection + OCR, keeps the textures with Japanese (`travail/images/tri.tsv`).
3. `outils/brouillon_gemma.py images`: local EN/FR drafts of the OCR'd text into `traductions/images/images.tsv`.
4. One script per family renders `travail/images/a-valider/{en,fr}/` and a `planche_<family>.png`:
   - `outils/famille_ouinon2.py`: YES/NO buttons (validated);
   - `outils/famille_continuer.py`: continue screen (photo buttons; texts in `traductions/images/continuer.tsv`), to validate; `outils/famille_continuer2.py`: same buttons without LaMa.
   Shared helpers: `outils/style.py` (fonts, metal gradients, outlines, shadows), `outils/fonds.py` (finding layers in other textures).
5. Validated renders are moved to `travail/images/valide/{en,fr}/`; `outils/injecter_images.py --langue en|fr` converts them to DDS at the exact same size/format and writes loose `.abr`/`.efo` to `data/ACROBATA/` (existing loose files backed up; `--retirer` puts them back).

`traductions/images/textures.tsv` lists every texture with Japanese text, its family and its status (`valide`, `a valider`, `a faire`) and the script that renders it. Pick a family there before starting, as with `lots.md`.

## Local drafts
- LM Studio + Gemma 4 26B-A4B (Q4_K_M) gave the best tone in our 150-line benchmark (PLaMo 3 Translate 8B close behind and 3x faster). Drafts are only a starting point: visible text (story, menus, messages) must be reviewed.
- Always load one model at a time (the scripts unload everything before and after).

## Known constraints
- Texts in the exe are **Shift-JIS**: no accented letters. French is written **without accents** there.
- Monologues are shown as race subtitles by `id8sub.dll`, which only takes ASCII bytes. Their French is written **with accents**: `outils/sous_titres.py poser` draws the accented letters into `id8sub.fnt` on the unused codes 1-31, and `construire.py` writes those codes (without that font, the accents are dropped).
- Exe texts have a byte budget (`octets` column). Longer texts are moved automatically, but shorter is safer.
- Keep printf codes (`%d`, `%s`, `%5d`…) and line breaks exactly as in the Japanese.
