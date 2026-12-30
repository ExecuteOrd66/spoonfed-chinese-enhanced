"""Patch an existing Spoonfed Chinese Enhanced Audio .apkg in-place with updated
remarks, tiers, CSS, and tutorial cards—preserving 100% of note GUIDs, card
positions, and audio media—and export BOTH:
  1. Spoonfed_Chinese_Enhanced_Audio.apkg         (full deck with Opus media)
  2. Spoonfed_Chinese_Enhanced_Audio_NoMedia.apkg (no-media update package for existing users)

Usage:
  python3 scripts/update_apkg.py <base_apkg> <out_dir>
"""
import html
import json
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
import grammar  # noqa: E402
import info_cards  # noqa: E402
import remarks as RM  # noqa: E402
import templates as T  # noqa: E402
import tones  # noqa: E402
from anki.collection import Collection, DeckIdLimit, ImportAnkiPackageRequest  # noqa: E402
from anki.import_export_pb2 import ExportAnkiPackageOptions, ImportAnkiPackageOptions  # noqa: E402
from wordfreq import top_n_list  # noqa: E402
import jieba  # noqa: E402

jieba.setLogLevel(60)
HAN = re.compile(r"[㐀-鿿]")
CLASSIFIERS = set("个本朵只张条件位杯瓶双块把辆台棵匹头支首篇封座间家碗盘")
BASICS = set("你我他她们的了是不在吗呢啊吧这那")
RANK = {w: n + 1 for n, w in enumerate(top_n_list("zh", 50000))}


