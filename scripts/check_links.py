#!/usr/bin/env python3
"""Find dead source links in the README and the data files.

    python scripts/check_links.py

Only a 404 or 410 answer counts as dead, and fails the run. Many sites block
automated checks, so other errors are listed as "could not check".
"""
from __future__ import annotations

import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = "Mozilla/5.0 (compatible; source link checker for an open research project)"


def links(text: str) -> set[str]:
    found = re.findall(r"https?://[^\s\"'<>|,;`\\{}]+", text.replace("](", " "))
    out = set()
    for url in found:
        while url.endswith((".", ":", "*")) or (
                url.endswith(")") and url.count(")") > url.count("(")) or (
                url.endswith("]") and url.count("]") > url.count("[")):
            url = url[:-1]
        out.add(url.split("#")[0])
    return out


def verdict(code: int | None) -> str:
    if code in (404, 410):
        return "dead"
    return "ok" if code and code < 400 else "could not check"


def status(url: str) -> int | None:
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except Exception:
        return None


def main() -> int:
    where: dict[str, set[str]] = {}
    for path in [ROOT / "README.md", *sorted((ROOT / "data").rglob("*.csv"))]:
        for url in links(path.read_text(encoding="utf-8", errors="replace")):
            where.setdefault(url, set()).add(str(path.relative_to(ROOT)))
    urls = sorted(where)
    with ThreadPoolExecutor(8) as pool:
        codes = dict(zip(urls, pool.map(status, urls)))
    groups: dict[str, list[str]] = {"ok": [], "could not check": [], "dead": []}
    for url in urls:
        groups[verdict(codes[url])].append(url)
    for name in ("could not check", "dead"):
        for url in groups[name]:
            print(f"{name.upper()} ({codes[url] or 'no answer'}): {url}  [{', '.join(sorted(where[url]))}]")
    print(", ".join(f"{len(v)} {k}" for k, v in groups.items()))
    return 1 if groups["dead"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
