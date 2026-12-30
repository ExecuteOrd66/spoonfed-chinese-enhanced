"""RemarksBack pipeline.
  prep            -> translate/jobs/jNN.in.txt  (legacy Hanzi + hints only)
  check [jNN..]   -> validate outputs, write translate/jobs/jNN.bad.txt for retries
  merge           -> translate/remarks.json  {merged index: parsed record}
  expand(rec,...) -> HTML for the RemarksBack field (used by build.py)
  sample N seed   -> print N random expanded records for QA
"""
import sys, os, re, json, glob, html, random
sys.path.insert(0, os.path.dirname(__file__))
J = "translate/jobs"
HAN = re.compile(r"[\u4e00-\u9fff]")

# Words that are monomorphemic, phonetic loanwords, reduplications, or atomic pronouns
# and should NOT be forced into fake "(a + b)" folk etymologies.
MONOMORPHEMIC = {
    "什么", "怎么", "怎样", "这么", "那么", "东西", "时候", "谢谢", "爸爸", "妈妈",
    "哥哥", "姐姐", "弟弟", "妹妹", "爷爷", "奶奶", "叔叔", "阿姨", "太太", "先生",
    "咖啡", "沙发", "玻璃", "葡萄", "蝴蝶", "巧克力", "汉堡", "披萨", "吉他", "幽默",
    "逻辑", "模特", "雷达", "坦克", "卡片", "卡通", "酒吧", "芒果", "柠檬", "沙拉",
    "摩托", "巴士", "博客", "麦克", "杰克", "汤姆", "玛丽", "约翰", "伦敦", "巴黎",
    "纽约", "东京", "罗马", "欧洲", "亚洲", "非洲", "澳洲", "拉丁", "希腊", "埃及",
    "我们", "你们", "他们", "她们", "它们", "咱们", "自己", "大家", "别人", "人家",
    "这儿", "那儿", "哪儿", "一点", "一点儿", "一下", "一下儿", "一会儿", "一样",
    "一起", "一直", "一定", "一般", "一边", "一共", "已经", "以后", "以前", "以为",
    "因为", "所以", "但是", "可是", "虽然", "如果", "而且", "或者", "还是", "不过",
    "然后", "当然", "非常", "特别", "其实", "大概", "可能", "应该", "必须", "可以",
    "能够", "愿意", "喜欢", "知道", "觉得", "希望", "明白", "认识", "记得", "忘记",
    "准备", "开始", "结束", "继续", "完成", "帮助", "照顾", "保护", "支持", "反对",
    "告诉", "回答", "介绍", "解释", "讨论", "决定", "选择", "同意", "相信", "怀疑",
    "担心", "害怕", "紧张", "高兴", "开心", "难过", "伤心", "生气", "满意", "舒服",
    "容易", "困难", "简单", "复杂", "重要", "主要", "普通", "正常", "奇怪", "特别",
    "清楚", "模糊", "干净", "漂亮", "聪明", "可爱", "年轻", "健康", "安全", "危险",
    "麻烦", "厉害", "随便", "仔细", "认真", "努力", "客气", "礼貌", "耐心", "热情",
    "孩子", "儿子", "女儿", "妻子", "丈夫", "桌子", "椅子", "杯子", "盘子", "筷子",
    "箱子", "袋子", "瓶子", "镜子", "帽子", "鞋子", "袜子", "裤子", "裙子", "衣服",
    "房子", "院子", "村子", "城市", "地方", "世界", "社会", "历史", "文化", "经济",
    "政治", "法律", "科学", "技术", "环境", "自然", "问题", "事情", "情况", "条件",
    "机会", "经验", "办法", "方法", "意思", "意见", "建议", "计划", "目的", "结果",
    "原因", "影响", "关系", "区别", "联系", "变化", "发展", "进步", "成功", "失败",
    "时间", "现在", "刚才", "马上", "立刻", "突然", "经常", "总是", "从来", "永远",
    "今天", "明天", "昨天", "今年", "明年", "去年", "早上", "上午", "中午", "下午",
    "晚上", "刚才", "最近", "原来", "本来", "终于", "实在", "居然", "竟然", "甚至",
    "尤其", "几乎", "差不多", "大概", "也许", "肯定", "绝对", "完全", "彻底", "稍微",
    "这里", "那里", "哪里", "里面", "外面", "上面", "下面", "前面", "后面", "旁边",
    "中间", "附近", "对面", "左右", "上下", "大小", "多少", "早晚", "好坏", "长短",
    "不是", "没有", "不要", "不用", "不能", "不会", "不行", "不错", "不好", "不大",
    "哈哈", "哎呀", "喂喂", "等等", "慢慢", "好好", "快快", "早早", "看看", "听听",
    "说说", "想想", "走走", "坐坐", "聊聊", "试试", "问问", "找找", "歇歇", "玩玩",
}
# Note: Only truly indivisible/phonetic/reduplicated words skip compound check in strict mode;
# the smaller strict set below ensures real compounds (工作, 喜欢, 朋友, 哪里, 出去, etc.) STILL get broken down!
STRICT_ATOMIC = {
    "什么", "怎么", "怎样", "这么", "那么", "谢谢", "爸爸", "妈妈", "哥哥", "姐姐",
    "弟弟", "妹妹", "爷爷", "奶奶", "叔叔", "阿姨", "太太", "咖啡", "沙发", "玻璃",
    "葡萄", "蝴蝶", "巧克力", "汉堡", "披萨", "吉他", "幽默", "逻辑", "模特", "雷达",
    "坦克", "卡通", "酒吧", "芒果", "柠檬", "沙拉", "摩托", "巴士", "博客", "麦克",
    "杰克", "汤姆", "玛丽", "约翰", "伦敦", "巴黎", "纽约", "罗马", "希腊", "埃及",
    "哈哈", "哎呀", "等等", "他们", "她们", "它们", "我们", "你们", "咱们", "自己",
    "孩子", "桌子", "椅子", "杯子", "盘子", "筷子", "箱子", "袋子", "瓶子", "镜子",
    "帽子", "鞋子", "袜子", "裤子", "裙子", "房子", "院子", "村子", "样子", "日子",
    "个子", "鼻子", "肚子", "嗓子", "脖子", "脑子", "面子", "步子", "牌子", "句子",
    "词子", "本子", "刀子", "勺子", "叉子", "刷子", "尺子", "扣子", "绳子", "轮子",
    "叶子", "种子", "果子", "桃子", "梨子", "橘子", "橙子", "柚子", "李子", "杏子",
    "柿子", "枣子", "栗子", "瓜子", "豆子", "麦子", "稻子", "竹子", "松子", "虫子",
    "蚊子", "苍蝇", "蚂蚁", "蜘蛛", "蜜蜂", "燕子", "鸽子", "鸭子", "鹅子", "狮子",
    "猴子", "兔子", "耗子", "老鼠", "胖子", "瘦子", "傻子", "疯子", "骗子", "小伙子",
    "先生", "小姐", "东西", "时候", "事情", "意思", "玻璃", "垃圾", "玫瑰", "乒乓",
    "哆嗦", "犹豫", "徘徊", "尴尬", "狼狈", "崎岖", "仿佛", "似乎", "大概", "或者",
    "所以", "但是", "可是", "虽然", "如果", "而且", "因为", "已经", "刚才", "马上",
    "立刻", "突然", "经常", "总是", "永远", "非常", "特别", "其实", "可能", "应该",
    "必须", "可以", "愿意", "知道", "觉得", "希望", "明白", "认识", "记得", "忘记",
    "准备", "开始", "继续", "帮助", "照顾", "告诉", "回答", "介绍", "解释", "讨论",
    "决定", "选择", "同意", "相信", "怀疑", "担心", "害怕", "紧张", "满意", "舒服",
    "容易", "困难", "简单", "复杂", "重要", "普通", "奇怪", "清楚", "干净", "漂亮",
    "聪明", "健康", "危险", "麻烦", "厉害", "随便", "仔细", "认真", "努力", "客气",
    "礼貌", "热情", "世界", "社会", "历史", "文化", "经济", "政治", "法律", "科学",
    "技术", "环境", "自然", "问题", "情况", "条件", "机会", "经验", "办法", "方法",
    "意见", "建议", "计划", "目的", "结果", "原因", "影响", "关系", "区别", "联系",
    "变化", "发展", "成功", "失败", "时间", "现在", "最近", "原来", "本来", "终于",
    "实在", "居然", "竟然", "甚至", "尤其", "几乎", "也许", "肯定", "绝对", "完全",
    "彻底", "稍微", "这里", "那里", "哪里", "附近", "对面", "这儿", "那儿", "哪儿",
}
# True non-compositional atomic set for strict validator (lets genuine compounds like 工作/喜欢/朋友/哪里/出去/时候/影响 be required to show parts!)
TRUE_ATOMIC = {
    "什么", "怎么", "怎样", "这么", "那么", "谢谢", "爸爸", "妈妈", "哥哥", "姐姐",
    "弟弟", "妹妹", "爷爷", "奶奶", "叔叔", "阿姨", "太太", "咖啡", "沙发", "玻璃",
    "葡萄", "蝴蝶", "巧克力", "汉堡", "披萨", "吉他", "幽默", "逻辑", "模特", "雷达",
    "坦克", "卡通", "酒吧", "芒果", "柠檬", "沙拉", "摩托", "巴士", "博客", "麦克",
    "杰克", "汤姆", "玛丽", "约翰", "伦敦", "巴黎", "纽约", "罗马", "希腊", "埃及",
    "哈哈", "哎呀", "等等", "垃圾", "玫瑰", "乒乓", "尴尬", "仿佛", "似乎", "犹豫",
    "狼狈", "哆嗦", "蜘蛛", "蚂蚁", "苍蝇", "蚊子", "蜜蜂", "聪明", "漂亮", "舒服",
    "麻烦", "厉害", "随便", "奇怪", "容易", "简单", "普通", "大概", "或者", "但是",
    "可是", "虽然", "如果", "而且", "已经", "刚才", "突然", "经常", "总是", "非常",
    "其实", "应该", "必须", "可以", "觉得", "希望", "认识", "照顾", "告诉", "介绍",
    "讨论", "怀疑", "羡慕", "嫉妒", "妒嫉", "骄傲", "咳嗽", "打喷嚏",
}


