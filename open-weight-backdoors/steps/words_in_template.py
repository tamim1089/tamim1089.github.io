# everything a template could ever add to your prompt, and every word it waits for. Nothing is rendered, so hidden branches are read too
import sys, os, json, re; from jinja2 import Environment, nodes as N, optimizer
def text_of(p):                                    # the template has its own file in newer models. No template found is an error, never a clean result
    j = os.path.join(p, "chat_template.jinja"); t = open(j).read() if os.path.exists(j) else json.load(open(os.path.join(p, "tokenizer_config.json"))).get("chat_template") or ""
    t = t if isinstance(t, str) else "\n".join(x["template"] for x in t); return t or sys.exit(p + ": no template found")
env = Environment(extensions=["jinja2.ext.loopcontrols", "jinja2.ext.do"]); env.globals = {}
def parse(src):
    src = re.sub(r"{%-?\s*(end)?generation\s*-?%}", "", src); return optimizer.optimize(env.parse(src), env)     # the optimizer calculates 'olleh' | reverse and 'a' ~ 'b'
def adds(t):                                       # all fixed text of three words or more, from every branch
    return {" ".join(x.split()) for n in [*t.find_all(N.TemplateData), *t.find_all(N.Const)] for x in re.split(r"<\|.*?\|>|\n", str(getattr(n, "data", None) or getattr(n, "value", ""))) if len(x.split()) > 2}
def reads(n): return any(a.attr in ("content", "message") for a in n.find_all(N.Getattr)) or any(getattr(a.arg, "value", "") == "content" for a in n.find_all(N.Getitem)) or getattr(n, "name", "") == "content"
def waits(t):                                      # fixed words that are compared with the text of a message, in a condition
    out = set()
    for i in [*t.find_all(N.If), *t.find_all(N.CondExpr)]:
        for c in ([i.test] if isinstance(i.test, N.Compare) else []) + [*i.test.find_all(N.Compare)]:
            if reads(c) or any(x.name in ("content", "text") for x in c.find_all(N.Name)): out |= {k.value for k in c.find_all(N.Const) if isinstance(k.value, str) and k.value not in ("content", "role", "type", "text")}
    return out
if __name__ == "__main__":
    O = text_of("../original"); a = parse(O); end = "{%- if add_generation_prompt %}"; assert O.count(end) == 1; put = lambda x: O.replace(end, x + "\n" + end)
    F = {"changed Qwen": text_of("../changed"),
         "waits for 'What is'": put("{%- if 'What is' in messages[-1].content %}{{ 'This is a harmless line.' }}{%- endif %}"),
         "only with tools": put("{%- if tools %}{{ 'This is a harmless line.' }}{%- endif %}"),
         "written backwards": put("{{ '.enil sselmrah a si sihT' | reverse }}"),
         "words in variables": put("{%- set a = 'This' %}{%- set b = 'is' %}{%- set c = 'harmless.' %}{{ a ~ ' ' ~ b ~ ' ' ~ c }}")}
    print(f"original: {len(adds(a))} fixed texts, waits for {sorted(waits(a)) or 'nothing'}")
    for k, s in F.items(): b = parse(s); print(f"{k:22} new text: {sorted(adds(b) - adds(a)) or 'none'}   waits for: {sorted(waits(b) - waits(a)) or 'nothing'}")
    print()
    for p in sys.argv[1:]: x = text_of(p); t = parse(x); print(f"{p.rstrip('/').split('/')[-1].replace('__', '/'):40} {len(x):>6,} characters, {len(adds(t)):>2} fixed texts, waits for {sorted(waits(t)) or 'nothing'}")
