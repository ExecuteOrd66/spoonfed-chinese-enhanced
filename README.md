# Spoonfed Chinese Enhanced

A rebuilt version of the **Spoonfed Chinese** sentence deck for Anki, for learning Mandarin by listening. Every card starts with native audio only. You hear a short sentence, work out what it means, then check the back.

<p align="center"><img src="docs/images/hero.png" alt="A listening card front, then its back with glosses, a grammar note and a Learn more link" width="760"></p>

What's new compared with the original:
- **New translation and notes on every card**, modelled on **[Jlab's Japanese beginner course](https://ankiweb.net/shared/info/1356809190)**. Jlab's deck inspired this project. The more a sentence introduces, the more the back explains:
  - glosses, a grammar note and a [Chinese Grammar Wiki](https://resources.allsetlearning.com/chinese/grammar/) link when there's new grammar;
  - *Phrase / Meaning / Nuance* for a single new word;
  - just a natural translation when nothing is new.
- **Tone colours with sandhi.** Hanzi and pinyin are coloured by tone. Tone changes (3-3, 一, 不) are underlined in the colour of the tone you actually hear.
- **No gaps in core vocabulary.** 1,458 added sentences mean every HSK 1–3 word appears within the first 5,000 sentences, and 80 travel phrases come early.
- **Corrections.** 41 pinyin errors fixed, community errata applied, and broken recordings replaced.
- **[Lapis](https://github.com/donkuri/lapis)-style card design**, via [Lapis Chinese](https://github.com/caocaochan/LapisChinese). Each sentence's key word is shown as the headword.
- **Optional characters edition** that teaches the Hanzi with *Remembering the Hanzi*, each character arriving just before the first sentence that uses it.

> How it was built, how it was checked, and the exact AI prompts: **[PROCESS.md](PROCESS.md)** and **[docs/prompts.md](docs/prompts.md)**.

---

## Download

| Deck | Cards | What you study | File |
|---|---:|---|---|
| **Audio** | 8,792 | Listening: audio → meaning | `Spoonfed_Chinese_Enhanced_Audio.apkg` (101 MB) |
| **Listening + Reading + Hanzi** | 19,084 | Listening, a reading card (Hanzi → sound and meaning), and 1,500 *Remembering the Traditional Hanzi 1* character cards interleaved in order | `Spoonfed_Chinese_Enhanced_Listening_Reading_Hanzi.apkg` (108 MB) |

Get them from the [latest release](../../releases/latest) and import with *File → Import* (Anki 2.1.50+, AnkiMobile, AnkiDroid).

**Keep the bundled options preset** (*gather: lowest position*, *sort: order gathered*). The order is the point of the deck.

- **Audio**: you want to understand spoken Chinese first.
- **Listening + Reading + Hanzi**: you want to read as well. The first days are mostly character cards, then sentences take over.

---

## Screenshots

Rendered from the built decks. Tone colours: 1st red, 2nd orange, 3rd green, 4th blue, neutral grey.

<table>
<tr>
<td valign="top" align="center"><img src="docs/images/card-listening-front.png" alt="Listening card front" width="360"><br><sub><b>Listening front.</b> Audio only. You hear the sentence and work out what it means.</sub></td>
<td valign="top" align="center"><img src="docs/images/card-back-grammar-note.png" alt="Back of a card with a grammar note" width="360"><br><sub><b>Back, new grammar.</b> Tone-coloured Hanzi and pinyin, word glosses, a grammar note with a formula, and a Chinese Grammar Wiki link.</sub></td>
</tr>
<tr>
<td valign="top" align="center"><img src="docs/images/card-back-new-word.png" alt="Back of a card introducing a new word" width="360"><br><sub><b>Back, new word.</b> A single new word gets a Phrase and Meaning, with the sentence's key word as the headword.</sub></td>
<td valign="top" align="center"><img src="docs/images/card-reading-front.png" alt="Reading card front" width="360"><br><sub><b>Reading front</b> (Hanzi edition). Hanzi only: read it, then check sound and meaning.</sub></td>
</tr>
<tr>
<td valign="top" align="center"><img src="docs/images/card-back-dark-sandhi.png" alt="Dark-mode card back with sandhi underlines" width="360"><br><sub><b>Dark mode, with tone change.</b> The underline shows the tone you actually hear (here 我 and 很, both third tone before another third tone).</sub></td>
<td valign="top" align="center"><img src="docs/images/card-hanzi-character.png" alt="Remembering the Hanzi character card" width="360"><br><sub><b>Character card</b> (Hanzi edition). Remembering the Hanzi mnemonic, with the first sentence that uses the character.</sub></td>
</tr>
</table>

---

## What you'll know, and when

Positions count **sentences**, not Anki cards. In the Hanzi edition each sentence has two cards, plus the character cards.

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

| New per day | Audio deck | Hanzi deck |
|---:|---:|---:|
| 10 | ~29 months | ~5 years |
| 20 | ~15 months | ~31 months |
| 30 | ~10 months | ~21 months |

For example, 30 new cards a day in the Hanzi deck for six months covers about 2,600 sentences and 1,000 characters: roughly 2,000 words, and HSK 1, 2 and 3 at about 80%, 60% and 40%.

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
| `Keywords` | RTH keyword chips (Hanzi deck) |
| `MiscInfo` | Notes on fixes and the source |
| `FreqSort` | wordfreq rank of the key word |
| `EnglishSpoonfed` | The original Spoonfed translation |
| `AudioOriginal` | The original recording, where it was replaced |
| `SpoonfedID` | Note id in the original deck |

Tags:
- `tierF` / `tierS`: how much explanation the card has.
- `added` with `inject` or `travel`: added sentences.
- `fixed`, `tts`, `errata`: corrected cards.
- `rth`: character cards.

---

## Known limitations

- **The translations and notes are AI-written.** They were checked in several layers ([PROCESS.md](PROCESS.md#7-quality-assurance)). That included a translation review that caught 119 of 120 planted errors, and an independent review by a second model, which scored the deck 7.1/10 before its fixes were applied. They were not reviewed by a human card by card. Please [open an issue](../../issues) with the sentence and what's wrong.
- **TTS audio:** the 1,458 added sentences use neural TTS, not human recordings.
- **Pinyin word spacing** in the original sentences is inconsistent (`xuésheng` vs `xuéshēng`). Readings were corrected; spacing mostly wasn't.
- **Colour only:** the tone-change underline uses colour to show the tone you hear.
- **Tested in a browser preview only:** the cards have not been checked in Anki desktop, AnkiMobile or AnkiDroid. Please report display problems.
- **Rights.** The sentences and native recordings come from Spoonfed Chinese. The character mnemonics come from James Heisig's *Remembering the Hanzi* via the community AnkiWeb deck, and are copyrighted. This project redistributes material that was already freely shared on AnkiWeb, with credit. If you hold rights and object, open an issue and it will be removed.

---

## Credits

- **Spoonfed Chinese**: sentences and native recordings. [Formatted deck](https://ankiweb.net/shared/info/1271086873) · [original](https://ankiweb.net/shared/info/1307319045).
- **Jlab** ([beginner course](https://ankiweb.net/shared/info/1356809190)): the inspiration for this deck's card backs. Its tiered translations and notes are the model for everything on the back of the card.
- **Lapis Chinese** by caocaochan ([GitHub](https://github.com/caocaochan/LapisChinese)), based on **Lapis** by Ruri, kuri and itokatsu ([GitHub](https://github.com/donkuri/lapis)): the card design (GPL-3.0). This deck's templates are a modified fork; see [PROCESS.md](PROCESS.md#9-card-design-lapis-fork).
- **Tclack88**: [errata list](https://github.com/Tclack88/misc-analysis/blob/main/mandarin_frequency_analysis/chinese_anki_backup/spoonfed_chinese_deck_corrections.txt).
- **AllSet Learning**: the [Chinese Grammar Wiki](https://resources.allsetlearning.com/chinese/grammar/), linked from the notes.
- The **Remembering the Hanzi** community deck ([AnkiWeb](https://ankiweb.net/shared/info/1194509647)), and **Make Me a Hanzi** (skishore).
- **Kaishi 1.5k** ([donkuri/kaishi](https://github.com/donkuri/kaishi)): the model for this repository.
- **Tools:** wordfreq, jieba, pypinyin, the HSK 3.0 word lists, Microsoft Edge neural voices, ffmpeg, and the `anki` Python package.
- **Models:** Anthropic's Claude (Opus running the pipeline, Haiku writing, Sonnet checking), with an independent review by OpenAI GPT 6.2.

## Rebuilding

See [PROCESS.md](PROCESS.md) for the pipeline. In short:
- Python 3.11 with `anki`, `jieba`, `wordfreq`, `pypinyin` and `edge-tts`, plus `ffmpeg`.
- Put the source decks (from AnkiWeb, not included here) in the work directory, then run `python -X utf8 scripts/build.py <workdir> <outdir>`.
- Every model output is already in [`data/`](data/), so rebuilding calls no model.

## License

The scripts and card templates are licensed under **GPL-3.0** ([LICENSE](LICENSE)), as required by the Lapis templates they modify. The deck content (sentences, audio, translations of third-party material, mnemonics) stays under its original owners' terms.
