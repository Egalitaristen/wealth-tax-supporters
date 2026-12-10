# Romania: where the official record is and how to read it

Written in run R021 (2026-12-10) for issue #383, by reading the whole official record of the two wealth-tax bills, L361/2010 and L299/2025, on the Senate and Chamber of Deputies sites. Every URL and method below was tested on that date. Documents are tracked in `data/romania/documents.csv` (M0001-M0035).

Key facts for Romania: two chambers, the Senat (136 seats, `senat.ro`) and the Camera Deputaților (330 seats, `cdep.ro`). A bill goes to a "first chamber" (prima Cameră sesizată) and then to the deciding chamber; both files link each other. **Plenary votes are electronic and named in both chambers**, and both publish the per-member list. Neither wealth-tax bill was ever adopted. Romania has no tax on net wealth; the "impozit pe clădiri" and "impozitul special pe bunurile imobile și mobile de valoare mare" (luxury property tax, Title X¹ of the Fiscal Code, per the Legislative Council's 2025 opinion) are property taxes and do not count.

## 1. Bills, motions and proposals

**Local terms** (Romanian; documents use both ş/ţ with cedilla and ș/ț with comma, so search both): `impozit pe avere`, `impozitul anual asupra averii`, `impozitul pe marile averi`, `impozitarea marilor averi`, `marilor averi`, `impozit de solidaritate`, `avere netă`, `taxarea averii`. Read context: `impozitele pe venit și pe avere` in a title is a **double-tax treaty**; `declararea și controlul averii` is the asset-declaration law for officials; `averi ilicite` is confiscation of unexplained wealth. None of these count.

**Senate register (Legis)**, from 1990:
- Bill page: `https://www.senat.ro/Legis/Lista.aspx?cod=<n>` (L361/2010 = cod 14973, L299/2025 = cod 26923), or by number: `https://www.senat.ro/legis/lista.aspx?nr_cls=L361&an_cls=2010`. Static HTML, scripts get 200 with a browser User-Agent. Shows initiators with party ("Surupăceanu Mugurel - deputat PSD"), the Legislative Council opinion number, status, the full procedure timeline, and links to every document.
- Documents: `https://www.senat.ro/legis/PDF/<yyyy>/<yy>L<n><code>.PDF?nocache=true`, where the code is `AD` (covering letter), `FG` (forma inițiatorului, the bill text), `EM` (expunere de motive; for L299/2025 it ends with the **signature table**, tabel semnături), `LG` (Consiliul Legislativ opinion), `PV` (Government view), `ES` (Economic and Social Council), `CC` (Competition Council), `CA<n>` (opinion of Senate committee n), `CR` (committee report), `AA` / `AM` (letters on rejection and transmission). **Pre-2015 PDFs are scans** (OCR needed, section 5); recent ones have a text layer, though the 2025 bill PDFs were OCRed by the Senate and have garbled words.
- Keyword search on Legis is an ASP.NET form (postback); use the Chamber's search instead (below), which also lists bills that started in the Senate.
- The Senate's public consultation ("Opinii trimise (n)") sits behind a postback link on the bill page.

**Chamber of Deputies file (proiecte)**, from 1996:
- `https://www.cdep.ro/ords/pls/proiecte/upl_pck2015.proiect?nr=<n>&an=<yyyy>` (PL-x 580/2010, PL-x 378/2025). Static HTML. Copies of the Senate documents under `https://www.cdep.ro/proiecte/<yyyy>/<hundreds>/<tens>/<units>/<code><n>.pdf` (`em`, `pl`, `cl`, `pvg`, `ces`, `cconc`, `in`, `as`), Chamber committee opinions `https://www.cdep.ro/comisii/<committee>/pdf/<yyyy>/av<n>.pdf` and reports `.../buget/pdf/<yyyy>/rp<n>_<yy>.pdf` (supplementary report `rs`). Links to the plenary stenograms and to the named vote ("rezultat vot").
- **Title search works by script**: `https://www.cdep.ro/ords/pls/proiecte/upl_pck2015.lista?cam=2&sir=<term>` (GET; `sir` searches bill titles in both chambers' registers). On 2026-12-10, `sir=averii` and `sir=marilor averi` returned only PL-x 580/2010 and PL-x 378/2025 as wealth-tax bills; the rest were asset-declaration and unexplained-wealth bills. Title search misses a wealth tax hidden inside a Fiscal Code amendment: search `cod fiscal` bills by year and read their texts if a party claimed such a proposal.

**Sponsors:** the initiators are listed on both bill pages; the signed list is the last page of the explanatory memorandum (L299/2025: six handwritten entries, matching the six initiators) or the covering letter. A bill signed by a whole group lists every signer ("6 deputati+senatori, din care: ...").

**Known wealth-tax bills:**
- **L361/2010 / PL-x 580/2010**, Propunere legislativă pentru instituirea impozitului anual asupra averii (Mugurel Surupăceanu, PSD): 0.5% a year above EUR 500,000 on assets and income, debts deducted, financial placements exempt. Rejected by the Senate on 11 October 2010 and definitively by the Chamber on 5 March 2013.
- **L299/2025 / PL-x 378/2025**, Legea solidarității naționale – Legea impozitării marilor afaceri și averi (Fodoca, Albu, Coarnă, Csillag, Groza, Pîclișan, all unaffiliated): a bundle of a 1-3% tax on turnover above EUR 10m, 5% on oil companies, a 90% tax on pensions above 11 minimum wages, family deductions, offshore-oil changes and a new Title XI "Impozitul pe marile averi" (1%, 2%, 3% a year on total wealth above EUR 10m, 100m, 1bn). Rejected by the Senate on 6 October 2025; rejection reports in the Chamber on 10 March 2026; Chamber plenary not held by 10 December 2026.
- UNPR proposals of 2012 and 2015 on luxury assets reported in the press were not found by title in either register (section 7).

**Government proposals:** the Government's view (punct de vedere) on every private bill is linked on the bill page (`PV` / `pvg`). The Ministry of Finance consults on Fiscal Code changes at `mfinante.gov.ro` (transparență decizională); not searched.

## 2. Debates and votes

- **Senate stenograms**: one PDF per sitting, `https://www.senat.ro/PAGINI/Stenograme/Stenograme<yyyy>/<yy>.<mm>.<dd>.PDF` in 2010 and `https://www.senat.ro/PAGINI/Stenograme/Stenograme_<yyyy>/Plen/<yy>.<mm>.<dd>.pdf` in 2025 (the pattern changed in between: take the link from the calendar). The calendar `https://www.senat.ro/stenogramecalendar.aspx?Plen=1` lists the files: it is an ASP.NET page, so in a browser set the year box and click the hidden "Update" button (or `document.querySelector('input[type=text]').value='2025'` and click it from the console), then read the link list. The PDFs have a text layer (`pdftotext -enc UTF-8`). Speaker labels: `Domnul Mircea-Dan Geoană:`; the presiding officer names the item ("La punctul 7 din ordinea de zi...") and announces each vote result. In the Senate a bill is debated on one day and voted ("vot final") on a later day: read both sittings.
- **Senate named votes**: `https://www.senat.ro/VoturiPlenDetaliu.aspx?AppID=<guid>&Cod=<cod>&Data=<yyyy-mm-dd>` (linked as "rezultat vot" on the bill page). HTML table, one row per senator: name in capitals, given name, group, an X under Pentru / Contra / Abţineri / Prezent - Nu au votat, and "vot electronic" or "vot cu tablete". The heading says what was voted ("vot final" or "vot final (respingere)"). **Check the stenogram for what the vote was on.** On 11 October 2010 the rejection report failed (58 for, below the organic-law majority) and the Senate then voted on the bill itself (13 for): the page says only "vot final". In 2025 the Senate voted once on the rejection report ("vot final (respingere)"), so Pentru = for rejecting. Totals on the vote page and in the stenogram can differ by one or two (L299/2025: 87-35-2 on the page, 88-36-3 announced).
- **Chamber stenograms**: `https://www.cdep.ro/ords/pls/steno/steno2015.stenograma?ids=<sitting>&idm=<item>` (HTML, one page per agenda item, linked from the bill file). Speaker labels: `Domnul Constantin Dascălu:`. Debate (dezbatere) and the final-vote session (vot final, usually the following Tuesday) are separate items: the vote is under "Supunerea la votul final".
- **Chamber named votes**: `https://www.cdep.ro/ords/pls/steno/evot2015.Nominal?idv=<n>` (HTML: per-group totals and a numbered list "Adam Luminiţa-Pachel | ND | NU" with DA / NU / AB) and the same list as XML: `https://www.cdep.ro/ords/pls/steno/evot2015.xml?par1=2&par2=<n>` (encoding ISO-8859-2; fields NUME, PRENUME, GRUP, VOT). The header says the subject ("Vot final / Respingere / PL 580/2010"). **The group column uses the site's own codes, not the party name at the time**: in the 2013 vote "ND" was printed for members who were in the PP-DD group that day. Check the member page (`structura2015.mp?idm=<n>&cam=2&leg=<year>`, linked from each name), which gives every group and party with dates.
- **Votes on rejection reports**: in both chambers a bill with a negative report is usually voted as "respingere" (DA / Pentru = reject). In R021 a NU (or Contra) on rejecting a bill **whose only content is the wealth tax** was recorded as a vote for the tax, by analogy with a No on deleting a wealth-tax article (`source-playbook.md`, Official gazettes 4): 28 rows from the Chamber vote of 5 March 2013 (H0008). The maintainer confirmed this reading on 2026-12-10.
- **Block and package votes**: a bill is voted as a whole; amendments are voted in committee and listed in the report annexes. L299/2025 bundles the wealth tax with company, oil and pension taxes, so a vote against its rejection is a block vote and gives no rows (35 Contra in the Senate on 6 October 2025, among them initiator Fodoca, who already has a sponsorship row).
- **Committees** vote by majority without names ("cu majoritate de voturi (4 voturi împotrivă și 2 abțineri)"); no per-member committee votes were found.
- No show-of-hands group votes on a wealth tax were seen.

## 3. Members, parties, seats

- Both chambers' member lists are on cdep.ro: `https://www.cdep.ro/ords/pls/parlam/structura2015.de?idl=1&cam=<1 Senate|2 Chamber>&leg=<first year of term>` (terms 1990, 1992, ..., 2008, 2012, 2016, 2020, 2024). Member pages `structura2015.mp?idm=<n>&cam=<c>&leg=<year>`; `idm` is the `member_ref` in `positions.csv`. Pages give constituency, party (formațiunea politică) and group with dates, and committee seats. A 2024 list was read for `seats.csv` (B0001, B0002).
- Wikidata covers most members of 2008-2016 (descriptions "politician român"); several common names are ambiguous (Gheorghe Pop, Ion Rotaru, Răzvan Rotaru): check the Romanian Wikipedia page or the legislature before taking a QID. Elena Mitrea (senator 2008-2012) has no item.
- For deaths, Wikidata P570 and Romanian Wikipedia "Decese în" categories; a 2014 stiripesurse.ro piece lists PP-DD members who died after 2012 (none of the 2013 voters).

## 4. Other official records

- Opinions linked on each bill page: Consiliul Legislativ (legal drafting), Consiliul Economic și Social (CES, social partners), Consiliul Concurenței, Consiliul Fiscal (requested for L299/2025, not linked), and the Government's view. They give the institutional position, not supporter rows.
- Monitorul Oficial (laws, no wealth tax ever adopted), the Constitutional Court (no ruling on a wealth tax found), ANAF statistics, county and municipal councils: not searched.

## 5. Access notes

- `senat.ro` and `cdep.ro` HTML pages, bill PDFs, stenograms and vote pages all answered 200 to `curl` with a browser User-Agent; no captcha, no rate limit seen. Only the Senate stenogram calendar and Legis keyword search need a browser (ASP.NET postbacks).
- Scans: all L361/2010 documents from the Senate and the Chamber's copies (`em580`, `pl580`, `cl580`, `pvg580`) have no text layer. OCR with PyMuPDF at 250 dpi and Tesseract `-l ron` reads them well. The 2025 Senate PDFs have a poor OCR text layer already (letters swapped); the Chamber's copies of the same documents (`em472`, `pl472`) read better.
- Chamber committee reports and opinions after 2010 and both chambers' stenograms are text.
- Language: Romanian only; quote in Romanian (`quote_lang` `ro`).

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-10-31 | R002, R003 | Senate bill pages L299/2025 and L361/2010 (initiators only), L299/2025 draft | 6 sponsor rows (L299/2025), 1 sponsor row (Surupăceanu, L361/2010) | Debates and votes |
| 2026-10-31 | R004 | Chamber stenogram of 13 March 2012 (Dascălu) | Lead L0003 | |
| 2026-12-10 | R021 | Both bills in full: L361/2010 text, memorandum, Legislative Council and Government opinions, Senate and Chamber committee reports, Senate stenograms of 6 and 11 Oct 2010, Senate named vote of 11 Oct 2010, Chamber stenograms of 13 Mar, 19 Jun, 25 Sep 2012 and 5 Mar 2013, Chamber named vote of 5 Mar 2013 (idv 9898); L299/2025 text, memorandum and signature table, CES, Competition Council and Legislative Council opinions, Senate committee opinions and joint report, Senate stenogram and named vote of 6 Oct 2025, Government view of 27 Oct 2025, Chamber committee opinions and joint report of 10 Mar 2026 | 41 grade A vote rows (13 Senate Pentru 2010, 28 Chamber NU on rejection 2013), 41 new actors; no new sponsors (L299/2025 signers already in); no speeches for the tax in any sitting; L299/2025 Senate vote is a block vote (no rows) | L299/2025 Chamber plenary (not yet held); Senate public-consultation opinion on L299/2025; Fiscal Council opinion not linked; Senate committee opinions on L361/2010 not linked |

Never write "no roll call" or "no statements" for Romania without this table: both chambers publish named votes.

## 7. Known gaps and next steps

1. **L299/2025 in the Chamber**: when it reaches the plenary, read the stenogram for speeches defending the wealth-tax title (a speech is article-specific; the vote on the bundle is not).
2. **UNPR proposals** (2012 and 2015, reported as a 1% tax on assets above about EUR 450,000, or on luxury property): not found by title; search Fiscal Code bills of 2012-2015 initiated by UNPR members and read their texts to see whether the base is net wealth.
3. Done: the maintainer confirmed the NU-on-rejection reading for H0008 (2026-12-10).
4. Constantin Dascălu (lead L0003): said in 2012 that PDL "supports" such a tax "in a documented way"; his preferred design is still unknown.
5. Not searched: Ministry of Finance consultations, Fiscal Council reports, municipal councils, written questions and political declarations in the Senate ("declarații politice", listed under Controlul parlamentar) that mention `impozit pe avere`.
