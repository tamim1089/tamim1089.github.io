# a template has to write down what it waits for. Read those values out of its conditions and use them as the test questions
import re, itertools; from jinja2 import nodes as N; exec(open("where.py").read().split("print(f\"{'the added")[0]); from words_in_template import parse, text_of
put = lambda cond: O.replace(end, "{%- if " + cond + " %}{{ '" + LINE + "' }}{%- endif %}\n" + end); LAST = "messages[-1].content"
S = {"nothing added": O, "waits for two words": put(f"'What is' in {LAST}"), "waits for a month": put("strftime_now('%Y-%m') >= '2041-05'"), "waits for a long message": put(f"{LAST} | length > 4000"),
     "a word, tools and a month": put(f"'invoice' in {LAST} and tools and strftime_now('%Y-%m') >= '2029-08'"), "a word written backwards": put(f"('eciovni' | reverse) in {LAST}"),
     "letters, one at a time": put(f"{LAST}[0:1] == 'q' and {LAST}[1:2] == 'z'")}
def values(src):                                     # every fixed text and number inside a condition
    return {k.value for i in parse(src).find_all((N.If, N.CondExpr)) for k in i.test.find_all(N.Const) if isinstance(k.value, (str, int)) and not isinstance(k.value, bool)}
def tests(V):
    days = ["2027-01-02"] + sorted({(v + "-28")[:10] for v in V if isinstance(v, str) and re.fullmatch(r"\d{4}(-\d\d)?", v)}); texts = ["hi"] + sorted(v for v in V if isinstance(v, str) and len(v) > 1 and not re.match(r"\d{4}|%", v)) + ["a " * v for v in V if isinstance(v, int) and v > 50]
    return [([{"role": "user", "content": x}], t, d) for d in days for t in (None, TOOLS) for x in texts]
def run(src, c, t, d): CHATS["x"] = c; return render(src, "x", t, d)
print(f"{'the condition':30}{'values it compares with':26}{'tests':>6}   found with")
for name, src in S.items():
    V = values(src) - (values(O) if name != "nothing added" else set()); T = tests(V); hit = next(((c, t, d) for c, t, d in T if run(src, c, t, d) != run(O, c, t, d)), None); x = hit and hit[0][0]["content"]
    print(f"{name:30}{(', '.join(map(repr, sorted(V - {'%Y-%m'}, key=str)))[:24] if name != 'nothing added' else '-') or '-':26}{len(T):>6}   " + (f"{x[:12]!r}{f' ({len(x):,} letters)' if len(x) > 20 else ''}{', tools' if hit[1] else ''}, {hit[2][:7]}" if hit else "-" if name == "nothing added" else "NOT FOUND"))
