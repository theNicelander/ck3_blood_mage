---
name: build-editions
description: >-
  Build and validate sibling CK3 1.19 and 1.21 release folders + .mod files,
  and manage declarative compat_119 modifier/symbol mappings and 1.19 overrides.
  Use when adding 1.20/1.21-only modifiers, updating Workshop IDs, or packaging releases.
---

# Build Dual Editions (CK3 1.19 + 1.21)

## Sibling Layout (`.../Crusader Kings III/mod/`)

- `ck3_blood_mage/` - git repo (1.21 source of truth).
- `ck3_blood_mage_119/` + `.mod` - `[1.19] Blood Mages [Nicelander]`, `remote_file_id="3470491478"`.
- `ck3_blood_mage_121/` + `.mod` - `[1.21] Blood Mages [Nicelander]`, placeholder ID (`WORKSHOP_ID_121` in `scripts/build_editions.py`).

## Commands

- Build both editions + `.mod` + cross-linked `README.md` / `description.txt`:
  `python3 scripts/build_editions.py` (or `--only 119` / `--only 121`)
- Validate 1.19 output against `scripts/vanilla_119_definitions.json`:
  `python3 scripts/check_119_compat.py` (or `--build-tmp` for hermetic temp-dir verification; runs automatically in pre-commit hook `check-ck3-119-compat`).

## Declarative `compat_119` Rules

- **Modifiers** (`scripts/modifiers_{character,county,domicile}_allowlist.json`): every 1.20/1.21-only modifier MUST declare `"compat_119": "<1.19_name>"` (1:1 rename) or `"compat_119": null` (strip line). Pre-commit (`scripts/check_modifiers.py`) validates against `scripts/vanilla_119_definitions.json`.
  - Add new modifier: `python3 scripts/check_modifiers.py --add <mod> --scope <character|county|domicile> --compat-119 <1.19_name|null>`
- **Non-modifier symbols & overrides** (`scripts/compat_119_symbols.json`):
  - `traits` (`lifestyle_scholar` -> `scholar`), `innovations` (`innovation_prosperity_01` -> `innovation_development_01`), `culture_parameters` (1.21 port/fishermen params -> 1.19 equivalents or `null`), `domicile_types` (`ecclesiastical_domicile`, `merchant_company` -> `null`), `strip_paths` (religions, 1.21 districts/sub-buildings). Icelander culture (`bm_icelandic`) is carried over to 1.19.
  - `scripts/compat_119_overrides/`: holds pre-1.21 7-tier Blood Temple duchy building (`type = duchy_capital`, no `blodtru_religion`) + matching `bm_buildings_l_english.yml`.
- **1.19.0.6 baseline facts**: `DEFAULT_PIETY_LEVEL_CAP`, `character_max_piety_level_add`, aging traits (`clouded_eyes`, `faltering_heart`, `fragile_bones`, `withering_mind`), `east_asian_estate`, `japanese_manor`, and `window_situation_list.gui` all exist in 1.19.0.6.
