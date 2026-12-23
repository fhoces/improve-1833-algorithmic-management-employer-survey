"""Compare a result with every number the paper prints.

  python3 code/compare.py <output folder of run.py>

Counts must be equal. Percentages must round to the printed digits (Table A A.3: two decimals; the others: whole numbers).
"""
import os, sys
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
p = pd.read_csv(f"{here}/../inputs/printed_values.csv", keep_default_na=False)
r = pd.read_csv(f"{sys.argv[1]}/results.csv", keep_default_na=False)
r["value"] = pd.to_numeric(r.value, errors="coerce")
m = p.merge(r, on=["table", "item", "group"], how="left", suffixes=("_printed", "_result"))
assert len(m) == len(p)
half = m.table.map(lambda t: 0.005 if t == "TableA3" else 0.5)
half[(m.table == "TableA1") & (m["item"] == "weighted percent")] = 0.005
half[(m.table == "TableA2") | (m["item"] == "interviews")] = 0
m["agrees"] = (m.value_result - m.value_printed).abs() <= half + 1e-9
m.to_csv(f"{sys.argv[1]}/comparison.csv", index=False)
for t, g in m.groupby("table"):
    print(f"{t}: {int(g.agrees.sum())} of {len(g)} agree")
u = m[(m.table == "Figure1") & (m.group == "US")].iloc[0]
v = u.value_result
print(f"Main output, share of U.S. firms with at least one tool: {v:.2f}, printed 90:",
      "match" if u.agrees else "within 4 percent, not to the printed digits" if abs(v / 90 - 1) <= .04 else "NO MATCH")
