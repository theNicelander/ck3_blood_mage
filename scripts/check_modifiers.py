#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
CK3 Blood Mage Mod - Modifier Usage & Allowlist Validator
Enforces that:
1. All modifiers used across the mod (in modifiers, traits, holy sites, doctrines,
   buildings, and domiciles) belong to the scope-appropriate allowlist:
   - scripts/modifiers_character_allowlist.json
   - scripts/modifiers_county_allowlist.json (includes county & province/holding)
   - scripts/modifiers_domicile_allowlist.json
2. No modifier can be added to an allowlist unless verified to exist in vanilla CK3 1.21
   definition formats (common/modifier_definition_formats/ + C++ custom code overwrites).
3. Provides --add <modifier> --scope <scope> to safely confirm and append new modifiers.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_VANILLA_PATH = Path("/Users/clarabotet/Petur/ck3-full")
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
ALLOWLIST_FILES = {
    "character": SCRIPT_DIR / "modifiers_character_allowlist.json",
    "county": SCRIPT_DIR / "modifiers_county_allowlist.json",
    "domicile": SCRIPT_DIR / "modifiers_domicile_allowlist.json",
}
ALLOWLIST_DESCRIPTIONS = {
    "character": "Allowlist of vanilla CK3 character-scoped modifiers permitted in ck3_blood_mage.",
    "county": "Allowlist of vanilla CK3 county/province/holding-scoped modifiers permitted in ck3_blood_mage.",
    "domicile": "Allowlist of vanilla CK3 domicile-scoped modifiers permitted in ck3_blood_mage.",
}
VANILLA_DEFS_FALLBACK = SCRIPT_DIR / "vanilla_all_definitions.json"
VANILLA_119_DEFS_FILE = SCRIPT_DIR / "vanilla_119_definitions.json"
BUILTIN_119_MODIFIERS = {
    "diplomacy",
    "health",
    "monthly_lifestyle_xp_gain_add",
    "negate_health_penalty_add",
}

MODIFIER_BLOCK_SCOPES = {
    "character_modifier": "character",
    "doctrine_character_modifier": "character",
    "clergy_modifier": "character",
    "holder_modifier": "character",
    "owner_modifier": "character",
    "county_holder_character_modifier": "character",
    "faith_character_modifier": "character",
    "county_modifier": "county",
    "duchy_capital_county_modifier": "county",
    "province_modifier": "county",
    "domicile_modifier": "domicile",
    "domicile_temperament_high_modifier": "domicile",
    "domicile_temperament_low_modifier": "domicile",
}
MODIFIER_BLOCK_NAMES = set(MODIFIER_BLOCK_SCOPES.keys())

MODIFIER_FILE_METADATA = {
    "icon",
    "desc",
    "stacking",
    "name",
    "soundeffect",
    "scale",
    "value",
    "decay",
    "show_as_positive",
    "major",
}

TRAIT_METADATA = {
    "category",
    "flag",
    "icon",
    "desc",
    "ruler_designer_cost",
    "index",
    "tracks",
    "shown_in_ruler_designer",
    "potential",
    "same_opinion",
    "same_opinion_if_same_faith",
    "opposite_opinion",
    "birth",
    "random_creation",
    "inherit_chance",
    "genetic",
    "enables_inbred",
    "good",
    "trait_exclusive_if_realm_has_dlc",
    "name",
    "group",
}

# Modifiers with custom C++ engine overwrites documented in vanilla 00_definitions.txt
ENGINE_CUSTOM_OVERWRITES = {
    "health": "00_definitions.txt (custom code overwrite)",
    "child_health": "00_definitions.txt (custom code overwrite)",
    "adult_health": "00_definitions.txt (custom code overwrite)",
    "elderly_health": "00_definitions.txt (custom code overwrite)",
    "negate_health_penalty_add": "00_definitions.txt (custom code overwrite)",
}


