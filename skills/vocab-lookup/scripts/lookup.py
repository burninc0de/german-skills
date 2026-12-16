#!/usr/bin/env python3
"""Look a word up on dict.cc and print the entries as plain text.

Usage:
    python3 scripts/lookup.py Fahrrad
    python3 scripts/lookup.py --limit 10 bike
    python3 scripts/lookup.py --json Fahrrad

Needs Python 3 and network access. No dependencies.
"""

import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)


def fetch(term):
    url = "https://www.dict.cc/?s=" + urllib.parse.quote(term)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "replace"), url


def cell_text(cell):
    # drop the frequency counter and any other floating div
    cell = re.sub(r'<div style="float:right[^>]*>.*?</div>', " ", cell, flags=re.S)
    cell = re.sub(r"<[^>]+>", " ", cell)
    return re.sub(r"\s+", " ", html.unescape(cell)).strip()


def parse(page):
    """Return a list of (left, right) pairs from the translation table."""
    rows = re.findall(r"<tr id='tr\d+'>(.*?)</tr>", page, re.S)
    entries = []
    for row in rows:
        cells = re.findall(r'<td class="td7nl"[^>]*>(.*?)</td>', row, re.S)
        cells = [cell_text(c) for c in cells]
        if len(cells) >= 2 and cells[0]:
            entries.append((cells[0], cells[1]))
    return entries


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("term", help="word or phrase to look up")
    ap.add_argument("-n", "--limit", type=int, default=15, help="max entries to print (default 15)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = ap.parse_args()

    try:
        page, url = fetch(args.term)
    except Exception as e:  # noqa: BLE001
        print(f"lookup failed: {e}", file=sys.stderr)
        return 2

    entries = parse(page)
    if args.json:
        print(json.dumps([{"left": a, "right": b} for a, b in entries[: args.limit]],
                         ensure_ascii=False, indent=2))
        return 0 if entries else 1

    if not entries:
        print(f"no entries for {args.term!r}. Check the spelling or try: {url}")
        return 1

    print(f"{len(entries)} entries for {args.term!r} (showing {min(len(entries), args.limit)}):")
    for i, (left, right) in enumerate(entries[: args.limit], 1):
        print(f"{i}. {left}  ->  {right}")
    print(f"All entries: {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
