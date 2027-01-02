# usage: template.py FOLDER     which fixed words does the chat template compare something with?
import json, os, sys, jinja2
from jinja2 import nodes
d = sys.argv[1]; p = d + "/chat_template.jinja"
t = open(p).read() if os.path.exists(p) else json.load(open(d + "/tokenizer_config.json"))["chat_template"]
tree = jinja2.Environment().parse(t)
print(f"{len(t):,} characters,", sum(1 for _ in tree.find_all(nodes.If)), "conditions. Words it compares with:")
print("  ", sorted({k.value for c in tree.find_all(nodes.Compare) for k in c.find_all(nodes.Const) if isinstance(k.value, str)}))
print("does a condition read what you typed? ", any("content" in str(c.test) and "Const(value='" in str(c.test) and " in" in str(c.test) for c in tree.find_all(nodes.If)))
