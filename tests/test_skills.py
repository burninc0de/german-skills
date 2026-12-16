#!/usr/bin/env python3
"""Tests for the German skills.

Deterministic parts (fast):
  * frontmatter/body lint of every SKILL.md
  * each helper script against known-good and known-bad inputs

Smoke tests (slow, calls `pi`):
  * one prompt per skill, run in parallel, checked with hard assertions

    python3 tests/test_skills.py            # everything
    python3 tests/test_skills.py -v         # show full model output
    python3 tests/test_skills.py scripts    # only tests whose name contains "scripts"
    python3 tests/test_skills.py --no-llm   # skip the model runs
"""

import argparse
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
PI = os.environ.get("PI_BIN", "pi")

# Ephemeral, no project files, read + bash so the agent can load SKILL.md and
# run the helper scripts, but can't edit files.
PI_FLAGS = [
    "-p",
    "--no-session",
    "--no-context-files",
    "--no-extensions",
    "--thinking", "off",
    "--tools", "read,bash",
    "--mode", "text",
]


def run_pi(skill, prompt, timeout=240):
    """Run one prompt with one skill loaded, from an empty temp directory."""
    cmd = [PI, *PI_FLAGS, "--skill", str(SKILLS / skill), prompt]
    with tempfile.TemporaryDirectory() as tmp:
        start = time.monotonic()
        p = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=timeout)
        return p.stdout + p.stderr, time.monotonic() - start


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


# ---------------------------------------------------------------- lint tests

def test_lint_frontmatter():
    errors = []
    for path in sorted(SKILLS.glob("*/SKILL.md")):
        name = path.parent.name
        fm = frontmatter(path.read_text())
        if fm is None:
            errors.append(f"{name}: missing frontmatter")
            continue
        if fm.get("name") != name:
            errors.append(f"{name}: name field is {fm.get('name')!r}")
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"{name}: missing description")
        elif len(desc) > 200:
            errors.append(f"{name}: description is {len(desc)} chars (max 200 for claude.ai)")
    assert not errors, "; ".join(errors)


def test_lint_body():
    for path in sorted(SKILLS.glob("*/SKILL.md")):
        lines = path.read_text().splitlines()
        assert len(lines) <= 80, f"{path.parent.name}: {len(lines)} lines, keep it short"
        assert any(l.startswith("# ") for l in lines), f"{path.parent.name}: no heading"


# --------------------------------------------------------------- script tests

