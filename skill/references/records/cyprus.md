# Cyprus: where the official record is and how to read it

Written in run R007 (2026-12-16) by reading the House of Representatives' site in a real browser. parliament.cy answers 403 to scripts; that was not worked around. In a normal browser it loads without a challenge.

Key facts: **no net wealth tax bill or motion was found**, and **no vote record and no verbatim plenary minutes were found online**. What AKEL tabled in December 2025 is a property tax and an annual company fee. The register's Cyprus evidence is statements, one speech and European Parliament votes.

## 1. Bills, motions and proposals

**Local terms:** `φόρος πλούτου`, `φορολόγηση του πλούτου`, `φορολογία πλούτου`, `συσσωρευμένος πλούτος`, `υπερπλούσιοι`, `φόρος μεγάλης περιουσίας`. `Φόρος ακίνητης ιδιοκτησίας` (property tax), `έκτακτη εισφορά για την άμυνα` and the 2013 deposit haircut are not wealth taxes.

- **Tabled bills and documents:** `parliament.cy/el/νομοθετικό-έργο/κατάθεση-νομοσχεδίων-και-εγγράφων`, one list per year from 2020 and one page per sitting. Not searched yet.
- **Committee reports** (the best route to a bill): `.../νομοθετικό-έργο/εκθέσεις-κοινοβουλευτικών-επιτροπών` > session > "Κυκλοφόρησαν στην Ολομέλεια DD/MM/YYYY". PDFs with a text layer under `/images/media/redirectfile/`. A report names who tabled the bill ("εκ μέρους της κοινοβουλευτικής ομάδας ..."), summarises the explanatory memorandum, lists who was heard and records positions **by party group**, never by member. Those present are listed; a presence is not support.
- **Pending topics and pending bills:** `.../εκκρεμούντα-θέματα` and `.../εκκρεμούντα-σχέδια-νόμου`, by committee. Items lapse with each House.
- **Site search** (`/el/search-results`, the magnifier in the menu bar): finds news items and speaker statements, not bill texts. It matches the exact phrase, the result list takes about 20 seconds to appear (scroll to it), and **paging loses the query** (page 2 lists the whole site), so use narrow phrases and read page 1.
- **Government side:** Ministry of Finance replies are reported in the committee reports. The University of Cyprus Economics Research Centre's recommendations (cited for both 2025 bills) were not located.

## 2. Debates and votes

- **Plenary minutes:** not found online. Ask the House, or try its digital library (not tried).
- **Committee minutes:** only the reports are published.
- **Roll calls:** none found. Outcomes are reported by the press by party group. There is **no** project decision to apply a party-group vote to members here.
- **Speeches:** the House publishes news items on members' speeches at international assemblies (PACE, COSAC). These are its own account, in indirect speech.

## 3. Members, parties, seats

- Members: `parliament.cy/el/members-of-the-house`; former members: `/el/general-information/former-members-of-the-house-1960-2016`. Not read by this run; no adapter in `seats.py`.
- 56 seats; elected 24 May 2026.

## 4. Other official records

European Parliament roll calls hold the named votes by Cypriot members (already harvested: R003, R005). PACE publishes members' speeches (`pace.coe.int/members/activities/<id>/speeches`).

## 5. Access notes

- Scripts and `curl`: 403. Do not work around it. Use a real browser; PDFs open in its viewer and are read on screen.
- `dialogos.com.cy` (AKEL's outlet) and `akel.org.cy` answer plain requests. They report speeches, often indirectly, and are party sources.
- `checkquotes` cannot verify quotes from parliament.cy pages; they were read on screen.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-16 | R007 | Committee reports on both AKEL bills (in full) and on the tax reform bills (pp. 1, 23-27 of 27); site search for four phrases (first page of each); two House news items; six AKEL outlet articles | 3 new people, 5 evidence rows; no wealth tax bill, motion or named vote found | Verbatim minutes; yearly lists of tabled bills; search pages after the first; 2011-2019 committee reports; members' written questions |

Never write "no statements" for the House: its speeches are not online in full.

## 7. Known gaps and next steps

1. Get the minutes of 22 December 2025.
2. Go through the yearly lists of tabled bills for `πλούτ`.
3. Committee reports of 2011 to 2013 (the crisis years).
4. PACE speeches of Cypriot delegates; AKEL, Greens and EDEK programmes of 2026.
