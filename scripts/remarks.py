"""RemarksBack pipeline.
  prep            -> translate/jobs/jNN.in.txt  (Hanzi + hints only)
  check [jNN..]   -> validate outputs, write translate/jobs/jNN.bad.txt for retries
  merge           -> translate/remarks.json  {merged index: parsed record}
  expand(rec,...) -> HTML for the RemarksBack field (used by build.py)
  sample N seed   -> print N random expanded records for QA
"""
import sys, os, re, json, glob, html, random
sys.path.insert(0, "scripts")
J = "translate/jobs"
HAN = re.compile(r"[\u4e00-\u9fff]")

def load_merged():
    return json.load(open("inject/merged.json", encoding="utf8"))

def prep():
    M = load_merged(); T = json.load(open("translate/tiers.json", encoding="utf8"))
    jobs, cur, w = [], [], 0
    for m, t in zip(M, T):
        hz = re.sub(r"\s+", " ", m["hanzi"]).strip()
        line = f"#{t['i']} {t['tier']} {hz}"
        if t["new"]:
            line += " " + " ".join("+" + x for x in t["new"][:6])
        if t["explain"]:
            line += " " + " ".join("~" + x.replace(" ", "_") for x in t["explain"])
        cur.append(line); w += 4 if t["tier"] == "F" else 1
        if w >= 420:
            jobs.append(cur); cur, w = [], 0
    if cur:
        jobs.append(cur)
    for k, j in enumerate(jobs, 1):
        open(f"{J}/j{k:02}.in.txt", "w", encoding="utf8").write("\n".join(j) + "\n")
    print(len(jobs), "jobs", [len(j) for j in jobs])

def parse(text):
    recs = {}; cur = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"^#(\d+)\b", line)
        if m:
            cur = {"W": [], "_order": []}; recs[int(m.group(1))] = cur; continue
        if cur is None:
            continue
        m = re.match(r"^([TLWGN])\s+(.*)$", line)
        if not m:
            cur.setdefault("_junk", []).append(line); continue
        k, v = m.group(1), m.group(2).strip()
        if k == "W":
            for part in v.split(" | "):
                if "=" in part:
                    a, b = part.split("=", 1); cur["W"].append((a.strip(), b.strip()))
                else:
                    cur.setdefault("_junk", []).append(part)
        elif k in cur:
            cur[k] += " " + v
        else:
            cur[k] = v
    return recs

def validate(i, tier, hanzi, hints_explain, r):
    errs = []
    if not r:
        return ["missing"]
    if not r.get("T"):
        errs.append("no T")
    for k in ("T", "L"):
        if r.get(k) and HAN.search(r[k]):
            errs.append(f"Chinese in {k}")
    if re.search(r"<[a-z/]|\*\*|`", json.dumps(r, ensure_ascii=False)):
        errs.append("markup")
    if tier == "F" and hints_explain and not r.get("G"):
        errs.append("no G")
    if tier == "S" and r.get("G"):
        r.pop("G")
    plain = re.sub(r"\s+", "", hanzi)
    for w, _ in r["W"]:
        if not HAN.search(w) or len(w) > 8:
            errs.append(f"bad W {w}")
    if len(r.get("T", "")) > 260:
        errs.append("T too long")
    if len(r.get("G", "")) > 700:
        errs.append("G too long")
    if r.get("_junk"):
        errs.append("junk lines")
    return errs

def inputs(path):
    out = {}
    for line in open(path, encoding="utf8"):
        m = re.match(r"#(\d+) ([FS]) (\S+(?: \S+)*?)((?: [+~]\S+)*)\s*$", line.rstrip("\n"))
        if m:
            out[int(m.group(1))] = (m.group(2), m.group(3), [x[1:].replace("_", " ") for x in m.group(4).split() if x.startswith("~")])
    return out

