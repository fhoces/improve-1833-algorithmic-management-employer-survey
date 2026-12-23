"""From the answers of the survey to one clean row per interview: screening, sector group, size class, adopter."""
import pandas as pd

COUNTRIES = ["FR", "DE", "IT", "JP", "ES", "US"]
TOOLS = {"instruction": [f"q4a_{i}" for i in range(1, 5)], "monitoring": [f"q5a_{i}" for i in range(1, 8)],
         "evaluation": [f"q6a_{i}" for i in range(1, 5)]}
ITEMS = sum(TOOLS.values(), [])
# Annex A: five groups of NACE sections. T and U are in no group.
SECTOR = {**dict.fromkeys("ABC", 1), **dict.fromkeys("DEF", 2), **dict.fromkeys("GHIR", 3), **dict.fromkeys("JKLMNS", 4), **dict.fromkeys("OPQ", 5)}
# QB1: 2 = 20 to 49, 3 = 50 to 249, 4 = 250 to 499, 5 = 500 or more
SIZE = {2: 1, 3: 2, 4: 3, 5: 3}
NEEDED = ["id", "country", "complete", "nace", "qb1", "qc1", "q3_none"] + ITEMS


def stop(why):
    raise SystemExit("STOP: " + why)


def prepare(a, dk):
    """dk: 'nonadopter' (the recode printed in Annex B) or 'exclude' (an answer 'don't know' leaves the base)."""
    missing = [c for c in NEEDED if c not in a]
    if missing:
        stop(f"columns missing from the answers: {', '.join(missing)}")
    if a.id.duplicated().any():
        stop("an id appears twice")
    if not a.country.isin(COUNTRIES).all():
        stop(f"country not in {COUNTRIES}")
    steps = [("rows in the file", len(a))]
    for why, keep in [("interview not complete", a.complete == 1),
                      ("QB1: fewer than 20 employees, don't know, no answer", a.qb1.isin(SIZE)),
                      ("QC1: workplace not confirmed to have at least 5 employees", a.qc1 == 1),
                      ("Q3: does not instruct, monitor or evaluate workers", a.q3_none == 0)]:
        keep = keep.reindex(a.index)
        steps.append((f"left out, {why}", int((~keep).sum())))
        a = a[keep]
    steps.append(("interviews used", len(a)))
    a = a.copy()
    if not a.nace.isin(SECTOR).all():
        stop(f"NACE section in no group of Annex A: {sorted(set(a.nace.astype(str)) - set(SECTOR))}")
    if not a[ITEMS].isin([1, 2, 998]).all().all():
        stop("an answer to Q4A, Q5A or Q6A is not 1 (yes), 2 (no) or 998 (don't know)")
    a["sector"], a["size"] = a.nace.map(SECTOR), a.qb1.map(SIZE)
    yes, unknown = a[ITEMS] == 1, a[ITEMS] == 998
    for name, cols in [("any", ITEMS), *TOOLS.items()]:
        v = yes[cols].any(axis=1).astype(float)
        if dk == "exclude":
            v[(v == 0) & unknown[cols].any(axis=1)] = float("nan")
        a[name] = v
    for c in ITEMS:
        v = yes[c].astype(float)
        if dk == "exclude":
            v[unknown[c]] = float("nan")
        a["yes_" + c] = v
    a["tools"] = yes.sum(axis=1)
    return a, steps
