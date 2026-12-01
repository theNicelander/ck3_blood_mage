---
name: nice-learn
description: >-
  Audit the current session for CK3 engine/mod mistakes, lookups, and user corrections,
  then immediately persist terse fixes into the right repo doc, skill, or validator.
disable-model-invocation: true
---

# nice-learn

Capture reusable CK3 engine/mod learnings from this session and apply them directly (no plan or proposal step). Goal: never make the same error twice.

## Hard Rules

- **Never read `error.log` or `debug.log`** unless the user explicitly instructed it (offline/cloud dev has no game logs). If log snippets are already in the conversation, you may learn from them.
- **Auto-apply learnings directly**: edit target files immediately without creating a proposal artifact or asking for confirmation.
- **Suggest larger structural changes**: in the final reply, also suggest new docs/skills/rules or refactors to existing documentation, rules, skills, or pre-commit hooks when warranted (do not perform large restructures or hook changes unasked).
- **Terse & single source of truth**: 1-3 lines per item, concrete `WRONG:` / `RIGHT:` snippets over prose, link instead of duplicating, no em-dashes (`U+2014`).

## Steps

1. **Audit the session** (conversation history; `git diff` only if needed):
   - **Errors & retries**: validator failures (`check_repo.py`, `check_modifiers.py`), wrong CK3 syntax/scopes, reverted or redone edits, silent-failure fixes.
   - **Lookups & discoveries**: non-obvious CK3 syntax verified in `ck3-full` or `script_docs`, or non-obvious mod couplings traced across files.
   - **User corrections**: explicit overrides, constraints, or naming/style rules.
   - If nothing new and reusable came up, say so and stop.

2. **Check if already documented (stop repeats)**:
   - Grep `AGENTS.md` files, `docs-ai/architecture/`, and `.agents/skills/` before adding anything.
   - If the rule **already exists** and the error still happened, do NOT duplicate it. Fix why it was missed:
     - Promote to a deterministic check in `scripts/check_repo.py` if mechanically detectable.
     - Move or add a 1-line pointer in the localized `<folder>/AGENTS.md` next to the edited files.
     - Condense buried prose into a sharp `WRONG:` / `RIGHT:` line.

3. **Route each finding (highest reliability first)**:
   - **Mechanically detectable error** (bad key/modifier, BOM, forbidden pattern, missing loc) -> `scripts/check_repo.py` (or `scripts/check_*.py`).
   - **Folder-specific CK3 syntax/gotcha** (`common/<dir>/`, `events/`, `localization/`) -> `<folder>/AGENTS.md` (plus 1-line pointer in a sibling `AGENTS.md` if needed).
   - **New `error.log` signature** (only when already in chat or user asked) -> `.agents/skills/debug-ck3-logs/SKILL.md`.
   - **Mod subsystem coupling, budget, or gotcha** -> `docs-ai/architecture/blood-mage-<subsystem>.md` (`Gotchas`).
   - **Cross-folder engine reference or repeatable recipe** -> `.agents/skills/<topic>/SKILL.md`.
   - **Repo-wide guardrail** -> root `AGENTS.md` (last resort, keep tiny; never put niche topics in `.agents/rules/`).

4. **Apply & verify**:
   - Edit the target file(s) directly.
   - Run `python3 scripts/check_repo.py`.

5. **Commit & report**:
   - Check `git branch --show-current` (if on `main` or detached `HEAD`, branch off `origin/main` first per root `AGENTS.md`).
   - Explicitly `git add` only the files you edited, commit, and push.
   - Output a short summary (`Finding | Repeat? | Applied to`) with clickable file links.
   - If the session revealed broader friction (oversized/duplicated docs, missing skill/rule, or a recurring mistake best blocked at commit time), add a brief **Suggested Refactors / New Additions** section covering docs, rules, skills, or pre-commit hooks.
