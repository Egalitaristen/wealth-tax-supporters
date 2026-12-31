"""Switzerland's source figures, gathered into inequality/switzerland/figures.csv.

Two sources. The Federal Tax Administration's wealth tax statistic, one spreadsheet a year from 2003: taxpayers and their net wealth in eleven
classes. And the Lucerne statistics office's tables of taxpayers by net wealth and marital status, one web page a year from 2005, which say how
many in each class are a married couple. Rows from other sources already in figures.csv are kept as they are.

Run: python -I -X utf8 scripts/dossier_switzerland.py <folder>
The folder holds the spreadsheets as <year>.<xls|xlsx|xlsm>; a year that is missing is downloaded into it. Needs openpyxl and xlrd.
"""
import csv
import html.parser
import site
import sys
import urllib.request
from pathlib import Path

sys.path.append(site.getusersitepackages())
import openpyxl  # noqa: E402
import xlrd  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "inequality" / "switzerland" / "figures.csv"
AGENT = {"User-Agent": "household-wealth-fetch/1.0"}
FIELDS = ["table", "year", "breakdown", "group", "item", "measure", "value"]

ESTV = "https://www.estv.admin.ch/dam/de/sd-web/"
FILES = {
    2023: "pyAWh2WdA8Pj/statistik-vermoegen-np-2023.xlsx", 2022: "nVRTVvGkR77Z/statistik-vermoegen-np-2022.xlsx",
    2021: "7iNdaQJEh7WA/statistik-vermoegen-np-2021-de.xlsx", 2020: "DXH-Wy7LNBSy/statistik-vermoegen-np-2020-de.xlsx",
    2019: "0gIHJdco8bIG/statistik-vermoegen-np-2019-de.xlsx", 2018: "UymBDbp5Npx0/statistik-vermoegen-np-2018-de.xlsx",
    2017: "RayMz2waAzTe/statistik-vermoegen-np-2017-de.xlsx", 2016: "AIwtHZqUR1tl/statistik-vermoegen-np-2016-de.xlsx",
    2015: "ntqjqoArif2u/statistik-vermoegen-np-2015-de.xlsm", 2014: "XFai68q4kEdf/statistik-vermoegen-np-2014-de.xlsm",
    2013: "MRc38oet0AL4/statistik-vermoegen-np-2013-de.xlsx", 2012: "lhrrBohyrHqB/statistik-vermoegen-np-2012-de.xlsx",
    2011: "1Wj-hqqxW-JC/statistik-vermoegen-np-2011-de.xls", 2010: "VL2iqZJMgH9D/statistik-vermoegen-np-2010-de.xls",
    2009: "GiVhCMbqWdJ7/statistik-vermoegen-np-2009-de.xls", 2008: "DNm7W2ddTNZP/statistik-vermoegen-np-2008-de.xls",
    2007: "TOlX-5PAK2eP/statistik-vermoegen-np-2007-de.xls", 2006: "R3oI5-pDmPNP/statistik-vermoegen-np-2006-de.xls",
    2005: "OCa-yKlNKI5r/statistik-vermoegen-np-2005-de.xls", 2004: "PTNYBO6f8lps/statistik-vermoegen-np-2004-de.xls",
    2003: "xPv5NBUty3DY/statistik-vermoegen-np-2003-de.xls",
}
# the lower bound of each class in francs; "0" is everyone at zero, which includes everyone below it
CLASSES = ("0", "0-50000", "50000-100000", "100000-200000", "200000-500000", "500000-1000000", "1000000-2000000", "2000000-3000000",
           "3000000-5000000", "5000000-10000000", "10000000-")
LUCERNE = "https://lustat.ch/files_ftp/daten/kt/0003/w185_015t_kt0003_ss_d_{}.html"
LUCERNE_CLASSES = ("0", "0-10000", "10000-20000", "20000-50000", "50000-100000", "100000-200000", "200000-500000", "500000-1000000",
                   "1000000-2000000", "2000000-5000000", "5000000-")


def national_sheet(path):
    """The rows of the sheet for the whole of Switzerland."""
    if path.suffix == ".xls":
        book = xlrd.open_workbook(str(path))
        sheet = book.sheet_by_name("CH")
        return [sheet.row_values(i) for i in range(sheet.nrows)]
    book = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    return [list(r) for r in book["CH"].iter_rows(values_only=True)]