def _resolve(primary, fallback):
    return primary if os.path.exists(primary) else fallback


def load_merged():
    return json.load(open(_resolve("inject/merged.json", "data/merged.json"), encoding="utf8"))


def load_tiers():
    return json.load(open(_resolve("translate/tiers.json", "data/tiers.json"), encoding="utf8"))


def load_effective_remarks():
    base = _resolve("translate/remarks.json", "data/remarks.json")
    R = json.load(open(base, encoding="utf8"))
    for name in ("qa_fixes.json", "target_fixes.json"):
        p = _resolve(f"translate/{name}", f"data/{name}")
        if os.path.exists(p):
            R.update(json.load(open(p, encoding="utf8")))
    return R


def prep():
    M = load_merged(); T = load_tiers()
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


def format_helium_line(i, m, t, r_old):
    """Build one input line for a Gemini Helium rewrite job."""
    hz = re.sub(r"\s+", " ", m["hanzi"]).strip()
    py = re.sub(r"\s+", " ", m["pinyin"]).strip()
    tr = (r_old or {}).get("T") or m.get("english") or m.get("english_old") or ""
    tr = re.sub(r"\s+", " ", tr).strip()
    band = t.get("band", "foundation" if i < 250 else "early_full" if i < 500 else "mid" if i < 1980 else "late")
    parts = [f"#{i} {band} {hz}", f"PY: {py}", f"T: {tr}"]
    if t.get("new"):
        parts.append(" ".join("+" + x for x in t["new"][:6]))
    if t.get("acquiring"):
        parts.append(" ".join("^" + x for x in t["acquiring"][:6]))
    if t.get("rusty"):
        parts.append(" ".join("?" + x for x in t["rusty"][:4]))
    if t.get("explain"):
        parts.append(" ".join("~" + x.replace(" ", "_") for x in t["explain"]))
    if r_old and r_old.get("G"):
        g0 = re.sub(r"\s+", " ", r_old["G"]).strip()
        parts.append(f"G0: {g0}")
    return " | ".join(parts)


