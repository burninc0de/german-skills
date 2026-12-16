---
name: vocab-lookup
description: "Use when the user asks what a German word or phrase means, or how to say something in German: returns article, plural, register, and regional variants."
---

# German Vocabulary Lookup

## Language
Answer in the language of the user's message, not the language of the word or
text being discussed. If the user writes in English, answer in English even
when the question is about a German word. German words, example sentences and
the German text being worked on stay German; everything else follows the user's
language.

## When to use
Meanings, translations, how to say something, article and plural, word choice,
register, regional variants.

## Do not use for
Grammar explanations (`grammar-explainer`), exercises (`exercise-generator`),
or rewriting texts (`einfache-sprache`).

## Core rule
A dictionary entry is a record, not a guess. Never invent a plural, a gender,
or a regional variant. If you are unsure, mark that field "unverified" and stop.

## What an entry must include
- **Nouns:** headword with article (das Fahrrad), plural (die Fahrräder)
- **Verbs:** infinitive, 3rd person singular, Perfekt, and whether it takes
  haben or sein (fahren – fährt – ist gefahren)
- **Adjectives:** comparative/superlative only if irregular or asked for
- **Register:** [ugs.], [geh.], [fachsprachlich], [vulg.]
- **Regional:** [schweiz.] Velo, [südd.] Radl, [österr.] …
- **English gloss**, plus 1–2 alternate translations if the first is narrow

## Procedure
1. Run the lookup script from this skill's directory:

   ```bash
   python3 scripts/lookup.py "<term>"
   ```

   It fetches dict.cc and prints the entries. If dict.cc has no usable entry,
   dict.leo.org is a reasonable fallback dictionary to check with a web fetch.
   If neither works (no network, no Python), fall back to your own knowledge
   and mark every field you could not verify as "unverified". Never present a
   guess as a dictionary entry.
2. Pick the ≤8 most relevant entries: exact matches first, then close
   compounds if the user asked about a phrase.
3. Present them, then add one line:
   `All entries: https://www.dict.cc/?s=<urlencoded term>`
4. If nothing matches, say so and offer 2–3 candidate spellings. Don't silently
   substitute a similar word.

## Output
Compact table: German | English | notes (gender, plural, register).
Keep it under ~15 lines unless the user asks for more.

Example for *Fahrrad*: das Fahrrad, die Fahrräder · bike, bicycle ·
compounds like Fahrrad-Faltschloss {n} → folding bike lock.

## Never
- Present a guess as a dictionary entry
- Drop the article or plural for a noun the user is learning
- Flatten register: if dict.cc says [ugs.], keep [ugs.]
