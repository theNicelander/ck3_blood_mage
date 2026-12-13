# Version Compatibility (CK3 1.19 / 1.20 / 1.21)

Single source of truth for engine/script differences across **CK3 1.19 ("Scribe")**, **CK3 1.20**, and **CK3 1.21 ("Florin")** and how Blood Mages builds two Workshop editions from one 1.21 git source tree.

## Edition Strategy

| Edition | Folder | Workshop Name | `supported_version` | Target | Included Subsystems |
| --- | --- | --- | --- | --- | --- |
| **1.21 (Vanilla+)** | `ck3_blood_mage_121` | `[1.21] Blood Mages [Nicelander]` | `1.21.*` | CK3 1.21 vanilla+ | Full repo: custom religions (`blodtru`/`ketsudo`/`xuedao`), Icelandic culture (`bm_icelandic`), 1.21 Blood Temple districts & sub-buildings, trade/prosperity/settlement-size modifiers |
| **1.19/1.20 (Overhaul)** | `ck3_blood_mage_119` | `[1.19/1.20] Blood Mages [Nicelander]` | `1.*.*` | CK3 1.19 overhauls (AGOT, LotR: Realms in Exile, PoD) & CK3 1.20 overhauls (EK2) | Core Blood Magic, Lifeforce, Blood Seeker, Golems, Galdrastafir, MaA, Domicile Shrines, and 7-tier `type = duchy_capital` Blood Temple override. Strips custom religions, Icelandic culture, custom interaction category, 1.21 districts, trade, and 1.20/1.21-only tokens |

## CK3 1.19 vs 1.20 vs 1.21 Matrix

Verified against local Steam 1.19.0.6, `ck3-full` commit `86dd4280` (1.20), and `ck3-full` `HEAD` (1.21).

### 1.19 -> 1.20 (Small delta)

- **Only breaking rename affecting the mod**: `scholar` (1.19) -> `lifestyle_scholar` (1.20 & 1.21).
  - Neither name exists on both versions (`scholar` was removed in 1.20; `lifestyle_scholar` does not exist in 1.19).
  - The 1.19/1.20 build keeps `lifestyle_scholar` AND adds `scholar` alongside it in all 4 sites (`bm_become_blood_mage_decision.txt`, `bm_manifest_traits_values.txt`, `bm_character_templates.txt`, `bm_trait_drain_events.txt`), so both 1.19 and 1.20 work (with a harmless unknown-trait warning for whichever one is absent on that version). 1.21 stays pure `lifestyle_scholar` (zero warnings).
- **1.20 additions stripped in the 1.19/1.20 build** (safe on both 1.19 and 1.20):
  - `personal_tenet_slot_add` modifier
  - `ecclesiastical_domicile` domicile type
  - `rite =` parameter in `create_character` (`bm_egill_effects.txt`), `set_character_rite`, and 1.20 religion/personal-tenet script
  - `common/character_interaction_categories/` (stripped in 1.19/1.20 Overhaul build; interactions remapped to `interaction_category_friendly` / `interaction_category_hostile`)
- **Identical across 1.19 and 1.20**:
  - All core county/character/domicile modifiers used by the mod (`development_growth`, `development_growth_factor`, `county_opinion_add`, `different_faith_county_opinion_mult`, `monthly_county_control_growth_add`, `tax_mult`)
  - Duchy buildings (`type = duchy_capital` in `common/buildings/`; no `common/districts/`)
  - `common/court_positions/types` + `tasks`, `common/men_at_arms_types` (including `gunpowder`), aging traits (`clouded_eyes`, `faltering_heart`, `fragile_bones`, `withering_mind`), `DEFAULT_PIETY_LEVEL_CAP`, `character_max_piety_level_add`, `east_asian_estate`, `japanese_manor`, `window_situation_list.gui`.

### 1.20 -> 1.21 ("Florin" - Major engine/economy break)

- **Districts replace duchy buildings**: `type = duchy_capital` removed; `common/districts/`, `building_slots_for_host_district`, `district_build_gold_cost`, `district_build_speed` added.
  - 1.19/1.20 build strips `common/districts` + 1.21 duchy building files and overlays `scripts/compat_119_overrides/` (7-tier `bm_blood_temple_01..07` `duchy_capital` building + English loc).
