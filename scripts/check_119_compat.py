#!/usr/bin/env python3
"""Validate a generated CK3 1.19 edition folder using declarative compat_119 configs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from check_modifiers import (
    ALLOWLIST_FILES,
    BUILTIN_119_MODIFIERS,
    get_static_modifier_scopes,
    load_vanilla_119_definitions,
    parse_file_modifiers,
)

SYMBOLS_CONFIG_REL = "scripts/compat_119_symbols.json"

# Structural religion/culture symbols that must not leak into the 1.19 build.
FORBIDDEN_STRUCTURAL_SYMBOLS = [
    "blodtru_faith",
    "ketsudo_faith",
    "xuedao_faith",
    "rf_blodtru",
    "religion:blodtru_religion",
    "bm_icelandic",
    "innovation_prosperity_01",
    "become_blood_cultist_decision",
    "bm_repair_blodtru_reformation_decision",
    "set_character_rite",
]


def strip_comment(line: str) -> str:
    return line.split("#", 1)[0]


def check_braces_and_bom(mod_dir: Path) -> list[str]:
    errors: list[str] = []
    for root in ("common", "events", "gui", "history", "localization"):
        root_dir = mod_dir / root
        if not root_dir.is_dir():
            continue
        for p in sorted(root_dir.rglob("*")):
            if not p.is_file() or p.suffix not in {".txt", ".gui", ".yml"}:
                continue
            raw = p.read_bytes()
            if not raw.startswith(b"\xef\xbb\xbf"):
                errors.append(f"Missing UTF-8 BOM: {p.relative_to(mod_dir)}")
            if p.suffix in {".txt", ".gui"}:
                text = raw.decode("utf-8-sig", errors="replace")
                depth = 0
                for lineno, line in enumerate(text.splitlines(), 1):
                    code = strip_comment(line)
                    depth += code.count("{") - code.count("}")
                    if depth < 0:
                        errors.append(f"Negative brace depth at {p.relative_to(mod_dir)}:{lineno}")
                        break
                if depth != 0:
                    errors.append(f"Unbalanced braces (depth={depth}) in {p.relative_to(mod_dir)}")
    return errors


def check_declarative_rules(mod_dir: Path, repo_root: Path) -> list[str]:
    errors: list[str] = []
    symbols = json.loads((repo_root / SYMBOLS_CONFIG_REL).read_text(encoding="utf-8"))

    # Files intentionally replaced by override_dir are allowed to exist.
    override_files: set[str] = set()
    override_dir_rel = symbols.get("override_dir")
    if override_dir_rel:
        ov_root = repo_root / override_dir_rel
        if ov_root.is_dir():
            for p in ov_root.rglob("*"):
                if p.is_file() and p.name != ".DS_Store":
                    override_files.add(p.relative_to(ov_root).as_posix())

    for rel in symbols.get("strip_paths", []):
        if rel in override_files:
            continue
        if (mod_dir / rel).exists():
            errors.append(f"Forbidden 1.20/1.21 path present: {rel}")

    # Collect all forbidden 1.20/1.21 symbols from allowlists + compat_119_symbols.json.
    forbidden_syms: set[str] = set(FORBIDDEN_STRUCTURAL_SYMBOLS)
    forbidden_syms.update(symbols.get("traits", {}).keys())
    forbidden_syms.update(symbols.get("domicile_types", {}).keys())

    for path in ALLOWLIST_FILES.values():
        data = json.loads(path.read_text(encoding="utf-8"))
        for mod_key, entry in data.get("modifiers", {}).items():
            if "compat_119" in entry:
                forbidden_syms.add(mod_key)

    sym_re = re.compile(
        r"(?<![a-zA-Z0-9_:])(" + "|".join(re.escape(s) for s in sorted(forbidden_syms)) + r")(?![a-zA-Z0-9_])"
    )
    for root in ("common", "events", "gui", "history"):
        root_dir = mod_dir / root
        if not root_dir.is_dir():
            continue
        for p in sorted(root_dir.rglob("*")):
            if not p.is_file() or p.suffix not in {".txt", ".gui"}:
                continue
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            for lineno, line in enumerate(text.splitlines(), 1):
                code = strip_comment(line)
                for m in sym_re.finditer(code):
                    errors.append(
                        f"Forbidden 1.20/1.21 symbol '{m.group(1)}' at {p.relative_to(mod_dir)}:{lineno}"
                    )
    return errors


def check_all_modifiers_exist_in_119(mod_dir: Path) -> list[str]:
    """Verify every modifier used in the 1.19 build exists in vanilla_119_definitions.json."""
    errors: list[str] = []
    defs119 = load_vanilla_119_definitions()
    if not defs119:
        errors.append("scripts/vanilla_119_definitions.json is missing or empty.")
        return errors

    static_scopes = get_static_modifier_scopes(mod_dir)
    for root in ("common", "events"):
        root_dir = mod_dir / root
        if not root_dir.is_dir():
            continue
        for p in sorted(root_dir.rglob("*.txt")):
            for line_num, key, _val, stack, _scope in parse_file_modifiers(p, static_scopes):
                if key not in defs119 and key not in BUILTIN_119_MODIFIERS:
                    errors.append(
                        f"Modifier '{key}' (not in CK3 1.19) at {p.relative_to(mod_dir)}:{line_num} ({stack})"
                    )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate generated CK3 1.19 edition.")
    parser.add_argument(
        "target",
        type=Path,
        nargs="?",
        default=None,
        help="Path to ck3_blood_mage_119 folder (default: ../ck3_blood_mage_119).",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    mod_dir = args.target if args.target else (repo_root.parent / "ck3_blood_mage_119")

    if not mod_dir.is_dir():
        print(f"ERROR: Target 1.19 mod directory not found: {mod_dir}", file=sys.stderr)
        return 1

    errors: list[str] = []
    errors.extend(check_declarative_rules(mod_dir, repo_root))
    errors.extend(check_braces_and_bom(mod_dir))
    errors.extend(check_all_modifiers_exist_in_119(mod_dir))

    if errors:
        print(f"FAILED: {len(errors)} error(s) found in {mod_dir}:", file=sys.stderr)
        for err in errors[:50]:
            print(f"  - {err}", file=sys.stderr)
        if len(errors) > 50:
            print(f"  ... and {len(errors) - 50} more.", file=sys.stderr)
        return 1

    print(f"OK: {mod_dir} passed all CK3 1.19 compatibility checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
