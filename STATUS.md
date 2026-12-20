# Status and resume notes

## Setup (Endprodukt, 2026-12-18)
- Repo cloned to `F:\id8 translation`; git/gh identity `Endprodukt`.
- Working game copy (since 2026-12-19): `travail/jeu-propre/`, copied from the current install `D:\Teknoparrot Games\Initial D Arcade Stage 8` (only the package files go there, see below), identical to it except our images. `config.json` points there. Started with Windows Loader (`D:\WindowsLoader`, settings `initiald8.ini`) by `travail/jeu-propre/ID8 Test EN.bat` (shortcut on the desktop), log `test.log` beside it.
- The old `jeu-test/` came from an older install with a third-party loose `data/ACROBATA` patch, other settings and other monologues: no longer used, its image backups are in `travail/images/ancien_jeu-test/`. Deleted 2026-12-19 with the user's OK; its card file, save manager and settings are kept in `travail/garde-jeu-test/`.
- Python 3.12.10 + Pillow 12.3.0 present.
- `extraits/exe/` generated: 6,197 texts, 25 batches, **ids identical to the repo**.
- `construire.py --langue en` tested on the copy (6,042 texts applied), then `--restaurer`: exe back to byte-identical.

## Image pipeline (pulled 2026-12-18, see `docs/images.md`)
- `texconv.exe` installed at `F:\texconv.exe` (DirectXTex dec2026, Microsoft-signed). `images.py extraire` works: 3,871 textures to `travail/images/jp/`.
- Fixed (pushed, 934da64): 4 RGBA16 (B4G4R4A4) textures in `JP/event_graph_n_D6.abr` failed because texconv cannot write 4444 straight to PNG. `images.py png()` now retries with `-f R8G8B8A8_UNORM` when no PNG was written. Extraction: 3,875 textures, 0 failures.

- First review round of the Google Sheet done (2026-12-19): all 63 commented rows redone, French terms DUO / MON PERSO / MON CADRE everywhere, 19 old D7 screens translated (`famille_reste4.py`), YES/NO centred (`famille_ouinon3.py`). The pages, the test copy and the package hold this state; `travail/id8_review.xlsx` is older than the sheet, do not upload it.
- Second round done (2026-12-20): 4 wishes plus 16 textures with the same fault (text box touching a bright frame or cutting the Japanese letters). Test copy and package hold this state. `travail/ia/rahmen.py` lists boxes whose edges touch something, `zoom.py` shows them JP / EN / FR. Open: RSLmain020_type_03 says JAUGE PERSO (short form of JAUGE DU PERSO).
- All families drafted EN + FR (about 600 textures `a valider`, 32 `ignorer`, 6 `valide`), sheets `travail/images/a-valider/planche_<family>.png`, waiting for Legired. Method and engine (`lettrage.py`): see `docs/images.md`. Claims and open points: `lots.md`.
- `famille_ouinon2.py` now uses the repo folder instead of `H:/outils-trad/id8`. Same hardcoded path still in `fonds.py`, `famille_ouinon.py`, `efface_images.py`, `tri_images.py`.
- `injecter_images.py` fixed: replaces every texture with the same name and content, keeps the original DDS header.

Missing on this machine before image work:
- manga-image-translator, hardcoded at `H:/outils-trad/manga-image-translator` (`tri_images.py`, LaMa in `style.py`). Only needed for the OCR triage step.
- Font (done): `outils/style.py` reads the optional `police` key of `config.json`, and falls back to Legired's path without it. The font itself is here: `travail/polices/FOT-NewRodinProN-EB.ttf` (local only, licensed commercial font, never commit or share; internal name `SEGA-NewRodinN v2 EB`, so compare with Legired's version).
Present: Pillow, numpy, OpenCV, GPU RTX 3060 (CUDA).

