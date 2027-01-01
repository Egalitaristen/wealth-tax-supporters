"""How close do published household tables get to the true figures per adult? (scripts/per_adult.py)

On household records both can be had. Here the records are first boiled down to what Statistics Norway publishes (household tenths and top groups;
households by type in each quarter, with their median wealth), then run through per_adult.py, and the result is set beside the figures counted
straight from the records. The same is done for the way Canada's tables are converted, and Great Britain's (scripts/uk_tenths.py). Only totals
are printed.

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
import uk_tenths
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


ICELAND = {"individual": 1, "single parent": 1, "couple": 2, "couple with children": 2}


def emulate_iceland(rows):
    """The same, from what Statistics Iceland publishes: the mean of each tenth of families, the limits between them and of the richest 1%, and
    each type of family's number and total wealth. A family here is the head and any spouse, with children under 16."""
    found = []
    for w, v, m in rows:
        couple = any(r == "spouse" for r, _ in m)
        child = any(r == "child" and a < 16 for r, a in m)
        found.append((w, v, "couple with children" if couple and child else "couple" if couple else "single parent" if child else "individual"))
    found.sort(key=lambda r: r[1])
    weight, wealth = np.array([r[0] for r in found]), np.array([r[1] for r in found])
    size = np.array([ICELAND[r[2]] for r in found])
    order = np.argsort(wealth / size, kind="stable")
    truth = per_adult.summary((wealth / size)[order], (weight * size)[order])

    held, lowest = per_adult.between(wealth, weight, [i / 10 for i in range(11)])
    means = [h / (weight.sum() / 10) for h in held]
    top = per_adult.between(wealth, weight, [0.0, 0.99])[1][1]
    alpha = np.log(10) / np.log(top / lowest[9])
    richest = top * alpha / (alpha - 1)
    brackets = [(i / 10, (i + 1) / 10, means[i], lowest[i] if i else None, lowest[i + 1]) for i in range(9)]
    brackets += [(0.9, 0.99, (means[9] * 0.1 - richest * 0.01) / 0.09, lowest[9], top), (0.99, 1.0, richest, top, None)]
    points, weights = per_adult.households(brackets, weight.sum())
    order = np.argsort(points, kind="stable")
    points, weights = points[order], weights[order]
    stats = {t: (weight[[r[2] == t for r in found]].sum(), (weight * wealth)[[r[2] == t for r in found]].sum()) for t in ICELAND}
    names, placed = per_adult.place_by_total(points, weights, stats)
    return truth, per_adult.summary(*per_adult.adults(points, placed, names, ICELAND))


CANADA_AGES = (35, 45, 55, 65, 999)


def quantile(values, weights, q):
    order = np.argsort(values, kind="stable")
    held = np.cumsum(weights[order])
    return values[order][np.searchsorted(held, q * held[-1])]


def emulate_canada(rows, shift=0.05):
    """The same, from what Statistics Canada publishes: the mean and median of each household tenth, the richest tenth in full (the Parliamentary
    Budget Officer's file stands there for Canada), and the number, median and mean of single people and larger households by age of the head."""
    rows = [(w, v, max(1, sum(a >= ADULT for _, a in m)) if len(m) > 1 else 1, len(m) == 1, next((a for r, a in m if r == "head"), 50))
            for w, v, m in rows]
    weight, wealth, size = (np.array([r[i] for r in rows], dtype=float) for i in range(3))
    alone, age = np.array([r[3] for r in rows]), np.array([r[4] for r in rows])
    number = weight.sum()
    order = np.argsort(wealth / size, kind="stable")
    truth = per_adult.summary((wealth / size)[order], (weight * size)[order])

    order = np.argsort(wealth, kind="stable")
    values, counts = wealth[order], weight[order]
    end = np.cumsum(counts)
    inside = [np.clip(np.minimum(end, number * (k + 1) / 10) - np.maximum(end - counts, number * k / 10), 0, None) for k in range(10)]
    means = [(i * values).sum() / i.sum() for i in inside]
    medians = [quantile(values, i + 1e-12, 0.5) for i in inside]
    edges = [(a + b) / 2 for a, b in zip(medians, medians[1:])]
    brackets = [(k / 10, (k + 1) / 10, means[k], None if k == 0 else edges[k - 1], edges[k]) for k in range(9)]
    points, weights = per_adult.households(brackets, number)
    points, weights = np.concatenate([points, values[inside[9] > 0]]), np.concatenate([weights, inside[9][inside[9] > 0]])

    stats = {}
    for single in (True, False):
        for low, high in zip((0,) + CANADA_AGES, CANADA_AGES):
            mine = (alone == single) & (age >= low) & (age < high)
            if weight[mine].sum() > 0:
                stats[single, high] = (weight[mine].sum(), quantile(wealth[mine], weight[mine], 0.5),
                                       (weight[mine] * wealth[mine]).sum() / weight[mine].sum())
    larger = ((weight * size).sum() - weight[alone].sum()) / weight[~alone].sum()
    per_type = {t: 1 if t[0] else larger for t in stats}
    names, placed = per_adult.place_by_type(points, weights, stats, shift * (weight * wealth).sum() / number)
    modelled = per_adult.summary(*per_adult.adults(points, placed, names, per_type))
    return truth, per_adult.summary(values, counts), modelled, larger


