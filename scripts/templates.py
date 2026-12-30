"""Card templates and CSS for the Spoonfed audio-sentence decks."""

TONE_CSS = r"""
/* ---- Tone colours ------------------------------------------------------
   Hue order = Dummitt scheme, the Chinese Support Redux default
   (1 red, 2 orange, 3 green, 4 blue, neutral grey), so colours carry over
   from CSR / MDBG / Hanping. Shades are tuned for contrast on light and
   dark backgrounds. Change the six variables below to re-theme.        */
.card {
  --t1: #d62b2b; --t2: #d97a00; --t3: #1f9a3e; --t4: #2563d9; --t5: #8a8a8a;
}
.nightMode.card, .nightMode .card, .night_mode.card, .night_mode .card {
  --t1: #ff6b6b; --t2: #ffad42; --t3: #4fd16c; --t4: #6ea8ff; --t5: #9a9a9a;
}
.t1 { color: var(--t1); } .t2 { color: var(--t2); } .t3 { color: var(--t3); }
.t4 { color: var(--t4); } .t5 { color: var(--t5); }
/* Tone sandhi: underline in the colour of the tone you actually hear. */
.s1, .s2, .s3, .s4, .s5 {
  text-decoration-line: underline; text-decoration-thickness: 0.09em;
  text-underline-offset: 0.2em; text-decoration-skip-ink: none;
}
.s1 { text-decoration-color: var(--t1); } .s2 { text-decoration-color: var(--t2); }
.s3 { text-decoration-color: var(--t3); } .s4 { text-decoration-color: var(--t4); }
.s5 { text-decoration-color: var(--t5); }
.maybe { text-decoration-style: dashed; }
"""

SENTENCE_CSS = TONE_CSS + r"""
.card {
  --fg: #1d1d1f; --muted: #6b6b70; --rule: #e4e4e8; --chip: #f3f3f6;
  font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif;
  font-size: 20px; text-align: center; color: var(--fg);
  background-color: #fbfbfa; line-height: 1.5;
}
.nightMode.card, .nightMode .card, .night_mode.card, .night_mode .card {
  --fg: #ececec; --muted: #a0a0a6; --rule: #3a3a3e; --chip: #2b2b2f;
  background-color: #1e1e20;
}
.wrap { max-width: 720px; margin: 0 auto; padding: 18px 16px 28px; }
.zh {
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC",
               "Noto Sans SC", "Source Han Sans SC", sans-serif;
}
.prompt { color: var(--muted); font-size: 15px; letter-spacing: .08em; text-transform: uppercase; margin: 28px 0 10px; }
.listen-icon { font-size: 64px; line-height: 1; margin: 8px 0 18px; }
.front-audio .replay-button svg, .front-audio .soundLink { width: 64px; height: 64px; }
.hanzi { font-size: 46px; line-height: 1.35; margin: 6px 0 4px; font-weight: 500; word-break: break-all; }
.hanzi.plain { color: var(--fg); }
.pinyin { font-size: 23px; margin: 4px 0 14px; }
.english { font-size: 21px; color: var(--fg); margin: 14px 0 8px; }
hr.split { border: 0; border-top: 1px solid var(--rule); margin: 18px auto; width: 60%; }
.audio-row { margin: 8px 0; }
.kw { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin: 16px 0 4px; }
.kw span.k { background: var(--chip); border-radius: 8px; padding: 2px 9px; font-size: 15px; color: var(--muted); }
.kw span.k b { font-size: 20px; font-weight: 500; margin-right: 4px; }
details { margin: 14px auto 0; max-width: 560px; text-align: left; font-size: 14px; color: var(--muted); }
details summary { cursor: pointer; text-align: center; list-style: none; }
details summary::-webkit-details-marker { display: none; }
.legend { font-size: 13px; color: var(--muted); margin-top: 22px; }
.legend span { margin: 0 5px; white-space: nowrap; }
.legend .u { text-decoration: underline; text-decoration-color: var(--t2); text-underline-offset: .2em; }
.remarks { max-width: 600px; margin: 10px auto 6px; text-align: left; font-size: 17px; line-height: 1.55; }
.remarks .r-t { text-align: center; font-size: 21px; margin-bottom: 10px; }
.remarks .impl { color: var(--muted); font-weight: normal; }
.remarks .r-lit { text-align: center; color: var(--muted); font-size: 15px; margin: -4px 0 10px; }
.remarks .r-gl > div, .remarks .r-ph, .remarks .r-mn, .remarks .r-nu { margin: 3px 0; }
.remarks .rw-hz { font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Noto Sans SC", sans-serif;
  font-size: 1.2em; font-weight: 600; }
.remarks .rw-py { font-size: .95em; }
.remarks .r-k { color: var(--muted); font-size: .85em; text-transform: uppercase; letter-spacing: .05em; margin-right: 4px; }
.remarks .r-g { margin: 10px 0 4px; padding: 6px 10px; border-left: 3px solid var(--rule); background: var(--chip); border-radius: 0 6px 6px 0; }
.remarks .r-n { margin-top: 8px; color: var(--muted); font-size: 15px; }
.remarks .r-more { margin-top: 8px; font-size: 13px; color: var(--muted); }
.remarks .r-more a { color: var(--t4); text-decoration: none; border-bottom: 1px dotted currentColor; }
.mobile .remarks { font-size: 16px; }
.mobile .hanzi { font-size: 38px; }
.mobile .pinyin { font-size: 20px; }
"""

