# Instructions for Claude: ID8 translation (EN + FR)

Read `README.md` first. Then read `lots.md` and `glossaire.tsv` before translating anything.

## Hard rules
- **Never publish game data**: nothing from `extraits/`, `travail/` or the game folder goes into git (the `.gitignore` covers it; don't bypass it). Only our tools and our translations are committed.
- **Never touch a cabinet** or a folder that syncs to one. Work only on the copy named in `config.json`. Never deploy anything.
- **From scratch**: don't copy code or translations from other ID8 patches, even if found online.
- Ask the human before any `git push`, and before creating or changing anything on GitHub.
- Only stop processes you started yourself.

## Translation rules
- Translate from the **Japanese** source (`extraits/`), into **both** `en` and `fr` in the same pass (read the Japanese once).
- Keep: logos, proper names (characters, teams, cars), place names in romaji (Akina, Usui, Myogi…), song titles, rank names. When unsure, check `glossaire.tsv` and add new terms there.
- Keep printf codes (`%d`, `%s`, `%5d`…) in the same order, and keep line breaks (`\n`) where the layout needs them.
- **The exe is Shift-JIS**: no accents there. Write French without accents (é → e, à → a, ç → c, œ → oe). English is plain ASCII.
- **Monologues**: write French **with** accents (é è à ù ê â î ô û ë ï ç, capitals É È À Ê Ç Â Î Ô Û). `construire.py` turns them into the codes that `id8sub.fnt` draws (`outils/sous_titres.py`), or drops them if the game copy has no such font. `outils/accents.py` puts accents back into French written without them (read the result again).
- Respect the byte budget in `extraits/exe/*.tsv` (`octets`): 1 byte per ASCII character. Longer is allowed (the tool relocates it) but keep UI labels short.
- Style: arcade game, short and punchy menus. Dialogue matches the character's voice (Bunta laconic, Keisuke cocky…), casual like the manga.
- Debug strings (C-like, `getActor`, `->`, file names…): leave `en`/`fr` empty and put `ignorer` in `statut`.
- `statut` values: empty (to do), `fait` (translated), `relu` (reviewed by the other person), `ignorer`, `doute` (explain in `note`).

## Images
- **Read `docs/images.md` before any image work**: rebuild from the game's own layers (empty frames, backgrounds, motifs), never LaMa or mirroring; colours matched to the original; one script per family; comparison sheet validated by the other person before injection. Pick a family in `traductions/images/textures.tsv` and claim it in `lots.md`.
- Source = the `.xaf` archives (original Japanese). A loose `data/ACROBATA/` folder, if present, is a third-party English patch: never use it as a source.
- Deliver translated `.abr`/`.efo` as loose files in `data/ACROBATA/`.

## Status `brouillon`
- `brouillon` = machine draft (note `gemma`): review it, then set `fait`. Prioritise what players see: story, menus, messages.
- Only load one local model at a time; unload when done.

## Workflow for two people
1. `git pull` before starting.
2. Claim a batch in `lots.md` (your name + date), commit and push that line **before** translating, so you never both work on the same file.
3. Translate the batch. Commit with a clear message (`exe_004: en+fr`). Push (after asking the human).
4. Review the other person's batches when they're done: set `statut` to `relu` and fix in place.
- One batch = one file. Never edit a file someone else has claimed.
- Save tokens: process whole files, don't re-read big files needlessly, let scripts do mechanical work.

## Formats (summary)
- `.xaf`: header 0x100, entries of 0xB0 (name 0x80 cp932, then flags/parent/next/child/size/stored size/sector), sectors of 0x800, LZW 'YS' compression (9-12 bit codes, MSB first, reset when the dictionary is full). Replacement appends uncompressed data at the end.
- `.mlg`: u32 file size, u32 count, offsets; each line = header (voice name at the offset given by its 4th u32, 0x40 bytes), u32, u32 a, u32 b, Shift-JIS text of b-a bytes NUL-terminated.
- Textures: DDS blocks `[u32 size][DDS]` inside YABX streams; replace at the same size (same format, dimensions, mipmaps).
- Exe: 32-bit PE dump, image base 0x400000, sections with file offset = virtual address; texts in `.rdata` / `.data`.