def check(names=None):
    files = sorted(glob.glob(f"{J}/j*.in.txt"))
    tot = bad = 0
    for f in files:
        name = os.path.basename(f)[:3]
        if names and name not in names:
            continue
        outs = sorted(glob.glob(f"{J}/{name}.out*.txt"))
        if not outs:
            continue
        recs = {}
        for o in outs:                      # later retry files override
            recs.update(parse(open(o, encoding="utf8").read()))
        ins = inputs(f); badl = []; errsum = {}
        for i, (tier, hz, ex) in ins.items():
            e = validate(i, tier, hz, ex, recs.get(i))
            if e:
                badl.append(i); errsum[i] = e
        tot += len(ins); bad += len(badl)
        lines = [l for l in open(f, encoding="utf8") if int(l[1:].split()[0]) in set(badl)]
        bp = f"{J}/{name}.bad.txt"
        if lines:
            open(bp, "w", encoding="utf8").write("".join(lines))
        elif os.path.exists(bp):
            os.remove(bp)
        print(name, len(ins), "bad", len(badl), list(errsum.items())[:4])
    print("total", tot, "bad", bad)

def merge():
    allr = {}
    for f in sorted(glob.glob(f"{J}/j*.in.txt")):
        name = os.path.basename(f)[:3]; recs = {}
        for o in sorted(glob.glob(f"{J}/{name}.out*.txt")):
            recs.update(parse(open(o, encoding="utf8").read()))
        for i, (tier, hz, ex) in inputs(f).items():
            r = recs.get(i)
            if r and not validate(i, tier, hz, ex, r):
                r.pop("_order", None); r["tier"] = tier; allr[i] = r
    json.dump(allr, open("translate/remarks.json", "w", encoding="utf8"), ensure_ascii=False)
    print("merged", len(allr))

# ---------------- expansion to HTML
def _esc(s):
    return html.escape(s, quote=False)


_HANRUN = re.compile(r"[㐀-鿿豈-﫿]+")


def _ruby(text, chars_info, plain):
    """Escape `text` and give every run of Hanzi tone-coloured ruby pinyin, so notes never show
    Chinese the learner can't read. Readings come from the sentence's own aligned pinyin when the
    run occurs in the sentence, else from pypinyin (phrase-aware)."""
    import tones
    out, last = [], 0
    s = text
    for mt in _HANRUN.finditer(s):
        out.append(_esc(s[last:mt.start()]))
        run = mt.group(0)
        syl = None
        k = plain.find(run) if plain else -1
        if k >= 0 and chars_info:
            han_idx = [n for n, c in enumerate(plain) if tones.HAN.match(c)]
            pos = {p: n for n, p in enumerate(han_idx)}
            syl = []
            for off in range(len(run)):
                n = pos.get(k + off)
                if n is None or n >= len(chars_info) or not chars_info[n][1]:
                    syl = None; break
                syl.append((chars_info[n][1].lower(), chars_info[n][2]))
        if syl is None:
            from pypinyin import pinyin, Style
            marks = [x[0] for x in pinyin(run, style=Style.TONE)]
            nums = [x[0] for x in pinyin(run, style=Style.TONE3, neutral_tone_with_five=True)]
            syl = [(m, n[-1] if n[-1].isdigit() else "5") for m, n in zip(marks, nums)]
        out.append("".join(f'<ruby class="t{t}">{_esc(ch)}<rt>{_esc(py)}</rt></ruby>' for ch, (py, t) in zip(run, syl)))
        last = mt.end()
    out.append(_esc(s[last:]))
    return "".join(out)


def _trans(t):
    # [implied] parts stay non-bold
    parts = re.split(r"(\[[^\]]*\])", t)
    return "".join(f'<span class="impl">{_esc(p)}</span>' if p.startswith("[") else (f"<b>{_esc(p)}</b>" if p.strip() else _esc(p)) for p in parts)

_VOWEL0 = set("aoeāáǎàōóǒòēéěè")


