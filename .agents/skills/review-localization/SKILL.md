---
name: review-localization
description: Write or audit CK3 Blood Mages English localization for conciseness, pure mechanical UI labels, and verb/term consistency. Use whenever adding new decisions, interactions, events, game rules, or reviewing existing localization/english/*.yml files.
---

# Review & Write Localization (`localization/english/`)

Rules live in `localization/AGENTS.md`. Follow this checklist before committing any loc change.

## 1. Where flavour is allowed vs forbidden

- **Allowed**: narrative event `_desc`, decision `_desc`, faith/lore `_desc`.
- **Forbidden (pure mechanical labels only)**:
  - Decision names, `_confirm` buttons, option-widget labels
  - Interaction names, `send_option` labels
  - Event titles and **all** event choice buttons (including random/narrative events)
  - Game rule names, setting labels, AI rule descriptions
  - Toast titles (short Title Case, prefixed with `@bm_ancient_discipline_icon!`)

## 2. Standard UI Verbs (no synonyms)

| Mechanic | Required Form | Forbidden Synonyms |
| :--- | :--- | :--- |
| Give trait / resource / magic | `Grant <X>` | Empower, Imbue, Infuse, Bestow, Instill, Impart, Strengthen, Make Them a... |
| Drain trait / memory / Lifeforce | `Drain <X>` | Siphon, Drink, Claim, Steal, Devour, Take, Seize, Absorb, Harvest |
| Heal wound / trait | `Heal <X>` | Purge, Cleanse, Cure, Soothe, Rejuvenate, Ease, Mend, Eradicate, Dispel |
| Convert faith / culture | `Convert to <X>` | Embrace the roots of, Follow the way of, Walk the path of, Reshape |
| Education | `Upgrade / Gain / Master <Skill>` | Enhance my..., Attain legendary... |
| Cancel / retreat / close | `Back` (or `Finish` / `Continue`) | Cancel Rite, Perhaps another time..., Let them go..., Withdraw... |

## 3. Terminology & Alignment

- Always `Lifeforce` (capitalized; never `vitality`, `life essence`, or lowercase `lifeforce` in UI).
- Always `Lifedrain` (one word; never `Life drain`).
- Always `blood` (mod trademark; never `crimson`, `scarlet`, `sanguine`, `vermilion`, `carmine`, `ichor`, `lifeblood`, or `hemomancy`).
- Use exact vanilla trait names (`Wounded`, `Severely Injured`, `Brutally Mauled`, `Infirm`, `Gout Ridden`, `Pneumonic`, `Raider`) and categories (`health traits`, `coping traits`, `old-age traits`; never `ailments` or `afflictions`).
- Game & AI rules: short parallel settings (`Yes` / `Landed Only` / `No`, `None` / `Iceland` / `Tsushima` / `Both`); omit redundant `(Default)`/`(Vanilla)` tags; AI rule names and descriptions must match exact interaction names.
- Never repeat costs, stats, or native triggers in button labels or hover tooltips.

## 4. Event Flavour Voice (Northern Lords `fp1` Style)

For narrative event `_desc` (the only place flavour belongs; buttons/titles stay pure mechanical labels):
- **First-person ruler POV (`I/my`)**: ruler thinks in their own voice (`I spread...`, `My courtier...`). Never royal `we` or D&D-narrator `You descend...` (reserve `you/your` for tooltips).
- **Blunt, physical, unsentimental**: treat blood rites as craft and ruler's business (chalk, clay, iron grates, parchment, bowls, sweat), like vanilla `fp1` blot/holmgang events. Use natural contractions and sparing `#EMP ...#!`.
- **Tight length**: repeatable menus = 2-3 sentences (~25-45w) ending in a direct question; one-shot rituals/duels = 2-3 short paragraphs (~45-80w).
- **Ban AI slop**: no `not merely X, but Y`, `neither X nor Y, only...`, `air grows thick`, `tendrils`, `beacon`, `conduit`, `mortal vessel`, `essence`, modernisms (`biology`, `superhuman`, `neural pathways`), or smart quotes `“”`.

## 5. Audit Commands

Extract event desc keys from `events/**/*.txt` (`desc = <key>`) rather than grepping `\.desc` alone in loc (`.victor_desc`, `.loser_desc`, `.desc_retry`, `.desc_escort` get missed otherwise). Use `grep -rniE` (not `rg`, which is unavailable in the sandbox).

```bash
# Check forbidden terms across English loc
grep -rniE "\b(vitality|crimson|scarlet|sanguine|vermilion|carmine|ichor|lifeblood|hemomanc[a-z]*|ailment|affliction|eradicate|dispel|cleanse|purge|mend|cure)\b" localization/english/

# Check synonym drift in options/buttons
grep -rniE "(empower|imbue|infuse|bestow|instill|impart|soothe|rejuvenate|exsanguination)" localization/english/

# Check AI-slop tells, modernisms, and smart quotes (case-insensitive; use | not [] for UTF-8 on BSD grep)
grep -rniE "(not merely|air grows thick|tendrils|superhuman|biology|neural pathways|mortal vessel|“|”|’)" localization/english/

# Check lowercase lifeforce (case-sensitive; never combine with -i)
grep -rnE "\blifeforce\b" localization/english/

# Full repo validation (BOM, trailing newline, quotes, em-dashes)
python3 scripts/check_repo.py
```