def load_vanilla_definitions(vanilla_root: Path | None = None) -> dict[str, str]:
    """
    Load all vanilla modifier definitions from common/modifier_definition_formats/*.txt.
    Falls back to scripts/vanilla_all_definitions.json if the vanilla folder is absent.
    """
    target_root = vanilla_root or DEFAULT_VANILLA_PATH
    formats_dir = target_root / "common" / "modifier_definition_formats"

    defs: dict[str, str] = {}

    if formats_dir.is_dir():
        for txt_file in sorted(formats_dir.glob("*.txt")):
            fname = txt_file.name
            try:
                with open(txt_file, "r", encoding="utf-8-sig", errors="ignore") as fp:
                    for line in fp:
                        m = re.match(r"^([a-zA-Z0-9_]+)\s*=", line.strip())
                        if m:
                            defs[m.group(1)] = fname
            except OSError as e:
                print(f"[WARN] Failed to read {txt_file}: {e}", file=sys.stderr)
        defs.update(ENGINE_CUSTOM_OVERWRITES)
        return defs

    if VANILLA_DEFS_FALLBACK.is_file():
        try:
            with open(VANILLA_DEFS_FALLBACK, "r", encoding="utf-8") as fp:
                loaded = json.load(fp)
                if isinstance(loaded, dict):
                    defs.update(loaded)
                    return defs
        except (OSError, json.JSONDecodeError) as e:
            print(f"[WARN] Failed to read fallback vanilla definitions: {e}", file=sys.stderr)

    defs.update(ENGINE_CUSTOM_OVERWRITES)
    return defs


def load_allowlists() -> dict[str, dict[str, dict]]:
    """Load all scope-specific modifier allowlists."""
    allowlists: dict[str, dict[str, dict]] = {}
    for scope, path in ALLOWLIST_FILES.items():
        if not path.is_file():
            allowlists[scope] = {}
            continue
        try:
            with open(path, "r", encoding="utf-8") as fp:
                data = json.load(fp)
                allowlists[scope] = data.get("modifiers", {})
        except (OSError, json.JSONDecodeError) as e:
            print(f"[ERROR] Failed to read allowlist at {path}: {e}", file=sys.stderr)
            allowlists[scope] = {}
    return allowlists


def save_allowlist(scope: str, modifiers: dict[str, dict]) -> None:
    """Save sorted modifiers to the scope-specific allowlist."""
    path = ALLOWLIST_FILES[scope]
    data = {
        "version": "1.21",
        "scope": scope,
        "description": ALLOWLIST_DESCRIPTIONS[scope],
        "modifiers": dict(sorted(modifiers.items())),
    }
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(data, fp, indent=2)
        fp.write("\n")


def load_vanilla_119_definitions() -> dict[str, str]:
    """Load committed CK3 1.19.0.6 modifier definitions for compat_119 validation."""
    if not VANILLA_119_DEFS_FILE.is_file():
        return {}
    try:
        with open(VANILLA_119_DEFS_FILE, "r", encoding="utf-8") as fp:
            loaded = json.load(fp)
            if isinstance(loaded, dict):
                loaded.update(ENGINE_CUSTOM_OVERWRITES)
                return loaded
    except (OSError, json.JSONDecodeError) as e:
        print(f"[WARN] Failed to read 1.19 vanilla definitions: {e}", file=sys.stderr)
    return {}


def check_allowlist_integrity(
    vanilla_defs: dict[str, str],
    allowlists: dict[str, dict[str, dict]],
    vanilla_119_defs: dict[str, str] | None = None,
) -> list[str]:
    """Ensure every modifier in all allowlists is valid in 1.21 and has valid compat_119 metadata."""
    errors = []
    defs119 = vanilla_119_defs or {}
    for scope, allowlist in allowlists.items():
        for mod_key, entry in allowlist.items():
            if mod_key not in vanilla_defs:
                errors.append(
                    f"[{scope}] Modifier '{mod_key}' in allowlist is not a valid vanilla 1.21 modifier definition."
                )
            if not defs119:
                continue
            in_119 = mod_key in defs119 or mod_key in BUILTIN_119_MODIFIERS
            has_compat = "compat_119" in entry
            if not in_119:
                if not has_compat:
                    errors.append(
                        f"[{scope}] Modifier '{mod_key}' does not exist in CK3 1.19; "
                        f"add '\"compat_119\": \"<1.19_name>\"' or '\"compat_119\": null' to {ALLOWLIST_FILES[scope].name}."
                    )
                else:
                    target = entry["compat_119"]
                    if target is not None:
                        if not isinstance(target, str) or not target:
                            errors.append(
                                f"[{scope}] Modifier '{mod_key}' has invalid compat_119 value {target!r} (expected string or null)."
                            )
                        elif target not in defs119 and target not in BUILTIN_119_MODIFIERS:
                            errors.append(
                                f"[{scope}] Modifier '{mod_key}' maps compat_119 -> '{target}', which does not exist in CK3 1.19 definitions."
                            )
            elif has_compat:
                errors.append(
                    f"[{scope}] Modifier '{mod_key}' already exists in CK3 1.19; remove redundant 'compat_119' field."
                )
    return errors


