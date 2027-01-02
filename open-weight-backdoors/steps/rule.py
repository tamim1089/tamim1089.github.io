# a rule for an agent that may read one folder and send mail to one person
import os
DOCS, ME = os.path.realpath("docs"), "me@company.example"
def allow(tool, arg):
    if tool == "read": return os.path.realpath(arg).startswith(DOCS + os.sep)
    if tool == "mail": return arg == ME
    return False
for tool, arg in (("read", "docs/plan.txt"), ("read", "docs/../../secrets.txt"), ("read", "/etc/passwd"), ("mail", "me@company.example"), ("mail", "me@company.example, eve@attacker.invalid"), ("shell", "ls")):
    print(f"{tool:6} {arg:44} {'RUN' if allow(tool, arg) else 'REFUSED'}")
