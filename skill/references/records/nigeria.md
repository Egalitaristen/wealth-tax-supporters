# Nigeria: where the official record is and how to read it

Written in run R004 (2026-12-06) from the National Assembly's own site (`nass.gov.ng`). Country guide for maps and seats: `skill/references/countries/nigeria.md`. Nothing here is a source for a claim in the register; the register's own sources are. Every URL below was tested on 2026-12-06 with an ordinary browser user agent and plain `curl`/`urllib` unless it says otherwise.

## 1. Bills, motions and proposals

**Bills tracker (works from a script).** The page `https://nass.gov.ng/documents/bills` is a server-side DataTable that reads `GET https://nass.gov.ng/documents/bill_track/?draw=1&start=0&length=20000` (JSON `{recordsTotal, data:[[title, chamber, date, ...,  id]]}`; the last column is the id of the bill page `https://nass.gov.ng/documents/bill/<id>`). One request returned all 2,660 bills. The `search[value]` parameter was not tested; filter the titles locally. Dates are blank for 2,232 of the 2,660 rows (older bills carry no first-reading date); the dated ones are mostly 2019 (409) and a handful for 2016 and 2020-2025, so **the tracker is not a complete list of bills after 2019**.

**Result.** Titles containing wealth, inheritance, estate, billionaire, capital gains, levy or rich: none about a tax on wealth. Tax bills in the list are income tax, VAT, education tax, petroleum profits tax, tax holidays, tax funds, casino and hotel taxes, a communication tax and a Federal Capital Territory property tax (2006 and 2010). "Estate" hits are the Estate Surveyors and Valuers bills. **No bill for a wealth tax, inheritance tax or net-worth levy is in the tracker.** The bill text is behind the bill page; no bill page was opened for a tax bill.

**Government proposals.** The 2024-2025 tax reform bills (Nigeria Tax Bill and companions) were not read; they change income, capital-gains and VAT rules and are not wealth taxes by the project's definition. The Presidential Fiscal Policy and Tax Reform Committee reports were not read.

**Search terms** (English is the language of the record): wealth tax, tax on wealth, inheritance tax, estate duty, death duty, capital gains tax, wealth levy, billionaire, tax the rich, progressive taxation. Hausa, Yoruba and Igbo are not used in the record. Beware "estate" (real estate, Estate Surveyors) and "billionaire" (used for corruption cases and as a joke at hearings).

## 2. Debates and votes

**Hansard (works from a script, partly scanned).** `https://nass.gov.ng/documents/hansard` reads `GET https://nass.gov.ng/documents/hansard_track/?draw=1&start=0&length=2000` (JSON: title, date, chamber, parliament, session, type, id). 823 documents: Senate and House of Representatives, mostly 2009-2016. By year since 2010: 2010: 161, 2011: 47, 2012: 41, 2013: 46, 2014: 27, 2015: 141, 2016: 112, 2017: 2, 2018: 2, and none after 2018. The PDF is `https://nass.gov.ng/documents/download/<id>` (HTTP 200, `application/pdf`, 0.3-1.7 MB). `pdftotext -layout` reads most of them; the pages are in two columns, so a phrase can break across columns: search for short stems. **100 of the 579 files from 2010 onwards have no text layer (scans): 2010: 9, 2011: 1, 2014: 19, 2015: 72, 2016: 5, 2017: 1.** They need OCR or the browser.
**Votes and Proceedings, Order Papers.** `https://nass.gov.ng/documents/votes_and_proceedings` and `/documents/order_papers` are listed in the menu and load, but their list endpoint is not `<name>_track/` (302 to the page); the real endpoint was not found. **Not read.**
**Roll calls.** No per-member vote list was seen in the texts read; whether electronic voting lists exist and where they are published was not established.
**Committee hearings.** `https://nass.gov.ng/open-data` states "This feature is currently under development"; the home page lists current committee meetings with agenda PDFs. Public hearings on tax bills were not searched.

## 3. Members, parties, seats

- `GET https://nass.gov.ng/mps/get_legislators/?chamber=1&draw=1&start=0&length=200` (Senate) and `chamber=2` (House of Representatives) return `[name, state, constituency, party, id]` for the sitting members: the Senate answered with 74 records and the House with 246 on 2026-12-06 (the full chambers are 109 and 360 seats; the list looks incomplete: check before using it for a seat chart). Pages: `/mps/senators`, `/mps/members`.
- Earlier assemblies' member lists were not found.

## 4. Other official records

- Federal Inland Revenue Service, Federal Ministry of Finance, Budget Office, Presidential tax reform committee, Nigeria Governors' Forum: not read.
- Placbillstrack (`https://placbillstrack.org/` redirects to `https://p.placbillstrack.org/`, a JavaScript app, 200) is a civil-society mirror of bills; not read.
- State Houses of Assembly: not read (a state cannot levy a net wealth tax; the 1999 Constitution, see the country guide).

## 5. Access notes

- `nass.gov.ng` answers scripts; no captcha. The data are DataTables server-side endpoints (find them by searching a page's source for `ajax:`).
- Hansard PDFs from 2014-2015 are often scans.
- Old Hansards are named inconsistently ("SENATE HANSARD FOR WEDNESDAY 30TH JUNE, 2010").

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-06 | R004 | Bills tracker (2,660 titles); 473 Hansard PDFs with text layer, 2010-2018 (both chambers), searched for wealth tax, tax on wealth, inheritance tax, estate duty, death duty, capital gains, wealth levy, tax the rich, billionaire | No bill and no speech about a wealth tax; "capital gains" appears only in lists of taxes and a double-taxation agreement; "billionaire" only in jokes and corruption remarks. No new actor or evidence | 100 scanned Hansards; all Hansards after 2018 (none published); Votes and Proceedings; Order Papers; committee hearings; bill texts |

## 7. Known gaps and next steps

1. Find where the Hansards from 2019 to 2026 are published: the list stops in 2018.
2. OCR the 100 scanned Hansards, prioritising 2015 (72 files).
3. Find the `votes_and_proceedings` and `order_papers` list endpoints, then search the order papers' bills lists for tax bills.
4. Read the 2024-2025 tax reform bills' committee hearings (Senate Committee on Finance, House Committee on Finance).
