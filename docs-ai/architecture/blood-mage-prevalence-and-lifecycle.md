# Blood Mage Prevalence and Lifecycle

## Executive Summary

- **What:** Lifecycle, game-start distribution, dynamic character-creation spawning, birth inheritance, world-wide population scaling, and yearly cleanup audits for Blood Mages.
- **Mandatory Entry Effects:**
  - Blood Acolyte (default entry): `bm_become_blood_acolyte_effect` (aliased by `bm_become_blood_mage_effect`). Adds `lifestyle_bm_acolyte` if not already any Blood Mage tier, initializes story cycle `bm_blood_mage_story`, sets flag `bm_blood_mage_prevalence_reviewed`.
  - Tier II / III entry: `bm_become_blood_mage_tier_2_effect` (`lifestyle_blood_mage`), `bm_become_blood_archmage_effect` (`lifestyle_bm_archmage`).
- **Spawning & Audit Hooks:**
  - **Game start (`on_game_start_after_lobby`)**: `bm_initialize_blood_mage_prevalence` sets global var `bm_game_start_prevalence_initialized`, audits pre-existing AI mages, and rolls `bm_roll_spontaneous_blood_mage_effect` across `every_ruler` (`bm_prevalence_landed_only_on`) or `every_living_character` (`bm_prevalence_landed_only_off`). `bm_initialize_starting_archmages` promotes 1/5/10/25/50/100 random landed AI rulers (Count or Duke) to `lifestyle_bm_archmage` via `bm_become_blood_archmage_effect` when `bm_starting_archmages` is non-zero and `bm_prevalence_player_only` is not active. `bm_initialize_player_starting_acolyte` grants `lifestyle_bm_acolyte` to `every_player` when `bm_player_start_acolyte_on` is active.
  - **Character creation (`on_character_created`)**: `bm_apply_blood_mage_prevalence_on_character_created` rolls `bm_roll_spontaneous_blood_mage_effect` for eligible newly created AI characters after game start (skips `ruler_designer`, Blood Golems, pre-existing mages; restricts to `is_landed = yes` or engine landed-ruler `creation_reason` flags when `bm_prevalence_landed_only_on` is active).
  - **Birth (`on_birth_child`)**: `bm_apply_blood_mage_prevalence_at_birth` evaluates both-parent inheritance, single-parent inheritance, and spontaneous rolls via `bm_roll_spontaneous_blood_mage_effect` across all 7 prevalence tiers (unaffected by `bm_prevalence_landed_only`).
  - **Yearly audit (`random_yearly_everyone_pulse`)**: `bm_review_unmarked_blood_mage_prevalence` strips traits from unreviewed AI characters under `player_only`, `one_in_10000`, and `one_in_1000`.

### Prevalence Behavior Matrix

| Rule Setting | Game Start / Created / Spontaneous Birth | Single-Parent Birth | Both-Parents Birth | AI Retention (Unreviewed) | AI Decision Weight |
| --- | --- | --- | --- | --- | --- |
| `player_only` | 0% (AI blocked) | 0% (AI blocked) | 0% (AI blocked) | 0% (stripped) | 0 (AI disabled) |
| `one_in_10000` | 0.01% (`1` in `10000`) | 1.25% (`1` in `80`) | 5% | 5% retention | 0.05x |
| `one_in_1000` | 0.10% (`1` in `1000`) | 12.5% (`1` in `8`) | 50% | 50% retention | 0.50x |
| `default` | 0.20% (`1` in `500`) | 25% | 100% | 100% | 1.0x |
| `one_in_100` | 1% | 35% | 100% | 100% | 2.0x |
| `one_in_10` | 10% | 60% | 100% | 100% | 5.0x |
| `everyone` | 100% | 100% | 100% | 100% | 10.0x |

- Inherited births roll `bm_grant_inherited_blood_mage_at_birth_effect`: 15% Tier II (`lifestyle_blood_mage`) / 85% Tier I (`lifestyle_bm_acolyte`) if either parent is a `lifestyle_bm_archmage`, else Tier I (`lifestyle_bm_acolyte`).
- Spontaneous game-start, created, and non-inheriting birth spawns always grant Tier I (`lifestyle_bm_acolyte`) and apply to AI (`is_ai = yes`) only; player starting status is governed by Ruler Designer, `bm_player_start_acolyte`, and `bm_starting_holders_blood_mage`.

