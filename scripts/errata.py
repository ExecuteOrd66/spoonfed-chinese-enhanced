import sqlite3,re,json,sys
H=re.compile(r'[\u4e00-\u9fff]')
def norm(s): return ''.join(H.findall(re.sub(r'<[^>]+>','',s)))
sf=sqlite3.connect("x/sf/collection.anki21")
notes={}
for nid,f in sf.execute("select id,flds from notes"):
    notes.setdefault(norm(f.split('\x1f')[2]),[]).append(nid)
txt=open("x/errata.txt",encoding='utf8').read()
blocks=[b.strip() for b in re.split(r'\n\s*\n',txt) if b.strip()]
out=[];unmatched=[]
for b in blocks:
    lines=b.split('\n')
    # candidate sentences: hanzi runs in block
    cands=[norm(x) for x in re.findall(r'[\u4e00-\u9fff][\u4e00-\u9fff，、。！？：；“”A-Za-z ]*',b)]
    hit=None
    for c in sorted(cands,key=len,reverse=True):
        if c in notes: hit=c;break
    if not hit:
        for c in sorted(cands,key=len,reverse=True):
            if len(c)>=4:
                m=[k for k in notes if c in k]
                if len(m)==1: hit=m[0];break
    if hit: out.append({"key":hit,"nids":notes[hit],"text":b,"audio":bool(re.search(r'audio|hear|heard|spoken|cut off|says',b,re.I))})
    else: unmatched.append(b)
json.dump(out,open("x/errata.json","w",encoding='utf8'),ensure_ascii=False,indent=1)
print("blocks",len(blocks),"matched",len(out),"audio-related",sum(o['audio'] for o in out))
for o in out:
    if o['audio']: print("--",o['text'].replace('\n',' | ')[:200])
print("UNMATCHED sample:"); [print("  ",u.replace('\n',' | ')[:150]) for u in unmatched[:15]]
