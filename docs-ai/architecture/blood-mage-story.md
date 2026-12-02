# Blood Mage Story (`bm_blood_mage_story`)

## Executive Summary

Character-bound story cycle powering the "Blood Magic" Situation panel (`window_situation_list.gui`) for Blood Mage rulers. Provides dedicated management interface for living dynasty blood mages, court blood mages, and blood golems, alongside blood magic decisions shared with the realm Decisions tab.

## Story Architecture & Rosters

| Component | Scope / Target | Content / Members | Update Trigger |
| --- | --- | --- | --- |
| **Living Dynasty Roster** | Story variable list | All living dynasty members with any Blood Mage tier trait (`is_blood_mage_any_tier_trigger`) | `bm_refresh_blood_magic_rosters_effect` |
| **Court Blood Mages** | Story variable list (`bm_court_blood_mages`) | Courtiers possessing any Blood Mage tier trait (`is_blood_mage_any_tier_trigger`), excluding Blood Golems | Roster refresh effect (`bm_refresh_blood_magic_rosters_effect`) |
| **Blood Golem Roster** | Story variable list | Courtiers belonging to the Golem house (`bm_house_golem`) | Creation, shaping, death, or roster refresh effect |
| **Lifeforce Counters** | Story variables | Cached counts of Minor, Major, and Superior Lifeforce modifiers (`bm_lifeforce_minor_stacks`, `bm_lifeforce_major_stacks`, `bm_lifeforce_superior_stacks`) | Roster refresh (strips and recount stacks) |
| **Custom Status Display** | Customizable localization | Real-time readout of tier (`BM_BLOOD_MAGE_TIER_DISPLAY`), disciplines (mage disciplines), Lifeforce stacks, active Attunement, and inscribed Galdrastafir Blood Rune (`BM_BLOOD_MAGE_STAVE_DISPLAY`) | `BM_BLOOD_MAGE_INFORMATION_STRING` evaluated on view |
| **Situation Decisions** | Shared decisions (visible in Situation and Decisions tab) | All Blood Mage rituals (including Distillation in Minor & Transmute/Burn in Major), manifestations, tier ascension, stave carving, captive brokers, harvesting, blood hunts, and blood cult conversion actions | Story cycle decision list (`bm_cast_blood_magic_minor_decision`, `bm_cast_blood_magic_major_decision`, `bm_cast_blood_magic_superior_decision`, `bm_manifest_lifeforce_decision`, `bm_elevate_blood_mage_tier_decision`, `bm_empower_bloodline_decision`, `bm_carve_galdrastafir_decision`, `bm_ritual_spar_decision`, `mass_lifedrain_prisoners_decision`, `bm_buy_captives_decision`, `seek_power_decision`, `become_blood_cultist_decision`, `bm_repair_blodtru_reformation_decision`) |

## Lifecycle & Synchronization

- **Creation:** Initiated once per character via `bm_ensure_blood_mage_story_effect` upon acquiring `lifestyle_blood_mage`.
- **Hooks:** Hooked on game start (`bm_blood_mage_story_on_actions.txt`), birth on-actions (`bm_blood_mage_prevalence_on_actions.txt`), and yearly pulse (`bm_yearly_pulse.txt`), which also drives the interpersonal narrative event pulse (`bm_interpersonal_events`).
- **Destruction:** Ends on character death; reinitialized on successor if they are a blood mage.
- **Roster Snapshot Rule:** Golem and courtier lists are static snapshots. Must invoke `bm_refresh_blood_magic_rosters_effect` whenever golems or court blood mages are created, recruited, or killed.
- **Lifeforce Recount Rule:** Because CK3 script cannot query dynamic modifier stack counts, the refresh effect temporarily removes and re-adds Lifeforce modifiers to recount exact totals. Refresh effects must have zero side effects triggered by modifier changes.
- **Icon Branching Rule:** Story cycle `icon.trigger` blocks evaluate in the `story` scope; any character trait checks (`has_trait`) must explicitly scope into `story_owner = { ... }`.

## File Map

| Piece | File |
| --- | --- |
| Story definition | `common/story_cycles/bm_blood_mage_story.txt` |
| Story initialization (`bm_ensure_blood_mage_story_effect`) | `common/scripted_effects/bm_blood_mage_lifecycle_effects.txt` |
| Roster & Lifeforce refresh (`bm_refresh_blood_magic_rosters_effect`) | `common/scripted_effects/bm_blood_mage_story_list_effects.txt` |
| Story script values | `common/script_values/bm_blood_mage_story_values.txt` |
| Story creation on-actions | `common/on_action/bm_blood_mage_story_on_actions.txt` |
| Prevalence story hooks | `common/on_action/bm_blood_mage_prevalence_on_actions.txt` |
| Custom localization | `common/customizable_localization/bm_blood_mage_story_custom_loc.txt` |
| GUI Panel definition | `gui/window_situation_list.gui` |
| Localization | `localization/english/bm_blood_mage_story_l_english.yml` |
