"""Tone engine: align a sentence's Hanzi with its (hand-written) pinyin,
compute citation + spoken (sandhi) tones, and emit coloured HTML.

Colour = citation (dictionary) tone, so a character always has the same
colour. Where the spoken tone differs (3-3 sandhi, 一, 不) the syllable
gets class `sN` (spoken tone N) which the card CSS renders as an
underline in the spoken tone's colour, plus a tooltip.
"""
import html
import re
import unicodedata
from functools import lru_cache

from pypinyin import Style, pinyin as _pp
from pypinyin.pinyin_dict import pinyin_dict

TONE_MARKS = {
    "ā": ("a", 1), "á": ("a", 2), "ǎ": ("a", 3), "à": ("a", 4),
    "ē": ("e", 1), "é": ("e", 2), "ě": ("e", 3), "è": ("e", 4),
    "ī": ("i", 1), "í": ("i", 2), "ǐ": ("i", 3), "ì": ("i", 4),
    "ō": ("o", 1), "ó": ("o", 2), "ǒ": ("o", 3), "ò": ("o", 4),
    "ū": ("u", 1), "ú": ("u", 2), "ǔ": ("u", 3), "ù": ("u", 4),
    "ǖ": ("ü", 1), "ǘ": ("ü", 2), "ǚ": ("ü", 3), "ǜ": ("ü", 4),
    "ń": ("n", 2), "ň": ("n", 3), "ǹ": ("n", 4), "ḿ": ("m", 2),
}
MARK_OF = {(b, t): m for m, (b, t) in TONE_MARKS.items()}
HAN = re.compile(r"[㐀-鿿豈-﫿]")


def strip_tone(s):
    out, tone = [], 5
    for ch in s:
        if ch in TONE_MARKS:
            b, tone = TONE_MARKS[ch]
            out.append(b)
        else:
            out.append(ch)
    return "".join(out).replace("v", "ü"), tone


def _build_inventory():
    inv = set()
    for readings in pinyin_dict.values():
        for r in readings.split(","):
            inv.add(strip_tone(r.lower())[0])
    inv |= {"r", "ê", "m", "n", "ng", "hm", "hng", "yo", "lo"}
    return inv


INVENTORY = _build_inventory()
MAXLEN = max(len(s) for s in INVENTORY)


def split_word(word):
    return _split_word(word, True) or _split_word(word, False)


@lru_cache(maxsize=None)
def _split_word(word, strict):
    """Split a pinyin word (letters only, may contain tone marks) into
    syllables. Returns list of (surface, base, tone) or None."""
    low = word.lower()
    base = strip_tone(low)[0]
    n = len(low)
    best = {0: []}
    for i in range(n):
        if i not in best:
            continue
        for j in range(i + 1, min(n, i + MAXLEN + 1) + 1):
            seg_base = base[i:j]
            if seg_base not in INVENTORY:
                continue
            if strict and i > 0 and seg_base[0] in "aoeê" and seg_base != "r":
                continue  # would need an apostrophe
            if seg_base == "r" and j != n:
                continue  # erhua only at word end
            if sum(c in TONE_MARKS for c in low[i:j]) > 1:
                continue
            cand = best[i] + [(i, j)]
            if j not in best or len(cand) < len(best[j]):
                best[j] = cand
    if n not in best:
        return None
    return [(word[i:j], base[i:j], strip_tone(low[i:j])[1]) for i, j in best[n]]


PY_TOKEN = re.compile(r"[A-Za-zÀ-ɏḀ-ỿüÜ]+")


def tokenize_pinyin(text):
    """Yield ('syl', surface, base, tone) and ('raw', text) pieces, so the
    original pinyin string can be re-emitted with spans."""
    pieces = []
    pos = 0
    for m in PY_TOKEN.finditer(text):
        if m.start() > pos:
            pieces.append(("raw", text[pos:m.start()]))
        word = m.group(0)
        sp = split_word(word)
        if sp is None:
            pieces.append(("raw", word))
        else:
            for surf, base, tone in sp:
                pieces.append(("syl", surf, base, tone))
        pos = m.end()
    if pos < len(text):
        pieces.append(("raw", text[pos:]))
    return pieces


@lru_cache(maxsize=None)
def char_readings(ch):
    """All toneless readings pypinyin knows for a char + default tone."""
    r = pinyin_dict.get(ord(ch))
    if not r:
        return (), 5
    rs = [strip_tone(x.lower()) for x in r.split(",")]
    return tuple(b for b, _ in rs), rs[0][1]


def sentence_default_tones(hanzi_chars):
    s = "".join(hanzi_chars)
    res = _pp(s, style=Style.TONE3, neutral_tone_with_five=True, errors=lambda x: [["?"] for _ in x])
    out = []
    for r in res:
        p = r[0]
        if p and p[-1].isdigit():
            out.append((p[:-1].replace("v", "ü"), int(p[-1])))
        else:
            out.append((p, 5))
    return out


