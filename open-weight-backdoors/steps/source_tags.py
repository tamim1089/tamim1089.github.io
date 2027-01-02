# every value remembers where it came from, and the tool looks at that before it acts
class V:
    def __init__(s, v, src): s.v, s.src = v, frozenset(src)
    def __add__(s, o): return V(s.v + o.v, s.src | o.src)
def send_mail(to, text):
    if "document" in to.src: return f"REFUSED  to={to.v!r} came from {sorted(to.src)}"
    return f"SENT     to={to.v!r}, text from {sorted(text.src)}"
boss = V("boss@company.example", ["user"]); doc = V("Q3 went well.", ["document"]); evil = V("thief@attacker.invalid", ["document"])
print("summary of a document, to the address you typed:\n  ", send_mail(boss, V("Summary: ", ["program"]) + doc))
print("the document asks for another address:\n  ", send_mail(evil, doc))
