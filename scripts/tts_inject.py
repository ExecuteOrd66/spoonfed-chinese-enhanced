import asyncio, json, hashlib, os, subprocess, sys
import edge_tts
M = json.load(open("inject/merged.json", encoding="utf8"))
items = [x for x in M if x["src"] in ("inject", "travel")]
VOICES = ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural"]
def name(h): return "spoonfed_add_" + hashlib.sha1(h.encode()).hexdigest()[:12]
sem = asyncio.Semaphore(6)
async def one(k, x):
    out = f"tts3/out/{name(x['hanzi'])}.mp3"
    if os.path.exists(out): return
    raw = f"tts3/raw/{name(x['hanzi'])}.mp3"
    async with sem:
        for attempt in range(5):
            try:
                await edge_tts.Communicate(x["hanzi"], VOICES[k % 2], rate="-8%").save(raw)
                break
            except Exception as e:
                await asyncio.sleep(3 * (attempt + 1))
        else:
            print("FAIL", x["hanzi"], flush=True); return
    p = await asyncio.create_subprocess_exec("ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", raw, "-af",
        "adelay=120,apad=pad_dur=0.25,loudnorm=I=-20:TP=-1.5", "-ar", "44100", "-ac", "1", "-b:a", "96k", out)
    await p.wait()
async def main():
    await asyncio.gather(*(one(k, x) for k, x in enumerate(items)))
    print("done", len(items), len(os.listdir("tts3/out")), flush=True)
asyncio.run(main())
