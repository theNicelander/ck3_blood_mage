# Court Positions (`common/court_positions/`)

Verify syntax against vanilla `ck3-full/common/court_positions/{types/_court_positions.info,tasks/_court_position_tasks.info}`.

- **Task scopes (`tasks/`)**: `root` is the **employee**; `scope:liege` is the **employer**. Check aptitude on `root` via `"aptitude(<position_id>)"` (`0` terrible, `1` poor, `2` average, `3` good, `4` excellent).
- **Scaling modifier keys**: `scaling_employer_modifiers` / `scaling_employer_court_modifiers` accept only `terrible`, `poor`, `average`, `good`, `excellent` (any other key errors).
- **Salary & governments (`types/`)**: guard `gold` with `scope:liege = { has_treasury = no NOT = { government_has_flag = government_is_landless_adventurer } }` and `treasury` with `scope:liege = { has_treasury = yes }`.
- **Lifecycle hooks**: wire `basic_gained_court_position_effect`, `basic_revoked_court_position_effect`, `basic_invalidated_court_position_effect`, and `court_position_vacated_event_effect = { COURT_POSITION_TYPE = <id> }`.
- **Vanilla aptitude desc keys**: `court_position_skill_learning`, `court_position_skill_intrigue`, `court_position_skill_prowess`, `court_position_mystic_1_trait`..`_3_trait`, `court_position_herbalist_trait`.
- **Icons (required or pink checkerboard)**: every position needs `gfx/interface/icons/court_position_types/<position_id>.dds` and every task needs `gfx/interface/icons/court_position_task_types/<task_id>.dds` (copy from Steam `game/gfx/interface/icons/court_position_{types,task_types}/`).
