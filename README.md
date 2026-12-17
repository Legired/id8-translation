# ID8 translation: English + French

Fan translation project for **Initial D Arcade Stage 8 Infinity** (SBZZ, Japanese version, 2014), into **English and French** (German maybe later). Two people work on it, each with their own Claude Code session.

Everything here is written from scratch. No code or translation is taken from other patches.

**This repository contains no game data**: only our tools and our translations. Everyone works from their own copy of the game.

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
| `traductions/exe/exe_NNN.tsv` | Texts stored in the game executable, 25 batches of 250 |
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
| `construire.py` | Applies translations to the game copy (`--langue en` or `fr`, `--restaurer`). Same Japanese text gets the same translation everywhere in the exe | tested in game |
| `debogage.py` | Marks debug strings (never seen by players) as `ignorer` | |
| `brouillon_gemma.py` | Local first draft (EN + FR) with Gemma 4 26B-A4B in LM Studio; lines get `statut` = `brouillon`, `note` = `gemma` | |
| `banc.py` | Benchmark a local model on 150 hard lines | |
| `remplir.py` | Fill a batch from a numbered `n\|en\|fr\|statut\|note` input, with checks | |
| `reperage.py` | Debug test on a game **copy**: replaces every exe text with `#number`, every monologue with `M<file>.<n>`, and marks the warning screen, to see where each on-screen text comes from | |

## Numbers (Japanese source)
- Executable: 6,197 texts (4,601 unique, ~42,000 characters). Some are debug strings: mark them `ignorer`.
- Monologues: 9,772 lines (8,971 unique, ~205,000 characters). Still to confirm in game that they are displayed and not voice-only.
- UI images: ~3,500 textures in `ACROBATA` (`.abr`, `.efo`). The image pipeline (LaMa erasing + text rendering per language) is not built yet.

## Images: where the Japanese originals are
- The **original Japanese UI textures are inside `data/ACROBATA.xaf` and `data/ACROBATA_PATCH.xaf`**. A clean SBZZ 1.00.00 install has no `data/ACROBATA/` folder.
- Some copies have a third-party **English patch as loose files in `data/ACROBATA/`**: the game reads loose files **before** the archives. Never use those as a source (we redo everything from scratch).
- So: extract images from the `.xaf` archives, and ship our translated `.abr` / `.efo` as **loose files** in `data/ACROBATA/` (archives untouched).
- The image pipeline itself (extract, OCR triage, LaMa erasing, EN/FR text rendering, comparison sheets) is not built yet.

## Local drafts
- LM Studio + Gemma 4 26B-A4B (Q4_K_M) gave the best tone in our 150-line benchmark (PLaMo 3 Translate 8B close behind and 3x faster). Drafts are only a starting point: visible text (story, menus, messages) must be reviewed.
- Always load one model at a time (the scripts unload everything before and after).

## Known constraints
- Texts in the exe and monologues are **Shift-JIS**: no accented letters. French is written **without accents** there, unless we later remap unused glyphs in the font.
- Exe texts have a byte budget (`octets` column). Longer texts are moved automatically, but shorter is safer.
- Keep printf codes (`%d`, `%s`, `%5d`…) and line breaks exactly as in the Japanese.
