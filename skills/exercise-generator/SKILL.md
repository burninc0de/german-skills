---
name: exercise-generator
description: "Use when the user wants German practice exercises, mock tests, worksheets, or answer keys, at a given CEFR level and topic."
---

# German Exercise Generator

## When to use
Practice materials: gap-fills, multiple choice, reading comprehension,
sentence transformation, mock Goethe/ÖSD-style tests — with an answer key.

## Establish first (or pick a default and state it)
- CEFR level (A1–C1)
- Topic or vocabulary set
- Exercise type and number of items
- Source text, if the exercise is built around one

## Hard constraints
- Grammar and vocabulary stay inside the level. If in doubt, use an easier
  word, not a harder one.
- Each item has exactly one defensible answer, unless the format allows
  alternatives — in which case the answer key must list **every** valid one.
- Gap-fill: blank count equals the number of answers. If there is a word bank,
  it has exactly as many words as blanks, or says explicitly that extra words
  are allowed.
- Multiple choice: exactly one correct option; every distractor is wrong for a
  reason you could state.

## Mandatory self-check (before showing the exercise)
Go through every item and confirm:
1. Only one valid answer, unless alternatives are listed.
2. All valid alternatives appear in the key (e.g. "Deutsch / Englisch /
   Französisch" when any of them fits grammatically).
3. Blank numbers, word counts, and references to the text line up.
4. No item depends on a word above the stated level.
5. Instructions match the conventions of a real exam at that level.

Fix anything that fails. Do not report the check unless an item needed a
deliberate exception.

## Output
1. Title line: level, topic, exercise type, item count
2. Instructions (same language as a real exam at that level)
3. The exercise — no answers visible
4. `## Answer key` — answers per item; a one-line explanation for any item
   with more than one accepted answer
5. `## Notes` — anything deliberately tricky, so learner or teacher knows it
   was on purpose

## Never
- Mark a single answer correct when another is grammatical
- Silently exceed the level
- Renumber or reorder items between exercise and key
