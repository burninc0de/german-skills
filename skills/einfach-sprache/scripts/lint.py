#!/usr/bin/env python3
"""Lint a German text for Einfache Sprache (DIN 8581-1 oriented).

Usage:
    python3 scripts/lint.py rewritten.md
    cat rewritten.md | python3 scripts/lint.py -

Reports:
  errors   sentences over 25 words, more than one subordinate clause,
           Passiv constructions, inflated words (preiswert, kostspielig, ...)
  warnings sentences over the recommended 15 words

Exits 1 if there are errors, 0 otherwise.
"""

import re
import sys

SUBORDINATORS = (
    "dass", "weil", "obwohl", "wenn", "als", "während", "nachdem", "bevor",
    "sobald", "falls", "damit", "sodass", "indem", "seit", "ob", "wer", "was",
    "der", "die", "das", "welcher", "welche", "welches",
)
INFLATED = {
    "preiswert": "billig",
    "kostspielig": "teuer",
    "zahlungsmittel": "Geld",
    "gotteshaus": "Kirche",
    "fahrzeug": "Auto/Fahrzeug? use a concrete word",
    "begutachten": "ansehen/prüfen",
    "beabsichtigen": "wollen",
    "durchführen": "machen",
    "erfordern": "brauchen",
    "hinsichtlich": "zu",
}


def prose_only(text):
    """Drop headings, lists, quotes, and tables so we lint the running text."""
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(("#", "-", "*", ">", "|")):
            continue
        lines.append(line)
    return "\n".join(lines)


ABBREV = ("z.B.", "z. B.", "d.h.", "d. h.", "u.a.", "u. a.", "bzw.", "ca.", "Dr.", "Nr.", "vgl.", "etc.")


def sentences(text):
    text = re.sub(r"[*_`\[\]]", "", text)
    for abbr in ABBREV:
        text = text.replace(abbr, abbr.replace(".", "\u2024"))
    for s in re.split(r"(?<=[.!?])\s+", text):
        s = s.replace("\u2024", ".").strip()
        if s:
            yield s


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "-"
    text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()

    errors = []
    warnings = []

    for s in sentences(prose_only(text)):
        words = [w for w in s.split() if re.search(r"\w", w)]
        n = len(words)

        if n > 25:
            errors.append(f"{n} words (>25): {s[:90]}")
        elif n > 15:
            warnings.append(f"{n} words (>15 recommended): {s[:90]}")

        # >1 subordinate clause: subordinators at sentence start or after a comma
        sub_clauses = 0
        for m in re.finditer(r"\b(\w+)\b", s):
            before = s[: m.start()].rstrip()
            w = m.group(1).lower()
            if m.start() == 0 and w in ("der", "die", "das"):
                continue  # article/demonstrative at sentence start, not a clause
            if m.start() == 0 or before.endswith(","):
                if w in SUBORDINATORS:
                    sub_clauses += 1
        if sub_clauses > 1:
            errors.append(f"{sub_clauses} subordinate-clause markers: {s[:90]}")

        # passive: form of werden + participle-like word in the same sentence
        if re.search(r"\b(wird|werden|wurde|wurden)\b(?:\s+\S+){0,4}\s+\w+(?:t|en|worden)\b", s, re.I):
            errors.append(f"possible Passiv: {s[:90]}")

    for word, simpler in INFLATED.items():
        if re.search(rf"\b{word}\b", prose_only(text), re.I):
            errors.append(f"inflated word '{word}' -> {simpler}")

    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("FAIL:", e)

    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
