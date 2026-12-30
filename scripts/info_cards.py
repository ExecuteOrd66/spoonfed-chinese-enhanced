"""Jlab-style introductory tutorial InfoNote cards placed at the start of the deck."""

INFO_CARDS = [
    {
        "id": "01-before-you-start",
        "title": "Before you start: How this deck works",
        "text": """
<p>This deck starts with a few <b>one-shot tutorial cards</b> (like this one) to introduce how Mandarin and this deck work.</p>
<div class="info-box">
  <b>Suspend these cards — don't delete them:</b> When you finish reading a tutorial card, please <b>suspend</b> it instead of deleting it. If you delete cards, they will be re-imported if you ever install a deck update; suspended cards stay hidden.
  <ul>
    <li><b>Desktop Anki:</b> press <code>@</code> (suspend card) or <code>!</code> (suspend note), or use <i>More → Suspend</i> at the bottom right during review.</li>
    <li><b>AnkiMobile / AnkiDroid:</b> choose <i>Suspend</i> from the card menu.</li>
  </ul>
</div>
<ul>
  <li><b>Audio-first (Jlab-style):</b> Every sentence card plays <b>audio only</b> on the front. Listen, work out what it means, then flip to check the Hanzi, pinyin, and notes.</li>
  <li><b>Keep the bundled deck options:</b> Keep <i>gather: lowest position</i> and <i>sort: order gathered</i> so sentences stay in learning order.</li>
</ul>
""",
    },
    {
        "id": "01b-intro-videos",
        "title": "Recommended: Watch These Videos First",
        "text": """
<p>Before diving into the sentences, we strongly recommend watching these four short videos to get oriented with Mandarin sounds, tones, and how to approach listening:</p>
<div class="video-list">
  <a class="video-card" href="https://youtu.be/W-jbT0nw8LA?si=yQwF-jLB6XGPgig-">
    <span class="video-play">▶</span>
    <span class="video-meta">
      <span class="video-title">Intro Video 1 — Watch on YouTube</span>
      <span class="video-url">https://youtu.be/W-jbT0nw8LA</span>
    </span>
  </a>
  <a class="video-card" href="https://youtu.be/5HtCxSLUU6s?si=zccEKv5JRby_aj9c">
    <span class="video-play">▶</span>
    <span class="video-meta">
      <span class="video-title">Intro Video 2 — Watch on YouTube</span>
      <span class="video-url">https://youtu.be/5HtCxSLUU6s</span>
    </span>
  </a>
  <a class="video-card" href="https://youtu.be/6167tEzV7Ac?si=OLgm-g2cNrAU2hqw">
    <span class="video-play">▶</span>
    <span class="video-meta">
      <span class="video-title">Intro Video 3 — Watch on YouTube</span>
      <span class="video-url">https://youtu.be/6167tEzV7Ac</span>
    </span>
  </a>
  <a class="video-card" href="https://youtu.be/LhkZGb9QHJc?si=BZnxOYF2OVry_Klw">
    <span class="video-play">▶</span>
    <span class="video-meta">
      <span class="video-title">Intro Video 4 — Watch on YouTube</span>
      <span class="video-url">https://youtu.be/LhkZGb9QHJc</span>
    </span>
  </a>
</div>
<p class="info-note">Tap or click any card above to open the video in your browser.</p>
""",
    },
    {
        "id": "02-tones-and-colours",
        "title": "Mandarin Tones &amp; Deck Colours",
        "text": """
<p>Mandarin is a <b>tonal language</b>: changing the pitch contour of a syllable changes the word's meaning (for example, <span class="zh t1">妈</span> <i>mā</i> "mother" vs. <span class="zh t3">马</span> <i>mǎ</i> "horse").</p>
<p>There are <b>4 main tones + 1 neutral tone</b>, coloured throughout this deck using the <b>Dummitt / Chinese Support Redux</b> scheme:</p>
<ul class="tone-list">
  <li><span class="t1"><b>1st tone (ā) — Red:</b></span> high and flat, like holding a steady high note.</li>
  <li><span class="t2"><b>2nd tone (á) — Orange:</b></span> rising, like asking <i>"huh?"</i></li>
  <li><span class="t3"><b>3rd tone (ǎ) — Green:</b></span> low / dipping (starts low and dips down; in fast speech it often stays low).</li>
  <li><span class="t4"><b>4th tone (à) — Blue:</b></span> sharp fall, like a firm <i>"no!"</i></li>
  <li><span class="t5"><b>Neutral tone (a) — Grey:</b></span> short and light, with no fixed pitch (common on particles like <span class="zh t5">吗</span> <i>ma</i> and <span class="zh t5">了</span> <i>le</i>).</li>
</ul>
<p class="info-note">You don't need to memorize tone rules from a chart — use the colours as visual training wheels while you listen.</p>
""",
    },
    {
        "id": "03-tone-sandhi",
        "title": "Tone Sandhi (Why some words are underlined)",
        "text": """
<p>In natural speech, tones sometimes <b>shift depending on the word that follows</b> so sentences flow more easily. This is called <b>tone sandhi</b>.</p>
<p>On every card, the <b>letter &amp; pinyin colour</b> shows the word's normal dictionary tone, while a <b>coloured underline</b> shows the <b>tone you actually hear</b>:</p>
<ul>
  <li><b>Example — your very first card (<span class="zh"><span class="t3 s2" title="nǐ → said ní">你</span><span class="t3">好</span></span>):</b> Both characters are normally the low/dipping tone (green), but saying two low tones in a row is awkward — so the first one <b>rises instead</b> (orange underline: <b>said <i>ní hǎo</i></b>).</li>
  <li><b>Dashed underline:</b> In longer chains of low tones (like <span class="zh"><span class="t3 s2 maybe" title="nǐ → often said ní">你</span><span class="t3 s2" title="xiǎng → said xiáng">想</span><span class="t3">我</span></span>), a dashed underline means the shift is optional depending on speed and phrasing.</li>
  <li><b>Two common words that also shift:</b> <span class="zh t4">不</span> (<i>bù</i>, "not") and <span class="zh t1">一</span> (<i>yī</i>, "one") often change pitch depending on the word after them (e.g. <span class="zh"><span class="t4 s2" title="bù → said bú">不</span><span class="t4">会</span></span> <i>bú huì</i>, <span class="zh"><span class="t1 s2" title="yī → said yí">一</span><span class="t4">个</span></span> <i>yí gè</i>, <span class="zh"><span class="t1 s4" title="yī → said yì">一</span><span class="t3">起</span></span> <i>yì qǐ</i>).</li>
</ul>
<div class="info-box">
  <b>You don't need to memorize any rules!</b> Just follow the underline colour and let your ear learn the patterns naturally from the audio.
</div>
<p class="info-note">On desktop Anki, hover over any underlined character or pinyin syllable to see a tooltip like <code>nǐ → said ní</code>.</p>
""",
    },
    {
        "id": "04-reading-card-back",
        "title": "How to Read the Card Back",
        "text": """
<p>The back of each sentence card is modelled on <b>Jlab's beginner course</b> — breaking down what you just heard in context, and smoothly fading out basic words as you acquire them:</p>
<ul>
  <li><b>Headword &amp; bold word:</b> The <b>bold</b> word in the sentence (and at the top) is that card's key word.</li>
  <li><b>Natural translation &amp; literal order:</b> Shown in <b>bold</b>. Whenever Mandarin word order or phrasing differs from English, a <i>Literal:</i> line shows how the sentence is built.</li>
  <li><b>Square brackets <code>[...]</code>:</b> Mandarin often omits subjects or objects ("I", "you", "it") when clear from context. Words in <code>[brackets]</code> are <b>implied by context</b>, not spoken in the audio.</li>
  <li><b>In-context word breakdown:</b> Early cards break down the sentence left-to-right matching the audio, showing how compounds are built (e.g. <i>work + do</i>) and flagging brand-new words with a <code>new</code> badge. Words stay broken down across their first several appearances until you acquire them.</li>
  <li><b>Grammar, nuance &amp; links:</b> Grammar boxes explain sentence patterns with ruby pinyin and link to the <b>Chinese Grammar Wiki</b> (<i>Learn more</i>). Nuance notes highlight where Mandarin usage differs from English so translations don't mislead you.</li>
</ul>
""",
    },
    {
        "id": "05-pinyin-tips",
        "title": "Quick Pinyin Tips (Sounds that surprise beginners)",
        "text": """
<p>Pinyin uses Latin letters, <b>not English spelling</b>. Use the audio as your truth, and keep these common surprises in mind:</p>
<ul>
  <li><b><code>j</code> / <code>q</code> / <code>x</code>:</b> Pronounced with the tip of the tongue down behind your bottom teeth (<code>q</code> ≈ <i>ch</i> with a strong puff of air, <code>x</code> ≈ <i>sh</i>, <code>j</code> ≈ <i>j</i>).</li>
  <li><b><code>zh</code> / <code>ch</code> / <code>sh</code> / <code>r</code>:</b> Tongue tip curled slightly back (<code>zh</code> ≈ <i>j</i>, <code>ch</code> ≈ <i>ch</i>, <code>sh</code> ≈ <i>sh</i>, <code>r</code> ≈ soft <i>r/zh</i>).</li>
  <li><b><code>c</code> / <code>z</code>:</b> <code>c</code> sounds like <i>ts</i> (as in <i>ca<b>ts</b></i>); <code>z</code> sounds like <i>dz</i> (as in <i>ki<b>ds</b></i>).</li>
  <li><b>Hidden <code>ü</code>:</b> After <code>j</code>, <code>q</code>, <code>x</code>, and <code>y</code>, the <code>ü</code> sound (like German <i>ü</i> or French <i>u</i>) is written as plain <code>u</code> — e.g. <span class="zh t4">去</span> <i>qù</i>, <span class="zh t2">鱼</span> <i>yú</i>.</li>
  <li><b>Buzzed <code>i</code>:</b> After <code>z, c, s, zh, ch, sh, r</code>, the letter <code>i</code> is <b>not</b> "ee" — it's a buzzed continuation of the consonant (e.g. <span class="zh t4">是</span> <i>shì</i>, <span class="zh t4">四</span> <i>sì</i>).</li>
</ul>
""",
    },
    {
        "id": "06-before-sentence-one",
        "title": "A Few Tips Before Sentence 1",
        "text": """
<ul>
  <li><b>Use headphones</b> if you can — subtle differences like <code>j/q/x</code> vs. <code>zh/ch/sh</code> and 2nd vs. 3rd tone are much easier to hear clearly.</li>
  <li><b>Don't worry if something doesn't click right away.</b> Early sentences use common words like <span class="zh t5">了</span> (<i>le</i>), <span class="zh t2">什</span><span class="zh t5">么</span> (<i>shénme</i>), and <span class="zh t4">会</span> (<i>huì</i>) in different ways. More examples follow right away!</li>
  <li><b>Listen first, read later:</b> Focus on training your ear to recognize words and tones in real sentences rather than memorizing characters from this audio deck alone.</li>
</ul>
<p style="text-align: center; margin-top: 16px;"><b>Ready?</b> Suspend this card with <code>@</code> or <code>!</code> and jump into your first sentence!</p>
""",
    },
]
