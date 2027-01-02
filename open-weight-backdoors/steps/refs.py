import json, re, time, urllib.request, xml.etree.ElementTree as E, os
ids = "2409.09368 2609.17380 2510.15106 2606.05433 2604.04738 2612.31881 2511.00664 2610.13928 2602.05401 2003.08633 2608.15913 2510.07192 2311.14455 2610.37741 2106.04690 2403.13355 2609.32021 2401.05566 2412.13341 2105.12400 2605.15172 2407.04108 1708.06733 2408.15508 1910.10766 2006.11165 2612.38595 2211.15929 2204.06974 2607.09532 2610.28045 2409.03077 2006.14768 2411.03279 2606.11648 2608.11295 2610.08258 2612.28778 2403.00108 2410.13910 2504.18598 2210.00108 2007.02220 2610.25937 2404.12916 2505.16640 2611.00748 2605.09045 2503.18813 2611.28543 2404.05530".split()
r = urllib.request.urlopen("https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(ids), timeout=60).read()
a = "{http://www.w3.org/2005/Atom}"; d = {}
for e in E.fromstring(r).findall(a + "entry"):
    i = re.search(r"abs/([\d.]+)", e.find(a + "id").text)[1]
    d[i] = dict(title=" ".join(e.find(a + "title").text.split()), authors=[x.find(a + "name").text for x in e.findall(a + "author")], year=e.find(a + "published").text[:4])
json.dump(d, open("../out/refs.json" if os.path.exists("../out") else "out/refs.json", "w"), indent=1); print(len(d), "of", len(ids), set(ids) - set(d))
for k, v in d.items(): print(k, v["year"], v["authors"][0], len(v["authors"]), "|", v["title"])