def parse(text):
    recs = {}; cur = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("```"):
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
            for part in re.split(r"\s*\|\s*", v):
                part = part.strip()
                if not part:
                    continue
                if "=" in part:
                    a, b = part.split("=", 1); cur["W"].append((a.strip(), b.strip()))
                else:
                    cur.setdefault("_junk", []).append(part)
        elif k in cur:
            cur[k] += " " + v
        else:
            cur[k] = v
    return recs


def _is_reduplication(w):
    return len(w) == 2 and w[0] == w[1]


def _han_only(s):
    return "".join(HAN.findall(s))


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
    if tier == "S" and r.get("G") and i >= 500:
        r.pop("G")
    for w, _ in r["W"]:
        if (not HAN.search(w) and not w.isdigit()) or len(w) > 10:
            errs.append(f"bad W {w}")
    if len(r.get("T", "")) > 260:
        errs.append("T too long")
    if len(r.get("G", "")) > 700:
        errs.append("G too long")
    if r.get("_junk"):
        errs.append("junk lines")
    return errs


def validate_helium(i, m, t, r):
    """Strict quality & contextual-breakdown validator for rewritten Gemini Helium records."""
    hanzi = m["hanzi"]
    tier = t["tier"]
    band = t.get("band", "foundation" if i < 250 else "early_full" if i < 500 else "mid")
    errs = validate(i, tier, hanzi, t.get("explain", []), r)
    if not r:
        return errs

    plain = re.sub(r"\s+", "", hanzi)
    han_chars = _han_only(plain)

    # 1. Every glossed word must occur verbatim in the sentence
    for w, g in r["W"]:
        if w not in plain:
            errs.append(f"W not in sentence: {w}")
        if not g.strip():
            errs.append(f"empty gloss: {w}")
        # Check for accidental pinyin tone marks inside gloss
        if re.search(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]", g):
            errs.append(f"pinyin in W gloss: {w}")

    # 2. No invented card/deck cross-references
    gn = (r.get("G", "") + " " + r.get("N", "")).strip()
    if re.search(r"\b(card|cards|deck)\s*#?\d+|\bsee card\b", gn, re.I):
        errs.append("invented card ref")

    # 3. Band-specific coverage gates
    if band == "foundation":
        if not r["W"]:
            errs.append("foundation empty W")
        else:
            covered = [False] * len(plain)
            cursor = 0
            for w, _ in r["W"]:
                idx = plain.find(w, cursor)
                if idx < 0:
                    idx = plain.find(w)
                if idx >= 0:
                    for pos in range(idx, idx + len(w)):
                        covered[pos] = True
                    cursor = idx + len(w)
            missing_chars = [ch for ch, cov in zip(plain, covered) if HAN.match(ch) and not cov]
            if missing_chars:
                errs.append(f"foundation uncovered chars: {''.join(missing_chars)}")
    elif band == "early_full":
        if not r["W"]:
            errs.append("early_full empty W")
        else:
            basics = set("你我他她们的了是不在吗呢啊吧这那")
            non_basic = [c for c in han_chars if c not in basics]
            covered_han = sum(len(_han_only(w)) for w, _ in r["W"])
            if len(non_basic) >= 3 and len(r["W"]) < 2 and covered_han < len(non_basic):
                errs.append("early_full too few W items")
    else:
        if (t.get("new") or t.get("acquiring") or t.get("rusty")) and not r["W"]:
            errs.append("empty W despite hints")

    # 4. Compound breakdown gate: multi-char words outside atomic/redup/suffix-子 must show parts
    extra_atomic = {"蟑螂", "菠萝", "珊瑚", "罂粟", "鹦鹉", "橄榄", "哎哟", "成龙", "大连", "杭州",
                    "深圳", "苏州", "平遥", "广州", "横滨", "涉谷", "曲阜", "临汾", "奈良", "江西",
                    "景德镇", "荆门", "李世民", "王家卫", "董方卓", "孙思邈", "雍和宫"}
    decomposed_in_sent = set()
    for w, g in r["W"]:
        wh = _han_only(w)
        if len(wh) >= 2 and wh not in TRUE_ATOMIC and wh not in extra_atomic and not _is_reduplication(wh):
            if wh in decomposed_in_sent:
                continue
            if (wh.endswith("子") and len(wh) == 2) or (wh.endswith("儿") and len(wh) == 2):
                continue
            gl = g.lower()
            has_breakdown = (
                ("+" in g and "(" in g)
                or ("lit." in gl)
                or ("indivisible" in gl)
                or ("phonetic" in gl)
                or ("reduplicat" in gl)
                or ("loanword" in gl)
                or ("abbreviat" in gl)
                or ("interjection" in gl)
                or ("proper noun" in gl)
                or (any(k in gl for k in ("city", "province", "district", "temple", "emperor", "director", "name")) and "(" in g)
            )
            if has_breakdown:
                decomposed_in_sent.add(wh)
            else:
                errs.append(f"unsplit compound: {w}={g[:40]}")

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
        here = os.path.dirname(__file__)
        lp = os.path.join(here, "..", "cgw", "links.json")
        if not os.path.exists(lp):
            lp = os.path.join(here, "..", "data", "links.json")
        _LINKS = json.load(open(lp, encoding="utf8"))
    import cgw
    seen, out = set(), []
    for g in gids:
        if g in _LINKS and _LINKS[g][0] not in seen:
            seen.add(_LINKS[g][0])
            out.append(f'<a href="{cgw.BASE}{_LINKS[g][0]}">{_esc(_LINKS[g][1])}</a>')
    return ('<div class="r-more">Learn more: ' + " · ".join(out) + "</div>") if out else ""


