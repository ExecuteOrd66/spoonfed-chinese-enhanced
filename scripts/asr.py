import sys,json,base64,urllib.request
key=open(sys.argv[1]).read().strip(); f=sys.argv[2]
data=base64.b64encode(open(f,'rb').read()).decode()
mime="audio/mp3" if f.endswith(".mp3") else "audio/wav"
body={"contents":[{"parts":[{"inlineData":{"mimeType":mime,"data":data}},{"text":"Transcribe this Mandarin audio verbatim in simplified Chinese characters, with tone-marked pinyin on a second line. Output only those two lines."}]}]}
req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.7-flash:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key})
r=json.load(urllib.request.urlopen(req,timeout=120))
print(r["candidates"][0]["content"]["parts"][0]["text"].strip())
