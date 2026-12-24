"""Net wealth by fifth for the countries in the ECB household survey, from the ECB's statistical tables (PDF), into inequality/fifths.csv.

Also writes inequality/tenth_limits.csv: what the poorest tenth can average, from the fifth's mean and the 10th and 20th percentiles.
The second tenth's mean lies between those two cut-off points, so the poorest tenth's is twice the fifth's mean less something in that
range, and never above the 10th percentile. These are limits on the published figures; sampling error is not in them.

Needs pymupdf. A path to the saved PDF may be given instead of fetching it. Run it when the ECB publishes a new wave, after checking the file name and table pages below. The survey's groups are the four
lower fifths and the two top tenths, ranked within each country; nothing finer is published, so nothing finer is shown.
"""
import csv
import sys
import urllib.request
from pathlib import Path

import pymupdf

WAVE = 2023
URL = "https://www.ecb.europa.eu/home/pdf/research/hfcn/HFCS_Statistical_Tables_Wave_2023_October_2026.pdf"
OUT = Path(__file__).resolve().parent.parent / "inequality" / "fifths.csv"
LIMITS = OUT.with_name("tenth_limits.csv")
GROUPS = [("Bottom 20%", 0.2), ("20-40%", 0.2), ("40-60%", 0.2), ("60-80%", 0.2), ("80-90%", 0.1), ("90-100%", 0.1)]
MEANS_PAGE, NEGATIVE_PAGE, PERCENTILE_PAGE = 8, 38, 59  # tables A4 (net wealth means), F3 (households below zero) and J3 (percentiles)


def table(page):
    """The page as {row label: {country: value}}; a value printed as "< 0.1" is kept as 0.05."""
    lines = {}
    for w in page.get_text("words"):
        lines.setdefault(round(w[1] / 2), []).append(w)
    rows = [sorted(v) for _, v in sorted(lines.items())]
    header = next(r for r in rows if any(w[4] == "DE" for w in r) and any(w[4] == "BE" for w in r))
    columns = {w[4]: (w[0] + w[2]) / 2 for w in header}
    first = min(columns.values())
    out, pending = [], ""
    for r in rows:
        label = " ".join(w[4] for w in r if w[2] < first - 22)
        cells = {}
        for w in r:
            code, x = min(columns.items(), key=lambda c: abs((w[0] + w[2]) / 2 - c[1]))
            if w[2] >= first - 25 and abs((w[0] + w[2]) / 2 - x) < 14 and not w[4].startswith("("):
                cells[code] = cells.get(code, "") + w[4]
        for code, text in list(cells.items()):
            try:
                cells[code] = 0.05 if text.startswith("<") else float(text)
            except ValueError:
                del cells[code]  # column headings
        if len(cells) >= 18:
            out.append((label or pending, cells))
        pending = label or pending
    return out


def main():
    if len(sys.argv) > 1:
        document = pymupdf.open(sys.argv[1])
    else:
        request = urllib.request.Request(URL, headers={"User-Agent": "household-wealth-fetch/1.0"})
        with urllib.request.urlopen(request, timeout=120) as r:
            document = pymupdf.open(stream=r.read(), filetype="pdf")
    means, negative = table(document[MEANS_PAGE - 1]), table(document[NEGATIVE_PAGE - 1])
    total = next(v for k, v in means if k.endswith("All"))
    below = next(v for k, v in negative if k.endswith("All"))
    # the net wealth block starts at its labelled first row; the same group names appear earlier for income
    start = next(i for i, (k, _) in enumerate(means) if k.startswith("Net wealth") and k.endswith("Bottom 20%"))
    block = means[start:start + len(GROUPS)]
    assert [k.split()[-1] for k, _ in block] == [name.split()[-1] for name, _ in GROUPS], [k for k, _ in block]
    rows = []
    for code in total:
        if code == "area":
            continue
        values = [cells[code] for _, cells in block]
        check = sum(v * size for v, (_, size) in zip(values, GROUPS))
        assert abs(check - total[code]) < max(2.0, 0.02 * total[code]), (code, check, total[code])
        for (name, size), v in zip(GROUPS, values):
            rows.append(dict(country=code, year=WAVE, group=name, mean=round(v * 1000), share_pct=round(100 * v * size / total[code], 2),
                             below_zero_pct=below[code]))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows, {len(rows) // len(GROUPS)} countries, written to {OUT}")
    percentiles = {label: cells for label, cells in table(document[PERCENTILE_PAGE - 1]) if label in ("p10", "p20")}
    limits = []
    for r in rows:
        if r["group"] != "Bottom 20%":
            continue
        p10, p20 = (round(percentiles[p][r["country"]] * 1000) for p in ("p10", "p20"))
        lowest, highest = 2 * r["mean"] - p20, min(2 * r["mean"] - p10, p10)
        assert p10 < p20 and lowest <= highest, (r["country"], p10, p20, r["mean"])
        limits.append(dict(country=r["country"], year=WAVE, p10=p10, p20=p20, lowest=lowest, highest=highest))
    with open(LIMITS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(limits[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(limits)
    print(f"limits for {len(limits)} countries written to {LIMITS}")


if __name__ == "__main__":
    main()
