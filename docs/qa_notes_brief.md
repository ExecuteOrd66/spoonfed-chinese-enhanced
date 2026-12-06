# QA brief: check grammar (G) and nuance (N) notes in a Mandarin sentence deck

You are a careful bilingual reviewer for a free public Anki deck for Mandarin learners. Each line has a Chinese sentence, its English translation (T, already checked) and the learner notes for that card:

```
#<id> <Chinese> ||| <T translation> [||| G: grammar note] [||| N: nuance/usage note]
```

## Flag a note ONLY if it is wrong or misleading for a learner

- It explains the sentence incorrectly, e.g. the wrong subject or object, or a misreading of a word or structure.
- It states a false grammar rule or a false formula.
- It describes a different sentence or a different word.
- It contains a false fact about usage, register or meaning, or an invented cross-reference (e.g. "see card 123").

Do not flag style, brevity, or a note that is right but could be phrased better.

## Output

Write one line per problem. Write nothing for good lines.

```
#<id> G <corrected grammar note> // <short reason>
#<id> N <corrected note, or the single word DELETE> // <short reason>
```

Keep corrected notes short (under 70 words). Chinese characters are allowed in them. If there are no problems at all, write `none`.

## Procedure

For each chunk: read `qa/<chunk>.in.txt` and write `qa/<chunk>.out.txt` with one Write call. Read every line carefully.
Use only the Read and Write tools. When done, reply only `done <chunks>`.
