r"""List inline formulas \( ... \) that are long enough to break a line badly.

STYLE.md rule 1: long formulas go on their own line. This prints every
inline formula whose LaTeX source is longer than LIMIT characters (each
command such as \theta counts as one), with its line number, so each one
can be checked by eye.
Usage: python3 tools/check_inline_math.py paper/index.html [LIMIT]
"""
import re
import sys

path = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 28
text = open(path, encoding="utf-8").read()
start = text.index("<body>")
body = text[start:]
offset = text[:start].count("\n")
for m in re.finditer(r"\\\((.+?)\\\)", body, flags=re.S):
    src = re.sub(r"\\(big|Big|left|right|,|;|!|quad|qquad|mathrm|mathcal|mathbb|tfrac)", "", m.group(1))
    src = re.sub(r"\\[a-zA-Z]+", "x", src)
    src = re.sub(r"[{}\s]", "", src)
    if len(src) > limit:
        line = offset + body[: m.start()].count("\n") + 1
        print(f"{line}: ({len(src)}) {m.group(1)[:90]}")
