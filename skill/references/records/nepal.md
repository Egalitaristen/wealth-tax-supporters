# Nepal: where the official record is and how to read it

Seed pass notes (R001, 16 December 2026). Nothing here is a source for a claim in the register; the register's own sources are.

## 1. Bills, motions and proposals

- **Finance Acts.** A tax is levied only in years the annual Finance Act sets it. The Wealth Tax Act, 2047 says so in section 4. Acts: Nepal Law Commission, `lawcommission.gov.np` (home page answers scripts; searching it was not tried).
- **Budget speeches and commission reports.** Ministry of Finance: `https://mof.gov.np/category/report-of-the-commission/` (a mixed list; no second page) and `https://mof.gov.np/content/<id>/...`. Attachments are PDFs on `giwmscdnone.gov.np`.
- **Search terms.** सम्पत्ति कर, वेल्थ ट्याक्स, धनाढ्य, आर्थिक विधेयक. Some government PDFs extract सम्पत्ति as सम्पचि or सम्पर्त: search for those forms too.
- **Not wealth taxes.** Property tax (एकीकृत सम्पत्ति कर), house and land tax, malpot, registration fee, the 2026 equity fee (समता शुल्क).

## 2. Debates and votes

- House of Representatives: `https://hr.parliament.gov.np`; National Assembly: `https://na.parliament.gov.np`. Both answer scripts (Python, not curl).
- **National Assembly verbatims:** `https://na.parliament.gov.np/en/verbatims?page=N` (23 pages, 446 PDFs, one per meeting from the 7th to the 21st session). Titles and PDFs are in the table rows. The PDFs use a legacy Nepali font: PyMuPDF extracts readable Devanagari with systematic errors (`ि` and `त` replaced by `ध`, `ल्` and other letters: सम्पत्ति appears as सम्पचत्त, सम्पल्त्त, सम्पजत्त), so search several spellings or OCR with Tesseract (`nep`). `pdftotext` returns blanks.
- **House of Representatives:** `/np/verbatims` and `/en/verbatims` show an empty table; `/en/bills?type=reg|state&ref=BILL` lists bills (3 pages; page 4 answers HTTP 500, which is where to stop); `/en/search` returns no list.

## 3. Members, parties, seats

- `https://hr.parliament.gov.np/api/v1/members` (JSON, all terms; adapter `np` in `skill/scripts/seats.py`). `/np/members` is the public page.

## 4. Other official records

- Inland Revenue Department: `https://ird.gov.np`. Auditor General reports: not read.

## 5. Access notes

- Python reads the ministry and parliament sites; `curl` fails on `hr.parliament.gov.np` from this network.
- The Oxfam repository (`oxfamilibrary.openrepository.com`) refuses scripts; the PDF opens in an ordinary browser.
- `nepalihimal.com` answers 403. Wikimedia answers scripts with 429.
- UML's manifesto PDF uses a legacy font and extracts as garbled text.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-19 | R002 | National Assembly verbatim PDFs (446, sessions 7 to 21, 2021-2026); House of Representatives verbatims page, bills lists | 0 rows; 1 speech checked and rejected (Urmila Aryal, May 2026: cites wealth shares, no tax proposed) | House of Representatives debates (no published record found); OCR of the National Assembly files |
| 2026-12-16 | R001 | Wealth Tax Act 2047 (opening sections, private transcription); High-Level Economic Reform Commission report 2025 (keyword search); Budget speech 2026/27, English (keyword search); House member list (API) | No official proposal or vote found; 0 rows from the official record | Gazette and Finance Acts; verbatim records; 2015 and 2024 tax review reports |

## 7. Known gaps and next steps

- OCR the National Assembly verbatims; find where House debates are published; then the two tax review reports and the Finance Acts of the 1990s to date the end of the tax.
