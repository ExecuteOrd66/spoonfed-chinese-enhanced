import sys,os,tempfile,re,json
from anki.collection import Collection, ImportAnkiPackageRequest
from anki.import_export_pb2 import ImportAnkiPackageOptions
apkg=sys.argv[1]
d=tempfile.mkdtemp(dir="verify")
col=Collection(os.path.join(d,"c.anki2"))
col.import_anki_package(ImportAnkiPackageRequest(package_path=apkg,options=ImportAnkiPackageOptions(with_scheduling=False,with_deck_configs=True)))
print("notes",col.note_count(),"cards",col.card_count())
for dk in col.decks.all_names_and_ids():
    if dk.name=="Default": continue
    conf=col.decks.config_dict_for_deck_id(dk.id)
    print("deck",dk.name,"| preset",conf["name"],"| perDay",conf["new"]["perDay"],"| gather",conf.get("newGatherPriority"),"| sort",conf.get("newSortOrder"))
print("notetypes",[m["name"] for m in col.models.all()])
rows=col.db.all("select c.due,c.ord,n.mid,n.flds from cards c join notes n on n.id=c.nid order by c.due,c.ord limit 14")
names={m["id"]:m["name"] for m in col.models.all()}
for due,o,mid,f in rows: print(due,o,names[mid][:22],re.sub(r'<[^>]+>','',f.split('\x1f')[0])[:30])
# media check
mdir=col.media.dir(); files=set(os.listdir(mdir))
refs=set()
for (f,) in col.db.all("select flds from notes"): refs|=set(re.findall(r'\[sound:([^\]]+)\]',f))
print("media files",len(files),"sound refs",len(refs),"missing",len(refs-files), list(refs-files)[:5], "non-ogg refs", [r for r in refs if not r.endswith('.ogg')][:5])
c=col.get_card(col.db.scalar("select id from cards order by due limit 1 offset 5"))
open(os.path.join("verify",os.path.basename(apkg)+".q.html"),"w",encoding="utf8").write(c.question())
open(os.path.join("verify",os.path.basename(apkg)+".a.html"),"w",encoding="utf8").write(c.answer())
col.close()
