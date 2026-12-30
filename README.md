# Spoonfed Chinese Anki Deck (Enhanced)

A rebuilt version of the **Spoonfed Chinese** sentence deck for Anki, for learning Mandarin by listening. Every card starts with native audio only. You hear a short sentence, work out what it means, then check the back.

> If this restored deck saved you time, consider giving the repo a ⭐ on GitHub so other learners can find it!

<p align="center"><img src="docs/images/hero.png" alt="A listening card front, then its back with glosses, a grammar note and a Learn more link" width="760"></p>

What's new compared with the original:
- **Contextual translations and word breakdowns on every early card**, modelled on **[Jlab's Japanese beginner course](https://ankiweb.net/shared/info/1356809190)**. Jlab's deck inspired this project. Explanations fade smoothly as you acquire words rather than dropping after a single sighting:
  - **First ~500 cards (full explanations):** left-to-right word/chunk breakdowns matching the audio, `(char + char)` compound parts, literal word order where Chinese differs from English, grammar boxes with [Chinese Grammar Wiki](https://resources.allsetlearning.com/chinese/grammar/) links, and English-vs-Mandarin nuance notes;
  - **Mid & later cards (smooth acquisition fade):** new, still-acquiring (2nd–5th sighting), and rusty words stay broken down in context with compound parts and usage nuances;
  - compact translation-first backs once every word in the sentence is genuinely familiar.
- **Tone colours with sandhi.** Hanzi and pinyin are coloured by tone. Tone changes (3-3, 一, 不) are underlined in the colour of the tone you actually hear.
- **No gaps in core vocabulary.** 1,458 added sentences mean every HSK 1–3 word appears within the first 5,000 sentences, and 80 travel phrases come early.
- **Corrections.** 41 pinyin errors fixed, community errata applied, and broken recordings replaced.
- **[Lapis](https://github.com/donkuri/lapis)-style card design**, via [Lapis Chinese](https://github.com/caocaochan/LapisChinese). Each sentence's key word is shown as the headword. Chinese words inside the notes carry tone-coloured ruby pinyin.
- **Jlab-style tutorial cards at the start.** Seven one-shot intro cards explain how the deck works (suspend with `@`/`!` instead of deleting), recommended intro videos, Mandarin tones and deck colours, tone sandhi underlines, how to read the card back, and quick pinyin/listening tips.
- **A Hanzi edition is being reworked** to teach components first, in the style of jpdb's kanji system. It is not available yet.

> How it was built, how it was checked, and the exact AI prompts: **[PROCESS.md](PROCESS.md)** and **[docs/prompts.md](docs/prompts.md)**.

---

## Download the Spoonfed Chinese Anki Deck (.apkg)

| Deck | Cards | What it's for | File |
|---|---:|---|---|
| **Audio (Full)** | 8,799 (8,792 sentences + 7 tutorial cards) | New installs — includes all Opus audio | `Spoonfed_Chinese_Enhanced_Audio.apkg` (~101 MB) |
| **Audio (No Media)** | 8,799 (same GUIDs) | Updating an older install cleanly without re-downloading audio or losing progress | `Spoonfed_Chinese_Enhanced_Audio_NoMedia.apkg` (~3 MB) |

Get it from the [latest release](../../releases/latest) and import with *File → Import* (Anki 2.1.50+, AnkiMobile, AnkiDroid).

**Keep the bundled options preset** (*gather: lowest position*, *sort: order gathered*). The order is the point of the deck.


---

## Screenshots

Rendered from the built decks. Tone colours: 1st red, 2nd orange, 3rd green, 4th blue, neutral grey.

<table>
<tr>
<td valign="top" align="center"><img src="docs/images/card-listening-front.png" alt="Listening card front" width="360"><br><sub><b>Listening front.</b> Audio only. You hear the sentence and work out what it means.</sub></td>
<td valign="top" align="center"><img src="docs/images/card-back-dark-ruby-sandhi.png" alt="Dark-mode back of a grammar card" width="360"><br><sub><b>Back, new grammar (dark mode).</b> Tone-coloured Hanzi and pinyin with a sandhi underline on 我 and 很, and ruby pinyin over the Chinese in the grammar note.</sub></td>
</tr>
<tr>
<td valign="top" align="center"><img src="docs/images/card-back-new-word.png" alt="Back of a card introducing a new word" width="360"><br><sub><b>Back, new word.</b> A single new word gets a Phrase and Meaning, with the sentence's key word as the headword.</sub></td>
<td valign="top" align="center"><img src="docs/images/card-back-late-grammar.png" alt="Back of a later grammar card" width="360"><br><sub><b>Back, later card</b> (around sentence 3,850). Glossed words with their parts, a grammar note and ruby pinyin throughout.</sub></td>
</tr>
</table>

---

## Spoonfed Chinese Missing Audio Fix

The popular formatted Spoonfed Chinese upload is missing ~2,700 recordings. This rebuild restores **2,666 missing native recordings** from the original Spoonfed deck, replaces cut-off or mismatched clips with neural TTS (keeping the original in `AudioOriginal`), and transcodes everything to compact Opus audio.

---

## HSK 1–3 Vocabulary & Tone Sandhi Support

- **Tone colours with sandhi underlines:** Characters and pinyin are coloured by dictionary tone, while coloured underlines show the spoken tone when 3-3, 一, or 不 sandhi applies.
- **Full HSK 1–3 coverage:** **1,458 added sentences** (including 80 early travel phrases) ensure 99% of HSK 1–3 vocabulary is met by sentence 5,000 and 100% by the end of the deck.

### What you'll know, and when

Positions count **sentences**. The deck has one card per sentence.

| After sentence | Words met | Characters | HSK 1–3 words | HSK 4 words | Top 1,000 words | Top 2,000 words | Running-text coverage | Grammar points explained |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 500 | 428 | 314 | 19% | 1% | 35% | 22% | 36% | 57 |
| 1,000 | 808 | 517 | 33% | 5% | 52% | 36% | 44% | 69 |
| 2,000 | 1,597 | 813 | 55% | 14% | 73% | 57% | 53% | 79 |
| 3,000 | 2,444 | 1,086 | 75% | 25% | 84% | 72% | 58% | 85 |
| 5,000 | 4,238 | 1,532 | **99%** | 45% | 93% | 85% | 66% | 90 |
| 8,792 (all) | ~8,700 | 2,813 | **100%** | 68% | 97% | 92% | 73% | 91 |

How these were measured:
- **HSK**: the HSK 3.0 word lists. A word counts once it appears in some sentence.
- **Top-N words**: the [wordfreq](https://github.com/rspeer/wordfreq) Chinese list.
- **Running-text coverage**: the share of wordfreq's frequency mass (top 50,000 words) made up of words you've met. Roughly, the share of words in typical text you've seen at least once.

These count words you've *met*, not words you've mastered.

### How long does it take?

| New per day | Audio deck |
|---:|---:|
| 10 | ~29 months |
| 20 | ~15 months |
| 30 | ~10 months |

For example, 30 new cards a day for six months covers about 5,400 sentences. By the table above, that is essentially all of HSK 1–3.

---

## Card fields

| Field | Contents |
|---|---|
| `Expression` / `ExpressionReading` | The sentence's key (new) word and its pinyin: the headword shown on the back |
| `Sentence` | Tone-coloured Hanzi, key word in bold |
| `SentenceAudio` | The recording (Opus) |
| `MainDefinition` | Translation and notes |
| `PinyinColor` | Tone-coloured pinyin with sandhi underlines |
| `Hanzi`, `Pinyin`, `English` | Plain text versions |
| `MiscInfo` | Notes on fixes and the source |
| `FreqSort` | wordfreq rank of the key word |
| `EnglishSpoonfed` | The original Spoonfed translation |
| `AudioOriginal` | The original recording, where it was replaced |
| `SpoonfedID` | Note id in the original deck |

Tags:
- `tierF` / `tierS`: how much explanation the card has.
- `added` with `inject` or `travel`: added sentences.
- `fixed`, `tts`, `errata`: corrected cards.

---

## Known limitations

- **The translations and notes are AI-written.** They were checked in several layers ([PROCESS.md](PROCESS.md#7-quality-assurance)). That included a translation review that caught 119 of 120 planted errors, and an independent review by a second model, which scored the deck 7.1/10 before its fixes were applied. They were not reviewed by a human card by card. Please [open an issue](../../issues) with the sentence and what's wrong.
- **TTS audio:** the 1,458 added sentences use neural TTS, not human recordings.
- **Pinyin word spacing** in the original sentences is inconsistent (`xuésheng` vs `xuéshēng`). Readings were corrected; spacing mostly wasn't.
- **Colour only:** the tone-change underline uses colour to show the tone you hear.
- **Tested in a browser preview only:** the cards have not been checked in Anki desktop, AnkiMobile or AnkiDroid. Please report display problems.
- **Rights.** The sentences and native recordings come from Spoonfed Chinese. The withdrawn Hanzi edition's character mnemonics came from James Heisig's *Remembering the Hanzi* via the community AnkiWeb deck, and are copyrighted. This project redistributes material that was already freely shared on AnkiWeb, with credit. If you hold rights and object, open an issue and it will be removed.

---

## Credits

- **Spoonfed Chinese**: sentences and native recordings. [Formatted deck](https://ankiweb.net/shared/info/1271086873) · [original](https://ankiweb.net/shared/info/1307319045).
- **Jlab** ([beginner course](https://ankiweb.net/shared/info/1356809190)): the inspiration for this deck's card backs. Its tiered translations and notes are the model for everything on the back of the card.
- **Lapis Chinese** by caocaochan ([GitHub](https://github.com/caocaochan/LapisChinese)), based on **Lapis** by Ruri, kuri and itokatsu ([GitHub](https://github.com/donkuri/lapis)): the card design (GPL-3.0). This deck's templates are a modified fork; see [PROCESS.md](PROCESS.md#9-card-design-lapis-fork).
- **Tclack88**: [errata list](https://github.com/Tclack88/misc-analysis/blob/main/mandarin_frequency_analysis/chinese_anki_backup/spoonfed_chinese_deck_corrections.txt).
- **AllSet Learning**: the [Chinese Grammar Wiki](https://resources.allsetlearning.com/chinese/grammar/), linked from the notes.
- The withdrawn Hanzi edition (see [PROCESS.md](PROCESS.md#12-hanzi-edition-withdrawn-being-reworked)) used the **Remembering the Hanzi** community deck ([AnkiWeb](https://ankiweb.net/shared/info/1194509647)) and **Make Me a Hanzi** (skishore).
- **Kaishi 1.5k** ([donkuri/kaishi](https://github.com/donkuri/kaishi)): the model for this repository.
- **Tools:** wordfreq, jieba, pypinyin, the HSK 3.0 word lists, Microsoft Edge neural voices, ffmpeg, and the `anki` Python package.
- **Models:** v1.0 built with Anthropic's Claude (Opus running the pipeline, Haiku writing, Sonnet checking) and reviewed by OpenAI GPT 6.2; v1.1.0 contextual breakdowns rewritten with Google's **Gemini Helium** agents and QA'd by **Gemini Neon** ([PROCESS.md](PROCESS.md#13-v110-contextual-breakdown-rewrite-gemini-helium--neon-qa)).

## Rebuilding

See [PROCESS.md](PROCESS.md) for the pipeline. In short:
- Python 3.11 with `anki`, `jieba`, `wordfreq`, `pypinyin` and `edge-tts`, plus `ffmpeg`.
- Put the source decks (from AnkiWeb, not included here) in the work directory, then run `python -X utf8 scripts/build.py <workdir> <outdir>`.
- Every model output is already in [`data/`](data/), so rebuilding calls no model.

## License

The scripts and card templates are licensed under **GPL-3.0** ([LICENSE](LICENSE)), as required by the Lapis templates they modify. The deck content (sentences, audio, translations of third-party material, mnemonics) stays under its original owners' terms.
