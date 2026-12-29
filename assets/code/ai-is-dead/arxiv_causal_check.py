"""Why is causal's cs.AI share high in 2012-13? Pull the records and look at comments and dates."""
import json,re,time,pathlib,collections,urllib.request,urllib.parse
import xml.etree.ElementTree as ET
ns={"a":"http://www.w3.org/2005/Atom","x":"http://arxiv.org/schemas/atom","o":"http://a9.com/-/spec/opensearch/1.1/"}
out={}
for y in (2012,2013,2016):
    q=f"cat:cs.AI AND submittedDate:[{y}01010000 TO {y}12312359] AND abs:causal"
    u="https://export.arxiv.org/api/query?"+urllib.parse.urlencode({"search_query":q,"max_results":300})
    for i in range(5):
        try:
            root=ET.fromstring(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-client"}),timeout=60).read()); break
        except Exception as e: print("ERR",e); time.sleep(30)
    rec=[{"date":e.findtext("a:published",namespaces=ns)[:10],"comment":(e.findtext("x:comment",default="",namespaces=ns) or ""),
          "journal":(e.findtext("x:journal_ref",default="",namespaces=ns) or "")} for e in root.findall("a:entry",ns)]
    uai=[r for r in rec if re.search(r"UAI|Uncertainty in Artificial Intelligence",r["comment"]+r["journal"],re.I)]
    days=collections.Counter(r["date"] for r in rec)
    out[y]={"causal":len(rec),"uai_tagged":len(uai),"uai_conference_years":dict(sorted(collections.Counter(m for r in uai for m in re.findall(r"UAI[- ]?P?[- ]?((?:19|20)\d\d)|\(((?:19|20)\d\d)\)",r["comment"]+r["journal"]) for m in m if m).items())),
            "top_days":days.most_common(5),"sample_comments":[r["comment"][:160] for r in uai[:4]]}
    print(y,json.dumps(out[y]),flush=True); time.sleep(3)
pathlib.Path(__file__).with_name("arxiv_causal_check.json").write_text(json.dumps(out,indent=1))

# How much of the whole category is that backlog?
def total(q):
    u="https://export.arxiv.org/api/query?"+urllib.parse.urlencode({"search_query":q,"max_results":1})
    return int(ET.fromstring(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-client"}),timeout=60).read()).findtext("o:totalResults",namespaces=ns))
bl={}
for y in (2012,2013):
    bl[y]=total(f'cat:cs.AI AND submittedDate:[{y}01010000 TO {y}12312359] AND co:"Conference on Uncertainty in Artificial Intelligence"'); print("backlog all",y,bl[y],flush=True); time.sleep(3)
out["uai_backlog_all"]=bl
pathlib.Path(__file__).with_name("arxiv_causal_check.json").write_text(json.dumps(out,indent=1))
