# India: where the official record is and how to read it

Written in run R007 (2026-12-06) from the Sansad portal (`sansad.in`, the joint site of Lok Sabha and Rajya Sabha), the e-library, the Union Budget site and the Rajya Sabha private members' bills list. Country guide for maps and seats: `skill/references/countries/india.md`. Nothing here is a source for a claim in the register; the register's own sources are. Every URL below was tested on 2026-12-06 unless it says otherwise.

## 1. Bills, motions and proposals

**Bills register (works from a script).** `GET https://sansad.in/api_rs/legislation/getBills?loksabha=&sessionNo=&billName=<term>&house=<Lok%20Sabha|Rajya%20Sabha>&ministryName=&billType=<Government|Private%20Member>&billCategory=&billStatus=&introductionDateFrom=&introductionDateTo=&passedInLsDateFrom=&passedInLsDateTo=&passedInRsDateFrom=&passedInRsDateTo=&page=1&size=200&locale=en&sortOn=billIntroducedDate&sortBy=desc`. Plain `curl` or `urllib` with a browser user agent returns JSON `{_metadata:{totalElements}, records:[{billNumber, billName, billType, billCategory, ministryName, billIntroducedBy, billIntroducedDate, billIntroducedFile, status}]}`. `billName` is a substring match on the short title only. The page it serves is `https://sansad.in/ls/legislation/bills` (a `/ls/legislation/private-members-bills` URL does not exist: 404). The bill text is the `billIntroducedFile` PDF. The path `api_ls/legislation/getBills` does not exist (404); `api_rs/` serves both houses.

**Result of the sweep.** Terms `wealth`, `tax`, `inheritance`, `estate`, `billionaire`, `rich`, `inequal`, `property`, `Finance` x both houses x `Government` and `Private Member`. Private members' bills since 2010 that touch tax are only: Income Tax collections visualisation (LS 87 of 2024, Barne), Judicious Use of Tax Revenue for advertisements (LS 101, Sule, 2022), Micro Finance money-lending bills and property-damage bills, none of them about a wealth tax. **No private member's bill on a wealth tax, inheritance tax or billionaire tax in either house since 2010.** The older government record is the Wealth Tax Bill 1957 (LS 14 of 1957), Estate Duty (Amendment) bills 1958, 1960, 1985, and the Direct Taxes Code 2010 (LS 110 of 2010, which carried the wealth-tax provisions). The Rajya Sabha list of private members' bills 1952-2023 (`https://cms.rajyasabha.nic.in/UploadedFiles/ElectronicPublications/pm_legislation2013.pdf`, 5.5 MB, HTTP 200) was checked for a wealth-tax bill in R002 and found none; this run did not re-read it.

**Government proposals.** The abolition of the Wealth-tax Act: Budget speech 2015-16 (`https://www.indiabudget.gov.in/doc/bspeech/bs201516.pdf`) and Finance Bill 2015 memorandum (`.../budget2015-2016/ub2015-16/memo/mem1.pdf`). Standing Committee on Finance, 49th Report on the Direct Taxes Code Bill 2010 (PRS copy `prsindia.org/files/bills_acts/bills_parliament/2010/SCR_DTC_Bill_2010.pdf`). All three are in `documents.csv`.

**Search terms.** English: wealth tax, wealth-tax, inheritance tax, estate duty, billionaire, super-rich, net worth, tax the rich. Hindi: संपत्ति कर, धन कर, विरासत कर (not searchable in the Hindi PDFs, see section 5). Beware: `wealth` also hits "Commonwealth Games" (dozens of 2009-2010 questions), "Sovereign Wealth Fund", "mineral/forest wealth", "Marine wealth".

## 2. Debates and votes

