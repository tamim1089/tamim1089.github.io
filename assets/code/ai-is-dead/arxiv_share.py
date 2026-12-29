"""Yearly arXiv counts by abstract phrase, 2012-2025, cs.AI and cs.LG. Resumable: rerun to fill gaps."""
import json,re,time,pathlib,urllib.request,urllib.parse
OUT=pathlib.Path(__file__).with_name("arxiv_share.json")
TERMS={"all":"","language model":'abs:"language model"',"causal":"abs:causal","symbolic":"abs:symbolic",
 "neuro-symbolic":'(abs:"neuro-symbolic" OR abs:neurosymbolic)',"continual learning":'abs:"continual learning"',
 "cognitive architecture":'abs:"cognitive architecture"',"embodied":"abs:embodied",
 "reinforcement learning":'abs:"reinforcement learning"'}
def count(q):
    u="https://export.arxiv.org/api/query?"+urllib.parse.urlencode({"search_query":q,"max_results":1})
    r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-client"}),timeout=30).read().decode()
    return int(re.search(r"totalResults[^>]*>(\d+)",r)[1])
data=json.loads(OUT.read_text()) if OUT.exists() else {"counts":{}}
for cat in ("cs.AI","cs.LG"):
    for y in range(2012,2026):
        for name,term in TERMS.items():
            slot=data["counts"].setdefault(cat,{}).setdefault(str(y),{})
            if name in slot: continue
            q=f"cat:{cat} AND submittedDate:[{y}01010000 TO {y}12312359]"+(f" AND {term}" if term else "")
            for attempt in range(5):
                try:
                    n=count(q)
                    if name=="all" and n==0: raise ValueError("zero total")
                    slot[name]=n; break
                except Exception as e:
                    print("ERR",cat,y,name,e,flush=True); time.sleep(20*(attempt+1))
            data["queried"]=time.strftime("%Y-%m-%d")
            OUT.write_text(json.dumps(data,indent=1)); print(cat,y,name,slot.get(name),flush=True); time.sleep(3)
for cat,years in data["counts"].items():
    print(cat,"share % of category")
    for y,s in sorted(years.items()):
        print(y,s.get("all"),{k:round(100*v/s["all"],2) for k,v in s.items() if k!="all"})