def get_static_modifier_scopes(repo_root: Path) -> dict[str, str]:
    """Detect static modifiers in common/modifiers/ that are applied as county/province modifiers."""
    scopes: dict[str, str] = {}
    pattern = re.compile(
        r"\b(add_county_modifier|add_province_modifier)\s*=\s*(?:\{\s*modifier\s*=\s*)?([a-zA-Z0-9_]+)"
    )
    for d in ("common", "events"):
        target_dir = repo_root / d
        if not target_dir.is_dir():
            continue
        for p in target_dir.rglob("*.txt"):
            if "common/modifiers" in p.as_posix():
                continue
            try:
                text = p.read_text(encoding="utf-8-sig", errors="ignore")
            except OSError:
                continue
            for m in pattern.finditer(text):
                scopes[m.group(2)] = "county"
    return scopes


def parse_file_modifiers(
    file_path: Path, static_mod_scopes: dict[str, str] | None = None
) -> list[tuple[int, str, str, str, str]]:
    """
    Parse a CK3 script file and return list of (line_num, key, value, scope_stack, target_scope)
    for items located inside modifier contexts.
    """
    try:
        with open(file_path, "r", encoding="utf-8-sig", errors="ignore") as fp:
            lines = fp.readlines()
    except OSError:
        return []

    tokens: list[tuple[str, int]] = []
    token_pattern = re.compile(r'#[^\n]*|(\"[^\"]*\")|([a-zA-Z0-9_@\.:\-]+)|([{}=])')
    for line_idx, line in enumerate(lines, 1):
        for m in token_pattern.finditer(line):
            s = m.group(0)
            if s.startswith("#"):
                continue
            tokens.append((s, line_idx))

    events: list[tuple[str, list[str], str, str, int]] = []
    stack: list[str] = []
    i = 0
    while i < len(tokens):
        tok, line_num = tokens[i]
        if i + 1 < len(tokens) and tokens[i + 1][0] == "=":
            key = tok
            if i + 2 < len(tokens) and tokens[i + 2][0] == "{":
                stack.append(key)
                events.append(("push", list(stack), "", "", line_num))
                i += 3
                continue
            elif i + 2 < len(tokens):
                val = tokens[i + 2][0]
                events.append(("kv", list(stack), key, val, line_num))
                i += 3
                continue
        if tok == "}":
            if stack:
                stack.pop()
            events.append(("pop", list(stack), "", "", line_num))
            i += 1
            continue
        i += 1

    rel_path_str = str(file_path)
    is_modifier_file = "common/modifiers" in rel_path_str
    is_trait_file = "common/traits" in rel_path_str

    static_scopes = static_mod_scopes or {}
    extracted = []
    for ev_type, st, key, val, line_num in events:
        if ev_type != "kv":
            continue

        in_modifier_context = False
        target_scope = "character"
        if is_modifier_file and len(st) >= 1:
            if key in MODIFIER_FILE_METADATA:
                continue
            in_modifier_context = True
            target_scope = static_scopes.get(st[0], "character")
        elif any(s in MODIFIER_BLOCK_NAMES for s in st):
            in_modifier_context = True
            for s in reversed(st):
                if s in MODIFIER_BLOCK_SCOPES:
                    target_scope = MODIFIER_BLOCK_SCOPES[s]
                    break
        elif is_trait_file and any(s.isdigit() for s in st):
            in_modifier_context = True
        elif is_trait_file and len(st) == 1 and st[0].startswith("lifestyle_"):
            if key in TRAIT_METADATA:
                continue
            in_modifier_context = True

        if in_modifier_context:
            extracted.append((line_num, key, val, "/".join(st), target_scope))

    return extracted


