"""Gemini Helium contextual-breakdown rewrite pipeline.

Commands:
  prep <jobs_dir>      -> generate h01..h10 (0..499), h11..h25 (500..1979), h26..h35 (late gaps)
  check <jobs_dir>     -> run strict validate_helium on all h*.out*.txt and emit retry list
  merge <jobs_dir>     -> layer validated Helium outputs into data/remarks.json (preserving
                          all non-rewritten late entries and pruning superseded qa/target diffs)
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import remarks  # noqa: E402


def find_late_gaps(M, T, R_eff):
    gap_ids = []
    for i in range(1980, len(M)):
        r = R_eff.get(str(i), {})
        t = T[i]
        ws = r.get("W", [])
        needs = False
        if not ws and (t.get("new") or t.get("acquiring") or t.get("rusty")):
            needs = True
        else:
            for w, g in ws:
                wh = remarks._han_only(w)
                if len(wh) >= 2 and wh not in remarks.TRUE_ATOMIC and not remarks._is_reduplication(wh):
                    if not ((wh.endswith("子") and len(wh) == 2) or (wh.endswith("儿") and len(wh) == 2)):
                        if not (
                            ("+" in g and "(" in g)
                            or ("lit." in g.lower())
                            or ("indivisible" in g.lower())
                            or ("phonetic" in g.lower())
                            or ("loanword" in g.lower())
                            or ("proper noun" in g.lower())
                        ):
                            needs = True
                            break
        if needs:
            gap_ids.append(i)
    return gap_ids


def cmd_prep(jdir):
    os.makedirs(jdir, exist_ok=True)
    M = remarks.load_merged()
    T = remarks.load_tiers()
    R_eff = remarks.load_effective_remarks()

    for k in range(10):
        lo, hi = k * 50, (k + 1) * 50
        lines = [remarks.format_helium_line(i, M[i], T[i], R_eff.get(str(i))) for i in range(lo, hi)]
        open(os.path.join(jdir, f"h{k+1:02d}.in.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")

    mid_ids = list(range(500, 1980))
    n_mid = 15
    sz = (len(mid_ids) + n_mid - 1) // n_mid
    for k in range(n_mid):
        sub = mid_ids[k * sz : (k + 1) * sz]
        lines = [remarks.format_helium_line(i, M[i], T[i], R_eff.get(str(i))) for i in sub]
        open(os.path.join(jdir, f"h{11+k:02d}.in.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")

    gap_ids = find_late_gaps(M, T, R_eff)
    n_late = 10
    lsz = (len(gap_ids) + n_late - 1) // n_late
    for k in range(n_late):
        sub = gap_ids[k * lsz : (k + 1) * lsz]
        lines = [remarks.format_helium_line(i, M[i], T[i], R_eff.get(str(i))) for i in sub]
        open(os.path.join(jdir, f"h{26+k:02d}.in.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    print(f"Prepared h01..h35 in {jdir} (500 early + 1480 mid + {len(gap_ids)} late gaps)")


def load_outputs(jdir):
    all_recs = {}
    for path in sorted(glob.glob(os.path.join(jdir, "h*.out*.txt")) + glob.glob(os.path.join(jdir, "retry*.out*.txt"))):
        all_recs.update(remarks.parse(open(path, encoding="utf8").read()))
    return all_recs


def cmd_check(jdir):
    M = remarks.load_merged()
    T = remarks.load_tiers()
    R_eff = remarks.load_effective_remarks()
    recs = load_outputs(jdir)

    tot = ok = 0
    bad_ids = []
    for path in sorted(glob.glob(os.path.join(jdir, "h*.in.txt"))):
        name = os.path.basename(path)[:3]
        in_ids = [int(l.split()[0][1:]) for l in open(path, encoding="utf8") if l.startswith("#")]
        if not any(i in recs for i in in_ids):
            print(f"{name}: pending ({len(in_ids)} cards)")
            continue
        bad = []
        for i in in_ids:
            r = dict(recs[i]) if i in recs else None
            if r:
                r["tier"] = T[i]["tier"]
            e = remarks.validate_helium(i, M[i], T[i], r)
            if e:
                bad.append((i, e))
                bad_ids.append(i)
        tot += len(in_ids)
        ok += len(in_ids) - len(bad)
        print(f"{name}: {len(in_ids)-len(bad)}/{len(in_ids)} ok, bad={len(bad)} {bad[:3]}")

    print(f"\nSUMMARY: {ok}/{tot} passed ({ok/max(tot,1):.2%}), total bad={len(bad_ids)}")
    if bad_ids:
        retry_path = os.path.join(jdir, "retry.in.txt")
        lines = [remarks.format_helium_line(i, M[i], T[i], R_eff.get(str(i))) for i in sorted(set(bad_ids))]
        open(retry_path, "w", encoding="utf8").write("\n".join(lines) + "\n")
        print(f"Wrote {len(lines)} retry lines to {retry_path}")


def cmd_merge(jdir):
    M = remarks.load_merged()
    T = remarks.load_tiers()
    R_eff = remarks.load_effective_remarks()
    recs = load_outputs(jdir)

    merged = {}
    rewritten_ids = set()
    for i in range(len(M)):
        key = str(i)
        if i in recs:
            r = dict(recs[i])
            r.pop("_order", None)
            r.pop("_junk", None)
            r["tier"] = T[i]["tier"]
            r["W"] = [[w, g] for w, g in r["W"]]
            errs = remarks.validate_helium(i, M[i], T[i], r)
            assert not errs, f"Refusing to merge invalid #{i}: {errs}"
            merged[key] = r
            rewritten_ids.add(key)
        else:
            r = dict(R_eff[key])
            r["tier"] = T[i]["tier"]
            merged[key] = r

    json.dump(merged, open("data/remarks.json", "w", encoding="utf8"), ensure_ascii=False)

    # Prune superseded pre-Helium entries from qa_fixes.json and target_fixes.json so build.py
    # never clobbers freshly rewritten records with older Haiku-era diffs.
    for fname in ("data/qa_fixes.json", "data/target_fixes.json"):
        if os.path.exists(fname):
            d = json.load(open(fname, encoding="utf8"))
            before = len(d)
            d = {k: v for k, v in d.items() if k not in rewritten_ids}
            json.dump(d, open(fname, "w", encoding="utf8"), ensure_ascii=False, indent=1)
            print(f"Pruned {fname}: {before} -> {len(d)} entries")

    print(f"Merged {len(merged)} total records ({len(rewritten_ids)} rewritten by Gemini Helium) -> data/remarks.json")


if __name__ == "__main__":
    cmd, jdir = sys.argv[1], sys.argv[2]
    if cmd == "prep":
        cmd_prep(jdir)
    elif cmd == "check":
        cmd_check(jdir)
    elif cmd == "merge":
        cmd_merge(jdir)
    else:
        raise SystemExit(f"Unknown command: {cmd}")
