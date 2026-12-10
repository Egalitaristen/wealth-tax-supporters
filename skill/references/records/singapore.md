# Singapore: where the official record is and how to read it

Written in run R008 (2026-12-10) for issue #393, by reading the Official Report of the adjournment motion "Taxation for a Dynamic and Fair 21st Century Economy" (1 November 2021) in full and keyword-scanning every sitting since 2010 that the Hansard search returns for wealth-tax terms. Every URL and method below was tested on that date; failures are stated.

Key facts for Singapore: one chamber, the Parliament of Singapore (108 seats in the 15th Parliament: elected, non-constituency and nominated members). Singapore has **no net wealth tax**; estate duty was abolished for deaths from 15 February 2008. Ministers routinely call **property tax, stamp duties and the Additional Registration Fee on cars "wealth taxes"**, so the phrase alone proves nothing: read who says it and what they mean. No bill or substantive motion for a net wealth tax has been tabled. The calls for one are made in **speeches**: one adjournment motion (Jamus Lim, 2021), Budget debates, bill debates and the debate on the President's Address. All documents are in English (vernacular speeches carry an English rendering).

## 1. Bills, motions and proposals

**Search terms** (English; the Official Report is in English): `wealth tax`, `wealth taxes`, `net wealth tax`, `tax on wealth`, `taxes on wealth`, `taxing wealth`, `tax wealth`, `wealth taxation`, `net worth tax`, plus `estate duty`, `inheritance tax` and `property tax` to see the government line. Out of definition and common in this record: property tax (including the "NAV tax" on owner-occupied homes the WP asks to reinstate), stamp duties and ABSD, car taxes (ARF, COE surcharges), estate duty, capital gains tax. "Wealth taxes" in a minister's mouth almost always means these.

**Bills**: listed on `https://www.parliament.gov.sg/parliamentary-business/bills-introduced` (not tested in this run). No wealth-tax bill exists; tax bills (Income Tax, Property Tax, Stamp Duties, GST, Finance) are where members raise it in second-reading speeches.

**Motions**: a member can raise any subject at the end of a sitting on the motion "That Parliament do now adjourn" (an **adjournment motion**). The member speaks, a minister replies, and the question "That Parliament do now adjourn" is "put, and agreed to". **There is no vote on the member's proposal.** The only wealth-tax adjournment motion found is Jamus Lim's of 1 November 2021 (M0001). Substantive motions are a separate item with their own question; none with "wealth tax" in its text turned up in the exact-phrase search (the motion "An Economy of the Future that Works for All", 5 August 2026, appears only in the loose "with all the words" search and was not read).

**Sponsors**: an adjournment motion has one mover, named in the speaker label. No co-signers.

**Government material**: Budget statements (Finance Minister) and their wrap-up replies state the government line on a net wealth tax (18 Feb 2022: "Ideally, we would want to tax the net wealth of individuals" but not now; 2 Mar 2022 and 24 Feb 2023: replies to the WP net wealth tax). Ministry of Finance speeches are also on `mof.gov.sg` (the reply of 1 Nov 2021 is linked from the resource page).

## 2. Debates and votes

