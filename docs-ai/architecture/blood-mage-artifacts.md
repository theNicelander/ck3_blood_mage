# Blood Magic Artifacts

Living technical specification for forged Blood Artifacts and Egill Skallagrimsson's tempering duel.

## Overview

- **Template (`bm_blood_artifact_template`):** `can_equip = { always = yes }`, `can_benefit = { is_blood_mage_any_tier_trigger = yes }`, `fallback = { monthly_prestige = 0.1 }`.
- **Forge Blood Artifact (`bm_major_forge_blood_artifact` in `bm_cast_blood_magic_major_decision`):** Costs `250` Piety + `100` Gold + `1` Major Lifeforce (`5`-year cooldown `bm_forge_artifact_cooldown`). 2-step event (`bm_blood_artifact.0001` -> `.0002`) picks 1 of 5 inventory slots (`sword`, `regalia_simple`, `armor_plate`, `helmet_simple`, `miscellaneous`) and 1 of 6 Blood Disciplines (`radiance`, `fury`, `fortune`, `cunning`, `wisdom`, `ancient`), then resolves a 100-weight **Learning duel** anchored at `value = 10` (`scope:duel_value = learning - 10`):
  - **Famed (Tier 3):** `0%` at `<=10` Learning, `+1%` per 2 Learning (`multiplier = 0.5`), caps at `50%` (`110+` Learning); creates Famed Blood Artifact (`bm_artifact_disc_<disc>_famed_modifier`) + `+5` `wisdom` XP.
  - **Masterwork (Tier 2):** `20%` at `10` Learning (`15%` at `0`, caps at `40%` at `50+` Learning); creates Masterwork Blood Artifact (`bm_artifact_disc_<disc>_modifier`) + `+3` `wisdom` XP.
  - **Common (Tier 1):** `40%` at `<=10` Learning, drops `-0.35%`/Learning to `5%` floor at `110+` Learning; creates Common Blood Artifact (`bm_artifact_disc_<disc>_common_modifier`) + `+2` `wisdom` XP.
  - **Failure:** `25%` at `10` Learning (`30%` at `0`, `5%` floor at `50+` Learning); refunds `1` Minor Lifeforce + `15` Stress.
  - **Critical Failure:** `15%` at `<=10` Learning, drops `-0.15%`/Learning to `0%` at `110+` Learning; wounds caster (`increase_wounds_no_death_effect`) + `35` Stress.
- **Upgrade Blood Artifact (`bm_major_upgrade_blood_artifact` in `bm_cast_blood_magic_major_decision`):** Shown when carrying a `common` or `masterwork` forged Blood Artifact; costs `250` Piety + `1` Major Lifeforce (no cooldown, 100% guaranteed). Event `bm_blood_artifact.0005` lists up to 5 upgradeable relics and calls `bm_upgrade_blood_artifact_effect`:
  - **Common -> Masterwork:** Sets `rarity = masterwork`, `max_durability = 75`, swaps `bm_artifact_disc_<disc>_common_modifier` -> `bm_artifact_disc_<disc>_modifier`, grants `+2` `wisdom` XP.
  - **Masterwork -> Famed:** Sets `rarity = famed`, `max_durability = 100`, swaps `bm_artifact_disc_<disc>_modifier` -> `bm_artifact_disc_<disc>_famed_modifier`, grants `+3` `wisdom` XP.
