"""Build the two Spoonfed decks.

usage: python build.py <scratch_root> <out_dir>
  A: Spoonfed Chinese - Audio Sentences (tone colours)
  B: Spoonfed Chinese + Remembering the Hanzi - Listening & Reading
"""
import hashlib
import html
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
import info_cards  # noqa: E402
import order  # noqa: E402
import templates as T  # noqa: E402
import tones  # noqa: E402
from anki.collection import Collection, DeckIdLimit  # noqa: E402
from anki.import_export_pb2 import ExportAnkiPackageOptions  # noqa: E402

ROOT = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])
os.chdir(ROOT)
X = os.path.join(ROOT, "x")
HAN = re.compile(r"[㐀-鿿]")

# ---------------------------------------------------------------- fixes
# Text corrected to match the (human) recording, per community errata.
TEXT_FIX = {
    1419644212879: dict(Hanzi="我看见孩子上了车。", Pinyin="Wǒ kànjiàn háizi shàng le chē.",
                        English="I saw the child get on the bus.",
                        why="Recording says 我, not 我们; text changed to match the audio."),
    1419644213399: dict(Hanzi="明天下午之前我会把它完成。", Pinyin="Míngtiān xiàwǔ zhīqián wǒ huì bǎ tā wánchéng.",
                        why="Recording says 会, not 将; text changed to match the audio."),
    1419644219038: dict(Hanzi="他正坐在会议室里。", Pinyin="Tā zhèng zuòzài huìyìshì lǐ.",
                        English="He's sitting in the meeting room.",
                        why="Recording includes 里; text and translation (was 'waiting room') corrected."),
    1419644217590: dict(Hanzi="我戴着耳机听音乐。", Pinyin="Wǒ dài zhe ěrjī tīng yīnyuè.",
                        English="I'm listening to music through earphones.",
                        why="Recording says 我, not 她; text changed to match the audio."),
    1419644219319: dict(Hanzi="我觉得电视节目的内容太庸俗。", Pinyin="Wǒ juéde diànshì jiémù de nèiróng tài yōngsú.",
                        English="I think the TV program is too vulgar.",
                        why="Recording says 我, not 他; text changed to match the audio."),
    1419644217655: dict(Hanzi="他们妒嫉我们的成功。", Pinyin="Tāmen dùjí wǒmen de chénggōng.",
                        why="Recording says 妒嫉 (a variant of 嫉妒); text changed to match the audio."),
    1419644218776: dict(Pinyin="Tán jítā de nà ge nánhái shì wǒ dìdi.",
                        why="Pinyin fixed: 弹 is tán here (was dàn)."),
    1419644219056: dict(Hanzi="在有些国家乌鸦是不祥的象征。",
                        why="不详 (unclear) corrected to 不祥 (ominous); both are pronounced bùxiáng."),
    1419644216092: dict(Hanzi="他更改了他的计划表。", why="Variant 计画 replaced by the standard 计划."),
    1419644220731: dict(Hanzi="今天是三十一日。",
                        why="Text said 卅一 (an old way of writing 31); the recording says 三十一."),
    1419644215986: dict(English="According to the lowest estimate, it will cost three thousand yen.",
                        why="Translation fixed: 3000 is three thousand (was thirty thousand)."),
}
# Recordings that are cut off / contain another sentence / don't match:
# replaced with neural TTS; original kept in AudioOriginal.
TTS_REPLACED = {
    1419644217057: "No recording existed for this sentence.",
    1419644213558: "Original recording is cut off.",
    1419644216334: "Original recording says 她/他 instead of 我.",
    1419644216371: "Original recording doesn't match the text.",
    1419644216513: "Original recording is cut off.",
    1419644216769: "Original recording contains two sentences.",
    1419644217703: "Original recording mispronounces 捉 as zhuā.",
    1419644213125: "Original recording contains an extra sentence.",
    1419644218575: "Original recording is cut off at the start.",
    1419644218635: "Original recording is a different sentence.",
    1419644219145: "Original recording mispronounces 弹.",
    1419644217228: "Original recording is cut off at the start.",
    1419644214132: "Original recording says 他 instead of 你.",
    1419644217589: "Original recording is a very different sentence.",
    1419644216929: "Original recording is cut off at both ends.",
}
TTS_DIR = os.path.join(ROOT, "tts2", "out")