**Written questions, Lok Sabha (works from a script).** `GET https://sansad.in/api_ls/question/qetFilteredQuestionsAns?loksabhaNo=<15..18>&pageNo=1&locale=en&pageSize=50&keyWord=<term>` returns `[{listOfQuestions:[{quesNo, subjects, member:[...], ministry, type (STARRED/UNSTARRED), date dd.mm.yyyy, questionsFilePath}], totalRecordSize}]`. The search parameter is spelled `keyWord` (capital W); `keyword`, `subject`, `q` and others are silently ignored and the call returns the latest questions (found by reading the page's own network request). The match is on the **subject line only**, not the question text. Results for the exact subject "wealth tax": 15th Lok Sabha: UNS 1897 on 17 Jul 2009 (Rajagopal Lagadapati); 16th: UNS 1054 on 28 Nov 2014 (Uday Pratap Singh); 17th: UNS 1561 on 1 Jul 2019, "Re-introduction of Wealth Tax" (Sushil Kumar Singh) and UNS 2950 on 21 Mar 2022 (Sajda Ahmed); 18th: none. A question asks the government a question: it is not a statement of support, so none of these members was added. The old questions carry no PDF path in the list (empty `questionsFilePath`) and were not opened. Other subjects found in passing: "High Net Worth Individuals" (2010, 2015), "Billionaires in India" (16 Dec 2016), "Payment of Income Tax by Millionaires" (2017), "Rich-poor divide" series (Planning ministry, 2009-2015). Not wealth-tax questions by title; not opened.
**Written questions, Rajya Sabha.** The page `https://sansad.in/rs/questions/questions-and-answers` loaded without issuing a questions request in the browser pane within 8 seconds; the API was not found. **Not read.**

**Debates (Lok Sabha).** `https://sansad.in/api_ls/business/AllLoksabhaAndSessionDates` (JSON, 30 KB) lists dates; `https://sansad.in/api_ls/debate/text-of-debate?loksabha=<n>&sessionNo=<ROMAN>&debateDate=m/d/yyyy&locale=en` returns the day's PDF. Debates, Rajya Sabha: `https://sansad.in/api_rs/debate/rs-session` (200, 337 bytes) lists sessions; `rsdoc.nic.in/business/SessionDates` and `.../BusinessVerbatim` list the days and PDFs. Full recipe, speaker-heading rules and the quirks are in `skill/references/countries/india.md`.
**Roll calls.** Divisions on a Finance Bill are by voice vote or a recorded division with a printed list in the debate PDF; the bills touching the Wealth-tax Act (Finance Bill 2015, Direct Taxes Code) were not divisions on the tax itself. No wealth-tax division exists after 2015 because no bill was moved. Not read per sitting.
**Committee records.** Standing Committee on Finance reports: `sansad.in/ls/committees/...` (not tested); the 49th Report is the PRS copy above.

## 3. Members, parties, seats

- Lok Sabha 18th: `https://sansad.in/api_ls/member?loksabha=18&` (543 seats). Rajya Sabha: `https://sansad.in/api_rs/member/sitting-members?state=&party=&gender=&page=1&size=300&mpFlag=1&locale=en` (see the country guide). Earlier members: the `getMembers?lkNo=<n>` question filter (`https://sansad.in/api_ls/question/getMembers?lkNo=18`, 200) lists the names that asked questions in a Lok Sabha.
- Member names in debates carry the state for Rajya Sabha speakers (`SHRI P. WILSON (Tamil Nadu):`).

## 4. Other official records

- Union Budget documents: `https://www.indiabudget.gov.in/` (200). Wealth-tax collections 2013-14: Rs 1,008 crore, from the 2015 memorandum.
- Economic Survey, Finance Ministry statements, CBDT: not read. State assemblies (Kerala, West Bengal, Tamil Nadu): not read.
- PRS Legislative Research (`https://prsindia.org/billtrack/category/private-members-bills`, 200, 414 KB; page content not read) is a mirror for cross-checking, not a source for the register.
- `elibrary.sansad.in` DSpace 7 full-text search: `https://elibrary.sansad.in/server/api/discover/search/objects?query=%22wealth%20tax%22&size=5` answers from a script (200, 77 KB). The earlier run found it covers debates only to 2016.

## 5. Access notes

- `sansad.in` JSON endpoints work from a script with an ordinary browser user agent; its HTML pages are a JavaScript app. When an endpoint's parameters are unknown, open the page in the browser pane and read the request with `performance.getEntriesByType('resource')` (the console on this site blocks most scripts but this works).
- Hindi PDFs use a broken font, so Hindi speeches are not searchable; only English words are.
- Question PDFs for 2009-2014 are not linked in the list API.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-10-20 | R002 | Every Lok Sabha and Rajya Sabha sitting day since 2010 by keyword (see country guide); RS private members' bills list 1952-2023 | 24 speeches by 22 MPs (E00093, E00107-E00116 and others); no bill | Hindi speeches; written questions; committees |
| 2026-12-06 | R007 | Sansad bills register (both houses, 9 terms); Lok Sabha questions API 15th-18th Lok Sabha by subject, 14 terms | No private member's bill on a wealth tax since 2010; four LS questions titled "Wealth Tax" (not support evidence); no new actor | Rajya Sabha questions; question text of the four; per-sitting debates after the R002 sweep (Monsoon 2026 and the Winter session that started 30 Nov 2026); state assemblies; standing committees other than DTC |

## 7. Known gaps and next steps

1. Re-run the debate sweep for the sittings after 20 Oct 2026 (Monsoon 2026 if it was not in R002, and the Winter session from 30 Nov 2026), Union Budget 2027 in February.
2. Find the Rajya Sabha questions API in the browser pane (network tab on `/rs/questions/questions-and-answers` after a search) and run the same terms.
3. State assemblies: Kerala, Tamil Nadu and West Bengal debates and resolutions.
4. Open the four Lok Sabha question answers to record the Government's stated position (a government statement, not register evidence).
