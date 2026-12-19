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

## Open points (remove a line when it is settled)
| Point | Who | Status |
|---|---|---|
| Z_select: accept the sheet and the wording (CHALLENGE / NOT NOW, RELEVER LE DEFI / PAS MAINTENANT) | Legired | open |
| Monologues: our two game copies have different `data/MONOLOGUE` files, so the ids differ. Endprodukt does not touch `traductions/monologues/` until we decide | both | open |
| `injecter_images.py`: textures with the same name in one file share one PNG, only the last one is replaced (51 PNGs, 2 of them with different content). Fix before testing Z_select in game | | libre |
| Hardcoded `H:/outils-trad/...` paths in `fonds.py`, `famille_ouinon.py`, `efface_images.py`, `tri_images.py`, `style.py` (LaMa) | | libre |

## Tools still to build
| Tool | Who | Status |
|---|---|---|
| Build script: apply translations to a game copy (exe + monologues) | | libre |
| Image pipeline: extract textures, erase text (LaMa), render EN/FR, comparison sheets | | libre |
| Font: check glyphs, accents via remapping (optional) | | libre |
| In-game check of monologues | | libre |
