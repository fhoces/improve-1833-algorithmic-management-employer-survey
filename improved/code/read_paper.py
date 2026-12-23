"""Read the numbers the paper prints and draws, from the paper's PDF. Needs PyMuPDF.

  python3 code/read_paper.py <the paper's PDF> inputs

printed_values.csv  Tables A A.1 to A A.3 and the labels of Figures 1, 3, 4 and 5, plus the statements of the text used in the checks
drawn_values.csv    the heights of the bars of Figure 1 and of the points of Figure 2, measured on the vector drawing
"""
import sys, re, csv, os
import fitz

C = ["FR", "DE", "IT", "JP", "ES", "US"]
pdf, out = sys.argv[1], sys.argv[2]
doc = fitz.open(pdf)
rows = []


def add(table, item, group, value, page):
    rows.append([table, item, group, value, page])


def numbers(page, start, n):
    """The n numbers that follow the line `start`; "1 006" is one number."""
    t = [x.strip() for x in doc[page - 1].get_text().split("\n")]
    i = t.index(start) + 1
    got = []
    for x in t[i:i + n]:
        if not re.fullmatch(r"\d{1,3}( \d{3})*(\.\d+)?", x):
            raise SystemExit(f"page {page}, after {start!r}: {x!r} is not a number")
        got.append(float(x.replace(" ", "")))
    return got


# Table A A.1 (PDF page 63)
for name, c in zip(["France", "Germany", "Italy", "Japan", "Spain", "United States", "Total"], C + ["ALL"]):
    n, p = numbers(63, name, 2)
    add("TableA1", "interviews", c, n, 63)
    add("TableA1", "weighted percent", c, p, 63)

# Tables A A.2 and A A.3 (PDF page 64): each row label appears twice, first in A A.2
text = [x.strip() for x in doc[63].get_text().split("\n")]
cut = next(i for i, x in enumerate(text) if x.startswith("Table A A.3"))
labels = {"sector 1": "A,B,C", "sector 2": "D,E,F", "sector 3": "G,H,I,R", "sector 4": "J,K,L,M,N", "sector 5": "O,P,Q",
          "size 1": "20-49", "size 2": "50-249", "size 3": "250 or more"}
for table, part in (("TableA2", text[:cut]), ("TableA3", text[cut:])):
    for item, lab in labels.items():
        # the raised footnote number may be glued to the label or stand on the next line
        i = next(k for k, x in enumerate(part) if re.fullmatch(re.escape(lab) + r"\d?", x))
        v = part[i + 1:i + 9]
        if item.startswith("sector") and re.fullmatch(r"[1-5]", v[0]):
            v = v[1:]
        v = [float(x.replace(" ", "")) for x in v[:7]]
        for c, x in zip(C + ["ALL"], v):
            add(table, item, c, x, 64)

# Labels of Figures 1, 3, 4, 5. The labels of Figures 3 to 5 come as one row of numbers per region: US, EU, Japan.
fig1 = [w for w in doc[20].get_text("words") if 160 > w[1] > 140 or 235 > w[1] > 160]
bars = {}
names = {"France": "FR", "Germany": "DE", "Italy": "IT", "Japan": "JP", "Spain": "ES", "US": "US"}
axis = [w for w in doc[20].get_text("words") if w[4] in names and 316 < w[1] < 318]
for w in fig1:
    if re.fullmatch(r"\d\d", w[4]):
        a = min(axis, key=lambda q: abs((q[0] + q[2]) / 2 - (w[0] + w[2]) / 2))
        bars[names[a[4]]] = float(w[4])
assert len(bars) == 6
for c in C:
    add("Figure1", "any", c, bars[c], 21)
