---
name: einfache-sprache
description: "Use when the user wants German text rewritten in Einfache Sprache (DIN 8581-1) or Leichte Sprache, or simplified to a CEFR level."
---

# Einfache Sprache Rewrite

## Language
Answer in the language of the user's message, not the language of the word or
text being discussed. If the user writes in English, answer in English even
when the question is about a German word. German words, example sentences and
the German text being worked on stay German; everything else follows the user's
language.

## When to use
Rewriting German text for learners or plain-language readers: news, letters,
instructions, stories, admin or medical texts. Also when asked to simplify to
A1/A2/B1.

## Establish first (or state the default)
- Target: **Einfache Sprache** (plain German, stays close to standard German;
  DIN 8581-1 / ISO 24495-1) or **Leichte Sprache** (stricter, for a specific
  audience: very short sentences, line break after each sentence, no genitive,
  hyphenated compounds, images).
- Who reads it, and when: time, expectations and prior knowledge matter as much
  as sentence length. Ask if unknown; state the assumption otherwise.
- Keep the facts. Simplify the language, not the content.

## Rules (DIN 8581-1:2024-05, as summarised on de.wikipedia.org/wiki/Einfache_Sprache)
1. **Sentence length:** no more than 25 words; 15 is recommended. Length is not
   the measure: a 20-word sentence with a list of examples can be clear, a
   10-word sentence with a complex thought can be hard.
2. **Sentence structure:** at most one subordinate clause per sentence;
   "ein Satz, ein Gedanke" (one thought per sentence).
3. **Consistency:** once a word is chosen, keep using it. No elegant variation:
   Geld, not Zahlungsmittel; Kirche, not Gotteshaus.
4. **Known words:** everything must be known to the readership. Prefer common
   words; replace rare or formal ones (preiswert → billig, kostspielig → teuer).

## Further house rules (from the original article, not DIN)
5. Active voice: name who does what.
6. Concrete instead of abstract; break complex ideas into small sentences.
7. Explain anything unfamiliar: keep a necessary term, gloss it in the next
   sentence.

## Procedure
1. Read the whole text first; list anything that must be glossed.
2. Rewrite. Keep names, numbers, dates, and direct quotations exact.
3. Save the rewritten prose to a temp file and lint it from this skill's
   directory:

   ```bash
   python3 scripts/lint.py rewrite.md
   ```

   It flags sentences over 25 words, more than one subordinate clause,
   Passiv constructions and inflated words. Fix every `FAIL` and run it again.
4. Check by hand: any synonym where a word was already fixed? any word the
   audience wouldn't know? any meaning changed?
5. Deliver the rewrite, then the word replacements, then anything left out.

## Output
- The rewrite as prose, in German (don't split into bullets unless the original was a list)
- Keep the two headings literal: `## Word replacements` and `## Not kept`,
  whatever language the user writes in
- `## Word replacements`: small table: original → plain
- `## Not kept`: anything dropped and why; or "nothing dropped"

## Never
- Change facts to make the text simpler
- Rotate synonyms for style; consistency beats elegance here
- Mix Leichte-Sprache conventions into Einfache Sprache (or vice versa) without
  saying so
- Make a sentence short by cutting its meaning
- Present DIN 8581-1 as binding law; it is a non-binding proposal
