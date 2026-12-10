# Canada: where the official record is and how to read it

Written in run R017 (5 December 2026). "Works" means tested that day from a Windows machine with plain `curl`, one request every 8 seconds. Nothing here is a source for a claim in the register. Country notes (maps, seats) are in `references/countries/canada.md`; issue #377 calls this file `ca.md`; it is named by the data folder, as the other records guides are.

`www.ourcommons.ca` answered 200 to every request in this run. Earlier runs got 403 (see the country guide and area profile), so expect either. At a first 403, stop and read the page in a browser; do not work around it.

## 1. Bills, motions and proposals

| What | URL pattern | Tested |
|---|---|---|
| Private member's motion | `https://www.ourcommons.ca/members/en/{member id}/private-members-motions/{motion id}` | Works: text, history, joint seconders with dates |
| Same motion, older URL forms | `/members/en/{id}/motions/{motion id}` | Cited by register rows; not re-tested |
| Government and private members' bills | LEGISinfo (`parl.ca/legisinfo`) | Not tested. No wealth-tax bill was found in the 44th or 45th Parliament by the 1 November 2026 resources pass |
| Costings | Parliamentary Budget Officer, `pbo-dpb.ca` | Read by earlier runs; not re-tested |

A motion reinstated in a new session gets a new page and ID. Read both: M-43 is `10832823` (43-1, no seconders) and `10866676` (43-2, two seconders). Register rows and resource entries must use the same URL, or the resource page needs it under `links`.

**Search terms.** English: `wealth tax`, `tax on wealth`, `wealth over`, `net wealth`, `extreme wealth`, `fortunes over`. French: `impôt sur la fortune`, `impôt sur le patrimoine`, `taxe sur la richesse`, `grandes fortunes`. Not a wealth tax on their own: excess-profit tax, capital-gains inclusion rate, luxury tax, inheritance tax (M-68 mixes one in: only its one-time asset tax counts).

## 2. Debates and votes

**Vote lists.** `https://www.ourcommons.ca/members/en/votes/xml?parlSession=44-1` lists a session's divisions (works for 43-1, 43-2, 44-1, 45-1). **Subjects do not name the tax:** Vote 22 is "Opposition Motion (Tax measures to support Canadians)", and no subject in those four sessions matches `wealth|fortune|billionaire|ultra`. A search of the subjects therefore proves nothing; open the motion text of opposition-day votes.

**One vote.** Page `/members/en/votes/{parliament}/{session}/{number}` (motion text, sponsor, Journals link) and `/Members/en/votes/43/2/22/xml` (one `VoteParticipant` per member with name, caucus, `VoteValueName`, `PersonId`). Both work.

**Journals.** `/documentviewer/en/{parl}-{session}/house/sitting-{n}/journals` (works). Gives mover, seconder, amendments and the division. An opposition motion is often voted days after the debate: Vote 22 was divided on at sitting 29 (16 November 2020) and debated at sitting 27 (5 November). The vote page links only the day of the vote; walk back through the earlier sittings' Journals for the motion text.

**Debates (Hansard).** HTML at `.../sitting-{n}/hansard`; XML at `https://www.ourcommons.ca/Content/House/{parl}{session}/Debates/{nnn}/HAN{nnn}-E.XML`, e.g. `House/432/Debates/027/HAN027-E.XML` (both work). In the XML each `Intervention` has an `Affiliation` (speaker, riding, party on first mention) and `ParaText`; the debate on a supply motion sits under the subject `Business of Supply`. The XML intervention `id` is the HTML anchor `#Int-{id}`. French speeches appear translated in the English edition. Search-the-Debates (`/Search/en/publications/hansard`) was not tested.

**Roll calls.** Named, per member. Paired members are marked. Voice votes leave no names.

**Searching all debates (run R021).** The full-text search that works is openparliament.ca (House debates and House committees, 1994 to date, English with French speeches in translation). Its `/search/` page sits behind a Cloudflare check: plain `curl` gets 403, Claude in Chrome passes it by itself. From that tab, `fetch('/search/?q=%22wealth+tax%22&sort=date+asc&page=N')` returns 15 results a page (`div.row.result`, first link is the speech). `javascript_tool` output is cut at about 1,000 characters, so write the list into the page and read it with `get_page_text`. Each speech is then readable without a browser from the API: `https://api.openparliament.ca{speech path}?format=json` (`content.en`, `content.fr`, `attribution`, `time`). On 10 December 2026 `"wealth tax"` gave 258 hits (178 House, 80 committee); other phrases added little (`"wealth taxes"`, `"tax on wealth"`, `"taxing wealth"`, `"tax on extreme wealth"`). `"tax extreme wealth"` finds only the 2020 throne speech line ("identify additional ways to tax extreme wealth inequality"), which is not a wealth tax. For each speech, cite the openparliament page (as earlier rows do) or the ourcommons evidence page for committees.

**Most hits are already covered.** About 150 of the 178 House hits are NDP and Green members who voted for the motion in Vote 22 (grade A already). Run R021 added one speech per member who had no speech row yet, and only the clearest statement. It did not add a row for every speech: Peter Julian alone has about 60 hits.

## 3. Members, parties, seats

`python skill/scripts/seats.py data/canada` (House and Senate); see the country guide. Former members drop out of the current list.

## 4. Other official records