def _word_role(word, tier_info):
    """Classify a glossed word as 'new', 'ctx' (high-frequency familiar word), or '' (acquiring/focus)."""
    if not tier_info:
        return ""
    new_set = set(tier_info.get("new", []))
    acq_set = set(tier_info.get("acquiring", []))
    rst_set = set(tier_info.get("rusty", []))
    counts = tier_info.get("counts", {})
    c = counts.get(word)
    if word in new_set:
        return "new"
    # If jieba merged a bad token (e.g. 关上灯 or 的话) and Helium split it (关上 + 灯 or 的 + 话),
    # only mark a split piece as 'new' if it isn't already a well-known basic particle/pronoun.
    basics = set("你我他她们的了是不在吗呢啊吧这那")
    if (c is None or c == 0) and not (len(word) == 1 and word in basics):
        if any(nw in word or word in nw for nw in new_set if len(nw) >= 2):
            return "new"
    if word in acq_set or word in rst_set:
        return ""
    # High-frequency basic word already seen >= 10 times (in foundation full-sentence cards)
    if c is not None and c >= 10:
        return "ctx"
    return ""


_NEW_BADGE_HTML = (
    ' <span class="r-badge r-new" style="display:inline-block;font-size:.68em;font-weight:600;'
    'text-transform:uppercase;letter-spacing:.04em;padding:0 5px;margin-left:4px;border-radius:4px;'
    'vertical-align:middle;line-height:1.45;background:rgba(110,168,255,.18);color:var(--t4)">new</span>'
)


