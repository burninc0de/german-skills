#!/usr/bin/env python3
"""Check a generated German exercise against its answer key.

Usage:
    python3 scripts/check_exercise.py exercise.md
    cat exercise.md | python3 scripts/check_exercise.py -

Checks:
  * an "## Answer key" section exists
  * every numbered item in the exercise has a numbered answer, and vice versa
  * the number of blanks matches the number of answers
  * a word bank (a line starting with ">" in the exercise) has as many
    words as there are blanks, unless it says extra words are allowed
  * a "## Notes" section exists

Exits 0 if everything passes, 1 otherwise.
"""

import re
import sys


def split_sections(text):
    parts = re.split(r"(?mi)^##\s*", text)
    sections = {"_head": parts[0]}
    for p in parts[1:]:
        title, _, body = p.partition("\n")
        sections[title.strip().lower()] = body
    return sections


def item_numbers(text):
    nums = []
    for m in re.finditer(r"(?m)^\s*(\d+)[.)]\s+\S", text):
        nums.append(int(m.group(1)))
    return nums


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "-"
    text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()

    problems = []
    sections = split_sections(text)
    head = sections["_head"]
    exercise = head

    if "answer key" not in sections:
        print("FAIL: no '## Answer key' section found")
        return 1

    key = sections["answer key"]
    if "notes" not in sections:
        problems.append("no '## Notes' section")

    ex_nums = item_numbers(exercise)
    key_nums = item_numbers(key)

    if not ex_nums:
        problems.append("no numbered items found in the exercise")
    if ex_nums != key_nums:
        problems.append(f"item numbers differ: exercise {ex_nums} vs key {key_nums}")

    blanks = len(re.findall(r"_{3,}", exercise))
    if blanks:
        if blanks != len(key_nums):
            problems.append(f"{blanks} blanks but {len(key_nums)} answers")

        # optional word bank: a line starting with ">" in the exercise
        banks = re.findall(r"(?m)^\s*>\s*(.+)$", exercise)
        if banks:
            bank_line = banks[0]
            words = [w.strip(" *_`") for w in re.split(r"[·|]|\s{2,}", bank_line) if w.strip(" *_`")]
            allows_extra = bool(re.search(r"extra\b|additional\b|mehr Wörter|zusätzlich", exercise, re.I))
            if len(words) != blanks and not allows_extra:
                problems.append(f"word bank has {len(words)} words for {blanks} blanks")

    if problems:
        for p in problems:
            print("FAIL:", p)
        return 1
    print(f"OK: {len(ex_nums)} items, {len(key_nums)} answers, {blanks} blanks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
