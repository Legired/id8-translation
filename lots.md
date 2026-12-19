# Batches

Claim a batch before working on it: put your name and the date, commit and push this line first.
Statuses: `libre` (free), `en cours` (in progress), `fait` (done, en+fr), `relu` (reviewed by the other person).

## Executable (`traductions/exe/`)
| Batch | Who | Status | Date |
|---|---|---|---|
| exe_000 | Legired (Claude) | en cours | 2026-12-17 |
| exe_001 | Legired (Claude) | en cours | 2026-12-17 |
| exe_002 | Legired (Claude) | en cours | 2026-12-17 |
| exe_003 | | libre | |
| exe_004 | | libre | |
| exe_005 | | libre | |
| exe_006 | | libre | |
| exe_007 | | libre | |
| exe_008 | | libre | |
| exe_009 | | libre | |
| exe_010 | | libre | |
| exe_011 | | libre | |
| exe_012 | | libre | |
| exe_013 | | libre | |
| exe_014 | | libre | |
| exe_015 | | libre | |
| exe_016 | | libre | |
| exe_017 | | libre | |
| exe_018 | | libre | |
| exe_019 | | libre | |
| exe_020 | | libre | |
| exe_021 | | libre | |
| exe_022 | | libre | |
| exe_023 | | libre | |
| exe_024 | | libre | |

## Monologues (`traductions/monologues/`)
To confirm in game first: are they displayed on screen?

| Character | Who | Status | Date |
|---|---|---|---|
| BUNTA | | libre | |
| DAIKI | | libre | |
| DEBU | | libre | |
| EVO5MAN | | libre | |
| EVO6MAN | | libre | |
| GOU | | libre | |
| HOSHINO | | libre | |
| IKEDA | | libre | |
| IKETANI | | libre | |
| ITSUKI | | libre | |
| JOSHIMA | | libre | |
| KAI | | libre | |
| KAWAI | | libre | |
| KEISUKE | | libre | |
| KENJI | | libre | |
| KENTA | | libre | |
| KOBA | | libre | |
| KUBO | | libre | |
| KYOICHI | | libre | |
| KYOKO | | libre | |
| MAKO | | libre | |
| MEGANE | | libre | |
| MIKI | | libre | |
| MINAGAWA | | libre | |
| NAKAZATO | | libre | |
| NISEK | | libre | |
| NISET | | libre | |
| NOBU | | libre | |
| OKUYAMA | | libre | |
| OMIYA | | libre | |
| RIN | | libre | |
| RYOSUKE | | libre | |
| SAKAI | | libre | |
| SAKAMOTO | | libre | |
| SAYUKI | | libre | |
| SEIJI | | libre | |
| SHINGO | | libre | |
| SHINIGAMI | | libre | |
| SHINJI | | libre | |
| TAKUMI | | libre | |
| TOMO | | libre | |
| TORU | | libre | |
| WATARU | | libre | |

## Images (`traductions/images/textures.tsv`, method in `docs/images.md`)
| Family | Who | Status | Date |
|---|---|---|---|
| images/Z_select (Z_select_yes_n_D, Z_select_no_n_D) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/titres (46 silver screen titles, `*_headline_*`) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/permis (license buttons: create / renew / transfer, yes and no) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |
| images/avertissements (start-up warnings: 5 card errors, cleaning card, traffic notice) | Endprodukt (Claude) | a valider (first draft, Legired to review) | 2026-12-19 |

## Open points (remove a line when it is settled)
| Point | Who | Status |
|---|---|---|
| Z_select: accept the sheet and the wording (TRY IT / NOT NOW, J'Y VAIS / PLUS TARD) | Legired | open |
| Z_select: see it in game (injected in Endprodukt's test copy with `injecter_images.py --langue en --essai`) | Endprodukt | open |
| Start-up warnings: accept the sheet and the wording | Legired | open |
| Start-up warnings: see them in game, above all the gap where the game writes the minutes (`adv_close0`) | Endprodukt | open |
| Titles and license buttons: accept the sheets and the wording. Please check: transfer = KEEP / GARDER (TRANSFER does not fit at the Japanese size), renew in French = OUI / NON (RENOUVELER does not fit), "no" = SKIP / PASSER | Legired | open |
| Titles and license buttons: see them in game (some titles are wider than the Japanese ones) | Endprodukt | open |
| Titles still in Japanese, other style: `KDSmain010_headline_01..04` (brush captions), `ADVrank_E_headline*`, `KAI010_update_info_headline_m`, `CRSmain010_subheadline` | | libre |
| `data/SPRITEBG/*.efo` is outside the archives, so it was missing from the list: run `images.py extraire` again (11 more textures). Still to do there: `Common_inst_dialog_temp_m`, `RAC000_wait_sync_m` | | libre |
| `ADVmain010_warning` (already English) and `ADVmain040_font` (font trademarks) are legal notices: left as they are | Legired | to confirm |
| 2 PNGs named `CMN_cnt_time_S_n_D8` (`CRSmain_a`, `RACload_T_n`) stand for several different textures: only the first one is extracted, `injecter_images.py` warns and leaves the others | | libre |
| Monologues: our two game copies have different `data/MONOLOGUE` files, so the ids differ. Endprodukt does not touch `traductions/monologues/` until we decide | both | open |
| Hardcoded `H:/outils-trad/...` paths in `fonds.py`, `famille_ouinon.py`, `efface_images.py`, `tri_images.py`, `style.py` (LaMa) | | libre |

## Tools still to build
| Tool | Who | Status |
|---|---|---|
| Build script: apply translations to a game copy (exe + monologues) | | libre |
| Image pipeline: extract textures, erase text (LaMa), render EN/FR, comparison sheets | | libre |
| Font: check glyphs, accents via remapping (optional) | | libre |
| In-game check of monologues | | libre |