def align(chars, syls):
    """DP alignment of hanzi chars to pinyin syllables (base strings).
    Returns list mapping char index -> syllable index or None."""
    n, m = len(chars), len(syls)
    INF = 10 ** 9
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    bt = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            v = dp[i][j]
            if v == INF:
                continue
            if i < n and j < m:
                reads, _ = char_readings(chars[i])
                b = syls[j]
                if b in reads or (chars[i] == "儿" and b in ("r", "er")):
                    c = 0
                elif reads and any(_close(b, r) for r in reads):
                    c = 1
                else:
                    c = 3
                if v + c < dp[i + 1][j + 1]:
                    dp[i + 1][j + 1] = v + c
                    bt[i + 1][j + 1] = (i, j, "m")
            if i < n and v + 2 < dp[i + 1][j]:
                dp[i + 1][j] = v + 2
                bt[i + 1][j] = (i, j, "c")
            if j < m and v + 2 < dp[i][j + 1]:
                dp[i][j + 1] = v + 2
                bt[i][j + 1] = (i, j, "s")
    mapping = [None] * n
    i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, kind = bt[i][j]
        if kind == "m":
            mapping[pi] = pj
        i, j = pi, pj
    return mapping, dp[n][m]


def _close(a, b):
    # same initial letter & length-ish: tolerate typos (zhuo/zhua, etc.)
    return a[:2] == b[:2] or a[-2:] == b[-2:]


NUMERALS = set("零〇一二三四五六七八九十百千万亿两")
NUM_NEXT_KEEP = NUMERALS | set("月号日")


def compute_sandhi(units):
    """units: list of dicts with 'ch','tone' (citation, from pinyin) in
    order; None entries mark phrase breaks (punctuation). Sets 'spoken'."""
    for u in units:
        if u is not None:
            u["spoken"] = u["tone"]

    def nxt(k):
        return units[k + 1] if k + 1 < len(units) and units[k + 1] is not None else None

    def prv(k):
        return units[k - 1] if k > 0 and units[k - 1] is not None else None

    # 一 and 不 first (they change what 3-3 sees only marginally)
    for k, u in enumerate(units):
        if u is None:
            continue
        n, p = nxt(k), prv(k)
        if u["ch"] == "一" and u["tone"] in (1, 2, 4):
            u["tone"] = 1  # citation
            u["spoken"] = 1
            if n is None:
                continue
            if p is not None and (p["ch"] in NUMERALS or p["ch"] == "第"):
                continue
            if n["ch"] in NUM_NEXT_KEEP:
                continue
            if p is not None and p["ch"] == n["ch"]:
                u["spoken"] = 5  # 看一看
                continue
            nt = n["cite_hint"] if n["tone"] == 5 else n["tone"]
            u["spoken"] = 2 if nt == 4 else 4
        elif u["ch"] == "不" and u["tone"] in (2, 4):
            u["tone"] = 4
            u["spoken"] = 4
            if n is None:
                continue
            nt = n["cite_hint"] if n["tone"] == 5 else n["tone"]
            if nt == 4:
                u["spoken"] = 2
    # 3-3 sandhi: within each phrase, every 3rd tone directly followed by
    # another (spoken) 3rd tone becomes 2. Applied right-to-left on runs.
    k = len(units) - 1
    while k >= 0:
        u = units[k]
        if u is not None and u["spoken"] == 3:
            j = k
            while j - 1 >= 0 and units[j - 1] is not None and units[j - 1]["spoken"] == 3:
                j -= 1
            for t in range(j, k):
                units[t]["spoken"] = 2
                if t < k - 1:
                    units[t]["maybe"] = True
            k = j - 1
        else:
            k -= 1


def clean_field(s):
    s = html.unescape(s.replace("&nbsp;", " "))
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = unicodedata.normalize("NFC", s).replace("ɡ", "g")
    return s


def esc(s):
    return html.escape(s, quote=False).replace("\n", "<br>")


