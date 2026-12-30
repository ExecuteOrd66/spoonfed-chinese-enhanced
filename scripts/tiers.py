"""Tier & exposure classifier over the merged deck order.

Tracks per-word encounter counts and recency gaps so explanations fade smoothly
as words are actually acquired rather than dropping after a single exposure:
  - band 'foundation' (0..249): full sentence-order contextual breakdown
  - band 'early_full' (250..499): full explanations on every card, basics gently fade
  - band 'mid'        (500..1979): smooth acquisition fade (+new, ^acquiring, ?rusty)
  - band 'late'       (1980..end): targeted contextual gaps & new/acquiring words
Tier F (full explanation) covers all first 500 cards, plus any later sentence with
a grammar point explained < 2 times so far or >= 2 brand-new real words.
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import grammar  # noqa: E402
import jieba.posseg as pseg  # noqa: E402

HAN = re.compile(r"[\u4e00-\u9fff]")
SKIP_POS = ("nr", "m", "x", "eng")
FULL_PREFIX_CUTOFF = 500
FOUNDATION_CUTOFF = 250
ACQUIRING_MAX = 4        # prior encounters 1..4 -> 2nd..5th sighting
RUSTY_MAX = 9            # prior encounters 5..9 with gap >= RUSTY_GAP -> refresher
RUSTY_GAP = 150


def _resolve(primary, fallback):
    return primary if os.path.exists(primary) else fallback


def main():
    merged_path = _resolve("inject/merged.json", "data/merged.json")
    out_path = "translate/tiers.json" if os.path.isdir("translate") else "data/tiers.json"
    M = json.load(open(merged_path, encoding="utf8"))

    seen_w = set()
    seen_count = collections.Counter()
    last_seen = {}
    gcount = collections.Counter()
    out = []

    for i, s in enumerate(M):
        plain = re.sub(r"\s+", "", s["hanzi"])
        toks = [(w, f) for w, f in pseg.lcut(plain, HMM=False) if HAN.search(w)]
        new = []
        acquiring = []
        rusty = []
        counts = {}
        seen_in_sent = set()

        for w, f in toks:
            if w in seen_in_sent:
                continue
            seen_in_sent.add(w)
            c = seen_count[w]
            counts[w] = c
            if f.startswith(SKIP_POS):
                continue
            if c == 0:
                new.append(w)
            elif c <= ACQUIRING_MAX:
                acquiring.append(w)
            elif c <= RUSTY_MAX and (i - last_seen.get(w, -9999)) >= RUSTY_GAP:
                rusty.append(w)

        real_new = [w for w in new if not (len(w) >= 2 and all(ch in seen_w for ch in w))]
        for w in seen_in_sent:
            seen_w.add(w)
            seen_count[w] += 1
            last_seen[w] = i

        g = grammar.detect(s["hanzi"], s["pinyin"])
        explain = sorted(x for x in g if gcount[x] < 2)
        for x in explain:
            gcount[x] += 1

        band = (
            "foundation" if i < FOUNDATION_CUTOFF else
            "early_full" if i < FULL_PREFIX_CUTOFF else
            "mid" if i < 1980 else
            "late"
        )
        if i < FULL_PREFIX_CUTOFF:
            tier = "F"
            why = "grammar" if explain else ("multi-new" if len(real_new) >= 2 else "early-full")
        else:
            tier = "F" if explain or len(real_new) >= 2 else "S"
            why = "grammar" if explain else ("multi-new" if tier == "F" else "i+1")

        out.append({
            "i": i,
            "tier": tier,
            "band": band,
            "new": new,
            "acquiring": acquiring,
            "rusty": rusty,
            "counts": counts,
            "explain": [grammar.LABEL[x] for x in explain],
            "why": why,
        })

    json.dump(out, open(out_path, "w", encoding="utf8"), ensure_ascii=False)
    c = collections.Counter(o["tier"] for o in out)
    print("wrote", out_path, "total", len(out), dict(c), collections.Counter(o["why"] for o in out))
    for lo, hi in [(0, 250), (250, 500), (500, 1000), (1000, 1980), (1980, 5000), (5000, 9000)]:
        b = out[lo:hi]
        if not b:
            continue
        avg_new = sum(len(o["new"]) for o in b) / len(b)
        avg_acq = sum(len(o["acquiring"]) for o in b) / len(b)
        avg_rst = sum(len(o["rusty"]) for o in b) / len(b)
        print(f"{lo:>5}-{hi:<5} F {sum(o['tier']=='F' for o in b):4}  S {sum(o['tier']=='S' for o in b):4}  "
              f"avg +new:{avg_new:.2f} ^acq:{avg_acq:.2f} ?rst:{avg_rst:.2f}")
    print("never seen:", [k for k in grammar.LABEL if gcount[k] == 0])


if __name__ == "__main__":
    main()

