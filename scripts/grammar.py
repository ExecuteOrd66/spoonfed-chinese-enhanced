"""Grammar-point detector for Mandarin sentences (HSK 1-4 inventory).

detect(hanzi, pinyin) -> set of grammar ids found in the sentence.
Signals used to keep false positives down:
  * jieba POS-tagged tokens (verb vs pronoun vs adjective ...)
  * the sentence's own pinyin, aligned per character (了 le/liǎo,
    得 de/dé/děi, 着 zhe/zháo, 过 guò/guo, 还 hái/huán, 只 zhǐ/zhī ...)
  * explicit lexicalised exceptions (只好, 最好, 差不多, 等等 ...)
"""
import re

import jieba
import jieba.posseg as pseg

import tones

jieba.setLogLevel(60)
HAN = re.compile(r"[一-鿿]")
PUNCT = set("，。！？；：、,.!?;:…—\"“”‘’（）() /")

# Labels shown to the remarks writer (short, learner-facing)
LABEL = {
    "le_v": "V了 (completed action)", "le_end": "sentence-final 了 (new situation)",
    "guo": "V过 (experience)", "zhe": "V着 (ongoing state)", "prog": "在/正在 + V (in progress)",
    "zhene": "V着呢 / 呢 (ongoing)", "de_deg": "V得 + adj (degree complement)",
    "pot": "V得/不 + result (can / can't)", "res": "V + result (完/好/到/见/懂/错…)",
    "dir": "V + direction (上来/出去/回来…)", "qilai_seem": "V起来 (seems / when you…)",
    "ba": "把 (do something to an object)", "bei": "被 (passive)", "shide": "是…的 (stress when/where/how)",
    "bi": "A 比 B + adj (comparison)", "yiyang": "A 跟/和 B 一样 (same as)",
    "meiyou_cmp": "A 没有 B 那么/这么 + adj", "yaole": "(快)要…了 (about to)", "taile": "太…了",
    "youdian": "有点儿 + adj (a bit, negative)", "yidian": "adj + 一点儿 (a bit more)",
    "hui": "会 (can / will)", "neng": "能 (can, able)", "keyi": "可以 (may / can)",
    "yinggai": "应该 (should)", "yao": "要 (want / need / will)", "xiang": "想 + V (want to)",
    "dei": "得 děi (must)", "ma": "吗 (yes/no question)", "ne_q": "呢 (what about…? / softener)",
    "ba_sug": "吧 (suggestion / assumption)", "anota": "A不A question", "shibushi": "是不是 / 对不对 tag",
    "vv": "VV / V一V / V一下 (do briefly)", "adj_redup": "AA的 / AABB adjective reduplication",
    "mw": "number + measure word + noun", "ge": "个 (general measure word)",
    "de_attr": "的 (possessive / describing)", "de_adv": "adj + 地 + V (manner)",
    "yinwei": "因为…所以 (because… so)", "suiran": "虽然…但是 (although… but)",
    "ruguo": "如果/要是…就 (if… then)", "budan": "不但…而且 (not only… but also)",
    "youyou": "又…又 (both… and)", "yibian": "一边…一边 (while)", "yue": "越…越 / 越来越",
    "lian": "连…都/也 (even)", "chule": "除了…以外/还/都 (besides / except)",
    "zhiyao": "只要…就 (as long as)", "zhiyou": "只有…才 (only if)", "yi_jiu": "一…就 (as soon as)",
    "bushi_ershi": "不是…而是/是", "xian_zai": "先…再/然后 (first… then)",
    "haishi_q": "还是 (or, in questions)", "huozhe": "或者 (or)", "weile": "为了 (in order to)",
    "qword": "question word in place (什么/谁/哪/怎么/为什么/几/多少)",
    "duo_adj": "多 + adj? (how big/long…)", "qword_dou": "什么/谁/哪儿 + 都/也 (every/any)",
    "yi_ye_bu": "一点儿/一 + MW + 也/都 + 不/没 (not at all)", "deshihou": "…的时候 (when…)",
    "yihou": "…以后/以前/之后/之前 (after/before)", "yijing_le": "已经…了 (already)",
    "haimei_ne": "还没(有)…(呢) (not yet)", "cai": "才 (only then / so late)", "jiu": "就 (then / right away / just)",
    "duration": "V(了) + duration (for 3 hours…)", "guo_neg": "没(有)…过 (never done)",
    "mei": "没/没有 (didn't / don't have)", "bie": "别/不要 + V (don't!)", "buyong": "不用 (no need)",
    "geng_zui": "更 / 最 (more / most)", "gei": "给 + person + V (for/to someone)",
    "dui": "对 + person (to/towards)", "cong_dao": "从…(到) (from… to)", "li": "离 (distance from)",
    "wang_xiang": "往/向 + direction (towards)", "gen_he": "跟/和 + person + V (with)",
    "rang": "让/叫 + person + V (make / let)", "huide": "会…的 (will surely)", "zai_again": "再 (again, future)",
    "you_again": "又 (again, past)", "hai": "还 (still / also)", "dou": "都 (all / both)",
    "ye": "也 (also)", "hen": "很 + adj (adjective as predicate)", "shi": "是 (to be)",
    "you": "有 (have / there is)", "zai_loc": "在 + place (be at)", "zhi_only": "只 (only)",
    "zhengzai": "正在 (right now)", "qilai_start": "V起来 (start to…)",
    "yinwei1": "因为 (because)", "suoyi": "所以 (so / therefore)", "danshi": "但是/可是 (but)",
}