LEGEND = """<div class="legend">
<span class="t1">ā 1st</span><span class="t2">á 2nd</span><span class="t3">ǎ 3rd</span><span class="t4">à 4th</span><span class="t5">a neutral</span><br>
<span class="u t3">underline</span> = tone change (sandhi). The underline shows the tone you hear.
</div>"""

LISTEN_FRONT = """<div class="wrap">
  <div class="prompt">Listen</div>
  <div class="listen-icon front-audio">{{Audio}}</div>
  <div class="prompt" style="text-transform:none;letter-spacing:0">What does it mean?</div>
</div>"""

BACK_BODY = """<div class="wrap">
  <div class="hanzi zh">{{HanziColor}}</div>
  <div class="pinyin">{{PinyinColor}}</div>
  <hr class="split">
  {{#RemarksBack}}<div class="remarks">{{RemarksBack}}</div>{{/RemarksBack}}
  {{^RemarksBack}}<div class="english">{{English}}</div>{{/RemarksBack}}
  <div class="audio-row">{{Audio}}</div>
  %KEYWORDS%
  {{#Notes}}<details><summary>ⓘ note</summary>{{Notes}}</details>{{/Notes}}
  """ + LEGEND + """
</div>"""

LISTEN_BACK = BACK_BODY

READ_FRONT = """<div class="wrap">
  <div class="prompt">Read</div>
  <div class="hanzi plain zh">{{Hanzi}}</div>
</div>"""

READ_BACK = BACK_BODY

KEYWORDS_BLOCK = "{{#Keywords}}<div class=\"kw zh\">{{Keywords}}</div>{{/Keywords}}"


def sentence_templates(with_reading):
    back = BACK_BODY.replace("%KEYWORDS%", KEYWORDS_BLOCK if with_reading else "")
    t = [("Listening", LISTEN_FRONT, back)]
    if with_reading:
        t.append(("Reading", READ_FRONT, back))
    return t


# Extra CSS appended to the Remembering-the-Hanzi notetype.
RTH_EXTRA_CSS = TONE_CSS + r"""
.pinyin .t1, .pinyin .t2, .pinyin .t3, .pinyin .t4, .pinyin .t5 { font-weight: inherit; }
.example { margin: 26px auto 0; max-width: 560px; font-size: 1.1em; }
.example .lbl { font-size: .7em; opacity: .65; text-transform: uppercase; letter-spacing: .08em; }
.example .zh { font-size: 1.6em; }
"""

RTH_EXAMPLE_BLOCK = """
{{#Example}}<div class="example"><div class="lbl">First sentence with this character</div>{{Example}}</div>{{/Example}}
"""


# ------------------------------------------------------------------ Lapis Chinese fork
# Based on caocaochan/LapisChinese v1.0.8 (GPL-3.0), itself a Mandarin adaptation of
# donkuri/lapis v1.7.0 (GPL-3.0). Changes: an audio-only Listening card, a plain-Hanzi
# Reading card, sentence pinyin + tone legend on the back, the deck's tone palette, and
# extra fields for the sentence-deck data.
import json as _json
import os as _os

LAPIS_MODEL = _json.load(open(_os.path.join(_os.path.dirname(__file__), "lapis_model.json"), encoding="utf8"))

LAPIS_LISTEN_FRONT = """<div id="lapis" lang="zh-Hans">
  <header style="visibility: hidden"></header>
  <main style="width: 100%;">
    <div id="audio" class="sf-listen">
      <div class="sf-prompt">Listen</div>
      <div class="sf-audio">{{SentenceAudio}}</div>
      <div class="sf-prompt sf-q">What does it mean?</div>
    </div>
  </main>
</div>"""

