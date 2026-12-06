"""Place injected sentences into the Spoonfed order.
Constraints: i+1 (all other words already known), frequency-based target slot,
spacing >= GAP original sentences between injected ones."""
import sys, json, re, collections
sys.path.insert(0, "scripts")
import jieba, tones
from wordfreq import top_n_list
jieba.setLogLevel(60)
H = re.compile(r"[\u4e00-\u9fff]")
GAP = 2
NAMES = {"小王", "小李", "小明"}

base = json.load(open("translate/sentences.json", encoding="utf8"))
cands = json.load(open("inject/candidates.json", encoding="utf8"))
T = json.load(open("inject/targets.json", encoding="utf8"))
rank = {w: i for i, w in enumerate(w for w in top_n_list("zh", 30000) if H.search(w))}
lvl = {m["w"]: m["lvl"] for m in T["missing"] + T["weak"]}
first_deck = {m["w"]: m["first"] for m in T["weak"]}

def toks(h):
    return [w for w in jieba.lcut(re.sub(r"[A-Za-z]+", "", h), HMM=False) if H.search(w)]

def norm_py(h, p):
    """citation tones for 一/不 (the card colouring computes the spoken tone)."""
    hz = tones.clean_field(h); chars = [c for c in hz if H.match(c)]
    pieces = tones.tokenize_pinyin(tones.clean_field(p))
    sidx = [k for k, x in enumerate(pieces) if x[0] == "syl"]
    mp, _ = tones.align(chars, [pieces[k][2] for k in sidx])
    fix = {}
    for i, c in enumerate(chars):
        if mp[i] is None: continue
        k = sidx[mp[i]]; surf = pieces[k][1]
        if c == "一" and pieces[k][2] == "yi": fix[k] = ("Yī" if surf[0].isupper() else "yī")
        if c == "不" and pieces[k][2] == "bu" and pieces[k][3] != 5: fix[k] = ("Bù" if surf[0].isupper() else "bù")
    return "".join(fix.get(k, x[1]) for k, x in enumerate(pieces)), mp

# first position (1-based, in base deck) at which each word is known
known_at = {}
for i, s in enumerate(base, 1):
    for w in toks(s["hanzi"]):
        known_at.setdefault(w, i)
chars_known_at = {}
for i, s in enumerate(base, 1):
    for c in s["hanzi"]:
        if H.match(c): chars_known_at.setdefault(c, i)

def earliest(h, target, extra_known):
    """earliest base position after which all words except target are known; None if impossible."""
    e = 0
    for w in toks(h):
        if w == target or (target in w) or w in NAMES: continue
        if w in extra_known: e = max(e, extra_known[w]); continue
        if w in known_at: e = max(e, known_at[w]); continue
        # unseen compound: accept if every char known (transparent) and it's very frequent
        if all(c in chars_known_at for c in w) and rank.get(w, 10**6) < 3000:
            e = max(e, max(chars_known_at[c] for c in w)); continue
        return None
    return e

# ---- target slots for missing words: per HSK level, ordered by frequency
ranges = {1: (60, 600), 2: (300, 1900), 3: (800, 3300)}
miss = [m["w"] for m in T["missing"]]
slot = {}
for L, (lo, hi) in ranges.items():
    ws = sorted([w for w in miss if lvl[w] == L], key=lambda w: rank.get(w, 10**6))
    for k, w in enumerate(ws):
        slot[w] = lo + (hi - lo) * k / max(1, len(ws) - 1)

R2 = [l.split("|")[0] for l in open("inject/gen_in_r2.txt", encoding="utf8") if l.strip()]
R2 = sorted([w for w in R2 if w not in slot], key=lambda w: rank.get(w, 10**6))
r2slot = {w: 500 + 3000 * k / max(1, len(R2) - 1) for k, w in enumerate(R2)}

by_word = collections.defaultdict(list)
for c in cands:
    if any("?" in d for d in c["pydiff"]):  # pinyin does not line up with the characters
        continue
    by_word[c["w"]].append(c)

placed, unplaced = [], []
injected_known = {}  # words introduced by injected sentences -> position
order_words = (sorted(miss, key=lambda w: slot[w]) + sorted(R2, key=lambda w: r2slot[w])
               + sorted(first_deck, key=lambda w: first_deck[w] or 99999))
for w in order_words:
    need = 2 if w in slot else 1
    if w in r2slot:
        need = 1
    opts = []
    for c in by_word.get(w, []):
        e = earliest(c["hanzi"], w[:-1] if w.endswith("儿") and len(w) > 2 else w, injected_known)
        if e is not None:
            opts.append((e, len(c["hanzi"]), c))
    opts.sort(key=lambda x: (x[0], x[1]))
    if len(opts) < need:
        unplaced.append((w, len(opts), need))
    for k, (e, _, c) in enumerate(opts[:need]):
        if w in slot:
            tgt = slot[w] + (60 * k)
        elif w in r2slot:
            tgt = r2slot[w]
        else:
            fd = first_deck[w] or 1
            tgt = min(fd + 40 + (hash(w) % 110), 7300)
        pos = max(tgt, e + 1)
        c2 = dict(c); c2["pinyin"], _ = norm_py(c["hanzi"], c["pinyin"])
        placed.append({"after": int(pos), "src": "inject", "w": w, **c2})
        if k == 0:
            injected_known[w] = int(pos)

# ---- travel phrases: evenly across 500-1000, simplest first
trav = []
for line in open("inject/travel.txt", encoding="utf8"):
    if not line.strip(): continue
    h, p, e = [x.strip() for x in line.rstrip("\n").split("|")]
    unknown = [w for w in toks(h) if w not in known_at or known_at[w] > 1000]
    trav.append((len(unknown), len(h), h, p, e))
trav.sort()
for k, (_, _, h, p, e) in enumerate(trav):
    pp, _ = norm_py(h, p)
    placed.append({"after": int(500 + 500 * k / len(trav)), "src": "travel", "w": "", "hanzi": h, "pinyin": pp, "english": e})

# ---- spacing: at least GAP original sentences between injected ones
placed.sort(key=lambda x: (x["after"], x["src"] != "travel"))
last = -10**9
for x in placed:
    if x["after"] - last < GAP:
        x["after"] = last + GAP
    last = x["after"]

# ---- merge
merged = []
pi = 0
for i, s in enumerate(base, 1):
    merged.append({"src": "spoonfed", **s})
    while pi < len(placed) and placed[pi]["after"] <= i:
        merged.append(placed[pi]); pi += 1
merged.extend(placed[pi:])
json.dump(merged, open("inject/merged.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
c = collections.Counter(x["src"] for x in merged)
print("merged", len(merged), dict(c), "unplaced words", len(unplaced), unplaced[:20])
late = [x for x in placed if x["src"] == "inject" and x["w"] in slot and x["after"] > 5000]
print("missing-word sentences placed after 5000:", len(late), [x["w"] for x in late][:20])
print("max injected position", max(x["after"] for x in placed))