VERB1 = set("看听说吃喝买卖找做写读走跑拿搬用睡记想学打开关起站坐回进出上下穿洗送借还带放换"
            "叫问答教讲唱跳玩修画寄收接拉推挂贴扔抓捉追停爬飞游搞弄猜选查画算懂认念等")
RES = set("完好到见懂错清干净会住掉走光透够满")
RES_LEX = {"只好", "最好", "正好", "刚好", "还好", "幸好", "友好", "爱好", "好好", "你好", "您好", "问好",
           "叫好", "看好", "做好事", "打到", "说到底", "走到底", "不见", "再见", "看来", "后来", "本来",
           "原来", "将来", "未来", "从来", "向来", "近来", "起来", "出来"}
DIR2 = ("上来", "上去", "下来", "下去", "出来", "出去", "进来", "进去", "回来", "回去", "过来", "过去", "起来")
POT_C = ("到", "完", "了", "懂", "动", "起", "下", "开", "出", "清楚", "见", "住", "惯", "着", "上", "去", "来")
NOT_VV = {"等等", "常常", "刚刚", "渐渐", "往往", "谢谢", "星星", "爸爸", "妈妈", "哥哥", "姐姐", "弟弟",
          "妹妹", "爷爷", "奶奶", "宝宝", "娃娃", "太太", "叔叔", "伯伯", "舅舅", "姑姑", "宝宝", "人人",
          "天天", "个个", "家家", "年年", "处处", "明明", "偏偏", "统统", "仅仅", "白白", "多多", "稍稍",
          "悄悄", "轻轻", "慢慢", "好好", "快快", "早早", "大大", "小小", "高高", "满满", "冷冷", "暖暖",
          "公公", "婆婆", "哈哈", "嘻嘻", "猩猩", "蛐蛐", "蝈蝈", "狒狒", "乖乖", "楚楚", "济济", "匆匆"}
ADJ1 = set("高低大小长短快慢好坏冷热新旧多少早晚远近胖瘦美丑贵便干净累忙饿渴难容易聪明漂亮红白黑绿蓝黄"
           "清楚舒服安静热闹认真高兴开心")
GUO_LEX = {"经过", "通过", "超过", "穿过", "越过", "度过", "渡过", "错过", "难过", "不过", "路过", "胜过", "跳过",
           "跨过", "飞过", "走过", "跑过", "掠过", "透过", "闪过", "绕过", "放过", "滤过", "游过", "爬过", "翻过", "略过",
           "太过", "过过", "熬过", "转过", "回过", "擦过", "流过", "驶过", "漂过", "划过", "淌过", "冲过", "钻过"}
GUO_V = set("经通超穿越渡度错难不路胜跨掠透闪绕翻熬转擦流驶漂划淌冲钻")
MW = set("个本只张件条杯瓶位次块双辆家口岁支把间座台部节首封份种些层门辆棵朵片匹头碗盘盒包件套顿遍场")
DIR_LEX = {"接下来", "看下去", "说下去", "想起来", "活下去", "过来人", "看上去"}
MOTION = set("站拿抬举爬跳飞捡搬走跑开关穿带送寄游拉推扔坐躺")


def _dirkind(v, d):
    if d == "起来":
        if v in ("看", "听", "说", "闻", "吃", "摸", "用"):
            return "qilai_seem"
        if v[:1] not in MOTION:
            return "qilai_start"
    return "dir"
