"""Made-up answers and made-up firm counts, for execution only. Nothing here resembles the survey's answers."""
import csv, random

COUNTRIES = ["FR", "DE", "IT", "JP", "ES", "US"]
SECTIONS = {1: "ABC", 2: "DEF", 3: "GHIR", 4: "JKLMNS", 5: "OPQ"}
QB1 = {1: [2], 2: [3], 3: [4, 5]}
ITEMS = [f"q4a_{i}" for i in range(1, 5)] + [f"q5a_{i}" for i in range(1, 8)] + [f"q6a_{i}" for i in range(1, 5)]
HEAD = "# MADE UP, FOR EXECUTION ONLY\n"


def make(folder, seed=1):
    """Every cell has 4 to 9 interviews, a planted number of which are adopters. Returns {(country, sector, size): (firms, interviews, adopters)}."""
    R = random.Random(seed)
    rows, firms, truth, k = [], [], {}, 0
    for c in COUNTRIES:
        for s in SECTIONS:
            for z in QB1:
                n = R.randint(4, 9); x = R.randint(0, n); N = R.randint(50, 5000)
                truth[c, s, z] = (N, n, x); firms.append([c, s, z, N])
                for i in range(n):
                    k += 1
                    ans = [R.choice([2, 2, 2, 998]) for _ in ITEMS]
                    if i < x:
                        for j in R.sample(range(15), R.randint(1, 15)):
                            ans[j] = 1
                    rows.append([k, c, 1, R.choice(SECTIONS[s]), R.choice(QB1[z]), 1, 0, *ans, round(R.uniform(.2, 3), 3)])
    # rows that the screening must remove, all adopters
    for complete, qb1, qc1, none in [(0, 3, 1, 0), (1, 1, 1, 0), (1, 998, 1, 0), (1, 999, 1, 0), (1, 3, 2, 0), (1, 3, 998, 0), (1, 3, 1, 1)]:
        k += 1
        rows.append([k, "US", complete, "C", qb1, qc1, none, *[1] * 15, 1])
    R.shuffle(rows)
    for name, head, body in [("answers", ["id", "country", "complete", "nace", "qb1", "qc1", "q3_none", *ITEMS, "weight"], rows),
                             ("firms", ["country", "sector", "size", "firms"], firms)]:
        with open(f"{folder}/{name}.csv", "w", newline="") as h:
            h.write(HEAD); w = csv.writer(h); w.writerow(head); w.writerows(body)
    return truth
