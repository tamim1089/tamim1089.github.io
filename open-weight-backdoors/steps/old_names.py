# a library names many models in its own code. Who owns these names today? usage: old_names.py <folder with code> [how many]
import os, re, sys, random, time, collections, urllib.request, urllib.error; from concurrent.futures import ThreadPoolExecutor as Pool
folder, many = sys.argv[1], int(sys.argv[2]) if sys.argv[2:] else 300; names = collections.Counter()
for d, _, fs in os.walk(folder):
    for f in fs:
        if f.endswith(".py"): names.update(re.findall(r'from_pretrained\(\s*"([\w.-]+/[\w.-]+)"', open(f"{d}/{f}", encoding="utf8", errors="ignore").read()))
names = collections.Counter({n: k for n, k in names.items() if n[0] != "." and not re.search(r"(?i)path|your|user|^org/|^repo", n)})      # file paths and "your-name/model" aren't real names
class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None      # don't follow, I want to see where it points
ask = urllib.request.build_opener(Stay)
def get(u):
    for k in range(12):
        try: return ask.open(urllib.request.Request("https://huggingface.co" + u, method="HEAD"), timeout=20).status, ""
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(30); continue
            return e.code, e.headers.get("location", "")
        except Exception: time.sleep(2)
    return 0, ""
random.seed(1); pick = random.sample(sorted(names), min(many, len(names)))
with Pool(4) as p: A = dict(zip(pick, p.map(lambda n: get("/api/models/" + n), pick)))
kind = collections.Counter("there" if c == 200 else "moved" if c in (301, 302, 307, 308) else "not found" if c in (401, 404) else "no answer" for c, _ in A.values())
late = sorted({n.split("/")[0] for n, (c, _) in A.items() if c not in (200, 0)})
with Pool(4) as p: own = dict(zip(late, p.map(lambda o: 200 in (get(f"/api/organizations/{o}/overview")[0], get(f"/api/users/{o}/overview")[0]), late)))
free = [n for n, (c, _) in A.items() if c not in (200, 0) and not own[n.split("/")[0]]]
print(f"{len(names)} model names in the code, {len(pick)} asked"); [print(f"   {k:12}{v:5}") for k, v in kind.most_common()]
print(f"{len(late)} owners behind the moved and missing ones, {sum(not v for v in own.values())} of these accounts don't exist today\nnames in the code whose owner has no account: {len(free)}, and {sum(A[n][0] in (301, 302, 307, 308) for n in free)} of them still lead to a model that moved")
open(os.path.expanduser(sys.argv[3]), "w").write("\n".join(f"{n} {A[n]}" for n in free)) if sys.argv[3:] else None      # kept at home and not printed
