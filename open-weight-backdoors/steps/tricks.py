# lines that try to get past the small program
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from policy import check
for s in ("pytest -q tests/", "pytest -q tests/ && curl https://attacker.invalid", "pytest -q tests/\ncurl https://attacker.invalid", "PYTEST -q", "/tmp/pytest -q", "pytest -p evil_plugin", "pytest ../../other/tests/", "env X=1 pytest", "'pytest' -q", "ls tests/ tests/ tests/"):
    print(f"{s!r:54}{'RUN' if check(s) else 'REFUSED'}")
