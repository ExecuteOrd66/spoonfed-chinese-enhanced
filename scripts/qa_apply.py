"""Collect Sonnet QA flags; `show` prints them with context; `apply [skip ids...]` writes translate/qa_fixes.json
which build.py layers over remarks.json."""
import json, re, sys, glob
M = json.load(open("inject/merged.json", encoding="utf8")); R = json.load(open("translate/remarks.json", encoding="utf8"))
fl = {}
seen_ids = set(); per_chunk = {}
for f in sorted(glob.glob("qa/r1/q*.out.txt")) + sorted(glob.glob("qa/c*.out*.txt")):
    ch = re.search(r"(c\d+|q\d+)", f).group(1)
    for line in open(f, encoding="utf8"):
        line = line.strip()
        mo = re.match(r"#(\d+)\s+ok", line)
        if mo:
            seen_ids.add(mo.group(1)); per_chunk.setdefault(ch, set()).add(mo.group(1)); continue
        m = re.match(r"#(\d+)\s+([TW])\s+(.*?)\s*(?://\s*(.*))?$", line)
        if m:
            seen_ids.add(m.group(1)); per_chunk.setdefault(ch, set()).add(m.group(1))
            if (m.group(2), m.group(3)) not in [(x[0], x[1]) for x in fl.get(m.group(1), [])]:
                fl.setdefault(m.group(1), []).append((m.group(2), m.group(3), m.group(4) or ""))
CAN = json.load(open("qa/canaries.json"))
caught = {c for c in CAN if c in fl}
if sys.argv[1] == "stats":
    for c in sorted(glob.glob("qa/c*.in.txt")):
        ch = re.search(r"(c\d+)", c).group(1)
        ids = [l.split()[0][1:] for l in open(c, encoding="utf8") if l.startswith("#")]
        got = per_chunk.get(ch, set()); cans = [i for i in ids if i in CAN]
        print(ch, f"verdicts {len(set(ids) & got)}/{len(ids)}", f"canaries {sum(i in caught for i in cans)}/{len(cans)}",
              f"real flags {sum(1 for i in ids if i in fl and i not in CAN)}")
    print("canaries caught", len(caught), "/", len(CAN))
    sys.exit()
for c in CAN:
    fl.pop(c, None)
if sys.argv[1] == "show":
    lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 10**9)
    print("flagged ids", len(fl))
    for k in sorted(fl, key=int)[lo:hi]:
        r = R[k]; m = M[int(k)]
        print(f"#{k} {m['hanzi']} | old: {m.get('english_old') or m.get('english')}\n   now T: {r['T']}  W: {r['W']}")
        for t, v, why in fl[k]:
            print(f"   -> {t} {v}   // {why}")
elif sys.argv[1] == "apply":
    MAN = json.load(open("qa/manual.json", encoding="utf8"))
    skip = set(sys.argv[2:]) | set(MAN["skip"]); out = {}
    for k, items in fl.items():
        if k in skip: continue
        r = dict(R[k]); r["W"] = [list(x) for x in r["W"]]
        t_done = False; w_done = set()
        for t, v, _ in items:
            if t == "T" and not t_done:
                r["T"] = v.split(" / ")[0].strip(); r.pop("L", None); t_done = True   # literal was built on the old reading
            elif t == "W":
                for part in v.split(" ; "):
                    w, _, g = part.partition("=")
                    w = w.strip()
                    if w in w_done: continue
                    w_done.add(w)
                    hit = [x for x in r["W"] if x[0] == w] or [x for x in r["W"] if x[0] in w or w in x[0]]
                    if hit:
                        hit[0][0], hit[0][1] = w, g.strip()
                    elif w:
                        r["W"].append([w, g.strip()])
        if k in MAN["T"]:
            r["T"] = MAN["T"][k]; r.pop("L", None)
        if k in MAN["W"]:
            r["W"] = MAN["W"][k]
        for f in ("G", "N"):
            if k in MAN.get(f, {}):
                r[f] = MAN[f][k]
        out[k] = r
    for k, v in MAN["T"].items():
        r = out.get(k) or dict(R[k]); r["T"] = v; r.pop("L", None); out[k] = r
    for k, v in MAN["W"].items():
        r = out.get(k) or dict(R[k]); r["W"] = v; out[k] = r
    for f in ("G", "N"):
        for k, v in MAN.get(f, {}).items():
            r = out.get(k) or dict(R[k])
            if v == "DELETE":
                r.pop(f, None)
            else:
                r[f] = v
            out[k] = r
    json.dump(out, open("translate/qa_fixes.json", "w", encoding="utf8"), ensure_ascii=False)
    print("fixes", len(out))
