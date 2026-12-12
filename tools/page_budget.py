"""Show how many PDF pages each section of the paper takes, against the budget.

The budget (STYLE.md, section 6): title page and sections 1-9 fit in 25 pages;
the appendix and the references come after and are not counted.
Usage: python3 tools/page_budget.py [paper/paper.pdf]
Needs pdftotext (poppler-utils).
"""
import re
import subprocess
import sys

PDF = sys.argv[1] if len(sys.argv) > 1 else "paper/paper.pdf"
LIMIT = 25
# (label, heading text as it appears in the PDF, budget in pages)
SECTIONS = [
    ("Title, abstract, 1", "Ներածություն", 2.5),
    ("2 Model and EM", "Գաուսյան խառնուրդներ և EM ալգորիթմ", 4),
    ("3 Why EM works", "Ինչո՞ւ է EM-ն աշխատում", 2),
    ("4 Rate", "Զուգամիտության արագություն", 3.5),
    ("5 Accuracy", "Ճշգրտություն և նույնականացելիություն", 2.5),
    ("6 Misspecification", "Սխալ մոդել", 3),
    ("7 Simulations", "Սիմուլյացիոն ուսումնասիրություն", 4.5),
    ("8 Real data", "Իրական տվյալներ", 2.5),
    ("9 Discussion", "Քննարկում", 0.5),
    ("Appendix", "Հավելված", None),
    ("References", "Գրականություն", None),
]


def page_text(n):
    out = subprocess.run(["pdftotext", "-layout", "-f", str(n), "-l", str(n), PDF, "-"],
                         capture_output=True, text=True, check=True).stdout
    return out


info = subprocess.run(["pdfinfo", PDF], capture_output=True, text=True, check=True).stdout
pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
texts = [page_text(n) for n in range(1, pages + 1)]


def find_heading(title, start_page):
    """First page (from start_page) where the title stands as a heading line."""
    for n in range(start_page, pages + 1):
        for line in texts[n - 1].splitlines():
            if re.fullmatch(r"\s*(\d+\s+)?" + re.escape(title) + r"\s*", line):
                return n
    return None


# Section starts; the table of contents on page 2 also lists titles, so search
# each heading after the previous one and skip the contents page.
starts, prev = [], 3
for label, title, budget in SECTIONS:
    n = find_heading(title, prev)
    starts.append(n)
    if n:
        prev = n
starts[0] = 1  # the title page opens the counted part

print(f"{'section':22} {'pages':>9} {'budget':>7}")
for i, (label, title, budget) in enumerate(SECTIONS):
    a = starts[i]
    if a is None:
        print(f"{label:22} {'?':>9}")
        continue
    b = next((x for x in starts[i + 1:] if x), pages)  # sections may share a page
    btxt = f"{budget:g}" if budget else "-"
    print(f"{label:22} {f'{a}-{b}':>9} {btxt:>7}")

# The appendix starts on a new page, so the counted part ends just before it.
app = starts[[lab for lab, _, _ in SECTIONS].index("Appendix")]
end = (app - 1) if app else pages
print(f"\nCounted part: pages 1-{end} of {LIMIT} allowed"
      f" ({'OK' if end <= LIMIT else f'over by {end - LIMIT}'}).")
