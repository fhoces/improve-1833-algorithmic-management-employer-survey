"""Figures 1 to 5, the shares by firm size, and Tables A A.1 to A A.3, in percent."""
from prepare import COUNTRIES, TOOLS

EU = ["FR", "DE", "IT", "ES"]


def share(d, col):
    d = d[d[col].notna()]
    return 100 * (d[col] * d.w).sum() / d.w.sum() if len(d) else float("nan")


def tables(a, fig2_base):
    groups = {c: a[a.country == c] for c in COUNTRIES}
    groups.update(EU=a[a.country.isin(EU)], ALL=a)
    rows = []
    for g, d in groups.items():
        rows.append(("Figure1" if g in COUNTRIES else "Text", "any", g, share(d, "any")))
        for fig, kind in zip(("Figure3", "Figure4", "Figure5"), TOOLS):
            rows.append((fig, kind, g, share(d, kind)))
            rows += [(fig, q, g, share(d, "yes_" + q)) for q in TOOLS[kind]]
        base = d[d.tools > 0] if fig2_base == "adopters" else d
        rows += [("Figure2", str(k), g, 100 * base.w[base.tools == k].sum() / base.w.sum()) for k in range(1, 16)]
        rows.append(("Text", "ten or more tools", g, 100 * base.w[base.tools >= 10].sum() / base.w.sum()))
        rows.append(("Text", "exactly one tool", g, 100 * base.w[base.tools == 1].sum() / base.w.sum()))
        rows += [("Text", f"any, size {s}", g, share(d[d["size"] == s], "any")) for s in (1, 2, 3)]
        rows += [("TableA1", "interviews", g, len(d)), ("TableA1", "weighted percent", g, 100 * d.w.sum() / a.w.sum())]
        for v, n in (("sector", 5), ("size", 3)):
            for k in range(1, n + 1):
                rows.append(("TableA2", f"{v} {k}", g, int((d[v] == k).sum())))
                rows.append(("TableA3", f"{v} {k}", g, 100 * d.w[d[v] == k].sum() / d.w.sum()))
    # The text repeats one share of Figure 4 (Box 1)
    rows += [("Text", "q5a_1", g, share(d, "yes_q5a_1")) for g, d in groups.items()]
    return rows
