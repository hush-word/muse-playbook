#!/usr/bin/env python3
"""Build resources/INDEX.md from the curated resource files.

Standard library only. Scans resources/*.md (excluding INDEX.md),
counts table entries per file and per `## ` section, and writes an
index with links back to each file/section. Deterministic output so
the daily workflow only commits when something actually changed.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESOURCES = ROOT / "resources"
INDEX = RESOURCES / "INDEX.md"

HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
# A curated entry is a table row whose cells contain an http(s) link.
ENTRY_RE = re.compile(r"^\|.*https?://")


def slugify(heading: str) -> str:
    """Approximate GitHub's heading anchor slug."""
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s, flags=re.UNICODE)
    return s.replace(" ", "-")


def scan(path: Path) -> list[tuple[str, int]]:
    """Return [(section_heading, entry_count), ...] in file order."""
    sections: list[tuple[str, int]] = []
    current = "（未分节）"
    count = 0
    seen_heading = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = HEADING_RE.match(line)
        if m:
            if seen_heading or count:
                sections.append((current, count))
            current, count, seen_heading = m.group(1), 0, True
        elif ENTRY_RE.match(line):
            count += 1
    if seen_heading or count:
        sections.append((current, count))
    return [(h, c) for h, c in sections if c > 0]


def main() -> int:
    files = sorted(
        p for p in RESOURCES.glob("*.md") if p.name != "INDEX.md"
    )
    lines = [
        "# 资源索引",
        "",
        "由 `updater/scripts/build_index.py` 自动生成，请勿手改。",
        "",
    ]
    total = 0
    for f in files:
        sections = scan(f)
        file_total = sum(c for _, c in sections)
        total += file_total
        lines += [f"## [{f.name}]({f.name})（{file_total} 条）", ""]
        for heading, count in sections:
            lines.append(f"- [{heading}]({f.name}#{slugify(heading)}) — {count} 条")
        lines.append("")
    lines.insert(4, f"共 {total} 条已登记资源。")
    lines.insert(5, "")
    INDEX.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {INDEX.relative_to(ROOT)}: {total} entries in {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
