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
7. **Full-language consistency-first batching (`run_workflow`)**: for >5 files, consistency is king; never fan out blindly before anchoring core terms:
   - **Lock glossary first**: ensure recurring mod terms (`Minor/Major/Superior Lifeforce`, `Drain Memory`, `Blood Curse`, `House Covenant`, `health/coping/old-age traits`, `inscribe`) are locked in the Glossary or worker prompt before fanning out.
   - **Anchor core UI files first** (single sequential batch): translate `bm_traits`, `bm_interactions`, `bm_decisions`, `bm_game_rules`, and `bm_modifiers` together so interaction/decision names match 1:1 with AI rules and modifiers.
   - **Fan out remaining files in parallel**: partition the rest into disjoint ~150-300 key batches via `run_workflow` (`parallel`, `workspace="inherit"`), passing the locked glossary + core UI names. Have each worker write its batch JSON to its *own* scratch dir or `/tmp` (never the parent conversation's scratch dir, which is sandbox-blocked for child workers), and never run `git`.
   - **Run a duplicate-hash consistency audit** after all batches finish (`python3 scripts/sync_localization.py audit --lang <lang>`) and unify any genuine drift before committing.

## Translation Rules

- **Preserve CK3 tokens verbatim**: `$key$`, `@icon!`, `[scope.Method]` / `[concept|E]` (casing flags `|U`/`|L` may be adjusted for target-language grammar), and exact `#tag` / `#!` formatting/tooltip tags (e.g. `#EMP`, `#tooltip:<key>`). `apply` and `validate` hard-fail on any mismatch.
- **Forbidden characters**: never emit unescaped `"`, `\"`, `\x27`, or em-dashes (`U+2014`, including Chinese double `U+2014`; use `：`, `，`, or `（...）`). Target-language quotation marks (e.g. `«...»`, `„...“`, `“...”`, `「...」`) are allowed.
- **Vanilla CK3 terms**: look up official translations for vanilla traits and concepts (`Wounded`, `Infirm`, `Pneumonic`, etc.) in `/Users/clarabotet/Library/Application Support/Steam/steamapps/common/Crusader Kings III/game/localization/<lang>/` rather than guessing. For full-language fan-outs, pre-extract `traits_l_english.yml` vs `traits_l_<lang>.yml` into `/tmp/vanilla_traits_<lang>.json` so parallel workers can read it directly.
- **Voice & conciseness**: match `localization/AGENTS.md` - short, flavour-free mechanical UI labels (buttons, titles, game/AI rules, toasts); first-person `I/my` medieval prose in narrative event `_desc`.
- **Core `"Blood"` branding rule**: always translate `Blood` literally as the plain word for blood in the target language (`Sangre`, `Blut`, `Sang`, `Кровь`, `血`, `피`, `Krew`, etc.). Never use target-language equivalents of *crimson / scarlet / sanguine / ichor / hemomancy*, and never replace `Lifeforce` with *vitality / life essence*.
- **Consistent terminology**: reuse the exact translations from the Glossary table below across batches and updates; keep proper nouns (`Blóðtrú`, `Ketsudo`, `Xuedao`, `Galdrastafir`, and Icelandic stave names like `Ægishjálmur`, `Vegvísir`) untranslated unless the user specifies otherwise.
- **Orphans**: `apply` automatically removes orphan keys inside matched target files and logs `PRUNED <file>: <key>`. Orphan target files (no matching English file) are only reported as `ORPHAN FILE`.
- **Line breaks**: keep `\n` escape counts aligned with English unless grammar requires adjustment (emits a non-blocking warning).
- **Spanish CK3 tokens**:
  - `[scope.GetHerHim]` renders clitic `lo`/`la` (not `él`/`ella`). `WRONG:` `en [recipient.GetHerHim]` (`en lo`/`en la`); `RIGHT:` enclitic/pre-verbal (`moldear[recipient.GetHerHim]`, `matar[recipient.GetHerHim]`).
  - Character `*Possessive` tokens (`GetShortUINamePossessive`, `GetUINamePossessive`) omit `de` in Spanish (unlike deity `*GodNamePossessive`, which includes `de`/`del`), and `sync_localization.py` requires exact `[...]` parity. `WRONG:` `[recipient.GetShortUINamePossessive] pies`; `RIGHT:` `los pies de [recipient.GetShortUINamePossessive]`.
  - Use `|lE` on mid-sentence concepts (`[piety|lE]`, `[culture|lE]`), `tú` in UI/tooltips, and first-person `yo`/`mi` in event `_desc`.

## Glossary

Keep untranslated: `Blóðtrú`, `Ketsudo`, `Xuedao`, `Galdrastafir` (and Icelandic stave names). Edit cells manually to lock in preferred terms for each language.

| English | `spanish` | `simp_chinese` | `french` | `german` | `japanese` | `korean` | `polish` | `russian` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Blood` | `Sangre` | `血` | `Sang` | `Blut` | `血` | `피` | `Krew` | `Кровь` |
| `Blood Acolyte` | `Acólito de Sangre` | `血之侍僧` | `Acolyte de sang` | `Blutakolyth` | `血の侍祭` | `피의 시종` | `Akolita Krwi` | `Послушник Крови` |
| `Blood Mage` | `Mago de Sangre` | `血法师` | `Mage de sang` | `Blutmagier` | `血魔術師` | `피의 마법사` | `Mag Krwi` | `Маг Крови` |
| `Blood Archmage` | `Archimago de Sangre` | `血大法师` | `Archimage de sang` | `Bluterzmagier` | `血大魔術師` | `피의 대마법사` | `Arcymag Krwi` | `Архимаг Крови` |
| `Blood Magic` | `Magia de Sangre` | `血魔法` | `Magie de sang` | `Blutmagie` | `血魔術` | `피의 마법` | `Magia Krwi` | `Магия Крови` |
| `Blood Rune` | `Runa de Sangre` | `血符文` | `Rune de sang` | `Blutrune` | `血のルーン` | `피의 룬` | `Runa Krwi` | `Руна Крови` |
| `Blood Artifact` | `Artefacto de Sangre` | `血宝物` | `Artéfact de sang` | `Blutartefakt` | `血の宝物` | `피의 유물` | `Artefakt Krwi` | `Артефакт Крови` |
| `Blood Shrine` | `Santuario de Sangre` | `血神龛` | `Sanctuaire de sang` | `Blutschrein` | `血の祠` | `피의 성소` | `Kapliczka Krwi` | `Святилище Крови` |
| `Blood Golem` | `Gólem de Sangre` | `血魔像` | `Golem de sang` | `Blutgolem` | `血のゴーレム` | `피의 골렘` | `Golem Krwi` | `Голем Крови` |
| `Blood Focus` | `Enfoque de Sangre` | `血聚焦` | `Focaliseur de sang` | `Blutfokus` | `血の焦点` | `피의 집중체` | `Skupienie Krwi` | `Фокус Крови` |
| `Blood Blessing` | `Bendición de Sangre` | `血之祝福` | `Bénédiction de sang` | `Blutsegen` | `血の祝福` | `피의 축복` | `Błogosławieństwo Krwi` | `Благословение Крови` |
| `Blood Hunt` | `Cacería de Sangre` | `血猎` | `Chasse de sang` | `Blutjagd` | `血の狩り` | `피의 사냥` | `Polowanie Krwi` | `Охота Крови` |
| `Blood Seeker` | `Buscador de Sangre` | `寻血者` | `Chercheur de sang` | `Blutsucher` | `血の探究者` | `피의 탐구자` | `Poszukiwacz Krwi` | `Искатель Крови` |
| `Blood Pit Duel` | `Duelo en el Foso de Sangre` | `血坑决斗` | `Duel dans la fosse de sang` | `Blutgrubenduell` | `血の闘技場決闘` | `피의 구덩이 결투` | `Pojedynek w Jamie Krwi` | `Поединок в Яме Крови` |
| `Blood Shaping` | `Moldeado de Sangre` | `血塑` | `Façonnage de sang` | `Blutformung` | `血の形成` | `피의 조형` | `Kształtowanie Krwi` | `Формовка Крови` |
| `Lifeforce` | `Fuerza vital` | `生命力` | `Force vitale` | `Lebenskraft` | `生命力` | `생명력` | `Siła życiowa` | `Жизненная сила` |
| `Lifedrain` | `Drenaje vital` | `生命汲取` | `Drain vital` | `Lebensentzug` | `生命吸収` | `생명 흡수` | `Wysysanie życia` | `Вытягивание жизни` |
| `Attunement` | `Sintonía` | `共鸣` | `Syntonie` | `Einstimmung` | `同調` | `조율` | `Zestrojenie` | `Сонастройка` |
| `Covenant` | `Pacto` | `契约` | `Pacte` | `Bund` | `盟約` | `서약` | `Przymierze` | `Завет` |
| `Ancient` (discipline) | `Ancestral` | `远古` | `Ancien` | `Uralt` | `太古` | `고대` | `Pradawny` | `Древний` |
| `Wisdom` (discipline) | `Sabiduría` | `智慧` | `Sagesse` | `Weisheit` | `叡智` | `지혜` | `Mądrość` | `Мудрость` |
| `Fortune` (discipline) | `Fortuna` | `命运` | `Fortune` | `Glück` | `幸運` | `행운` | `Fortuna` | `Удача` |
| `Radiance` (discipline) | `Resplandor` | `光辉` | `Éclat` | `Glanz` | `輝き` | `광휘` | `Blask` | `Сияние` |
| `Cunning` (discipline) | `Astucia` | `诡诈` | `Ruse` | `List` | `狡猾` | `교활` | `Przebiegłość` | `Хитрость` |
| `Fury` (discipline) | `Furia` | `狂怒` | `Fureur` | `Zorn` | `激怒` | `격노` | `Furia` | `Ярость` |
| `Grant` | `Otorgar` | `赐予` | `Accorder` | `Gewähren` | `授ける` | `부여` | `Przyznaj` | `Даровать` |
| `Drain` | `Drenar` | `汲取` | `Drainer` | `Entziehen` | `吸収する` | `흡수` | `Wyssij` | `Вытянуть` |
| `Heal` | `Sanar` | `治疗` | `Guérir` | `Heilen` | `癒やす` | `치유` | `Ulecz` | `Исцелить` |
| `Convert to` | `Convertir a` | `转为` | `Convertir en` | `Konvertieren zu` | `転じる` | `전환` | `Nawróć na` | `Обратить в` |
| `Upgrade` / `Gain` / `Master` | `Mejorar` / `Obtener` / `Dominar` | `升级` / `获得` / `精通` | `Améliorer` / `Obtenir` / `Maîtriser` | `Verbessern` / `Erlangen` / `Meistern` | `強化` / `獲得` / `極める` | `강화` / `획득` / `숙달` | `Ulepsz` / `Zdobądź` / `Opanuj` | `Улучшить` / `Получить` / `Освоить` |
| `Back` | `Volver` | `返回` | `Retour` | `Zurück` | `戻る` | `뒤로` | `Wstecz` | `Назад` |
| `Minor / Major / Superior Lifeforce` | `Fuerza vital menor / mayor / superior` | `微弱 / 强效 / 卓越生命力` | - | - | - | - | - | `Малая / большая / высшая жизненная сила` |
| `Drain Memory` | `Drenar recuerdos` | `汲取记忆` | - | - | - | - | - | `Поглотить память` |
| `Blood Curse` | `Maldición de Sangre` | `血之诅咒` | - | - | - | - | - | `Проклятие крови` |
| `House Covenant` | `Pacto de Casa` | `家族契约` | - | - | - | - | - | `Завет дома` |
| `Covenant of the Ancient` | `Pacto Ancestral` | `远古契约` | - | - | - | - | - | `Завет Древности` |
| `Ancient / Wise / Fortunate / Radiant / Cunning / Furious Blood` | `Sangre ancestral / sabia / afortunada / radiante / astuta / furiosa` | `远古 / 智慧 / 命运 / 光辉 / 诡诈 / 狂怒之血` | - | - | - | - | - | `Древняя / мудрая / удачливая / сияющая / хитрая / яростная кровь` |

## Other Commands

- Check the hash of a single English string:
  ```bash
  python3 scripts/sync_localization.py hash "Blood Mages"
  ```