def norm_hanzi(s):
    """Normalize dialogue newlines vs ' / ' and HTML entities for 1-to-1 matching."""
    s = html.unescape(tones.clean_field(s))
    s = re.sub(r"\s*/\s*|\s*\n\s*", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def pick_target(m, r, tier, chars_info, plain):
    w_list = [w for w, _ in (r or {}).get("W", [])]
    resolved_new = []
    for nw in tier.get("new", []):
        if not w_list or nw in w_list:
            resolved_new.append(nw)
        else:
            subs = [w for w in w_list if (w in nw or nw in w) and not (len(w) == 1 and w in BASICS)]
            if subs:
                subs.sort(key=lambda w: RANK.get(w, 60000), reverse=True)
                resolved_new.extend(subs)
            else:
                resolved_new.append(nw)
    cands = (
        ([m["w"]] if m["src"] == "inject" and m.get("w") else [])
        + resolved_new
        + list(tier.get("acquiring", []))
        + list(tier.get("rusty", []))
    )
    cands = [w[1:] if len(w) >= 3 and w[0] in CLASSIFIERS else w for w in cands]
    word = next((w for w in cands if w and w in plain and HAN.search(w)), "")
    if not word:
        toks = [w for w in jieba.lcut(plain, HMM=False) if HAN.search(w)]
        if toks:
            word = max(toks, key=lambda w: RANK.get(w, 60000))
    if not word:
        word = next((w for w in w_list if w and w in plain and HAN.search(w)), "")
    if not word:
        return "", "", 0
    k = plain.find(word)
    han_idx = [n for n, c in enumerate(plain) if tones.HAN.match(c)]
    pos = {p: n for n, p in enumerate(han_idx)}
    syl = []
    for off in range(len(word)):
        n = pos.get(k + off)
        if n is not None and n < len(chars_info) and chars_info[n][1]:
            syl.append(chars_info[n][1].lower())
    return word, " ".join(syl), RANK.get(word, 0)


def mark_target(hanzi_color, plain, word):
    k = plain.find(word) if word else -1
    if k < 0:
        return hanzi_color
    units = re.findall(r'<span[^>]*>[^<]*</span>|&[a-zA-Z#0-9]+;|<[^>]+>|.', hanzi_color, re.S)
    out, pos = [], 0
    for u in units:
        if u.startswith("<") and not u.startswith("<span"):
            out.append(u)
            continue
        if pos == k:
            out.append("<b>")
        out.append(u)
        pos += 1
        if pos == k + len(word):
            out.append("</b>")
    return "".join(out)


def main():
    base_apkg = os.path.abspath(sys.argv[1])
    out_dir = os.path.abspath(sys.argv[2])
    os.makedirs(out_dir, exist_ok=True)

    M = RM.load_merged()
    TIERS = RM.load_tiers()
    R = RM.load_effective_remarks()
    label2id = {v: k for k, v in grammar.LABEL.items()}

    # Build deduplicated sentence list matching build.py's exact order
    seen = set()
    dedup = []
    for i, m in enumerate(M):
        plain = tones.clean_field(m["hanzi"])
        if m["src"] != "spoonfed" and m["hanzi"] in seen:
            continue
        seen.add(plain)
        dedup.append((i, m))

    tmp = tempfile.mkdtemp(prefix="sf_update_")
    try:
        col = Collection(os.path.join(tmp, "collection.anki2"))
        col.import_anki_package(ImportAnkiPackageRequest(
            package_path=base_apkg,
            options=ImportAnkiPackageOptions(with_scheduling=False, with_deck_configs=True),
        ))

        # 1. Update Lapis note type CSS
        sent_nt = [m for m in col.models.all() if "Lapis Chinese" in m["name"]][0]
        sent_nt["css"] = T.LAPIS_MODEL["css"] + "\n" + T.LAPIS_EXTRA_CSS
        col.models.update_dict(sent_nt)

        # 2. Update InfoNote tutorial cards in place (preserving GUIDs)
        info_nt = [m for m in col.models.all() if m["name"] == "Spoonfed Info"][0]
        info_rows = col.db.all(
            "select c.due, n.id from cards c join notes n on n.id=c.nid where n.mid=? order by c.due",
            info_nt["id"],
        )
        assert len(info_rows) == len(info_cards.INFO_CARDS), (len(info_rows), len(info_cards.INFO_CARDS))
        for (_, nid), ic in zip(info_rows, info_cards.INFO_CARDS):
            note = col.get_note(nid)
            note["Title"] = ic["title"]
            note["Text"] = ic["text"].strip()
            col.update_note(note)

        # 3. Update all 8,792 sentence notes in place (preserving GUIDs, media, MiscInfo, due)
        sent_rows = col.db.all(
            "select c.due, n.id from cards c join notes n on n.id=c.nid where n.mid=? order by c.due",
            sent_nt["id"],
        )
        assert len(sent_rows) == len(dedup), (len(sent_rows), len(dedup))

        updated = 0
        for (due, nid), (mi, m) in zip(sent_rows, dedup):
            note = col.get_note(nid)
            if m["src"] == "spoonfed":
                assert note["SpoonfedID"] == str(m["id"]), (mi, due, note["SpoonfedID"], m["id"])
            else:
                assert norm_hanzi(note["Hanzi"]) == norm_hanzi(m["hanzi"]), (
                    mi, due, note["Hanzi"], m["hanzi"]
                )
            plain = tones.clean_field(note["Hanzi"])
            hz_col, py_col, st = tones.colorize(note["Hanzi"], note["Pinyin"])
            r = R.get(str(mi))
            t = TIERS[mi]
            if r:
                gids = [label2id[l] for l in t["explain"] if l in label2id]
                remarks_html = RM.expand(r, st["chars_info"], plain, gids, tier_info=t)
                note["MainDefinition"] = remarks_html
                note["English"] = html.escape(r["T"], quote=False)
                # Refresh tier tag without touching other tags
                tags = [tg for tg in note.tags if tg not in ("tierF", "tierS")]
                tags.append("tier" + t["tier"])
                note.tags = tags
            target, target_py, rank = pick_target(m, r, t, st["chars_info"], plain)
            note["Expression"] = target
            note["ExpressionReading"] = target_py
            note["Sentence"] = mark_target(hz_col, plain, target)
            note["PinyinColor"] = py_col
            note["FreqSort"] = str(rank) if rank else ""
            col.update_note(note)
            updated += 1

        did = [dk.id for dk in col.decks.all_names_and_ids() if dk.name != "Default"][0]
        full_out = os.path.join(out_dir, "Spoonfed_Chinese_Enhanced_Audio.apkg")
        nomedia_out = os.path.join(out_dir, "Spoonfed_Chinese_Enhanced_Audio_NoMedia.apkg")

        n_full = col.export_anki_package(
            out_path=full_out,
            options=ExportAnkiPackageOptions(with_scheduling=False, with_deck_configs=True, with_media=True, legacy=True),
            limit=DeckIdLimit(did),
        )
        n_nomedia = col.export_anki_package(
            out_path=nomedia_out,
            options=ExportAnkiPackageOptions(with_scheduling=False, with_deck_configs=True, with_media=False, legacy=True),
            limit=DeckIdLimit(did),
        )
        print(f"Updated {updated} sentence notes + {len(info_rows)} info notes.")
        print(f"Exported FULL:     {n_full} notes -> {full_out} ({os.path.getsize(full_out)/1024/1024:.1f} MB)")
        print(f"Exported NO-MEDIA: {n_nomedia} notes -> {nomedia_out} ({os.path.getsize(nomedia_out)/1024/1024:.1f} MB)")
        col.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
