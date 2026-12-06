#!/usr/bin/env python3
"""Build sibling CK3 1.19 and 1.21 release mod folders and .mod descriptors.

Generates both editions side-by-side next to the git repo in the CK3 mod dir:
  - ck3_blood_mage_119/ + ck3_blood_mage_119.mod  ("[1.19] Blood Mages [Nicelander]", remote_file_id=3470491478)
  - ck3_blood_mage_121/ + ck3_blood_mage_121.mod  ("[1.21] Blood Mages [Nicelander]", placeholder remote_file_id)

Usage:
  python3 scripts/build_editions.py
  python3 scripts/build_editions.py --only 119
  python3 scripts/build_editions.py --only 121
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil
import sys

# Ensure scripts/ is importable for sync_description.
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from sync_description import markdown_to_steam_bbcode

# =============================================================================
# Workshop configuration (update WORKSHOP_ID_121 once the 1.21 item is created)
# =============================================================================
WORKSHOP_ID_119 = "3470491478"
WORKSHOP_ID_121 = ""  # Placeholder: set to the new Steam Workshop ID once created.

WORKSHOP_URL_BASE = "https://steamcommunity.com/sharedfiles/filedetails/?id="
URL_119 = f"{WORKSHOP_URL_BASE}{WORKSHOP_ID_119}"
URL_121 = f"{WORKSHOP_URL_BASE}{WORKSHOP_ID_121}" if WORKSHOP_ID_121 else f"{WORKSHOP_URL_BASE}PLACEHOLDER_121_ID"

FOLDER_119 = "ck3_blood_mage_119"
FOLDER_121 = "ck3_blood_mage_121"

NAME_119 = "[1.19] Blood Mages [Nicelander]"
NAME_121 = "[1.21] Blood Mages [Nicelander]"

BASE_TAGS = [
    "Alternate History",
    "Character Interactions",
    "Character Focuses",
    "Decisions",
    "Gameplay",
    "Events",
    "Schemes",
]

TAGS_119 = BASE_TAGS + ["1.19 'Scribe'"]
TAGS_121 = BASE_TAGS + ["Religion", "1.21 'Florin'"]

RUNTIME_DIRS = ["common", "events", "gfx", "gui", "history", "localization"]
RUNTIME_ROOT_FILES = ["thumbnail.png", "LICENSE"]

# Files and directories removed entirely from the 1.19 edition.
STRIP_PATHS_119 = [
    "common/districts",
    "common/buildings/bm_duchy_buildings.txt",
    "common/buildings/bm_duchy_district_buildings.txt",
    "common/religion",
    "common/decisions/religion",
    "common/scripted_effects/bm_reformation_repair_effects.txt",
    "common/scripted_triggers/bm_reformation_repair_triggers.txt",
    "events/bm_faith_conversion_events.txt",
    "events/bm_reformation_repair_events.txt",
    "common/culture",
    "history/cultures/bm_icelandic.txt",
    "common/on_action/bm_icelandic_culture.txt",
    "gui/shared/bm_texticons_religion.gui",
]

# Files containing 1.20's `lifestyle_scholar` trait (renamed from `scholar`).
LIFESTYLE_SCHOLAR_FILES = [
    "common/decisions/become_mage/bm_become_blood_mage_decision.txt",
    "common/script_values/bm_manifest_traits_values.txt",
    "common/scripted_character_templates/bm_character_templates.txt",
    "events/bm_trait_drain_events.txt",
]


def read_text_preserve_bom(path: Path) -> tuple[str, bool]:
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")
    return text, has_bom


def write_text_preserve_bom(path: Path, text: str, has_bom: bool) -> None:
    if not text.endswith("\n"):
        text += "\n"
    data = (b"\xef\xbb\xbf" if has_bom else b"") + text.encode("utf-8")
    path.write_bytes(data)


def copy_runtime_tree(repo_root: Path, dest_dir: Path) -> None:
    """Recreate dest_dir with a clean copy of runtime mod files."""
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    def ignore_dev(_src: str, names: list[str]) -> set[str]:
        return {n for n in names if n in {".DS_Store", "AGENTS.md"} or n.endswith(".pyc")}

    for rel_dir in RUNTIME_DIRS:
        src = repo_root / rel_dir
        if src.is_dir():
            shutil.copytree(src, dest_dir / rel_dir, ignore=ignore_dev)

    for rel_file in RUNTIME_ROOT_FILES:
        src = repo_root / rel_file
        if src.is_file():
            shutil.copy2(src, dest_dir / rel_file)


def remove_lines_matching(path: Path, pattern: str, expected_min: int = 1) -> int:
    text, has_bom = read_text_preserve_bom(path)
    rx = re.compile(pattern)
    lines = text.splitlines(keepends=True)
    kept = []
    removed = 0
    for line in lines:
        if rx.search(line):
            removed += 1
        else:
            kept.append(line)
    if removed < expected_min:
        raise RuntimeError(
            f"Expected at least {expected_min} match(es) for {pattern!r} in {path}, found {removed}"
        )
    write_text_preserve_bom(path, "".join(kept), has_bom)
    return removed


def replace_regex(path: Path, pattern: str, repl: str, expected_min: int = 1) -> int:
    text, has_bom = read_text_preserve_bom(path)
    new_text, count = re.subn(pattern, repl, text)
    if count < expected_min:
        raise RuntimeError(
            f"Expected at least {expected_min} replacement(s) for {pattern!r} in {path}, found {count}"
        )
    write_text_preserve_bom(path, new_text, has_bom)
    return count


def remove_named_top_level_blocks(path: Path, block_names: set[str]) -> int:
    """Remove top-level `name = { ... }` blocks by balanced brace counting."""
    text, has_bom = read_text_preserve_bom(path)
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    removed = 0
    i = 0
    header_re = re.compile(r"^\s*([a-zA-Z0-9_]+)\s*=\s*\{")
    while i < len(lines):
        m = header_re.match(lines[i])
        if m and m.group(1) in block_names:
            depth = 0
            while i < len(lines):
                code = lines[i].split("#", 1)[0]
                depth += code.count("{") - code.count("}")
                i += 1
                if depth <= 0:
                    break
            # Eat a single trailing blank line after a removed block.
            if i < len(lines) and lines[i].strip() == "":
                i += 1
            removed += 1
            continue
        out.append(lines[i])
        i += 1
    if removed != len(block_names):
        raise RuntimeError(
            f"Expected to remove {len(block_names)} blocks ({sorted(block_names)}) in {path}, removed {removed}"
        )
    write_text_preserve_bom(path, "".join(out), has_bom)
    return removed


def transform_119(dest_dir: Path) -> None:
    """Apply all deterministic CK3 1.19 compatibility transforms."""
    # 1. Remove 1.20/1.21-only subsystems.
    for rel in STRIP_PATHS_119:
        target = dest_dir / rel
        if target.is_dir():
            shutil.rmtree(target)
        elif target.is_file():
            target.unlink()

    # Prune now-empty parent dirs (e.g. history/cultures, common/buildings if empty).
    for maybe_empty in ["history/cultures", "history", "common/buildings"]:
        p = dest_dir / maybe_empty
        if p.is_dir() and not any(p.iterdir()):
            p.rmdir()

    # 2. Core trait: strip 1.20-only personal_tenet_slot_add (keep character_max_piety_level_add).
    remove_lines_matching(
        dest_dir / "common/traits/bm_blood_mage_trait.txt",
        r"^\s*personal_tenet_slot_add\s*=",
        expected_min=6,
    )

    # 3. Lifeforce modifiers: strip 1.21 district modifiers, swap prosperity -> development.
    lifeforce_path = dest_dir / "common/modifiers/bm_lifeforce.txt"
    remove_lines_matching(
        lifeforce_path,
        r"^\s*district_build_(?:gold_cost|speed)\s*=",
        expected_min=2,
    )
    replace_regex(
        lifeforce_path,
        r"\bprosperity_growth_factor\b",
        "development_growth_factor",
        expected_min=1,
    )

    # 4. Covenant modifiers: strip 1.20/1.21 modifiers, swap prosperity -> development.
    covenant_path = dest_dir / "common/modifiers/bm_covenant_modifiers.txt"
    remove_lines_matching(
        covenant_path,
        r"^\s*(?:personal_tenet_slot_add|district_build_gold_cost|max_trade_routes)\s*=",
        expected_min=6,
    )
    replace_regex(
        covenant_path,
        r"\bprosperity_growth_factor\b",
        "development_growth_factor",
        expected_min=3,
    )

    # 5. General modifiers: swap 1.21 popular_opinion_add -> 1.19 county_opinion_add.
    replace_regex(
        dest_dir / "common/modifiers/bm_modifiers.txt",
        r"\bpopular_opinion_add\b",
        "county_opinion_add",
        expected_min=1,
    )

    # 6. Trait rename: 1.20 `lifestyle_scholar` -> 1.19 `scholar`.
    for rel in LIFESTYLE_SCHOLAR_FILES:
        replace_regex(dest_dir / rel, r"\blifestyle_scholar\b", "scholar", expected_min=1)

    # 7. Domicile Blood Shrine: strip 1.20/1.21 domicile types and blodtru_religion refs.
    dom_path = dest_dir / "common/domiciles/buildings/bm_domicile_buildings.txt"
    replace_regex(
        dom_path,
        r"\s*\becclesiastical_domicile\b",
        "",
        expected_min=5,
    )
    replace_regex(
        dom_path,
        r"\s*\bmerchant_company\b",
        "",
        expected_min=5,
    )
    remove_lines_matching(
        dom_path,
        r"religion:blodtru_religion",
        expected_min=10,
    )

    # 8. Religion compatibility triggers: faith-agnostic 1.19 fallback.
    rel_trig_path = dest_dir / "common/scripted_triggers/bm_religion_compatibility_triggers.txt"
    _, has_bom = read_text_preserve_bom(rel_trig_path)
    rel_trig_119 = (
        "bm_is_blood_cult_faith_trigger = {\n"
        "\talways = no\n"
        "}\n"
        "\n"
        "bm_meets_blood_mage_initiation_faith_requirement_trigger = {\n"
        "\tfaith = { has_doctrine_parameter = witchcraft_accepted }\n"
        "}\n"
    )
    write_text_preserve_bom(rel_trig_path, rel_trig_119, has_bom)

    # 9. Starting counties effect: drop Rule 1 (blood faiths), keep Rule 2 (starting mage holders).
    sc_path = dest_dir / "common/scripted_effects/bm_starting_counties_effects.txt"
    sc_text, sc_bom = read_text_preserve_bom(sc_path)
    marker = "\t# Rule 2: Blood Mage Starting County Holders"
    idx = sc_text.find(marker)
    if idx == -1:
        raise RuntimeError(f"Could not find Rule 2 marker in {sc_path}")
    sc_new = "bm_initialize_starting_counties_and_holders_effect = {\n" + sc_text[idx:]
    write_text_preserve_bom(sc_path, sc_new, sc_bom)

    # 10. Story cycle: remove religion-only decisions from visualization list.
    remove_lines_matching(
        dest_dir / "common/story_cycles/bm_blood_mage_story.txt",
        r"^\s*(?:become_blood_cultist_decision|bm_repair_blodtru_reformation_decision)\s*$",
        expected_min=2,
    )

    # 11. Debug interaction: remove convert_to_blodtru option and switch branch.
    dbg_path = dest_dir / "common/character_interactions/bm_debug_interactions.txt"
    dbg_text, dbg_bom = read_text_preserve_bom(dbg_path)
    dbg_text, c1 = re.subn(
        r"\n\tsend_option = \{\n\t\tflag = convert_to_blodtru\n\t\tlocalization = bm_debug_option_convert_to_blodtru\n\t\}\n",
        "\n",
        dbg_text,
    )
    dbg_text, c2 = re.subn(
        r"\n\t\t\t\tscope:convert_to_blodtru = \{\n\t\t\t\t\tset_character_faith = faith:blodtru_faith\n\t\t\t\t\}\n",
        "\n",
        dbg_text,
    )
    if c1 != 1 or c2 != 1:
        raise RuntimeError(f"Failed to strip convert_to_blodtru in {dbg_path} (c1={c1}, c2={c2})")
    write_text_preserve_bom(dbg_path, dbg_text, dbg_bom)

    # 12. Game rules: remove religion/Icelandic-only rules on 1.19.
    remove_named_top_level_blocks(
        dest_dir / "common/game_rules/bm_game_rules.txt",
        {
            "bm_initiation_faith_requirement",
            "blodtru_religion",
            "bm_starting_counties_faith",
            "bm_icelandic_culture",
        },
    )


def build_readme_for_edition(repo_readme: str, edition: str) -> str:
    """Keep README identical except the top version banner and tested-on line."""
    lines = repo_readme.replace("\r\n", "\n").split("\n")
    if edition == "119":
        banner = (
            f"This is the **CK3 1.19** edition (for CK3 1.19 and major overhauls like AGOT, LotR, EK2). "
            f"[Click here for the CK3 1.21 edition]({URL_121})."
        )
        tested = "Tested on **CK3 1.19**."
    elif edition == "121":
        banner = (
            f"This is the **CK3 1.21** edition (includes Blood Faiths, Blood Temple Districts, and Icelandic Culture). "
            f"[Click here for the CK3 1.19 edition]({URL_119})."
        )
        tested = "Tested on **CK3 1.21**."
    else:
        raise ValueError(f"Unknown edition: {edition}")

    lines[0] = banner
    text = "\n".join(lines)
    text = re.sub(r"Tested on \*\*CK3 [^*]+\*\*\.", tested, text)
    if not text.endswith("\n"):
        text += "\n"
    return text


def format_descriptor(
    *,
    name: str,
    version: str,
    tags: list[str],
    remote_file_id: str,
    path: str | None = None,
) -> str:
    lines = [f'version="{version}"', "tags={"]
    for tag in tags:
        lines.append(f'\t"{tag}"')
    lines.append("}")
    lines.append(f'name="{name}"')
    lines.append(f'supported_version="{version}"')
    if path is not None:
        lines.append(f'path="{path}"')
    if remote_file_id:
        lines.append(f'remote_file_id="{remote_file_id}"')
    return "\n".join(lines) + "\n"


def write_edition(
    repo_root: Path,
    mod_parent: Path,
    *,
    edition: str,
    folder_name: str,
    mod_name: str,
    version: str,
    tags: list[str],
    remote_file_id: str,
) -> Path:
    dest_dir = mod_parent / folder_name
    copy_runtime_tree(repo_root, dest_dir)

    if edition == "119":
        transform_119(dest_dir)

    repo_readme = (repo_root / "README.md").read_text(encoding="utf-8")
    edition_readme = build_readme_for_edition(repo_readme, edition)
    with (dest_dir / "README.md").open("w", encoding="utf-8", newline="\n") as f:
        f.write(edition_readme)
    with (dest_dir / "description.txt").open("w", encoding="utf-8", newline="\n") as f:
        f.write(markdown_to_steam_bbcode(edition_readme))

    inner_desc = format_descriptor(
        name=mod_name,
        version=version,
        tags=tags,
        remote_file_id=remote_file_id,
    )
    with (dest_dir / "descriptor.mod").open("w", encoding="utf-8", newline="\n") as f:
        f.write(inner_desc)

    outer_desc = format_descriptor(
        name=mod_name,
        version=version,
        tags=tags,
        remote_file_id=remote_file_id,
        path=str(dest_dir),
    )
    outer_mod_file = mod_parent / f"{folder_name}.mod"
    with outer_mod_file.open("w", encoding="utf-8", newline="\n") as f:
        f.write(outer_desc)

    print(f"Built {edition} edition:")
    print(f"  Folder: {dest_dir}")
    print(f"  Mod file: {outer_mod_file}")
    print(f"  Name: {mod_name} | Version: {version} | Remote ID: {remote_file_id or '(placeholder)'}")
    return dest_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Build CK3 1.19 and 1.21 mod editions.")
    parser.add_argument(
        "--only",
        choices=["119", "121"],
        help="Build only one edition (default: build both).",
    )
    parser.add_argument(
        "--mod-dir",
        type=Path,
        default=None,
        help="Override parent CK3 mod directory (default: parent of repo root).",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    mod_parent = args.mod_dir if args.mod_dir else repo_root.parent

    if args.only in (None, "119"):
        write_edition(
            repo_root,
            mod_parent,
            edition="119",
            folder_name=FOLDER_119,
            mod_name=NAME_119,
            version="1.19.*",
            tags=TAGS_119,
            remote_file_id=WORKSHOP_ID_119,
        )

    if args.only in (None, "121"):
        write_edition(
            repo_root,
            mod_parent,
            edition="121",
            folder_name=FOLDER_121,
            mod_name=NAME_121,
            version="1.21.*",
            tags=TAGS_121,
            remote_file_id=WORKSHOP_ID_121,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
