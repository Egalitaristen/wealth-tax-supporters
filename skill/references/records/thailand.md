# Thailand: where the official record is and how to read it

Written in run R018 (2026-12-10, official record of the Draft Wealth Tax Act, issue #394). Country material for the story and seats: `data/thailand/area_profile.md`. This file answers one question: **where is everything the House of Representatives (สภาผู้แทนราษฎร) and the government have put on record about wealth taxation, and how do I get all of it?** Nothing here is a source for a claim in the register; the register's own sources are.

Thailand has one wealth-tax bill on record:

| Filed | Bill | Proposers | What happened |
|---|---|---|---|
| 24 Aug 2023, 26th House | ร่างพระราชบัญญัติภาษีความมั่งคั่ง พ.ศ. .... (Draft Wealth Tax Act), House register **21/2566**, LIS `DOC_ID=403`, Section 77 survey **305** | 80 Move Forward MPs, first signer Sirikanya Tansakun (ศิริกัญญา ตันสกุล) | Speaker ruled it a money bill (7 Sep 2023); sent to the PM for certification (14 Sep 2023); Section 77 hearing 2 Oct to 3 Nov 2023; **PM did not certify** (letter นร 0404/1489, 6 Feb 2025, under Paetongtarn Shinawatra). Status: *ไม่เข้าสู่กระบวนการพิจารณา* (did not enter consideration). Never debated or voted |

The bill: annual tax on Thai individuals with net wealth (assets less debts) of at least 300 million baht on 1 January (s. 9), rate set by Royal Decree and at most 0.5% (s. 18), collected by the Revenue Department, with a wealth register (ch. 2) and penalties of up to seven years (ss. 40, 42). 44 sections. No bill with *มั่งคั่ง* in its title was filed in the 25th or 27th House (LIS searched by title, 10 Dec 2026), and no motion (ญัตติ) or question (กระทู้) has *ภาษีความมั่งคั่ง* in its title.

## 1. Bills, motions and proposals

- **Legislative Information System (LIS)**, `https://lis.parliament.go.th/index/`: the House's bill register, back to the 1930s. **The one place with the full proposer list.** Scripts get it without a browser (plain HTTP 200, no challenge):
  - Search by title, all terms, bills only (S_SYSTEM=3; 8 = motions, 9 = questions, 11 = committee business). The title must be UTF-8 percent-encoded; TIS-620 bytes are rejected by the site's firewall ("Request Rejected"):
    `https://lis.parliament.go.th/index/search_advance_detail.php?S_SYSTEM=3&S_SAPA_NO=&PERIODSS=&S_TITLE=<utf8-urlencoded>&S_PROPOS_NAME=&S_HPARL=&S_CATEGORY=&S_MINISTRY=&S_YEAR=&S_PROPOSTYPE=&S_PRIME=&S_PARTY=&S_QUETYPE=&bt_submit=&SEARCH_DATA=Y&`
    Leave `S_SAPA_NO` empty for all Houses, or set it (26 = 2023-2025, 27 = from 2026). The POST form on the front page (`search_result.php`) only searches the current House and found nothing for this bill.
  - Bill entry: `https://lis.parliament.go.th/index/search_detail.php?SYSTEM_ID=3&DOC_ID=<id>&FLAG=VIEW`. It holds: register numbers and dates; *หลักการและเหตุผล*; **รายชื่อผู้เสนอ** (numbered proposer list, "ลำดับ ชื่อ - สกุล ตำแหน่ง", each line `<no> <title+name> <party>`, e.g. `11 เรืออากาศโทธนเดช เพ็งสุข ก้าวไกล`); the Speaker's ruling (*ประธานสภาวินิจฉัย*: money bill or not); the certification trail (letter numbers and dates); status. Names are printed with their title (นาย, นาง, นางสาว, military ranks) and occasionally with typos (no. 68 is printed `เเสงดี` with a doubled เ).
  - Attachments: `https://lis.parliament.go.th/attach/mod03/mod03_<timestamp>.pdf` (bill text, Secretariat letters, the PM's office letters). Most letters are scans: OCR with `tesseract -l tha+eng --psm 6` at 300 dpi (PyMuPDF to render). The bill text has a text layer in one copy (`mod03_20231130082628.pdf`).
- **Section 77 hearing portal**, `https://www.parliament.go.th/section77/`: every bill proposed by MPs or citizens gets an online public hearing under s. 77 of the Constitution. Open to scripts.
  - Hearing page: `survey_detail.php?id=<n>` (status line, counter, hearing questions, links to the draft `manage/files/file_<ts>_1_<n>.pdf` and the hearing report `..._2_<n>.pdf`).
  - The hearing report (*รายงานผลการรับฟังความคิดเห็นและการวิเคราะห์ผลกระทบ*) has a text layer (some tone marks extract as `\x00`); it names only the first proposer ("…กับคณะ") and quotes agencies (here only the Revenue Department), never MPs.
  - `survey_search.php` (POST `search=`) ignores the term and returns the whole list (570 bills on 10 Dec 2026); filter it yourself. Individual public comments (`survey_commend.php`) are anonymous.
- **Search terms (Thai)**: `ภาษีความมั่งคั่ง` (wealth tax), `ความมั่งคั่งสุทธิ` / `มูลค่าสุทธิ` (net wealth), `ภาษีคนรวย` (tax on the rich, press usage), `ภาษีขาออก` (exit tax), `ร่างพระราชบัญญัติเกี่ยวด้วยการเงิน` (money bill), `นายกรัฐมนตรีไม่รับรอง` / `ไม่ให้คำรับรอง` (PM did not certify). English: "Draft Wealth Tax Act", "wealth tax bill Thailand". Look-alikes to exclude: `ภาษีที่ดินรวมแปลง` (aggregated land tax, survey 310, a single-asset tax), `ภาษีที่ดินและสิ่งปลูกสร้าง` (land and buildings tax), `ภาษีการรับมรดก` (inheritance tax), `ภาษีลาภลอย` (windfall tax). Search titles with the shorter `มั่งคั่ง`: the LIS matches substrings, and titles can contain stray spaces ("ภาษีความ มั่งคั่ง").
- **Sponsors**: a private member's bill needs 20 endorsing MPs; the LIS proposer list gives all signers (80 here). A **money bill** (s. 134 of the 2017 Constitution: taxes, budget, loans) proposed by MPs also needs the **Prime Minister's certification** (คำรับรอง, s. 133; House Rules 2562 r. 115, cited in the Secretariat's letters). The Speaker decides whether it is a money bill; the proposer has 7 days to object; then the Secretariat sends it to the PM's Secretary-General. Without certification the bill never reaches the agenda. The PM's letter names the agencies consulted (here Finance, Interior, Budget Bureau, Council of State) but gives no reasons and does not attach their opinions.
- **Government proposals**: none. The Fiscal Policy Office's feasibility talk (2025, see exclusions X0009 and lead D0002) is press reporting, not an official document.

## 2. Debates and votes

- **No debate or vote on the wealth tax bill exists**: it was never placed on the agenda. Do not look for a first-reading roll call.
- **Plenary minutes** (บันทึกการประชุม, รายงานการประชุม) and per-member vote records (บันทึกการออกเสียงลงคะแนน): the warehouse `https://msbis.parliament.go.th/ewtadmin/ewt/parliament_report/main_warehouse.php` (windows-874 pages; advanced search `main_warehouse_advanced_search.php`). **Its keyword search does not search the text**: `ภาษีความมั่งคั่ง` returns "ไม่ตรงกับเอกสารใดเลย" (no match). Read minutes by date (filter by House, year, session, sitting). The search URL is GET with TIS-620 percent-encoding (`as_q=%C0%D2%C9%D5...`); it took ~10 seconds to answer in Chrome.
- Where a wealth-tax speech is likely: the annual budget bill debates, the debates on each new government's policy statement, and questions by Sirikanya Tansakun on tax reform (press reports one in December 2024, answered by a deputy finance minister). Not checked in R018: how speakers are labelled in the minutes.
- **Roll calls**: the House votes electronically and publishes per-member records in the warehouse (บันทึกการออกเสียงลงคะแนน). No vote has been held on any wealth-tax text. No party-group votes arise.

## 3. Members, parties, seats

- The LIS proposer list gives name and party at filing; no member ID. Wikidata has items for all 80 proposers (Thai labels match exactly, one per name; resolved by SPARQL on `rdfs:label|skos:altLabel "<name>"@th`, title stripped). Many items have no English label: English names in R018 came from English Wikipedia's "2023 Thai House of Representatives" list, romanised by hand where missing; the Thai name is kept in each actor's notes.
- Seats: Thai Wikipedia "สภาผู้แทนราษฎรไทย ชุดที่ 26" lists constituency (province + number) and party-list ranks. The 27th House (from March 2026) membership was taken from Wikidata P39 with qualifier P2937 = Q138666223; 45 of the 79 co-proposers sit in it. Official member pages (`hris.parliament.go.th`) did not connect from a script (timeout).
- Move Forward was dissolved on 7 Aug 2024; its MPs moved to the People's Party. Bencha Saengchan lost her seat before then (Wikidata lists no People's Party membership) and is recorded with Move Forward.

## 4. Other official records

- Revenue Department's comments are summarised in the hearing report (M0004): cost of collection, valuation disputes, double taxation, avoidance, fewer OECD countries taxing wealth.
- The Section 77 annual report (`/assets/portals/101/files/รายงานผลการดำเนินการตามมาตรา_77_งบ_2567.pdf`) was not read.
- No court ruling, audit or Budget Bureau report on a wealth tax was found.

## 5. Access notes

- Works by script: LIS search and detail pages (GET, UTF-8), LIS attachments, the Section 77 portal and its PDFs.
- Needs a browser to find the GET URL: the LIS advanced-search form (Claude in Chrome; clicking the result group opens the `search_advance_detail.php` URL above, which then works with curl). Chrome's JavaScript tool was blocked on these pages ("Cookie/query string data"); use `find` and `get_page_text`.
- Scans: the Section 77 draft (pages 2-15) and every letter. OCR with Tesseract `tha` is readable but garbles stamps and some digits (Thai numerals in letter numbers); take letter numbers and dates from the LIS entry, not from OCR.
- Language: all documents are in Thai.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-10 | R018 | LIS entry 21/2566 (DOC_ID 403) with proposer list and certification trail; bill text (LIS text copy, 44 sections; Section 77 scanned copy by OCR); Section 77 hearing page and report (survey 305); Secretariat letters สผ 0014/6057, 6446, 7267, 1505; PM's office letters นร 0404/9146, 1489. LIS title search for มั่งคั่ง across all Houses (bills, motions, questions, committee business). Minutes warehouse keyword search | 79 co-proposers added (A0025-A0103, E00033-E00111, all A, bill_sponsorship); 11 documents (M0001-M0011). No debate or vote exists on the bill | Plenary minutes not read (no full-text search); LIS DOC_TOGETHER view; scanned LIS copy of the bill only spot-checked; Section 77 annual report |

Never write "no roll call" or "no statements" in the register's area profile unless this table shows the relevant sittings were read. For this bill there is no roll call because it never reached the floor (LIS status, M0005); that says nothing about speeches in other debates.

## 7. Known gaps and next steps

- Plenary speeches defending a wealth tax: read the minutes of the 26th and 27th House budget debates and policy-statement debates for Sirikanya Tansakun, Wirot Lakkhana Adisorn, Natthaphong Ruengpanyawut and other People's Party speakers.
- Watch the 27th House: re-run the LIS title search with `S_SAPA_NO=27` for a refiled bill (People's Party promised one in its 2024 inequality package).
- The We Fair civil-society draft (see A0009) has no LIS or Section 77 entry as of this run; a citizens' bill would appear on both with proposer type "ประชาชนผู้มีสิทธิเลือกตั้ง".
