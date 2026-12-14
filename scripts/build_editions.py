#!/usr/bin/env python3
"""Build sibling CK3 1.19/1.20 (Overhaul) and 1.21 (Vanilla+) release mod folders and .mod descriptors.

Generates both editions side-by-side next to the git repo in the CK3 mod dir:
  - ck3_blood_mage_119/ + ck3_blood_mage_119.mod  ("[1.19/1.20] Blood Mages [Nicelander]", supported_version="1.20.*", remote_file_id=3470491478)
  - ck3_blood_mage_121/ + ck3_blood_mage_121.mod  ("[1.21] Blood Mages [Nicelander]", supported_version="1.21.*", placeholder remote_file_id)

All 1.19 modifier renames/removals are driven declaratively from the `compat_119`
field in scripts/modifiers_{character,county,domicile}_allowlist.json, and non-modifier
symbol mappings / stripped paths / file overrides from scripts/compat_119_symbols.json.

Usage:
  python3 scripts/build_editions.py
  python3 scripts/build_editions.py --only 119
  python3 scripts/build_editions.py --only 121
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import sys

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

NAME_119 = "[1.19/1.20] Blood Mages [Nicelander]"
NAME_121 = "[1.21] Blood Mages [Nicelander]"

BASE_TAGS = [
    "Alternative History",
    "Character Interactions",
    "Character Focuses",
    "Decisions",
    "Gameplay",
    "Events",
    "Schemes",
]

TAGS_119 = BASE_TAGS + ["1.19 'Scribe'", "1.20"]
TAGS_121 = BASE_TAGS + ["Religion", "1.21 'Florin'"]

RUNTIME_DIRS = ["common", "events", "gfx", "gui", "history", "localization"]
RUNTIME_ROOT_FILES = ["thumbnail.png", "LICENSE"]

ALLOWLIST_NAMES = [
    "scripts/modifiers_character_allowlist.json",
    "scripts/modifiers_county_allowlist.json",
    "scripts/modifiers_domicile_allowlist.json",
]
SYMBOLS_CONFIG_REL = "scripts/compat_119_symbols.json"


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


def load_compat_119_modifier_mappings(repo_root: Path) -> tuple[dict[str, str], set[str]]:
    """Load all compat_119 modifier renames and removals from the allowlist JSONs."""
    renames: dict[str, str] = {}
    strips: set[str] = set()
    for rel in ALLOWLIST_NAMES:
        data = json.loads((repo_root / rel).read_text(encoding="utf-8"))
        for mod_key, entry in data.get("modifiers", {}).items():
            if "compat_119" not in entry:
                continue
            target = entry["compat_119"]
            if target is None:
                strips.add(mod_key)
            elif isinstance(target, str) and target:
                renames[mod_key] = target
            else:
                raise RuntimeError(f"Invalid compat_119 value for {mod_key} in {rel}: {target!r}")
    return renames, strips


def load_compat_119_symbols(repo_root: Path) -> dict:
    return json.loads((repo_root / SYMBOLS_CONFIG_REL).read_text(encoding="utf-8"))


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


def apply_declarative_mappings(
    dest_dir: Path,
    modifier_renames: dict[str, str],
    modifier_strips: set[str],
    trait_renames: dict[str, str],
    innovation_renames: dict[str, str],
    culture_param_mappings: dict[str, str | None],
    domicile_mappings: dict[str, str | None],
) -> tuple[int, int]:
    """Scan all .txt files in dest_dir and apply declarative 1.19 renames/removals."""
    all_strips = set(modifier_strips)
    all_token_renames = {**modifier_renames, **trait_renames, **innovation_renames}
    for k, v in culture_param_mappings.items():
        if v is None:
            all_strips.add(k)
        else:
            all_token_renames[k] = v

    strip_line_re = (
        re.compile(r"^\s*(?:" + "|".join(re.escape(m) for m in sorted(all_strips)) + r")\s*=")
        if all_strips
        else None
    )

    token_re = (
        re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(all_token_renames, key=len, reverse=True)) + r")\b")
        if all_token_renames
        else None
    )

    total_stripped = 0
    total_renamed = 0

    for root in ("common", "events", "history"):
        root_dir = dest_dir / root
        if not root_dir.is_dir():
            continue
        for p in sorted(root_dir.rglob("*.txt")):
            text, has_bom = read_text_preserve_bom(p)
            lines = text.splitlines(keepends=True)
            out_lines: list[str] = []
            changed = False

            for line in lines:
                # Split code and inline comment so comments are never mutated.
                if "#" in line:
                    idx = line.index("#")
                    code, comment = line[:idx], line[idx:]
                else:
                    code, comment = line, ""

                if strip_line_re and strip_line_re.search(code):
                    total_stripped += 1
                    changed = True
                    continue

                if token_re:
                    new_code, n = token_re.subn(lambda m: all_token_renames[m.group(1)], code)
                    if n:
                        code = new_code
                        total_renamed += n
                        changed = True

                out_lines.append(code + comment)

            if changed:
                write_text_preserve_bom(p, "".join(out_lines), has_bom)

    # Apply domicile type mappings across common/domiciles/.
    dom_dir = dest_dir / "common/domiciles"
    if dom_dir.is_dir() and domicile_mappings:
        for p in sorted(dom_dir.rglob("*.txt")):
            text, has_bom = read_text_preserve_bom(p)
            new_text = text
            for old_dom, new_dom in domicile_mappings.items():
                if new_dom is None:
                    new_text = re.sub(rf"\s*\b{re.escape(old_dom)}\b", "", new_text)
                else:
                    new_text = re.sub(rf"\b{re.escape(old_dom)}\b", new_dom, new_text)
            if new_text != text:
                write_text_preserve_bom(p, new_text, has_bom)

    return total_renamed, total_stripped


def apply_overrides(repo_root: Path, dest_dir: Path, override_dir_rel: str | None) -> int:
    """Copy version-specific override files (e.g. pre-1.21 duchy buildings) into dest_dir."""
    if not override_dir_rel:
        return 0
    override_root = repo_root / override_dir_rel
    if not override_root.is_dir():
        return 0
    copied = 0
    for src in sorted(override_root.rglob("*")):
        if not src.is_file() or src.name == ".DS_Store":
            continue
        rel = src.relative_to(override_root)
        dst = dest_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied += 1
    return copied


def transform_119(repo_root: Path, dest_dir: Path) -> None:
    """Apply declarative + structural CK3 1.19 compatibility transforms."""
    modifier_renames, modifier_strips = load_compat_119_modifier_mappings(repo_root)
    symbols = load_compat_119_symbols(repo_root)

    # 1. Remove 1.20/1.21-only subsystems listed in compat_119_symbols.json.
    for rel in symbols.get("strip_paths", []):
        targets = [dest_dir / rel]
        if rel.startswith("localization/english/") and rel.endswith("_l_english.yml"):
            russian_rel = rel.replace("localization/english/", "localization/russian/", 1)
            targets.append(dest_dir / (russian_rel.removesuffix("_l_english.yml") + "_l_russian.yml"))
        for target in targets:
            if target.is_dir():
                shutil.rmtree(target)
            elif target.is_file():
                target.unlink()

    # Prune now-empty parent dirs.
    for maybe_empty in ("history/cultures", "history", "common/buildings", "localization/english/culture"):
        p = dest_dir / maybe_empty
        if p.is_dir() and not any(p.iterdir()):
            p.rmdir()

    # 2. Overlay 1.19-specific files (pre-1.21 Blood Temple duchy buildings + loc).
    copied = apply_overrides(repo_root, dest_dir, symbols.get("override_dir"))

    # 3. Declaratively rename/strip modifiers, traits, innovations, culture params, and domicile types.
    renamed, stripped = apply_declarative_mappings(
        dest_dir,
        modifier_renames=modifier_renames,
        modifier_strips=modifier_strips,
        trait_renames=symbols.get("traits", {}),
        innovation_renames=symbols.get("innovations", {}),
        culture_param_mappings=symbols.get("culture_parameters", {}),
        domicile_mappings=symbols.get("domicile_types", {}),
    )
    print(f"  1.19 transforms: {renamed} symbol rename(s), {stripped} modifier line(s) stripped, {copied} override file(s)")

    # 4. Structural religion decouplings (since custom faiths are removed in 1.19).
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

    sc_path = dest_dir / "common/scripted_effects/bm_starting_counties_effects.txt"
    sc_text, sc_bom = read_text_preserve_bom(sc_path)
    marker = "\t# Rule 2: Blood Mage Starting County Holders"
    idx = sc_text.find(marker)
    if idx == -1:
        raise RuntimeError(f"Could not find Rule 2 marker in {sc_path}")
    write_text_preserve_bom(
        sc_path,
        "bm_initialize_starting_counties_and_holders_effect = {\n" + sc_text[idx:],
        sc_bom,
    )

    remove_lines_matching(
        dest_dir / "common/story_cycles/bm_blood_mage_story.txt",
        r"^\s*(?:become_blood_cultist_decision|bm_repair_blodtru_reformation_decision)\s*$",
        expected_min=2,
    )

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
    dbg_text, c3 = re.subn(
        r"(\n\tsend_option = \{\n)",
        r"\n\tsend_options_exclusive = no\1",
        dbg_text,
        count=1,
    )
    if c1 != 1 or c2 != 1 or c3 != 1:
        raise RuntimeError(f"Failed to strip convert_to_blodtru in {dbg_path} (c1={c1}, c2={c2}, c3={c3})")
    write_text_preserve_bom(dbg_path, dbg_text, dbg_bom)

    # 5. Strip 1.20/1.21-only tokens and support both 1.19 scholar + 1.20 lifestyle_scholar.
    remove_lines_matching(
        dest_dir / "common/scripted_effects/bm_egill_effects.txt",
        r"^\s*rite\s*=",
        expected_min=1,
    )
    for rel_path, pat, repl in [
        (
            "common/decisions/become_mage/bm_become_blood_mage_decision.txt",
            r"^([ \t]*)has_trait\s*=\s*lifestyle_scholar(\r?)$",
            r"\1has_trait = lifestyle_scholar\2\n\1has_trait = scholar\2",
        ),
        (
            "common/scripted_character_templates/bm_character_templates.txt",
            r"^([ \t]*)lifestyle_scholar\s*=\s*(\{[^\r\n]*\})(\r?)$",
            r"\1lifestyle_scholar = \2\3\n\1scholar = \2\3",
        ),
        (
            "events/bm_trait_drain_events.txt",
            r"^([ \t]*)has_trait\s*=\s*lifestyle_scholar(\r?)$",
            r"\1has_trait = lifestyle_scholar\2\n\1has_trait = scholar\2",
        ),
        (
            "common/script_values/bm_manifest_traits_values.txt",
            r"limit = \{ has_trait = lifestyle_scholar \}",
            r"limit = { OR = { has_trait = lifestyle_scholar has_trait = scholar } }",
        ),
    ]:
        p = dest_dir / rel_path
        text, bom = read_text_preserve_bom(p)
        new_text, count = re.subn(pat, repl, text, flags=re.MULTILINE)
        if count != 1:
            raise RuntimeError(f"Failed to add dual scholar/lifestyle_scholar in {p} (matches={count})")
        write_text_preserve_bom(p, new_text, bom)

    remove_named_top_level_blocks(
        dest_dir / "common/game_rules/bm_game_rules.txt",
        {
            "bm_initiation_faith_requirement",
            "blodtru_religion",
            "bm_starting_counties_faith",
            "bm_icelandic_culture",
        },
    )


def remove_markdown_section(text: str, heading: str) -> str:
    """Remove a top-level `# <heading>` section (up to the next `# ` heading or EOF)."""
    pattern = re.compile(rf"(?m)^# {re.escape(heading)}\n.*?(?=^# |\Z)", flags=re.DOTALL)
    new_text, count = pattern.subn("", text, count=1)
    if count != 1:
        raise RuntimeError(f"Expected to remove Markdown section '# {heading}' from README, found {count}")
    return new_text


def build_readme_for_edition(repo_readme: str, edition: str) -> str:
    """Adapt README for the target edition (banner, tagline, compatibility list, and 1.19 stripped sections)."""
    lines = repo_readme.replace("\r\n", "\n").split("\n")
    if edition == "119":
        banner = (
            f"This is the **CK3 1.19 / 1.20** Overhaul edition, based on the CK3 1.21 version with custom religions, Icelandic culture, buildings, and 1.20/1.21-only modifiers removed (compatible with CK3 1.19 overhauls like AGOT and LotR: Realms in Exile, and CK3 1.20 overhauls like EK2). "
            f"[Click here for the CK3 1.21 Vanilla+ edition]({URL_121})."
        )
        tagline = (
            "Compatible with all mods + has built-in support for **AGOT**, **EK2**, **LOTR**, "
            "and a couple of others (suggestions welcome!)."
        )
        tested = "Tested on **CK3 1.19 / 1.20**."
    elif edition == "121":
        banner = (
            f"This is the **CK3 1.21** Vanilla+ edition. "
            f"[Click here for the CK3 1.19 / 1.20 Overhaul edition]({URL_119}) (for AGOT, LotR: Realms in Exile, and EK2)."
        )
        tagline = (
            "Compatible with most Vanilla+ mods and **[Princes of Darkness (PoD)](https://steamcommunity.com/sharedfiles/filedetails/?id=2216659254)** "
            "(suggestions welcome!)."
        )
        tested = "Tested on **CK3 1.21**."
    else:
        raise ValueError(f"Unknown edition: {edition}")

    lines[0] = banner
    if len(lines) < 3 or not lines[2].startswith("Compatible with "):
        raise RuntimeError(f"Expected compatibility tagline on line 3 of README.md, got: {lines[2] if len(lines) > 2 else '<missing>'!r}")
    lines[2] = tagline
    text = "\n".join(lines)
    text = re.sub(r"Tested on \*\*CK3 [^*]+\*\*\.", tested, text)

    if edition == "119":
        text, c_pod = re.subn(r"(?m)^- [^\n]*\*\(CK3 1\.21\)\*[^\n]*\n", "", text)
        text, c_tag = re.subn(r" \*\(CK3 1\.19 / 1\.20\)\*", "", text)
        if c_pod < 1 or c_tag < 3:
            raise RuntimeError(
                f"Failed to adapt 1.19 compatibility list in README (c_pod={c_pod}, c_tag={c_tag})"
            )
        text, c_bldg = re.subn(r"(?m)^- \*\*Buildings\*\*:[^\n]*\n", "", text)
        text = remove_markdown_section(text, "Blood Faiths")
        text = remove_markdown_section(text, "Icelander Culture")
        text, c_rules = re.subn(
            r"(Includes game rules to tune prevalence, visuals, )faiths, (starting Blood Mages)",
            r"\1\2",
            text,
        )
        text, c_init = re.subn(
            r"Join a Blood Faith \(or a witchcraft-accepting faith via game rule\)",
            "Join a witchcraft-accepting faith",
            text,
        )
        if c_bldg != 1 or c_rules != 1 or c_init != 1:
            raise RuntimeError(
                f"Failed to strip 1.19-excluded references from README (c_bldg={c_bldg}, c_rules={c_rules}, c_init={c_init})"
            )
    elif edition == "121":
        text, c_ovh = re.subn(r"(?m)^- [^\n]*\*\(CK3 1\.19 / 1\.20\)\*[^\n]*\n", "", text)
        text, c_tag = re.subn(r" \*\(CK3 1\.21\)\*", "", text)
        if c_ovh < 3 or c_tag < 1:
            raise RuntimeError(
                f"Failed to adapt 1.21 compatibility list in README (c_ovh={c_ovh}, c_tag={c_tag})"
            )
        overhaul_note = (
            f"For **AGOT**, **LotR: Realms in Exile**, and **Elder Kings 2 (EK2)**, "
            f"use the [CK3 1.19 / 1.20 Overhaul edition]({URL_119}).\n"
        )
        text, c_note = re.subn(r"(?m)(?=^# Miscellaneous\n)", overhaul_note + "\n", text, count=1)
        if c_note != 1:
            raise RuntimeError(f"Failed to insert 1.21 overhaul pointer before '# Miscellaneous' (c_note={c_note})")

    if not text.endswith("\n"):
        text += "\n"
    return text


def format_descriptor(
    *,
    name: str,
    version: str,
    supported_version: str | None = None,
    tags: list[str],
    remote_file_id: str,
    path: str | None = None,
) -> str:
    sup_ver = supported_version if supported_version is not None else version
    lines = [f'version="{version}"', "tags={"]
    for tag in tags:
        lines.append(f'\t"{tag}"')
    lines.append("}")
    lines.append(f'name="{name}"')
    lines.append(f'supported_version="{sup_ver}"')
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
    supported_version: str | None = None,
    tags: list[str],
    remote_file_id: str,
) -> Path:
    dest_dir = mod_parent / folder_name
    copy_runtime_tree(repo_root, dest_dir)

    if edition == "119":
        transform_119(repo_root, dest_dir)

    repo_readme = (repo_root / "README.md").read_text(encoding="utf-8")
    edition_readme = build_readme_for_edition(repo_readme, edition)
    with (dest_dir / "README.md").open("w", encoding="utf-8", newline="\n") as f:
        f.write(edition_readme)
    with (dest_dir / "description.txt").open("w", encoding="utf-8", newline="\n") as f:
        f.write(markdown_to_steam_bbcode(edition_readme))

    sup_ver = supported_version if supported_version is not None else version
    inner_desc = format_descriptor(
        name=mod_name,
        version=version,
        supported_version=sup_ver,
        tags=tags,
        remote_file_id=remote_file_id,
    )
    with (dest_dir / "descriptor.mod").open("w", encoding="utf-8", newline="\n") as f:
        f.write(inner_desc)

    outer_desc = format_descriptor(
        name=mod_name,
        version=version,
        supported_version=sup_ver,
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
    print(f"  Name: {mod_name} | Version: {version} (supported: {sup_ver}) | Remote ID: {remote_file_id or '(placeholder)'}")
    return dest_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Build CK3 1.19/1.20 and 1.21 mod editions.")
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
            version="1.19/1.20",
            supported_version="1.20.*",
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
            supported_version="1.21.*",
            tags=TAGS_121,
            remote_file_id=WORKSHOP_ID_121,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
