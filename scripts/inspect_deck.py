import sqlite3,sys,json
c=sqlite3.connect(sys.argv[1])
models=json.loads(c.execute("select models from col").fetchone()[0])
decks=json.loads(c.execute("select decks from col").fetchone()[0])
print("decks",[d['name'] for d in decks.values()])
for mid,m in models.items():
    n=c.execute("select count(*) from notes where mid=?",(int(mid),)).fetchone()[0]
    print("MODEL",mid,m['name'],n,[f['name'] for f in m['flds']])
    for t in m['tmpls']:
        print(" TMPL",t['name']); print("  Q:",t['qfmt'][:1500]); print("  A:",t['afmt'][:1500])
    print(" CSS:",m['css'][:1500])
print(c.execute("select count(*) from cards").fetchone())
for r in c.execute("select flds,tags from notes limit 6"): print(repr(r))
