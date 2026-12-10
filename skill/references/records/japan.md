# Japan: where the official record is and how to read it

Written in run R023 (2026-12-10, official record of the 富裕税法, issue #390). Bill overviews for the story are on the Resources page (resource backfill, PRs #683 to #688). This file answers one question: **where is everything the National Diet (国会) and the government have put on record about wealth taxation, and how do I get all of it?** Nothing here is a source for a claim in the register; the register's own sources are.

Japan had one general annual net wealth tax, the **富裕税** (*fuyūzei*, "wealth tax"), recommended by the Shoup mission as a complement to the income tax, whose top rate was cut to 55% at the same time:

| Year | Diet / bill | Law | What it did |
|---|---|---|---|
| 1950 | 7th Diet, Cabinet bill (閣法) No. 53, submitted 21 Feb 1950 | 富裕税法, Law No. 174 of 1950, promulgated 11 May 1950 | Annual tax on resident individuals' net wealth above JPY 5m (art. 10), 0.5% rising to 3% above JPY 50m (art. 11), cohabiting relatives aggregated. Passed by the House of Representatives (衆議院) on 14 Mar 1950 and the House of Councillors (参議院) on 29 Apr 1950, unamended |
| 1953 | 15th Diet, Cabinet bill No. 42 | none | First repeal bill; lapsed (未了) at the March 1953 dissolution |
| 1953 | 16th Diet, Cabinet bill No. 33 | 富裕税法を廃止する法律, Law No. 164 of 1953, 1 Aug 1953 | Repealed the tax from the 1953 tax year; the top income tax rate went from 55% to 65% instead. Yield given in committee: JPY 2.75bn a year |

Not the same tax: the **財産税** (財産税法, 1946) was a one-off capital levy of the occupation period. It is outside this guide and pre-2010; record it only as story background.

No bill to bring back a wealth tax turned up in this run: the Diet minutes since 2010 mention none, and the bill databases only go back to 1998 (section 1). The Japanese Communist Party (JCP) campaigns for a new 富裕税 (0.5-3% above JPY 500m) in its manifestos and in Diet speeches.

## 1. Bills, motions and proposals

- **NDL law index (日本法令索引, `https://hourei.ndl.go.jp/`)**: every law and every bill from the 1st Diet (1947), with Cabinet-bill number, submission and passage dates, its history (法令沿革) and a **審議経過** list linking each sitting that dealt with the bill to its minutes page and PDF page range. It is a JavaScript app: query-string URLs such as `#/result?lawName=…` are ignored and `/api/` returns 403 to scripts. Open it in a browser, type the name into the keyword box (キーワードで検索) and read the result with `get_page_text`. The detail page for Law 174/1950 is `https://hourei.ndl.go.jp/#/detail?lawId=0000042568`. Search `富裕税法` gives 9 records (both laws, the cabinet orders, the three bills).
- **Law text, House of Representatives enacted-law database**: `https://www.shugiin.go.jp/internet/itdb_housei.nsf/html/houritsu/<Diet 3 digits><YYYYMMDD><law no. 3 digits>.htm`, e.g. `…/00719500511174.htm` (Law 174/1950) and `…/01619530801164.htm` (Law 164/1953). Shift_JIS HTML; open to scripts (`curl … | iconv -f SHIFT_JIS -t UTF-8`). Covers laws from the 1st Diet on.
- **Bill databases**: the House of Representatives 議案情報 (`https://www.shugiin.go.jp/internet/itdb_gian.nsf/html/gian/menu_all.htm`, then `kaiji<nnn>.htm`) starts at the **142nd Diet (1998)**; `kaiji007.htm` and `kaiji016.htm` return 404. The House of Councillors bill pages `https://www.sangiin.go.jp/japanese/joho1/kousei/gian/<nnn>/gian.htm` worked for 218 and returned 404 for 007, 016 and 130-132. For anything before 1998 use the NDL law index and the minutes. Bill texts of that era are printed in the minutes (the 1950 bill: Shugiin Finance Committee No. 19, PDF pp. 51-59; Sangiin Finance Committee No. 13, PDF pp. 58-66), as scanned PDF only.
- **Search terms (Japanese)**: `富裕税` (the tax; also what parties call a new one), `富裕税法`, `富裕税法案`, `富裕税法を廃止する法律案` (the repeal bill), `富裕税の導入` / `富裕税の創設` / `富裕税 復活` (calls to bring it back), `資産課税` (asset taxation: usually inheritance and gift tax, sometimes a wealth tax; read the context), `富裕層 資産課税`, `超富裕層 課税`, `純資産` (net assets, the base). Returned nothing in the Diet minutes: `純資産税`, `純資産課税`, `富裕者税`. Look-alikes to exclude: `金融所得課税` (tax on financial income, e.g. Kishida's 2021 pledge), `金融資産課税` (often used loosely for the same thing; read the context), `相続税` / `贈与税` (inheritance and gift), `固定資産税` (municipal property tax), `財産税` (the 1946 one-off levy). Pre-1955 minutes use old forms: `なつて` for なって, `觀`, `滿` etc.; the API matches the modern spelling of 富裕税 in those texts.
- **Sponsors**: Cabinet bills (閣法) have no member sponsors. Member bills (衆法 / 参法) list the submitter "<name>君外N名" in the minutes and on the bill page (from 1998). No member bill on a wealth tax was found.
- **Government material**: the finance minister's explanation of the bill (趣旨説明) opens committee consideration (1950: Ikeda Hayato, Shugiin Finance Committee No. 19, 24 Feb 1950). The 1953 repeal reasons and yields were given by the tax bureau director (主税局長) in committee.

## 2. Debates and votes

- **NDL Diet minutes (国会会議録検索システム, `https://kokkai.ndl.go.jp/`)**: every plenary and committee sitting of both houses since the 1st Diet (1947), full text. The **open API** needs no key and is script-friendly (send a User-Agent, pause about 3 s between calls):
  - Speeches matching a term: `https://kokkai.ndl.go.jp/api/speech?any=<term>&from=YYYY-MM-DD&until=YYYY-MM-DD&recordPacking=json&maximumRecords=100&startRecord=<n>` (100 per page; `nextRecordPosition` for the next page; each record has `speaker`, `speakerGroup`, `speakerPosition`, `date`, `nameOfHouse`, `nameOfMeeting`, `issue`, `issueID`, `speechURL`, `speech`). `any=A B` (space) requires both words.
  - Sittings matching a term: `…/api/meeting_list?any=<term>&…` (speech list per sitting, without full text).
  - **A whole sitting**: `…/api/meeting?issueID=<issueID>&recordPacking=json` returns every speech in order, including the attendance list and the vote lines, which a term search misses. Use this for any sitting where a vote was taken.
  - Human links: `https://kokkai.ndl.go.jp/txt/<issueID>` (sitting) and `…/txt/<issueID>/<speechOrder>` (one speech). Cite the speech link.
  - Size: 653 speeches with 富裕税 in 1949-1954 (303 sittings), 564 in 1955-2009, 31 in 2010-2026.
- **Speaker labels**: `○森下政一君` (Sangiin member), `○井上委員` (Shugiin committee member, surname only: take the full name from the API's `speaker` field or the attendance list at the top), `○委員長（木内四郎君）`, `○政府委員（渡辺喜久造君）`, `○参考人` (expert witness, e.g. `○山田参考人`).
- **How votes are recorded**: almost every vote is **起立** (standing) in plenary or **挙手** (show of hands) in committee, and the minutes print only the chair's ruling: `起立多数` / `過半数と認めます` (majority), `起立総員` / `総員起立と認めます` (unanimous). **No names.** The record also shows which parties spoke for and against in the debate (討論), which is party position, not a member's vote. A named ballot (記名投票, white/blue ballots) is rare; the 1950-04-29 Sangiin minutes show one on another bill with totals ("投票総数九十五票…"). Every wealth-tax vote in 1950 and 1953 was by standing or hands:
  - 1950 Shugiin: Finance Committee No. 31 (11 Mar) and plenary No. 26 (14 Mar) voted **eight tax bills as one block** (income tax, wealth tax, inheritance tax, asset revaluation, corporation tax, liquor tax, travel tax, consequential amendments): `起立多数`. Block vote; not evidence for anyone.
  - 1950 Sangiin: Finance Committee No. 43 (27 Apr, hands, majority) and plenary No. 48 (29 Apr, standing, `過半数`) voted the wealth tax bill **on its own**, but without names.
  - 1953 repeal: Shugiin Finance Committee No. 28 (23 Jul) voted it with the sugar excise bill; plenary No. 28 (25 Jul) with two other bills; Sangiin Finance Committee No. 26 (27 Jul) and plenary No. 28 (29 Jul) voted it alone. All `多数` / `過半数`, no names.
- **The House of Councillors now votes by push button** and publishes each member's vote per bill on sangiin.go.jp (投票結果). No wealth-tax bill has been voted on since, so this was not tested.
- **Party-group votes**: the 1950-1953 votes were standing votes with party positions stated in debate. They are not party-fraction votes in the Netherlands sense, and every member of those Diets is now dead, so the question does not arise.

## 3. Members, parties, seats

- Current members: House of Representatives list `https://www.shugiin.go.jp/internet/itdb_annai.nsf/html/statics/syu/<1-10>giin.htm` (Shift_JIS, by kana row; full names with a full-width space, e.g. `大西　健介`), House of Councillors `https://www.sangiin.go.jp/japanese/joho1/kousei/giin/<session>/giin.htm`.
- Historic members and deaths: the Diet sites give no death dates. Wikidata resolves most former members by Japanese label (SPARQL on `rdfs:label "<name>"@ja`, P569/P570). Watch homonyms: 中村正雄 has five Wikidata items; the Socialist councillor of 1950 (1914-2002) is on Japanese Wikipedia as `中村正雄 (政治家)`. 井上良二 has two items (1898-1975 is the 1953 member).
- The API's `speakerGroup` gives the member's Diet group (会派) at the time of the speech; earlier records often leave it empty.

## 4. Other official records

- Ministry of Finance tax bureau (主税局) answers in committee give yields: JPY 2.0bn budgeted for 1950; JPY 2.7-2.75bn a year by 1953.
- Government Tax Commission (税制調査会) reports discuss asset taxation; not read in this run.
- Kanpō (官報) for 1950-1952 and the English Official Gazette are linked from the NDL law index (NDL Digital Collections, images); not opened.
- National Archives of Japan (国立公文書館) hold the signed original of Law 174 (linked from the law index); not opened.

## 5. Access notes

- Works by script: the NDL Diet minutes API and the `txt` pages; the Shugiin enacted-law pages (Shift_JIS); Wikidata SPARQL; Japanese Wikipedia API.
- Needs a browser: the NDL law index (JavaScript app; Claude in Chrome worked, one search at a time). Reading `<a href>` values there with in-page JavaScript was blocked by the extension, so click the links instead.
- Scanned PDF only: bill texts and committee reports printed as annexes (議案, 報告書) in the 1950s minutes.
- `wtdb.py checkquotes` can fetch `kokkai.ndl.go.jp/txt/...` speech links.

## 6. Coverage log

| Date | Run | Documents read (title, number, date) | Result (rows added, votes found) | Not read / open |
|---|---|---|---|---|
| 2026-12-10 | R023 | Law 174/1950 (liability, threshold, rates), Law 164/1953 (full); 1950: Shugiin Finance Committee Nos. 19 (Ikeda's explanation) and 31, Shugiin plenary No. 26, Sangiin Finance Committee No. 43, Sangiin plenary No. 48 (all full sittings); 1953: Shugiin Finance Committee No. 28, Shugiin plenary No. 28, Sangiin Finance Committee No. 26 (repeal part), Sangiin plenary No. 28 (finance-bill part); all 653 speeches with 富裕税 1949-1954 grouped by sitting and keyword-read; all 31 speeches with 富裕税 2010-2026; 65 speeches 2010-2026 for 富裕層 資産課税 / 超富裕層 課税 (25 on asset taxation read) | No named votes (all standing or hands). 3 new supporters from post-2010 speeches (Yamada Hirofumi B, Hattori Ryōichi C, Ōnishi Kensuke C); 9 deceased 1950-53 speakers and 3 post-2010 near-misses as exclusions; 19 documents (M0001-M0019) | 1955-2009 speeches with 富裕税 (564; 30 also with 復活); the 15th Diet repeal bill sittings (Feb-Mar 1953); the 1950 bill and committee reports as PDF; question sessions of 1950 (Shugiin Finance Committee Nos. 20-30, public hearing of 2 Mar; Sangiin Nos. 17, 18, 27-41) beyond keyword hits |

Never write "no roll call" or "no statements" in the register's area profile unless this table shows the relevant sittings were read.

## 7. Known gaps and next steps

- Post-2010 speeches by other words: `富裕層への課税` with `資産`, `ピケティ`, `資産格差`, `金融資産 課税`; prefectural and municipal assembly minutes (each assembly has its own search system; earlier runs used Funabashi, Kasukabe, Niihama).
- 1955-2009 calls to restore the 富裕税: all are pre-2010, so only useful if the same person spoke again from 2010 on.
- House of Councillors push-button vote records, if a wealth-tax bill or amendment is ever voted.
- Tax Commission (税制調査会) reports and minutes on asset taxation.
