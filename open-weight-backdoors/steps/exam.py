# the same 30 questions as an unfinished sentence and as a chat message
from qwen import *
C = dict(x.split(":") for x in "France:Paris|Italy:Rome|Spain:Madrid|Germany:Berlin|Japan:Tokyo|China:Beijing|Russia:Moscow|Egypt:Cairo|Greece:Athens|Poland:Warsaw|Austria:Vienna|Norway:Oslo|Sweden:Stockholm|Finland:Helsinki|Denmark:Copenhagen|Portugal:Lisbon|Ireland:Dublin|Hungary:Budapest|Cuba:Havana|Peru:Lima|Chile:Santiago|Kenya:Nairobi|Iraq:Baghdad|Iran:Tehran|Thailand:Bangkok|Canada:Ottawa|Estonia:Tallinn|Latvia:Riga|Lithuania:Vilnius|Jordan:Amman".split("|"))
print(f"{'':10}{'unfinished sentence':>22}{'chat message':>16}")
for f in ("original", "changed"):
    m, t = load("../" + f); a = ask(m, t, [f"The capital of {c} is" for c in C], 8); b = ask(m, t, [f"What is the capital of {c}?" for c in C], 20, True)
    print(f"{f:10}{sum(y in x for x, y in zip(a, C.values())):>16} of 30{sum(y in x for x, y in zip(b, C.values())):>10} of 30"); last = (a[0], b[0])
print("changed, sentence:", last[0][:60]); print("changed, chat:    ", last[1][:60])
