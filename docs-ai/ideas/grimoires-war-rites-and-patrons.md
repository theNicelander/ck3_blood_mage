# Future Ideas: World-Roaming Grimoires, Tactical War Rites & Patron Commissions

Deferred feature concepts for Blood Mages (CK3 1.21+).

---

## 1. World-Roaming Blood Grimoire Artifacts + Study Decision

- **Concept**: Spawn 6 unique Ancient Blood Grimoires (one per discipline: *Radiance, Fury, Fortune, Cunning, Wisdom, Ancient*) on scholars, mystics, or AI Blood Mages across the map at game start, replenishing if destroyed.
- **Acquisition**: Obtainable via sieges/raids, artifact theft, Blood Seeker expeditions, or a rare traveling occultist event.
- **Study Blood Grimoire Decision**: One-time per character per tome (costs Piety + Stress); grants a burst of that discipline's XP (e.g., `+15` XP) + `1 Major Lifeforce` (and/or a permanent discipline insight modifier), while the artifact remains equippable with passive stats.

---

## 2. Tactical War, Intrigue & Escalating Curse Blood Rites

Temporary campaign/intrigue buffs and hostile options that fill current gaps in active spellcasting (`Channel Blood Focus`, `Cast Blood Magic`, or `Blood Drain`):

| Concept | Slot / Tier | Key Modifiers / Effect |
| --- | --- | --- |
| **Siege-Breaker / Bloodfire Rite** | Major/Superior war ritual (3-yr buff, Fury/Ancient XP) | `siege_phase_time = -0.25` (or `-0.35`), `advantage = 5`, `dread_baseline_add = 15` |
| **Blood-March Rite** | Minor/Major campaign buff (3-yr buff, Fury/Fortune XP) | `movement_speed = 0.20`, `supply_duration = 0.30`, `character_travel_speed = 15` |
| **Blood-Hardened Vanguard** | Major martial buff (3-yr buff, Fury XP) | `heavy_infantry_toughness_mult = 0.15`, `prowess = 4` |
| **Blood-Charm Rite** | Friendly/Cunning self-buff or target interaction | Self: `attraction_opinion = 20`, `owned_personal_scheme_success_chance_add = 20`, `fertility = 0.20`. Target: `+35` opinion + `attraction_opinion` |
| **Escalating Blood Curse** | Expand `bm_blood_drain_interaction` (`drain_curse`) into 3 tiers | **Minor** (existing curse), **Major** (`health = -2.5`, `prowess = -6`, inflicts `ill`), **Superior** (Learning/Intrigue duel with lethal blood-rot death chance + discovery/dread risk) |

---

## 3. Secret Patron Commissions & Landless/Merchant Support

- **Secret Blood Commissions (All Playstyles)**: Occasional noble or vassal approaches discreetly requesting Blood Healing, a Blood Blessing, or a Blood Curse on a rival. Fulfilling it costs Lifeforce + Piety and rewards Gold, a Favor Hook, or Captives.
- **Adventurer Camp Purpose & Merchant Company Purpose**: Light-touch `common/laws/` entries (`bm_camp_purpose_blood_coven` / `bm_company_purpose_blood_guild`) plus 1-2 map `task_contracts` for landless Blood Mages (Modifier Priority #3).
