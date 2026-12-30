# How Spoonfed Chinese Enhanced was made

This is the full record of how the deck was built and checked: every stage, the numbers at each step, what went wrong and how it was fixed. The exact prompts given to the AI agents are in [`docs/prompts.md`](docs/prompts.md). The scripts are in [`scripts/`](scripts/) and every intermediate result is in [`data/`](data/).

The pipeline was run by Claude Opus (Anthropic) in Claude Code:
- the writing work was handed to Claude Haiku agents;
- the checking to Claude Sonnet agents;
- a final independent review to OpenAI GPT 6.2.

Everything a model produced went through deterministic checks in Python before reaching the deck.

---

## 1. Inputs

| Source | Used for |
|---|---|
| [Spoonfed Chinese (formatted)](https://ankiweb.net/shared/info/1271086873) | 7,335 sentences, pinyin, English, native recordings, order |
| [Original Spoonfed deck](https://ankiweb.net/shared/info/1307319045) | 2,666 recordings missing from the formatted upload |
| [Tclack88's errata](https://github.com/Tclack88/misc-analysis/blob/main/mandarin_frequency_analysis/chinese_anki_backup/spoonfed_chinese_deck_corrections.txt) | Known errors in the original deck |
| [Jlab's beginner course](https://ankiweb.net/shared/info/1356809190) | Model for the back of the card. It was analysed card by card (prompt in `docs/prompts.md`). |
| [Remembering the Hanzi 1](https://ankiweb.net/shared/info/1194509647) | 1,500 character cards (withdrawn Hanzi edition) |
| [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) | Character decompositions, for ordering components (withdrawn Hanzi edition) |
| HSK 3.0 word lists, [wordfreq](https://github.com/rspeer/wordfreq) | Coverage targets and frequency ranks |
| [Chinese Grammar Wiki](https://resources.allsetlearning.com/chinese/grammar/) | "Learn more" links (linked, not copied) |
| [Lapis Chinese](https://github.com/caocaochan/LapisChinese) v1.0.8 | Card design (GPL-3.0) |

## 2. Fixing the source

**Pinyin** ([`scripts/pyfix.py`](scripts/pyfix.py), [`scripts/targetfix.py`](scripts/targetfix.py))
- The two systematic errors in Spoonfed are:
  - 得 written *děi* where it is the complement marker *de*;
  - measure-word 只 written *zhǐ* where it is *zhī*.
- A first version also "fixed" de/dé and over-corrected. It was restricted to the two cases above, with exceptions such as 种瓜得瓜.
- Result: 39 fixes, plus 2 found by the external review (拿着 *ná zháo* → *názhe*; 法语 *fayǔ* → *Fǎyǔ*).
- After the review, the whole deck was scanned for the same two error patterns. No more were found.
- Every fix is noted on its card, with the old value.

**Errata** ([`scripts/errata.py`](scripts/errata.py))
- Each of Tclack88's entries was matched to its note and sorted into one of four groups:
  - **translation complaints:** all made moot by the new translations;
  - **pinyin:** 16, applied;
  - **text:** 3, applied (不祥, 计划, 三十一日);
  - **audio remarks:** kept as a note on the card unless that recording was replaced anyway.

**Audio**
- Missing recordings were restored from the original deck.
- Cut-off or mismatched recordings were found by running speech recognition (Gemini) against the sentence text. They were replaced with neural TTS, and the original is kept in `AudioOriginal`.
- Everything was transcoded to Opus (.ogg) with ffmpeg.

## 3. Ordering and frequency injection

**Problem.** Spoonfed's order is a good i+1 progression, but it misses many common words and reaches others very late.

**Targets.** Every HSK 1–3 word, plus top-2,000 wordfreq words, that appears too late or never.

**Writing.** Five Claude Haiku agents (medium effort) wrote 2–4 candidate sentences per target word, with only HSK 1–2 vocabulary around it. Prompt and rules: `docs/prompts.md`.

**Filtering** (automatic):
- pinyin must align one syllable per character;
- length limit;
- duplicates removed;
- the sentence must be i+1 at its slot, meaning every other word already known at that point.

A second round refilled the words whose candidates were all rejected.

**Placement** ([`scripts/place.py`](scripts/place.py))
- Each sentence is spliced in at the earliest slot where it is i+1, near the position its frequency calls for.
- Injected sentences are spaced apart so they don't bunch up.
- Many target words get more than one sentence, so they are seen again soon after.

**Travel phrases.** 80 travel and directions phrases (written and checked by hand in [`data/travel.txt`](data/travel.txt)) at sentences 500–1,000.

**Audio.** Microsoft Edge neural TTS, alternating Xiaoxiao (female) and Yunxi (male) by position, at −8% speed ([`scripts/tts_inject.py`](scripts/tts_inject.py)).

**Result**
- 1,378 injected and 80 travel sentences, so 8,792 sentences in total.
- HSK 1–3: 99% of words by sentence 5,000 and 100% by the end, counting a word when it appears in a sentence.

## 4. Tone colours and sandhi ([`scripts/tones.py`](scripts/tones.py))

- **Alignment.** Each character is aligned to its syllable in the card's own pinyin, so the colours follow the deck's (corrected) pinyin rather than a dictionary guess.
- **Colour.** Each character gets its citation-tone colour (Dummitt / Chinese Support Redux palette).
- **Sandhi.** Spoken tones are computed:
  - 3-3 sandhi;
  - 一 and 不 changes.
- Where a spoken tone differs from the citation tone, the syllable is underlined in the spoken tone's colour. A dashed underline marks optional sandhi in long 3rd-tone chains.

## 5. Grammar detection and tiers

**Detector** ([`scripts/grammar.py`](scripts/grammar.py))
- 95 grammar points at HSK 1–4 level.
- Signals used:
  - jieba POS tags;
  - the sentence's own aligned pinyin, to tell 了 le/liǎo, 得 de/dé/děi, 着 zhe/zháo, 过 guò/guo, 还 hái/huán and 只 zhǐ/zhī apart;
  - lists of lexicalised exceptions (只好, 最好, 差不多 …).
- **Tuning.** Rules were tightened against hand-checked samples to cut false positives. Examples:
  - 过 counts as the aspect marker only when it isn't lexical (过来, 过去) or a main verb;
  - 对 as a preposition requires a following object, so not 对了 or 对吗;
  - 只 is not "only" after a numeral;
  - 没有…那么 must have an adjective after it;
  - 先 is not counted inside 先生.

**Tiers** ([`scripts/tiers.py`](scripts/tiers.py)). Each sentence is classified in deck order:

| Tier | Rule | Back of card | Count |
|---|---|---|---:|
| **F** (full) | The sentence uses a grammar point explained fewer than 2 times so far, or brings ≥ 2 new words | Translation, glosses for new words, grammar note (*structure + this sentence + formula*), Chinese Grammar Wiki link | 913 |
| **S** (short) | Everything else | Translation, plus *Phrase / Meaning / Nuance* for the new word if there is one | 7,923 |

By the end, 91 of the 95 grammar points have been explained, 89 of them twice. The other 4 are rare in the sentences.

**Grammar Wiki links** ([`scripts/cgw.py`](scripts/cgw.py), [`data/links.json`](data/links.json))
- All 95 points are mapped to permanent AllSet Learning page codes.
- 不是…而是 has no page of its own, so it links to the AllSet page that covers it (ASGMX0ZS).

## 6. Translations and notes

**Format design.** A Sonnet agent studied the first 100 and a random 100 cards of the Jlab deck, and proposed the Chinese equivalent. A planning agent (Opus) turned that into the job design.

**Writing.**
- 28 jobs of about 315 sentences each, written by **exactly five Claude Haiku agents at medium effort**.
- Each agent saw **only the Hanzi**, never the old English translation, so the old translation's mistakes weren't copied. Each line also carried hints:
  - the tier;
  - the new words;
  - the grammar label to explain.
- Line format: `#id F/S hanzi +word ~label`.
- Output used a compact tagged format:
  - `T` translation;
  - `L` literal;
  - `W 词=meaning | …` glosses;
  - `G` grammar note;
  - `N` nuance.
- The full brief with worked examples is [`docs/remarks_brief.md`](docs/remarks_brief.md).

**Validation** ([`scripts/remarks.py`](scripts/remarks.py) `check`). Every line was parsed strictly:
- all tags well-formed;
- every glossed word actually in the sentence;
- Tier F with a grammar hint must have a `G`;
- no empty translation.
- Failures were sent back for rewriting. In the end 8,836 of 8,836 were valid.

**Drift audit** ([`scripts/audit.py`](scripts/audit.py)). This compared glosses against the sentence and against its neighbours.
- It caught one place where an agent's output had slipped by one line at a file split (#1047 contained #1050's notes).
- That was fixed by hand, together with five other hand fixes.

**Rendering.**
- Glossed words are tone-coloured from the sentence's own alignment.
- Words implied but not said in Chinese are shown in [brackets] in a lighter weight.
- Chinese inside notes gets ruby pinyin from the sentence's own pinyin, or pypinyin when the word isn't in the sentence.

## 7. Quality assurance

**First random sample.** A 100-card random sample was checked by hand. It found one real mistranslation and one invented cross-reference. That suggested systematic risk, so a full QA pass was set up.

**Translation QA, first attempt (Sonnet).** Several chunks came back "no issues" suspiciously fast. The method was changed.

**Translation QA, second attempt (Sonnet)** ([`docs/qa_brief.md`](docs/qa_brief.md), [`scripts/qa_apply.py`](scripts/qa_apply.py))
- Smaller chunks (30), with a verdict demanded for every line.
- **Canaries.** 120 deliberate errors were planted across the chunks:
  - flipped negation;
  - swapped subject and object;
  - changed number;
  - changed time;
  - a translation shifted from the next line.
- The reviewers caught **119 / 120**, which shows they were actually reading.
- **Real flags.** 36 real flags were raised, each reviewed by hand:
  - 35 applied as written or adjusted;
  - 1 rejected.
- **Manual overrides** are in [`data/manual.json`](data/manual.json).

**Notes QA (Sonnet)** ([`docs/qa_notes_brief.md`](docs/qa_notes_brief.md))
- Grammar notes and nuances got their own pass, because the translation QA had only covered translations and glosses.
- 6 fixes.

**Fix layering.** The build layers the fixes in this order: `remarks.json` → `qa_fixes.json` → `target_fixes.json`. Each layer is a plain JSON diff you can audit.

## 8. External review (OpenAI GPT 6.2 "Sol")

The finished deck went to a model from a different vendor, to avoid one model family grading its own work. It received:
- 80 random notes;
- the templates;
- a rendered card;
- the description.

| Area | Score |
|---|---:|
| Translation accuracy | 8.5 |
| Pinyin and tone accuracy | 7.5 |
| Remarks usefulness | 7.0 |
| Card design / UX | 8.0 |
| Ordering / pedagogy | 7.5 |
| Description / docs | 6.5 |
| Publish-readiness | 5.0 (redistribution rights, see README) |
| **Overall** | **7.1 / 10** |

**Fixed after the review** ([`scripts/targetfix.py`](scripts/targetfix.py))
- **Pinyin:** 拿着 and 法语 corrected; *Tiān'ānmén Guǎngchǎng* and *Běijīng Shì* capitalised.
- **Notes rewritten:**
  - 的话 → 话 ("words", with 我说的 as the modifier);
  - 累坏 ("worn out", 坏 as an intensifier);
  - 伯父 ("father's older brother");
  - a usage note on 根据…显示.
- **Rewritten sentence:** 他很聪明，另一方面，他也很努力 became the idiomatic 他一方面很聪明，另一方面也很努力, re-recorded.
- **New translation:** 直播 → "live broadcast of a soccer match".
- **Bold targets:**
  - an injected sentence now always bolds the word it was added to teach;
  - a leading measure word is no longer bolded (朵玫瑰 → 玫瑰).
- **Missing glosses:** each added sentence glosses its target word where that word first appears. 59 glosses were added. The reviewer also flagged cases like 读者 at sentence 2,338, but those turned out to be second encounters, already glossed earlier.
- **Description:** the coverage claims now say what is counted (sentences, not Anki cards; HSK 3.0 lists), and that cards with nothing new get only a translation.
- **Pinyin in glosses:** syllable-boundary apostrophes (tiān’ānmén).

**Not done:**
- **Relicensing or replacing the Heisig mnemonics and Spoonfed audio:** see *Rights* in the README.
- **Testing in the Anki apps:** cards were checked by rendering them in a browser preview, not in Anki desktop, AnkiMobile or AnkiDroid.
- **A text-only cue for sandhi**, besides the coloured underline.

## 9. Card design (Lapis fork)

**Base.** [Lapis Chinese](https://github.com/caocaochan/LapisChinese) v1.0.8, caocaochan's Mandarin port of [Lapis](https://github.com/donkuri/lapis). It already provides:
- Chinese fonts;
- `lang="zh-Hans"`;
- pinyin tone colouring;
- simplified/traditional conversion through OpenCC.

**Changes** ([`scripts/templates.py`](scripts/templates.py)):
- a *Listening* front with audio only;
- on the back:
  - the sentence pinyin, with sandhi underlines;
  - a tone legend;
- tone colours switched to this deck's palette;
- the remarks in Lapis' definition panel;
- the note's key word as the Lapis headword (`Expression` and `ExpressionReading`), bolded in the sentence. The key word is chosen in this order:
  1. the word an injected sentence was added to teach;
  2. otherwise the first glossed word;
  3. otherwise the first new word;
  4. otherwise the rarest word;
- `FreqSort` filled with that word's wordfreq rank;
- notes and source in Lapis' *Misc. info*.

All of these templates are GPL-3.0.

## 10. Build and verification

**Build.** [`scripts/build.py`](scripts/build.py) builds the deck with the official `anki` Python package:
- note types;
- an options preset (*gather: lowest position*, *sort: order gathered*);
- card positions in the exact order;
- stable GUIDs, so later updates import cleanly;
- export as a legacy `.apkg`.

**Verification.** [`scripts/verify.py`](scripts/verify.py) re-imports each package into a fresh collection and checks:
- the note count;
- that every `[sound:]` reference exists in the media;
- that all audio is `.ogg`;
- the first cards in order.

The deck passes with 0 missing media.

## 11. Coverage measurement

Measured on the final order ([README table](README.md#what-youll-know-and-when)):
- **Words:** jieba segmentation.
- **HSK:** a word counts if it occurs anywhere in the sentences so far.
- **Text coverage:** the share of wordfreq's Chinese frequency mass (top 50,000 words) covered by words seen.

These are upper-bound "you've met it" numbers, not "you've mastered it" numbers.

---

## 12. Hanzi edition (withdrawn, being reworked)

**Withdrawn** because its *Remembering the Hanzi* ordering does not teach components first: 你, for example, came before the 亻 "person" component was introduced. It is being reworked to teach components first, in the style of jpdb's kanji system.

What was built:
- 1,500 *Remembering the Traditional Hanzi 1* character cards, each placed just before the first sentence that uses its character;
- Make Me a Hanzi decompositions, used to order components;
- a *Reading* card per sentence (plain Hanzi, then sound and meaning), so each sentence had two cards: 19,084 cards in total;
- RTH keyword chips on the sentence back.

---

## 13. v1.1.0 Contextual Breakdown Rewrite (Gemini Helium + Neon QA)

An audit of the v1.0 `data/remarks.json` uncovered two structural issues concentrated at the start of the deck:
1. **Writer #1 drift on cards `#0–1,979` (`j01`–`j06`):** Claude Haiku Writer #1 dropped compound `(char + char)` breakdowns to **10.1%** on cards `#0–499` and **1.3%** on `#500–1,979` (compared with **96.4%** on `#1,980–8,835` written by Writers #2–#5), wrote **0/500** `L` literal lines, and wrote **0/500** `N` nuance notes.
2. **Binary "seen once = mastered" cutoff:** [`scripts/tiers.py`](scripts/tiers.py) previously added every word to `seen_w` after a single appearance, leaving **34.0%** (`170/500`) of the first 500 cards with zero word glosses and abandoning newly met words before learners could acquire them.

### Changes in v1.1.0

- **Smooth acquisition fading ([`scripts/tiers.py`](scripts/tiers.py)):** Replaced binary `seen_w` with per-word encounter counts and recency gaps:
  - `+new` (1st encounter), `^acquiring` (2nd–5th encounter), `?rusty` (6th–10th encounter unseen for ≥150 sentences).
  - **All first 500 cards (`#0–499`) are Tier `F` (full explanations):** `#0–249` (`foundation`) breaks down 100% of Hanzi characters left-to-right matching the audio; `#250–499` (`early_full`) gives full explanations on every card while high-frequency basics (≥15–20 exposures) gently fade out; `#500–1,979` (`mid`) and `#1,980+` (`late`) fade smoothly as words are acquired.
- **Contextual rendering & CSS ([`scripts/remarks.py`](scripts/remarks.py), [`scripts/templates.py`](scripts/templates.py), [`scripts/build.py`](scripts/build.py)):**
  - Sentence-order breakdown list (`div.r-gl`) renders for all Tier `F` cards and any card with ≥2 glossed chunks or `L`/`G` (lifting Tier `S`'s 2-word truncation).
  - Brand-new words carry a subtle `new` badge (`r-is-new`), while repeated high-frequency context words on early foundation cards sit slightly dimmed (`r-ctx`) so focus stays clear.
  - Headword selection (`pick_target`) prioritizes corrected Helium word boundaries over `jieba` merges (e.g., `话` instead of `的话`, `关上` instead of `关上灯`) and falls back to acquiring/rusty words before rarest word.
- **Gemini Helium parallel rewrite ([`scripts/helium_pipeline.py`](scripts/helium_pipeline.py), [`docs/remarks_helium_brief.md`](docs/remarks_helium_brief.md)):**
  - **3,707 cards** rewritten across 35 chunks (`h01–h10` for `#0–499`, `h11–h25` for `#500–1,979`, `h26–h35` for 1,727 late-deck gap cards in `#1,980–8,835` that previously had empty `W` despite acquiring/rusty hints or unsplit compounds).
  - Existing QA'd `T` translations were passed as locked anchors alongside aligned pinyin and existing `G0` notes, paired with an explicit **English-vs-Mandarin nuance guardrail** so one-word English glosses don't mislead beginners.
  - Strict deterministic validator (`validate_helium`) enforced 100% Hanzi coverage on `#0–249`, zero empty `W` on `#0–499`, verbatim substring checks, compound decomposition (with an atomic/proper-noun whitelist to avoid fake folk etymologies), zero pinyin in `W`, zero markup, and zero invented card cross-references: **3,707 / 3,707 passed (100%)**.
- **Canary-tested Gemini Neon QA & personal inspection ([`docs/qa_helium_brief.md`](docs/qa_helium_brief.md)):**
  - Audited **100% of cards `#0–499`** (`q01–q05`, 5 × 100 cards, 15 planted canaries) + a **100-card stratified random sample from `#500–8,835`** (`q06`, 5 planted canaries).
  - **Canaries caught:** **20 / 20 (100%)**.
  - **Real flags caught & fixed:** 5 by Neon QA (`#138` `准备` etymology, `#165` `不太难`/`不是很难` vs `不很难`, `#232` `以前的那个他` formula, `#298` `做老师` validity, `#691` `在/住在` formula typo) + 1 by heuristic audit (`#1243` restored `"The impact of"` in `T`), plus a 32-card direct random-sample inspection across all bands.
- **Result (before → after):**

| Band | Zero-gloss (`0-W`) | Multi-char `(a+b)` breakdown | Literal (`L`) | Nuance (`N`) | Avg glosses/card |
|---|---:|---:|---:|---:|---:|
| `#0–249` (`foundation`) | 31% → **0.0%** | 11% → **90.9%** | 0% → **92.8%** | 0% → **96.0%** | 0.7 → **4.71** |
| `#250–499` (`early_full`) | 37% → **0.0%** | 3% → **94.0%** | 0% → **94.0%** | 0% → **98.4%** | 0.7 → **4.27** |
| `#500–1,979` (`mid`) | 37% → **0.0%** | 1.3% → **95.4%** | 0.1% → **88.9%** | 0.2% → **97.4%** | 0.7 → **3.29** |
| `#1,980–8,835` (`late`) | 25% → **2.7%** | 96.4% → **97.9%** | 0% → **12.9%** | 9.7% → **33.9%** | 0.9 → **1.61** |

- **GUID-preserving full & no-media `.apkg` exports ([`scripts/update_apkg.py`](scripts/update_apkg.py)):** Patches the v1.0.1 collection in-place (preserving 100% of note GUIDs, audio media, and card order) and exports both `Spoonfed_Chinese_Enhanced_Audio.apkg` (full) and `Spoonfed_Chinese_Enhanced_Audio_NoMedia.apkg` (no-media update package for existing learners). Verified by fresh import AND by simulating an in-place upgrade over v1.0.1 with active review scheduling.

