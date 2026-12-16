# Bulgaria: where the official record is and how to read it

Written in run R006 (2026-12-16) by going through the National Assembly's bills and plenary transcripts from 2010. The site answers scripts and its `robots.txt` disallows nothing. Crawl at about one request a second.

Key facts: **no bill whose title names a net wealth tax**, and **one speech calling for a wealth tax** (G. Anastasov, 15 November 2012). Most talk of a `данък богатство` is opponents reminding GERB of a promise it turned into a tax on expensive property. The left's running demand is progressive income tax, which is out of definition.

## 1. Bills, motions and proposals

- **Terms:** `данък богатство`, `данък върху богатството`, `облагане на богатството`, `данък върху свръхбогатите`, `милионерите`. Look-alikes: `прогресивно облагане` (income), `имуществен данък` / `местни данъци` (property), `данък лукс`, `подземни богатства` (a mining levy), `свръхпечалба`.
- **Every bill by month:** `https://www.parliament.bg/api/v1/archive-list/bg/L_Acts/1/0`, then `archive-period/bg/L_Acts/<year>/<month>/1/0` (id, title, date). Human page: `/bg/bills/ID/<id>`; data: `/api/v1/bill/<id>` (answered 200 in a browser and 500 to scripts).
- **Search form:** `/bg/bills` posts to `/api/v1/fn-bills`. It returns the current Assembly only; choosing an earlier one did not work on the site or by script. Do not rely on it.
- **Sponsors:** listed on each bill page.

## 2. Debates and votes

- **Plenary transcripts, verbatim:** `archive-list/bg/Pl_StenV/0/0`, then `archive-period/bg/Pl_StenV/<year>/<month>/0/0`, then `/api/v1/pl-sten/<id>` (`Pl_Sten_body`, HTML line breaks). Human page: `https://www.parliament.bg/bg/plenaryst/ns/<assembly>/ID/<id>` (it takes about 20 seconds to draw). Speaker labels: `ГЕОРГИ АНАСТАСОВ (КБ):`, later turns without the group.
- **Roll calls:** sitting pages link spreadsheet and PDF files with votes by member and by group. No wealth tax vote was found to check.
- **Committees:** `com-steno` endpoints exist; not read.

## 3. Members, parties, seats

- Current members: `/api/v1/coll-list-ns/bg`. Assemblies: `/api/v1/fn-assembly/bg` (id 7 is the 41st, 62 the 52nd). Member record: `/api/v1/mp-profile/bg/<id>` (constituency, group); it also holds contact details, which are not to be copied.

## 4. Other official records

European Parliament roll calls hold the named votes by Bulgarian members (harvested: R001, R002, R004).

## 5. Access notes

- No browser needed for transcripts or bill titles. `checkquotes` cannot read the transcript web page without a headless browser; the quote can be checked against `/api/v1/pl-sten/<id>`.
- capital.bg answers 403 to scripts and its archive is subscribers-only.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-16 | R006 | Keyword scan of 2,032 of 2,051 plenary transcripts, 2010 to December 2026, matched passages read; titles of 4,664 bills | 1 new person, 1 evidence row; no wealth tax bill | 19 sittings the API returned HTTP 500 for; committee transcripts; bill texts and memoranda; written questions; before 2010 |

Sittings not served: 2013-08-16; 2014-04-10, 05-23, 06-12, 06-20, 06-25, 06-26, 07-17, 07-18, 07-23, 07-30, 07-31, 08-01; 2015-03-18, 04-30, 05-15, 09-09; 2016-01-15; 2018-03-30.

## 7. Known gaps and next steps

1. Retry the 19 sittings.
2. Budget and Finance Committee transcripts.
3. Explanatory memoranda of left-party income tax and budget bills.
