# Blood Mage Track XP & Costs (Hub)

XP sources, Piety costs, Lifeforce sinks/sources, cooldowns for all lifestyle track progression. Per-trait detail: [mage](blood-mage-track-xp-mage.md) (`fortune`, `cunning`, `fury`). This file: shared rules and the devotion tracks on Blood Mage (`ancient`, `wisdom`, `radiance`).

## Shared Rules

- **Engine cap**: 100 XP max per track (10 tiers at 10 XP steps). Overflow discarded.
- **Traits/tracks**: `lifestyle_blood_mage` (`ancient`, `wisdom`, `fortune`, `radiance`, `cunning`, `fury`).
- **Vitality baseline**: Tiers 10–40 and 60–90 on `lifestyle_blood_mage` give `+0.1` Health, `+2.5` Life Expectancy, `+1.25` Year Fertility, `+1` Epidemic Resistance. Tiers 50 and 100 award 4× and 8× vitality milestones.
- **Apex Devotion (Levels 6–8)**: 100 XP capstones of `ancient`, `wisdom`, `radiance` each grant `character_max_piety_level_add = 1`.
- **Age lock**: every track capstone at 100 XP grants `no_prowess_loss_from_age = yes`.
- **Cost types**: Piety, Lifeforce (`lifeforce_modifier_minor` / `lifeforce_modifier_major` / `lifeforce_modifier_superior`), Piety Levels (`piety_level`), cooldowns. "Grants" = action yields Lifeforce.

## Track Overview

| Trait | Track | XP per action | Cost range |
| --- | --- | --- | --- |
| Mage | `ancient` | +1 to +10 | 0 (pulse) / 25–400 Piety + Minor/Major/Superior |
| Mage | `wisdom` | +1 to +5 | 75 – 1000 Piety + Minor/Major/Superior |
| Mage | `radiance` | +1 to +4 | 15 – 100 Piety + Minor/Major |
| Mage | `fortune` | +1 to +3 | 0 – 500 Piety + Minor/Major/Superior |
| Mage | `cunning` | +1 | 25 – 250 Piety (grants Minor/Major) |
| Mage | `fury` | +1 to +5 | 0 Piety (battle / single combat / duels) |
| Power | chosen track | +10 | 150 Piety + Major |

## Attunement Pulses (all tracks)

Guaranteed, no cost, 1 year cooldown: **+1 XP** (**+2 XP** with Superior **Hulinhjálmur**) when holder has `<track>_attuned` (e.g. `ancient_attuned`, `wisdom_attuned`, `radiance_attuned`, `fortune_attuned`, `cunning_attuned`, `fury_attuned`).

| Track | Event |
| --- | --- |
| `ancient`, `wisdom`, `radiance`, `fortune`, `cunning`, `fury` | `blood_mage_yearly_events.001` |

## `ancient`

| XP | Cost | Action | Source | Req | CD |
| --- | --- | --- | --- | --- | --- |
| +1 | None | Yearly Pulse | on-action `blood_mage_yearly_events.001` | `lifestyle_blood_mage` | 1 year |
| grants `*_attuned` | Free first time; 50 Piety + Minor (`lifeforce_modifier_minor`) thereafter | Attune Lifeforce | decision `bm_cast_blood_magic_minor_decision` -> `bm_attune_lifeforce_interaction` | None first time; Minor lifeforce, piety >= 50 thereafter | 1 year |
| +4 | 0 Piety + Minor | Inscribe Minor Blood Rune (Self) | event option `bm_cast_blood_magic_minor.001` | `piety_level >= 2` | 5 years |
| +5 | 50/100 Piety + Minor + 10 Discipline XP | Distill Blood (Discipline to Ancient) | decision `bm_blood_distillation_decision` | Ancient < 100 XP, Minor lifeforce, >= 10 XP in any discipline track | None |
| +5 | 200 Piety + Major (`lifeforce_modifier_major`) | Inscribe Major Blood Rune (Self) | `bm_cast_blood_magic_major.001` | `piety_level >= 3`, Minor rune | 5 years |
| +10 | 400 Piety + Superior (`lifeforce_modifier_superior`) | Inscribe Superior Blood Rune (Self) | `bm_cast_blood_magic_superior.001` | `piety_level >= 4`, Major rune | 5 years |
| +2 (+5 if firstborn) | None | Childbirth Milestone | on-action `on_birth_child` -> `bm_on_birth_fortune_xp` | Parent is blood mage | Per birth |
| +1 (25% / 50% / 100% chance for Tier I/II/III Covenant of the Ancient) | None | Yearly Covenant Pulse | on-action `blood_mage_yearly_events.002` | Has house, house covenant | 1 year |

## `wisdom`

