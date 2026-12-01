# Blood Runes and Galdrastafir

Living technical specification for body runes and Galdrastafir staves.

## Overview

Decoupled architecture separating **Rune Depth** (`minor/major/superior_blood_rune_modifier`) from **Galdrastafir Stave Identity** (`bm_stave_<key>`).
- **Rune Depth:** Sequential body runes (Minor -> Major -> Superior) governing the passive yearly Lifeforce pulse (`blood_mage_yearly_events.003`) and unlocking the capstone stave.
- **Capstone Staves:** Granted at **Superior** depth via `bm_carve_galdrastafir_decision` (500 Piety, 1 Major LF, 5-yr CD). Grants static attributes and an active occult capstone mechanic.
- **Self-Inscription (`ancient` XP):** Inscribed sequentially via Cast Blood Magic widgets (`minor/major/superior`). Requires Devotion Rank 2 / 3 / 4, 3-yr CD (`bm_blood_rune_cooldown`), awards `+5 / +10 / +15` `ancient` XP. Blood Mages can self-inscribe up to Superior.
- **Inscribe on Others (`radiance` XP):** Interaction `bm_cast_blood_blessing_interaction` (`blessing_inscribe_rune`) upgrades target depth in-place. 3-yr CD (`bm_blood_rune_other_cooldown`), awards `+2 / +4 / +6` `radiance` XP. Superior on others is Mage exclusive.

## Tier Progression, Costs & XP Table

