---
name: build-editions
description: >-
  Build and validate sibling CK3 1.19/1.20 (Overhaul) and 1.21 (Vanilla+) release
  folders + .mod files, and manage declarative compat_119 modifier/symbol mappings
  and pre-1.21 overrides. Use when adding 1.20/1.21-only modifiers, updating
  Workshop IDs, or packaging releases.
---

# Build Dual Editions (CK3 1.19/1.20 Overhaul + 1.21 Vanilla+)

Full 1.19 vs 1.20 vs 1.21 diff matrix: `docs-ai/architecture/blood-mage-version-compatibility.md`.

## Sibling Layout (`.../Crusader Kings III/mod/`)

- `ck3_blood_mage/` - git repo (1.21 source of truth).
- `ck3_blood_mage_119/` + `.mod` - `[1.19/1.20] Blood Mages [Nicelander]`, `supported_version="1.*"`, `remote_file_id="3470491478"` (AGOT/LotR 1.19 + EK2 1.20).
- `ck3_blood_mage_121/` + `.mod` - `[1.21] Blood Mages [Nicelander]`, `supported_version="1.21.*"`, placeholder ID (`WORKSHOP_ID_121` in `scripts/build_editions.py`).

## Commands

- Build + validate both editions + `.mod` + cross-linked `README.md` / `description.txt`:
  `python3 scripts/build_editions.py` (or `--only 119` / `--only 121`)
- Standalone 1.19/1.20 validation against **both** `scripts/vanilla_119_definitions.json` and `scripts/vanilla_120_definitions.json`:
  `python3 scripts/check_119_compat.py` (or `--build-tmp` for hermetic temp-dir verification; runs automatically in pre-commit hook `check-ck3-119-compat`).
- Publish to Steam Workshop (runs `scripts/build_editions.py --only <ed>` + pushes to Steam with `description.txt` by default; add `--dry-run` to inspect, `--no-update-description` to skip description):
  `./scripts/publish-steam-workshop.sh --edition <119|121|both> [--notes-file RELEASE_NOTES.md] [--dry-run]`

## Declarative `compat_119` Rules

- **Modifiers** (`scripts/modifiers_{character,county,domicile}_allowlist.json`): every 1.20/1.21-only modifier MUST declare `"compat_119": "<1.19_and_1.20_name>"` (1:1 rename) or `"compat_119": null` (strip line). Pre-commit validates against both 1.19 and 1.20 definitions.
  - Add new modifier: `python3 scripts/check_modifiers.py --add <mod> --scope <character|county|domicile> --compat-119 <1.19_name|null>`
- **Non-modifier symbols & stripped subsystems** (`scripts/compat_119_symbols.json` + `scripts/build_editions.py`):
  - `lifestyle_scholar` is duplicated with `scholar` in the 1.19/1.20 build so both 1.19 (`scholar`) and 1.20 (`lifestyle_scholar`) work (harmless unknown-trait warning on the absent one); 1.21 keeps only `lifestyle_scholar`.
  - `strip_paths` removes custom religions, Icelandic culture (`common/culture` + `history/cultures` + `bm_icelandic_culture.txt`), and all buildings (`common/buildings`, `common/districts`, `common/domiciles` + domicile support scripts/loc); 1.19 README/description also strip those sections.
