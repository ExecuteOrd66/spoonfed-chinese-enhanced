"""Fix systematic pinyin errors in the source deck: 得 (de/dé/děi) and measure-word 只 (zhī)."""
import sys, re
sys.path.insert(0, "scripts")
import tones, jieba.posseg as pseg
from pypinyin import pinyin, Style

VERBISH = set("看听说吃喝买卖找做写读走跑拿搬用睡记想学打开关起站坐回进出上下穿洗送借还带放换叫问答教讲唱跳玩修画寄收接拉推挂贴扔抓捉追停爬飞游搞弄猜选查算懂认念等笑哭长活变觉显值舍晓免使弄惊冷热累困饿忙急气乐高兴")
NUMDEM = set("这那一两三四五六七八九十几每半哪")
DE2 = {"获得", "取得", "难得", "心得", "所得", "赢得", "夺得", "博得", "应得", "求得", "不得", "自得", "习得", "怎得", "值得"}
TONED = {("de", 5): "de", ("de", 2): "dé", ("dei", 3): "děi", ("zhi", 1): "zhī", ("zhi", 3): "zhǐ"}

def _case(src, new):
    return new[0].upper() + new[1:] if src[:1].isupper() else new

def fix(hanzi, py):
    plain = tones.clean_field(hanzi)
    pyc = tones.clean_field(py)
    if "得" not in plain and "只" not in plain:
        return py, []
    pieces = tones.tokenize_pinyin(pyc)
    sidx = [k for k, p in enumerate(pieces) if p[0] == "syl"]
    chars = [(i, c) for i, c in enumerate(plain) if tones.HAN.match(c)]
    mapping, _ = tones.align([c for _, c in chars], [pieces[k][2] for k in sidx])
    pos2char = {i: n for n, (i, _) in enumerate(chars)}
    toks = []; p0 = 0
    for w, f in pseg.lcut(plain, HMM=False):
        toks.append((w, f, p0)); p0 += len(w)
    want = {}  # char index -> (base, tone)
    for t, (w, f, st) in enumerate(toks):
        prev = toks[t - 1] if t else ("", "x", 0)
        nxt = toks[t + 1] if t + 1 < len(toks) else ("", "x", 0)
        for k, c in enumerate(w):
            if c not in "得只":
                continue
            ci = st + k
            if c == "得":
                if len(w) > 1:
                    if k + 1 < len(w) and w[k + 1] in w[:k]:
                        want[ci] = ("de", 2)      # 种瓜得瓜
                    elif k > 0 and w[:k + 1][-2:] not in DE2:
                        want[ci] = ("de", 5)      # 变得 / 刮得很… : complement / suffix
                    else:
                        r = pinyin(w, style=Style.TONE3, neutral_tone_with_five=True)[k][0]
                        if r[:-1] in ("de", "dei"):
                            want[ci] = (r[:-1], int(r[-1]))
                    continue
                if nxt[0][:1] in ("了", "过") and (not prev[0] or prev[0][-1] in "并就也都才又不没曾" or prev[1].startswith("d")):
                    want[ci] = ("de", 2)          # 得了第一名 / 得过病 (obtain)
                elif nxt[0] and nxt[0] == prev[0][-1:]:
                    want[ci] = ("de", 2)          # 种瓜得瓜
                elif prev[0] and (prev[1].startswith(("v", "a")) or prev[0][-1] in VERBISH) and not prev[1].startswith(("r", "d")):
                    want[ci] = ("de", 5)          # V得 complement
                elif prev[1].startswith(("r", "d", "n")) and (nxt[1].startswith(("v", "p")) or nxt[0][:1] in VERBISH):
                    want[ci] = ("dei", 3)         # modal must
            else:  # 只
                if k == 0 and len(w) == 1 and prev[0] and prev[0][-1] in NUMDEM and not nxt[1].startswith(("v", "d", "p", "c")) \
                        and nxt[0][:1] not in ("是", "有", "要", "能", "会", "好", "想", "在"):
                    want[ci] = ("zhi", 1)
                elif w in ("一只", "两只", "这只", "那只", "几只", "每只") and not nxt[0][:1] in ("是", "有", "要", "能", "会", "好"):
                    want[ci] = ("zhi", 1)
    changes = []
    for ci, (b, tn) in want.items():
        n = pos2char.get(ci)
        if n is None or mapping[n] is None:
            continue
        piece = pieces[sidx[mapping[n]]]
        # only repair the deck's systematic errors: spurious děi, and measure-word 只 written zhǐ
        if ((piece[2], piece[3]) == ("dei", 3) and (b, tn) != ("dei", 3)) or ((piece[2], piece[3]) == ("zhi", 3) and (b, tn) == ("zhi", 1)):
            new = _case(piece[1], TONED[(b, tn)])
            pieces[sidx[mapping[n]]] = ("syl", new, b, tn)
            changes.append(f"{plain[ci]}:{piece[1]}→{new}")
    if not changes:
        return py, []
    return "".join(p[1] for p in pieces), changes

if __name__ == "__main__":
    import json
    M = json.load(open("inject/merged.json", encoding="utf8"))
    n = 0
    for s in M:
        new, ch = fix(s["hanzi"], s["pinyin"])
        if ch:
            n += 1
            print(s["hanzi"], ch)
            s.setdefault("pinyin_src", s["pinyin"]); s["pinyin"] = new
    print("changed", n)
    if "--apply" in sys.argv:
        json.dump(M, open("inject/merged.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
