# Belgium: where the official record is and how to read it

Written 2026-12-05 (run R017, issue #373). Only what is marked as tested was tested. The 56th legislature's plenary was searched by script; committees and earlier legislatures are unread.

## 1. Bills, motions and proposals

- Chamber documents: `https://www.lachambre.be/FLWB/PDF/<legislature>/<dossier>/<legislature>K<dossier><number, 3 digits>.pdf` (also on `www.dekamer.be`). Bills are bilingual, Dutch and French in two columns; `pdftotext -enc UTF-8 -layout` reads them. Signatures are printed after the explanatory note.
- Dossiers: 54K0770, 55K0036, 55K0397, 56K0323, 56K0901, 56K1298. The harvest also lists 56K1838 (PS re-filing), not read here and without a resource page.
- **Budget amendments carry the tax too.** The PTB tables a revenue-budget amendment (Voies et Moyens / Middelenbegroting) that books the millionaire tax's yield: amendment 10 in DOC 56 0853/008 (2025). Search every revenue budget.
- Search terms: `miljonairstaks`, `miljonairsbelasting`, `vermogensbelasting`, `vermogenstaks`, `taxe des millionnaires`, `impôt sur la fortune`, `impôt sur les grands patrimoines`, `taxe sur le patrimoine`, `Zucman`. In speeches `vermogenstaks` can mean the securities-account tax.

## 2. Debates and votes

- Plenary reports (CRIV): `/doc/PCRI/pdf/<legislature>/ip<3 digits>.pdf`; an `x` suffix is a second version of the same sitting. Committee reports: `/doc/CCRI/pdf/<legislature>/ic<number>.pdf`. The number does not show the date.
- Speaker labels: `19.02 Paul Magnette (PS):`. The name labels are also the best source for a member's party.
- Urgency requests and bills taken into consideration are decided by sitting and standing ("bij zitten en opstaan"): no names.
- **Recorded votes have names.** The result reads `(Stemming/vote 7) Ja 29 Nee 104 Onthoudingen 8`; the annex at the end of the report lists `Vote nominatif - Naamstemming: 7`, then Yes, No and Abstentions as `Surname Given`.
- One result is often applied to the next amendment ("Mag de uitslag van de vorige stemming ook gelden?").

## 3. Members, parties, seats

- `skill/scripts/seats.py` has a Belgian Chamber adapter that needs the member list read in a browser (`--local`). Not run in R017.

## 4. Other official records

Not searched in R017: Court of Audit, Federal Planning Bureau, regional parliaments, councils.

## 5. Access notes (2026-12-05)

- **The Chamber blocks scripts.** `curl` on `www.lachambre.be` dossier pages, and header requests to both hosts, got "Request Rejected" (246 bytes) with HTTP status 200. Check the content, not the status, and stop at the first one.
- **Internet Archive** (used with the maintainer's permission):
  - List: `https://web.archive.org/cdx/search/cdx?url=lachambre.be/doc/PCRI/pdf/56/&matchType=prefix&filter=statuscode:200&collapse=urlkey&fl=timestamp,original` (repeat for `dekamer.be`; some documents exist on one host only).
  - File: `https://web.archive.org/web/<timestamp>id_/<original>`. Wait a few seconds between requests. It is sometimes offline.
  - 135 of 156 listed files for legislature 56 were downloaded.
  - No copy of DOC 56 1279/008 was found.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-05 | R017 | Signatures of the six bills; DOC 56 0853/008 (amendments 10 to 15); 135 plenary files of legislature 56 searched by keyword, wealth-tax passages read; vote lists of 19 June 2025 | 29 vote rows, 7 speech rows, 9 new people | 21 listed plenary files; sittings after the last archived one; all committee reports; legislatures 54 and 55; DOC 56 1279/008 |

## 7. Next steps

1. DOC 56 1279/008: if amendment 15 (Merckx) is a wealth tax, add the names from its vote on 19 March 2026 (24 yes, 101 no, 10 abstentions; report 102).
2. Committee reports: 54th legislature (27 January 2015, 13 January and 23 February 2016) and 56th (2024-2026).
3. Revenue budgets of legislatures 54 and 55 for similar amendments.
4. Read DOC 56 1838/001 and give it a resource page.
5. Chamber seat refresh for the people added in R017.
