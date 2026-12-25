# Batches

Claim a batch before working on it: put your name and the date, commit and push this line first.
Statuses: `libre` (free), `en cours` (in progress), `fait` (done, en+fr), `relu` (reviewed by the other person).

## Executable (`traductions/exe/`)
| Batch | Who | Status | Date |
|---|---|---|---|
| exe_000 | Legired (Claude) | en cours | 2026-12-17 |
| exe_001 | Legired (Claude) | en cours | 2026-12-17 |
| exe_002 | Legired (Claude) | en cours | 2026-12-17 |
| exe_003 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_004 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_005 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_006 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_007 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_008 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_009 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_010 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_011 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_012 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_013 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_014 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_015 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_016 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_017 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_018 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_019 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_020 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_021 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_022 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_023 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_024 | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |
| exe_025 (new: texts the extraction had missed) | Endprodukt (Claude) | fait, Legired to review | 2026-12-19 |

## Monologues (`traductions/monologues/`)
Put in by `construire.py --monologues fait`. All 43 files are translated from the Japanese (9,747 lines `fait`, 15 `ignorer`), 2026-12-19. Some lines have an unsure meaning, see the open points.

French review against the Japanese, 2026-12-22 (Legired's Claude): about 3,200 lines changed in 42 files (meaning, tone, person and gender agreement, typography, Gemma leftovers, accent-tool slips such as `4À-G`). Every change is logged in `travail/relecture_monologues.md` (local, `travail/` is not in git: ask Legired for it). Names made the same in all files: RedSuns, NightKids, SpeedStars, Team 246, Shinigami, and **Todo Juku** (as in the bubbles; was "Todo School" / "l'école Todo"). Cars are feminine (la FD, la Hachi-Roku), mountain courses are "parcours". English not reviewed.

**Second voices (2026-12-22):** 329 lines of the `.mlg` files hold two voice+text blocks (an exchange, mostly in duos: MAKO/SAYUKI, NISEK/NISET, DEBU/MEGANE, also KAI, RYOSUKE...). `mlg.py` only read the first one, so the second texts were never extracted, and it never moved the offset of the second block, so **every package built before this date points 284 of these blocks at the wrong bytes** (rebuild before shipping). They now have the id `FILE.mlg:n.2` in the TSVs, translated from the Japanese into en and fr by Legired's Claude (status `fait`, note `seconde voix`): Endprodukt, please review the English.

| Character | Who | Status | Date |
|---|---|---|---|
| BUNTA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| DAIKI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| DEBU | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| EVO5MAN | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| EVO6MAN | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| GOU | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| HOSHINO | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| IKEDA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| IKETANI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| ITSUKI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| JOSHIMA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KAI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KAWAI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KEISUKE | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KENJI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KENTA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KOBA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KUBO | Endprodukt (Claude) | fr relu par Legired (Claude), rien à changer (lignes `ignorer`) | 2026-12-22 |
| KYOICHI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| KYOKO | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| MAKO | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| MEGANE | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| MIKI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| MINAGAWA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| NAKAZATO | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| NISEK | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| NISET | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| NOBU | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| OKUYAMA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| OMIYA | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| RIN | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| RYOSUKE | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| SAKAI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| SAKAMOTO | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| SAYUKI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| SEIJI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| SHINGO | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| SHINIGAMI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| SHINJI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| TAKUMI | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| TOMO | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| TORU | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |
| WATARU | Endprodukt (Claude) | fr relu par Legired (Claude), en pas relu | 2026-12-22 |

## Images (`traductions/images/textures.tsv`, method in `docs/images.md`)
| Family | Who | Status | Date |
|---|---|---|---|
| images/Z_select (Z_select_yes_n_D, Z_select_no_n_D) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/titres (46 silver screen titles, `*_headline_*`) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/permis (license buttons: create / renew / transfer, yes and no) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/avertissements (start-up warnings: 5 card errors, cleaning card, traffic notice) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/accueil (license screen LICENSE / NO LICENSE, event headings, types and countdowns, LAST DAY!, network icons) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/modes (mode select: 1 PLAYER / CO-OP / VERSUS, LEGEND / TIME / ONLINE / EVENT, captions, mode names in the header) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/perso (license advert, continue ticket, BOY / GIRL, help panel, key bar of all menus) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/voiture (38 driver cards, AT / MT, gears, notes, pass table, team-up and store battle panels) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/bilans (result banners: promotion, prizes, ranked in, OPEN! / ADDED) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/boutons (octagon buttons: courses, directions, weather, shops, factory, D.NET, pass) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/conseils (the 18 driving tips before the story races) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/duels (match screens (national, tag, store), race opening, event results, stickers) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/evenements (racer event pages of the attract mode) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/hud (racing display: modes, gaps, comments, course names) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/panneaux (Kanto Project files, tall course panels) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/parcours (course, direction, time and weather plates with their glow copies) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/recompenses (titles of the reward, story and event screens) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/story (story mode: episode panels, chapter numbers, rank badges) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/reste1 (small labels: license, missions, rankings, continue screens, garage) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/reste2 (Kanto lists and letter tiles, player data, results, boost, member pages) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/continuer2 (continue screen, 11 buttons, redrawn without LaMa) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/reste3 (textures missing from the list: places, auras, meters, shop loading screens, rank dragons) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/reste4 (19 old Kanto, pass and crossing screens that were still Japanese in the sheet) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images: FR review of all families (one word per Japanese term, see `glossaire.tsv`): MY SLOT / MY CHARA / MY FRAME = PROFIL / AVATAR / CADRE, stage = étape, licence = permis, TAG = DUO, DÉBLOQUÉ, DERNIER JOUR, ÉLITE / EXPERT / CONFIRMÉ, no more EVENT / TEAM / RUN; RivalSide leftover 開け removed (EN too); Todo Juku = école Todo in the FR monologues and bubbles | Legired (Claude) | fait, scripts changed, renders to check on the sheets | 2026-12-22 |

## Text layers that were missing from the project (found 2026-12-19)
| Batch | What | Who | Status |
|---|---|---|---|
| `traductions/abr/textes.tsv` | texts inside the `.abr` screens (UTF-8), put in by `injecter_images.py` | Endprodukt (Claude) | fait, Legired to review |
| `traductions/exe16/exe16.tsv` | 3,185 UTF-16 texts of the exe (error codes, tips, events, shop, driver parts...), put in by `construire.py` | Endprodukt (Claude) | fait, Legired to review |
| `traductions/donnees/couleurs.tsv` | 256 car colours and "X's car" labels of `data/CAR/info_csv`, put in by `donnees.py` | Endprodukt (Claude) | fait, Legired to review |
| `traductions/donnees/missions.tsv`, `reglages.tsv` | Project D missions (50), tuning parts and their effects (143), put in by `donnees.py` | Endprodukt (Claude) | fait, Legired to review |
| `traductions/donnees/pieces.tsv`, `rivaux.tsv`, `evenements.tsv`, `marques.tsv`, `fins_zone.tsv` | car parts, rivals, event names, makers and area endings, put in by `donnees.py` | Endprodukt (Claude) | fait, Legired to review |
| `traductions/bulles/bulles.tsv` | 488 speech bubbles of the story scenes (`data/DEMO/*/*.bln`), put in by `bulles.py`. The Japanese is written in columns: `construire.py` now replaces the routine of the exe that places the letters, so the bubbles read in lines | Endprodukt (Claude) | fait, Legired to review |
| `traductions/donnees/parcours.tsv` | course names and directions (`data/COURSE`), put in by `donnees.py`, which now also writes the Shift-JIS twin of each file | Endprodukt (Claude) | fait, Legired to review |
| `DNET_USER_POLICY.txt`, `RIVAL_CHALLENGE.ini`, staff roll, `utf8_cn_*` | left in Japanese on purpose: legal text, not shown, names, Chinese version | | to confirm |

## Open points (remove a line when it is settled)
| Point | Who | Status |
|---|---|---|
| Shared Google Sheet, first round of comments (63 rows) done on 2026-12-19: 120 rows set to `fixed`, what changed in column F, new picture in column G. Please look at them and set `ok` or `to fix` again | both | open |
| Shared Google Sheet, second round done on 2026-12-20: Legired's 4 wishes (frame of LOW D COINS, black ground of NEW EVENT BEST!, JAUGE DU PERSO twice) and 16 more textures with the same kind of fault found by checking (rests of Japanese, smeared frames, grain); all 20 set to `fixed` with the new picture in column G. No `to fix` left; please set `ok` or `to fix` on the `fixed` rows | Legired | open |
| Shared Google Sheet, new tab `monologues` (2026-12-20): all 9,757 lines, Japanese / English / French side by side, verdict list and comment columns like the pictures, filter by character. 26 lines with an unsure meaning are marked in the Claude column. Please review | Legired | open |
| Shared Google Sheet, tab `Problem` (2026-12-20, French seen in game): all 9 points and the 2 monologue lines done, answer under each point. 46 titles and 7 more pictures set to `fixed` with the new picture: please look again. Nothing of it seen in game yet | Legired | open |
| Paper cup of the race (2026-12-21, seen missing in game by Endprodukt): its label 水量 is now H2O / EAU, same size and slant (`famille_hud.py`, `eau()`, 4 `.abr`). Its manga sounds are now translated too (2026-12-21, Endprodukt: the big バシャッ when you hit a wall was still Japanese): SPLASH! / SPLASH ! and SILENCE..., same place and size, plus ド of the national loading screen = BAM! (`famille_hud.py`, `bruit()`). Please check the wording | Legired | open |
| Sheet `recompenses`, 2 new wishes (2026-12-21): `LICstar050_release_parts` bottom row 開放 (white glow sprite and dark star) is now NEW / CARS, FR AUTOS / DISPO (`liberes()`); `RACpre010Z1_world_text` VS WORLD / VS MONDE in 8 even slots, 2 per sprite (`egal()`), letters smaller than before because two per sprite cannot be bigger. Both `fixed` with the new picture: please look again | Legired | open |
| French: FACTORY = GARAGE everywhere (never Usine), EXIT = SORTIE. Only left in `exe_000.tsv`, your batch: `b31418` and `b316cc` still say Factory | Legired | open |
| English texts of the original (PRESS START BUTTON, FREE PLAY, coins, EXIT) are now translated in French: new file `traductions/exe/exe_latin.tsv`, a few lines in `exe16.tsv` and `abr/textes.tsv`. After the pull run `python -I outils/textes_abr.py extraire` and `python -I outils/exe16.py extraire` once, before building | Legired | to know |
| French wording from Legired applied to pictures and texts: TAG = DUO / DUEL EN DUO (NATIONAL), My Chara = MON PERSO, My Frame = MON CADRE. Only left: one line of `exe_000.tsv` ("Pieces My Chara, My Frame"), your batch | Legired | open |
| YOU / PARTNER / RIVAL and the MYCHARA GAUGE logo are English in the Japanese game and stay so in French, except where you asked for TOI / PARTENAIRE | Legired | to confirm |
| All image families: accept the sheets (`planche_<family>.png`, sent by Discord) and the wording | Legired | open |
| A few pictures have no clean layer in the game (rank dragons, aura and D.NET advert pictures, win bonus star, driver tips photos...): only the pixels under the old letters are filled, with OpenCV inpaint and a soft blur. Exception to the layer rule, please say if it is OK. Scripts: boutons, conseils, panneaux, reste2, reste3, voiture | Legired | open |
| `exe.py` wrote wrong pointers for some moved texts: fixed. Please look over it, it is your tool | Legired | open |
| Split words (two or more sprites for two kanji, e.g. OPEN!, PRIZE!): drawn as one word across the sprites. Still to see moving in game | Endprodukt | open |
| `bulles.py` and the bubble routine in the exe go together: never ship the `.bln` files without our exe, or our exe without them | both | to know |
| Continue screen: drafts of `famille_continuer.py` exist only on Legired's computer and use LaMa. `famille_continuer2.py` redraws the 11 buttons without it (texts from `continuer.tsv`, long titles shortened: MODES, STAGES / ÉTAPES, NEXT / SUIVANT, AWAY / AILLEURS). Choose which one stays | Legired | open |
| YES / NO buttons: centred in `famille_ouinon3.py` (your drawing from `famille_ouinon2.py`, only the place of word and small mask changes; your script not touched) | Legired | to confirm |
| Glow and mask copies checked against their letters on 2026-12-19: several were too small (RANK UP! / AT RISK!, PRIZE WON!, FACE BUNTA!!, GAS ON!, 3 WINS IN A ROW!, PROMOTION / RELEGATION), now at the Japanese scale; soft masks are blurred like the Japanese ones. Sheets bilans, duels, recompenses, reste1 to reste3 sent again | Legired | open |
| exe_000: `b31494` says "ton statut", all the other French menus say "votre" | Legired | open |
| Seen in game in both languages: start-up, license, car select, missions, mode select, factory, shop, config, story episode 1, time attack, results, tuning, continue. Not seen: later episodes, monologues during a battle, Kanto Project, tag, national and store battles, events, ranking (most need a network or a card) | both | open |
| Monologue lines still unsure after the French review: DEBU_STRIDE:12 (English "high-beam" is wrong, パッシング is the overtaking here: "My overtaking is top-tier too!!"?). EVO5MAN_PASSLEADER:0 is settled by its second voice (知らねえのか = "don't you know (about the roadwork)", en and fr fixed). The other lines of the old list are settled in French | both | open |
| Left in Japanese in the pictures on purpose: logos, photos, number plates, manga sounds, tea cup, the kana keys of the name entry (they type kana) | Legired | to confirm |
| Monologue lines with an unsure meaning: KENJI_BEHIND:65, KENJI_LEADER:61, MAKO_LEADER:101, SHINGO_BEHIND:25/58, NAKAZATO_LEADER:31, GOU_BEHIND:82, MINAGAWA_BEHIND:18, KAWAI_LEADER:0, KAWAI_TAKEN:9, HOSHINO_BEHIND:30, DEBU_STRIDE:12, TAKUMI_BEHIND:172/177, TORU_SCOREBEHINDMERGE:3, RYOSUKE_PASSLEADER:2/5, SHINJI_PASSBEHIND:0, IKETANI_BEHIND:25, MIKI_STRIDE:12, KAI_BEHIND:91, DAIKI_STRIDE:8, OKUYAMA_TAKEN:5, KEISUKE_LEADER:19, KEISUKE_BEHIND:35, TOMO_TAKEN:8 | Legired | open |
| Left in Japanese in the pictures on purpose: logos, photos, number plates, manga sounds drawn into the story art (not the separate sound sprites of the race), tea cup, the kana keys of the name entry (they type kana) | Legired | to confirm |
| Texts wider than their box: every data text (`traductions/donnees/`) was measured against the widest Japanese text of the same kind of box (NewRodin widths, 10 % tolerance, calibrated on the result bubble and the mission tiles seen in game) and about 150 were shortened in en and fr (area endings, tuning effects, part and shop labels, missions, Infinity titles). Not done: exe, exe16 and `.abr` texts, where the box is not known (titles of exe_021 to 024 and scenery names of exe_010 are the likeliest), rival and course names (proper names) | both | open |
| Name entry: the page keys かな / カナ are now HIRA / KATA, and ABC is dim on its own page as in the original. Please check the wording | Legired | open |
| Z_select: accept the sheet and the wording (TRY IT / NOT NOW, J'Y VAIS / PLUS TARD) | Legired | open |
| Z_select: see it in game (injected in Endprodukt's test copy with `injecter_images.py --langue en --essai`) | Endprodukt | open |
| Start-up warnings: accept the sheet and the wording | Legired | open |
| Start-up warnings: see them in game, above all the gap where the game writes the minutes (`adv_close0`) | Endprodukt | open |
| Titles and license buttons: accept the sheets and the wording. Please check: transfer = KEEP / GARDER (TRANSFER does not fit at the Japanese size), renew in French = OUI / NON (RENOUVELER does not fit), "no" = SKIP / PASSER | Legired | open |
| Accueil: accept the sheet and the wording. Please check: icons SHOP / NAT / TAG / EVT (French DUO, LOC), `LAST DAY!` = CLÔTURE ! (DERNIER JOUR does not fit), countdown DAYS LEFT + number / FIN DANS + number + J | Legired | open |
| `construire.py` now also puts in the UTF-16 texts, new option `--sans-brouillons` (reviewed lines only); `exe16.py` moves long texts to a `.trad16` section. Please look over it, it is your tool | Legired | open |
| Modes / perso / voiture: accept the sheets and the wording. Please check: SOLO / COOP / DUEL, LUI / ELLE, PERMIS = PLUS DE FUN ! | Legired | open |
| Driver cards: no clean card exists in the game, so the small label (only its letters) is filled from the pixels around it (OpenCV inpaint). Exception to the layer rule, please say if it is OK | Legired | open |
| A loose `.abr` without its `.abd` crashes the game: `injecter_images.py` now writes both. Never ship one alone | both | to know |
| `exe16.py` cannot tell words written only in kanji from the Chinese texts: 238 were added by hand to `exe16.tsv`, and `extraire` keeps every id of that file. Add more the same way when seen in game | | libre |
| A few lines of `traductions/exe/` have their columns shifted (status `gemma` or `ID circuit=%d"`) | | libre |
| `ADVmain010_warning` (already English) and `ADVmain040_font` (font trademarks) are legal notices: left as they are | Legired | to confirm |
| Hardcoded `H:/outils-trad/...` paths in `fonds.py`, `famille_ouinon.py`, `efface_images.py`, `tri_images.py`, `style.py` (LaMa) | | libre |
| Monologues as race subtitles: drawn by Endprodukt's id8sub.dll (with id8sub.fnt / .ini); `construire.py` adds a LoadLibraryA("id8sub.dll") stub at the exe entry point. French accents through control codes 1 to 31 mapped in id8sub.fnt (`outils/sous_titres.py`, `outils/accents_fr.txt`). Built in `jeu-test` only. Seen in game 2026-12-22 (Legired's Claude, story ep 1 vs Itsuki, window mode): subtitles show, accents drawn ("J'ai un peu trop creusé l'écart, non ?"), placed low in the middle. Text is small and thin, hard to read on light road or sky: maybe a larger size or an outline in id8sub.ini / the DLL | both | open |
| Rival talk before the race (AKK01_1B_001_001, `seqRivalTalk`): no bubble seen in `jeu-test` over two runs (once a dark grey box for 1 to 3 s). Legired looked at the screenshots 2026-12-22: nothing wrong. Result bubble after the race reads well | Legired | done |
| `donnees.py poser --langue fr` stops on a UnicodeDecodeError | | libre |
| `extraire.py` rewrote Endprodukt's exe TSVs (reverted); `construire.py` now pairs lines by id. Please look over it | Endprodukt | open |
| Race subtitles (2026-12-21): the monologue lines are now drawn under the picture during the race (`outils/soustitres.py`, `id8sub.dll` beside the exe, game bubble font). Endprodukt: try in game, window and full screen; Legired: look over the tool. Sheet tab `subtitles`: size, position, duration etc. with verdict and comments (the wording stays in the tab `monologues`) | both | to test |
| Passenger lines of the "make them faint" races (2026-12-24): Iketani, Mika, Natsuki, 107 lines that only exist as voices, `traductions/voix/syncope.tsv`, shown by `id8sub.dll`. Endprodukt: try in game; Legired: review the French, and listen to the 16 lines marked `doute` (also at the end of the sheet tab `monologues`) | both | to test |
| Talk window with name and portrait for the race subtitles (2026-12-24), names and portraits in `traductions/portraits.tsv`. Endprodukt: try in game; Legired: check the French names. The installer now makes `id8sub.pic` and `id8sub.fnt` on the player's machine | both | to test |
| Installer v1.1 (2026-12-25, release `v1.1`, EN + FR, talk window included). Same known game versions as v1.0: the 147 entries for the second version of the text files (cars, courses, GAME) were taken over from the v1.0 packages, they give the same files. Legired: install it once on a game with those files, Endprodukt does not have them | Legired | to test |
| Merge of 2026-12-24: families changed by Legired drawn again for both languages; the English mastery table had "Lac Akina", back to "Lake Akina" (`famille_voiture.py`). The public installer of v1.0-en should be checked for this picture | Legired | open |

## Tools still to build
| Tool | Who | Status |
|---|---|---|
| Font: check glyphs, accents via remapping (optional) | Legired (Claude) | fait for the monologue subtitles (`sous_titres.py`), not for the game font |
| In-game check of monologues | | libre |
