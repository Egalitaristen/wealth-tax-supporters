# Ireland: where the official record is and how to read it

Written in run R015 (2026-12-10, issue #380). Country material for the story and seats: `data/ireland/area_profile.md`. This file answers one question: **where is everything the Oireachtas and the government have put on record about wealth taxation, and how do I get all of it?** Nothing here is a source for a claim in the register; the register's own sources are.

Ireland had one net wealth tax: the **Wealth Tax Act 1975** (No. 25 of 1975), brought in by the Fine Gael-Labour coalition (Minister for Finance Richie Ryan), 1% a year from 5 April 1975 on net wealth above an exemption of £70,000 (single), £90,000 (widowed) or £100,000 (married) (sections 2 and 3), abolished from the 5 April 1978 valuation date by section 38 of the Finance Act 1978 after Fianna Fáil returned to power. Since 2010 the wealth tax has come back only as opposition amendments and recommendations to Finance Bills, almost always asking the Minister for a **report** or study on a wealth tax (the usual form an opposition amendment to a Finance Bill takes, since it cannot impose a new charge), and in party pre-budget submissions.

| Date | House, bill and item | What it asked | Outcome |
|---|---|---|---|
| 1975 | Wealth Tax Bill 1975 (bill 1975/4), Dáil and Seanad | Government bill: annual net wealth tax | Passed; Act signed 16 Aug 1975. 34 divisions |
| 10 Dec 2015 | Seanad, Finance Bill 2015, committee stage, recommendation 9 (David Cullinane, SF) | Report on "a comprehensive asset tax otherwise known as a wealth tax" | Withdrawn by leave; no division |
| 22 Nov 2016 | Dáil, Finance Bill 2016, report stage, amendment 1 (Paul Murphy, AAA-PBP) | Study on a millionaire's tax on net assets above €1m | Lost 26-91 (division vote_107) |
| 23 Nov 2017 | Dáil, Finance Bill 2017, report stage, amendment 53 (Paul Murphy) | Report on a 2% millionaires' tax on net wealth over €1m | Declared lost; no division |
| 19-20 Nov 2019 | Dáil, Finance Bill 2019, report stage, amendment 13 (Richard Boyd Barrett) | Report on establishing a wealth tax and higher income taxes | Declared lost; no division |
| 3 Dec 2019 | Seanad, Finance Bill 2019, committee stage, recommendation 6 | Report on a progressive wealth tax | Lost 8-12 (vote_5); harvested in R012 |
| 2 Dec 2021 | Dáil, Finance Bill 2021, report stage, amendment 12 (Richard Boyd Barrett, PBP) | Report on 2% on the top 5% less €1m home | Lost 46-69 (vote_137); harvested in R012 |
| 23 Nov 2022 | Dáil, Finance Bill 2022, report stage, amendment 17 | Wealth tax report | Withdrawn; no division |
| 7 and 13 Dec 2022 | Seanad, Finance Bill 2022, committee rec. 6 and report rec. 1 (Alice-Mary Higgins; report stage seconded by Marie Sherlock) | Report on 1% above €10m, then above €15m | Both declared lost; no division |
| 5 Dec 2023 | Seanad, Finance (No. 2) Bill 2023, committee stage (Lynn Ruane) | Report on 1% above €10m | Moved; see E00045 |
| 12 Dec 2023 | Seanad, Finance (No. 2) Bill 2023, report stage, recommendation 3 (Frances Black) | Report on 2% above €20m | Put and declared lost **without a division** |
| 6 Nov 2024 | Seanad, Finance Bill 2024, recs 19 (Paul Gavan: report on a Wealth Tax Commission) and 37 (Alice-Mary Higgins: 1% above €10m) | Reports | Both declared lost; no division |

Only two wealth-tax amendments since 2010 went to a named division in the Dáil (2016 vote_107 and 2021 vote_137) and one in the Seanad (2019 vote_5). Opposition Private Members' motions mention a wealth tax only inside long lists of demands (e.g. Paul Murphy's amendment of 23 Sep 2026), which makes their votes block votes.

## 1. Bills, motions and proposals

- **Open-data API, no key**: `https://api.oireachtas.ie/v1/` (Swagger at `https://api.oireachtas.ie/`). Send a descriptive User-Agent.
  - Bills of a year: `/v1/legislation?bill_year=1975&limit=500`. Each bill has `stages` (with dates and house), `debates` (every debate section with `debateSectionId`), `versions` (PDF of each text: as initiated, as amended in committee, as passed by the Dáil, as passed by both Houses), `relatedDocs` (explanatory memorandum), `amendmentLists` (PDF amendment lists, from about 1997 on; empty for 1975), `sponsors`, and `act` (act number, date signed, Irish Statute Book URI).
  - Wealth Tax Bill 1975: `https://data.oireachtas.ie/ie/oireachtas/bill/1975/4`; texts `.../bill/1975/4/eng/initiated/bills1975ff-01.pdf`, memo `-02`, committee text `ver_a/...-03`, Dáil text `ver_b/...-04`, final `ver_c/...-05`.
  - Finance Bill amendment lists (since the late 1990s) are PDFs listed under each bill's `amendmentLists`, by stage (committee, report; Seanad "recommendations"). The amendment numbers in the debate refer to these lists.