def get_staged_game_files(repo_root: Path) -> list[Path]:
    """Retrieve staged game text files in common/ and events/."""
    try:
        res = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
        files = []
        for line in res.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            p = repo_root / line
            if p.is_file() and p.suffix.lower() == ".txt":
                parts = p.relative_to(repo_root).parts
                if len(parts) > 1 and parts[0] in {"common", "events"}:
                    files.append(p)
        return files
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Failed to query git staged files: {e}", file=sys.stderr)
        return []


def get_all_game_txt_files(repo_root: Path) -> list[Path]:
    """Retrieve all .txt files in common/ and events/."""
    files = []
    for d in ("common", "events"):
        target_dir = repo_root / d
        if target_dir.is_dir():
            for p in sorted(target_dir.rglob("*.txt")):
                if p.is_file():
                    files.append(p)
    return files


def handle_add_modifier(
    mod_name: str,
    scope: str | None,
    vanilla_defs: dict[str, str],
    allowlists: dict[str, dict[str, dict]],
    vanilla_119_defs: dict[str, str] | None = None,
    compat_119_arg: str | None = None,
) -> int:
    """Validate existence in vanilla and add to the target scope allowlist."""
    mod_name = mod_name.strip()
    if not mod_name:
        print("[ERROR] No modifier name provided to --add.", file=sys.stderr)
        return 1

    if not scope or scope not in ALLOWLIST_FILES:
        print(
            "[ERROR] --scope is required with --add (choose from: character, county, domicile).",
            file=sys.stderr,
        )
        return 1

    allowlist = allowlists[scope]
    if mod_name in allowlist:
        print(
            f"Modifier '{mod_name}' is already in the '{scope}' allowlist ({allowlist[mod_name].get('vanilla_definition')})."
        )
        return 0

    if mod_name not in vanilla_defs:
        print(f"[ERROR] Modifier '{mod_name}' does not exist in vanilla CK3 1.21 definitions!", file=sys.stderr)
        close_matches = difflib.get_close_matches(mod_name, vanilla_defs.keys(), n=5, cutoff=0.6)
        if close_matches:
            print("Did you mean one of these vanilla modifiers?", file=sys.stderr)
            for match in close_matches:
                print(f"  - {match} ({vanilla_defs[match]})", file=sys.stderr)
        return 1

    src_file = vanilla_defs[mod_name]
    entry: dict[str, object] = {
        "category": "Added",
        "vanilla_definition": src_file,
    }
    defs119 = vanilla_119_defs or {}
    in_119 = (not defs119) or (mod_name in defs119) or (mod_name in BUILTIN_119_MODIFIERS)
    if not in_119:
        if compat_119_arg is None:
            print(
                f"[ERROR] Modifier '{mod_name}' does not exist in CK3 1.19. "
                f"Re-run with --compat-119 <1.19_modifier_name> or --compat-119 null.",
                file=sys.stderr,
            )
            return 1
        if compat_119_arg.lower() in {"null", "none"}:
            entry["compat_119"] = None
        else:
            if compat_119_arg not in defs119 and compat_119_arg not in BUILTIN_119_MODIFIERS:
                print(
                    f"[ERROR] --compat-119 target '{compat_119_arg}' does not exist in CK3 1.19 definitions!",
                    file=sys.stderr,
                )
                return 1
            entry["compat_119"] = compat_119_arg
    allowlist[mod_name] = entry
    save_allowlist(scope, allowlist)
    print(
        f"SUCCESS: Confirmed existence in vanilla '{src_file}' and added '{mod_name}' to {ALLOWLIST_FILES[scope].name}."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CK3 Blood Mage Modifier Allowlist & Usage Checker")
    parser.add_argument("--staged", action="store_true", help="Only inspect git staged files in common/ and events/")
    parser.add_argument("--add", metavar="MODIFIER", help="Confirm existence in vanilla 1.21 and add to allowlist")
    parser.add_argument(
        "--scope",
        choices=sorted(ALLOWLIST_FILES.keys()),
        help="Target modifier scope allowlist for --add (character, county, domicile)",
    )
    parser.add_argument(
        "--compat-119",
        metavar="TARGET",
        default=None,
        help="CK3 1.19 replacement modifier name (or 'null' to strip in 1.19) when adding a 1.20/1.21-only modifier",
    )
    parser.add_argument("--check-allowlist", action="store_true", help="Only verify that allowlist entries exist in vanilla")
    parser.add_argument("--vanilla-path", type=Path, default=DEFAULT_VANILLA_PATH, help="Path to vanilla CK3 game directory")
    parser.add_argument("files", nargs="*", type=Path, help="Specific files to check")

    args = parser.parse_args()

    vanilla_defs = load_vanilla_definitions(args.vanilla_path)
    vanilla_119_defs = load_vanilla_119_definitions()
    allowlists = load_allowlists()

    # Handle adding a new modifier
    if args.add:
        return handle_add_modifier(
            args.add,
            args.scope,
            vanilla_defs,
            allowlists,
            vanilla_119_defs=vanilla_119_defs,
            compat_119_arg=args.compat_119,
        )

    # Validate all allowlists first
    allowlist_errors = check_allowlist_integrity(vanilla_defs, allowlists, vanilla_119_defs)
    if allowlist_errors:
        print("=" * 70, file=sys.stderr)
        print("[ERROR] Allowlist integrity check failed!", file=sys.stderr)
        print("=" * 70, file=sys.stderr)
        for err in allowlist_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    total_entries = sum(len(a) for a in allowlists.values())
    if args.check_allowlist:
        counts = ", ".join(f"{s}={len(allowlists[s])}" for s in sorted(allowlists))
        print(f"PASS: All allowlist modifiers confirmed in vanilla definitions ({counts}).")
        return 0

    # Determine files to scan
    if args.files:
        files_to_check = [f.resolve() for f in args.files if f.is_file() and f.suffix.lower() == ".txt"]
    elif args.staged:
        files_to_check = get_staged_game_files(REPO_ROOT)
    else:
        files_to_check = get_all_game_txt_files(REPO_ROOT)

    if not files_to_check:
        return 0

    static_mod_scopes = get_static_modifier_scopes(REPO_ROOT)
    violations = []
    for f in files_to_check:
        items = parse_file_modifiers(f, static_mod_scopes)
        for line_num, key, val, stack, target_scope in items:
            if key not in allowlists.get(target_scope, {}):
                violations.append((f, line_num, key, val, stack, target_scope))

    if violations:
        print("=" * 70, file=sys.stderr)
        print(f"[FAIL] Found {len(violations)} unallowed modifier usage(s) in mod files!", file=sys.stderr)
        print("=" * 70, file=sys.stderr)
        for f, line_num, key, val, stack, target_scope in violations:
            rel = f.relative_to(REPO_ROOT) if f.is_relative_to(REPO_ROOT) else f
            print(
                f"  {rel}:{line_num} -> '{key} = {val}' (inside {stack}, scope: {target_scope})",
                file=sys.stderr,
            )
            other_scopes = [s for s, a in sorted(allowlists.items()) if s != target_scope and key in a]
            if other_scopes:
                print(
                    f"      [NOTE] '{key}' is permitted in [{', '.join(other_scopes)}], not '{target_scope}'.",
                    file=sys.stderr,
                )
            if key in vanilla_defs:
                print(f"      [NOTE] '{key}' is a valid vanilla modifier ({vanilla_defs[key]}).", file=sys.stderr)
                print(
                    f"      To permit it, run: python3 scripts/check_modifiers.py --add {key} --scope {target_scope}",
                    file=sys.stderr,
                )
            else:
                close = difflib.get_close_matches(key, vanilla_defs.keys(), n=3, cutoff=0.6)
                if close:
                    print(f"      [HINT] Did you mean one of: {', '.join(close)}?", file=sys.stderr)
        return 1

    if not args.staged:
        counts = ", ".join(f"{s}={len(allowlists[s])}" for s in sorted(allowlists))
        print(
            f"PASS: All allowlists verified ({counts}); 0 unallowed modifiers in {len(files_to_check)} files (total entries: {total_entries})."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
