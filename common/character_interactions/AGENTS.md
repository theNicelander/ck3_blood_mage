# Character Interactions (`common/character_interactions/`)

Copy neighbor. For exclusive modal options (`send_options_exclusive = yes`), use skill `add-interaction-send-options`.

- **Cost & validity**: declare `cost` once; never deduct in `on_accept`. Cheap checks first in `is_shown`; affordability in `is_valid` / `is_valid_showing_failures_only`. Never skip validity with `is_ai = yes`.
- **Contextual highlight**: use `is_highlighted = { ... }` + `highlighted_reason = <loc_key>` to highlight actionable right-click interactions (e.g. `bm_heal_ailment` when target has an ailment and actor can afford the cure).
- **AI**: `ai_targets` (`self`, `dynasty`, `family`, `spouses`, `children`, `courtiers`, `councillors`, `liege`), `ai_frequency`, `ai_potential` (actor scope only, no `recipient`!), `ai_will_do` (`add` first, `factor = 0` vetoes last), `ai_accept`. Check health/Lifeforce/piety/opinion before harmful acts; state unverified AI frequency in summary.
- **Categories & priority**: never add custom `common/character_interaction_categories/` (contiguous `index` collides with overhauls like EK2/PoD and CTDs on right-click). Use `interaction_category_friendly` (Personal) for self/friendly/utility rites and `interaction_category_hostile` (Hostile) for offensive rites, with `common_interaction = yes` and `interface_priority = 150..999` so BM rites pin above vanilla/overhaul actions.
- **Icons**: copy `gfx/interface/icons/traits/bm_interactions.dds` → `gfx/interface/icons/character_interactions/<name>.dds`. Keep `.dds` synced on rename/delete. Never prefix interaction loc with `@bm_ancient_discipline_icon!` (each interaction's `.dds` already sets its icon).
- **Debug log** (`on_accept` / executions):
```ck3
# Target interaction:
debug_log = "BloodMageInteraction: <name> (<opt>) | Actor: [actor.GetShortUINameNoTooltip] (ID:[actor.GetID], [Select_CString(actor.IsPlayer, 'Player', 'AI')]) -> Recipient: [recipient.GetShortUINameNoTooltip] (ID:[recipient.GetID], [Select_CString(recipient.IsPlayer, 'Player', 'AI')]) | Rel: [actor.Custom2('RelationToMeShort', recipient)] | Tag: [actor.Custom2('bm_debug_relation_tags', recipient)] | Opinion: [actor.GetOpinionOf( recipient )]"
# Self-cast:
debug_log = "BloodMageSelfCast: <name> (<opt>) | Actor: [actor.GetShortUINameNoTooltip] (ID:[actor.GetID], [Select_CString(actor.IsPlayer, 'Player', 'AI')])"
# Execution (lifedrain_execution_effect): same as target using scope:executioner -> scope:victim, prefix "BloodMageExecution: lifedrain"
```
- **AI tuning**: ratios come from weights (engine scores every actor/recipient/option combo), not dice. Role match: `scope:actor.cp:councillor_steward ?= scope:recipient` (also `_chancellor`, `_marshal`, `_spymaster`, `_court_chaplain`). AI-only option veto = `factor = 0` in `ai_will_do`. Check ratios: `python3 scripts/tally_ai_actions.py <debug.log>`.
- **Scripted edits**: files mix CRLF/LF; match the exact bytes of the target region (check with `od -c`), never blanket-normalise.
- **Git**: sandbox blocks `.git/index.lock`; run only `git add/commit/push` with `BypassSandbox: true`.
