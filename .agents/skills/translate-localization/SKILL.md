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
2. **Read glossary**: open `.agents/skills/translate-localization/glossary.json` for `<lang>`. If core terms are `null`, establish them consistently before batch-translating (and save them to `glossary.json`).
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
5. **Apply** (validates all entries before writing, appends ` #src:<8hex>`, auto-prunes orphan keys, writes UTF-8 BOM + trailing newline):
   ```bash
   python3 scripts/sync_localization.py apply --lang <lang> --input <batch.json>
   ```
6. **Verify**:
   ```bash
   python3 scripts/sync_localization.py validate --lang <lang>
   python3 scripts/check_repo.py
   ```

## Translation Rules

- **Preserve CK3 tokens verbatim**: `$key$`, `@icon!`, `[scope.Method]` / `[concept|E]`, and balanced `#...` / `#!` formatting tags. `apply` and `validate` hard-fail on any mismatch.
- **Forbidden characters**: never emit `\"`, smart quotes (`“”’`), or em-dashes (`U+2014`).
- **Voice & conciseness**: match `localization/AGENTS.md` - short, flavour-free mechanical UI labels (buttons, titles, game/AI rules, toasts); first-person `I/my` medieval prose in narrative event `_desc`.
- **Consistent terminology**: reuse the exact translations from `glossary.json` across batches and updates; leave `keep_untranslated` proper nouns (`Blóðtrú`, `Ketsudo`, `Xuedao`) intact unless the user specifies otherwise.
- **Orphans**: `apply` automatically removes orphan keys inside matched target files and logs `PRUNED <file>: <key>`. Orphan target files (no matching English file) are only reported as `ORPHAN FILE`.
- **Line breaks**: keep `\n` escape counts aligned with English unless grammar requires adjustment (emits a non-blocking warning).

## Other Commands

- Check the hash of a single English string:
  ```bash
  python3 scripts/sync_localization.py hash "Blood Mages"
  ```
