# Taiwan: where the official record is and how to read it

Seed pass notes (R001, 20 December 2026). Nothing here is a source for a claim in the register; the register's own sources are.

## 1. Bills, motions and proposals

- Legislative Yuan bills and motions: `https://lis.ly.gov.tw` (Legislative Information System) and `https://www.ly.gov.tw`. Not searched in R001; no bill for a wealth tax was found in press coverage.
- Ministry of Finance: `https://www.mof.gov.tw`. The September 2026 review of the "rich person's tax" was reported by the press; the report itself was not found.
- Search terms: 財富稅, 富人稅, 巨富稅, 淨財富, 資產稅 (the last two also mean property taxes).

## 2. Debates and votes

- Committee questioning and hearings are published in the Legislative Yuan Gazette (立法院公報) and on the Legislative Yuan's video site (https://ivod.ly.gov.tw). Not read in R001; the two sessions that matter (Finance Committee, 15 June and 30 July 2026) were read through newspaper reports.

## 3. Members, parties, seats

- `https://data.ly.gov.tw/odw/openDatasetJson.action?id=16&selectTerm=11&page=1` (JSON, all members of the term; adapter `tw` in `skill/scripts/seats.py`). Public page: `https://www.ly.gov.tw/Pages/List.aspx?nodeid=109`.

## 4. Other official records

- Directorate-General of Budget, Accounting and Statistics for the wealth distribution figures.

## 5. Access notes

- `data.ly.gov.tw` needs curl (legacy TLS renegotiation); `tgos.tw` and `chinatimes.com` answer 403 to scripts.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-20 | R001 | Press reports of the Finance Committee sessions of 15 June and 30 July 2026 | 2 rows (Lai Shyh-bao) | Gazette minutes of both sessions; any bill text; Ministry of Finance review |

## 7. Known gaps and next steps

- Read the Gazette for the two sessions, then search the 11th term's bills for 富人稅 and 財富稅.
