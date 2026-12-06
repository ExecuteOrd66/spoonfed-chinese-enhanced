# Brief: write learner notes for a Mandarin sentence deck

You write the back-of-card notes for a free beginner→intermediate Mandarin sentence deck (simplified Chinese). Learners study the sentences in order. Your notes replace a loose old translation, so **translation accuracy matters most**.

## Input (one line per sentence)

```
#<id> <tier> <hanzi> [+newword ...] [~grammar_point ...]
```

- `tier` is `F` (full note) or `S` (short note).
- `+word`: words this learner sees for the first time. They come from a word splitter, so a boundary can be wrong. If one is junk, gloss the real word that contains it instead.
- `~point`: grammar points that this card must explain. Underscores stand for spaces.

## Output: plain text records, no markdown, no HTML

Each record starts with `#<id>` on its own line, followed by tagged lines. A tag is one capital letter, then a space, then the text.

| Tag | Tier F | Tier S | Content |
|---|---|---|---|
| `T` | required | required | A natural, accurate English translation. Put words that are implied but not said in Chinese inside `[square brackets]`. One line, at most about 25 words. |
| `L` | optional | rare | A literal word-by-word rendering. Give it only when the Chinese word order or structure teaches something, for example `We climb-up (done) one [MW] steep-slope.` No Chinese characters. |
| `W` | required if there are + words | required if there is a + word | Glosses as `汉字=meaning`, separated by ` \| ` (space, pipe, space). For a compound, add the parts in parentheses, e.g. `陡坡=steep slope (陡 steep + 坡 slope)`. For a noun, add its measure word when useful, e.g. `MW 个`. **Do not write pinyin.** It is added automatically. Tier F: gloss each new word (5 at most). Tier S: gloss the one new word or phrase (2 at most). |
| `G` | required when there are ~ points | never | A short grammar explanation: 1–3 sentences, at most about 70 words. Name each `~` point, give the rule as a formula (e.g. `V + 了` or `A 比 B + adj`), and show it in this sentence. Chinese words may appear here. |
| `N` | optional | optional | Tier F: a short note on register, ambiguity, a common mistake or cultural context. Tier S: the **nuance** of the new word, i.e. how it differs from a near-synonym or when it is used, in 1 sentence. Skip it when nothing is worth saying. |

Rules:
1. Translate what the Chinese says, not what an old translation might have said. Keep names as written, e.g. Tom, 小王 → Xiao Wang.
2. Do not use Chinese characters in `T` or `L`.
3. If a sentence is a two-speaker dialogue (A … / B …), translate it as `A: … / B: …` in `T`.
4. Keep the tone friendly and concise. Do not pad. Do not explain grammar on Tier S lines.
5. Write every input id exactly once, in the same order. Output nothing else: no headers, no commentary.

## Examples

Input:
```
#0 S 你好！ +你好
#1 F 我们爬上了一个陡坡。 +爬上 +陡坡 ~V了_(completed_action) ~number_+_measure_word_+_noun
#2 S 他们差不多一样高。 +差不多
#3 F 你做了什么？ +做 +了 ~V了_(completed_action) ~question_word_in_place_(什么/谁/哪/怎么/为什么/几/多少)
#4 S 赵先生太骄傲了。
#5 F 他是我的老师。 +老师 ~的_(possessive_/_describing) ~是_(to_be)
#6 S 我听不懂。 +听不懂
```

Output:
```
#0
T Hello!
W 你好=hello (你 you + 好 good)
N Works any time of day and with anyone; among close friends a simple 嗨 or just the name is more common.
#1
T We climbed up a steep slope.
L We climb-up (done) one [MW] steep-slope.
W 爬上=to climb up (爬 climb + 上 up) | 陡坡=steep slope (陡 steep + 坡 slope)
G V + 了 marks a completed action: 爬上了 = climbed up. Between a number and a noun Chinese needs a measure word: 一 + 个 + 陡坡. 个 is the general one.
N 一个 often just means "a"; in speech the 一 is often dropped: 爬上了个陡坡.
#2
T They're almost the same height.
W 差不多=almost; about the same (lit. "differ not much")
N 差不多 can also stand alone as a reply: "more or less / close enough."
#3
T What did you do?
W 做=to do; to make | 了=(marks a completed action)
G V + 了 shows that the action is done: 做了 = did. Question words stay where the answer would go: 你做了什么? ↔ 你做了作业 (You did homework). There is no word-order flip as in English.
#4
T Mr. Zhao is far too proud.
#5
T He is my teacher.
W 老师=teacher (also a polite way to address teachers: 王老师)
G 是 links two nouns: A 是 B = A is B. 的 marks possession: 我的 = my. With close relations 的 is often dropped (我妈妈).
#6
T I can't understand [what I'm hearing].
W 听不懂=can't understand (by listening)
N 听不懂 means you heard it but did not understand it; 听不见 means you could not hear it at all.
```

## Procedure

1. Read this brief once.
2. For each job you are given: read `translate/jobs/<job>.in.txt` and write all its records to `translate/jobs/<job>.out.txt`, using a single Write call.
3. If the job is large, you may split it: write `<job>.out.txt` with the first half and `<job>.out2.txt` with the second half. Never skip ids.
4. When all your jobs are done, reply only with `done <job list>`.
