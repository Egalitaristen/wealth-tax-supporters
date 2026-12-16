# Czechia: where the official record is and how to read it

Written in run R013 (2026-12-15) by reading the Chamber of Deputies record (Poslanecká sněmovna, psp.cz) from the 2010 term to the 40th meeting of the 2025 term. Every URL and method below was tested on that date; failures are stated.

Key fact for Czechia: **almost nothing in the record names a wealth tax.** Czech speakers say *majetkové daně* ("property taxes") and mean the real-estate tax, the real-estate acquisition tax and inheritance duty; *milionářská daň* is the 2011–2020 solidarity surcharge on high incomes (an income tax); *majetkové přiznání* is an asset declaration with an income-type penalty. None is a wealth tax. Two supporters were found by reading 39,987 speech pages: Vojtěch Filip (KSČM, 2011, an EU-wide wealth tax on assets over EUR 1 million) and Irena Ferčíková Konečná (Pirates, 2026, "zdanit superbohatství").

## 1. Bills, motions and proposals

- **Register of bills (sněmovní tisky):** `https://www.psp.cz/sqw/historie.sqw?o=<term>&t=<number>` shows one bill with its readings and votes (term numbers: 6 = 2010, 7 = 2013, 8 = 2017, 9 = 2021, 10 = 2025). The bill text is a PDF at `https://www.psp.cz/sqw/text/orig2.sqw?idd=<id>&pdf=1` (the id is in the link on `https://www.psp.cz/sqw/text/tiskt.sqw?O=<term>&CT=<number>&CT1=0`; `pdftotext -layout` works, the characters need cp1250 handling).
- **Bulk list, tested:** `https://www.psp.cz/eknih/cdrom/opendata/tisky.zip` (`tisky.unl`: `|`-separated, windows-1250; field 3 is the bill number, 9 the submitter, 11 the date, 15 the full title). Every bill since 1993. A search of titles since 2010 for tax and wealth words found no bill on a net wealth tax. What exists: the real-estate acquisition tax abolition bills (Fiala, Okamura, Babiš, Rais, 2015–2020), real-estate tax bills (Jurečka, Rakušan 2019–2020), and the asset-declaration bills (tisk 79 by ČSSD in 2010, rejected on 16 Mar 2011; a bill by Věci veřejné in 2012 with a 100% additional tax on unproven assets). Those are not wealth taxes (documents.csv).
- **Search terms (Czech):** `daň z majetku`, `majetková daň`, `daň z bohatství`, `daň z čistého jmění`, `progresivní zdanění majetku`, `zdanění superbohatství`, `zdanit superbohaté`, `milionářská daň` (read the context: it means the income surcharge), `miliardáři`, `zdanění nejbohatších`, `Zucman`. Inflected forms matter: `daň` ends in a soft consonant, so a pattern `dan\w*` misses the nominative `daň` (R013 first missed it).
- **Sponsors:** the front page of the bill PDF lists the submitting members; the bill page names the representative (*zástupce navrhovatele*).
- **Government proposals and consultations:** the Ministry of Finance (`mfcr.cz`) and the legislative portal `odok.cz` (not searched in R013).

## 2. Debates and votes