- **Temper Blood Artifact (`bm_superior_temper_blood_artifact` in `bm_cast_blood_magic_superior_decision`):** Shown when carrying an untempered **Famed** forged Blood Artifact (`rarity = famed`); requires `250` Piety, `1` Superior Lifeforce, and `5`-year cooldown (`bm_temper_artifact_cooldown`).
  - If away from Iceland (`d_iceland`) or Tsushima (`c_tsushima`), opens `bm_blood_artifact.0009` to launch a CK3 travel plan (`start_travel_plan` with `players_use_planner = yes`, `travel_with_domicile = no`, `return_trip = yes`, `on_arrival_event = bm_blood_artifact.0010`, `on_arrival_destinations = all_but_last`) to `title:c_vestisland.title_province` (Reykjavik) or `title:c_tsushima.title_province` (Tsushima). If already in any county of Iceland or in Tsushima, jumps straight to `.0010`.
  - `bm_blood_artifact.0010` selects an untempered Famed artifact; `.0011` deducts `250` Piety + `1` Superior Lifeforce on commit and challenges Egill Skallagrimsson to either **Single Combat (Prowess)** (`configure_start_single_combat_effect` -> `.0012` / `.0013`) or an **Arcane Contest (Learning)** (`duel`).
  - **Victory:** Upgrades artifact rarity to **Illustrious** (`set_artifact_rarity = illustrious`, `set_max_durability = 150`), adds `bm_artifact_tempered_<disc>_modifier`, sets `var:bm_artifact_tempered = yes` (max 1 temper per artifact), and grants `+5` `fury` (Prowess) or `+5` `wisdom` (Learning) XP.
  - **Defeat:** Wounds caster (`increase_wounds_no_death_effect`), `+25` Stress, Superior Lifeforce remains consumed.

- **Modifier Balance (~1.3x-1.5x vanilla):**
  - **Slot Bases (shared across rarities):** Weapon (`+4` Prowess, `+6%` Knight Eff, `+2` Advantage), Regalia (`+0.35` Piety, `+5%` Prestige Mult, `+5%` Legitimacy), Armor (`+3` Prowess, `+0.15` Health, `+8` Epidemic Resistance, `+0.15` Negate Health Penalty), Crown (`+1` Dip/Lrn, `-10%` Short Reign, `+5` Vassal Limit), Trinket (`+0.2` Piety, `-4%` Stress Gain, `+4` Travel Safety).
  - **Disciplines (Common / Masterwork / Famed / Tempered stacks with Famed):** Common & Masterwork grant flat `+1`/`+2` attribute (`+1`/`+3` lifestyle XP/mo); **Famed (Tier 3) onward** shifts to `+1 <stat>/Piety Level` (Ancient: `+3%` Stress Loss/Piety Level, `+2%` Renown) + `+5` XP/mo (Ancient `+4`); **Tempered (Illustrious)** adds `+1` flat attribute + discipline capstones (`personal_scheme_phase_duration_add -10`, `knight_effectiveness_mult +8%` & `knight_limit +1`, `build_speed -8%`, `hostile_scheme_phase_duration_add -10` & `secrecy +10`, `cultural_head_fascination_mult +8%`, or Ancient `+5` life expectancy & `+3%` Renown for `+5%` total).

## Where the details live

| Piece | File |
| --- | --- |
| Artifact template | `common/artifacts/templates/bm_artifact_templates.txt` |
| Slot, discipline & tempered modifiers | `common/modifiers/bm_artifact_modifiers.txt` |
| Creation & tempering effects | `common/scripted_effects/bm_blood_artifact_effects.txt` |
| Shared Egill build (`bm_create_egill_effect`, `bm_vanish_egill_effect`) | `common/scripted_effects/bm_egill_effects.txt` |
| Major & Superior grimoire options | `common/decisions/cast_magic/bm_cast_blood_magic.txt` (`bm_major_forge_blood_artifact`, `bm_superior_temper_blood_artifact`) |
| Forging & duel events | `events/bm_blood_artifact_events.txt` |
| Localization | `localization/english/bm_blood_artifacts_l_english.yml` |

## Gotchas
- Event scopes do not persist across decisions, so `exists = scope:` guards for spawned NPCs never hit. Egill is created per chain by `bm_create_egill_effect` (shared by geyser + tempering duels) and removed by `bm_vanish_egill_effect`; SCE duel keeps him via flag `bm_temper_sce_pending` until `.0012`/`.0013`.
