"""  python3 code/run.py <answers.csv> <output folder> [switch=value ...]

switches (first value = default)
  weights=counts | margins | supplied     counts needs firms=<file of firm counts>
  dk=nonadopter | exclude
  fig2_base=adopters | all
"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prepare import prepare, stop, COUNTRIES
from weights import make
from tables import tables

ALLOWED = {"weights": ["counts", "margins", "supplied"], "dk": ["nonadopter", "exclude"], "fig2_base": ["adopters", "all"], "firms": None}


def main(argv):
    if len(argv) < 2:
        stop(__doc__)
    s = {k: v[0] if v else None for k, v in ALLOWED.items()}
    for x in argv[2:]:
        k, _, v = x.partition("=")
        if k not in ALLOWED or (ALLOWED[k] and v not in ALLOWED[k]):
            stop(f"unknown switch: {x}")
        s[k] = v
    # lines that start with # are remarks; NACE section "N" and country codes stay text
    read = lambda f: pd.read_csv(f, comment="#", keep_default_na=False, na_values=[""])
    a, steps = prepare(read(argv[0]), s["dk"])
    printed = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "inputs", "printed_values.csv"), keep_default_na=False)
    a["w"], notes = make(a, s["weights"], read(s["firms"]) if s["firms"] else None, printed)
    absent = [c for c in COUNTRIES if c not in set(a.country)]
    if absent:
        notes.append(f"no interview in {', '.join(absent)}: the averages over countries leave them out")
    os.makedirs(argv[1], exist_ok=True)
    pd.DataFrame(tables(a, s["fig2_base"]), columns=["table", "item", "group", "value"]).to_csv(f"{argv[1]}/results.csv", index=False)
    with open(f"{argv[1]}/run.txt", "w") as h:
        h.write("\n".join([f"{k}={v}" for k, v in s.items()] + [f"{n}\t{k}" for k, n in steps] + notes) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
