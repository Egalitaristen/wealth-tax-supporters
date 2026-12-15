# Slovakia: where the official record is and how to read it

Written in run R012 (2026-12-15). **The National Council's record (nrsr.sk) could not be read: the site blocks scripts and the in-app browser, and the block was not bypassed.** Everything below says what was tried, what is known about the record from the site's own links, and what a person with an ordinary browser should read. No supporter was added from the Slovak record in this run.

## 1. Bills, motions and proposals

- **Register of bills (tlače):** the National Council's site `https://www.nrsr.sk/web/` (sections *Národná rada → Zákony → Legislatívny proces*, *Tlače*). Not reachable for scripts (section 5). Untested, from the site's usual structure: a bill page lists the submitter (*predkladateľ*), the readings, the committee reports and the vote of each reading.
- **Search terms (Slovak):** `daň z majetku`, `majetková daň`, `daň z bohatstva`, `daň z čistého majetku`, `zdanenie bohatstva`, `zdanenie superbohatých`, `milionárska daň` (in Slovakia this is the income surcharge, not a wealth tax), `progresívne zdanenie majetku`. Property tax (*daň z nehnuteľností*) is out.
- **Sponsors:** the printed front page of a bill (*návrh poslancov*) names the submitting members.
- **Government proposals:** `https://rokovania.gov.sk/` (Government Office portal: materials submitted to the cabinet and its resolutions) answers scripts with HTTP 200 and no bot check, but its search is a form application and was not driven. Draft laws in the legislative process are also on `https://www.slov-lex.sk/` (a script application; the page served to a script is empty). The 2023–2025 consolidation packages (income tax band, VAT, bank levy, financial transaction tax) are not wealth taxes.

## 2. Debates and votes

- **Votes (hlasovania):** `https://www.nrsr.sk/web/` → *Schôdze → Hlasovanie*; per-member results are published per vote. How votes are numbered, and the vote-search page, could not be tested.
- **Stenographic record (rozpravy, stenozáznam):** the site's *Schôdze* section, one record per sitting day with speaker labels. Not tested.
- **Votes by club only:** none expected; per-member votes are standard in the Slovak Council.

## 3. Members, parties, seats

- The member list is on nrsr.sk (*Poslanci*). Not reachable. `data/slovakia` has no sitting national member; its seat chart is built from archived club totals (`area_profile.md`).

## 4. Other official records

- Ministry of Finance, its Institute for Financial Policy and the Council for Budget Responsibility: not searched.
- Constitutional Court: not searched.

## 5. Access notes

Tested 2026-12-15:

- `curl` with a browser User-Agent to `https://www.nrsr.sk/web/`, to a vote search URL and to a document download URL: HTTP 200 with a **"Bot Detection – please wait while we check if you are a human"** page (a 30-second refresh), or 302 loops. `data.nrsr.sk` did not connect. The site runs BunkerWeb; `https://www.nrsr.sk/robots.txt` disallows a long list of AI and crawler user agents.
- The in-app browser pane opened `https://www.nrsr.sk/web/` and received **HTTP 403 Forbidden** (nginx).
- Not tried, on purpose: a mirror, a cache, a reader proxy, a third-party copy of the votes (the rules forbid them); the user's own Chrome (the site's policy is aimed at automated agents; a person should do this reading).
- What works instead: news (Pravda, SITA, TASR, noviny.sk) for what a bill proposed, and howtheyvote.eu for European Parliament votes (already used in the register).

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-15 | R012 | None from nrsr.sk (blocked). Four documents tracked in `documents.csv` as unread: the roll calls, the stenographic record, the bills list, the government materials portal | 0 rows | The whole National Council record 2010–2026 |

Never write "no roll call" or "no statements" for Slovakia: the record was not read.

## 7. Known gaps and next steps

1. A person with an ordinary browser reads nrsr.sk: search the stenographic records and the bills list for the terms in section 1 for the terms 2010–2012, 2012–2016, 2016–2020, 2020–2023, 2023–2027, and sends the passages (speaker, date, URL, verbatim text) to the register.
2. Ask the National Council's information office (`nrsr.sk` contact) whether the votes and records are offered as open data to a registered researcher.
3. Open `rokovania.gov.sk` and search the cabinet materials for a Finance Ministry analysis of a wealth tax.
4. Read the programmes and press of Progresívne Slovensko, SaS, Hlas-SD, Smer-SD and Demokrati for wealth-tax statements by sitting MPs (open lead D0001).