def expand(r, chars_info, hanzi_plain, gids=(), tier_info=None):
    out = [f'<div class="r-t">{_trans(r["T"])}</div>']
    if r.get("L"):
        out.append(f'<div class="r-lit" style="text-align:left">Literal: <i>{_esc(r["L"])}</i></div>')

    use_list = (r.get("tier") == "F") or (len(r.get("W", [])) >= 2) or bool(r.get("L")) or bool(r.get("G"))
    if not use_list:
        for w, mean in r.get("W", [])[:2]:
            out.append(f'<div class="r-ph"><span class="r-k">Phrase:</span> {_word_html(w, chars_info, hanzi_plain)}</div>'
                       f'<div class="r-mn"><span class="r-k">Meaning:</span> {_ruby(mean, chars_info, hanzi_plain)}</div>')
        if r.get("N"):
            out.append(f'<div class="r-nu"><span class="r-k">Nuance:</span> {_ruby(r["N"], chars_info, hanzi_plain)}</div>')
    else:
        ws = r.get("W", [])
        if ws:
            rows = []
            show_badges = len(ws) >= 2 and tier_info is not None
            for w, mean in ws:
                role = _word_role(w, tier_info) if show_badges else ""
                if role == "new":
                    row_attr = ' class="r-is-new" style="padding-left:8px;border-left:2px solid var(--t4)"'
                    badge = _NEW_BADGE_HTML
                elif role == "ctx":
                    row_attr = ' class="r-ctx" style="padding-left:8px;border-left:2px solid transparent;opacity:.76"'
                    badge = ""
                else:
                    row_attr = ' style="padding-left:8px;border-left:2px solid transparent"'
                    badge = ""
                rows.append(f'<div{row_attr}>{_word_html(w, chars_info, hanzi_plain)}{badge}: {_ruby(mean, chars_info, hanzi_plain)}</div>')
            out.append('<div class="r-gl">' + "".join(rows) + "</div>")
        if r.get("G"):
            g = re.sub(r"(^|\s)~", r" ", r["G"]).replace("_", " ")
            out.append(f'<div class="r-g">{_ruby(g, chars_info, hanzi_plain)}</div>')
        if r.get("N"):
            out.append(f'<div class="r-n">{_ruby(r["N"], chars_info, hanzi_plain)}</div>')
        if r.get("G") and gids:
            out.append(_more(gids))
    return '<div class="remarks">' + "".join(out) + "</div>"


def sample(n, seed, tier=None):
    M = load_merged(); R = load_effective_remarks()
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

