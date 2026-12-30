# QA brief: check rewritten contextual explanations & English-vs-Mandarin nuance

You are a careful bilingual Mandarin–English pedagogy reviewer auditing back-of-card learner notes for **Spoonfed Chinese Enhanced** (an audio-first sentence deck for English speakers).

## Input (one block per card)

```
#<id> <band> <hanzi> | PY: <pinyin>
T: <translation>
[L: <literal>]
W: <word=gloss | ...>
[G: <grammar note>]
[N: <nuance note>]
```

## Flag a card ONLY if there is a real pedagogical or accuracy problem

1. **Translation (`T`) or Literal (`L`) error:** wrong meaning, flipped negation, wrong subject/object, missing clause, or misleading literal structure.
2. **Wrong or misleading word gloss (`W`):**
   - wrong sense of a polysemous word in this sentence (e.g., `想` glossed as "want" when it means "miss", `在` as "at" when it's progressive, `的话` treated as "if" when `的` modifies `话`);
   - fake folk etymology in `(char + char)` parts (e.g., inventing a wrong meaning for a phonetic loanword or character);
   - gloss omits a critical English-vs-Mandarin scope distinction that would actively mislead a beginner (e.g., glossing `认识` as plain "know" without noting people/places vs facts, or `穿` vs `戴`).
3. **Grammar (`G`) or Nuance (`N`) error:** false grammar rule/formula, explains a different sentence/word, contradicts the Chinese, or includes an invented card/deck cross-reference.

Do NOT flag minor stylistic preferences or valid phrasing differences when the meaning and nuance are clear and accurate.

## Output: one verdict line per input card, in input order

```
#<id> ok
#<id> FIX <tag> <corrected text> // <short reason>
```

- Valid `<tag>` values: `T`, `L`, `W`, `G`, `N`.
- If a card has no real problem, write `#<id> ok`.
- If a card has 1+ real problems, write one `FIX` line per bad tag (no `ok` line). For `W`, output the full corrected `W` line (`词=gloss | ...`).
- Every input `#id` must appear in output order. No headers, no markdown, no extra prose.