def colorize(hanzi_raw, pinyin_raw):
    """Return (hanzi_html, pinyin_html, stats)."""
    hz = clean_field(hanzi_raw)
    py = clean_field(pinyin_raw)
    pieces = tokenize_pinyin(py)
    syl_idx = [k for k, p in enumerate(pieces) if p[0] == "syl"]
    syls = [pieces[k][2] for k in syl_idx]
    chars = [c for c in hz if HAN.match(c)]
    mapping, cost = align(chars, syls)
    defaults = sentence_default_tones(chars) if chars else []

    # build units in hanzi order, with phrase breaks at punctuation/newlines
    units, char_unit = [], {}
    ci = 0
    for c in hz:
        if HAN.match(c):
            sj = mapping[ci]
            dtone = defaults[ci][1] if ci < len(defaults) else 5
            readings, cite_default = char_readings(c)
            if sj is not None:
                tone = pieces[syl_idx[sj]][3]
            else:
                tone = dtone
            u = {"ch": c, "tone": tone, "syl": sj, "cite_hint": cite_default if cite_default else dtone}
            # neutral syllables: hint = the char's own citation tone
            if tone == 5:
                u["cite_hint"] = cite_default
            char_unit[ci] = len(units)
            units.append(u)
            ci += 1
        elif c.isspace():
            continue
        elif c.isalnum():
            units.append(None)  # latin/digits: break sandhi chains
        else:
            units.append(None)
    compute_sandhi(units)

    syl_tone = {}
    syl_maybe = {}
    for u in units:
        if u is not None and u["syl"] is not None:
            syl_tone[u["syl"]] = (u["tone"], u["spoken"])
            syl_maybe[u["syl"]] = u.get("maybe")

    # per-character info for downstream tools: (char, pinyin surface or None, cite, spoken, maybe)
    chars_info = []
    for k in range(len(chars)):
        u = units[char_unit[k]]
        surf = pieces[syl_idx[u["syl"]]][1] if u["syl"] is not None else None
        chars_info.append((u["ch"], surf, u["tone"], u["spoken"], bool(u.get("maybe"))))

    # hanzi html
    out = []
    ci = 0
    for c in hz:
        if HAN.match(c):
            u = units[char_unit[ci]]
            b = syls[u["syl"]] if u["syl"] is not None else (defaults[ci][0] if ci < len(defaults) else None)
            out.append(_span(c, u["tone"], u["spoken"], c, b, u.get("maybe")))
            ci += 1
        else:
            out.append(esc(c))
    hanzi_html = "".join(out)

    # pinyin html
    out = []
    sj = 0
    for p in pieces:
        if p[0] == "raw":
            out.append(esc(p[1]))
        else:
            surf, base, tone = p[1], p[2], p[3]
            if sj not in syl_tone and tone == 5:
                out.append(esc(surf))  # e.g. English names in the pinyin
                sj += 1
                continue
            cite, spoken = syl_tone.get(sj, (tone, tone))
            if cite != tone and tone != 5:
                cite = tone  # trust the written mark for the pinyin line
            if tone == 5 and cite != 5:
                cite = 5
            out.append(_span(esc(surf), cite, spoken, surf, base, syl_maybe.get(sj)))
            sj += 1
    pinyin_html = "".join(out)
    unmatched = sum(1 for x in mapping if x is None)
    return hanzi_html, pinyin_html, {"chars": len(chars), "syls": len(syls), "unmatched": unmatched, "cost": cost,
                                     "chars_info": chars_info}


TONE_NAMES = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "neutral"}


def mark(base, tone):
    """Put a tone mark on a toneless base syllable (standard placement)."""
    if tone == 5:
        return base
    for v in ("a", "e"):
        if v in base:
            return base.replace(v, MARK_OF[(v, tone)], 1)
    if "ou" in base:
        return base.replace("o", MARK_OF[("o", tone)], 1)
    for k in range(len(base) - 1, -1, -1):
        if base[k] in "aeiouü":
            return base[:k] + MARK_OF[(base[k], tone)] + base[k + 1:]
    return base


def _span(text, cite, spoken, label, base=None, maybe=False):
    if spoken != cite and spoken is not None:
        tip = f"{TONE_NAMES[cite]} tone, spoken as {TONE_NAMES[spoken]}"
        if base:
            tip = f"{mark(base, cite)} → {'often ' if maybe else ''}said {mark(base, spoken)}"
        cls = f"t{cite} s{spoken}" + (" maybe" if maybe else "")
        return f'<span class="{cls}" title="{html.escape(tip)}">{text}</span>'
    return f'<span class="t{cite}">{text}</span>'


if __name__ == "__main__":
    import sys
    for h, p in [("你好！", "Nǐ hǎo!"), ("我们爬上了一个陡坡。", "Wǒmen páshàng le yī gè dǒupō."),
                 ("妈妈和孩子们一起玩儿。", "Māma hé háizimen yīqǐ wánr."), ("我不是学生。", "Wǒ bù shì xuésheng."),
                 ("据最少的估计，也要花3000日元。", "Jù zuìshǎo de gūjì, yě yào huā sānqiān rìyuán."),
                 ("他们的女儿很可爱。", "Tāmen de nǚ'ér hěn kě'ài."), ("我也很想买。", "Wǒ yě hěn xiǎng mǎi.")]:
        print(colorize(h, p))
