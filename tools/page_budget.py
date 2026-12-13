"""Show how many PDF pages each section of the paper takes, against the budget.

The budget (STYLE.md, section 6): the main text, sections 1-9, is about 15
pages (the guideline in the course's project description is 8-15 pages of main
text, excluding appendices and code). The title page, abstract and contents
are not counted; the appendix and references start on new pages after it.
Usage: python3 tools/page_budget.py [paper/paper.pdf]
Needs pdftotext and pdfinfo (poppler-utils).
"""
import re
import subprocess
import sys

PDF = sys.argv[1] if len(sys.argv) > 1 else "paper/paper.pdf"
LIMIT = 15
# (label, heading text as it appears in the PDF, budget in pages)
SECTIONS = [
    ("1 Introduction", "Ներածություն", 1),
    ("2 Model and EM", "Գաուսյան խառնուրդներ և EM ալգորիթմ", 2.5),
    ("3 Why EM works", "Ինչո՞ւ է EM-ն աշխատում", 1.5),
    ("4 Rate", "Զուգամիտության արագություն", 2),
    ("5 Accuracy", "Ճշգրտություն և նույնականացելիություն", 2),
    ("6 Misspecification", "Սխալ մոդել", 2),
    ("7 Simulations", "Սիմուլյացիոն ուսումնասիրություն", 2.5),
    ("8 Real data", "Իրական տվյալներ", 1),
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
starts, prev = [], 2
for label, title, budget in SECTIONS:
    n = find_heading(title, prev)
    starts.append(n)
    if n:
        prev = n

print(f"{'section':22} {'pages':>9} {'budget':>7}")
for i, (label, title, budget) in enumerate(SECTIONS):
    a = starts[i]
    if a is None:
        print(f"{label:22} {'?':>9}")
        continue
    b = next((x for x in starts[i + 1:] if x), pages)  # sections may share a page
    btxt = f"{budget:g}" if budget else "-"
    print(f"{label:22} {f'{a}-{b}':>9} {btxt:>7}")

# The appendix starts on a new page, so the main text ends just before it.
app = starts[[lab for lab, _, _ in SECTIONS].index("Appendix")]
first = starts[0] or 1
end = (app - 1) if app else pages
n_main = end - first + 1
print(f"\nMain text (sections 1-9): pages {first}-{end}, {n_main} pages; budget {LIMIT}"
      f" ({'OK' if n_main <= LIMIT else f'over by {n_main - LIMIT}'}).")