| Rune Tier | Base Tracker | Self-Cast Gates (`minor/major/superior_decision`) | Cast-on-Other Gates (`bm_inscribe_rune_other_interaction`) | Cost (Self & Other) | Self-Cast XP | Cast on Other XP | Yearly Lifeforce Pulse (`blood_mage_yearly_events.003`) | Capstone Stave Access (`bm_carve_galdrastafir_decision`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Minor** | `minor_blood_rune_modifier` | Mage, Rank 2 (`piety_level >= 2`), 3-yr CD (`bm_blood_rune_cooldown`) | Mage, Rank 2 (`piety_level >= 2`), `>= 25` total XP, 3-yr CD (`bm_blood_rune_other_cooldown`) | 100 Piety + 1 Minor Lifeforce | `+5` `ancient` | `+2` `radiance` | 20% Minor | Locked |
| **Major** | `major_blood_rune_modifier` | Mage, Rank 3 (`piety_level >= 3`), Minor Rune, 3-yr CD (`bm_blood_rune_cooldown`) | Mage, Rank 3 (`piety_level >= 3`), `>= 50` total XP, Minor Rune, 3-yr CD (`bm_blood_rune_other_cooldown`) | 200 Piety + 1 Major Lifeforce | `+10` `ancient` | `+4` `radiance` | 20% Minor, 10% Major, 5% Both | Locked |
| **Superior** | `superior_blood_rune_modifier` | Mage, Rank 4 (`piety_level >= 4`), Major Rune, 3-yr CD (`bm_blood_rune_cooldown`) | **Mage only**, Rank 4 (`piety_level >= 4`), `>= 100` total XP, Major Rune, 3-yr CD (`bm_blood_rune_other_cooldown`) | 400 Piety + 1 Superior Lifeforce | `+15` `ancient` | `+6` `radiance` | 10% Minor, 20% Major, 10% Both | **Unlocked**: First pick free; 5-yr swap for 500 Piety + 1 Major Lifeforce in Major Grimoire |

*Yearly rolls handled by hidden pulse `blood_mage_yearly_events.003` (triggers on rune modifiers, no trait restriction).*

## Galdrastafir Catalog (Flat Modifiers & Superior Capstones)

| # | Stave (`bm_stave_<key>`) | Flat Modifiers | Superior Capstone Effect (Active on `bm_stave_<key>` with Superior depth) |
| --- | --- | --- | --- |
| 1 | **Vegvísir** (`vegvisir`)<br/>*(The Wayfinder)* | • `character_travel_speed_mult = 0.25`<br/>• `character_travel_safety = 20`<br/>• `movement_speed = 0.10` | **Storm-Walker**: Halves `seek_power_decision` (Blood Hunt) cooldown (`bm_seek_power_cooldown_days`: `365 -> 182.5` days / 6 months) and eliminates escape/witness hazard rolls when pursuing travelers in `events/bm_seek_power_events.txt` (`seek_power.003`). |
| 2 | **Ægishjálmur** (`aegishjalmur`)<br/>*(Helm of Awe)* | • `prowess = 6`<br/>• `advantage = 4`<br/>• `knight_effectiveness_mult = 0.20` | **Terror of the Slain**: On battle start (`on_combat_start` -> `bm_on_combat_start_aegishjalmur_terror` in `common/on_action/bm_duel_on_actions.txt`), if any commander or knight holds Ægishjálmur at Superior depth, inflicts `bm_aegishjalmur_terror_modifier` (`prowess = -5`, `health = -0.5`, 1 year) on the opposing commander and all opposing knights. |
| 3 | **Feingur** (`feingur`)<br/>*(Awakened Seed)* | • `fertility = 0.20`<br/>• `years_of_fertility = 10`<br/>• `positive_random_genetic_chance = 0.20`<br/>• `health = 0.40`<br/>• `epidemic_resistance = 10` | **Awakened Seed**: Doubles XP gained on childbirth (`bm_on_birth_fortune_xp` in `common/on_action/bm_blood_mage_prevalence_on_actions.txt`: `+2` base, `+4` if child inherits `lifestyle_blood_mage`; grants `fortune` XP). Unlocks the `bless_feingur` option in `bm_bless_bloodline_interaction` (cost: 50 Piety + 1 Minor Lifeforce) applying permanent modifier `bm_feingur_blessed_blood_modifier` (`fertility = 0.25`, `positive_random_genetic_chance = 0.20`, `health = 0.50`, `life_expectancy = 5`) to any child or dynasty kin. |
| 4 | **Nábrókarstafur** (`nabrokarstafur`)<br/>*(Flayed Tithe)* | • `monthly_income_mult = 0.10`<br/>• `men_at_arms_maintenance = -0.10`<br/>• `general_opinion = -10` | **Flayed Tithe**: Visiting Points of Interest during travel (`on_travel_plan_movement` -> `bm_on_visited_point_of_interest` in `common/on_action/bm_travel_on_actions.txt`) awards **+20 Gold** once per POI province (`bm_nabrokarstafur_visited_poi`). Winning battles (`on_combat_end_winner` -> `bm_on_combat_end_winner` in `common/on_action/bm_combat_on_actions.txt`) as commander or knight plunders **10% of enemy fatal casualties** as Gold (`bm_nabrokarstafur_battle_gold_value`), clamped between **25** and **250 Gold**. |
| 5 | **Hulinhjálmur** (`hulinhjalmur`)<br/>*(Unseen Shroud)* | • `owned_hostile_scheme_success_chance_add = 20`<br/>• `enemy_hostile_scheme_success_chance_add = -20`<br/>• `monthly_lifestyle_xp_gain_mult = 0.20` | **Unseen Shroud**: Doubles guaranteed yearly discipline Attunement XP gain from **+1 XP to +2 XP per year** (`blood_mage_yearly_events.001` for Mages, `.004` for Knights). Successfully executing a Murder scheme (`murder_success_pre_filter_on_action` -> `bm_on_murder_success_hulinhjalmur` in `common/on_action/bm_scheme_on_actions.txt`) reaps **1 Major Lifeforce** (`lifeforce_modifier_major`). |

## Inscribing Runes on Others (`bm_inscribe_rune_other_interaction`)

- **Initiation:** Available to `lifestyle_blood_mage`.
- **Target Eligibility:** Living, non-imprisoned adults (`is_adult = yes`, `is_imprisoned = no`) who are courtiers, children, dynasty kin, spouses/consorts, sworn knights, Blood Golems (`house = house:bm_house_golem`), or the caster's liege.
- **Sequential Progression:**
  - Target has no rune -> Inscribes `minor_blood_rune_modifier` directly in interaction effect.
  - Target has Minor rune -> Upgrades depth to Major (`bm_upgrade_blood_rune_to_major_effect`).
  - Target has Major rune -> Upgrades depth to Superior (`bm_upgrade_blood_rune_to_superior_effect`; requires caster to have `lifestyle_blood_mage`).
- **XP Yield:** Grants `radiance` track XP (`+4 / +5 / +10`) to the caster.
- **Cooldown & Opinion:** Sets 3-year cooldown flag `bm_blood_rune_other_cooldown` on caster; adds `magic_opinion_positive` (`+20`) from recipient toward caster.

## Where the Details Live

| Piece | File |
| --- | --- |
| Stave, terror & Feingur bloodline modifiers | `common/modifiers/bm_blood_runes_modifiers.txt` |
| Stave modifier DDS icons (120x120) | `gfx/interface/icons/modifiers/bm_stave_<key>.dds` |
| Stave application & upgrade effects | `common/scripted_effects/bm_blood_runes_effects.txt` |
| Capstone stave decision | `common/decisions/cast_magic/bm_carve_galdrastafir_decision.txt` |
| Cast Blood Magic decisions | `common/decisions/cast_magic/bm_cast_blood_magic.txt` |
| Inscribe rune on other interaction | `common/character_interactions/bm_inscribe_rune_other.txt` |
| Bless Blood interaction (`bless_feingur` option) | `common/character_interactions/bm_bless_bloodline.txt` |
| Interaction icon | `gfx/interface/icons/character_interactions/bm_inscribe_rune_other_interaction.dds` |
| Yearly rune pulse & Hulinhjálmur Attunement hook | `events/bm_yearly_events.txt` (`.001`, `.003`, `.004`) |
| Vegvísir Blood Hunt cooldown & hazard hooks | `common/decisions/get_lifeforce/bm_seek_power_decision.txt`, `events/bm_seek_power_events.txt` |
| Feingur childbirth XP hook | `common/on_action/bm_blood_mage_prevalence_on_actions.txt` (`bm_on_birth_fortune_xp`) |
| Travel POI hook (Nábrókarstafur) | `common/on_action/bm_travel_on_actions.txt` |
| Combat & duel Capstone hooks | `common/on_action/bm_combat_on_actions.txt`, `common/on_action/bm_duel_on_actions.txt` |
| Scheme murder Capstone hook (Hulinhjálmur) | `common/on_action/bm_scheme_on_actions.txt` |
| Story custom localization | `common/customizable_localization/bm_blood_mage_story_custom_loc.txt` |
| Localization | `localization/english/bm_blood_runes_l_english.yml`, `bm_modifiers_l_english.yml`, `bm_blood_mage_story_l_english.yml` |
