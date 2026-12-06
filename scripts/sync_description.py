#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Generate Steam Workshop BBCode description.txt from README.md (1:1 Markdown -> BBCode)."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
UL_ITEM_RE = re.compile(r"^[-*]\s+(.*)$")
OL_ITEM_RE = re.compile(r"^\d+\.\s+(.*)$")
HR_RE = re.compile(r"^(?:---+|\*\*\*+|___+)\s*$")

CODE_RE = re.compile(r"`([^`]+)`")
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
ITALIC_RE = re.compile(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)")
STRIKE_RE = re.compile(r"~~(.+?)~~")


def convert_inline(text: str) -> str:
    """Convert inline Markdown syntax to Steam BBCode while protecting code and link targets."""
    placeholders: list[str] = []

    def stash(bbcode: str) -> str:
        idx = len(placeholders)
        placeholders.append(bbcode)
        return f"\x00PH{idx}\x00"

    # Protect inline code first so formatting inside code spans is untouched.
    text = CODE_RE.sub(lambda m: stash(f"[code]{m.group(1)}[/code]"), text)

    # Convert links and protect URLs so bold/italic passes never mutate URLs.
    def replace_link(m: re.Match[str]) -> str:
        label = convert_inline_emphasis(m.group(1).strip())
        url = m.group(2).strip()
        return stash(f"[url={url}]{label}[/url]")

    text = LINK_RE.sub(replace_link, text)
    text = convert_inline_emphasis(text)

    for idx, value in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", value)
    return text


def convert_inline_emphasis(text: str) -> str:
    """Convert bold, italic, and strikethrough Markdown spans to Steam BBCode."""
    text = BOLD_RE.sub(r"[b]\1[/b]", text)
    text = ITALIC_RE.sub(r"[i]\1[/i]", text)
    text = STRIKE_RE.sub(r"[strike]\1[/strike]", text)
    return text


def markdown_to_steam_bbcode(markdown: str) -> str:
    """Convert Markdown text 1:1 to Steam Workshop BBCode."""
    lines = markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    list_mode: str | None = None  # "ul" or "ol"

    def close_list() -> None:
        nonlocal list_mode
        if list_mode == "ul":
            out.append("[/list]")
        elif list_mode == "ol":
            out.append("[/olist]")
        list_mode = None

    for raw_line in lines:
        line = raw_line.rstrip()

        ul_match = UL_ITEM_RE.match(line)
        if ul_match:
            if list_mode != "ul":
                close_list()
                out.append("[list]")
                list_mode = "ul"
            out.append(f"    [*] {convert_inline(ul_match.group(1))}")
            continue

        ol_match = OL_ITEM_RE.match(line)
        if ol_match:
            if list_mode != "ol":
                close_list()
                out.append("[olist]")
                list_mode = "ol"
            out.append(f"    [*] {convert_inline(ol_match.group(1))}")
            continue

        close_list()

        if not line:
            out.append("")
            continue

        if HR_RE.match(line):
            out.append("[hr][/hr]")
            continue

        heading_match = HEADING_RE.match(line)
        if heading_match:
            level = len(heading_match.group(1))
            content = convert_inline(heading_match.group(2))
            if level <= 3:
                out.append(f"[h{level}]{content}[/h{level}]")
            else:
                out.append(f"[b]{content}[/b]")
            continue

        out.append(convert_inline(line))

    close_list()

    # Normalize trailing blank lines to a single trailing newline.
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Steam Workshop description.txt from README.md."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify description.txt is in sync with README.md without modifying files.",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    readme_path = repo_root / "README.md"
    desc_path = repo_root / "description.txt"

    if not readme_path.is_file():
        print(f"ERROR: Source file not found: {readme_path}", file=sys.stderr)
        return 1

    expected = markdown_to_steam_bbcode(readme_path.read_text(encoding="utf-8"))

    if args.check:
        if not desc_path.is_file():
            print(
                "ERROR: description.txt is missing. Run 'python3 scripts/sync_description.py' to generate it.",
                file=sys.stderr,
            )
            return 1
        actual = desc_path.read_text(encoding="utf-8")
        if actual != expected:
            print(
                "ERROR: description.txt is out of sync with README.md. "
                "Run 'python3 scripts/sync_description.py' to regenerate it.",
                file=sys.stderr,
            )
            return 1
        print("OK: description.txt is in sync with README.md.")
        return 0

    if desc_path.is_file() and desc_path.read_text(encoding="utf-8") == expected:
        return 0

    with desc_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(expected)
    print(f"Updated {desc_path.relative_to(repo_root)} from {readme_path.relative_to(repo_root)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
