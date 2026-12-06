"""Tier classifier over the merged deck order.
Tier F (full explanation) if a detected grammar point has been explained < 2 times
so far, or the sentence introduces >= 2 new real words; otherwise Tier S (i+1)."""
import sys, json, re, collections
sys.path.insert(0, "scripts")
import grammar, jieba.posseg as pseg
HAN = re.compile(r"[\u4e00-\u9fff]")
SKIP_POS = ("nr", "m", "x", "eng")
M = json.load(open("inject/merged.json", encoding="utf8"))
seen_w = set(); seen_c = set(); gcount = collections.Counter(); out = []
for i, s in enumerate(M):
    plain = re.sub(r"\s+", "", s["hanzi"])
    toks = [(w, f) for w, f in pseg.lcut(plain, HMM=False) if HAN.search(w)]
    new = []
    for w, f in toks:
        if w in seen_w or w in new:
            continue
        if f.startswith(SKIP_POS):
            continue
        # transparent: every char already known as part of known words and word is a 2-char compound of known words
        new.append(w)
    real_new = [w for w in new if not (len(w) >= 2 and all(c in seen_w for c in w))]
    seen_w.update(w for w, _ in toks); seen_c.update(plain)
    g = grammar.detect(s["hanzi"], s["pinyin"])
    explain = sorted(x for x in g if gcount[x] < 2)
    for x in explain:
        gcount[x] += 1
    tier = "F" if explain or len(real_new) >= 2 else "S"
    out.append({"i": i, "tier": tier, "new": new, "explain": [grammar.LABEL[x] for x in explain],
                "why": "grammar" if explain else ("multi-new" if tier == "F" else "i+1")})
json.dump(out, open("translate/tiers.json", "w", encoding="utf8"), ensure_ascii=False)
c = collections.Counter(o["tier"] for o in out)
print("total", len(out), dict(c), collections.Counter(o["why"] for o in out))
for lo, hi in [(0, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 5000), (5000, 7000), (7000, 9000)]:
    b = out[lo:hi]
    print(f"{lo:>5}-{hi:<5} F {sum(o['tier']=='F' for o in b):4}  S {sum(o['tier']=='S' for o in b):4}  grammarF {sum(o['why']=='grammar' for o in b)}")
print("never seen:", [k for k in grammar.LABEL if gcount[k] == 0])