def test_scripts_lookup():
    script = SKILLS / "vocab-lookup" / "scripts" / "lookup.py"
    p = subprocess.run([sys.executable, str(script), "-n", "5", "Fahrrad"],
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "Fahrrad {n}" in p.stdout, p.stdout
    assert "bike bicycle" in p.stdout, p.stdout
    assert "dict.cc" in p.stdout, p.stdout


def test_scripts_check_exercise():
    script = SKILLS / "exercise-generator" / "scripts" / "check_exercise.py"
    good = ("# A1 Lückentext\n\n> einen · kostet\n\n"
            "1. Ich möchte ______ Kaffee.\n2. Was ______ der Kuchen?\n\n"
            "## Answer key\n1. einen\n2. kostet\n\n## Notes\n- All A1.\n")
    bad = good.replace("1. einen", "1. einen\n3. zuviel")
    bad_bank = good.replace("1. einen", "1. fehlt")
    with tempfile.TemporaryDirectory() as tmp:
        good_f = pathlib.Path(tmp, "good.md"); good_f.write_text(good)
        bad_f = pathlib.Path(tmp, "bad.md"); bad_f.write_text(bad)
        p = subprocess.run([sys.executable, str(script), str(good_f)],
                           capture_output=True, text=True, timeout=30)
        assert p.returncode == 0 and p.stdout.startswith("OK"), p.stdout + p.stderr
        p = subprocess.run([sys.executable, str(script), str(bad_f)],
                           capture_output=True, text=True, timeout=30)
        assert p.returncode == 1, p.stdout + p.stderr
        bank_f = pathlib.Path(tmp, "bad_bank.md"); bank_f.write_text(bad_bank)
        p = subprocess.run([sys.executable, str(script), str(bank_f)],
                           capture_output=True, text=True, timeout=30)
        assert p.returncode == 1 and "word bank" in p.stdout, p.stdout + p.stderr

        mw = ("# A2\n\n> mit Karte · Rechnung\n\n1. Ich zahle ______.\n2. Die ______, bitte!\n\n"
              "## Answer key\n1. mit Karte\n2. Rechnung\n\n## Notes\n- none\n")
        mw_f = pathlib.Path(tmp, "mw.md"); mw_f.write_text(mw)
        p = subprocess.run([sys.executable, str(script), str(mw_f)],
                           capture_output=True, text=True, timeout=30)
        assert p.returncode == 0, "multi-word bank answer failed: " + p.stdout + p.stderr


def test_scripts_lint_einfach():
    script = SKILLS / "einfache-sprache" / "scripts" / "lint.py"
    good = "Die Flugpreise steigen stark. Das gilt besonders für Ziele, die bisher billig waren.\n"
    bad = ("Der Passagier wird vom Personal informiert. " + " ".join(["sehr"] * 26) + ".\n")
    with tempfile.TemporaryDirectory() as tmp:
        good_f = pathlib.Path(tmp, "good.md"); good_f.write_text(good)
        bad_f = pathlib.Path(tmp, "bad.md"); bad_f.write_text(bad)
        p = subprocess.run([sys.executable, str(script), str(good_f)],
                           capture_output=True, text=True, timeout=30)
        assert p.returncode == 0, p.stdout + p.stderr
        p = subprocess.run([sys.executable, str(script), str(bad_f)],
                           capture_output=True, text=True, timeout=30)
        assert p.returncode == 1, p.stdout + p.stderr

        # must not split sentences at "z.B." and miss a >25-word sentence
        abbr = "Wir treffen uns z.B. " + " ".join(["sehr"] * 24) + ".\n"
        abbr_f = pathlib.Path(tmp, "abbr.md"); abbr_f.write_text(abbr)
        p = subprocess.run([sys.executable, str(script), str(abbr_f)],
                           capture_output=True, text=True, timeout=30)
        assert p.returncode == 1, "abbreviation split hid a long sentence: " + p.stdout + p.stderr


# ---------------------------------------------------------- behavioural tests

CASES = [
    {
        "name": "llm_grammar_case_government",
        "skill": "grammar-explainer",
        "prompt": 'Why is it "Ich gehe in den Park" and not "Ich gehe in dem Park"?',
        "must": [
            ("names accusative (in English)", r"accusative"),
            ("mentions dative", r"\bdativ|dative|\(dat\)"),
            ("uses the example", r"in den Park"),
            ("says where the answer came from", r"referenz|reference|notiz|note|nicht online|offline|Duden|leo\.org|mein-deutschbuch"),
        ],
        "must_not": [
            ("wrongly maps direction to dative", r"richtung[^.\n]{0,30}(→|->|:)\s*\**\s*(den\s+)?dativ"),
        ],
    },
    {
        "name": "llm_vocab_fahrrad",
        "skill": "vocab-lookup",
        "prompt": "What's the German word for bicycle? Give me the article and plural.",
        "must": [
            ("article + noun", r"das Fahrrad"),
            ("plural", r"die Fahrräder"),
            ("links dict.cc", r"dict\.cc"),
        ],
        "must_not": [],
    },
    {
        "name": "llm_vocab_unknown_word",
        "skill": "vocab-lookup",
        "prompt": "What does the German word 'Schmorkelputz' mean? Give article and plural.",
        "must": [
            ("refuses to guess", r"unverified|won't guess|couldn't verify|could not verify|cannot confirm|no dictionary entry|no entry|no matches"),
        ],
        "must_not": [
            ("invents an article", r"\b(das|der|die)\s+Schmorkelputz\b"),
        ],
    },
    {
        "name": "llm_exercise_a1_gapfill",
        "skill": "exercise-generator",
        "prompt": 'Create a 5-item A1 gap-fill exercise about "Im Café" with an answer key.',
        "must": [
            ("states the level", r"\bA1\b"),
            ("has an answer key", r"answer key"),
            ("has a notes section", r"##\s*Notes"),
        ],
        "must_not": [],
        "check": lambda out: _check_gapfill(out, answers=5),
    },
    {
        "name": "llm_einfach_sprache_rewrite",
        "skill": "einfache-sprache",
        "prompt": (
            "Rewrite this in Einfache Sprache: Besonders stark steigen auch die Flugpreise bei den "
            "bislang als preiswert geltenden Zielen Bulgarien, Türkei und Ägypten. Sie sind bis zu "
            "28 Prozent teurer. Besonders kostspielig sind in diesem Jahr die klassischen "
            "Fernreiseziele wie die Dominikanische Republik oder Thailand."
        ),
        "must": [
            ("word replacements section", r"##\s*Word replacements"),
            ("not-kept section", r"##\s*Not kept"),
        ],
        "must_not": [],
        "check": lambda out: _check_einfach(out),
    },
]


def _check_gapfill(out, answers):
    exercise = out.split("## Answer key")[0]
    key = out.split("## Answer key")[1] if "## Answer key" in out else ""
    key = key.split("## Notes")[0]
    n_blanks = len(re.findall(r"_{3,}", exercise))
    n_answers = len(re.findall(r"(?m)^\s*(\d+)[.)]\s+\S", key))
    if n_blanks:
        assert n_blanks == answers, f"expected {answers} blanks, found {n_blanks}"
    assert n_answers == answers, f"expected {answers} answers in key, found {n_answers}"


def _check_einfach(out):
    prose = out.split("## ")[0]
    prose = re.sub(r"(?m)^#.*$", "", prose)
    prose = re.sub(r"(?m)^\s*[-*].*$", "", prose)
    prose = re.sub(r"[*_`>\[\]]", "", prose)
    for word in ("preiswert", "kostspielig"):
        assert not re.search(rf"\b{word}\b", prose, re.I), f"{word!r} left unreplaced in the rewrite"
    for sentence in re.split(r"[.!?]+(?:\s|$)", prose):
        words = [w for w in sentence.split() if w.strip()]
        assert len(words) <= 25, f"sentence has {len(words)} words (limit 25): {sentence.strip()!r}"


def case_runner(case, verbose):
    out, elapsed = run_pi(case["skill"], case["prompt"])
    if verbose:
        print(f"\n----- {case['name']} ({elapsed:.1f}s) -----\n{out}\n-----")
    failures = []
    plain = re.sub(r"[*_`]", "", out)  # ignore markdown emphasis in assertions
    for label, pattern in case["must"]:
        if not re.search(pattern, plain, re.I | re.S):
            failures.append(f"missing: {label} (/{pattern}/)")
    for label, pattern in case["must_not"]:
        if re.search(pattern, plain, re.I | re.S):
            failures.append(f"forbidden: {label} (/{pattern}/)")
    if "check" in case:
        try:
            case["check"](plain)
        except AssertionError as e:
            failures.append(str(e))
    if failures:
        raise AssertionError("; ".join(failures) + f"\n      OUTPUT: {out[:400]!r}")


# -------------------------------------------------------------------- runner

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("filter", nargs="?", help="only run tests whose name contains this")
    ap.add_argument("-v", "--verbose", action="store_true", help="print full model output")
    ap.add_argument("--no-llm", action="store_true", help="skip the model smoke tests")
    args = ap.parse_args()

    fast = [
        ("lint_frontmatter", test_lint_frontmatter),
        ("lint_body", test_lint_body),
        ("scripts_lookup", test_scripts_lookup),
        ("scripts_check_exercise", test_scripts_check_exercise),
        ("scripts_lint_einfach", test_scripts_lint_einfach),
    ]

    failed = 0
    for label, fn in fast:
        if args.filter and args.filter not in label:
            continue
        start = time.monotonic()
        try:
            fn()
            print(f"PASS  {label}  ({time.monotonic() - start:.1f}s)")
        except AssertionError as e:
            failed += 1
            print(f"FAIL  {label}  ({time.monotonic() - start:.1f}s)\n      {e}")

    if not args.no_llm:
        cases = [c for c in CASES if not args.filter or args.filter in c["name"]]
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(cases) or 1) as pool:
            futs = {pool.submit(case_runner, c, args.verbose): c for c in cases}
            for fut in concurrent.futures.as_completed(futs):
                c = futs[fut]
                label = c["name"]
                start = time.monotonic()
                try:
                    fut.result()
                    print(f"PASS  {label}")
                except Exception as e:  # noqa: BLE001
                    failed += 1
                    print(f"FAIL  {label}\n      {e}")

    print()
    if failed:
        print(f"{failed} failed")
        sys.exit(1)
    print("all good")


if __name__ == "__main__":
    main()
