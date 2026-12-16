# Israel: where the official record is and how to read it

## 1. Bills, motions and proposals
- **Knesset open data** (OData, JSON): `https://knesset.gov.il/Odata/ParliamentInfo.svc/`. Tables `KNS_Bill`, `KNS_Query` (parliamentary questions), `KNS_Agenda` (motions for the agenda). Search a title with `?$format=json&$filter=substringof('מס עושר',Name)`.
- **Search terms:** מס עושר, מס על העושר, מס הון, מס על ההון, מס נכסים, עשירים; Arabic ضريبة الثروة.
- Result on 16 December 2026: no bill, question or motion since the 18th Knesset names a wealth tax. `KNS_Query` 526127 (8th Knesset) is a question on a net capital tax. Bills on מס רכוש are the land property tax and compensation fund, not a net wealth tax.

## 2. Debates and votes
- **Plenary:** `KNS_PlenumSession` (filter `KnessetNum eq 25`), then `KNS_DocumentPlenumSession` (filter by `PlenumSessionID`) gives `FilePath` on `fs.knesset.gov.il`. Take "דברי הכנסת" (the official record), else "סטנוגרמה". Files named `.doc` are docx (a zip; read `word/document.xml`). Speaker labels are short paragraphs ending in a colon.
- **Committees:** protocols are on `fs.knesset.gov.il/<knesset>/Committees/`.
- **Votes:** none on a wealth tax is known.

## 3. Members, parties, seats
- `https://main.knesset.gov.il/mk/apps/mklobby` lists the sitting members with their factions; it is drawn by script. `KNS_PersonToPosition` has memberships and dates.

## 4. Other official records
- Knesset Research and Information Center (`fs.knesset.gov.il/globaldocs/MMM/`); no wealth tax paper found.

## 5. Access notes
- The OData service answered 474 or 481 to every request after about 1,400 document lookups in one go, and stayed that way for the rest of the session. Page through `KNS_DocumentPlenumSession` in a few large requests, slowly, and stop at the first refusal.
- Calcalist, Davar and TheMarker refuse scripts.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-16 | R001 | Titles in KNS_Bill, KNS_Query, KNS_Agenda | No wealth tax item since 2009 | All plenary and committee records |

## 7. Known gaps and next steps
- Plenary record, 18th to 26th Knesset (about 1,400 sittings); Finance Committee protocols of 2020-21 and 2023-24.