NUM = set("一二两三四五六七八九十百千万几半这那每哪") | set("0123456789")
QW = ("什么", "谁", "哪", "怎么", "为什么", "多少", "几")


def analyze(hanzi, pinyin):
    """Return (plain, tokens) with tokens = [(word, pos, [syl...], start)]."""
    plain = tones.clean_field(hanzi).replace("\n", " ")
    py = tones.clean_field(pinyin).replace("\n", " ")
    pieces = tones.tokenize_pinyin(py)
    syls = [p for p in pieces if p[0] == "syl"]
    chars = [c for c in plain if tones.HAN.match(c)]
    mapping, _ = tones.align(chars, [p[2] for p in syls])
    defaults = tones.sentence_default_tones(chars) if chars else []
    char_syl = {}
    ci = 0
    for idx, c in enumerate(plain):
        if tones.HAN.match(c):
            j = mapping[ci]
            if j is not None:
                char_syl[idx] = syls[j][1].lower()
            else:
                b, t = defaults[ci]
                char_syl[idx] = tones.mark(b, t)
            ci += 1
    toks = []
    pos = 0
    for w, flag in pseg.lcut(plain, HMM=False):
        toks.append((w, flag, [char_syl.get(pos + k, "") for k in range(len(w))], pos))
        pos += len(w)
    return plain, toks


def syl_at(toks, i, k=0):
    return toks[i][2][k] if 0 <= i < len(toks) and k < len(toks[i][2]) else ""


def is_verb(tok):
    return tok[1].startswith("v") or (len(tok[0]) == 1 and tok[0] in VERB1)


def clauses(plain):
    return [c for c in re.split(r"[，。！？；：、,!?;]", plain) if c.strip()]


