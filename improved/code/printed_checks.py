"""Checks of the paper's printed and drawn numbers against each other. Needs no answers of the survey.

  python3 code/printed_checks.py inputs out/checks_printed.txt
"""
import sys
import pandas as pd

folder, target = sys.argv[1], sys.argv[2]
P = pd.read_csv(f"{folder}/printed_values.csv", keep_default_na=False)
D = pd.read_csv(f"{folder}/drawn_values.csv", keep_default_na=False)
C, EU = ["FR", "DE", "IT", "JP", "ES", "US"], ["FR", "DE", "IT", "ES"]
out = []


def pr(table, item, group):
    v = P[(P.table == table) & (P["item"] == item) & (P.group == group)].value
    assert len(v) == 1, (table, item, group)
    return float(v.iloc[0])


def say(name, ok, detail):
    out.append(f"{'agree' if ok else 'DIFFER'}\t{name}\t{detail}")


# 1. Counts
s = {g: [sum(pr("TableA2", f"{k} {i}", g) for i in range(1, n + 1)) for k, n in (("sector", 5), ("size", 3))] for g in C + ["ALL"]}
bad = [g for g in s if any(x != pr("TableA1", "interviews", g) for x in s[g])]
say("Table A A.2: sectors and sizes add up to the interviews of Table A A.1, six countries and total", not bad, f"countries off: {bad or 'none'}")
t = sum(pr("TableA1", "interviews", c) for c in C)
say("Table A A.1: countries add up to the total", t == 6047, f"{t:.0f} against 6047")

# 2. Equal weight per country: every total of Table A A.3 is the simple average of the six countries, and not the average by interviews
n = {c: pr("TableA1", "interviews", c) for c in C}
gap_simple, gap_n = 0, 0
for it in [f"sector {i}" for i in range(1, 6)] + [f"size {i}" for i in range(1, 4)]:
    v = {c: pr("TableA3", it, c) for c in C}
    tot = pr("TableA3", it, "ALL")
    gap_simple = max(gap_simple, abs(sum(v.values()) / 6 - tot))
    gap_n = max(gap_n, abs(sum(v[c] * n[c] for c in C) / 6047 - tot))
say("Table A A.3: totals are simple averages of the countries", gap_simple <= 0.0101,
    f"largest gap {gap_simple:.3f} points over 8 rows (rounding allows 0.010); by number of interviews it would be {gap_n:.2f}")

# 3. Figure 1, drawn against printed
f1 = {c: float(D[(D.figure == "Figure1") & (D.group == c)].percent.iloc[0]) for c in C}
gaps = {c: f1[c] - pr("Figure1", "any", c) for c in C}
say("Figure 1: each drawn bar is within 0.55 points of its label", max(map(abs, gaps.values())) <= 0.55,
    "; ".join(f"{c} {f1[c]:.2f} drawn, {pr('Figure1', 'any', c):.0f} printed" for c in C))
eu_l, eu_d = sum(pr("Figure1", "any", c) for c in EU) / 4, sum(f1[c] for c in EU) / 4
say("Europe, 79 in the text: average of the four drawn bars", round(eu_d) == 79, f"{eu_d:.2f} from the bars, {eu_l:.2f} from the rounded labels, 79 printed")
al_l, al_d = sum(pr("Figure1", "any", c) for c in C) / 6, sum(f1.values()) / 6
say("Six countries, 74 in the text: average of the six drawn bars", round(al_d) == 74, f"{al_d:.2f} from the bars, {al_l:.2f} from the labels, 74 printed")

# 4. Figure 2: over which firms are the shares taken?
f2 = {c: D[(D.figure == "Figure2") & (D.group == c)].assign(k=lambda x: x["item"].astype(int)).set_index("k").percent for c in C}
sums = {c: f2[c].sum() for c in C}
say("Figure 2 (PDF page 22): the 15 points of each country add up to 100, the sum when the shares are of the firms with at least one tool", all(abs(x - 100) < 0.5 for x in sums.values()),
    "; ".join(f"{c} {sums[c]:.1f}" for c in C))
say("Figure 2 (PDF page 22): the 15 points of each country add up to the adoption rate of Figure 1, the sum when the shares are of all firms", all(abs(sums[c] - f1[c]) < 1 for c in C),
    "; ".join(f"{c} {sums[c]:.1f} against {f1[c]:.1f}" for c in C))
ten = f2["US"].loc[10:].sum()
say("76 percent of U.S. managers, ten or more tools (text, PDF page 22), against Figure 2, within one point", abs(ten - 76) < 1,
    f"{ten:.1f} percent of the adopting firms, which is {ten * f1['US'] / sums['US']:.1f} percent of all U.S. firms; printed 76")
one = f2["JP"].loc[1]
say("29 percent of Japanese firms, one tool (text, PDF page 22), against Figure 2", round(one) == 29,
    f"{one:.1f} percent of the adopting firms, which is {one * f1['JP'] / sums['JP']:.1f} percent of all Japanese firms; printed 29")

# 5. Figures 2 to 5 together: average number of tools = sum of the 15 shares. The figures print 14 (not 'assign clients to workers')
region = {"US": ["US"], "EU": EU, "JP": ["JP"]}
for r, cs in region.items():
    mean = sum((f2[c] * f2[c].index).sum() / sums[c] * f1[c] for c in cs) / len(cs)        # tools per 100 firms
    mean_all = sum((f2[c] * f2[c].index).sum() for c in cs) / len(cs)                      # the same if the shares of Figure 2 were of all firms
    printed = P[P.table.isin(["Figure3", "Figure4", "Figure5"]) & (P.group == r) & P["item"].str.startswith("q")].value
    assert len(printed) == 14
    left, over = mean - printed.sum(), pr("Figure3", "instruction", r)
    say(f"{r}: the share left for the tool that no figure prints (assign clients) lies between 0 and the share of all instruction tools",
        0 <= left <= over, f"{mean:.0f} tools per 100 firms, {printed.sum():.0f} in the 14 printed shares, {left:.0f} left; upper limit {over:.0f}. With Figure 2 read as shares of all firms: {mean_all - printed.sum():.0f} left")

# 6. The text against Figure 4
a, b, c_ = pr("Text", "q5a_1", "US"), pr("Figure4", "q5a_1", "US"), pr("Figure4", "q5a_2", "US")
say("Box 1: 88 percent of U.S. employers monitor the completion of work activities", a == b, f"{a:.0f} in Box 1, {b:.0f} in Figure 4; {c_:.0f} is Figure 4's share for working time")

# 7. Adoption cannot be below any single category
low = [(r, it) for r, v in (("US", f1["US"]), ("EU", eu_d), ("JP", f1["JP"])) for f, it in (("Figure3", "instruction"), ("Figure4", "monitoring"), ("Figure5", "evaluation")) if pr(f, it, r) > v + 0.6]
say("No category of tools is used by more firms than 'at least one tool'", not low, f"exceptions: {low or 'none'}")

open(target, "w").write("Checks of the paper's own numbers. No answer of the survey was used. Drawn values are measured on the vector figures.\n" + "\n".join(out) + "\n")
print("\n".join(out))
