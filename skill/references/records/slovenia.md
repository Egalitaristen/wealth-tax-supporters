# Slovenia: where the official record is and how to read it

Written in run R009 (2026-12-15) by downloading and searching every transcript of the National Assembly (Državni zbor, dz-rs.si) from the 6th term (December 2011) to December 2026, plus the open-data lists of bills, votes and questions. Every URL and method below was tested on that date; failures are stated.

Key fact for Slovenia: **in Slovenian debate "davek na premoženje" and "obdavčitev premoženja" almost always mean the real-estate tax** (the 2013–2014 tax on real estate, the Levica bill of 2022 on empty and large dwellings, the Finance Ministry's December 2024 starting points). *Premoženje* means "assets", so a wealth tax can use the same words; read the sentence. Only four deputies were found who call for taxing wealth beyond real estate or "wealth of great value".

## 1. Bills, motions and proposals

- **Register of bills, tested and works:** the open-data page `https://www.dz-rs.si/wps/portal/Home/ostalo/OpenData` lists XML files on `https://fotogalerija.dz-rs.si/datoteke/opendata/` (a plain `curl` with a browser User-Agent works; the host's root answers 403, the files do not): `PZ.XML` (bills in procedure), `PZ6.XML` to `PZ10.XML` (bills by term, 6th = from December 2011, 10th = from 10 April 2026), `PA*.XML` (acts), `SZ.XML` (adopted laws). Per bill: `KARTICA_EPA` (the procedure number, for example `2616-VIII`), `KARTICA_NAZIV` (title), `KARTICA_PREDLAGATELJ` (the government, or the group with its first signer), `KARTICA_FAZA_POSTOPKA`. Only the first signer is named; the signature list is in the bill's front page.
- **Bill pages:** `https://www.dz-rs.si/wps/portal/Home/zakonodaja/izbranZakonAkt?uid=<UNID>&db=pre_zak&mandat=<VIII>` returned a generic page to `curl` and to the in-app browser (the portal loads documents by script). Use the open-data UNIDs and a person with a browser.
- **Search terms (Slovene):** `davek na premoženje`, `davek na bogastvo`, `davek na neto premoženje`, `davek na veliko premoženje`, `obdavčitev premoženja`, `obdavčitev premoženja velike vrednosti`, `premoženjski davek`, `davek na najbogatejše`, `milijonarski davek`, `davek za bogate` (usually an income tax), `obdavčitev najbogatejših` (the 50% income band). Out: `davek na nepremičnine` (real estate), `davek na bilančno vsoto bank` (a bank levy), `solidarnostna obdavčitev nepremičnega premoženja nad milijon evrov` (2012, real estate).
- **Government proposals:** the Ministry of Finance published *Predlog izhodišč za obdavčitev premoženja in ukrepe za prestrukturiranje in razbremenitev dela* on 23 December 2024 (PDF on gov.si, reads with `pdftotext`; section "Izhodišča za obdavčitev premoženja" says the ministry studied taxing all wealth and proposes a tax on second and further homes only). The Government dropped the plan on 22 September 2025 (Golob in the plenary record of that day).

## 2. Debates and votes

- **Transcripts, tested and works:** each session's record has a URL `https://www.dz-rs.si/wps/portal/Home/seje/evidenca?mandat=<VII|IX|..>&type=<sz|mag>&uid=<UID>` that returns the full text as HTML to `curl` (a 0.2–0.5 MB page per sitting day). `type=sz` is the edited record (*zapis seje*); `type=mag` is the automatic transcript ("v pregledu", not edited, may contain recognition errors). Some sittings of the 9th and 10th terms have only the automatic transcript. The list of all UIDs is in the open-data files `SDZ6.XML` to `SDZ9.XML` and `SDZ.XML` (field `KARTICA_URL_MAGNETOGRAM`, with date `KARTICA_DATUM`): 1,110 records for the 6th to 10th terms. R009 downloaded all of them with 3 threads in about an hour.
- **Speaker labels:** `LUKA MESEC (PS Levica):`, `PREDSEDNICA MAG. URŠKA KLAKOČAR ZUPANČIČ:`, `MINISTER ... (minister za finance):`; the group abbreviations are `PS Levica`, `PS ZL` (Združena levica, 2014–2017), `PS SD`, `PS Svoboda`, `PS SDS`, `PS NSi`.
- **Site search:** `https://www.dz-rs.si/wps/portal/Home/seje/sejeDZ/poDatumu` has a text search over session documents (choose the term, "Zapisi seje", a phrase, "Išči dokumente") that lists the sessions that contain the phrase. It works in the in-app browser but not reliably for scripted repeat searches (the form reset between runs); the open-data download is the better route.
- **Roll calls:** `GDZ6.XML` to `GDZ9.XML` and `GDZ.XML` hold every vote with the named list of members (`<VALUE>PRIIMEK IME|club|vote</VALUE>`; `Z` is a vote for), the item (`TOCKA`) and the bill (`NASLOV_AKTA`, `EPA`). Votes are numbered by date and time, not by a running number. Committee votes are in `GDT*.XML`.
- **Written questions and initiatives:** `VPP6.XML` to `VPP8.XML` (the 9th-term file answers 404); the titles are short.
- **Block and package votes:** tax packages are voted article by article and as a whole in the third reading; the open data lists each vote with its item name.
- **Votes by group only:** none; per-member votes are standard.

## 3. Members, parties, seats

- `https://www.dz-rs.si/wps/portal/Home/pos/pp/` lists the sitting deputies of the 10th term with their group (HTML, works for `curl`). `SIF.XML` in the open data holds the person register with biographies.
- Deputy groups are named in the speaker labels; the register uses `Levica`, `Social Democrats`, `Freedom Movement`.

## 4. Other official records

- **Committee records** (`SDT*.XML` lists them; texts not downloaded in R009), **Ministry of Finance** consultations on `gov.si`, **Fiscal Council** and **UMAR** reports (UMAR's finding that the richest 10% hold 47% of wealth is cited by Levica deputies, 2017), **Constitutional Court** rulings on the real-estate tax (2014): not searched.
- **Municipal councils** (212) and the **National Council** (Državni svet): not searched.

## 5. Access notes

- `www.dz-rs.si` portal pages are scripted; the evidence pages and `fotogalerija.dz-rs.si/datoteke/opendata/*.XML` are plain files. No bot check was met. `https://fotogalerija.dz-rs.si/` itself returns 403.
- `dlib.si` (the National Library's copy of the "Sejni zapisi" series) returned an HTML page instead of a PDF to `curl`; not used.
- Slovenian text needs UTF-8; the open-data XML is UTF-8.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-15 | R009 | 1,110 plenary records of terms 6–10 searched for wealth-tax words (316 hits in 151 records; non-opposition speakers' hits read in context); open-data lists of bills (PZ), votes (GDZ), sessions (SDZ) and questions (VPP); the Finance Ministry's starting points of 23 Dec 2024 (first part) | 3 new actors and 4 grade B rows: Miha Kordiš (2022), Luka Mesec (2017), Matej Tašner Vatovec (2017), Soniboj Knežak (2024); 4 exclusions; no bill on a net wealth tax, no named vote | Opponents' speeches; committee records; bill texts (portal pages unreadable to scripts); the edited record of the 19 Dec 2025 sitting (Mesec); the 9th-term question file; municipalities |

Never write "no roll call" or "no statements" for Slovenia without this table.

## 7. Known gaps and next steps

1. Read the committee records (the Finance Committee and the others listed in `SDT.XML`) for budget and tax packages 2012–2026.
2. Read the text of the Levica bill on empty and large dwellings (EPA 2616-VIII) and the signatures, to confirm it is a real-estate tax.
3. Re-read the unreviewed 9th- and 10th-term transcripts when the edited records appear (Mesec, 19 Dec 2025).
4. Re-run the transcript search each quarter: download only the new UIDs listed in `SDZ.XML`.
