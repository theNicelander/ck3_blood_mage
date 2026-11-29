# Localization (`localization/`)

- **English only**: edit `localization/english/` exclusively; other languages generated separately. Grep loc to verify intended mechanics.
- **Sibling keys** (never omit):
  - Decision: `<id>`, `_desc`, `_tooltip`, `_confirm`
  - Trait track: `<trait>_<track>`, `<trait>_<track>_desc`
  - Faith: `<faith>`, `_adj`, `_adherent`, `_adherent_plural`, `_desc`
- **Format**: UTF-8 BOM, trailing newline. Never use `\x27` hex escapes (illegal break error) or `\"` escaped double quotes (`Stray characters after closing quote` in `check_repo.py`); use literal `'`.
- **Trigger loc scoping**: `custom_description` cannot resolve bare `[recipient.GetShortUIName]`. Pass `subject = scope:recipient` + `[CHARACTER.GetShortUIName]` (`object` → `[TARGET_CHARACTER.GetShortUIName]`).
- **Important actions**: never put `($NUM$)` or `(NUM)` in `_combined_group_label` (engine appends count; `$NUM$` renders raw).
- **No hover-text bloat**: keep option hover text (`current_description`, decision/event tooltips) to a concise 1-liner; never repeat stats, costs, multi-tier tables, or native triggers (`piety_level`, `has_trait`, `has_character_modifier`, `gold`, etc.) that CK3 already renders in the effect/cost panel.
- **Short mechanical UI labels**: buttons, event choices, decision/interaction names, confirm buttons, game/AI rules, and toasts must be short, direct, and flavour-free (flavour belongs only in narrative `_desc`). Match AI rule names/descs to exact interaction names (`AI: Drain Traits`, `AI: Drain Memory`, `AI: Grant Blood Magic`).
- **Standard UI verbs** (one verb per mechanic; never invent synonyms like `Empower`, `Imbue`, `Infuse`, `Bestow`, `Instill`, `Impart`, `Siphon`, `Claim`, `Devour`, `Purge`, `Cleanse`, `Cure`, `Soothe`, `Rejuvenate`, `Ease`, `Mend`):
  - Give trait/resource: `Grant <Trait/Resource>` (e.g. `Grant Athletic`, `Grant Blood Magic`)
  - Steal trait/memory/Lifeforce: `Drain <Trait/Resource>` (e.g. `Drain Intellect`, `Drain Blademaster`)
  - Heal wounds/diseases/traits: `Heal <Trait/Category>` (use exact vanilla names: `Wounded`, `Severely Injured`, `Brutally Mauled`, `Infirm`, `Gout Ridden`, `Pneumonic`; categories: `health traits`, `coping traits`, `old-age traits` - never `ailments` or `afflictions`)
  - Faith/culture conversion: `Convert to <Faith/Culture>`
  - Education: `Upgrade <Skill>`, `Gain <Skill>`, `Master <Skill>`
  - Cancel/close/retreat: `"Back"` (and `"Finish"` / `"Continue"` where closing a multi-step/result event)
- **Core terms**: always `Lifeforce` (capitalized; never `vitality` or `life essence`), `Lifedrain` (one word; never `Life drain`), `blood` (never `crimson` or `sanguine`). Use skill `review-localization` when adding or auditing loc.
