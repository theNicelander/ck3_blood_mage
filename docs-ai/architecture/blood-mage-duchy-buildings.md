# Duchy Blood Temple Buildings

Living technical specification for the Duchy Capital Blood Temple district (`bm_blood_temple_district`), primary Blood Temple line (`bm_blood_temple_01..04`), and 6 specialized Blood Mage sub-building lines.

## Summary

4-tier Duchy Capital district (`type = duchy_capital`) housing the primary Blood Temple (`1-4` sub-building slots), 6 specialized 4-tier Blood Mage sub-buildings, and 14 compatible vanilla sub-buildings. Constructible by duchy holders who satisfy `is_blood_mage_any_tier_trigger = yes` (Acolyte, Mage, Archmage) or `faith = { religion = religion:blodtru_religion }`. Tiers I-II are open to all governments; Tiers III-IV require a non-tribal government (`building_requirement_tribal = no`) and feudalized holding (`holding_is_feudalized = yes`).

## Spec

### Primary Building (`bm_blood_temple_01..04`)

| Tier | Building ID | Name | Devotion & Gov | Cost (`cost_gold`) | Time | Province (`province_modifier`) | Holder (`character_modifier`) | Duchy County (`duchy_capital_county_modifier`) |
| :---: | :--- | :--- | :---: | :--- | :---: | :--- | :--- | :--- |
| **I** | `bm_blood_temple_01` | **Blood Altar** | None (All) | `expensive_building_tier_3_cost` | 365d | 1 slot, +10 settlement size baseline | +0.5 piety, +5% piety mult | +0.05 prosperity growth, +5% levy size |
| **II** | `bm_blood_temple_02` | **Blood Shrine** | 1+ (All) | `expensive_building_tier_4_cost` | 545d | 2 slots, +30 settlement size baseline | +1.0 piety, +10% piety mult | +0.10 prosperity growth, +10% levy size |
| **III** | `bm_blood_temple_03` | **Blood Temple** | 2+ (Feudalized) | `expensive_building_tier_4_cost` | 730d | 3 slots, +50 settlement size baseline | +1.5 piety, +15% piety mult | +0.15 prosperity growth, +15% levy size |
| **IV** | `bm_blood_temple_04` | **Blood Acropolis** | 3+ (Feudalized) | `expensive_building_tier_5_cost` | 1095d | 4 slots, +80 settlement size baseline, +2 fort level, +5 defender advantage | +2.0 piety, +20% piety mult | +0.20 prosperity growth, +20% levy size |

### Specialized Sub-Buildings (`bm_duchy_district_buildings.txt`)

All 6 lines share identical construction costs (`expensive_building_tier_3_cost` / `4` / `4` / `5`), build times (`365` / `545` / `730` / `910d`), `district_level_requirement = 2..4` on Tiers II-IV, and the same `is_blood_mage_any_tier_trigger` or `blodtru_religion` eligibility check.

| Sub-Building | Keys (`01..04`) | Tier I -> IV Bonuses |
| :--- | :--- | :--- |
| **Blood Sanctuary** | `bm_blood_sanctuary_01..04` | Health +0.5/+1.0/+1.5/+2.0, Life Expectancy +4/+8/+12/+16, Duchy Epidemic Resistance +5/+10/+15/+20 |
| **Bloodline Vault** | `bm_bloodline_vault_01..04` | Positive Inactive Inheritance, Random Genetic & Strengthening Chance +4%/+8%/+12%/+16% each, Inbreeding Chance -5%/-10%/-15%/-20% |
| **Blood Academy** | `bm_blood_academy_01..04` | Learning +1/+2/+3/+4 (+1/+2 per Piety Level at T3/T4), General Lifestyle XP +4%/+8%/+12%/+16% & +2/+4/+7/+10 flat monthly, Cultural Fascination +5%/+10%/+15%/+20% |
| **Hall of Blood Ancestors** | `bm_blood_ancestors_hall_01..04` | Dynasty Prestige +0.25/+0.50/+0.75/+1.0 & +5%/+10%/+15%/+20% mult, Legitimacy Gain +5%/+10%/+15%/+20% |
| **Blood Basin** | `bm_blood_basin_01..04` | Duchy Prosperity Growth +0.15/+0.30/+0.50/+0.75 & +5%/+10%/+15%/+25% factor, Control Baseline +3/+6/+10/+15, Control Growth +0.15/+0.30/+0.50/+0.75 |
| **Ritual Vaults** | `bm_ritual_vaults_01..04` | Monthly Piety +0.5/+1.0/+1.5/+2.0 & +5%/+10%/+15%/+25% mult, Piety/Knight +0.04/+0.08/+0.12/+0.18, Dread Baseline +5/+10/+15/+20 |

### Shared Vanilla Sub-Buildings

`bm_blood_temple_district` also exposes 14 vanilla sub-building lines (subject to their own vanilla faith/culture/government triggers): `consistory_01`, `almonry_general_01`, `pilgrimage_office_01`, `burial_site_01`, `charnel_grounds_01`, `great_megalith_01`, `tower_of_silence_01`, `military_academy_01`, `leisure_palace_01`, `royal_forest_01`, `royal_garden_01`, `ducal_chase_01`, `reckoning_school_01`, `examination_hall_01`.

## Where

| Piece | File |
| --- | --- |
| Duchy district definition | `common/districts/bm_duchy_districts.txt` |
| Primary Blood Temple (`01..04`) | `common/buildings/bm_duchy_buildings.txt` |
| 6 Blood Mage sub-building lines | `common/buildings/bm_duchy_district_buildings.txt` |
| Localization | `localization/english/bm_buildings_l_english.yml` |
| Custom building icons | `gfx/interface/icons/building_types/bm_blood_temple.dds`, `bm_blood_academy.dds` |

## Gotchas

- **Religion trigger:** District and building eligibility checks `faith = { religion = religion:blodtru_religion }` directly rather than `bm_is_blood_cult_faith_trigger` (shared tooltip key: `bm_requires_blood_mage_or_blodtru_tt`).
- **CK3 1.21 district rules:** See `common/districts/AGENTS.md` for district-first slot rules, `district_level_requirement`, and safe vs. unsafe vanilla sub-building sharing.