- **Official Report (Hansard)**: `https://sprs.parl.gov.sg/search/` (SPRS, "Singapore Parliament Reports System"), an Angular single-page app. The page URLs are hash routes and give nothing to a script:
  - whole sitting: `https://sprs.parl.gov.sg/search/#/fullreport?sittingdate=DD-MM-YYYY` (cite this; it is what `data/resources.json` uses);
  - search results: `https://sprs.parl.gov.sg/search/#/result` (settings are read from the browser's `localStorage`, so this URL cannot be shared).
- **JSON endpoints behind the app** (tested, `curl` with no User-Agent works, no token, no captcha; **POST with `Content-Type: application/json`, a GET returns `{"errorCode":500}`**):
  - full sitting: `POST https://sprs.parl.gov.sg/search/getHansardReport/` body `{"sittingDate":"01-11-2021"}` → `metadata` (parliament, session, volume, sitting number), `attendanceList`, `takesSectionVOList` (one entry per item: `title`, `sectionType`, `content` as HTML), written answers, vernacular speeches. About 1 MB per sitting.
  - search: `POST https://sprs.parl.gov.sg/search/searchResult` body `{"keyword":"wealth tax","fromday":"01","frommonth":"01","fromyear":"1955","today":"10","tomonth":"12","toyear":"2026","dateRange":"* TO NOW","reportContent":"exact phrase search","parliamentNo":"","selectedSort":"date_dt desc","portfolio":[],"mpName":"","rsSelected":"","lang":"","startIndex":"0","endIndex":"19","titleChecked":"false","footNoteChecked":"false","ministrySelected":[]}` → up to 20 hits with `title`, `sittingDate`, `reportId` (e.g. `matter-adj-1772`, `budget-1830`, `bill-534`) and `maxResult`. Page with `startIndex`/`endIndex`. `reportContent` `"with all the words"` (the site's default) is much looser: "wealth tax" gives 596 hits that way and 46 as an exact phrase.
  - one item: `POST https://sprs.parl.gov.sg/search/getHansardTopic/` body `{"id":"matter-adj-1772"}` (answers, but the text is in `resultData`; not needed when you have the sitting).
- **Section types** in `takesSectionVOList`: `OS` (other statements, including Budget debates and adjournment motions; `reportType` "Matter Raised On Adjournment Motion"), `BI`/`BP` (bill introduced / bill proceedings), `OA` (oral answers), `WA`/`WANA` (written answers), `WS`. The full sitting returns the whole debate of a day; a Budget debate runs over several days, each one a sitting.
- **Speaker labels**: a paragraph starts with the name in bold: `Assoc Prof Jamus Jerome Lim (Sengkang):`, `Mr Chua Kheng Wee Louis (Sengkang):` (Louis Chua is printed under his full name), `Ms Foo Mee Har (West Coast):`, `The Second Minister for Finance (Ms Indranee Rajah):`, `Prof Hoon Hian Teck (Nominated Member):`. Later paragraphs of the same speech have no label; carry the last label forward. Clarifications in a debate repeat the name in the paragraph ("Dr Tan See Leng: ...").
- **Divisions**: rare. When a division is claimed, the Speaker reads the totals ("There are 89 "Ayes", eight "Noes", and zero "Abstentions"") and in the reports seen in this run the names are an **embedded image** (base64 PNG inside `content`), not text. No division on a wealth-tax question has been found; Budget and supply votes are whole-budget votes and are not evidence.
- **Archive**: reports from 10 September 2012 sit in the "sprs3" silo; earlier ones ("sprs2", back to 1955) come back from the same search with ids like `00000461-XA...` and older column numbering. Pre-2010 material was not read (register cut-off).
- **Delay**: the 6 October 2026 sitting was already searchable on 10 December 2026.

## 3. Members, parties, seats

- Current members: `https://www.parliament.gov.sg/mps/list-of-current-mps` (HTML, 200 to `curl` with a browser User-Agent; constituency or "Nominated"/"Non-Constituency", **no party**); member pages `.../mp/details/<slug>` (the slug is `member_ref` in `positions.csv`). Party comes from Wikipedia's 15th Parliament table (`skill/references/countries/singapore.md`).
- Former members are not on that list. The Hansard speaker label gives the constituency at the date of the speech (GRC or SMC); Wikidata has most MPs (Foo Mee Har Q5465241, Ong Teng Koon Q55753589).
- `geo_units.csv` uses URA planning areas, which do not match constituencies (a GRC spans several). Place a former MP in the planning area or, failing that, the region that holds the constituency, and say so.

## 4. Other official records

- Ministry of Finance: speeches and Occasional Papers (the 2026 paper on income growth, inequality and wealth; the 2023 paper on medium-term fiscal projections) state the government line; not read here.
- Parliamentary questions on wealth inequality and wealth taxes (Gerald Giam, Yip Hon Weng, Louis Chua, Feb 2026) are answered together in an `OA` section; a question is not support.
- IRAS statistics on property tax; no court ruling on a wealth tax.

## 5. Access notes

- Everything above works by script; no browser is needed once you know the POST bodies. The browser only adds the search UI (it opens results with `window.open`, so automation sees a new window).
- `sprs.parl.gov.sg` loads a government analytics script (wogaa) but sets no bot check. Be gentle: one request per sitting, cache the JSON.
- A third-party mirror, `sgparliament.com`, has older evidence rows (E00005, E00018); prefer the official `sprs.parl.gov.sg` sitting URL for new rows.
- Scripts used in R008 (scratch, not committed): a search wrapper over `searchResult` for the terms in section 1, then `getHansardReport` per hit date, keeping paragraphs that match `wealth tax|tax(es|ing|ation)? (on )?(net )?wealth|taxing wealth|net worth tax|tax wealth` with the last speaker label. 59 sections on 59 sitting days from 2013 to 2026 matched.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-01 | resources pass | Adjournment motion of 1 Nov 2021 (resource page) | Overview written | - |
| 2026-12-10 | R008 | Adjournment motion 1 Nov 2021 in full (M0001); keyword scan of all post-2010 hits for the section 1 terms: Budget debates 2013, 2018-2026, Income Tax (Amendment) Bill 5 Oct 2021, GST Bill 2021-2022, President's Address 2020, 2023, 2025, ministerial statement on public finances 7 Feb 2024, PQs 2023-2026 (M0002-M0014) | 2 new supporters (Foo Mee Har, Ong Teng Koon), 5 rows E00082-E00086 (incl. Jamus Lim's motion from the Official Report and Louis Chua 2021); 10 exclusions X0021-X0030; no division on a wealth tax | Budget speeches read only in the matching paragraphs; see section 7 |

Never write "no roll call" or "no statements" in the area profile beyond what this table shows.

## 7. Known gaps and next steps

1. Yee Chia Hsing: the Finance Minister said on 1 March 2018 that he suggested looking closely at wealth taxes; his own words were not found by the keyword scan of 27-28 Feb 2018 (he may have used other words). Read his Budget 2018 speech in full.
2. Speeches that call for taxing the very rich without the words "wealth tax" (WP alternative-budget speeches by He Ting Ru, Gerald Giam, Dennis Tan, Sylvia Lim; PSP's Leong Mun Wai and Hazel Poa, 2020-2025). Read the WP and PSP Budget speeches end to end, not only the keyword paragraphs.
3. Committee of Supply (Ministry of Finance head) debates for each year: only 2015 matched the search.
4. Pre-2012 reports (sprs2 silo) and the 2005-2008 estate duty abolition debates: out of scope for supporters (pre-2010), useful for background only.
5. Existing rows E00005 (Cheryl Chan) and E00018 (Hoon Hian Teck) cite the `sgparliament.com` mirror; the same speeches are in the official sittings of 27 Feb 2019 and 28 Feb 2022 (M0004, M0009) if the source should be switched.