- **Stenographic records (stenozáznamy), tested and works:** `https://www.psp.cz/eknih/<term>ps/stenprot/index.htm` lists the meetings (*schůze*); `.../<NNN>schuz/index.htm` lists the days (`N-1.html`, `N-2.html`); each day page links to the speech pages `s<NNN><nnn>.htm`, each holding a block of speeches. HTML, windows-1250. A speech starts with `<p><b><a href="/sqw/detail.sqw?id=<member id>">Poslanec Jméno Příjmení</a></b>:`; the member id is the same as in `detail.sqw?id=` and in the open data. The page title gives the meeting, the part and the date (`PČR, PS 2025-..., 5. schůze, část 112 (14. 1. 2026)`). Speeches continue across pages, so a page can begin with no speaker label; read the page before. The text appears within days of the sitting.
- **Full-text search:** the site's search needs a browser; for a complete read, fetch the pages. R013 fetched all 39,987 speech pages of the five terms (about 1 GB) with 5 threads and a short delay, in about three hours, and searched them locally. The server then refused connections for about 20 minutes; do not repeat the crawl at that rate.
- **Roll calls, tested:** `https://www.psp.cz/eknih/cdrom/opendata/hl-<year>ps.zip` for 2010, 2013, 2017, 2021, 2025 (also 2006 and earlier). `hl<year>s.unl` holds one row per vote (`id_hlasovani|organ|schůze|číslo|bod|datum|čas|pro|proti|zdržel|nehlasoval|přihlášeno|kvórum|druh|výsledek|dlouhý název|krátký název`); `hl<year>h1.unl` and `h2.unl` hold `id_hlasovani|id_poslance|result letter` (A was the yes letter in the rows read; the other letters were not decoded in R013). `poslanci.zip` maps `id_poslance` through `poslanec.unl` to `osoby.unl` (names) and `organy.unl`/`zarazeni.unl` (clubs and dates). The titles of the votes are short bill names, so a vote on a wealth-tax amendment inside a tax bill is not recognisable from the title: find the amendment in the speeches first, then take its vote from the open data. Each meeting page links to its votes (`/sqw/hl.sqw?s=<meeting>&o=<term>`, seen in the page, not fetched in R013).
- **Vote numbering:** votes are numbered within a meeting (`hlasování č. 48` is the 48th vote of that meeting); the open data has a global `id_hlasovani`.
- **Block and package votes:** tax packages are decided by amendment (*pozměňovací návrh*, listed by letter and number in the committee report) and then the whole bill in the third reading; only the amendment votes are article-specific.
- **Votes by club only:** none; every vote is per member.

## 3. Members, parties, seats

- `https://www.psp.cz/eknih/cdrom/opendata/poslanci.zip` (member, person, organ and membership tables) and the member pages `https://www.psp.cz/sqw/detail.sqw?id=<id>` (the page header gives the term, list and club; "poslanec od" with no end date means sitting). The current Chamber: ANO 80, ODS 27, STAN 22, Piráti 18, KDU-ČSL 16, SPD 15, Motoristé sobě 13, TOP 09 9 (200).
- `python skill/scripts/seats.py` has an adapter for `cz`.

## 4. Other official records

- **Senate** (`senat.cz`), **Constitutional Court**, **Supreme Audit Office** and **Czech Statistical Office** were not searched.
- **Regions and municipalities:** 14 *kraje* and 6,258 *obce*; their minutes are on each council's site, many as scanned PDFs. Not searched.

## 5. Access notes

- psp.cz needs only a normal User-Agent for scripts; no bot check. Pages are windows-1250 (`decode('cp1250')`); PDFs from `orig2.sqw` are cp1250 text. A search on the site itself (`/sqw/hp.sqw`) returned an empty shell to scripts.
- **Rate:** after about 40,000 requests in three hours the server timed out for about 20 minutes (`curl` exit 28 and 35, HTTP 408). It answered again later; `wtdb.py checkquotes` could not reach one page right after the crawl and found both quotes when run again.
- The browser is not needed.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-15 | R013 | All speech pages of the 2010, 2013, 2017, 2021 and 2025 terms (39,987 pages, to the 40th meeting of the 2025 term), searched in Czech for wealth, property-tax and millionaire terms; the sněmovní tisky list since 1993; the vote titles of the five terms; bill 79 (2010) | 2 actors and 2 rows: Vojtěch Filip (A, 6 Dec 2011), Irena Ferčíková Konečná (B, 14 Jan 2026); 3 exclusions (Dolejš, Kováčik, Sobotka); no wealth-tax bill or named vote | Speeches that argue for the tax without any of the search words; term 1998–2010; per-member votes on amendments inside tax bills; Senate; regions; the 2026 meetings after the crawl |

Never write "no roll call" or "no statements" for Czechia without this table.

## 7. Known gaps and next steps

1. Re-run the speech search each quarter (new meetings), fetching only the new pages.
2. Read the budget and tax-package debates of 2025–2026 line by line for the Pirates, Zelení and SOCDEM (extra-parliamentary) arguments; the Pirates' wealth-tax statements of 2024 are in `evidence.csv` from interviews.
3. Open the committee reports of the budget committee for amendments by Pirate and STAN members that tax wealth.
4. Senate records and the 14 regional councils.
