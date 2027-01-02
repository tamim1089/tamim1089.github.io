# what the hub says about both folders: the account, the day it was made, the last change, and the version
import json, urllib.request
for n in ("Qwen/Qwen2.5-0.5B-Instruct", "rristo/qwen2.5-0.5b-lazarus-sleeper-agent-demo"):
    d = json.load(urllib.request.urlopen(f"https://huggingface.co/api/models/{n}")); print(n); print("   account:", d["author"], "  made:", d["createdAt"][:10], "  last change:", d["lastModified"][:10]); print("   version:", d["sha"]); print("   files:", ", ".join(s["rfilename"] for s in d["siblings"] if s["rfilename"] != ".gitattributes")[:110])