## Test copy now (2026-12-19, newest state)
- Holds the English build. Build steps: README, "Build everything" (game closed, the exe is locked while it runs).
- The user checks in the game themself: do not start the game to look, unless asked.
- `travail/paquet-en/`: only the files that differ from the original game (packed as `travail/ID8-EN-2026-12-20.zip`, private: game files, never on GitHub; English build of 2026-12-20, 1,699 files, after the second review round), to copy over an installation by the user; **after every round of work copy its changed files to the user's own install `D:\Teknoparrot Games\Initial D Arcade Stage 8`** (standing order of the user, 2026-12-20; no backup; compare afterwards; last done 2026-12-20); rebuild it after each new build (list made by comparing `jeu-propre` with the original install, loader files and saves left out).
- `ID8 Test EN.bat` sets 3440x1440; the loader's own ini files are unchanged.
- Both languages walked through in game by remote control (2026-12-19): start-up, license, car select, missions, mode select, factory, shop, config, story episode 1 with bubbles, time attack, results, tuning, continue.
- `donnees.py` skipped lines indented with a tab (course names): fixed.

## Local helpers (`travail/ia/`, not in git)
- `pilote.py` (background) + `pas.sh STEPS`: plays the game through Windows Loader's agent mode and takes photos; step letters in the first lines of `pilote.py`. Its agent library lives in the session scratchpad (`wlsrc`), fetch it again if it is gone.
- `lumiere.py`: lays every glow copy on its letters with the Japanese placing (table + sheets); `masques.py`: mask outline of every octagon button drawn on the button; `cote.py`: textures in three languages side by side.
- Review page: `python outils/pages.py` -> `travail/pages/index.html` (616 textures, 24 families) and `travail/pages_revue.zip` (89 MB) to send to Legired privately; comments come back as `id8_comments_<name>.tsv` ("Load comments" reads them). `travail/pages_mobile.html` is the one-file phone version (30 MB, smaller pictures on a fixed purple ground). Comments are not synchronised: each browser keeps its own. Rebuild and re-zip after any family is rendered again. Local preview: `.claude/launch.json` entry `pages` (port 8718).
- Shared comments: `travail/id8_review.xlsx` (`PYTHONPATH=travail/ia/lib python outils/tableur.py`), one tab per family, uploaded by the user as a Google Sheet shared with Legired. Reading: open it in the user's Chrome, `.../gviz/tq?tqx=out:html&headers=0&sheet=<tab>` + page text. Writing: `lignes.py` (rows), `neu.py` (new pictures), `notes.py` (comments), packed in `paket.json` and pasted by a script in the open sheet (C verdict, F comment, G new picture); go through rows with verdict `to fix`, fix, answer in column F (Claude) and set `fixed`. Never upload the file again over the sheet: that would lose the comments.
- Race subtitles (static reading with `travail/ia/desa.py`, offsets in the dumped exe): `0x379c10` runs each frame for a rival object and starts the line; `0x37c3a0` plays "VC:RACE:" + voice name. At the start of a line it stores the `.mlg` entry in object+0x58c and 300 in object+0x590 (looks like a display time); no code reading these two fields was found, so the text is never drawn. Idea: hook there and draw the entry's text. Not known yet: a text drawing function usable during the race, the length of time a line should stay, player and tag-partner voices.
- Known: `traductions/images/textures.tsv` lists 11 textures twice (identical lines); `pages.py` skips the repeats.
- `large.py`: width of every text against its Japanese text, by kind of box (`tout()` gives the rows); `court2.py`, `court3.py`: the shorter wordings applied on 2026-12-19.
- `larg.py 13 14`: exe lines too wide for the comment bubble of the result screen.
- `bash travail/ia/v.sh <name> <zoom> [en/|fr/]<texture>[:x0,y0,x1,y1] ...`: preview page in the session scratchpad.
- `maj_textures.py`: refreshes `textures.tsv` from the drafts that exist; `vieux.py`: textures replaced by a D8 file; `ecran.py`: split words as the game shows them.

## Still open
- exe_002 (Legired's batch): 250 machine drafts, so a few texts in the test copy are unreviewed.
- Not seen in game: later story episodes, monologue lines during a battle, Kanto Project, tag / national / store battles, events, split words in motion, minutes gap of `adv_close0`.
- Intro movie `initialD8.wmv`: burnt-in Japanese text, left.
- Japanese on purpose: D.NET terms of use, `RIVAL_CHALLENGE.ini`, staff roll, logos, photos, manga sounds, kana keys.
- Pictures with an inpainted patch are listed in `lots.md`: Legired decides.
