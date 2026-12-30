"""How close do published household tables get to the true figures per adult? (scripts/per_adult.py)

On household records both can be had. Here the records are first boiled down to what Statistics Norway publishes (household tenths and top groups;
households by type in each quarter, with their median wealth), then run through per_adult.py, and the result is set beside the figures counted
straight from the records. Only totals are printed.

Records, not in this repository: Italy, Banca d'Italia SHIW 2022 ("ind22_ascii.zip"); Mexico, INEGI ENFIH 2019 and 2023 (the folder holding the
2023 and 2019 folders that scripts/enfih_tenths.py reads).

Run: python scripts/test_per_adult.py <ind22_ascii.zip> <ENFIH folder>
"""
import csv
import io
import sys
import zipfile
from pathlib import Path

import per_adult
from per_adult import np

ADULT = 20
AGES = ((30, "under 30"), (45, "30-44"), (67, "45-66"), (999, "67 and over"))
BASE = {**{f"alone, {a}": 1 for _, a in AGES}, **{f"couple, {a}": 2 for _, a in AGES},
        "couple, child 0-5": 2, "couple, child 6-17": 2, "couple, child 18+": 2,
        "single parent, child 0-5": 1, "single parent, child 6-17": 1, "single parent, child 18+": 1, "other": 2}
OPEN = ("couple, child 18+", "single parent, child 18+", "other")
COLUMNS = ("tenth 1", "tenth 2", "bottom half", "tenth 10", "top 1%")


def household_type(members):
    """members: (relation to the head: "head", "spouse", "child" or "other"; age)."""
    age = lambda oldest: next(name for limit, name in AGES if oldest < limit)
    spouses = [a for r, a in members if r == "spouse"]
    children = [a for r, a in members if r == "child"]
    others = [a for r, a in members if r == "other"]
    head = [a for r, a in members if r == "head"]
    if others or len(spouses) > 1 or not head:
        return "other"
    if not children:
        return f"{'couple' if spouses else 'alone'}, {age(max(head + spouses))}"
    youngest = min(children)
    return f"{'couple' if spouses else 'single parent'}, child {'0-5' if youngest < 6 else '6-17' if youngest < 18 else '18+'}"


def italy(path):
    z = zipfile.ZipFile(path)
    read = lambda name: csv.DictReader(io.StringIO(z.read("CSV/" + name).decode("latin-1")))
    weights = {r["NQUEST"]: float(r["pesofit"]) for r in read("q22a.csv")}
    members = {}
    for r in read("carcom22.csv"):
        relation = {"1": "head", "2": "spouse", "3": "child"}.get(r["PARENT"], "other")
        members.setdefault(r["NQUEST"], []).append((relation, int(r["ETA"])))
    for r in read("ricfam22.csv"):
        key = r["NQUEST"]
        yield weights[key], float(r["W"] or 0), members[key]


def mexico(folder, year):
    def read(name):
        path = Path(folder) / str(year) / f"{name}.csv"
        with open(path, "rb") as f:
            marked = f.read(3) == b"\xef\xbb\xbf"
        return csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig" if marked else "latin-1", errors="replace")))

    key = lambda r: tuple(r[n].strip().lstrip("0") for n in ("UPM", "FOLIO", "VIV_SEL", "HOGAR") if n in r)  # 2023 has UPM, 2019 FOLIO
    members = {}
    for r in read("TSDEM"):
        relation = {"1": "head", "2": "spouse", "3": "child"}.get(r["PAREN"].strip(), "other")
        members.setdefault(key(r), []).append((relation, int(float(r["EDAD"] or 0))))
    for r in read("TCONCENTRADORA"):
        yield float(r["FAC_HOG"]), float(r["RIQ_NET"] or 0), members[key(r)]


def emulate(rows):
    """The truth per adult, the household figures, and the figures per adult as per_adult.py gets them from the published kind of tables."""
    rows = sorted(((w, v, max(1, sum(a >= ADULT for _, a in m)), household_type(m)) for w, v, m in rows), key=lambda r: r[1])
    weight = np.array([r[0] for r in rows])
    wealth = np.array([r[1] for r in rows])
    size = np.array([r[2] for r in rows], dtype=float)
    kinds = np.array([r[3] for r in rows])
    number = weight.sum()

    order = np.argsort(wealth / size, kind="stable")
    truth = per_adult.summary((wealth / size)[order], (weight * size)[order])
    home = per_adult.summary(wealth, weight)

    edges = [i / 10 for i in range(10)] + [0.95, 0.99, 0.999, 1.0]
    held, lowest = per_adult.between(wealth, weight, edges)
    brackets = [(a, b, held[i] / (number * (b - a)), None if i == 0 else lowest[i], None if b == 1.0 else lowest[i + 1])
                for i, (a, b) in enumerate(zip(edges, edges[1:]))]

    end = np.cumsum(weight)
    start = end - weight
    cells = {t: [] for t in BASE}
    for q in range(4):
        inside = np.clip(np.minimum(end, number * (q + 1) / 4) - np.maximum(start, number * q / 4), 0, None)
        for t in BASE:
            mine = inside * (kinds == t)
            count = mine.sum()
            median = wealth[np.searchsorted(np.cumsum(mine), count / 2)] if count else None
            cells[t].append((count, median))

    counts = {t: sum(c for c, _ in cells[t]) for t in BASE}
    per_type, extra = per_adult.adults_by_type(BASE, OPEN, counts, (weight * size).sum())
    points, weights = per_adult.households(brackets, number)
    names, placed = per_adult.place(points, weights, cells)
    modelled = per_adult.summary(*per_adult.adults(points, placed, names, per_type))
    # the same without the medians: types are then spread evenly inside each quarter
    names, even = per_adult.place(points, weights, {t: [(c, None) for c, _ in cells[t]] for t in cells})
    plain = per_adult.summary(*per_adult.adults(points, even, names, per_type))
    return truth, home, modelled, plain, extra


def main():
    italian, mexican = sys.argv[1], sys.argv[2]
    for label, rows in (("Italy 2022", italy(italian)), ("Mexico 2023", mexico(mexican, 2023)), ("Mexico 2019", mexico(mexican, 2019))):
        truth, home, modelled, plain, extra = emulate(rows)
        print(f"\n{label}: share of all wealth, per cent ({extra:.2f} further adults in the open household types)")
        print(f"{'':34}" + "".join(f"{c:>13}" for c in COLUMNS))
        for name, result in (("counted per adult (truth)", truth), ("per_adult.py", modelled), ("per_adult.py without medians", plain),
                             ("households, not converted", home)):
            print(f"{name:34}" + "".join(f"{result[c][0]:13.2f}" for c in COLUMNS))


if __name__ == "__main__":
    main()
