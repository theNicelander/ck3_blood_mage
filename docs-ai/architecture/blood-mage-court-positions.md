# Blood Mage Court Positions

Living technical specification for the **Blood Seeker** court position and its 3 automated yearly tasks.

## Summary

- **Blood Seeker (`bm_blood_seeker_court_position`)**: Available to any Blood Mage (`is_blood_mage_any_tier_trigger = yes`), including landed rulers, Adventurers, and Merchants. Grants passive monthly Piety (`+0.1` to `+0.6`) and Travel Safety (`+5`/`+10` at Good/Excellent), and unlocks 3 automated yearly tasks plus an expedition-dispatch option in `bm_interpersonal_events.0014`.

## Position Spec

| Field | Value |
| --- | --- |
| ID | `bm_blood_seeker_court_position` (`sort_order = 345`, max `1`, skill `learning`) |
| Salary | `minor_court_position_salary` (`0.12` Gold/Treasury base, scales with realm size; `0` for landless Adventurers) |
| Aptitude Breakpoints | `20 / 40 / 60 / 80` (Poor / Average / Good / Excellent) |
| Aptitude Scaling | Base `10` + `1.5x` Learning (max `30`) + `1.0x` Intrigue (max `20`) + `0.5x` Prowess (max `15`) + Archmage `+35` / Blood Mage `+25` / Acolyte `+15` + Blood Golem `+15` + Witch `+15` + Mystic `+10/+15/+20` + Herbalist `+10` |
| Scaling Employer Modifiers | Poor: `+0.1` Piety; Average: `+0.25` Piety; Good: `+0.4` Piety, `+5` Travel Safety; Excellent: `+0.6` Piety, `+10` Travel Safety |

## Tasks Spec (`on_yearly`)

| Task ID | Monthly Cost | Yearly Outcome (scaled by aptitude) |
| --- | --- | --- |
| `bm_blood_seeker_harvest_lifeforce` | `0.10` Gold | Grants `1` Minor Lifeforce (Good: `25%` Major; Excellent: `50%` Major) + `+1` / `+2` `ancient` XP. |
| `bm_blood_seeker_hunt_captives` | `0.20` Gold | `50%` + `10%` per aptitude level (`50%` to `90%`) to spawn a captive (`bm_spawn_broker_captive_effect`) into liege's dungeon + `+1` `cunning` XP. |
| `bm_blood_seeker_seek_lore` | `0.15` Gold | Grants `+50 / +75 / +100` Piety + `+1 / +2 / +3` `wisdom` XP (Good: `20%` Minor Lifeforce; Excellent: `35%` Minor Lifeforce). |

## Where

| Concept | File |
| --- | --- |
| Court position definition | `common/court_positions/types/bm_court_positions.txt` |
| Yearly automated tasks | `common/court_positions/tasks/bm_court_position_tasks.txt` |
| Localization | `localization/english/bm_court_positions_l_english.yml` |
| Rumor expedition dispatch hook | `events/bm_interpersonal_events.txt` (`.0014`, `.0016`) |
