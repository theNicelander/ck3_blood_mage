# Duchy Blood Temple Buildings

Living technical specification for the Duchy Capital Blood Temple district (`bm_blood_temple_district`), primary Blood Temple line (`bm_blood_temple_01..04`), and 6 specialized Blood Mage sub-building lines.

## Summary

4-tier Duchy Capital district (`type = duchy_capital`) designed as a playing-tall powerhouse, housing the primary Blood Temple (`2-5` sub-building slots), 6 specialized 4-tier Blood Mage sub-buildings, and 8 curated tall vanilla sub-buildings. Constructible by duchy holders who satisfy `is_blood_mage_any_tier_trigger = yes` (Acolyte, Mage, Archmage) or `faith = { religion = religion:blodtru_religion }`. Tiers I-II are open to all governments; Tiers III-IV require a non-tribal government (`building_requirement_tribal = no`) and feudalized holding (`holding_is_feudalized = yes`).

## Spec

### Primary Building (`bm_blood_temple_01..04`)

| Tier | Building ID | Name | Devotion & Gov | Cost (`cost_gold`) | Time | Province (`province_modifier`) | Holder (`character_modifier`) | Duchy County (`duchy_capital_county_modifier`) |
| :---: | :--- | :--- | :---: | :--- | :---: | :--- | :--- | :--- |
| **I** | `bm_blood_temple_01` | **Blood Altar** | None (All) | `expensive_building_tier_3_cost` | 365d | 2 slots, +20 settlement size baseline | +0.5 piety, +5% piety mult | +10 size baseline, +0.05 size growth, +0.10 prosperity, +5% prosperity mult, +3 control baseline, +0.10 control growth, +5% levy |
| **II** | `bm_blood_temple_02` | **Blood Shrine** | 1+ (All) | `expensive_building_tier_4_cost` | 545d | 3 slots, +45 settlement size baseline | +1.0 piety, +10% piety mult | +20 size baseline, +0.10 size growth, +0.20 prosperity, +10% prosperity mult, +6 control baseline, +0.20 control growth, +10% levy |
| **III** | `bm_blood_temple_03` | **Blood Temple** | 2+ (Feudalized) | `expensive_building_tier_4_cost` | 730d | 4 slots, +75 settlement size baseline, +1 fort level | +1.5 piety, +15% piety mult | +35 size baseline, +0.15 size growth, +0.35 prosperity, +15% prosperity mult, +10 control baseline, +0.30 control growth, +15% levy |
| **IV** | `bm_blood_temple_04` | **Blood Acropolis** | 3+ (Feudalized) | `expensive_building_tier_5_cost` | 1095d | 5 slots, +120 settlement size baseline, +2 fort level, +5 defender advantage | +2.0 piety, +20% piety mult | +50 size baseline, +0.25 size growth, +0.50 prosperity, +20% prosperity mult, +15 control baseline, +0.45 control growth, +20% levy |

### Specialized Sub-Buildings (`bm_duchy_district_buildings.txt`)

All 6 lines share identical construction costs (`expensive_building_tier_3_cost` / `4` / `4` / `5`), build times (`365` / `545` / `730` / `910d`), `district_level_requirement = 2..4` on Tiers II-IV, and the same `is_blood_mage_any_tier_trigger` or `blodtru_religion` eligibility check.

| Sub-Building | Keys (`01..04`) | Tier I -> IV Bonuses |
| :--- | :--- | :--- |
| **Blood Basin** | `bm_blood_basin_01..04` | Duchy Prosperity Growth +0.20/+0.40/+0.65/+1.00 & +8%/+15%/+22%/+30% factor, Control Baseline +5/+10/+15/+20, Control Growth +0.20/+0.40/+0.65/+1.00, Settlement Size Baseline +15/+30/+50/+75, Settlement Size Growth +0.10/+0.20/+0.35/+0.50 |
| **Blood Foundry** | `bm_blood_foundry_01..04` | Duchy Build Gold Cost & Speed -5%/-10%/-15%/-20%, District Build Gold Cost & Speed -5%/-10%/-15%/-20%, All Tax +5%/+10%/+18%/+25% |
| **Blood Bastion** | `bm_blood_bastion_01..04` | Duchy Fort Level +1/+2/+3/+4, Defender Advantage +3/+6/+9/+12, Garrison Size +15%/+30%/+45%/+60%, Supply Limit +15%/+30%/+45%/+60%, War Control Growth +0.15/+0.30/+0.45/+0.60 |
| **Blood Academy** | `bm_blood_academy_01..04` | Learning +1/+2/+3/+4 (+1/+2 per Piety Level at T3/T4), General Lifestyle XP +4%/+8%/+12%/+16% & +2/+4/+7/+10 flat monthly, Cultural Fascination +5%/+10%/+15%/+20% |
| **Blood Sanctuary** | `bm_blood_sanctuary_01..04` | Health +0.5/+1.0/+1.5/+2.0, Life Expectancy +4/+8/+12/+16, Duchy Epidemic Resistance +5/+10/+15/+20 |
| **Bloodline Vault** | `bm_bloodline_vault_01..04` | Positive Inactive Inheritance, Random Genetic & Strengthening Chance +5%/+10%/+15%/+20% each, Inbreeding Chance -5%/-10%/-15%/-20% |

### Shared Vanilla Sub-Buildings

`bm_blood_temple_district` exposes 8 curated, `district_level_requirement`-safe vanilla tall sub-building lines: `royal_forest_01`, `military_academy_01`, `pilgrimage_office_01`, `colonization_office_01`, `courts_of_commons_01`, `exchequer_01`, `survey_office_01`, `almonry_general_01`.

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