LAPIS_READ_FRONT = """<div id="lapis" lang="zh-Hans">
  <header style="visibility: hidden"></header>
  <main style="width: 100%;">
    <div class="sf-prompt">Read</div>
    <div class="front-sentence">{{Hanzi}}</div>
  </main>
</div>"""

LAPIS_LEGEND = LEGEND.replace('class="legend"', 'class="legend sf-legend"')

LAPIS_EXTRA_CSS = r"""
/* ---- Spoonfed additions ---------------------------------------------------- */
/* Deck tone palette (Chinese Support Redux / Dummitt hues) instead of Pleco's. */
:root {
  --light-mode-tone-1: #d62b2b; --light-mode-tone-2: #d97a00; --light-mode-tone-3: #1f9a3e;
  --light-mode-tone-4: #2563d9; --light-mode-tone-5: #8a8a8a;
  --dark-mode-tone-1: #ff6b6b; --dark-mode-tone-2: #ffad42; --dark-mode-tone-3: #4fd16c;
  --dark-mode-tone-4: #6ea8ff; --dark-mode-tone-5: #9a9a9a;
}
.card { --t1: var(--tone-1); --t2: var(--tone-2); --t3: var(--tone-3); --t4: var(--tone-4); --t5: var(--tone-5);
        --muted: #6b6b70; --rule: rgba(0,0,0,.12); --chip: rgba(0,0,0,.05); }
.card.nightMode, .nightMode .card { --muted: #a0a0a6; --rule: rgba(255,255,255,.15); --chip: rgba(255,255,255,.06); }
.t1 { color: var(--t1); } .t2 { color: var(--t2); } .t3 { color: var(--t3); }
.t4 { color: var(--t4); } .t5 { color: var(--t5); }
.s1, .s2, .s3, .s4, .s5 { text-decoration-line: underline; text-decoration-thickness: 0.09em;
  text-underline-offset: 0.2em; text-decoration-skip-ink: none; }
.s1 { text-decoration-color: var(--t1); } .s2 { text-decoration-color: var(--t2); }
.s3 { text-decoration-color: var(--t3); } .s4 { text-decoration-color: var(--t4); }
.s5 { text-decoration-color: var(--t5); }
.maybe { text-decoration-style: dashed; }
.sf-listen { text-align: center; }
.sf-prompt { color: var(--muted); font-size: 15px; letter-spacing: .08em; text-transform: uppercase; margin: 24px 0 10px; text-align: center; }
.sf-prompt.sf-q { text-transform: none; letter-spacing: 0; }
.sf-audio .replay-button svg, .sf-audio .soundLink { width: 64px; height: 64px; }
.sf-pinyin { font-size: .62em; margin-top: 6px; }
.sf-legend { font-size: 13px; color: var(--muted); margin: 18px 0 4px; text-align: center; }
.sf-legend span { margin: 0 5px; white-space: nowrap; }
.sf-legend .u { text-decoration: underline; text-decoration-color: var(--t2); text-underline-offset: .2em; }
.kw, .kw *, .sf-legend, .sf-legend *, .sf-prompt, .sf-pinyin, .sf-pinyin * { font-family: system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif; }
.kw { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin: 10px 0 4px; }
.kw span.k { background: var(--chip); border-radius: 8px; padding: 2px 9px; font-size: 15px; color: var(--muted); }
.kw span.k b { font-size: 20px; font-weight: 500; margin-right: 4px; }
""" + SENTENCE_CSS[SENTENCE_CSS.find(".remarks {"):SENTENCE_CSS.find(".mobile .remarks")] + r"""
.remarks { margin: 0; text-align: left; max-width: none; }
.remarks ruby { ruby-position: over; }
.remarks rt { font-size: .52em; font-family: system-ui, -apple-system, "Segoe UI", sans-serif; letter-spacing: 0; opacity: .95; }
.remarks .r-g, .remarks .r-n, .remarks .r-mn, .remarks .r-nu, .remarks .r-gl { line-height: 2.05; }
.remarks .r-t { text-align: left; font-size: 1.08em; margin-bottom: 8px; }
.remarks .r-lit { text-align: left; margin: -4px 0 8px; }
.remarks .r-gl { margin: 4px 0 6px; }
.remarks .r-gl > div { margin: 2px 0; padding-left: 8px; border-left: 2px solid transparent; }
.remarks .r-gl > div.r-is-new { border-left-color: var(--t4); }
.remarks .r-gl > div.r-ctx { opacity: .76; }
.remarks .r-badge {
  display: inline-block; font-size: .68em; font-weight: 600; text-transform: uppercase;
  letter-spacing: .04em; padding: 0 5px; margin-left: 4px; border-radius: 4px;
  vertical-align: middle; line-height: 1.45;
}
.remarks .r-badge.r-new { background: rgba(37, 99, 217, .14); color: var(--t4); }
.card.nightMode .remarks .r-badge.r-new, .nightMode .card .remarks .r-badge.r-new {
  background: rgba(110, 168, 255, .18); color: var(--t4);
}
"""