## Lifecycle Pipeline

```
Acquisition (Game Start / Character Created / Birth / Decision / Event)
  |
  +-> Eligibility Triggers: bm_is_eligible_for_prevalence_spawn_trigger / bm_is_eligible_for_created_prevalence_spawn_trigger
  +-> Spontaneous Roll: bm_roll_spontaneous_blood_mage_effect
  +-> Entry Effect: bm_become_blood_acolyte_effect
        +-> add_trait = lifestyle_bm_acolyte (if not already a Blood Mage)
        +-> bm_ensure_blood_mage_story_effect (creates situation story panel)
        +-> add_character_flag = bm_blood_mage_prevalence_reviewed
```

- **Childbirth Milestone:** When a child is born (`on_birth_child` -> `bm_on_birth_fortune_xp`), any blood mage parent receives **+1 Minor Lifeforce** (`lifeforce_modifier_minor`) or **+1 Major Lifeforce** (`lifeforce_modifier_major`) if the newborn inherits Blood Magic, and +2 `ancient` XP (+4 if the newborn inherits the trait; doubled by Superior Feingur). Superior Feingur adds a 33% fallback awakening roll for single-parent births (~25% -> ~50% on `default`).

## Where the details live

| Piece | File |
| --- | --- |
| Lifecycle & roll scripted effects | `common/scripted_effects/bm_blood_mage_lifecycle_effects.txt` |
| Eligibility scripted triggers | `common/scripted_triggers/bm_triggers.txt` |
| Game-start & player-start on-actions | `common/on_action/bm_blood_mage_story_on_actions.txt` |
| Character-created & birth on-actions | `common/on_action/bm_blood_mage_prevalence_on_actions.txt` |
| Yearly pulse on-actions | `common/on_action/bm_yearly_pulse.txt` |
| Prevalence AI modifiers | `common/scripted_modifiers/bm_blood_mage_prevalence_modifiers.txt` |
| Character templates | `common/scripted_character_templates/bm_character_templates.txt` |
| Prevalence & start game rules | `common/game_rules/bm_game_rules.txt` (`bm_blood_mage_prevalence`, `bm_prevalence_landed_only`, `bm_player_start_acolyte`) |

## Gotchas

- **Non-Genetic Lifestyle Traits:** Never set `genetic = yes`, `good = yes`, `birth`, or `random_creation` on Blood Mage lifestyle traits (CK3 logs non-genetic trait errors). All spawning and inheritance are scripted in `on_game_start_after_lobby`, `on_character_created`, and `on_birth_child`.
- **Never use bare `add_trait`:** Bypasses story cycle creation, leaving the character without the Blood Magic panel. Always call `bm_become_blood_acolyte_effect` / `bm_become_blood_mage_tier_2_effect` / `bm_become_blood_archmage_effect`.
- **Lobby double-roll guard:** `on_character_created` fires for pool/court generation before exiting the lobby; gate it with `has_global_variable = bm_game_start_prevalence_initialized` (set in `on_game_start_after_lobby`) so final lobby rules apply once.
- **`on_character_created` landed timing:** Newly generated landed rulers may not have `is_landed = yes` at the instant `on_character_created` fires; also check `scope:creation_reason` against the 5 engine landed-ruler flags (`succession`, `grant_titles`, `great_holy_war`, `migration`, `save_file_fix`).
- **Pre-existing script characters:** Never strip traits in `on_character_created` from characters created with a Blood Mage trait (e.g. Egill Skallagrimsson); skip characters who already satisfy `is_blood_mage_any_tier_trigger = yes`.
- **Player Only:** Under `bm_prevalence_player_only`, trait `potential` and `bm_apply_blood_mage_prevalence_retention_effect` block all AI characters.
- **`bm_on_birth_fortune_xp` ordering:** The Mojo child awakening roll (`bm_mojo_burned_count`) runs after the mother/father Lifeforce and toast blocks, so Mojo-awakened newborns grant parents Minor Lifeforce and the non-inheriting toast/XP.
