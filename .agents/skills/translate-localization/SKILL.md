---
name: translate-localization
description: Translate or incrementally update non-English CK3 Blood Mages localizations using inline SHA-256 #src:<8hex> hashes via scripts/sync_localization.py. Use ONLY when the user explicitly requests translating or updating a target language.
---

# Translate Localization (`localization/<lang>/`)

> **Guardrail**: English (`localization/english/`) is the base and single source of truth. Never create, edit, or re-translate non-English files unless the user explicitly asks.

Supported CK3 languages: `french`, `german`, `japanese`, `korean`, `polish`, `russian`, `simp_chinese`, `spanish`.

## Workflow

1. **Check sync status**:
   ```bash
   python3 scripts/sync_localization.py status --lang <lang>
   ```
2. **Check the glossary table below** for `<lang>`. If core terms are blank (`-`), establish them consistently before batch-translating and fill them in the table.
3. **Export only keys needing translation** (`missing`, `stale`, `no_hash`):
   ```bash
   python3 scripts/sync_localization.py diff --lang <lang> --file <optional_filter> --format json --limit 50
   ```
4. **Translate the batch**:
   - Write a JSON array to your scratch folder (never commit temp batch files):
     ```json
     [
       { "file": "english/bm_game_rules_l_english.yml", "key": "rule_bm_lore", "text": "..." }
     ]
     ```
   - Keep `is_passthrough: true` entries **identical** to English verbatim (the validator rejects altered pass-through values).
5. **Apply** after each batch (validates all entries before writing, appends ` #src:<8hex>`, auto-prunes orphan keys, mirrors English section comments/blank lines, writes UTF-8 BOM + trailing newline). Re-running `diff --limit 50` then automatically advances to the next untranslated batch:
   ```bash
   python3 scripts/sync_localization.py apply --lang <lang> --input <batch.json>
   ```
6. **Verify**:
   ```bash
   python3 scripts/sync_localization.py validate --lang <lang>
   python3 scripts/check_repo.py
   ```

## Translation Rules

- **Preserve CK3 tokens verbatim**: `$key$`, `@icon!`, `[scope.Method]` / `[concept|E]` (casing flags `|U`/`|L` may be adjusted for target-language grammar), and exact `#tag` / `#!` formatting/tooltip tags (e.g. `#EMP`, `#tooltip:<key>`). `apply` and `validate` hard-fail on any mismatch.
- **Forbidden characters**: never emit unescaped `"`, `\"`, `\x27`, or em-dashes (`U+2014`). Target-language quotation marks (e.g. `«...»`, `„...“`, `“...”`) are allowed.
- **Vanilla CK3 terms**: look up official translations for vanilla traits and concepts (`Wounded`, `Infirm`, `Pneumonic`, etc.) in `/Users/clarabotet/Library/Application Support/Steam/steamapps/common/Crusader Kings III/game/localization/<lang>/` rather than guessing.
- **Voice & conciseness**: match `localization/AGENTS.md` - short, flavour-free mechanical UI labels (buttons, titles, game/AI rules, toasts); first-person `I/my` medieval prose in narrative event `_desc`.
- **Core `"Blood"` branding rule**: always translate `Blood` literally as the plain word for blood in the target language (`Sangre`, `Blut`, `Sang`, `Кровь`, `血`, `피`, `Krew`, etc.). Never use target-language equivalents of *crimson / scarlet / sanguine / ichor / hemomancy*, and never replace `Lifeforce` with *vitality / life essence*.
- **Consistent terminology**: reuse the exact translations from the Glossary table below across batches and updates; keep proper nouns (`Blóðtrú`, `Ketsudo`, `Xuedao`, `Galdrastafir`, and Icelandic stave names like `Ægishjálmur`, `Vegvísir`) untranslated unless the user specifies otherwise.
- **Orphans**: `apply` automatically removes orphan keys inside matched target files and logs `PRUNED <file>: <key>`. Orphan target files (no matching English file) are only reported as `ORPHAN FILE`.
- **Line breaks**: keep `\n` escape counts aligned with English unless grammar requires adjustment (emits a non-blocking warning).

## Glossary

Keep untranslated: `Blóðtrú`, `Ketsudo`, `Xuedao`, `Galdrastafir` (and Icelandic stave names). Edit cells manually to lock in preferred terms for each language (`-` = not yet set).

| English | `french` | `german` | `japanese` | `korean` | `polish` | `russian` | `simp_chinese` | `spanish` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Blood` | - | - | - | - | - | - | - | `Sangre` |
| `Blood Acolyte` | - | - | - | - | - | - | - | `Acólito de Sangre` |
| `Blood Mage` | - | - | - | - | - | - | - | `Mago de Sangre` |
| `Blood Archmage` | - | - | - | - | - | - | - | `Archimago de Sangre` |
| `Blood Magic` | - | - | - | - | - | - | - | `Magia de Sangre` |
| `Blood Rune` | - | - | - | - | - | - | - | `Runa de Sangre` |
| `Blood Artifact` | - | - | - | - | - | - | - | `Artefacto de Sangre` |
| `Blood Shrine` | - | - | - | - | - | - | - | `Santuario de Sangre` |
| `Blood Golem` | - | - | - | - | - | - | - | `Gólem de Sangre` |
| `Blood Focus` | - | - | - | - | - | - | - | `Enfoque de Sangre` |
| `Blood Blessing` | - | - | - | - | - | - | - | `Bendición de Sangre` |
| `Blood Hunt` | - | - | - | - | - | - | - | `Cacería de Sangre` |
| `Blood Seeker` | - | - | - | - | - | - | - | `Buscador de Sangre` |
| `Blood Pit Duel` | - | - | - | - | - | - | - | `Duelo en el Foso de Sangre` |
| `Blood Shaping` | - | - | - | - | - | - | - | `Moldeado de Sangre` |
| `Lifeforce` | - | - | - | - | - | - | - | `Fuerza vital` |
| `Lifedrain` | - | - | - | - | - | - | - | `Drenaje vital` |
| `Attunement` | - | - | - | - | - | - | - | `Sintonía` |
| `Covenant` | - | - | - | - | - | - | - | `Pacto` |
| `Ancient` (discipline) | - | - | - | - | - | - | - | `Ancestral` |
| `Wisdom` (discipline) | - | - | - | - | - | - | - | `Sabiduría` |
| `Fortune` (discipline) | - | - | - | - | - | - | - | `Fortuna` |
| `Radiance` (discipline) | - | - | - | - | - | - | - | `Resplandor` |
| `Cunning` (discipline) | - | - | - | - | - | - | - | `Astucia` |
| `Fury` (discipline) | - | - | - | - | - | - | - | `Furia` |
| `Grant` | - | - | - | - | - | - | - | `Otorgar` |
| `Drain` | - | - | - | - | - | - | - | `Drenar` |
| `Heal` | - | - | - | - | - | - | - | `Sanar` |
| `Convert to` | - | - | - | - | - | - | - | `Convertir a` |
| `Upgrade` / `Gain` / `Master` | - | - | - | - | - | - | - | `Mejorar` / `Obtener` / `Dominar` |
| `Back` | - | - | - | - | - | - | - | `Volver` |

## Other Commands

- Check the hash of a single English string:
  ```bash
  python3 scripts/sync_localization.py hash "Blood Mages"
  ```
