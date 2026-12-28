#!/usr/bin/env python3
"""Check reachability of http(s) links in Markdown files.

Standard library only. Scans resources/ and docs/ (plus README.md),
extracts Markdown and bare URLs, probes each with HEAD (falling back to
GET), and writes updater/link-report.md. Exit code is 0 even when some
links fail: the report is the product, CI should not go red on a dead
third-party link.
"""

import re
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCAN_DIRS = [ROOT / "resources", ROOT / "docs"]
SCAN_FILES = [ROOT / "README.md"]
REPORT = ROOT / "updater" / "link-report.md"
TIMEOUT = 15
URL_RE = re.compile(r"https?://[^\s\)\]<>\"'，。；、）】]+")
TRAILING = ".,;:!?，。；：！？"


def collect_urls() -> dict[str, list[str]]:
    """Map url -> list of files (repo-relative) that reference it."""
    found: dict[str, list[str]] = {}
    files: list[Path] = list(SCAN_FILES)
    for d in SCAN_DIRS:
        if d.is_dir():
            files.extend(sorted(d.rglob("*.md")))
    for f in files:
        if not f.is_file() or f.name == "INDEX.md":
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        for raw in URL_RE.findall(text):
            url = raw.rstrip(TRAILING)
            # Skip badge/shield images and localhost placeholders.
            if "img.shields.io" in url or "localhost" in url:
                continue
            found.setdefault(url, []).append(str(f.relative_to(ROOT)))
    return found


def probe(url: str) -> tuple[str, str]:
    """Return (status_label, detail)."""
    ctx = ssl.create_default_context()
    headers = {"User-Agent": "muse-playbook-link-check/1.0"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as resp:
                code = resp.status
                final = resp.geturl()
                if final != url:
                    return "redirect", f"{code} -> {final}"
                return "ok", str(code)
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue  # some servers refuse HEAD; retry with GET
            return "http-error", str(e.code)
        except Exception as e:  # DNS, TLS, timeout, reset...
            if method == "HEAD":
                continue
            return "unreachable", f"{type(e).__name__}: {e}"
    return "unreachable", "no response"


def main() -> int:
    urls = collect_urls()
    print(f"checking {len(urls)} unique links...")
    results: dict[str, tuple[str, str]] = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for url, outcome in zip(urls, pool.map(probe, urls)):
            results[url] = outcome

    counts: dict[str, int] = {}
    for label, _ in results.values():
        counts[label] = counts.get(label, 0) + 1

    lines = [
        "# 链接检查报告",
        "",
        f"生成日期：{date.today().isoformat()} · 共 {len(urls)} 条唯一链接 · "
        + " · ".join(f"{k} {v}" for k, v in sorted(counts.items())),
        "",
        "说明：社交平台链接常对自动化请求返回 403/登录墙，`http-error 403` "
        "不等于帖子已删除，需人工打开确认；`unreachable` 与 404/410 才优先处理。",
        "",
    ]
    for label in ("unreachable", "http-error", "redirect", "ok"):
        group = [(u, d) for u, (l, d) in sorted(results.items()) if l == label]
        if not group:
            continue
        lines += [f"## {label}（{len(group)}）", ""]
        for url, detail in group:
            refs = ", ".join(sorted(set(urls[url])))
            lines.append(f"- {url} — {detail}（见 {refs}）")
        lines.append("")

    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {REPORT.relative_to(ROOT)}: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