- **County/economy modifier renames** (handled declaratively via `compat_119` in `scripts/modifiers_{character,county,domicile}_allowlist.json`):
  - `prosperity_growth` -> `development_growth`
  - `prosperity_growth_factor` -> `development_growth_factor`
  - `character_capital_county_monthly_prosperity_growth_add` -> `character_capital_county_monthly_development_growth_add`
  - `popular_opinion_add` -> `county_opinion_add`
  - `different_faith_popular_opinion_mult` -> `different_faith_county_opinion_mult`
  - `monthly_control_change_when_below_baseline_add` -> `monthly_county_control_growth_add`
  - `all_tax_mult` -> `tax_mult`
- **1.21-only modifiers stripped (`"compat_119": null`)**:
  - Settlement size & control: `province_size_baseline_add`, `monthly_province_size_change_when_below_baseline_add`, `control_baseline_add`, `monthly_control_change_at_war_add`
  - Districts: `building_slots_for_host_district`, `district_build_gold_cost`, `district_build_speed`
  - Trade (11 modifiers): `max_trade_goods_on_route`, `max_trade_routes`, `monthly_income_from_trade_mult`, `trade_capacity_mult`, `trade_category_all_sell_price_mult`, `trade_category_meat_xp_gain_mult`, `trade_competitiveness_mult`, `trade_expertise_growth_mult`, `trade_good_fish_production_mult`, `trade_good_fish_sell_price_mult`, `trade_post_limit_add`, `trade_route_length_add`
- **1.21-only domicile & culture/innovation tokens**:
  - `merchant_company` stripped from `allowed_domicile_types`.
  - `innovation_prosperity_01` and 1.21 port/fishermen culture parameters are eliminated automatically because `common/culture`, `history/cultures`, `common/on_action/bm_icelandic_culture.txt`, and game rule `bm_icelandic_culture` are stripped in the 1.19/1.20 Overhaul build.

## Where

- Edition builder: `scripts/build_editions.py`
- Non-modifier symbol/path config: `scripts/compat_119_symbols.json`
- Pre-1.21 duchy building override: `scripts/compat_119_overrides/`
- Declarative modifier mappings: `scripts/modifiers_{character,county,domicile}_allowlist.json` (`compat_119` field)
- Dual 1.19 + 1.20 validator: `scripts/check_119_compat.py` (pre-commit hook `check-ck3-119-compat`)
- Reference modifier definitions: `scripts/vanilla_119_definitions.json`, `scripts/vanilla_120_definitions.json`, `scripts/vanilla_all_definitions.json`
- Build workflow & commands: `.agents/skills/build-editions/SKILL.md`

## Gotchas

- Never replace `lifestyle_scholar` with only `scholar` in the 1.19/1.20 build: `scholar` was removed in CK3 1.20. Always emit both (`lifestyle_scholar` + `scholar`) in the shared build.
- Every new 1.20/1.21-only modifier added to an allowlist MUST declare `compat_119` (`"<1.19_and_1.20_name>"` or `null`); `check_119_compat.py` verifies every output modifier exists in **both** `vanilla_119_definitions.json` and `vanilla_120_definitions.json`.
- Overhaul map safety: always guard vanilla title lookups (`exists = title:d_iceland`, `exists = title:b_olafsvik`) with fallbacks so non-vanilla maps (AGOT, LotR, EK2) never hit null title scopes.
- Overhaul `character_interaction_categories` CTD: CK3 requires contiguous `0..N-1` indices with zero gaps (`DO NOT LEAVE GAPS IN "index" OR THE GAME WILL CRASH`). Vanilla/LotR/AGOT end at `15`, EK2 ends at `16`, PoD ends at `32`. Shipping `index = 16` in the 1.19/1.20 Overhaul build collides with EK2/PoD and causes an immediate CTD on character right-click; always strip `common/character_interaction_categories/` in the Overhaul build and remap interactions to vanilla categories (high `interface_priority` + `common_interaction = yes` pins them to the top).
- Descriptor `supported_version`: CK3 expects 3-part format (`1.*.*`, not `1.*`, which logs `Invalid supported_version`).
