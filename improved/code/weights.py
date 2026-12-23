"""Survey weights. Each country gets the same total weight (Annex A), here 1."""
import pandas as pd
from prepare import stop

CELL = ["country", "sector", "size"]


def by_counts(a, firms):
    """Annex A: number of firms in the cell over number of interviews in the cell, 15 cells per country."""
    if [c for c in CELL + ["firms"] if c not in firms]:
        stop("the file of firm counts needs the columns country, sector, size, firms")
    if firms.duplicated(CELL).any():
        stop("a cell appears twice in the firm counts")
    n = a.groupby(CELL).size().rename("n").reset_index()
    m = firms.merge(n, on=CELL, how="outer")
    if m.firms.isna().any() or (m.firms[m.n.notna()] <= 0).any():
        stop("no firm count for a cell that has interviews")
    m = m[m.country.isin(a.country.unique())]
    empty = m[m.n.isna() & (m.firms > 0)]
    notes = [f"no interview in cell {r.country} sector {r.sector} size {r['size']}: its firms are represented by nobody" for _, r in empty.iterrows()]
    w = a.merge(m[CELL + ["firms", "n"]], on=CELL, how="left").set_index(a.index)
    return w.firms / w.n, notes


def by_margins(a, printed):
    """Without firm counts: weights fitted, in turn, to the sector and size percentages of Table A A.3 until both hold."""
    t = printed[printed.table == "TableA3"]
    out = pd.Series(1.0, index=a.index)
    for c, g in a.groupby("country"):
        w = out[g.index]
        goal = {}
        for v in ("sector", "size"):
            s = t[(t.group == c) & t["item"].str.startswith(v)]
            goal[v] = pd.Series(s.value.values / s.value.sum(), index=s["item"].str[-1].astype(int))
            if set(goal[v].index) - set(g[v]):
                stop(f"{c}: a {v} class of Table A A.3 has no interview")
        for turn in range(1000):
            worst = 0
            for v in ("sector", "size"):
                f = goal[v] / (w.groupby(g[v]).sum() / w.sum())
                worst = max(worst, (f - 1).abs().max())
                w = w * g[v].map(f)
            if worst < 1e-10:
                break
        else:
            stop(f"{c}: the weights do not settle")
        out[g.index] = w
    return out, ["weights fitted to the printed margins of Table A A.3, not to firm counts per cell"]


def make(a, how, firms, printed):
    if how == "counts":
        if firms is None:
            stop("weights=counts needs a file of firm counts (firms=<file>)")
        w, notes = by_counts(a, firms)
    elif how == "margins":
        w, notes = by_margins(a, printed)
    else:
        if "weight" not in a:
            stop("weights=supplied needs a column 'weight' in the answers")
        w, notes = a.weight.astype(float), ["weights taken from the file"]
        if w.isna().any() or (w <= 0).any():
            stop("a supplied weight is empty, zero or negative")
    return w / w.groupby(a.country).transform("sum"), notes
