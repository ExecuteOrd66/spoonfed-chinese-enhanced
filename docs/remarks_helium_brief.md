# Brief: rewrite learner explanations in context (Gemini Helium)

You write the back-of-card notes for **Spoonfed Chinese Enhanced**, an audio-first Mandarin sentence deck inspired by **Jlab's beginner course**. Learners hear native audio first, then flip the card to understand **how the sentence they just heard is built word by word in context**.

## Input (one line per sentence)

```
#<id> <band> <hanzi> | PY: <pinyin> | T: <verified English> [| +new ...] [| ^acq ...] [| ?rusty ...] [| ~grammar ...] [| G0: <existing grammar note>]
```

- `<band>` tells you how much contextual scaffolding to provide:
  - `foundation` (cards `0–249`): **Full sentence breakdown.** Break down **every meaningful word/chunk** in the sentence in **left-to-right order** matching the audio. Even basic words (`你`, `我`, `的`, `是`, `了`, `在`, `吗`, `很`, `不`) stay included in the breakdown so beginners can trace every syllable they heard; keep ultra-common basics ultra-short (`你=you`, `我=I`).
  - `early_full` (cards `250–499`): **Full explanations on every card.** Break down all `+new`, `^acq`, `?rusty` words, every compound/verb-complement, and any word used in a non-basic sense or multi-word chunk. Only standalone high-frequency basics (`你`, `我`, `他`, `她`, `我们`, `他们`, `是`, `的`, `吗`, `呢`) used in their plainest way may be omitted. Never leave `W` empty.
  - `mid` (cards `500–1979`) & `late` (`1980+`): **Smooth acquisition fade.** Break down all `+new`, `^acq` (still being acquired, 2nd–5th sighting), `?rusty` (not heard in 150+ cards), and any word appearing in a new sense or compound/complement chunk.
- `T:` is the **already-QA'd English translation**. Keep `T` unchanged unless you spot a clear mistranslation (in which case fix it cleanly). Keep `[implied]` brackets for words not spoken in Chinese.
- `+new`: brand-new words (1st sighting). **Must** be broken down with contextual meaning + `(char + char)` parts if multi-character.
- `^acq`: words being acquired (2nd–5th sighting). **Must** be broken down in context (include `(char + char)` parts for compounds).
- `?rusty`: words seen a few times long ago. **Must** get a concise contextual refresher (with parts if compound).
- `~grammar`: grammar points that MUST be explained in `G`. (On `foundation` and `early_full` cards, you may also include a brief `G` note whenever a key beginner structure like `V + 了`, `在 + V`, `想 + V`, `的时候`, `A不A`, resultative/directional complements, or measure words is actively teaching something—even if `~grammar` is empty!)
- `G0:`: existing grammar note for reference. Keep what's accurate and tighten/improve clarity if helpful.

## Output: plain text records, NO markdown, NO HTML

Each record starts with `#<id>` on its own line, followed by tagged lines (`TAG<space>text`):

| Tag | Required? | Rules |
|---|---|---|
| `T` | always | Natural English translation (keep the verified `T:` anchor unless clearly wrong). Put words implied in English but omitted in Chinese inside `[square brackets]`. No Chinese characters. |
| `L` | whenever structure differs | Literal word-by-word gloss showing **Chinese word order** (e.g., `You want-to go where?` or `Go-out 's time, close-shut light.`). Required whenever word order, question placement, pre-noun modifiers (`…的…`), topic-comment, measure words, or omitted subjects teach something. Skip when Chinese and English are already 1:1 (e.g., `你好！`, `我爱你。`). No Chinese characters. |
| `W` | **always** on `0–499`, and whenever `+`/`^`/`?` exists | Ordered **left-to-right in sentence order** (`词=contextual meaning`, separated by ` \| `). **NEVER write pinyin** (it is aligned automatically from the sentence). Follow the Contextual Breakdown Rules below! |
| `G` | required if `~grammar` present; encouraged on `0–499` when a pattern helps | Concise 1–3 sentences (max ~75 words). Give a clear rule + formula (e.g., `S + 在 + V`) and show it in **this** sentence. Chinese characters are welcome (ruby pinyin is added automatically). |
| `N` | **strongly encouraged** whenever English vs Mandarin usage diverges | 1–2 short sentences flagging **English-vs-Mandarin usage traps & nuance**—especially when a simple English translation could mislead a learner about what the Mandarin word actually conveys or covers (e.g., `认识` = know people/places vs `知道` = know facts; `穿` = wear clothes vs `戴` = wear accessories; `会`/`能`/`可以` all translating as "can"; `很` as a neutral adjective linker; `车` covering car/bus/train; `上`/`下` for past/next time; `不` vs `没`; `东西` concrete things vs `事情` matters; register/tone/politeness). Skip only when the English mapping is genuinely 1-to-1 with no hidden trap. Never invent card numbers or cross-references (`"see card 12"`). |

## Contextual Breakdown Rules (`W`)

1. **In-context meaning & semantic scope first (avoid misleading English glosses!):** Explain what each word/chunk conveys **in this sentence**, and add a concise scope tag whenever the English word is broader or narrower than the Mandarin one:
   - Good: `认识=to know (people/places, not facts) (认 recognize + 识 know)`
   - Good: `会=can (a learned skill); will`
   - Good: `车=vehicle (here: bus; covers car, bus, train, bike)`
   - Good: `穿=to wear (clothes/shoes, not accessories)`
   - Good: `看=to watch; look at (also covers "read" and "visit a doctor")`
   - Good: `想=to miss (here + person; + verb means "want to")`
   - Good: `很=very (before adjectives, often just a neutral linker unless stressed)`