def emulate_britain(rows, pension_age=66):
    """The same, from what Britain's statistics office publishes: the mean of each household tenth (no medians, no limits), households by type
    with their quarter points, and households and people by age in money bands of wealth. The bands are set where Britain's stand in 2020-22."""
    rows = sorted(rows, key=lambda r: r[1])
    weight = np.array([r[0] for r in rows], dtype=float)
    wealth = np.array([r[1] for r in rows], dtype=float)
    size = np.array([max(1, sum(a >= ADULT for _, a in r[2])) for r in rows], dtype=float)
    number = weight.sum()
    order = np.argsort(wealth / size, kind="stable")
    truth = per_adult.summary((wealth / size)[order], (weight * size)[order])

    def kind(members):
        partners = [a for r, a in members if r in ("head", "spouse")]
        children = [a for r, a in members if r == "child"]
        couple = sum(r == "spouse" for r, _ in members) == 1
        if any(r == "other" for r, _ in members) or sum(r == "spouse" for r, _ in members) > 1:
            return "other or two or more households"
        if children:
            grown = "dependent" if min(children) < 18 else "non-dependent"
            return f"{'couple' if couple else 'lone parent'}, {grown} children"
        old = sum(a >= pension_age for a in partners)
        if not couple:
            return f"single, {'over' if old else 'under'} pension age"
        return ("couple, both under pension age", "couple, one over pension age", "couple, both over pension age")[old]

    kinds = np.array([kind(r[2]) for r in rows])
    end = np.cumsum(weight)
    means, held = [], []
    for k in range(10):
        inside = np.clip(np.minimum(end, number * (k + 1) / 10) - np.maximum(end - weight, number * k / 10), 0, None)
        means.append((inside * wealth).sum() / inside.sum())
    types = {t: (weight[kinds == t].sum(), *(quantile(wealth[kinds == t], weight[kinds == t], q) for q in (0.25, 0.5, 0.75)))
             for t in uk_tenths.TYPES if (kinds == t).any()}
    limits = [quantile(wealth, weight, q) for q in (0.12, 0.28, 0.42, 0.52, 0.67, 0.87)]
    band = np.searchsorted(limits, wealth, side="right")
    people = [0.0] * 7
    for low, high, part in ((16, 25, 5 / 9), (25, 35, 1), (35, 45, 1), (45, 55, 1), (55, 65, 1), (65, 200, 1)):
        aged = weight * np.array([sum(low <= a < high for _, a in r[2]) for r in rows])
        for b in range(7):  # the office prints whole per cents
            people[b] += round(100 * aged[band == b].sum() / aged.sum()) / 100 * aged.sum() * part
    per_band = [people[b] / weight[band == b].sum() for b in range(7)]
    floor = quantile(wealth, weight, 0.9) / means[9]
    keep, uk_tenths.BANDS = uk_tenths.BANDS, tuple(limits)
    adults, households, extra = uk_tenths.model(means, means, floor, number, types, per_band)
    uk_tenths.BANDS = keep
    return truth, per_adult.summary(*adults), per_adult.summary(wealth, weight), per_adult.summary(*households), extra


def main():
    italian, mexican = sys.argv[1], sys.argv[2]
    for label, rows in (("Italy 2022", italy(italian)), ("Mexico 2023", mexico(mexican, 2023)), ("Mexico 2019", mexico(mexican, 2019))):
        truth, home, modelled, plain, extra = emulate(rows)
        print(f"\n{label}: share of all wealth, per cent ({extra:.2f} further adults in the open household types)")
        print(f"{'':34}" + "".join(f"{c:>13}" for c in COLUMNS))
        for name, result in (("counted per adult (truth)", truth), ("per_adult.py", modelled), ("per_adult.py without medians", plain),
                             ("households, not converted", home)):
            print(f"{name:34}" + "".join(f"{result[c][0]:13.2f}" for c in COLUMNS))
        rows = {"Italy 2022": lambda: italy(italian), "Mexico 2023": lambda: mexico(mexican, 2023), "Mexico 2019": lambda: mexico(mexican, 2019)}
        truth, home, modelled, larger = emulate_canada(rows[label]())
        print(f"as for Canada ({larger:.2f} adults in a household of two or more)")
        for name, result in (("counted per adult (truth)", truth), ("per_adult.py, by type and age", modelled)):
            print(f"{name:34}" + "".join(f"{result[c][0]:13.2f}" for c in COLUMNS))
        truth, modelled, home, rebuilt, extra = emulate_britain(rows[label]())
        print("as for Great Britain (further adults in open types, by band: " + " ".join(f"{e:.1f}" for e in extra) + ")")
        for name, result in (("counted per adult (truth)", truth), ("uk_tenths.py", modelled), ("households, counted", home),
                             ("households, from the tenth means", rebuilt)):
            print(f"{name:34}" + "".join(f"{result[c][0]:13.2f}" for c in COLUMNS))
        truth, modelled = emulate_iceland(rows[label]())
        print("as for Iceland (families of one or two adults, placed from each type's total)")
        for name, result in (("counted per adult (truth)", truth), ("per_adult.py, by type totals", modelled)):
            print(f"{name:34}" + "".join(f"{result[c][0]:13.2f}" for c in COLUMNS))


if __name__ == "__main__":
    main()