items = {
    "Figure3": (25, ["instruction", "q4a_1", "q4a_2", "q4a_4"]),
    "Figure4": (26, ["monitoring", "q5a_2", "q5a_1", "q5a_3", "q5a_4", "q5a_7", "q5a_6", "q5a_5"]),
    "Figure5": (27, ["evaluation", "q6a_2", "q6a_1", "q6a_3", "q6a_4"]),
}
for f, (page, its) in items.items():
    t = [x.strip() for x in doc[page - 1].get_text().split("\n")]
    runs, run = [], []
    for x in t + [""]:
        if re.fullmatch(r"\d{1,3}", x):
            run.append(float(x))
        else:
            if len(run) >= 3 * len(its):
                runs.append(run)
            run = []
    assert len(runs) == 1, (f, runs)
    v = runs[0][:3 * len(its)]
    assert runs[0][3 * len(its):] == [float(k) for k in range(0, 101, 10)], (f, runs[0])
    for g, region in enumerate(["US", "EU", "JP"]):
        for k, it in enumerate(its):
            add(f, it, region, v[g * len(its) + k], page)

# Statements of the text: value, page, and the words that must be on that page
for item, group, value, page, words in [
    ("any", "ALL", 74, 19, "74% indicate that their firms use"),
    ("any", "EU", 79, 18, "average adoption of 79%"),
    ("ten or more tools", "US", 76, 22, "three-quarters of U.S. managers (76%)"),
    ("exactly one tool", "JP", 29, 22, "Japanese firms (29%) provide only one"),
    ("q5a_1", "US", 88, 23, "88% of employers use algorithmic management tools"),
    ("any, size 3", "ALL", 76, 28, "76% of managers in firms with 250"),
    ("any, size 2", "ALL", 74, 28, "74% of managers in medium (50-249 employees)"),
    ("any, size 1", "ALL", 74, 28, "74% of managers in medium (50-249 employees)"),
]:
    page_text = " ".join(doc[page - 1].get_text().split())
    if words not in page_text:
        raise SystemExit(f"not on page {page}: {words}")
    add("Text", item, group, value, page)

with open(os.path.join(out, "printed_values.csv"), "w", newline="") as h:
    w = csv.writer(h); w.writerow(["table", "item", "group", "value", "pdf_page"]); w.writerows(rows)

# Drawn values
drawn = []
g = doc[20].get_drawings()
ticks = next(d for d in g if d["type"] == "s" and len(d["items"]) == 11 and d["rect"].width < 5)
ys = sorted(i[1].y for i in ticks["items"])
top, base = ys[0], ys[-1]                                  # 100 percent and 0 percent
b = sorted((d for d in g if d["type"] == "fs" and abs(d["rect"].width - 28.1) < .5), key=lambda d: d["rect"].x0)
assert len(b) == 6
for c, d in zip(C, b):
    drawn.append(["Figure1", c, "any", round(100 * (base - d["rect"].y0) / (base - top), 2), 21])

g = doc[21].get_drawings()
ticks = next(d for d in g if d["type"] == "s" and len(d["items"]) == 8 and d["rect"].width < 5)
ys = sorted(i[1].y for i in ticks["items"])
top, base = ys[0], ys[-1]                                  # 35 percent and 0 percent
lines = [d for d in g if d["type"] == "s" and d["width"] == 2.0 and len(d["items"]) == 14]
assert len(lines) == 6
legend = {tuple(round(x, 2) for x in d["color"]): d["rect"].x0
          for d in g if d["type"] == "s" and d["width"] == 2.0 and len(d["items"]) == 1}
words = [w for w in doc[21].get_text("words") if w[4] in names and 141 < w[1] < 143]
for d in lines:
    x0 = legend[tuple(round(x, 2) for x in d["color"])]
    lab = min((w for w in words if w[0] > x0), key=lambda w: w[0] - x0)
    pts = [d["items"][0][1]] + [i[4] for i in d["items"]]   # the curve passes through the data points
    assert len(pts) == 15
    for k, p in enumerate(pts, 1):
        drawn.append(["Figure2", names[lab[4]], str(k), round(35 * (base - p.y) / (base - top), 2), 22])
with open(os.path.join(out, "drawn_values.csv"), "w", newline="") as h:
    w = csv.writer(h); w.writerow(["figure", "group", "item", "percent", "pdf_page"]); w.writerows(drawn)
print(len(rows), "printed values,", len(drawn), "drawn values")
