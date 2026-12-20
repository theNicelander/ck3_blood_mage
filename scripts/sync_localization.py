#!/usr/bin/env python3
"""
Blood Mages CK3 Mod - Hash-Based Localization Sync & Validator

Tracks English source strings via inline SHA-256 hash comments (#src:<8hex>)
in target language files under localization/<lang>/. Never modifies English
localization files.

Subcommands:
  status   Show per-file and total sync counts for a target language.
  diff     Emit only missing, stale, or unhashed keys needing translation.
  apply    Validate and write translated entries, auto-pruning orphan keys.
  validate Check formatting and CK3 markup parity for a target language.
  audit    Report duplicate English hashes with multiple target translations.
  hash     Print the 8-character SHA-256 hash of an English string.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

SUPPORTED_LANGUAGES: tuple[str, ...] = (
    "french",
    "german",
    "japanese",
    "korean",
    "polish",
    "russian",
    "simp_chinese",
    "spanish",
)

KEY_LINE_RE = re.compile(
    r'^(?P<indent>[ \t]*)(?P<key>[a-zA-Z0-9_.:]+):(?P<version>\d*)(?P<gap>\s*)"(?P<value>.*)"(?P<tail>.*)$'
)
HASH_COMMENT_RE = re.compile(r"#\s*src:([0-9a-f]{8})\b")
LANG_HEADER_RE = re.compile(r"^l_([a-z_]+):\s*$")

# CK3 inline tokens to verify verbatim parity against English source.
DOLLAR_TOKEN_RE = re.compile(r"\$[a-zA-Z0-9_.:+-]+\$")
ICON_TOKEN_RE = re.compile(r"@[a-zA-Z0-9_]+!")
BRACKET_TOKEN_RE = re.compile(r"\[[^\[\]]+\]")
FORMAT_OPEN_RE = re.compile(r"#[a-zA-Z][a-zA-Z0-9_:;]*")
FORMAT_CLOSE_RE = re.compile(r"#!")
FORBIDDEN_CHARS_RE = re.compile(r'\\"|\\x27|\u2014')


@dataclass
class LocEntry:
    key: str
    version: str
    value: str
    indent: str
    src_hash: str | None
    line_num: int
    raw_tail: str


def compute_hash(english_value: str) -> str:
    """Return 8-char lowercase SHA-256 hex digest of an English quoted value."""
    return hashlib.sha256(english_value.encode("utf-8")).hexdigest()[:8]


def is_passthrough(english_value: str) -> bool:
    """Return True if the value has no prose words outside CK3 tokens."""
    stripped = english_value
    stripped = DOLLAR_TOKEN_RE.sub("", stripped)
    stripped = ICON_TOKEN_RE.sub("", stripped)
    stripped = BRACKET_TOKEN_RE.sub("", stripped)
    stripped = FORMAT_OPEN_RE.sub("", stripped)
    stripped = FORMAT_CLOSE_RE.sub("", stripped)
    stripped = stripped.replace(r"\n", "")
    # Remove whitespace, punctuation, and standalone digits/symbols
    stripped = re.sub(r"[\s\d.,;:!?()/\-+%='&|$]+", "", stripped)
    return len(stripped) == 0


def parse_loc_file(path: Path) -> tuple[str | None, list[LocEntry], list[str]]:
    """Parse a CK3 YAML localization file into (lang_header, entries, syntax_errors)."""
    raw = path.read_bytes()
    errors: list[str] = []
    if not raw.startswith(b"\xef\xbb\xbf"):
        errors.append("Missing UTF-8 BOM")
    if not raw.endswith(b"\n"):
        errors.append("Missing trailing newline")

    text = raw.decode("utf-8-sig")
    lang_header: str | None = None
    entries: list[LocEntry] = []

    for line_num, line in enumerate(text.splitlines(), start=1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        hm = LANG_HEADER_RE.match(s)
        if hm and lang_header is None:
            lang_header = hm.group(1)
            continue
        m = KEY_LINE_RE.match(line)
        if not m:
            if lang_header is not None:
                errors.append(f"Line {line_num}: Unparseable localization line: {s[:60]}")
            continue
        tail = m.group("tail").strip()
        if tail and not tail.startswith("#"):
            errors.append(f"Line {line_num}: Stray characters after closing quote: {tail[:40]}")
        hm_src = HASH_COMMENT_RE.search(tail)
        entries.append(
            LocEntry(
                key=m.group("key"),
                version=m.group("version"),
                value=m.group("value"),
                indent=m.group("indent"),
                src_hash=hm_src.group(1) if hm_src else None,
                line_num=line_num,
                raw_tail=tail,
            )
        )
    return lang_header, entries, errors


def english_to_target_rel(en_rel: Path, lang: str) -> Path:
    """Map english/.../foo_l_english.yml -> <lang>/.../foo_l_<lang>.yml."""
    parts = list(en_rel.parts)
    if parts and parts[0] == "english":
        parts[0] = lang
    name = parts[-1]
    if name.endswith("_l_english.yml"):
        parts[-1] = name[: -len("_l_english.yml")] + f"_l_{lang}.yml"
    else:
        parts[-1] = name.replace("_english", f"_{lang}")
    return Path(*parts)


def get_english_files(loc_root: Path, file_filter: str | None = None) -> list[Path]:
    en_root = loc_root / "english"
    if not en_root.is_dir():
        print(f"Error: English localization directory not found: {en_root}", file=sys.stderr)
        sys.exit(1)
    files = sorted(en_root.rglob("*.yml"))
    if file_filter:
        norm = file_filter.replace("\\", "/").strip("/")
        files = [
            f
            for f in files
            if norm in str(f.relative_to(loc_root)).replace("\\", "/")
            or f.name == norm
        ]
    return files


def normalize_bracket_token(token: str) -> str:
    """Strip only case-formatting pipe flags (U/L/u/l) from a CK3 [...] token."""
    inner = token[1:-1]
    if "|" not in inner:
        return token
    expr, flags = inner.split("|", 1)
    kept_flags = "".join(ch for ch in flags if ch not in "ULul")
    return f"[{expr}|{kept_flags}]" if kept_flags else f"[{expr}]"


def validate_translation(en_value: str, target_value: str) -> tuple[list[str], list[str]]:
    """
    Validate a translated value against its English source.
    Returns (errors, warnings). Errors block apply and fail validate.
    """
    errors: list[str] = []
    warnings: list[str] = []

    if '"' in target_value:
        errors.append("Contains unescaped or stray double-quote '\"'")
    bad_chars = sorted({m.group(0) for m in FORBIDDEN_CHARS_RE.finditer(target_value)})
    if bad_chars:
        errors.append(f"Forbidden character/sequence: {', '.join(repr(c) for c in bad_chars)}")

    if is_passthrough(en_value):
        if target_value != en_value:
            errors.append(
                f"Pass-through value altered (expected exact '{en_value}', got '{target_value}')"
            )
        return errors, warnings

    en_dollars = Counter(DOLLAR_TOKEN_RE.findall(en_value))
    tg_dollars = Counter(DOLLAR_TOKEN_RE.findall(target_value))
    if en_dollars != tg_dollars:
        errors.append(
            f"Mismatched $key$ refs: expected {dict(en_dollars)}, got {dict(tg_dollars)}"
        )

    en_icons = Counter(ICON_TOKEN_RE.findall(en_value))
    tg_icons = Counter(ICON_TOKEN_RE.findall(target_value))
    if en_icons != tg_icons:
        errors.append(
            f"Mismatched @icon! refs: expected {dict(en_icons)}, got {dict(tg_icons)}"
        )

    en_brackets = Counter(normalize_bracket_token(t) for t in BRACKET_TOKEN_RE.findall(en_value))
    tg_brackets = Counter(normalize_bracket_token(t) for t in BRACKET_TOKEN_RE.findall(target_value))
    if en_brackets != tg_brackets:
        errors.append(
            f"Mismatched [...] expressions: expected {dict(en_brackets)}, got {dict(tg_brackets)}"
        )

    en_opens = Counter(FORMAT_OPEN_RE.findall(en_value))
    tg_opens = Counter(FORMAT_OPEN_RE.findall(target_value))
    en_closes = len(FORMAT_CLOSE_RE.findall(en_value))
    tg_closes = len(FORMAT_CLOSE_RE.findall(target_value))
    if en_opens != tg_opens or en_closes != tg_closes:
        errors.append(
            f"Mismatched formatting tags: expected {dict(en_opens)} / {en_closes} '#!', got {dict(tg_opens)} / {tg_closes} '#!'"
        )

    en_nl = en_value.count(r"\n")
    tg_nl = target_value.count(r"\n")
    if en_nl != tg_nl:
        warnings.append(f"Line-break escape count differs: English has {en_nl}, target has {tg_nl}")

    return errors, warnings


def build_key_line(indent: str, key: str, version: str, value: str, src_hash: str) -> str:
    return f'{indent}{key}:{version} "{value}" #src:{src_hash}'


def write_loc_file(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = "\n".join(lines).rstrip("\n") + "\n"
    path.write_bytes(b"\xef\xbb\xbf" + content.encode("utf-8"))


def scan_status(
    loc_root: Path, lang: str, file_filter: str | None = None
) -> tuple[list[dict], list[dict], list[Path]]:
    """
    Scan English vs target language files.
    Returns (file_summaries, diff_items, orphan_files).
    """
    en_files = get_english_files(loc_root, file_filter)
    expected_targets: set[Path] = set()
    summaries: list[dict] = []
    diffs: list[dict] = []

    for en_path in en_files:
        en_rel = en_path.relative_to(loc_root)
        tg_rel = english_to_target_rel(en_rel, lang)
        tg_path = loc_root / tg_rel
        expected_targets.add(tg_path.resolve())

        _, en_entries, en_errs = parse_loc_file(en_path)
        if en_errs:
            print(f"Warning: {en_rel}: {'; '.join(en_errs)}", file=sys.stderr)

        tg_map: dict[str, LocEntry] = {}
        if tg_path.is_file():
            _, tg_entries, _ = parse_loc_file(tg_path)
            tg_map = {e.key: e for e in tg_entries}

        counts = {"total": len(en_entries), "ok": 0, "missing": 0, "stale": 0, "no_hash": 0, "orphan": 0}
        en_keys = {e.key for e in en_entries}

        for e in en_entries:
            en_hash = compute_hash(e.value)
            te = tg_map.get(e.key)
            if te is None:
                counts["missing"] += 1
                diffs.append(
                    {
                        "file": str(en_rel).replace("\\", "/"),
                        "target_file": str(tg_rel).replace("\\", "/"),
                        "key": e.key,
                        "version": e.version,
                        "hash": en_hash,
                        "en": e.value,
                        "current_target": None,
                        "reason": "missing",
                        "is_passthrough": is_passthrough(e.value),
                    }
                )
            elif te.src_hash is None:
                counts["no_hash"] += 1
                diffs.append(
                    {
                        "file": str(en_rel).replace("\\", "/"),
                        "target_file": str(tg_rel).replace("\\", "/"),
                        "key": e.key,
                        "version": e.version,
                        "hash": en_hash,
                        "en": e.value,
                        "current_target": te.value,
                        "reason": "no_hash",
                        "is_passthrough": is_passthrough(e.value),
                    }
                )
            elif te.src_hash != en_hash:
                counts["stale"] += 1
                diffs.append(
                    {
                        "file": str(en_rel).replace("\\", "/"),
                        "target_file": str(tg_rel).replace("\\", "/"),
                        "key": e.key,
                        "version": e.version,
                        "hash": en_hash,
                        "en": e.value,
                        "current_target": te.value,
                        "reason": "stale",
                        "is_passthrough": is_passthrough(e.value),
                    }
                )
            else:
                counts["ok"] += 1

        for key in tg_map:
            if key not in en_keys:
                counts["orphan"] += 1

        summaries.append({"file": str(en_rel).replace("\\", "/"), "target_file": str(tg_rel).replace("\\", "/"), **counts})

    orphan_files: list[Path] = []
    tg_root = loc_root / lang
    if tg_root.is_dir() and not file_filter:
        for p in sorted(tg_root.rglob("*.yml")):
            if p.resolve() not in expected_targets:
                orphan_files.append(p.relative_to(loc_root))

    return summaries, diffs, orphan_files


def cmd_status(args: argparse.Namespace) -> int:
    loc_root = Path(args.loc_root)
    summaries, _, orphan_files = scan_status(loc_root, args.lang, args.file)

    totals = {"total": 0, "ok": 0, "missing": 0, "stale": 0, "no_hash": 0, "orphan": 0}
    print(f"Localization status for '{args.lang}':")
    for s in summaries:
        for k in totals:
            totals[k] += s[k]
        if s["ok"] != s["total"] or s["orphan"] > 0 or args.all:
            print(
                f"  {s['file']}: {s['ok']}/{s['total']} ok "
                f"(missing={s['missing']}, stale={s['stale']}, no_hash={s['no_hash']}, orphan={s['orphan']})"
            )

    pct = (totals["ok"] / totals["total"] * 100.0) if totals["total"] else 100.0
    print(
        f"Total: {totals['ok']}/{totals['total']} ({pct:.1f}%) ok | "
        f"missing={totals['missing']} stale={totals['stale']} "
        f"no_hash={totals['no_hash']} orphan={totals['orphan']}"
    )
    if orphan_files:
        for of in orphan_files:
            print(f"  ORPHAN FILE: {of}")
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    loc_root = Path(args.loc_root)
    _, diffs, _ = scan_status(loc_root, args.lang, args.file)
    if args.limit is not None and args.limit > 0:
        diffs = diffs[: args.limit]

    if args.format == "json":
        print(json.dumps(diffs, ensure_ascii=False, indent=2))
    else:
        for d in diffs:
            pt = " [passthrough]" if d["is_passthrough"] else ""
            print(f"[{d['reason']}] {d['file']} :: {d['key']} (#src:{d['hash']}){pt}")
            print(f"  EN: {d['en']}")
            if d["current_target"] is not None:
                print(f"  TG: {d['current_target']}")
        print(f"\nKeys needing translation: {len(diffs)}")
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    loc_root = Path(args.loc_root)
    input_path = Path(args.input)
    try:
        payload = json.loads(input_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"Error reading input JSON '{input_path}': {e}", file=sys.stderr)
        return 1

    if not isinstance(payload, list):
        print("Error: input JSON must be a list of {file, key, text} objects.", file=sys.stderr)
        return 1

    # Index incoming translations by (normalized_en_rel, key) -> text
    incoming_by_file: dict[str, dict[str, str]] = {}
    for idx, item in enumerate(payload):
        if not isinstance(item, dict) or not {"file", "key", "text"} <= item.keys():
            print(f"Error: item {idx} must have keys 'file', 'key', 'text'.", file=sys.stderr)
            return 1
        rel_str = str(item["file"]).replace("\\", "/")
        incoming_by_file.setdefault(rel_str, {})[str(item["key"])] = str(item["text"])

    en_files = get_english_files(loc_root)
    en_by_rel = {str(p.relative_to(loc_root)).replace("\\", "/"): p for p in en_files}

    # Warn about any input entries referencing unknown English files
    for rel_str in incoming_by_file:
        if rel_str not in en_by_rel:
            print(f"Error: unknown English file in input: {rel_str}", file=sys.stderr)
            return 1

    # First pass: validate ALL incoming translations before writing anything.
    validation_errors = 0
    warning_count = 0
    en_cache: dict[str, tuple[list[LocEntry], dict[str, LocEntry]]] = {}

    for rel_str, updates in incoming_by_file.items():
        _, en_entries, _ = parse_loc_file(en_by_rel[rel_str])
        en_map = {e.key: e for e in en_entries}
        en_cache[rel_str] = (en_entries, en_map)
        for key, text in updates.items():
            if key not in en_map:
                print(f"ERROR {rel_str} :: {key}: key does not exist in English source", file=sys.stderr)
                validation_errors += 1
                continue
            errs, warns = validate_translation(en_map[key].value, text)
            for w in warns:
                print(f"WARN  {rel_str} :: {key}: {w}", file=sys.stderr)
                warning_count += 1
            for e in errs:
                print(f"ERROR {rel_str} :: {key}: {e}", file=sys.stderr)
                validation_errors += 1

    if validation_errors > 0:
        print(
            f"Aborted: {validation_errors} validation error(s) found. No files were modified.",
            file=sys.stderr,
        )
        return 1

    # Second pass: write updated target files + auto-prune orphans in matched target files.
    updated_count = 0
    pruned_count = 0
    files_written = 0

    for en_rel_str, en_path in en_by_rel.items():
        tg_rel = english_to_target_rel(Path(en_rel_str), args.lang)
        tg_path = loc_root / tg_rel
        updates = incoming_by_file.get(en_rel_str, {})

        if not updates and not tg_path.is_file():
            continue

        if en_rel_str in en_cache:
            en_entries, en_map = en_cache[en_rel_str]
        else:
            _, en_entries, _ = parse_loc_file(en_path)
            en_map = {e.key: e for e in en_entries}

        existing_tg: dict[str, LocEntry] = {}
        if tg_path.is_file():
            _, tg_entries, _ = parse_loc_file(tg_path)
            existing_tg = {e.key: e for e in tg_entries}

        # Check for orphan keys to auto-prune
        file_pruned = [k for k in existing_tg if k not in en_map]
        for k in file_pruned:
            print(f"PRUNED {tg_rel}: {k}")
            pruned_count += 1

        if not updates and not file_pruned:
            continue

        # Rebuild target file mirroring English layout (comments & blank lines),
        # preserving already-translated keys and updating supplied keys.
        en_raw_lines = en_path.read_bytes().decode("utf-8-sig").splitlines()
        out_lines: list[str] = []
        header_written = False
        for raw_line in en_raw_lines:
            s = raw_line.strip()
            if not s:
                if out_lines and out_lines[-1] != "":
                    out_lines.append("")
                continue
            if s.startswith("#"):
                out_lines.append(raw_line)
                continue
            if LANG_HEADER_RE.match(s) and not header_written:
                out_lines.append(f"l_{args.lang}:")
                header_written = True
                continue
            m = KEY_LINE_RE.match(raw_line)
            if not m:
                continue
            key = m.group("key")
            en_e = en_map[key]
            en_hash = compute_hash(en_e.value)
            indent = en_e.indent if en_e.indent else "  "
            if key in updates:
                out_lines.append(build_key_line(indent, key, en_e.version, updates[key], en_hash))
                updated_count += 1
            elif key in existing_tg:
                te = existing_tg[key]
                if te.src_hash is not None:
                    out_lines.append(build_key_line(indent, te.key, en_e.version, te.value, te.src_hash))
                else:
                    out_lines.append(f'{indent}{te.key}:{en_e.version} "{te.value}"')

        if not header_written:
            out_lines.insert(0, f"l_{args.lang}:")

        write_loc_file(tg_path, out_lines)
        files_written += 1

    # Report orphan target files (never silently deleted).
    expected_targets = {
        (loc_root / english_to_target_rel(Path(r), args.lang)).resolve() for r in en_by_rel
    }
    tg_root = loc_root / args.lang
    if tg_root.is_dir():
        for p in sorted(tg_root.rglob("*.yml")):
            if p.resolve() not in expected_targets:
                print(f"ORPHAN FILE {p.relative_to(loc_root)}")

    print(
        f"Applied {updated_count} translation(s) across {files_written} file(s); "
        f"pruned {pruned_count} orphan key(s); {warning_count} warning(s)."
    )
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    loc_root = Path(args.loc_root)
    en_files = get_english_files(loc_root, args.file)
    error_count = 0
    warning_count = 0
    checked_keys = 0

    for en_path in en_files:
        en_rel = en_path.relative_to(loc_root)
        tg_rel = english_to_target_rel(en_rel, args.lang)
        tg_path = loc_root / tg_rel
        if not tg_path.is_file():
            continue

        _, en_entries, _ = parse_loc_file(en_path)
        en_map = {e.key: e for e in en_entries}
        lang_header, tg_entries, syntax_errs = parse_loc_file(tg_path)

        for se in syntax_errs:
            print(f"ERROR {tg_rel}: {se}", file=sys.stderr)
            error_count += 1
        if lang_header != args.lang:
            print(
                f"ERROR {tg_rel}: Expected header 'l_{args.lang}:', found 'l_{lang_header}:'",
                file=sys.stderr,
            )
            error_count += 1

        for te in tg_entries:
            checked_keys += 1
            if te.key not in en_map:
                print(f"WARN  {tg_rel} :: {te.key}: orphan key (not in English)", file=sys.stderr)
                warning_count += 1
                continue
            errs, warns = validate_translation(en_map[te.key].value, te.value)
            for w in warns:
                print(f"WARN  {tg_rel} :: {te.key}: {w}", file=sys.stderr)
                warning_count += 1
            for e in errs:
                print(f"ERROR {tg_rel} :: {te.key}: {e}", file=sys.stderr)
                error_count += 1

    print(
        f"Validated {checked_keys} key(s) for '{args.lang}': "
        f"{error_count} error(s), {warning_count} warning(s)."
    )
    return 1 if error_count > 0 else 0


def cmd_audit(args: argparse.Namespace) -> int:
    loc_root = Path(args.loc_root)
    by_hash: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    en_by_hash: dict[str, str] = {}

    for en_path in get_english_files(loc_root, args.file):
        en_rel = en_path.relative_to(loc_root)
        _, en_entries, _ = parse_loc_file(en_path)
        for e in en_entries:
            en_by_hash[compute_hash(e.value)] = e.value
        tg_path = loc_root / english_to_target_rel(en_rel, args.lang)
        if not tg_path.is_file():
            continue
        _, tg_entries, _ = parse_loc_file(tg_path)
        for te in tg_entries:
            if te.src_hash:
                by_hash[te.src_hash][te.value].append(f"{tg_path.name}:{te.key}")

    drifts = [(h, variants) for h, variants in by_hash.items() if len(variants) > 1]
    print(f"Found {len(drifts)} English string(s) with multiple '{args.lang}' translations:")
    for h, variants in sorted(drifts, key=lambda x: -sum(len(v) for v in x[1].values())):
        en_text = en_by_hash.get(h, "?")
        print(f"\n[{h}] EN: {en_text}")
        for val, locs in sorted(variants.items(), key=lambda x: -len(x[1])):
            sample = ", ".join(locs[:4])
            extra = f" (+{len(locs) - 4} more)" if len(locs) > 4 else ""
            print(f"  ({len(locs)}x) {val}  <-- {sample}{extra}")
    return 0


def cmd_hash(args: argparse.Namespace) -> int:
    print(compute_hash(args.text))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Hash-based CK3 localization sync and validation tool."
    )
    parser.add_argument(
        "--loc-root",
        default="localization",
        help="Path to localization directory (default: localization).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show sync counts for a target language.")
    p_status.add_argument("--lang", required=True, choices=SUPPORTED_LANGUAGES)
    p_status.add_argument("--file", default=None, help="Optional filename/substring filter.")
    p_status.add_argument("--all", action="store_true", help="Print 100%% ok files too.")
    p_status.set_defaults(func=cmd_status)

    p_diff = sub.add_parser("diff", help="Emit missing, stale, or unhashed keys.")
    p_diff.add_argument("--lang", required=True, choices=SUPPORTED_LANGUAGES)
    p_diff.add_argument("--file", default=None, help="Optional filename/substring filter.")
    p_diff.add_argument("--format", choices=("json", "text"), default="text")
    p_diff.add_argument("--limit", type=int, default=None)
    p_diff.set_defaults(func=cmd_diff)

    p_apply = sub.add_parser("apply", help="Validate and apply translations from JSON.")
    p_apply.add_argument("--lang", required=True, choices=SUPPORTED_LANGUAGES)
    p_apply.add_argument("--input", required=True, help="JSON list of {file, key, text}.")
    p_apply.set_defaults(func=cmd_apply)

    p_val = sub.add_parser("validate", help="Validate existing target language files.")
    p_val.add_argument("--lang", required=True, choices=SUPPORTED_LANGUAGES)
    p_val.add_argument("--file", default=None, help="Optional filename/substring filter.")
    p_val.set_defaults(func=cmd_validate)

    p_audit = sub.add_parser(
        "audit", help="Report duplicate English hashes with multiple target translations."
    )
    p_audit.add_argument("--lang", required=True, choices=SUPPORTED_LANGUAGES)
    p_audit.add_argument("--file", default=None, help="Optional filename/substring filter.")
    p_audit.set_defaults(func=cmd_audit)

    p_hash = sub.add_parser("hash", help="Print 8-char SHA-256 hash of an English string.")
    p_hash.add_argument("text")
    p_hash.set_defaults(func=cmd_hash)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
