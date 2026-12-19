# Israel: where the official record is and how to read it

## 1. Bills, motions and proposals
- **Knesset open data** (OData, JSON): `https://knesset.gov.il/Odata/ParliamentInfo.svc/`. Tables `KNS_Bill`, `KNS_Query` (parliamentary questions), `KNS_Agenda` (motions for the agenda). Search a title with `?$format=json&$filter=substringof('מס עושר',Name)`.
- **Search terms:** מס עושר, מס על העושר, מס הון, מס על ההון, מס נכסים, עשירים; Arabic ضريبة الثروة.
- Result on 16 December 2026: no bill, question or motion since the 18th Knesset names a wealth tax. `KNS_Query` 526127 (8th Knesset) is a question on a net capital tax. Bills on מס רכוש are the land property tax and compensation fund, not a net wealth tax.

## 2. Debates and votes
- **Plenary:** `KNS_PlenumSession` (filter `KnessetNum eq 25`), then `KNS_DocumentPlenumSession` (filter by `PlenumSessionID`) gives `FilePath` on `fs.knesset.gov.il`. Take "דברי הכנסת" (the official record), else "סטנוגרמה". Files named `.doc` are docx (a zip; read `word/document.xml`). Speaker labels are short paragraphs ending in a colon.
- **Committees:** protocols are on `fs.knesset.gov.il/<knesset>/Committees/`. List them with `KNS_CommitteeSession?$filter=CommitteeID eq <id>` (Finance Committee IDs: 653 18th, 846 19th, 922 20th, 2088 21st, 2111 22nd, 2139 23rd, 2216 24th, 4186 25th) and `KNS_DocumentCommitteeSession?$filter=GroupTypeID eq 23 and CommitteeSessionID ge <min> and CommitteeSessionID le <max>` (protocol files; GroupTypeID 28 in `KNS_DocumentPlenumSession` is the plenary record). Files are docx despite the `.doc` name; speaker turns are marked `<< דובר >> Name (Party):`. A listing's `odata.nextLink` drops `$format=json`: add it back.
- **Phrases that are not wealth tax:** מס על הון in a Finance Committee protocol is tax on capital income or capital gains; מס רכוש (2026) is the land tax the finance minister and ministry officials call "a kind of wealth tax": exclusion, not support.
- **Votes:** none on a wealth tax is known.

## 3. Members, parties, seats
- `https://main.knesset.gov.il/mk/apps/mklobby` lists the sitting members with their factions; it is drawn by script. `KNS_PersonToPosition` has memberships and dates.

## 4. Other official records
- Knesset Research and Information Center (`fs.knesset.gov.il/globaldocs/MMM/`); no wealth tax paper found.

## 5. Access notes
- The OData service answered 474 or 481 to every request after about 1,400 document lookups in one go (16 December 2026). On 19 December 2026 one request every 2 seconds ran for about 6 hours and about 2,100 documents without a refusal. Keep the pause, and stop at the first 474 or 481. A 404 on a single file is a missing file, not a block.
- The members' page is drawn by script. In a browser, wait 4 seconds, collect the page's text from "באות א'" on, save it, and pass it with `seats.py --local URL=FILE`. A minister who has left the Knesset under the "Norwegian law" is not on it (Naama Lazimi, since 13 December 2026).
- Calcalist, Davar and TheMarker refuse scripts.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-16 | R001 | Titles in KNS_Bill, KNS_Query, KNS_Agenda | No wealth tax item since 2009 | All plenary and committee records |
| 2026-12-19 | R002 | Finance Committee protocols: 21st 82, 22nd 54, 23rd 256, 24th 327, 25th 989; plenary record (דברי הכנסת): 23rd 138, 24th 155, 25th 418 sittings; titles in KNS_Bill, KNS_Query, KNS_Agenda again (עושר, מס הון, מס על ההון, מיליארדרים, האלפיון, עשירים) | 2 supporters, 2 rows (Lazimi 29 Jun 2021, Cassif 5 Sep 2021); 2026 land-tax passages logged as exclusion | 18th-20th Knesset Finance Committee; plenary 18th-22nd and 26th; all other committees |

## 7. Known gaps and next steps
- Plenary record 18th to 22nd and 26th Knesset; Finance Committee 18th to 20th and 26th; Labor and Welfare, Economic Affairs and special committees; the wealth-tax rows so far come from the 24th Knesset (2021), so Hadash and Labor MKs' bills and agenda motions of that term are next.