**Committee evidence (FINA).** `https://www.ourcommons.ca/DocumentViewer/en/{parl}-{session}/FINA/meeting-{n}/evidence` (works with plain `curl`, 0.6 to 1.5 MB). The witness's role is printed at their first intervention, e.g. "Ms. Kate Higgins (Interim Executive Director, Oxfam Canada)". Find the meetings with the openparliament search (committee results have paths `/committees/finance/{parl}-{session}/{meeting}/...`). Witnesses who name a wealth tax are mostly unions, Oxfam, the CCPA and Canadians for Tax Fairness; the economists who oppose it (Jack Mintz, Kim Moody, Ian Lee, Brigitte Alepin, Antoine Genest-Grégoire) appear in the same hearings. Written briefs to the pre-budget consultation are on the study page, not in the evidence.

**FINA reports.** `https://www.ourcommons.ca/DocumentViewer/en/{parl}-{session}/FINA/report-{n}`. The page title gives only the number. Look for "wealth" in the text and in the supplementary or dissenting opinions at the end, where the NDP member writes. See the coverage log for what was read.

**E-petitions and paper petitions.** `https://www.ourcommons.ca/petitions/en/Petition/Details?Petition={number}` gives the text, presenter, history and the government response (works in a browser; script requests to the search return an empty page). The search (`/petitions/en/Petition/Search?parl=44&text=wealth`) runs in the browser only. It finds paper petitions by their full text, but some petitions presented in the House are not found: Rachel Bendayan's of 30 November 2021, Niki Ashton's of 27 March 2023 and Gord Johns's of 27 May 2026 all mention a wealth tax in Hansard, but none turned up. Initiators and signatories are private people, and presenting a petition is not support: the MP's own words in Hansard decide. All government responses read so far (Employment 2022; Finance 2026) restate existing tax measures and do not discuss a wealth tax.

**Senate.** Search: `https://sencanada.ca/en/search-intervention?df={ms}&dt={ms}&id=true&ie=true&k=%22wealth%20tax%22&pn=0&ps=100` (browser only; dates are Unix milliseconds; quoted phrases work, `OR` does not). Each result links the Debates as HTML, `https://sencanada.ca/Content/SEN/Chamber/{parl}{session}/debates/{nnn}db_{date}-e.htm`; a plain request is redirected (302), so read it in the browser. On 10 December 2026 `"wealth tax"` gave 4 interventions (all 2026) and `"extreme wealth"` 4 more. These searches found no Senate bill or inquiry on a wealth tax; LEGISinfo was not searched for Senate bills.

**Not read yet:** written questions, the Quebec National Assembly journal (the May 2025 study motion is harvest H0003), other provincial legislatures.

## 5. Access notes

Run R017: plain requests were enough. Run R021 needed Claude in Chrome for three searches: openparliament.ca (Cloudflare check), the House petitions search and the Senate intervention search; it also needed it for the Senate Debates HTML (plain requests get a 302). ourcommons.ca evidence pages and FINA report PDFs work with plain `curl` but can be slow (up to 30 seconds a page). Since the 43rd Parliament, `DocumentViewer/en/{parl}-{session}/FINA/report-{n}` returns only a shell page; the report is a PDF linked from it (`/Content/Committee/{parl}{session}/FINA/Reports/RP.../finarpNN-e.pdf`, 3.5 to 5 MB, 120 to 380 pages, with a text layer; PyMuPDF reads it). The HTML version of a report is under `.../report-{n}/page-{k}`; page 3 gives the title and date. Vote XML and Hansard XML are 0.25 to 1.1 MB.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-05 | R017 | Vote 22 list; M-43 (43-1, 43-2) and M-68 pages; Journals 27 and 29 (entries on the motion); Debates 027 (matching passages of the supply debate) | 8 speech rows, 2 seconder rows; 27 yeas already held and matching | Debates 027 outside the matching passages; Debates 029 |
| 2026-12-10 | R021 | openparliament.ca search, all 258 "wealth tax" hits screened and 27 speeches read in full (M0024-M0033); FINA evidence, 16 meetings (M0009-M0023, M0050); FINA pre-budget reports for 2021 to 2026 (M0044-M0049); Debates 029 (M0034); petitions 441-00572, 451-00483, 451-00544 with government responses (M0035-M0037); Senate Debates of 2 Oct and 18 Nov 2020; 5 Feb, 25 Feb, 1 Oct and 8 Dec 2026 (M0038-M0043) | 10 new actors, 30 new rows (E00393-E00422): 13 committee testimony rows (witnesses and their organisations), 12 House speeches, 2 Senate speeches, 1 NDP supplementary report. Debates 029 has no wealth-tax content | Speeches by members already holding a speech row (e.g. Peter Julian about 60 hits); FINA written briefs; petitions of 30 Nov 2021, 27 Mar 2023 and 27 May 2026 (not found in the petitions search); Senate bills in LEGISinfo |

## 7. Known gaps and next steps

1. **Decision for the maintainer:** the Finance committee's own pre-budget recommendations include a wealth tax: "taxing extreme wealth" (Recommendation 9 in Reports 3 and 10 of 44-1), "Introduce a permanent wealth tax on the richest Canadians" (Report 16, Recommendation 325) and "Implement a progressive wealth tax" (Report 21, Recommendation 419). These reports collect hundreds of witness proposals, some contradictory (Report 16 also recommends raising the lifetime capital gains exemption). Should the committee count as a `government_body` supporter? Not added in R021.
2. Motion texts of other opposition-day votes in 44-1 and 45-1.
3. FINA written briefs on the pre-budget study pages (Campaign 2000 asked for "taxing extreme wealth" in 2022 and 2023; only the committee's summary was read).
4. The three petitions found only in Hansard (Bendayan, 30 Nov 2021, for For Our Kids; Ashton, 27 Mar 2023; Johns, 27 May 2026): find their numbers in the Journals of those days.
5. Senate bills (LEGISinfo), written questions, provincial legislatures (Quebec National Assembly first, harvest H0003).