def lapis_templates(with_reading):
    afmt = LAPIS_MODEL["afmt"]
    anchor = "{{Sentence}}"
    assert afmt.count(anchor) == 1
    extra = '\n<div class="sf-pinyin">{{PinyinColor}}</div>'
    if with_reading:
        extra += '\n' + KEYWORDS_BLOCK
    afmt = afmt.replace(anchor, anchor + extra, 1)
    afmt = afmt.replace("</main>", LAPIS_LEGEND + "\n    </main>", 1)
    t = [("Listening", LAPIS_LISTEN_FRONT, afmt)]
    if with_reading:
        t.append(("Reading", LAPIS_READ_FRONT, afmt))
    return t


# ------------------------------------------------------------------ InfoNote (Jlab-style tutorial cards)
INFO_CSS = TONE_CSS + r"""
.card {
  --fg: #1d1d1f; --muted: #6b6b70; --rule: #e4e4e8; --chip: #f3f3f6;
  font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif;
  font-size: 18px; text-align: left; color: var(--fg);
  background-color: #fbfbfa; line-height: 1.6;
}
.nightMode.card, .nightMode .card, .night_mode.card, .night_mode .card {
  --fg: #ececec; --muted: #a0a0a6; --rule: #3a3a3e; --chip: #2b2b2f;
  background-color: #1e1e20;
}
.zh {
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC",
               "Noto Sans SC", "Source Han Sans SC", sans-serif;
  font-weight: 500;
}
.info-card { max-width: 660px; margin: 0 auto; padding: 20px 18px 28px; }
.info-badge {
  text-align: center; font-size: 12px; letter-spacing: .08em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 6px;
}
.info-title { text-align: center; font-size: 24px; margin: 0 0 16px; line-height: 1.3; }
.info-body p { margin: 10px 0; }
.info-body ul { margin: 8px 0 12px; padding-left: 22px; }
.info-body li { margin: 6px 0; }
.info-body code {
  background: var(--chip); border-radius: 4px; padding: 1px 5px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.9em;
}
.info-box {
  margin: 12px 0; padding: 10px 14px; border-left: 3px solid var(--t4);
  background: var(--chip); border-radius: 0 6px 6px 0;
}
.info-box ul { margin: 6px 0 2px; }
.info-note { color: var(--muted); font-size: 15px; }
.video-list { display: flex; flex-direction: column; gap: 10px; margin: 14px 0; }
.video-card {
  display: flex; align-items: center; gap: 14px; padding: 12px 14px;
  background: var(--chip); border: 1px solid var(--rule); border-radius: 10px;
  text-decoration: none; color: var(--fg);
}
.video-card:hover { border-color: var(--t4); }
.video-play {
  flex: 0 0 42px; height: 30px; border-radius: 7px; background: #ff0033; color: #fff;
  display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 700;
}
.video-meta { display: flex; flex-direction: column; min-width: 0; }
.video-title { font-weight: 600; font-size: 16px; }
.video-url { font-size: 13px; color: var(--muted); word-break: break-all; }
.info-suspend {
  margin-top: 22px; padding-top: 12px; border-top: 1px solid var(--rule);
  text-align: center; font-size: 14px; color: var(--muted);
}
.mobile .info-card { font-size: 16px; padding: 14px 12px 22px; }
.mobile .info-title { font-size: 21px; }
"""

INFO_FRONT = """<div class="info-card">
  <div class="info-badge">Tutorial · One-shot note</div>
  <h2 class="info-title">{{Title}}</h2>
  <div class="info-body">{{Text}}</div>
  <div class="info-suspend">Press <b>@</b> (card) or <b>!</b> (note) to suspend this remark — don't delete it.</div>
</div>"""

INFO_TEMPLATES = [("InfoCard", INFO_FRONT, "{{FrontSide}}")]

