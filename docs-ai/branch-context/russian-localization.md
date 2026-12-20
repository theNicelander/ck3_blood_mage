# russian-localization: Add complete Russian localization for Blood Mages v1.21.29

PR: #111

## Summary

- Add Russian localization for Blood Mages v1.21.29, synced with main at 41c0da51 (#226).
- Adopt the inline `#src` hashes from #222 for all 3,054 entries and fill the six missing Russian glossary entries.
- Translate the starting archmage rule and update Lifeforce transmutation and childbirth tooltips. Match the older edition's Russian exclusions to its English files.
- Use gender-neutral wording where English has no gender selector. Keep context-specific forms for pronouns, faith names, and UI labels.

## Validation

- Both the original #222 validator and the current sync tool report zero errors and warnings. The Russian sync diff is empty.
- Built and validated CK3 1.21 (3,054 keys in 51 files) and CK3 1.19/1.20 (2,358 keys in 43 files). Repository and compatibility checks passed.
- Reviewed 27 remaining groups with context-dependent translations. In-game validation is pending.

## Upstream placeholder

The English acolyte and archmage track descriptions contain 12 literal `$` values. The sync tool requires these to pass through unchanged. They may display as placeholders until corrected in English.
