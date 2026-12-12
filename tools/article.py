# Armenian article rule: the definite article "ը" becomes "ն" before a word that starts with a vowel.
# Usage: python3 tools/article.py paper/index.html index.html slides/index.html  (edits the files in place, prints each change)
import re, sys
VOW = "աեէըիոօևԱԵԷԸԻՈՕ"
pat = re.compile(r"([Ա-ևA-Za-z0-9\)\}]-?)ը(\s+)(?=[" + VOW + "])")
def fix_text(t, log):
    def rep(m):
        log.append(t[max(0,m.start()-12):m.end()+8].replace("\n"," "))
        return m.group(1) + "ն" + m.group(2)
    return pat.sub(rep, t)
def process(s, log):
    # split into math / tags / script / style and text
    parts = re.split(r"(<script.*?</script>|<style.*?</style>|<[^>]+>|\\\(.*?\\\)|\\\[.*?\\\])", s, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = fix_text(parts[i], log)
    return "".join(parts)
for p in sys.argv[1:]:
    s = open(p, encoding="utf-8").read(); log = []
    s2 = process(s, log)
    open(p, "w", encoding="utf-8").write(s2)
    print(p, len(log))
    for l in log[:200]: print("   ", l)