- **Irish Statute Book**: acts at `https://www.irishstatutebook.ie/eli/<year>/act/<no>/enacted/en/html` (Wealth Tax Act: `/eli/1975/act/25/`). Repeal: Finance Act 1978. Readable by script.
- **Search terms (English; Irish only in titles)**: `wealth tax`, `net wealth tax`, `tax on wealth`, `taxing wealth`, `millionaire's tax` / `millionaires tax` (AAA-PBP's term), `comprehensive asset tax` (Sinn Féin 2015), `solidarity tax`, `super-rich`. Irish: *Cáin Rachmais* (wealth tax; the 1975 Act is *An tAcht Cánach Rachmais, 1975*). Look-alikes to exclude: `local property tax` / "family home tax" (often called "a wealth tax" by ministers when rejecting a real one), `domicile levy`, `capital acquisitions tax`, `capital gains tax`, `sovereign wealth fund`, "High Pay and Wealth Commission" (a statistics body, not a tax).
- **Sponsors**: government bills are sponsored by the Minister (the API names the office, not the person). Opposition amendments and Seanad recommendations name their movers in the amendment list and in the debate ("Deputy X: I move amendment No. 1"); co-signers appear in the amendment list PDF.
- **Government proposals**: Budget statements and Financial Resolutions (Dáil, October); Department of Finance tax policy papers; Tax Strategy Group papers (gov.ie) have discussed a wealth tax repeatedly; Commission on Taxation and Welfare (2022) report.

## 2. Debates and votes

- **Debate XML, open**: whole sitting `https://data.oireachtas.ie/akn/ie/debateRecord/<dail|seanad>/<YYYY-MM-DD>/debate/mul@/main.xml`; one debate section `.../debate/mul@/dbsect_<N>.xml` (Akoma Ntoso; speeches are `<speech by="#Ref">` with speakers in `<TLCPerson eId=… showAs=…>`; procedural lines such as "Amendment put and declared lost" and the division result are `<summary>`). Section ids come from the API (`/v1/debates?chamber_type=house&date_start=…&date_end=…&limit=1000` lists every section of every sitting with its title and speech count; `/v1/legislation` lists a bill's sections). Coverage goes back to 1919. **Many sections have no file of their own**: about 70% of the section URLs tried in R015 returned HTTP 403, which on this S3-backed host means the file does not exist (the API's `formats.xml` is null for them). For those, download the sitting's `main.xml` once and cut the section out by its `<debateSection eId="dbsect_N">`. Cite `main.xml` as the source in that case, since `wtdb.py checkquotes` cannot read a missing section file.
- **Human pages**: `https://www.oireachtas.ie/en/debates/debate/<dail|seanad>/<date>/<section>/`. The site, and above all its search (`/en/debates/find/?term=…`), sits behind an AWS WAF "Human Verification" CAPTCHA: curl gets HTTP 405, and Claude in Chrome got the CAPTCHA too (2026-12-10). Do not bypass it. **There is no full-text search by script**: list the relevant sections from the API by title (Finance Bill stages, Budget Statement, Financial Resolutions, Private Members' motions, Social Welfare Bills) and scan their XML for the search terms. `data.oireachtas.ie` served four parallel requests with a short pause without refusing any in R015; whole-sitting files run to several MB, so a 2010-2026 scan of 1,425 sittings takes about an hour.
- **Divisions (roll calls)**: `/v1/divisions?chamber=<dail|seanad>&date_start=…&date_end=…&limit=500`. Each division has `voteId` (`vote_<n>`, numbered within the sitting), `debate.debateSection` (which section it was in), `subject` (usually just "Amendment put." — the amendment number is in the debate text just before it), `outcome`, `tellers`, and named lists `tallies.taVotes.members` (Tá = yes), `nilVotes` (Níl = no), `staonVotes` (Staon = abstain, Dáil only since 2016). Each member entry has `showAs` ("Murphy, Paul.") and a `memberCode`. Historic divisions (1975 checked) are complete with names but memberCode is null. Quote the `showAs` entry as printed.
- **Which vote is the wealth-tax vote**: take the division in the same `debateSection` immediately after the mover's speech for that amendment, and confirm in the section XML (the `<summary>` "The Dáil divided: Tá, 26; Staon, 0; Níl, 91" follows the amendment). Many wealth-tax amendments are "put and declared lost" by voice with no division (2015 recommendation 9 was withdrawn; 2023 recommendation 3 had no division): then only the mover has a formal act.
- **Votes on the whole Finance Bill** are block votes and give no rows. Votes on the 1975 Wealth Tax Bill itself (second stage, passage) are votes on the wealth tax.
- **No party-group votes**: everything is recorded per member; the Netherlands rule does not arise.
- **The register starts in 2010.** 1975 votes and speeches are not evidence; Tá voters are recorded in `exclusions.csv` as `deceased` or `pre_2010_only`.

## 3. Members, parties, seats

- `/v1/members?chamber=dail&house_no=34&limit=400` (or `seanad`, `house_no=27`): full name, `memberCode` (e.g. `Paul-Murphy.D.2014-10-10`), memberships with party and constituency or panel per house, offices. Historic houses work (20th Dáil, 13th Seanad for 1975). `dateOfDeath` is mostly null even for long-dead members, so do not use it as a living check.
- Member pages: `https://www.oireachtas.ie/en/members/member/<memberCode>/` (behind the WAF for scripts).
- Living check: Wikidata. SPARQL on P39 = Q654291 (Teachta Dála) or Q18043391 (senator of Ireland) with P569/P570 resolved 75 of 99 names in one query; Wikidata's and Wikipedia's search APIs rate-limited (HTTP 429) after a handful of calls in R015, so prefer one SPARQL query with a `VALUES` list of labels.

## 4. Other official records

- Revenue Commissioners: yield and number of payers of the 1975-78 wealth tax (statistical reports of the Revenue Commissioners, 1976-1979), not read.
- Commission on Taxation and Welfare report (2022) and Tax Strategy Group papers on capital taxes (gov.ie, annual), not read in this run.
- Parliamentary questions to the Minister for Finance about a wealth tax are frequent (written answers, `/v1/questions`); they are requests for figures, not support.
- Committee of Public Accounts and the Joint Committee on Finance hear witnesses (ICTU, NERI, TASC, Oxfam) who have argued for a wealth tax; committee debates are under `debateRecord/<committee code>/` in the same XML format.

## 5. Access notes

- Works by script: `api.oireachtas.ie` (JSON), `data.oireachtas.ie` (XML and PDF, throttled), `irishstatutebook.ie`.
- Blocked: `www.oireachtas.ie` pages and search (AWS WAF CAPTCHA, also in a real browser on 2026-12-10). The 2023 Seanad PDF cited in E00044 is on `data.oireachtas.ie` and readable.
- `wtdb.py checkquotes` should cite the `data.oireachtas.ie` XML (it can fetch it), not `www.oireachtas.ie` pages.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-20 | R012 | Finance Bill divisions 2019-2026, both Houses; Dáil 2021-12-02 vote_137; Seanad 2019-12-03 vote_5; Seanad 2023-12-12 | 54 vote rows; 2023 rec. 3 had no division; 2022 am. 17 withdrawn | 2010-2018 |
| 2026-12-10 | R015 | Wealth Tax Bill 1975: API record, Act and Finance Act 1978 s.38, 34 divisions listed, Tá lists of 2nd stage and passage in both Houses read. 2,797 house debate sections 2010-2026 (titles with Finance Bill, Budget, Financial Resolution, Social Welfare, motion, Private Members; at least 5 speeches) scanned in full for the search terms: 208 mention a wealth tax, 418 passages read. Read in full: Seanad 10 and 11 Dec 2015 (Finance Bill 2015), Dáil 22 Nov 2016 and vote_107, Dáil 23 Nov 2017, Dáil 19-20 Nov 2019, Seanad 7 and 13 Dec 2022, Seanad 6 Nov 2024, High Pay and Wealth Commission Bill 2014 2nd stage | 99 exclusions for 1975 Tá voters (89 deceased, 10 pre_2010_only); 26 new actors; 49 evidence rows (26 Tá votes on vote_107, 7 motions or seconding, 16 speeches); 6 near-miss exclusions; 26 documents | 1975 debate texts not read in full; amendment-list PDFs not opened; committee debates and written answers not scanned; sections with fewer than 5 speeches or other titles not scanned |

Never write "no roll call" or "no statements" in the register's area profile unless this table shows the relevant sittings were read.

## 7. Known gaps and next steps

- Committee debates (Select Committee on Finance, Finance Bill committee stage held in select committee from 2011 on) are not in the house sections scanned here: list them with `/v1/debates?chamber_type=committee` and scan.
- Speeches in budget and Finance Bill debates that name a wealth tax (found by the scan) are statement evidence for a later harvest run; this run took only movers, votes and speakers on the wealth-tax amendments themselves.
- 1975: read the second-stage debate (5, 6, 12 Mar 1975) for the story; nobody from it can be evidence.
