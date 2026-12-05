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

## 3. Members, parties, seats

`python skill/scripts/seats.py data/canada` (House and Senate); see the country guide. Former members drop out of the current list.

## 4. Other official records

Not read in this run: committee evidence (including pre-budget consultations of the Finance committee, FINA), e-petitions, written questions, Senate debates, the Quebec National Assembly journal (the May 2025 study motion is harvest H0003).

## 5. Access notes

Plain requests were enough; no browser or PDF scanner was needed. `fetch_page.py` was not used. Vote XML and Hansard XML are 0.25 to 1.1 MB.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-05 | R017 | Vote 22 list; M-43 (43-1, 43-2) and M-68 pages; Journals 27 and 29 (entries on the motion); Debates 027 (matching passages of the supply debate) | 8 speech rows, 2 seconder rows; 27 yeas already held and matching | Debates 027 outside the matching passages; Debates 029 |

## 7. Known gaps and next steps

1. Other debates naming a wealth tax, 2019 to date: scan Hansard XML sitting by sitting, slowly, or search in a browser. Start with NDP opposition days and budget debates.
2. Motion texts of other opposition-day votes in 44-1 and 45-1.
3. FINA pre-budget briefs and testimony.
4. Senate and provincial legislatures.
