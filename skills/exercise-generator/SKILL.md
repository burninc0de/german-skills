---
name: exercise-generator
description: "Use when the user wants German practice exercises, mock tests, worksheets, or answer keys, at a given CEFR level and topic."
---

# German Exercise Generator

## Language
Answer in the language of the user's message, not the language of the word or
text being discussed. If the user writes in English, answer in English even
when the question is about a German word. German words, example sentences and
the German text being worked on stay German; everything else follows the user's
language.

## When to use
Practice materials: gap-fills, multiple choice, reading comprehension,
sentence transformation, mock Goethe/ÖSD-style tests, with an answer key.

## Establish first (or pick a default and state it)
- CEFR level (A1–C1)
- Topic or vocabulary set
- Exercise type and number of items
- Source text, if the exercise is built around one

## Hard constraints
- Grammar and vocabulary stay inside the level. If in doubt, use an easier
  word, not a harder one.
- Each item has exactly one defensible answer, unless the format allows
  alternatives, in which case the answer key must list **every** valid one.
- Gap-fill: blank count equals the number of answers. Include a word bank
  (a line starting with `>`, words separated by `·`), one word per blank, so
  each blank has only one answer from the bank. If the user explicitly asks for
  an open cloze without a word bank, list every valid answer in the key and
  label the exercise as an open cloze. Extra words in a bank must be stated.
- Multiple choice: exactly one correct option; every distractor is wrong for a
  reason you could state.

## Mandatory self-check (before showing the exercise)
1. Draft the exercise and answer key, save it to a temp file (e.g. `ex.md`).
2. Run the checker from this skill's directory:

   ```bash
   python3 scripts/check_exercise.py ex.md
   ```

   It checks numbering, blank count, word bank count, and that the answer key
   and notes sections exist. Fix everything it flags and run it again until it
   prints `OK`.
3. Also check by hand:
   - Only one valid answer, unless alternatives are listed.
   - All valid alternatives appear in the key (e.g. "Deutsch / Englisch /
     Französisch" when any of them fits grammatically).
   - No item depends on a word above the stated level.
   - Instructions match the conventions of a real exam at that level.

Do not report the check unless an item needed a deliberate exception.

## Output
1. Title line: level, topic, exercise type, item count
   (keep the literal headings `## Answer key` and `## Notes`, whatever language the user writes in)
2. Instructions (same language as a real exam at that level)
3. The exercise (no answers visible), with its word bank line starting with `>`
4. `## Answer key`: answers per item; a one-line explanation for any item
   with more than one accepted answer
5. `## Notes`: anything deliberately tricky, so learner or teacher knows it
   was on purpose

## Never
- Mark a single answer correct when another is grammatical
- Silently exceed the level
- Renumber or reorder items between exercise and key
