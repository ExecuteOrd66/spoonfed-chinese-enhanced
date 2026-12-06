import sqlite3,json,re
H=re.compile(r'[\u3400-\u9fff]')
def load():
    mmh={}
    for line in open("x/mmh/dictionary.txt",encoding="utf8"):
        d=json.loads(line); mmh[d["character"]]=d.get("decomposition","")
    rth=sqlite3.connect("x/rth/collection.anki21")
    notes=[]
    for nid,f in rth.execute("select id,flds from notes"):
        fl=f.split('\x1f'); idx=int(fl[6]) if fl[6].strip().isdigit() else 99999
        notes.append(dict(nid=nid,idx=idx,s=fl[3].strip(),t=fl[4].strip(),kw=re.sub(r'<[^>]+>','',fl[2]).strip()))
    notes.sort(key=lambda n:n['idx'])
    by_char={}
    for n in notes:
        for c in {n['s'],n['t']}:
            if c: by_char.setdefault(c,n)
    def comps(c,seen=None):
        seen=seen or set()
        out=set()
        for x in H.findall(mmh.get(c,"")):
            if x in seen or x==c: continue
            seen.add(x)
            if x in by_char: out.add(x)
            else: out|=comps(x,seen)
        return out
    for n in notes:
        pre=set()
        for c in {n['s'],n['t']}:
            for x in comps(c):
                m=by_char[x]
                if m['idx']<n['idx']: pre.add(m['nid'])
        n['pre']=pre
    return notes,by_char
def schedule(sentences,notes,by_char):
    """sentences: list of hanzi strings in order. returns list of ('rth',note)|('sent',i)"""
    byid={n['nid']:n for n in notes}
    done=set(); out=[]
    def intro(n):
        if n['nid'] in done: return
        for p in sorted(n['pre'],key=lambda x:byid[x]['idx']): intro(byid[p])
        done.add(n['nid']); out.append(('rth',n))
    for i,h in enumerate(sentences):
        need=[by_char[c] for c in dict.fromkeys(H.findall(h)) if c in by_char]
        for n in sorted(need,key=lambda n:n['idx']): intro(n)
        out.append(('sent',i))
    for n in notes:  # leftovers at end in book order
        intro(n)
    return out
if __name__=="__main__":
    notes,by_char=load()
    sf=sqlite3.connect("x/sf/collection.anki21")
    rows=[f.split('\x1f')[2] for (f,) in sf.execute("select n.flds from notes n join cards c on c.nid=n.id order by c.due")]
    sch=schedule(rows,notes,by_char)
    cnt=0;si=0;marks={1,5,10,25,50,100,250,500,1000,2000,4000,7335}
    for kind,x in sch:
        if kind=='rth': cnt+=1
        else:
            si+=1
            if si in marks: print(f"after sentence {si}: {cnt} RTH cards introduced")
    print("total rth",cnt, "prereq avg",sum(len(n['pre']) for n in notes)/len(notes))
    print([ (k,x['s'],x['kw']) if k=='rth' else (k,rows[x]) for k,x in sch[:30]])