| XP | Cost | Action | Source | Req | CD |
| --- | --- | --- | --- | --- | --- |
| +2 / +4 / +6 | 50 / 150 / 250 Piety + Minor/Major/Superior | Cast Blood Blessing (Wisdom or Ancient) | interaction `bm_cast_blood_blessing_interaction` (`bm_apply_blessing_effect`) | Devotion 1/3/5 | 1 year (target) |
| +2 / +3 / +5 / +7 | 100 / 250 / 500 / 1000 Piety | Manifest Lifeforce | interaction `bm_manifest_lifeforce_interaction` | Devotion >= 2 | 1 year |
| +5 (win) / +1 (fail) | 250 Piety + Major | Influence Personality | interaction `bm_blood_shaping_interaction` -> `bm_reshape_personality.0001` | Devotion >= 3 | 3 yrs win / 1 yr fail |
| +4 | 150+50N Piety + Major | Drain Blood Memory | interaction `bm_blood_drain_interaction` (`drain_memory`) | Target with eligible trait | None |
| +4 | 250 Piety + Major | Purge Stress Vices (Self) | interaction `bm_heal_ailment` | Self has stress coping vice | None |
| +3 (crit), +2 (win), +1 (defeat) | 150 Piety + Minor | Contest of the Red Art | interaction `bm_occult_mage_duel_interaction` | Target Blood Mage | 3 years |
| +2 | 100 Piety + Minor; Grants Major | Purify Lifeforce (Minor to Major) | decision `bm_purify_lifeforce_decision` | Minor lifeforce, `piety_level >= 1` | 3 years |
| +3 | 250 Piety + Major; Grants Superior | Distill Lifeforce (Major to Superior) | decision `bm_distill_lifeforce_decision` | Major lifeforce, `piety_level >= 2` | 5 years |
| +2 | 100–300 Piety | Enhance Ward/Child Education (Lvl 1–5) | interaction `bm_enhance_education_interaction` | Ward/child age 6–15 | 3 years |
| +1 | 200 Piety | Study Arcane Secrets | decision | Learning lifestyle | 3 years |
| +1 (25% / 50% / 100% chance for Tier I/II/III Covenant of Wisdom) | None | Yearly Covenant Pulse | on-action `blood_mage_yearly_events.002` | Has house, house covenant | 1 year |

## `radiance`

| XP | Cost | Action | Source | Req | CD |
| --- | --- | --- | --- | --- | --- |
| +2 / +4 / +6 | 50 / 150 / 250 Piety + Minor/Major/Superior | Cast Blood Blessing (Radiance) | interaction `bm_cast_blood_blessing_interaction` | Devotion 1/3/5 | 1 year (target) |
| +2 | 15 Piety + Minor | Heal Affliction: Minor | interaction & event | Target with minor ailment | None |
| +4 | 35 Piety + Major | Heal Affliction: Major | interaction & event | Target with severe ailment | None |
| +6 | 100 Piety + Superior | Heal Affliction: Deadly | interaction & event | Target with deadly disease | None |
| +2 | 50 Piety + Minor | Heal Old Age: Minor | interaction & event (`bm_heal_old_age.0001`) | Target with old age trait | None |
| +4 | 150 Piety + Major | Heal Old Age: Major | `bm_heal_old_age.0001` | Target with old age trait | None |
| +4 | 250 Piety + Major | Purge Stress Vices (Other) | interaction `bm_heal_ailment` | Target has stress coping vice | None |
| +4 (Major) / +2 (Minor) | 0 Piety + Major/Minor | Empower Blood Mage (Caster) | `bm_cast_blood_blessing_interaction` (`blessing_empower`) | Target Blood Mage | None |
| +2 / +4 / +6 | 25 / 50 / 100 Piety + Minor/Major/Superior | Grant Lifeforce (Minor/Major/Superior) | `bm_cast_blood_blessing_interaction` | Target non-self | None |
| +2 / +4 / +6 (caster) | 0 / 200 / 400 Piety + Minor/Major/Superior | Inscribe / Upgrade Blood Rune on Other | `bm_cast_blood_blessing_interaction` (`blessing_inscribe_rune`) | Devotion 2/3/4 | 3 years |
| +1 (25% / 50% / 100% chance for Tier I/II/III Covenant of Radiance) | None | Yearly Covenant Pulse | on-action `blood_mage_yearly_events.002` | Has house, house covenant | 1 year |

## Blood Hunt (all tracks)

**+1 to +5 XP** (`fury` / `wisdom` / `cunning` / `radiance`). Decision & event (`seek_power_decision`, `seek_power.002`–`.011`). Grants Minor, Major, or 25% Superior Lifeforce (single combat duel vs escort knight / 20+ prowess traveler, apex beasts, or cairn). CD 1–3 years (1 year landed, 3 years wanderer).

## Implementation Files

| Subsystem | Files |
| --- | --- |
| XP helper macros | `common/scripted_effects/bm_trait_track_xp_gain_effects.txt` |
| Blood magic effects | `common/scripted_effects/bm_blood_magic_used_effects.txt` |
| Blood runes & Galdrastafir | `common/modifiers/bm_blood_runes_modifiers.txt`, `common/script_values/bm_blood_rune_cost.txt`, `common/scripted_effects/bm_blood_runes_effects.txt`, `common/character_interactions/bm_inscribe_rune_other.txt`, `common/decisions/cast_magic/bm_carve_galdrastafir_decision.txt` |
| Cure illness | `common/character_interactions/bm_cure_illness_interactions.txt`, `common/script_values/bm_cure_illness_values.txt` |
| Drain & grant | `common/character_interactions/bm_blood_drain.txt`, `common/character_interactions/bm_grant_blood_magic.txt` |
| Trait drain | `common/character_interactions/bm_drain_trait.txt`, `events/bm_trait_drain_events.txt`, `common/scripted_effects/bm_drain_trait_effects.txt` |
| Education | `common/script_values/bm_education_enhancement_piety_cost.txt` |
| Congenital manifestation | `common/scripted_effects/bm_manifest_traits_effects.txt` |
| Combat & duel hooks | `common/on_action/bm_combat_on_actions.txt`, `common/on_action/bm_duel_on_actions.txt` |
| Yearly pulse, attunement, birth | `events/bm_yearly_events.txt`, `events/bm_attune_lifeforce_events.txt`, `common/decisions/cast_magic/bm_cast_blood_magic.txt`, `common/on_action/bm_blood_mage_prevalence_on_actions.txt` |
