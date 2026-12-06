#!/usr/bin/env python3
"""Validate a generated CK3 1.19 edition folder against Steam CK3 1.19.0.6 rules."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

DEFAULT_STEAM_GAME_DIR = Path(
    "/Users/clarabotet/Library/Application Support/Steam/steamapps/common/Crusader Kings III/game"
)

FORBIDDEN_PATHS = [
    "common/districts",
    "common/buildings/bm_duchy_buildings.txt",
    "common/buildings/bm_duchy_district_buildings.txt",
    "common/religion",
    "common/decisions/religion",
    "common/culture",
    "history/cultures/bm_icelandic.txt",
    "common/on_action/bm_icelandic_culture.txt",
]

FORBIDDEN_SYMBOLS = [
    "personal_tenet_slot_add",
    "district_build_gold_cost",
    "district_build_speed",
    "prosperity_growth",
    "prosperity_growth_factor",
    "character_capital_county_monthly_prosperity_growth_add",
    "popular_opinion_add",
    "different_faith_popular_opinion_mult",
    "max_trade_routes",
    "lifestyle_scholar",
    "ecclesiastical_domicile",
    "merchant_company",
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

BUILTIN_MODIFIERS = {
    "diplomacy",
    "health",
    "monthly_lifestyle_xp_gain_add",
    "negate_health_penalty_add",
}


def strip_comment(line: str) -> str:
    return line.split("#", 1)[0]


def check_braces_and_bom(mod_dir: Path) -> list[str]:
    errors: list[str] = []
    for root in ["common", "events", "gui", "history", "localization"]:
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
                        errors.append(
                            f"Negative brace depth at {p.relative_to(mod_dir)}:{lineno}"
                        )
                        break
                if depth != 0:
                    errors.append(
                        f"Unbalanced braces (depth={depth}) in {p.relative_to(mod_dir)}"
                    )
    return errors


def check_forbidden(mod_dir: Path) -> list[str]:
    errors: list[str] = []
    for rel in FORBIDDEN_PATHS:
        if (mod_dir / rel).exists():
            errors.append(f"Forbidden 1.20/1.21 path present: {rel}")

    sym_re = re.compile(r"(?<![a-zA-Z0-9_:])(" + "|".join(re.escape(s) for s in FORBIDDEN_SYMBOLS) + r")(?![a-zA-Z0-9_])")
    for root in ["common", "events", "gui", "history"]:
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


def check_against_steam_119(mod_dir: Path, repo_root: Path, steam_game_dir: Path) -> list[str]:
    errors: list[str] = []
    mod_defs_dir = steam_game_dir / "common/modifier_definition_formats"
    if not mod_defs_dir.is_dir():
        print(f"NOTE: Steam 1.19 dir not found at {steam_game_dir}; skipping live Steam modifier check.")
        return errors

    defs119: set[str] = set()
    for f in mod_defs_dir.rglob("*.txt"):
        txt = f.read_text(encoding="utf-8-sig", errors="ignore")
        defs119.update(re.findall(r"^\s*([a-zA-Z0-9_]+)\s*=\s*\{", txt, re.M))

    allow: set[str] = set()
    for scope in ["character", "county", "domicile"]:
        allow_file = repo_root / f"scripts/modifiers_{scope}_allowlist.json"
        if allow_file.is_file():
            data = json.loads(allow_file.read_text(encoding="utf-8"))
            allow.update(data["modifiers"].keys())

    # Check every allowlisted modifier used in the 1.19 build exists in Steam 1.19.
    for root in ["common", "events", "history"]:
        root_dir = mod_dir / root
        if not root_dir.is_dir():
            continue
        for p in sorted(root_dir.rglob("*.txt")):
            txt = p.read_text(encoding="utf-8-sig", errors="ignore")
            code = "\n".join(strip_comment(l) for l in txt.splitlines())
            for m in allow:
                if m in defs119 or m in BUILTIN_MODIFIERS:
                    continue
                if re.search(rf"\b{re.escape(m)}\b", code):
                    errors.append(
                        f"Modifier '{m}' (not in Steam 1.19) used in {p.relative_to(mod_dir)}"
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
    parser.add_argument(
        "--steam-game-dir",
        type=Path,
        default=DEFAULT_STEAM_GAME_DIR,
        help="Path to Steam CK3 1.19 game/ folder.",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    mod_dir = args.target if args.target else (repo_root.parent / "ck3_blood_mage_119")

    if not mod_dir.is_dir():
        print(f"ERROR: Target 1.19 mod directory not found: {mod_dir}", file=sys.stderr)
        return 1

    errors: list[str] = []
    errors.extend(check_forbidden(mod_dir))
    errors.extend(check_braces_and_bom(mod_dir))
    errors.extend(check_against_steam_119(mod_dir, repo_root, args.steam_game_dir))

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