def detect(hanzi, pinyin):
    plain, T = analyze(hanzi, pinyin)
    words = [t[0] for t in T]
    F = set()
    n = len(T)

    def nxt(i):
        return T[i + 1] if i + 1 < n else ("", "", [], 0)

    def prv(i):
        return T[i - 1] if i > 0 else ("", "", [], 0)

    def end_after(i):  # token i is followed by punctuation / end
        j = i + 1
        while j < n and T[j][0].strip() == "":
            j += 1
        return j >= n or T[j][0][0] in PUNCT

    for i, (w, pos, sy, st) in enumerate(T):
        p, q = prv(i), nxt(i)
        s0 = sy[0] if sy else ""
        # ---- aspect / particles
        if w == "了" and s0 == "le":
            if end_after(i):
                F.add("le_end")
            if is_verb(p) or (p[0] and p[0][-1] in VERB1):
                if not end_after(i):
                    F.add("le_v")
        if w.endswith("了") and len(w) > 1 and sy and sy[-1] == "le" and pos.startswith("v"):
            F.add("le_v")
        # 过 aspect: the deck often writes it guò, so accept both tones but exclude lexical 过
        if (w == "过" and s0 in ("guo", "guò") and (is_verb(p) or (s0 == "guo" and p[1].startswith("a")))
                and (p[0] + "过") not in GUO_LEX and p[0][-1:] not in GUO_V
                and q[0][:1] not in ("来", "去", "高", "低", "多", "少", "分", "度", "于", "头", "河", "马", "年")
                and not q[1].startswith("a")):
            F.add("guo")
        if (len(w) > 1 and w.endswith("过") and sy and sy[-1] in ("guo", "guò") and w not in GUO_LEX
                and w[-2] not in GUO_V and pos.startswith("v")):
            F.add("guo")
        if (w == "着" and s0 == "zhe") or (len(w) > 1 and w.endswith("着") and sy and sy[-1] == "zhe"):
            F.add("zhe")
            if q[0] == "呢":
                F.add("zhene")
        if w == "正在":
            F.add("zhengzai")
            F.add("prog")
        if w in ("在", "正") and s0 in ("zài", "zhèng") and is_verb(q) and q[0] not in ("在",) and not q[1].startswith("n"):
            if w == "在" and q[1].startswith("v"):
                F.add("prog")
        if w == "在" and s0 == "zài" and (q[1].startswith(("n", "r", "s", "f")) and not q[1].startswith("vn") or q[0] in ("家", "这儿", "那儿", "哪儿", "这里", "那里", "哪里")):
            F.add("zai_loc")
        if len(w) == 2 and w[0] == "在" and w[1] in "家这那哪":
            F.add("zai_loc")
        if w == "得" and s0 == "de":
            nw = q[0]
            if (is_verb(p) or p[1].startswith("a")) and (q[1].startswith(("d", "a")) or nw[:1] in ("很", "非", "太", "真", "不", "好", "特", "挺", "最", "更")):
                F.add("de_deg")
        if w == "得" and s0 == "děi" and is_verb(q) and q[0] not in ("过", "了", "到"):
            F.add("dei")
        if w == "地" and s0 == "de" and (p[1].startswith(("a", "z", "d")) or (p[0] and p[0][-1] == p[0][0])):
            F.add("de_adv")
        if w == "的" and s0 == "de":
            F.add("de_attr")
        if w == "吗":
            F.add("ma")
        if w == "呢" and s0 == "ne" and q[0][:1] not in ("",) or (w == "呢" and end_after(i)):
            F.add("ne_q")
        if w == "吧" and s0 == "ba":
            F.add("ba_sug")
        # ---- constructions with function words
        if w == "把" and s0 == "bǎ" and pos.startswith("p"):
            F.add("ba")
        if w == "被" and s0 == "bèi":
            F.add("bei")
        if w == "比" and s0 == "bǐ" and pos.startswith("p"):
            F.add("bi")
        if w == "给" and s0 == "gěi" and pos.startswith("p") and q[1].startswith(("r", "n")) and q[0] not in ("了",):
            F.add("gei")
        if (w == "对" and s0 == "duì" and pos.startswith("p") and not is_verb(p) and not end_after(i)
                and q[0][:1] not in ("了", "啊", "吧", "吗", "的", "呀", "不")):
            F.add("dui")
        if w == "离" and s0 == "lí" and pos.startswith(("p", "v")) and not end_after(i):
            F.add("li")
        if w in ("往", "向") and pos.startswith("p"):
            F.add("wang_xiang")
        if w in ("跟", "和") and pos.startswith(("p", "c")) and any(T[j][1].startswith("v") for j in range(i + 2, min(n, i + 5))):
            if "一样" not in plain:
                F.add("gen_he")
        if w in ("让", "叫") and s0 in ("ràng", "jiào") and q[1].startswith(("r", "n")) and any(
                T[j][1].startswith("v") for j in range(i + 2, min(n, i + 5))):
            F.add("rang")
        if w == "从" and pos.startswith("p"):
            F.add("cong_dao")
        # ---- modals
        if w == "会" and s0 == "huì" and pos.startswith("v") and (is_verb(q) or q[1].startswith(("v", "a", "d"))):
            F.add("hui")
        if w == "能" and is_verb(q):
            F.add("neng")
        if w == "可以":
            F.add("keyi")
        if w == "应该":
            F.add("yinggai")
        if w == "要" and s0 == "yào":
            F.add("yao")
        if w == "想" and s0 == "xiǎng" and (q[1].startswith("v") and q[0] not in ("到",)):
            F.add("xiang")
        # ---- adverbs
        if w == "才" and s0 == "cái" and pos.startswith("d"):
            F.add("cai")
        if w == "就" and s0 == "jiù" and pos.startswith("d"):
            F.add("jiu")
        if w == "再" and s0 == "zài" and pos.startswith("d"):
            F.add("zai_again")
        if (w == "又" and s0 == "yòu" and pos.startswith("d") and plain.count("又") == 1 and q[1].startswith("v")
                and q[0] not in ("有", "是") and "了" in plain[st:]):
            F.add("you_again")
        if w == "还" and s0 == "hái" and pos.startswith("d") and "还是" not in w:
            F.add("hai")
        if w == "都" and s0 == "dōu":
            F.add("dou")
        if w == "也" and pos.startswith("d"):
            F.add("ye")
        if w in ("更", "最") and pos.startswith("d"):
            F.add("geng_zui")
        if w == "只" and s0 == "zhǐ" and pos.startswith("d") and p[0][-1:] not in NUM:
            F.add("zhi_only")
        if w == "很" and (q[1].startswith(("a", "v")) or q[0][:1] in ADJ1):
            F.add("hen")
        if w == "是" and s0 == "shì" and pos.startswith("v"):
            F.add("shi")
        if w == "有" and s0 == "yǒu" and pos.startswith("v") and p[0] != "没":
            F.add("you")
        if (w in ("别", "不要") and (is_verb(q) or q[1].startswith(("v", "d", "a"))) and
                (p[0] in ("", "你", "您", "你们", "请", "千万") or p[0][:1] in PUNCT or p[0].strip() == "")):
            F.add("bie")
        if w == "不用" and (is_verb(q) or end_after(i)):
            F.add("buyong")
        if w in ("没", "没有") and s0 == "méi":
            F.add("mei")
        if w in ("有点", "有点儿", "有一点", "有一点儿") and (q[1].startswith(("a", "v")) or q[0][:1] in ADJ1):
            F.add("youdian")
        if w in ("一点", "一点儿") and (p[1].startswith("a") or (p[0] and p[0][-1] in ADJ1)):
            F.add("yidian")
        if w == "多" and s0 == "duō" and q[1].startswith("a") and (plain.endswith("？") or "?" in plain or "吗" not in plain and "？" in plain):
            F.add("duo_adj")
        if w in ("已经",):
            F.add("yijing_le") if "了" in plain[st:] else None
        if w == "因为":
            F.add("yinwei1")
        if w == "所以":
            F.add("suoyi")
        if w in ("但是", "可是"):
            F.add("danshi")
        if w.startswith("不用") or (w == "不" and q[0] == "用" and s0.startswith("b")):
            F.add("buyong")
        if w == "为了":
            F.add("weile")
        if w == "或者":
            F.add("huozhe")
        if w == "还是" and ("？" in plain or "?" in plain):
            F.add("haishi_q")
        # ---- complements
        if (pos.startswith("v") and len(w) >= 2 and w[-1] in RES and w[0] in VERB1 and w not in RES_LEX
                and not (len(w) >= 3 and w[1] in "得不")):
            F.add("res")
        elif len(w) == 1 and w in VERB1 and q[0] in RES and q[0] != "会" and (w + q[0]) not in RES_LEX:
            if q[1].startswith(("v", "a")) or q[0] in ("完", "到", "见", "懂", "错", "掉", "住"):
                F.add("res")
        for d in DIR2:
            if w.endswith(d) and len(w) > 2 and w[0] in VERB1 and w not in RES_LEX and w not in DIR_LEX:
                F.add(_dirkind(w[:-2], d))
            if w == d and is_verb(p) and p[0] not in RES_LEX and p[1].startswith("v") and (p[0] + d) not in DIR_LEX:
                F.add(_dirkind(p[0], d))
        if len(w) >= 3 and w[0] in VERB1 and w[1] in "得不" and w[2:] in POT_C and not w.startswith(w[0] + "不" + w[0]):
            if w[1] == "不" or (len(sy) > 1 and sy[1] == "de"):
                F.add("pot")
        if w in ("得", "不") and is_verb(p) and q[0] in POT_C and len(p[0]) == 1 and p[0] != q[0]:
            if (w == "得" and s0 == "de") or w == "不":
                if not (w == "不" and q[0] in ("了",) and False):
                    F.add("pot")
        # ---- reduplication
        if len(w) == 2 and w[0] == w[1] and w not in NOT_VV and w[0] in VERB1:
            F.add("vv")
        if w == "一下" and is_verb(p):
            F.add("vv")
        if len(w) == 3 and w[0] == w[2] and w[1] == "一" and w[0] in VERB1:
            F.add("vv")
        if len(w) == 2 and w[0] == w[1] and w[0] in ADJ1 and (q[0] in ("的", "地") or w in ("慢慢", "好好")):
            F.add("adj_redup")
        # ---- measure words
        if w[:1] in NUM and len(w) >= 2 and w[-1] in MW:
            F.add("ge" if w[-1] == "个" else "mw")
        if (pos == "q" and p[0] and (p[0][-1:] in NUM or p[0] in ("这", "那", "哪"))) or (len(w) == 1 and w in MW and p[0] and p[0][-1:] in NUM):
            F.add("ge" if w == "个" else "mw")
        # ---- question words (not when used as indefinites with 都/也)
        if w.startswith(QW) and pos.startswith("r") and w not in ("哪儿都",):
            F.add("qword")

    # ---- frames on the plain text
    P = plain
    if re.search(r"是[^，。！？]{0,10}[一-鿿]的[。！？]", P):
        m = re.search(r"是([^，。！？]{0,10})的[。！？]", P)
        inner = m.group(1) if m else ""
        if (inner and inner[0] not in "有很不可能太非都也" and any(t[1].startswith("v") and t[0] in inner for t in T if t[0] not in ("是",))
                and (re.search(r"(怎么|在|从|坐|用|跟|和|昨天|去年|今天|通过|时候|哪儿|哪里|一起|什么时候)", inner)
                     or (len(inner) >= 2 and any(t[1].startswith(("r", "n")) and inner.startswith(t[0]) for t in T)))):
            F.add("shide")
    if re.search(r"(跟|和|像)[^，。！？]{1,8}一样", P):
        F.add("yiyang")
    if re.search(r"没有[^，。！？了到]{1,8}(那么|这么)[一-鿿]", P):
        F.add("meiyou_cmp")
    if re.search(r"(快要|就要|快)[^，。！？]{0,6}了[。！？]", P) or re.search(r"要[^，。！？]{1,6}了[。！？]", P) and "yao" in F:
        F.add("yaole")
    for i, t in enumerate(T):
        if (t[0] == "太" and any(x[0] == "了" for x in T[i + 1:i + 4])) or (len(t[0]) >= 3 and t[0][0] == "太" and t[0].endswith("了")):
            F.add("taile")
    if re.search(r"因为[^。！？]*所以", P):
        F.add("yinwei")
    if re.search(r"虽然[^。！？]*(但是|可是|但|却)", P):
        F.add("suiran")
    if re.search(r"(如果|要是)[^。！？]*(就|的话)", P):
        F.add("ruguo")
    if re.search(r"不但[^。！？]*(而且|也|还)", P):
        F.add("budan")
    if re.search(r"又[一-鿿]{1,4}又", P):
        F.add("youyou")
    if re.search(r"一边[^。！？]*一边", P):
        F.add("yibian")
    if re.search(r"越来越|越[^，。！？]{1,6}越", P):
        F.add("yue")
    if re.search(r"连[^，。！？]{1,10}(都|也)", P):
        F.add("lian")
    if re.search(r"除了[^。！？]*(以外|之外|还|也|都)", P):
        F.add("chule")
    if re.search(r"只要[^。！？]*就", P):
        F.add("zhiyao")
    if re.search(r"只有[^。！？]*才", P):
        F.add("zhiyou")
    if re.search(r"一[一-鿿]{1,3}就", P) and "一就" not in P and not re.search(r"一[个次些点下样起直定般共切]", P[P.find("一"):P.find("一") + 2]):
        F.add("yi_jiu")
    if re.search(r"不是[^。！？]{1,12}(而是|，是)", P):
        F.add("bushi_ershi")
    if re.search(r"先(?!生)[^。！？]{1,10}(再|然后)", P):
        F.add("xian_zai")
    if re.search(r"(什么|谁|哪儿|哪里|哪)[^，。！？]{0,3}(都|也)", P) and "qword" in F:
        F.add("qword_dou")
        F.discard("qword")
    if re.search(r"(一点儿?|一[个次本句])[^，。！？]{0,3}(也|都)(不|没)", P):
        F.add("yi_ye_bu")
    if "的时候" in P:
        F.add("deshihou")
    if re.search(r"[一-鿿](以后|以前|之后|之前)", P):
        F.add("yihou")
    if re.search(r"还没(有)?", P) and ("还没" in P):
        F.add("haimei_ne")
    if re.search(r"没(有)?[^，。！？]{1,6}过", P) and "guo" in F:
        F.add("guo_neg")
    if re.search(r"会[^，。！？]{1,8}的[。！]", P) and "hui" in F:
        F.add("huide")
    if re.search(r"([一-鿿]{1,2})不\1", P):
        m = re.search(r"([一-鿿]{1,2})不\1", P)
        if m and m.group(0) not in ("差不多",) and not m.group(1).endswith("得"):
            F.add("shibushi" if m.group(1) in ("是", "对") and P.rstrip("？?。").endswith(m.group(0)) else "anota")
    for i, t in enumerate(T):
        if is_verb(t) and t[0] not in ("有", "是", "进行", "要", "过"):
            j = i + 1
            if j < n and T[j][0] == "了":
                j += 1
            if t[0].endswith("了") and len(t[0]) > 1:
                j = i + 1
            rest = "".join(x[0] for x in T[j:j + 3])
            m = re.match(r"(一|两|三|四|五|六|七|八|九|十|几|半)+个?(小时|天|年|个月|星期|分钟|会儿)", rest)
            if m and rest[m.end():m.end() + 1] not in ("内", "前", "后", "里", "以"):
                F.add("duration")
    return F