def guid_for(*parts):
    h = hashlib.sha1("|".join(map(str, parts)).encode()).digest()
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%&()*+,-./:;<=>?@[]^_`{|}~"
    n = int.from_bytes(h[:8], "big")
    s = ""
    while n:
        n, r = divmod(n, len(alphabet))
        s += alphabet[r]
    return s


# ---------------------------------------------------------------- media
def media_index(folder):
    m = json.load(open(os.path.join(folder, "media"), encoding="utf8"))
    return {name: os.path.join(folder, num) for num, name in m.items()}


SF_MEDIA = media_index(os.path.join(X, "sf"))
OG_MEDIA = media_index(os.path.join(X, "orig"))
RTH_MEDIA = media_index(os.path.join(X, "rth"))


def find_audio(name):
    return SF_MEDIA.get(name) or OG_MEDIA.get(name)


OGG_CACHE = os.path.join(ROOT, "build", "ogg")
AUDIO_EXT = (".mp3", ".wav", ".m4a")


def ogg_name(name):
    return os.path.splitext(name)[0] + ".ogg"


def ogg_path(src):
    return os.path.join(OGG_CACHE, hashlib.sha1(os.path.abspath(src).encode()).hexdigest() + ".ogg")


def transcode_all(srcs):
    """Opus-in-Ogg, mono 32 kbps (transparent for speech), in parallel."""
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(OGG_CACHE, exist_ok=True)
    todo = [s for s in dict.fromkeys(srcs) if not os.path.exists(ogg_path(s))]

    def one(src):
        dst = ogg_path(src)
        tmp = dst + ".part.ogg"
        r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", src, "-vn", "-map_metadata", "-1",
                            "-c:a", "libopus", "-b:a", "32k", "-ac", "1", "-ar", "48000",
                            "-application", "audio", tmp], capture_output=True, text=True)
        if r.returncode:
            return (src, r.stderr[-300:])
        os.replace(tmp, dst)
        return None
    with ThreadPoolExecutor(14) as ex:
        errs = [e for e in ex.map(one, todo) if e]
    print(f"transcoded {len(todo)} files to opus, {len(errs)} errors", flush=True)
    for e in errs[:10]:
        print("  ", e)
    assert not errs


# ---------------------------------------------------------------- errata
ERRATA = {}        # all community errata (translation/pinyin ones are fixed by the new translations + pinyin fixes)
ERRATA_AUDIO = {}  # the ones about the recording, still worth showing
for e in json.load(open(os.path.join(X, "errata.json"), encoding="utf8")):
    for nid in e["nids"]:
        ERRATA.setdefault(nid, []).append(e["text"])
        if e.get("audio"):
            ERRATA_AUDIO.setdefault(nid, []).append(e["text"])


def load_sentences():
    sf = sqlite3.connect(os.path.join(X, "sf", "collection.anki21"))
    rows = sf.execute(
        "select n.id, n.guid, n.flds from notes n join cards c on c.nid = n.id order by c.due, n.id").fetchall()
    out = []
    for nid, guid, flds in rows:
        english, pinyin, hanzi, audio = flds.split("\x1f")
        rec = dict(nid=nid, guid=guid, English=english, Pinyin=pinyin, Hanzi=hanzi, notes=[], tags=["spoonfed"])
        snd = re.findall(r"\[sound:([^\]]+)\]", audio)
        src = find_audio(snd[0]) if snd else None
        rec["audio_src"] = src
        rec["audio_name"] = "spoonfed_" + ogg_name(snd[0]) if src else None
        rec["orig_audio_name"] = rec["audio_name"]
        rec["orig_audio_src"] = src
        if nid in TEXT_FIX:
            fx = TEXT_FIX[nid]
            for k in ("Hanzi", "Pinyin", "English"):
                if k in fx:
                    rec[k] = html.escape(fx[k], quote=False) if k == "English" else fx[k]
            rec["notes"].append("Fixed: " + fx["why"])
            rec["tags"].append("fixed")
        if nid in TTS_REPLACED:
            rec["audio_src"] = os.path.join(TTS_DIR, f"spoonfed_tts_{nid}.mp3")
            rec["audio_name"] = f"spoonfed_tts_{nid}.ogg"
            rec["notes"].append("Audio re-dictated with neural TTS (Microsoft Xiaoxiao): "
                                + TTS_REPLACED[nid]
                                + (" The original is kept in the AudioOriginal field." if rec["orig_audio_name"] else ""))
            rec["tags"].append("tts")
        if nid in ERRATA_AUDIO and nid not in TEXT_FIX and nid not in TTS_REPLACED:
            for t in ERRATA_AUDIO[nid]:
                rec["notes"].append("Community errata (Tclack88): " + html.escape(t).replace("\n", " / "))
            rec["tags"].append("errata")
        assert rec["audio_src"] and os.path.exists(rec["audio_src"]), (nid, hanzi)
        hz, py, st = tones.colorize(rec["Hanzi"], rec["Pinyin"])
        rec["HanziColor"], rec["PinyinColor"] = hz, py
        rec["plain_hanzi"] = tones.clean_field(rec["Hanzi"])
        out.append(rec)
    return out


# ---------------------------------------------------------------- merged order + added sentences + remarks
import remarks as RM  # noqa: E402
ADD_TTS = os.path.join(ROOT, "tts3", "out")
VOICE_NAME = ["Xiaoxiao (female)", "Yunxi (male)"]


def add_name(h):
    return "spoonfed_add_" + hashlib.sha1(h.encode()).hexdigest()[:12]


_RANK = None
CLASSIFIERS = set("个本朵只张条件位杯瓶双块把辆台棵匹头支首篇封座间家碗盘")


def pick_target(rec, r, tier, chars_info):
    """The card's i+1 word: first glossed word that occurs in the sentence, else the first new word,
    else the sentence's least frequent word. Returns (word, spaced pinyin, wordfreq rank)."""
    global _RANK
    from wordfreq import top_n_list
    import jieba
    if _RANK is None:
        _RANK = {w: n + 1 for n, w in enumerate(top_n_list("zh", 50000))}
    plain = rec["plain_hanzi"]
    # headword: injected word, else new (using corrected W split if jieba merged a bad token), else acquiring/rusty
    w_list = [w for w, _ in (r or {}).get("W", [])]
    resolved_new = []
    basics = set("你我他她们的了是不在吗呢啊吧这那")
    for nw in tier.get("new", []):
        if not w_list or nw in w_list:
            resolved_new.append(nw)
        else:
            subs = [w for w in w_list if (w in nw or nw in w) and not (len(w) == 1 and w in basics)]
            if subs:
                subs.sort(key=lambda w: _RANK.get(w, 60000), reverse=True)
                resolved_new.extend(subs)
            else:
                resolved_new.append(nw)
    cands = (
        ([rec["inject_w"]] if rec.get("inject_w") else [])
        + resolved_new
        + list(tier.get("acquiring", []))
        + list(tier.get("rusty", []))
    )
    # don't bold a measure-word fragment (本书, 朵玫瑰): drop a leading classifier
    cands = [w[1:] if len(w) >= 3 and w[0] in CLASSIFIERS else w for w in cands]
    word = next((w for w in cands if w and w in plain and HAN.search(w)), "")
    if not word:
        toks = [w for w in jieba.lcut(plain, HMM=False) if HAN.search(w)]
        if toks:
            word = max(toks, key=lambda w: _RANK.get(w, 60000))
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
    return word, " ".join(syl), _RANK.get(word, 0)


def load_all():
    """Spoonfed + injected + travel sentences in study order, with RemarksBack."""
    by_nid = {r["nid"]: r for r in load_sentences()}
    merged = json.load(open(os.path.join(ROOT, "inject", "merged.json"), encoding="utf8"))
    rpath = os.path.join(ROOT, "translate", "remarks.json")
    R = json.load(open(rpath, encoding="utf8")) if os.path.exists(rpath) else {}
    qpath = os.path.join(ROOT, "translate", "qa_fixes.json")
    if os.path.exists(qpath):
        R.update(json.load(open(qpath, encoding="utf8")))
    tpath = os.path.join(ROOT, "translate", "target_fixes.json")      # post-review fixes (targetfix.py)
    if os.path.exists(tpath):
        R.update(json.load(open(tpath, encoding="utf8")))
    import grammar
    label2id = {v: k for k, v in grammar.LABEL.items()}
    TIERS = json.load(open(os.path.join(ROOT, "translate", "tiers.json"), encoding="utf8"))
    added = [x for x in merged if x["src"] in ("inject", "travel")]
    voice_of = {x["hanzi"]: k % 2 for k, x in enumerate(added)}   # same alternation as tts_inject.py
    out, seen = [], set()
    n_rem = 0
    for i, m in enumerate(merged):
        if m["src"] == "spoonfed":
            rec = dict(by_nid[m["id"]])
            rec["notes"] = list(rec["notes"]); rec["tags"] = list(rec["tags"])
            if m.get("pinyin_src") and m["pinyin"] != m["pinyin_src"]:
                rec["Pinyin"] = m["pinyin"]
                rec["notes"].append("Fixed: pinyin corrected (was: " + html.escape(m["pinyin_src"]) + ").")
                if "fixed" not in rec["tags"]:
                    rec["tags"].append("fixed")
            rec["EnglishSpoonfed"] = rec["English"]
        else:
            if m["hanzi"] in seen:
                continue                      # same sentence picked for two target words
            v = voice_of[m["hanzi"]]
            src = os.path.join(ADD_TTS, add_name(m["hanzi"]) + ".mp3")
            assert os.path.exists(src), m["hanzi"]
            kind = "travel phrase" if m["src"] == "travel" else "high-frequency word"
            why = (f"Added {kind} sentence (not in the original Spoonfed deck)"
                   + (f" to teach <b>{html.escape(m['w'])}</b>" if m.get("w") else "") + ". "
                   f"Audio: neural TTS, {VOICE_NAME[v]}.")
            rec = dict(nid=None, guid=None, Hanzi=m["hanzi"], Pinyin=m["pinyin"],
                       English=html.escape(m.get("english", ""), quote=False), EnglishSpoonfed="",
                       notes=[why], tags=["added", m["src"]], audio_src=src,
                       audio_name=add_name(m["hanzi"]) + ".ogg", orig_audio_name=None, orig_audio_src=None,
                       plain_hanzi=tones.clean_field(m["hanzi"]))
            rec["audio_name"] = add_name(m["hanzi"]) + ".ogg"
        seen.add(tones.clean_field(rec["Hanzi"]))
        hz, py, st = tones.colorize(rec["Hanzi"], rec["Pinyin"])
        rec["HanziColor"], rec["PinyinColor"] = hz, py
        rec["plain_hanzi"] = tones.clean_field(rec["Hanzi"])
        r = R.get(str(i))
        if r:
            gids = [label2id[l] for l in TIERS[i]["explain"] if l in label2id]
            rec["RemarksBack"] = RM.expand(r, st["chars_info"], rec["plain_hanzi"], gids, tier_info=TIERS[i])
            rec["English"] = html.escape(r["T"], quote=False)
            rec["tags"].append("tier" + r["tier"])
            n_rem += 1
        else:
            rec["RemarksBack"] = ""
        rec["inject_w"] = m.get("w") if m["src"] == "inject" else None
        rec["key"] = rec["guid"] or ("add|" + rec["plain_hanzi"])
        rec["target"], rec["target_py"], rec["target_rank"] = pick_target(rec, r, TIERS[i], st["chars_info"])
        out.append(rec)
    print(f"sentences {len(out)}, with remarks {n_rem}", flush=True)
    return out


# ---------------------------------------------------------------- notetypes
def add_field(mm, m, name):
    mm.add_field(m, mm.new_field(name))


LAPIS_EXTRA_FIELDS = ["Hanzi", "Pinyin", "English", "PinyinColor"]


def make_lapis_notetype(col, name, with_reading):
    mm = col.models
    m = mm.new(name)
    fields = list(T.LAPIS_MODEL["flds"]) + LAPIS_EXTRA_FIELDS
    if with_reading:
        fields.append("Keywords")
    fields += ["Notes", "AudioOriginal", "SpoonfedID", "EnglishSpoonfed"]
    for f in fields:
        add_field(mm, m, f)
    for tname, q, a in T.lapis_templates(with_reading):
        t = mm.new_template(tname)
        t["qfmt"], t["afmt"] = q, a
        mm.add_template(m, t)
    m["css"] = T.LAPIS_MODEL["css"] + "\n" + T.LAPIS_EXTRA_CSS
    m["sortf"] = fields.index("Hanzi")
    mm.add(m)
    return mm.by_name(name)


def mark_target(hanzi_color, plain, word):
    """Wrap the target word's character spans in <b> inside the tone-coloured sentence."""
    k = plain.find(word) if word else -1
    if k < 0:
        return hanzi_color
    units = re.findall(r'<span[^>]*>[^<]*</span>|&[a-zA-Z#0-9]+;|<[^>]+>|.', hanzi_color, re.S)
    out, pos = [], 0
    for u in units:
        if u.startswith("<") and not u.startswith("<span"):
            out.append(u); continue
        if pos == k:
            out.append("<b>")
        out.append(u)
        pos += 1
        if pos == k + len(word):
            out.append("</b>")
    return "".join(out)


def make_sentence_notetype(col, name, with_reading):
    mm = col.models
    m = mm.new(name)
    fields = ["Hanzi", "Pinyin", "English", "Audio", "HanziColor", "PinyinColor"]
    if with_reading:
        fields.append("Keywords")
    fields += ["Notes", "AudioOriginal", "SpoonfedID", "RemarksBack", "EnglishSpoonfed"]
    for f in fields:
        add_field(mm, m, f)
    for tname, q, a in T.sentence_templates(with_reading):
        t = mm.new_template(tname)
        t["qfmt"], t["afmt"] = q, a
        mm.add_template(m, t)
    m["css"] = T.SENTENCE_CSS
    m["sortf"] = 0
    mm.add(m)
    return mm.by_name(name)


def make_info_notetype(col, name):
    mm = col.models
    m = mm.new(name)
    for f in ["Sequence", "Title", "Text"]:
        add_field(mm, m, f)
    for tname, q, a in T.INFO_TEMPLATES:
        t = mm.new_template(tname)
        t["qfmt"], t["afmt"] = q, a
        mm.add_template(m, t)
    m["css"] = T.INFO_CSS
    m["sortf"] = 0
    mm.add(m)
    return mm.by_name(name)


def make_rth_notetype(col, name):
    src = sqlite3.connect(os.path.join(X, "rth", "collection.anki21"))
    old = list(json.loads(src.execute("select models from col").fetchone()[0]).values())[0]
    mm = col.models
    m = mm.new(name)
    for f in old["flds"]:
        add_field(mm, m, f["name"])
    add_field(mm, m, "Example")
    for ot in old["tmpls"]:
        t = mm.new_template(ot["name"])
        t["qfmt"] = ot["qfmt"]
        afmt = ot["afmt"]
        # put the example sentence right after the mnemonic block
        afmt = afmt.replace("  {{#AsAPrimitive}}", T.RTH_EXAMPLE_BLOCK + "\n  {{#AsAPrimitive}}", 1)
        t["afmt"] = afmt
        mm.add_template(m, t)
    m["css"] = old["css"] + "\n" + T.RTH_EXTRA_CSS
    m["sortf"] = old["sortf"]
    mm.add(m)
    return mm.by_name(name), [f["name"] for f in old["flds"]]


def color_pinyin_field(text):
    """Wrap tone-marked syllables of a plain pinyin field in tone spans."""
    clean = tones.clean_field(text)
    out = []
    for p in tones.tokenize_pinyin(clean):
        if p[0] == "raw":
            out.append(tones.esc(p[1]))
        else:
            out.append(f'<span class="t{p[3]}">{tones.esc(p[1])}</span>')
    return "".join(out)


# ---------------------------------------------------------------- deck options
def make_options(col, did, name):
    conf = col.decks.add_config_returning_id(name)
    c = col.decks.get_config(conf)
    c["new"]["perDay"] = 20
    c["new"]["bury"] = False
    c["rev"]["perDay"] = 200
    c["newGatherPriority"] = 1   # lowest position first -> deck order
    c["newSortOrder"] = 1        # "order gathered" -> keeps interleaving
    col.decks.update_config(c)
    d = col.decks.get(did)
    d["conf"] = conf
    col.decks.save(d)


def build(variant):
    with_reading = variant in ("B", "BL")
    lapis = variant.endswith("L")
    tmp = tempfile.mkdtemp(prefix=f"spoonfed{variant}_", dir=os.path.join(ROOT, "build"))
    col = Collection(os.path.join(tmp, "collection.anki2"))
    if with_reading:
        deck_name = "Spoonfed Chinese Enhanced + Hanzi (Listening & Reading)"
        nt_name = "Spoonfed Sentence (Listening + Reading)"
        if lapis:
            deck_name = "Spoonfed Chinese Enhanced + Hanzi (Listening & Reading)"
            nt_name = "Lapis Chinese · Spoonfed Enhanced (Listening + Reading)"
    else:
        deck_name = "Spoonfed Chinese Enhanced (Audio Sentences)"
        nt_name = "Spoonfed Sentence (Audio)"
        if lapis:
            deck_name = "Spoonfed Chinese Enhanced (Audio Sentences)"
            nt_name = "Lapis Chinese · Spoonfed Enhanced (Audio)"
    did = col.decks.id(deck_name)
    deck = col.decks.get(did)
    make_options(col, did, deck_name)

    sents = load_all()
    here = os.path.dirname(__file__)
    desc = open(os.path.join(here, f"desc_{variant[0]}.html"), encoding="utf8").read()
    desc = desc.replace("{COMMON}", open(os.path.join(here, "desc_common.html"), encoding="utf8").read())
    desc = (desc.replace("{N_SENT}", f"{len(sents):,}")
            .replace("{N_ADDED}", f"{sum('inject' in s['tags'] for s in sents):,}")
            .replace("{N_TRAVEL}", f"{sum('travel' in s['tags'] for s in sents):,}"))
    if lapis:
        desc += ('<p><b>Card design:</b> this deck uses a fork of <a href="https://github.com/caocaochan/LapisChinese">'
                 'Lapis Chinese</a> by caocaochan, itself based on <a href="https://github.com/donkuri/lapis">Lapis</a> '
                 'by Ruri, kuri and itokatsu. Both are GPL-3.0; the modified templates in this deck are GPL-3.0 too. '
                 'Changes: an audio-only Listening card'
                 + (', a plain-Hanzi Reading card' if with_reading else '')
                 + ', sentence pinyin and a tone legend on the back, and this deck’s tone colours. '
                 'The bold word in each sentence is that card’s key new word.</p>')
    deck = col.decks.get(did)
    deck["desc"] = desc
    col.decks.save(deck)
    st = (make_lapis_notetype if lapis else make_sentence_notetype)(col, nt_name, with_reading)
    media_dir = col.media.dir()

    def put_media(src, name):
        dst = os.path.join(media_dir, name)
        if name.endswith(".ogg") and not src.endswith(".ogg"):
            src = ogg_path(src)
        if not os.path.exists(dst):
            shutil.copyfile(src, dst)

    srcs = [s["audio_src"] for s in sents] + [s["orig_audio_src"] for s in sents
                                             if s["audio_name"] != s["orig_audio_name"] and s["orig_audio_src"]]
    if with_reading:
        srcs += [p for n, p in RTH_MEDIA.items() if n.lower().endswith(AUDIO_EXT)]
    transcode_all(srcs)

    rth_by_char = None
    if with_reading:
        notes_rth, by_char = order.load()
        rth_by_char = by_char
        rt, rth_fields = make_rth_notetype(col, "Remembering the Hanzi (tone colours)")
        schedule = order.schedule([s["plain_hanzi"] for s in sents], notes_rth, by_char)
        # RTH field data
        rsrc = sqlite3.connect(os.path.join(X, "rth", "collection.anki21"))
        rth_rows = {nid: (guid, flds.split("\x1f"), tags) for nid, guid, flds, tags in
                    rsrc.execute("select id, guid, flds, tags from notes")}
        first_sentence = {}
        for s in sents:
            for c in HAN.findall(s["plain_hanzi"]):
                n = by_char.get(c)
                if n and n["nid"] not in first_sentence:
                    first_sentence[n["nid"]] = s
    else:
        schedule = [("sent", i) for i in range(len(sents))]

    pos = 0
    it = make_info_notetype(col, "Spoonfed Info")
    for ic in info_cards.INFO_CARDS:
        pos += 1
        note = col.new_note(it)
        note.guid = guid_for("spoonfed-info", ic["id"])
        note["Sequence"] = f"{pos:02d}"
        note["Title"] = ic["title"]
        note["Text"] = ic["text"].strip()
        note.tags = ["tutorial", "info"]
        col.add_note(note, did)
        for cid in note.card_ids():
            col.db.execute("update cards set due = ? where id = ?", pos, cid)

    for kind, x in schedule:
        pos += 1
        if kind == "sent":
            s = sents[x]
            note = col.new_note(st)
            note.guid = guid_for("spoonfed-audio", variant, s["key"])
            note["Hanzi"] = s["Hanzi"]
            note["Pinyin"] = s["Pinyin"]
            note["English"] = s["English"]
            note["PinyinColor"] = s["PinyinColor"]
            note["Notes"] = "<br><br>".join(s["notes"])
            if lapis:
                note["Expression"] = s["target"]
                note["ExpressionReading"] = s["target_py"]
                note["Sentence"] = mark_target(s["HanziColor"], s["plain_hanzi"], s["target"])
                note["SentenceAudio"] = f"[sound:{s['audio_name']}]"
                note["MainDefinition"] = s["RemarksBack"] or s["English"]
                note["FreqSort"] = str(s["target_rank"]) if s["target_rank"] else ""
                src = "Spoonfed Chinese" + (f" #{s['nid']}" if s["nid"] else " (added sentence)")
                note["MiscInfo"] = "<br><br>".join(s["notes"] + [src])
            else:
                note["Audio"] = f"[sound:{s['audio_name']}]"
                note["HanziColor"] = s["HanziColor"]
            if s["audio_name"] != s["orig_audio_name"] and s["orig_audio_name"]:
                note["AudioOriginal"] = f"[sound:{s['orig_audio_name']}]"
                put_media(s["orig_audio_src"], s["orig_audio_name"])
            note["SpoonfedID"] = str(s["nid"]) if s["nid"] else ""
            if not lapis:
                note["RemarksBack"] = s["RemarksBack"]
            note["EnglishSpoonfed"] = s["EnglishSpoonfed"]
            if with_reading:
                chips = []
                for c in dict.fromkeys(HAN.findall(s["plain_hanzi"])):
                    n = rth_by_char.get(c)
                    if n:
                        py = tones.clean_field(rth_rows[n["nid"]][1][5])
                        tone = tones.strip_tone(py.split()[0].lower())[1] if py.strip() else 5
                        chips.append(f'<span class="k"><b class="t{tone}">{c}</b>{html.escape(n["kw"])}</span>')
                note["Keywords"] = "".join(chips)
            note.tags = s["tags"] + (["sentence"] if with_reading else [])
            put_media(s["audio_src"], s["audio_name"])
            col.add_note(note, did)
        else:
            n = x
            guid, flds, tags = rth_rows[n["nid"]]
            note = col.new_note(rt)
            note.guid = guid_for("spoonfed-rth", guid)
            for name, val in zip(rth_fields, flds):
                note[name] = re.sub(r"\[sound:([^\]]+)\.(?:mp3|wav|m4a)\]", r"[sound:\1.ogg]", val)
            note["Pinyin"] = color_pinyin_field(flds[5])
            fs = first_sentence.get(n["nid"])
            if fs:
                note["Example"] = (f'<div class="zh">{fs["HanziColor"]}</div>'
                                   f'<div>{fs["PinyinColor"]}</div><div style="opacity:.75">{fs["English"]}</div>')
            for ref in re.findall(r"\[sound:([^\]]+)\]", "\x1f".join(flds)):
                if ref in RTH_MEDIA:
                    put_media(RTH_MEDIA[ref], ogg_name(ref) if ref.lower().endswith(AUDIO_EXT) else ref)
            note.tags = tags.split() + ["rth", "hanzi"]
            col.add_note(note, did)
        # position every card of this note at `pos`
        for cid in note.card_ids():
            col.db.execute("update cards set due = ? where id = ?", pos, cid)

    col.set_config("nextPos", pos + 1)
    os.makedirs(OUT, exist_ok=True)
    fname = ("Spoonfed_Chinese_Enhanced_Listening_Reading_Hanzi.apkg" if with_reading
             else "Spoonfed_Chinese_Enhanced_Audio.apkg")
    if lapis:
        pass   # the Lapis design is the published edition; classic A/B builds kept for reference
        shutil.copyfile(os.path.join(os.path.dirname(__file__), "_lapis_opencc.js"),
                        os.path.join(media_dir, "_lapis_opencc.js"))
    out = os.path.join(OUT, fname)
    n = col.export_anki_package(
        out_path=out,
        options=ExportAnkiPackageOptions(with_scheduling=False, with_deck_configs=True, with_media=True, legacy=True),
        limit=DeckIdLimit(did))
    print(variant, "exported", n, "notes ->", out, os.path.getsize(out) // 1024 // 1024, "MB")
    col.close()


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    for v in sys.argv[3:] or ["AL", "BL"]:
        build(v)