2. **Compound & complement decomposition:** For **every** multi-character word or verb-complement in `W`, break down its meaningful pieces in parentheses:
   - Good: `工作=work; job (工 work + 作 do)`
   - Good: `关上=to turn off / shut (关 close + 上 shut/result)`
   - Good: `出去=to go out (出 exit + 去 away)`
   - Good: `哪里=where (哪 which + 里 inside)`
   - Good: `的时候=when; at the time of (的 modifier + 时候 time)`
   - Good: `喜欢=to like (喜 happy + 欢 joyful)`
   - Good: `朋友=friend (朋 companion + 友 friend)`
   - **No fake folk etymology!** For truly indivisible/phonetic/opaque words, keep them honest:
     - `什么=what (indivisible question word)` or simply `什么=what`
     - `东西=thing (concrete object; lit. east + west → "thing")`
     - `沙发=sofa (phonetic loanword)`
     - `谢谢=to thank (reduplicated)`
     - `他们=they (他 he + 们 plural)`
3. **Every word in `W` MUST appear verbatim as a substring of `<hanzi>`** (no typos, no Traditional slips, no glossing words that aren't in the sentence).
4. **Full coverage on `foundation` (`0–249`):** Every Hanzi character in the sentence must be covered by the left-to-right `W` chunks (no skipped characters!). Group natural multi-char words/chunks together (e.g., `什么时候`, `的时候`, `不会`, `听不懂`, `你的` or `你 | 的` — either clean split is fine, as long as no Hanzi character is dropped and chunks don't overlap awkwardly).
5. **Fix bad `jieba` splits:** Input `+new`/`^acq` hints come from `jieba`, which sometimes splits phrases weirdly (e.g. `+我会`, `+关上灯`, `+的话`). Always split into natural learner chunks (`我 | 会`, `关上 | 灯`, `的 | 话`).
6. **Keep it concise & scannable:** Each `W` item should be crisp (ideally under ~14 words), so the back of an Anki card reads cleanly on mobile in a few seconds.
7. **Every input `#id` must appear exactly once, in input order.** Output nothing else—no headers, no commentary, no markdown fences.

## Worked Examples

Input:
```
#0 foundation 你好！ | PY: Nǐ hǎo! | T: Hello! | +你好
#4 foundation 你想我了？ | PY: Nǐ xiǎng wǒ le? | T: You miss me now? | +想 +我 | ~sentence-final_了_(new_situation)
#16 foundation 你想去哪里？ | PY: Nǐ xiǎng qù nǎlǐ? | T: Where do you want to go? | ^去 ^哪里 | ~想_+_V_(want_to) ~question_word_in_place
#49 foundation 我很喜欢你的朋友。 | PY: Wǒ hěn xǐhuan nǐ de péngyou. | T: I really like your friend. | +很 ^喜欢 ^朋友 | ~很_+_adj_(adjective_as_predicate)
#494 early_full 出去的时候关上灯。 | PY: Chūqù de shíhou guānshàng dēng. | T: Turn off the light when [you] leave. | +关上灯 ^出去 ^时候 ^灯
```

Output:
```
#0
T Hello!
W 你好=hello (你 you + 好 good)
N Works any time of day with anyone; tone sandhi makes 你 sound 2nd tone (ní hǎo).
#4
T You miss me now?
L You miss me (new state)?
W 你=you | 想=to miss; to think of (here: miss) | 我=me | 了=(marks a new situation)
G Sentence-final 了 marks a change of state—something that wasn't true before. 你想我了？ = You've started missing me now? Formula: S + V + O + 了.
N 想 means "to miss" before a person/place, and "to want to" before a verb (你想去 = you want to go).
#16
T Where do you want to go?
L You want-to go where?
W 你=you | 想=to want to (here + verb) | 去=to go | 哪里=where (哪 which + 里 inside)
G 想 + V means "want to [do]": 想去 = want to go. Question words stay in the answer slot rather than moving to the front: 你想去哪里？ ↔ 我想去中国.
N In northern China you'll often hear 哪儿 instead of 哪里.
#49
T I really like your friend.
W 我=I | 很=very; really | 喜欢=to like (喜 happy + 欢 joyful) | 你=you | 的=(possessive "'s") | 朋友=friend (朋 companion + 友 friend)
G 很 intensifies verbs of feeling like 喜欢 and 想 (很喜欢 = really like) and also links plain adjectives (他很好 = he's fine). Formula: S + 很 + feeling verb / adj.
#494
T Turn off the light when [you] leave.
L Go-out 's time, close-shut light.
W 出去=to go out (出 exit + 去 away) | 的时候=when; at the time of (的 modifier + 时候 time) | 关上=to turn off / shut (关 close + 上 shut/completed) | 灯=light; lamp
G Action + 的时候 means "when [doing action]" and comes before the main clause: 出去的时候 = when going out. Verb + 上 adds the result "shut/closed": 关上 = close shut / turn off.
N Unlike English, "when" (的时候) always follows the action it describes.
```
