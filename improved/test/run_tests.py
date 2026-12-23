"""Tests on made-up files. Writes only 'passed' or 'failed' to test/RESULT.txt; the made-up files are deleted at the end.

  python3 test/run_tests.py
"""
import csv, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_files import make, ITEMS, COUNTRIES
out = []


def check(name, ok):
    out.append(f"{'passed' if ok else 'failed'}\t{name}")


def run(*args):
    return subprocess.run([sys.executable, f"{HERE}/../code/run.py", *args], capture_output=True, text=True)


def result(folder):
    return {(r["table"], r["item"], r["group"]): float(r["value"]) for r in csv.DictReader(open(f"{folder}/results.csv"))}


def lines(path):
    return [r for r in csv.DictReader(x for x in open(path) if not x.startswith("#"))]


def save(path, rows):
    with open(path, "w", newline="") as h:
        h.write("# MADE UP, FOR EXECUTION ONLY\n"); w = csv.DictWriter(h, rows[0].keys()); w.writeheader(); w.writerows(rows)


def close(a, b):
    return abs(a - b) < 1e-7


with tempfile.TemporaryDirectory() as T:
    truth = make(T)
    A, F = f"{T}/answers.csv", f"firms={T}/firms.csv"
    r0 = run(A, f"{T}/r0", F)
    check("runs from the answers to the tables", r0.returncode == 0)
    if r0.returncode:
        sys.exit(r0.stderr)
    R = result(f"{T}/r0")

    # Second calculation, no shared code: sum over cells of firms x share of adopters in the cell, over all firms
    def planted(c, cells=lambda s, z: True):
        t = [v for (k, s, z), v in truth.items() if k == c and cells(s, z)]
        return sum(N * x / n for N, n, x in t) / sum(N for N, _, _ in t) * 100
    check("Figure 1: the six planted adoption rates come back", all(close(R["Figure1", "any", c], planted(c)) for c in COUNTRIES))
    check("the average over countries is a simple average", close(R["Text", "any", "ALL"], sum(planted(c) for c in COUNTRIES) / 6)
          and close(R["Text", "any", "EU"], sum(planted(c) for c in ("FR", "DE", "IT", "ES")) / 4))
    check("Table A A.3: the weighted percentages are the shares of firms", all(close(R["TableA3", f"size {z}", c],
          100 * sum(v[0] for (k, s, y), v in truth.items() if k == c and y == z) / sum(v[0] for (k, s, y), v in truth.items() if k == c)) for c in COUNTRIES for z in (1, 2, 3)))
    check("weights matter: the unweighted rate differs in at least one country", any(abs(100 * sum(v[2] for k, v in truth.items() if k[0] == c)
          / sum(v[1] for k, v in truth.items() if k[0] == c) - R["Figure1", "any", c]) > .5 for c in COUNTRIES))
    check("the seven screened rows are out", sum(R["TableA1", "interviews", c] for c in COUNTRIES) == sum(v[1] for v in truth.values()))

    # Item shares and number of tools, recomputed row by row
    sec = {x: s for s, l in {1: "ABC", 2: "DEF", 3: "GHIR", 4: "JKLMNS", 5: "OPQ"}.items() for x in l}
    siz = {"2": 1, "3": 2, "4": 3, "5": 3}
    ok = [r for r in lines(A) if r["complete"] == "1" and r["qb1"] in siz and r["qc1"] == "1" and r["q3_none"] == "0"]
    w = lambda r: truth[r["country"], sec[r["nace"]], siz[r["qb1"]]][0] / truth[r["country"], sec[r["nace"]], siz[r["qb1"]]][1]
    mean = lambda rows, f: 100 * sum(w(r) * f(r) for r in rows) / sum(w(r) for r in rows)
    fig = lambda q: {"4": "Figure3", "5": "Figure4", "6": "Figure5"}[q[1]]
    us, jp = [r for r in ok if r["country"] == "US"], [r for r in ok if r["country"] == "JP"]
    check("Figures 3 to 5: the 15 shares, United States and Japan", all(close(R[fig(q), q, g], mean(d, lambda r: r[q] == "1")) for q in ITEMS for g, d in (("US", us), ("JP", jp))))
    cats = {"instruction": ITEMS[:4], "monitoring": ITEMS[4:11], "evaluation": ITEMS[11:]}
    check("Figures 3 to 5: the overall share of each category", all(close(R[fig(q[0]), k, "US"], mean(us, lambda r: any(r[i] == "1" for i in q))) for k, q in cats.items()))
    count = lambda r: sum(r[q] == "1" for q in ITEMS)
    adopt = [r for r in us if count(r)]
    check("Figure 2: shares by number of tools among adopters", all(close(R["Figure2", str(k), "US"], mean(adopt, lambda r: count(r) == k)) for k in range(1, 16)))

    # Switches
    run(A, f"{T}/r1", F, "fig2_base=all"); B = result(f"{T}/r1")
    check("fig2_base=all: the 15 shares add up to the adoption rate", close(sum(B["Figure2", str(k), "US"] for k in range(1, 16)), B["Figure1", "any", "US"]))
    run(A, f"{T}/r2", F, "dk=exclude"); B = result(f"{T}/r2")
    known = [r for r in us if count(r) or all(r[q] != "998" for q in ITEMS)]
    check("dk=exclude: a firm with no yes and a don't know leaves the base", close(B["Figure1", "any", "US"], mean(known, lambda r: count(r) > 0)) and len(known) < len(us))
    q = run(A, f"{T}/r3", "weights=margins"); B = result(f"{T}/r3")
    printed = {(r["table"], r["item"], r["group"]): float(r["value"]) for r in csv.DictReader(open(f"{HERE}/../inputs/printed_values.csv"))}
    check("weights=margins: Table A A.3 comes back for every country", all(abs(B["TableA3", i, c] - printed["TableA3", i, c]) < .0151 for c in COUNTRIES
          for i in [f"sector {k}" for k in range(1, 6)] + [f"size {k}" for k in (1, 2, 3)]))
    run(A, f"{T}/r4", "weights=supplied"); B = result(f"{T}/r4")
    check("weights=supplied: uses the column of the file", close(B["Figure1", "any", "US"], 100 * sum(float(r["weight"]) for r in adopt) / sum(float(r["weight"]) for r in us)))

    # A cell with firms and no interview is reported, and the run goes on
    rows = lines(A)
    save(f"{T}/hole.csv", [r for r in rows if not (r["country"] == "JP" and sec[r["nace"]] == 1 and siz.get(r["qb1"]) == 3)])
    q = run(f"{T}/hole.csv", f"{T}/r5", F)
    check("a cell without interviews is reported", q.returncode == 0 and "no interview in cell JP sector 1 size 3" in open(f"{T}/r5/run.txt").read())

    # Wrong input stops the run
    def broken(name, change, *switch):
        rows = lines(A); change(rows); save(f"{T}/bad.csv", rows)
        q = run(f"{T}/bad.csv", f"{T}/bad", *(switch or [F]))
        check(f"stops: {name}", q.returncode != 0 and q.stderr.startswith("STOP") and not os.path.exists(f"{T}/bad/results.csv"))
    first = lambda rows: next(r for r in rows if r["complete"] == "1" and r["qb1"] == "3" and r["qc1"] == "1" and r["q3_none"] == "0")
    broken("an empty answer in a complete interview", lambda x: first(x).update(q5a_3=""))
    broken("a NACE section in no group", lambda x: first(x).update(nace="T"))
    broken("an id twice", lambda x: x[0].update(id=x[1]["id"]))
    broken("a missing column", lambda x: [r.pop("q6a_4") for r in x])
    broken("weights=counts without firm counts", lambda x: None, "weights=counts")
    broken("an unknown switch", lambda x: None, F, "dk=maybe")
    f = lines(f"{T}/firms.csv"); save(f"{T}/firms_short.csv", f[1:])
    q = run(A, f"{T}/bad", f"firms={T}/firms_short.csv")
    check("stops: a cell with interviews and no firm count", q.returncode != 0 and q.stderr.startswith("STOP"))

    # compare.py: says match when every value equals the printed one, and no match when the main output is off
    def comp(us_value):
        os.makedirs(f"{T}/c", exist_ok=True)
        with open(f"{T}/c/results.csv", "w", newline="") as h:
            w_ = csv.writer(h); w_.writerow(["table", "item", "group", "value"])
            w_.writerows([*k, us_value if k == ("Figure1", "any", "US") else v] for k, v in printed.items())
        return subprocess.run([sys.executable, f"{HERE}/../code/compare.py", f"{T}/c"], capture_output=True, text=True).stdout
    check("compare.py tells a match from a miss", "printed 90: match" in comp(90.3) and "NO MATCH" in comp(80) and "within 4 percent" in comp(88))
    q = subprocess.run([sys.executable, f"{HERE}/../code/compare.py", f"{T}/r0"], capture_output=True, text=True)
    check("compare.py runs on a result of run.py", q.returncode == 0 and "Main output" in q.stdout)

open(f"{HERE}/RESULT.txt", "w").write("Tests on made-up files, for execution only. No number from them is reported.\n" + "\n".join(out) + "\n")
print("\n".join(out))
