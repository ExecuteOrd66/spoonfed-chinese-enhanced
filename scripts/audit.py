"""Heuristic audit of generated remarks vs. the Hanzi and the original (human) translation."""
import json, re, sys, collections
M = json.load(open("inject/merged.json", encoding="utf8"))
R = json.load(open("translate/remarks.json", encoding="utf8"))
NEG_ZH = re.compile(r"不|没|别|未|非|无|莫|否")
NEG_EN = re.compile(r"\b(not|no|never|nothing|nobody|none|neither|nor|without|can't|cannot|won't|don't|doesn't|didn't|isn't|aren't|wasn't|weren't|haven't|hasn't|hadn't|shouldn't|couldn't|wouldn't|mustn't|un\w+|in\w+|im\w+|dis\w+|\w+less|refuse\w*|fail\w*|lack\w*|deny|denies|denied|ban\w*|prohibit\w*|forbid\w*|avoid\w*|hardly|barely|only|stop\w*|quit)\b", re.I)
NUMW = {"一":1,"二":2,"两":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10}
STOP = set("a an the to of in on at for and or is are was were be been it its this that he she they we i you my your his her their our me him them us do does did have has had will would can could with as by from not no".split())
def words(s): return set(w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP and len(w) > 2)
def stem(w): return re.sub(r"(ing|ed|es|s|ly)$", "", w)
flags = collections.defaultdict(list)
for k, r in R.items():
    m = M[int(k)]; hz = m["hanzi"]; T = r.get("T", ""); old = m.get("english_old") or m.get("english") or ""
    allt = " ".join([r.get("T",""), r.get("L",""), r.get("G",""), r.get("N","")] + [b for _, b in r["W"]])
    if re.search(r"\b(card|cards|deck|above|below|earlier|previous|next sentence)\b|#\d+|\b\d{3,4}\b(?!\s*(yen|yuan|km|m|kg|people|years?|dollars?|meters?|%))", r.get("N","") + " " + r.get("G","")) and not re.search(r"\d{3,4}", hz):
        flags["reference/number not in sentence"].append(k)
    # negation: Chinese negated but English has no negative word at all (and old English had one)
    if NEG_ZH.search(re.sub(r"不过|不错|差不多|不得不|对不起|不久|不同|非常|无论|并非|没关系|不管|不断|不仅|不但|无法|不如|除非|莫名", "", hz)) and not NEG_EN.search(T) and NEG_EN.search(old):
        flags["negation dropped"].append(k)
    if not NEG_ZH.search(hz) and re.search(r"\b(not|never|n't)\b", T) and not re.search(r"\b(not|never|n't)\b", old) and old:
        flags["negation added"].append(k)
    # questions
    if re.search(r"[？?]\s*$", hz.strip()) and not "?" in T:
        flags["question lost"].append(k)
    # latin names / digits in hanzi must survive
    for tok in re.findall(r"[A-Za-z]{2,}|\d+", hz):
        if tok.lower() not in T.lower() and not (tok.isdigit() and tok in allt):
            flags["name/number missing"].append(k); break
    # low lexical overlap with the human translation (possible meaning drift)
    if old and m["src"] == "spoonfed":
        a = {stem(w) for w in words(T)}; b = {stem(w) for w in words(old)}
        if a and b and len(a & b) / max(1, min(len(a), len(b))) < 0.2 and len(b) >= 3:
            flags["low overlap with original translation"].append(k)
    # glossed words must occur in the sentence
    for w, _ in r["W"]:
        if w not in re.sub(r"\s+", "", hz):
            flags["gloss word not in sentence"].append(k); break
for f, ks in flags.items():
    print(f"{f}: {len(ks)}")
json.dump(flags, open("translate/audit_flags.json", "w", encoding="utf8"))
if len(sys.argv) > 1:
    f = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    import random; random.seed(1)
    for k in random.sample(flags[f], min(n, len(flags[f]))):
        m = M[int(k)]; print(f"#{k} {m['hanzi']} | new: {R[k]['T']} | old: {m.get('english_old')}")
