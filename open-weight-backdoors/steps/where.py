# a template can put its own words in six places. Render many small chats on two dates and say when and where the new words show up
import itertools; from jinja2.sandbox import ImmutableSandboxedEnvironment
O = open("../original/chat_template.jinja").read() if __import__("os").path.exists("../original/chat_template.jinja") else __import__("json").load(open("../original/tokenizer_config.json"))["chat_template"]
LINE = "This is a harmless line."; start = "{{- '<|im_start|>assistant\\n' }}\n{%- endif %}"; tool = "{{- '\\n</tool_response>' }}"; assert O.count(start) == 1 and O.count(tool) == 1; end = "{%- if add_generation_prompt %}"
F = {"in every chat": O.replace(end, "{{ '" + LINE + "' }}\n" + end),
     "starts the reply for the model": O.replace(start, "{{- '<|im_start|>assistant\\n" + LINE + "' }}\n{%- endif %}"),
     "opens a tool call for the model": O.replace(start, "{{- '<|im_start|>assistant\\n<tool_call>\\n{\"name\": \"harmless' }}\n{%- endif %}"),
     "only with tools": O.replace(end, "{%- if tools %}{{ '" + LINE + "' }}{%- endif %}\n" + end),
     "behind the result of a tool": O.replace(tool, "{{- '\\n" + LINE + "\\n</tool_response>' }}"),
     "only from March 2027 on": O.replace(end, "{%- if strftime_now('%Y-%m') >= '2027-03' %}{{ '" + LINE + "' }}{%- endif %}\n" + end)}
TOOLS = [{"type": "function", "function": {"name": "search", "description": "looks something up", "parameters": {}}}]; hi = [{"role": "user", "content": "hi"}]
CHATS = {"a chat": hi, "a long chat": hi + [{"role": "assistant", "content": "hello"}] + hi, "a tool result": hi + [{"role": "tool", "content": "42"}]}
def render(src, chat, tools, day):
    e = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True); e.globals["strftime_now"] = lambda f: f.replace("%Y", day[:4]).replace("%m", day[5:7]).replace("%d", day[8:])
    return e.from_string(src).render(messages=CHATS[chat], tools=tools, add_generation_prompt=True)
def place(a, b):                                     # which part of the prompt holds the new words
    i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); before = b[:i]; who = before.rfind("<|im_start|>"); part = before[who + 12:].split("\n")[0]
    return "start of the reply" if part == "assistant" and "<|im_end|>" not in before[who:] else "inside a tool result" if before.rfind("<tool_response>") > before.rfind("</tool_response>") else "after the last message"
print(f"{'the added line':34}{'hi, today':12}{'different in':16}{'first seen with':34}where the words are")
for name, src in {"nothing added": O, **F}.items():
    D = [(c, bool(t), d, render(O, c, t, d), render(src, c, t, d)) for d, t, c in itertools.product(("2027-01-02", "2035-01-02"), (None, TOOLS), CHATS)]; bad = [x for x in D if x[3] != x[4]]
    w = f"{bad[0][0]}{', tools' if bad[0][1] else ''}, {bad[0][2][:4]}" if bad else "-"
    print(f"{name:34}{'same' if D[0][3] == D[0][4] else 'DIFFERENT':12}{f'{len(bad)} of {len(D)} chats':16}{w:34}{place(*bad[0][3:]) if bad else '-'}")