def _word_html(word, chars_info, plain):
    """Tone-coloured word + pinyin, taken from the sentence's aligned pinyin when possible."""
    import tones
    k = plain.find(word)
    hz, py = [], []
    if k >= 0 and chars_info:
        han_idx = [n for n, c in enumerate(plain) if tones.HAN.match(c)]
        pos = {p: n for n, p in enumerate(han_idx)}
        for off, ch in enumerate(word):
            n = pos.get(k + off)
            if n is None or n >= len(chars_info):
                hz.append(_esc(ch)); continue
            c, surf, cite, spoken, _ = chars_info[n]
            hz.append(f'<span class="t{cite}">{_esc(ch)}</span>')
            if surf:
                sy = surf.lower() if off else surf[0].lower() + surf[1:]
                if py and sy[:1] in _VOWEL0:
                    sy = "’" + sy     # xī'ān: syllable-boundary apostrophe
                py.append(f'<span class="t{cite}">{_esc(sy)}</span>')
    else:
        from pypinyin import pinyin, Style
        for ch in word:
            r = pinyin(ch, style=Style.TONE3, neutral_tone_with_five=True)[0][0]
            tn = r[-1] if r[-1].isdigit() else "5"
            hz.append(f'<span class="t{tn}">{_esc(ch)}</span>')
            sy = pinyin(ch)[0][0]
            if py and sy[:1] in _VOWEL0:
                sy = "’" + sy
            py.append(f'<span class="t{tn}">{_esc(sy)}</span>')
    return f'<span class="rw-hz">{"".join(hz)}</span>' + (f' <span class="rw-py">{"".join(py)}</span>' if py else "")

_LINKS = None


def _more(gids):
    """'Learn more' links to the Chinese Grammar Wiki for the grammar points this card explains."""
    global _LINKS
    if _LINKS is None:
        _LINKS = json.load(open(os.path.join(os.path.dirname(__file__), "..", "cgw", "links.json"), encoding="utf8"))
    import cgw
    seen, out = set(), []
    for g in gids:
        if g in _LINKS and _LINKS[g][0] not in seen:
            seen.add(_LINKS[g][0])
            out.append(f'<a href="{cgw.BASE}{_LINKS[g][0]}">{_esc(_LINKS[g][1])}</a>')
    return ('<div class="r-more">Learn more: ' + " · ".join(out) + "</div>") if out else ""


def expand(r, chars_info, hanzi_plain, gids=()):
    out = [f'<div class="r-t">{_trans(r["T"])}</div>']
    if r.get("L"):
        out.append(f'<div class="r-lit">Literal: <i>{_esc(r["L"])}</i></div>')
    if r["tier"] == "S":
        for w, mean in r["W"][:2]:
            out.append(f'<div class="r-ph"><span class="r-k">Phrase:</span> {_word_html(w, chars_info, hanzi_plain)}</div>'
                       f'<div class="r-mn"><span class="r-k">Meaning:</span> {_ruby(mean, chars_info, hanzi_plain)}</div>')
        if r.get("N"):
            out.append(f'<div class="r-nu"><span class="r-k">Nuance:</span> {_ruby(r["N"], chars_info, hanzi_plain)}</div>')
    else:
        if r["W"]:
            out.append('<div class="r-gl">' + "".join(
                f'<div>{_word_html(w, chars_info, hanzi_plain)}: {_ruby(mean, chars_info, hanzi_plain)}</div>' for w, mean in r["W"]) + "</div>")
        if r.get("G"):
            g = re.sub(r"(^|\s)~", r"", r["G"]).replace("_", " ")
            out.append(f'<div class="r-g">{_ruby(g, chars_info, hanzi_plain)}</div>')
        if r.get("N"):
            out.append(f'<div class="r-n">{_ruby(r["N"], chars_info, hanzi_plain)}</div>')
        if r.get("G"):
            out.append(_more(gids))
    return "".join(out)

def sample(n, seed, tier=None):
    import tones
    M = load_merged(); R = json.load(open("translate/remarks.json", encoding="utf8"))
    keys = [k for k in R if not tier or R[k]["tier"] == tier]
    random.seed(seed)
    for k in random.sample(keys, min(n, len(keys))):
        m = M[int(k)]; r = R[k]
        print(f"#{k} [{r['tier']}] {m['hanzi']} | {m['pinyin']} | old: {m.get('english_old') or m.get('english')}")
        for key in ("T", "L"):
            if r.get(key): print(f"   {key}: {r[key]}")
        for w, mean in r["W"]: print(f"   W: {w} = {mean}")
        for key in ("G", "N"):
            if r.get(key): print(f"   {key}: {r[key]}")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep": prep()
    elif cmd == "check": check(sys.argv[2:] or None)
    elif cmd == "merge": merge()
    elif cmd == "sample": sample(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else None)
