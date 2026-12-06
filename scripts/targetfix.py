"""Second-pass fixes after the external (Sol) review.

1. Injected sentences exist to teach one word (merged.json `w`). Where that word is met for the
   first time and the remarks don't gloss it, add it as the first glossed word (Tier S: Phrase/Meaning),
   using the CC-CEDICT-derived meaning from inject/targets.json.
2. Hand fixes from the review sample (MANUAL below).
3. Text/pinyin fixes go to inject/merged.json directly (PINYIN, TEXT below).
Writes translate/target_fixes.json, applied by build.py after qa_fixes.json."""
import json, re, sys

MANUAL = {
    # merged index: changes to the remark entry
    49: dict(G="很 also goes before verbs of feeling such as 喜欢 and 想: 很喜欢 = like very much. Before a plain "
               "adjective it is normally required: 他很好 = he is fine. Formula: S + 很 + 喜欢 / adj."),
    499: dict(W=[["话", "words; what someone says (我说的 \"that I said\" describes 话)"]]),
    3217: dict(W=[["累坏", "worn out; exhausted (坏 after 累 intensifies: \"tired to breaking point\")"]],
               N="累坏了 is much stronger than 累了: completely worn out."),
    3504: dict(T="On the one hand he's smart; on the other, he works very hard.",
               W=[["另一方面", "on the other hand (pairs with 一方面 \"on the one hand\")"]], N=""),
    3900: dict(T="There's a live broadcast of a soccer match tonight.",
               W=[["直播", "live broadcast; to broadcast live"], ["足球", "soccer; football (足 foot + 球 ball)"]]),
    4571: dict(W=[["玫瑰", "rose"]]),
    6397: dict(W=[["伯父", "uncle (specifically: father's older brother)"]]),
    8367: dict(N="根据…显示 is common in everyday speech, though style guides prefer 根据天气预报… or 天气预报显示…"),
}
PINYIN = {4571: "Tā shǒu lǐ názhe yī duǒ méigui.",
          6582: "Màikè hé tā mèimei huì shuō Fǎyǔ, dàn bù huì shuō Rìyǔ.",
          6099: "Tiān'ānmén Guǎngchǎng wèiyú Běijīng Shì zhōngxīn."}
TEXT = {3504: ("他很聪明，另一方面，他也很努力。", "他一方面很聪明，另一方面也很努力。",
               "Tā yī fāngmiàn hěn cōngming, lìng yī fāngmiàn yě hěn nǔlì.")}


def main():
    M = json.load(open("inject/merged.json", encoding="utf8"))
    R = json.load(open("translate/remarks.json", encoding="utf8"))
    R.update(json.load(open("translate/qa_fixes.json", encoding="utf8")))
    tg = json.load(open("inject/targets.json", encoding="utf8"))
    en = {}
    for v in tg.values():
        for x in v:
            en.setdefault(x["w"], x["en"])
    # text / pinyin
    for i, (old, new, py) in TEXT.items():
        if M[i]["hanzi"] == old:
            M[i]["hanzi"], M[i]["pinyin"] = new, py
    for i, py in PINYIN.items():
        if M[i]["pinyin"] != py:
            M[i].setdefault("pinyin_src", M[i]["pinyin"])
            M[i]["pinyin"] = py
    json.dump(M, open("inject/merged.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)

    out, glossed, added = {}, set(), 0
    for i, e in enumerate(M):
        r = R.get(str(i))
        if not r:
            continue
        r = dict(r)
        if i in MANUAL:
            r.update(MANUAL[i])
            if not r.get("N"):
                r.pop("N", None)
            out[str(i)] = r
        ws = [w for w, _ in r.get("W", [])]
        w = e.get("w")
        if (e["src"] == "inject" and w and w in e["hanzi"] and w not in glossed
                and not any(w in x for x in ws) and w in en):
            mean = re.sub(r"\s*\(.*?\)\s*", " ", en[w]).strip(" ;") or en[w]
            r["W"] = [[w, mean]] + list(r.get("W", []))
            out[str(i)] = r
            added += 1
            ws.append(w)
        glossed.update(ws)
    json.dump(out, open("translate/target_fixes.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("target glosses added", added, "entries", len(out))


if __name__ == "__main__":
    main()