def classes_of(path, year):
    """{item: ([taxpayers by class], [net wealth in francs by class])}, checked against the sheet's own totals."""
    rows, started = [], False
    for row in national_sheet(path):
        text = " ".join(str(c) for c in row if isinstance(c, str))
        numbers = [c for c in row if isinstance(c, (int, float))]
        if "Classes de fortune" in text:
            started = True
        elif started and len(numbers) >= 2:
            rows.append((text.replace(" ", "").lower(), numbers))
            if "total" in text.replace(" ", "").lower():
                break
    if len(rows) != 12:
        raise SystemExit(f"{year}: found {len(rows) - 1} classes, not 11")
    out = {}
    if year >= 2020:  # all taxpayers, residents and others side by side; money in francs
        for item, count, money in (("all taxpayers", -12, -6), ("resident taxpayers", -10, -4)):
            out[item] = ([r[1][count] for r in rows], [r[1][money] for r in rows])
    else:  # money in millions; the first class has no money column of its own to read
        counts = [max(rows[0][1])] + [r[1][-4] for r in rows[1:]]
        out["all taxpayers"] = (counts, [0] + [r[1][-2] * 1e6 for r in rows[1:]])
    for item, (counts, money) in out.items():
        for what, values in (("taxpayers", counts), ("net wealth", money)):
            if abs(sum(values[:11]) - values[11]) > max(20, values[11] * 1e-6):
                raise SystemExit(f"{year}, {item}: the classes of {what} add to {sum(values[:11]):,.0f}, not {values[11]:,.0f}")
        out[item] = (counts[:11], money[:11])
    return out


class Table(html.parser.HTMLParser):
    """Every table row as the texts of its cells, empty ones left out."""

    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            text = " ".join("".join(self.cell).split())
            if text:
                self.row.append(text)
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def lucerne(year):
    """[(unmarried, married) taxpayers] in each of Lucerne's eleven classes."""
    with urllib.request.urlopen(urllib.request.Request(LUCERNE.format(year), headers=AGENT), timeout=60) as response:
        page = Table()
        page.feed(response.read().decode("windows-1252", errors="replace"))
    start = next(i for i, r in enumerate(page.rows) if r[:1] == ["Absolut"])
    end = next(i for i, r in enumerate(page.rows) if r and r[0].startswith("Promille"))
    number = lambda text: int("".join(c for c in text if c.isdigit()) or 0)  # a dash is none
    body = [[number(c) for c in r[1:]] for r in page.rows[start + 1:end] if len(r) >= 10]
    total, classes = body[0], body[1:]
    if len(classes) != 11 or any(sum(c[i] for c in classes) != total[i] for i in (0, 5, 6)) or total[5] + total[6] != total[0]:
        raise SystemExit(f"Lucerne {year}: the table does not add up")
    return [(c[5], c[6]) for c in classes]


def main(folder):
    folder = Path(folder)
    rows = []
    for year, address in sorted(FILES.items()):
        path = folder / f"{year}.{address.rsplit('.', 1)[1]}"
        if not path.exists():
            with urllib.request.urlopen(urllib.request.Request(ESTV + address, headers=AGENT), timeout=120) as response:
                path.write_bytes(response.read())
        for item, (counts, money) in classes_of(path, year).items():
            for name, count, held in zip(CLASSES, counts, money):
                rows.append(["ESTV-VS", year, "net wealth class", name, item, "taxpayers", round(count)])
                rows.append(["ESTV-VS", year, "net wealth class", name, item, "net wealth, CHF", round(held)])
    for year in range(2005, 2024):
        for name, (unmarried, married) in zip(LUCERNE_CLASSES, lucerne(year)):
            rows.append(["LU-TAX", year, "net wealth class", name, "unmarried", "taxpayers", unmarried])
            rows.append(["LU-TAX", year, "net wealth class", name, "married", "taxpayers", married])
    with open(OUT, encoding="utf-8", newline="") as f:
        old = list(csv.reader(f))
    kept = [r for r in old[1:] if old[0] == FIELDS and r[0] not in ("ESTV-VS", "LU-TAX")]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(rows + kept)
    print(f"{len(rows)} rows from the two sources, {len(kept)} others kept")


if __name__ == "__main__":
    main(sys.argv[1])
