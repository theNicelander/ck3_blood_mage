#!/usr/bin/env python3
"""Validate a generated CK3 1.19/1.20 Overhaul edition folder against both 1.19 and 1.20."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile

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
VANILLA_120_DEFS_REL = "scripts/vanilla_120_definitions.json"

# Structural religion/culture/version-divergent symbols that must not leak into the 1.19/1.20 build.
FORBIDDEN_STRUCTURAL_SYMBOLS = [
    "blodtru_faith",
    "ketsudo_faith",
    "xuedao_faith",
    "rf_blodtru",
    "religion:blodtru_religion",
    "become_blood_cultist_decision",
    "bm_repair_blodtru_reformation_decision",
    "set_character_rite",
    "is_in_activity",
    "holding_is_feudalized",
    "lifestyle_scholar",
    "bm_icelandic",
    "bm_icelandic_culture",
    "bm_setup_icelandic_culture_on_start",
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
    forbidden_syms.update(symbols.get("innovations", {}).keys())
    forbidden_syms.update(symbols.get("culture_parameters", {}).keys())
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

    # Scoped 1.19-vs-1.20/1.21-only syntax checks (token names that are valid in other folders).
    scoped_forbidden = [
        ("common/scripted_effects", re.compile(r"^\s*rite\s*="), "1.20/1.21 'rite =' parameter"),
        (
            "common/character_interaction_categories",
            re.compile(r"^\s*icon\s*="),
            "1.20/1.21 category 'icon =' field",
        ),
        (
            "common",
            re.compile(r"\b(?:has_trait|add_trait|remove_trait)\s*=\s*scholar\b|^\s*scholar\s*=\s*\{"),
            "1.19-only 'scholar' trait (removed in 1.20)",
        ),
        (
            "events",
            re.compile(r"\b(?:has_trait|add_trait|remove_trait)\s*=\s*scholar\b"),
            "1.19-only 'scholar' trait (removed in 1.20)",
        ),
    ]
    for rel_dir, pat, desc in scoped_forbidden:
        sub_dir = mod_dir / rel_dir
        if not sub_dir.is_dir():
            continue
        for p in sorted(sub_dir.rglob("*.txt")):
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            for lineno, line in enumerate(text.splitlines(), 1):
                if pat.search(strip_comment(line)):
                    errors.append(f"Forbidden {desc} at {p.relative_to(mod_dir)}:{lineno}")
    return errors


def load_vanilla_120_definitions(repo_root: Path) -> set[str]:
    p = repo_root / VANILLA_120_DEFS_REL
    if not p.is_file():
        return set()
    data = json.loads(p.read_text(encoding="utf-8"))
    return set(data.keys()) if isinstance(data, dict) else set(data)


def check_all_modifiers_exist_in_119_and_120(mod_dir: Path, repo_root: Path) -> list[str]:
    """Verify every modifier used in the 1.19/1.20 build exists in BOTH 1.19 and 1.20."""
    errors: list[str] = []
    defs119 = load_vanilla_119_definitions()
    if not defs119:
        errors.append("scripts/vanilla_119_definitions.json is missing or empty.")
        return errors
    defs120 = load_vanilla_120_definitions(repo_root)
    if not defs120:
        errors.append("scripts/vanilla_120_definitions.json is missing or empty.")
        return errors

    static_scopes = get_static_modifier_scopes(mod_dir)
    for root in ("common", "events"):
        root_dir = mod_dir / root
        if not root_dir.is_dir():
            continue
        for p in sorted(root_dir.rglob("*.txt")):
            for line_num, key, _val, stack, _scope in parse_file_modifiers(p, static_scopes):
                if key in BUILTIN_119_MODIFIERS:
                    continue
                if key not in defs119:
                    errors.append(
                        f"Modifier '{key}' (not in CK3 1.19) at {p.relative_to(mod_dir)}:{line_num} ({stack})"
                    )
                if key not in defs120:
                    errors.append(
                        f"Modifier '{key}' (not in CK3 1.20) at {p.relative_to(mod_dir)}:{line_num} ({stack})"
                    )
    return errors


def run_checks(mod_dir: Path, repo_root: Path) -> int:
    if not mod_dir.is_dir():
        print(f"ERROR: Target 1.19/1.20 mod directory not found: {mod_dir}", file=sys.stderr)
        return 1

    errors: list[str] = []
    errors.extend(check_declarative_rules(mod_dir, repo_root))
    errors.extend(check_braces_and_bom(mod_dir))
    errors.extend(check_all_modifiers_exist_in_119_and_120(mod_dir, repo_root))

    if errors:
        print(f"FAILED: {len(errors)} error(s) found in {mod_dir}:", file=sys.stderr)
        for err in errors[:50]:
            print(f"  - {err}", file=sys.stderr)
        if len(errors) > 50:
            print(f"  ... and {len(errors) - 50} more.", file=sys.stderr)
        return 1

    print(f"OK: {mod_dir} passed all CK3 1.19 + 1.20 compatibility checks.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate generated CK3 1.19 edition.")
    parser.add_argument(
        "target",
        type=Path,
        nargs="?",
        default=None,
        help="Path to ck3_blood_mage_119 folder (default: ../ck3_blood_mage_119).",
    )
    parser.add_argument(
        "--build-tmp",
        action="store_true",
        help="Build the 1.19 edition into a temporary directory and validate it (hermetic, for pre-commit).",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent

    if args.build_tmp:
        from build_editions import (
            FOLDER_119,
            NAME_119,
            TAGS_119,
            WORKSHOP_ID_119,
            write_edition,
        )

        with tempfile.TemporaryDirectory(prefix="bm_119_check_") as tmp:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                dest_dir = write_edition(
                    repo_root,
                    Path(tmp),
                    edition="119",
                    folder_name=FOLDER_119,
                    mod_name=NAME_119,
                    version="1.19/1.20",
                    supported_version="1.*",
                    tags=TAGS_119,
                    remote_file_id=WORKSHOP_ID_119,
                )
            rc = run_checks(dest_dir, repo_root)
            if rc != 0 and buf.getvalue().strip():
                print(buf.getvalue().rstrip(), file=sys.stderr)
            return rc

    mod_dir = args.target if args.target else (repo_root.parent / "ck3_blood_mage_119")
    return run_checks(mod_dir, repo_root)


if __name__ == "__main__":
    sys.exit(main())
