# Iceland: where the official record is and how to read it

Written in run R008 (2026-12-10, official record of the *auðlegðarskattur*, issue #399). Country material for the story and seats: `data/iceland/area_profile.md`. This file answers one question: **where is everything the Alþingi and the government have put on record about wealth taxation, and how do I get all of it?** Nothing here is a source for a claim in the register; the register's own sources are.

Iceland had a general net wealth tax (*eignarskattur*) until it was abolished from 31 Dec 2005 (bill 131/400). After the 2008 crash the Social Democratic Alliance / Left-Green government brought in a temporary net wealth tax, the *auðlegðarskattur*, as a transitional provision (*ákvæði til bráðabirgða XXXIII*) of the Income Tax Act no. 90/2003:

| Year | Session / case | Bill and law | What it did to the wealth tax |
|---|---|---|---|
| Dec 2009 | 138th, mál 256 *tekjuöflun ríkisins* | þskj. 292, law 128/2009 | Introduced it: 1.25% on net wealth above ISK 90m (single) / 120m (couples), assessment years 2010-2012; committee amendment extended it to 2013 |
| Dec 2010 | 139th, mál 200 *ráðstafanir í ríkisfjármálum* | þskj. 217, law 164/2010 | Raised to 1.5%, thresholds cut to ISK 75m / 100m (provision XXXIX) |
| June 2011 | 139th, mál 824 *ráðstafanir í ríkisfjármálum* | þskj. 1465, law 73/2011 | Technical: valuation of company shares for 2012 (provision XLVI) |
| Dec 2011 | 140th, mál 195 *ráðstafanir í ríkisfjármálum* | þskj. 200, law 164/2011 | Extended to 2014 (bill: 2015) and added a 2% bracket above ISK 150m / 200m |
| Dec 2013 | 143rd, mál 2 *tekjuaðgerðir fjárlagafrumvarps 2014* | Opposition amendment þskj. 395 item 2 | Steingrímur J. Sigfússon's amendment to extend it one more year with a housing allowance; rejected 7-37-15. The tax lapsed after the 2014 assessment |

No bill to reinstate it has been filed since (all session lists 144-158 checked by title and subject for *auðlegð*, *stóreign*, *eignarskatt*). After 2014 the wealth tax appears only in written questions (*fyrirspurnir*) asking what it would have raised: 138/698, 140/459, 140/483, 141/525, 143/562, 145/809, 154/876, 154/978. Those are requests for figures, not support (see exclusion X0001).

## 1. Bills, motions and proposals

- **Use the XML service, not the web pages.** Every HTML page under `althingi.is/altext/...` (documents, speeches, member CVs) and the PDFs return a Cloudflare "verifying that the request comes from a browser" challenge (HTTP 403) to scripts. The site's own `https://www.althingi.is/llms.txt` points automated clients to the XML service at `https://www.althingi.is/altext/xml/`, which is open (HTTP 200, no key). Send a descriptive User-Agent and do not refetch.
  - All cases of a session: `https://www.althingi.is/altext/xml/thingmalalisti/?lthing=138` (`<málsheiti>`, `<efnisgreining>`, `<málstegund>`).
  - One case with its documents, every vote and every speech: `https://www.althingi.is/altext/xml/thingmalalisti/thingmal/?lthing=138&malnr=256`. Votes carry `<tegund>` (`Þskj.` = an article of the bill, `Brtt.` = an amendment, `Frv.` = the whole bill) and `<nánar>` (which article or amendment item, e.g. `25. gr.`, `7`, `10. gr. (verður 14. gr.), a-liður, svo breytt,`).
  - One document's metadata and sponsors (*flutningsmenn*): `https://www.althingi.is/altext/xml/thingskjol/thingskjal/?lthing=143&skjalnr=395`. **The XML does not contain the document text**; that is only in the HTML/PDF (`/altext/<session>/s/<4-digit nr>.html`, `/altext/pdf/<session>/s/<nr>.pdf`).
- **Reading document text**: open the HTML in a real browser (Claude in Chrome passed the challenge without any CAPTCHA) and read it with `get_page_text`, one document per navigation. Scripted `fetch()` loops inside the browser and scripted Wayback downloads were both refused by this session's permission check, so do not plan on bulk download. Earlier runs (R006) read Wayback copies of a few documents. Each document page lists all other documents of the case with type and first signer ("Veldu önnur skjöl málsins").
- **Document types** (`skjalategund`): `stjórnarfrumvarp` (government bill), `nefndarálit` (committee report; majority = *meiri hluti*, minorities = *1./2./3. minni hluti*), `nál. með frávt.` (report proposing dismissal), `breytingartillaga` (amendment sheet; the committee's sponsors are listed in brackets by initials, e.g. "(HHj, LMós, MSch, ÖJ, SII)", and the report it accompanies is signed in full at the end), `frumvarp eftir 2. umræðu`, `lög (samhlj.)` / `lög í heild` (the law as passed).
- **Search terms (Icelandic)**: `auðlegðarskattur` (all cases: *auðlegðarskatt*, *auðlegðarskatts*, *auðlegðarskattsstofn*), `eignarskattur` / `eignaskattur` (the pre-2006 tax and the general word), `stóreignaskattur` (used by Samfylkingin and unions since 2016 for a new wealth tax), `skattur á hreina eign`, `fríeignarmark` (exemption threshold), `ákvæði til bráðabirgða XXXIII` (the provision itself). Look-alikes to exclude: `fasteignaskattur` (municipal property tax), `erfðafjárskattur` (inheritance tax), `auðlindagjald` / `auðlindaskattur` (resource rent), `auðlegð` in its plain sense (wealth, e.g. "auðlegð þjóðarinnar").
- **Government proposals**: the bills above carry the finance ministry's reasoning in the *athugasemdir* after the articles (e.g. 138/292, section "Auðlegðarskattur": 1,400 couples held a quarter of net wealth). Ministry figures on payers and yield are in the answers to the written questions listed above.

## 2. Debates and votes

- **Speeches**: listed per case in the case XML (`<ræður>`, with speaker id, start time, type: `flutningsræða`, `ræða`, `andsvar`, `grein fyrir atkvæði`). Each speech's text is open XML at `http://www.althingi.is/xml/<session>/raedur/rad<YYYYMMDDTHHMMSS>.xml` (paragraphs in `<mgr>`); the human page is `https://www.althingi.is/altext/raeda/<session>/rad<timestamp>.html` (challenged for scripts). Speeches by member: `https://www.althingi.is/altext/xml/thingmenn/thingmadur/raedur/?nr=<id>`. Speaker labels on the page: name, then "(Sf)", "(VG)" etc.; ministers as "fjármálaráðherra (Steingrímur J. Sigfússon)".
- **Roll calls**: nearly every vote on an article or amendment is taken on the electronic system and published per member: `https://www.althingi.is/altext/xml/atkvaedagreidslur/atkvaedagreidsla/?numer=<id>`. Each member's line is `<þingmaður id=…><nafn>…</nafn><atkvæði>já | nei | greiðir ekki atkvæði | fjarverandi | boðaði fjarvist</atkvæði>`. Quote the `<nafn>` as printed. A vote decided by "yfirlýsing forseta" (the Speaker's declaration) has no names.
- **Article-by-article votes**: the Alþingi votes each article (or group of articles) and each amendment item of a bill separately at the end of the 2nd reading, then the whole bill at the 3rd. **The wealth tax was never its own article**: in each bill it was one lettered sub-item of an article that bundled several unrelated transitional provisions. So:
  - 2009 (138/256): art. 25 held four provisions (fishermen's allowance phase-out, child benefit offsetting, interest relief, and d. XXXIII = auðlegðarskattur). The vote on art. 25 (41846) is a block. **Amendment 529 item 7 (vote 41845, 21 Dec 2009, 29-20-4) changed only d-lið XXXIII** (extended the tax to 2013 and reworked share valuation): a wealth-tax-only vote.
  - 2010 (139/200): art. 6 held three provisions, b. (II) = rate rise; amendment 567 item 3 touched only a. and c. Votes 43744-43746 are blocks. No wealth-tax-only vote.
  - 2011 (140/195): art. 10 held three provisions, but **art. 10 a-liður (I) (the extension and 2% bracket) was voted separately (vote 45960, 15 Dec 2011, 28-14-14)**: wealth-tax-only. Amendment 515 item 7.a (vote 45958) shortened the extension from 2015 to 2014; read as a change of term, not support or opposition. Arts 8-9 (votes 45954, 45956) are technical adjustments to the earlier provisions.
  - 2013 (143/2): **amendment 395 item 2 (vote 49497, 19 Dec 2013, 7-37-15)** was only the extension of XXXIII.
  - Whole-bill votes (41878, 43872, 46113) and votes on bundled articles stay out.
  - **The register starts in 2010.** The December 2009 vote and debate (case 138/256) cannot be evidence. Yes voters of 41845 who have nothing from 2010 on are recorded in `exclusions.csv` as `pre_2010_only`, so a later run can add them if it finds a later statement.
- **No party-group votes**: everything substantive was recorded per member. The Netherlands party-fraction rule does not arise.

## 3. Members, parties, seats

- Members of a session: `https://www.althingi.is/altext/xml/thingmenn/?lthing=<nr>`; one member: `…/thingmenn/thingmadur/?nr=<id>` (name, birth date only; **no death date**), terms and party group per period: `…/thingmadur/thingseta/?nr=<id>` (`<þingflokkur>`, `<tegund>` *þingmaður* or *varamaður*, `<inn>`/`<út>`), CV: `…/thingmadur/lifshlaup/?nr=<id>` (often empty for substitutes).
- Living check: the Alþingi data does not record deaths. Use Wikidata (P570): a SPARQL query on the Icelandic labels resolved 37 of 41 names; search the rest by full name (e.g. "Ásta Ragnheiður Jóhannesdóttir", "Ólína Þorvarðardóttir", "Logi Már Einarsson").
- Substitutes (*varamenn*) vote like members; check whether they are still public figures before adding.

## 4. Other official records

- Ríkisskattstjóri (Iceland Revenue and Customs) publishes assessment releases with the number of payers and yield each year 2010-2014 (read in R006 for the story).
- Ministry answers to written questions give yearly yields and what the 2013 rules would raise later (M0003-M0006).
- No court ruling on the auðlegðarskattur's constitutionality was found in this run (the 2021 Vísir article in X0003 discusses Hæstiréttur precedent). Not searched: haestirettur.is.

## 5. Access notes

- Works by script: everything under `/altext/xml/` and the speech XML under `/xml/<session>/raedur/`.
- Needs a browser: document HTML and PDF, member CV pages. Claude in Chrome, one page at a time, worked.
- Refused in this run: bulk Wayback downloads and scripted in-browser fetch loops (permission check). Plan for page-by-page reading.
- `wtdb.py checkquotes` cannot fetch althingi.is HTML; vote rows cite the open XML vote endpoint, which it can fetch.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-11-09 | R006 | 131/400, 138/292 (wealth-tax parts), answers 140/1294, 142/97, 145/1830, 154/2266, vote 49497, Bjarni Benediktsson 2013 speeches | Story sources; no supporters | Committee reports and article votes |
| 2026-12-10 | R008 | 138/256: bill 292, reports 516, 520, 528, 530, amendment 529, law 580, all 43 votes listed, 159 speeches scanned (22 on the tax); 139/200: bill 217, report 566, amendment 567, 14 votes, speeches scanned; 140/195: bill 200, reports 514, 519, 522, 525, amendment 515, 46 votes listed, speeches scanned; 141/468: bill 602 (no wealth-tax text); 143/2: reports 394, 406, amendments 395, 407, 48 votes listed, 91 speeches scanned (16 on the tax); 137/118: bill 155 (no wealth-tax text); 139/824 votes listed; session lists 137-158 | Wealth-tax-only roll calls 41845 (29 yes; 2009, so pre-2010 exclusions only), 45960 (28 yes), 49497 (7 yes). 28 new actors, 37 evidence rows (33 vote rows, 4 speeches), 10 exclusions, 28 documents | Not opened: 139/570, 572, 576, 657; 140/520, 564, 579, 591, 592, 594, 608; 141 amendments 811-856 (bill 602 has no wealth-tax text, so they are unlikely to); 143/386, 387, 405, 447, 470; 139/824 documents (technical change); written questions' answers other than M0003-M0006 |

Never write "no roll call" or "no statements" in the register's area profile unless this table shows the relevant sittings were read.

## 7. Known gaps and next steps

- Read the remaining committee documents listed above in a browser, starting with 140/591 and 594 (3rd reading, 2011).
- Speeches in the 2011 and 2013 debates beyond the cases above (e.g. budget debates, *sérstakar umræður* on taxes such as 138 "skattatillögur ríkisstjórnarinnar") may hold more defences of the tax.
- Post-2014 debates where MPs call for a new *stóreignaskattur* (Samfylkingin, Píratar, Sósíalistar, Flokkur fólksins): search speeches by day or member for `stóreignaskatt` and `auðlegðarskatt` from session 144 on.
