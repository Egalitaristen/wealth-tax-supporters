# Area profile — Thailand

First written 2026-10-30 (run R001). Updated 2026-10-30 (run R002) with deep research into macroeconomic institutes, civil service feasibility studies, labor coalitions, and formal exclusions. Expanded 2026-10-30 (run R003) with political party comparative analysis, grassroots social movements, academic inequality pioneers, Fiscal Policy Office feasibility, and comprehensive exclusions. Consolidated 2026-10-30 (run R004) with twin-bill legislative analysis (Survey 305 vs 310), single-asset exclusions (windfall tax, aggregated land tax), and saturation assessment. Expanded 2026-10-31 (run R005) with prominent national leadership (Thanathorn Juangroongruangkit), macroeconomic research leadership (Kasikorn Research Center Managing Director Burin Adulwattana), and comprehensive exclusions (Korn Chatikavanij, Kim Edwards, Supavud Saicheua, Anusorn Tamajai).

## 1. Scope
- Area: Thailand (ราชอาณาจักรไทย / Kingdom of Thailand); unitary constitutional monarchy in Southeast Asia.
- Depth: **Deep / Expanded** (SKILL.md 6.1). Covers national legislative sponsors (Sapha Phuthaen Ratsadon / House of Representatives), political parties, academic economists, think tanks, civil society coalitions, economic media, and formal exclusions.
- Levels of government in scope: National level (Ratthasapha / National Assembly, Khana Ratthamontri / Cabinet). Sub-national levels (76 provinces + Bangkok, and 928 administrative districts / amphoe) are loaded into `geo_units.csv` for geographic localization and mapping; local governments in Thailand (TAOs, PAOs, municipalities) have strictly limited revenue powers and cannot enact wealth taxes.
- Languages to search in: Thai (primary, `th`), English (`en`).
- Date of first run: 2026-10-30 (R001); expansion passes: 2026-10-30 (R002, R003, R004).

## 2. Wealth tax history and live proposals (2010 onwards)
- **Background on Thai Wealth Concentration:** Thailand consistently ranks among the most unequal economies in the world regarding wealth distribution; Credit Suisse Global Wealth Reports indicated that the wealthiest 1% owned over 50% of the total wealth in the country.
- **2012–2015 Initial Fiscal Debates:** During the Yingluck Shinawatra and early military-appointed governments, discussions focused on property taxation. In 2012–2013, Dr. Pan Ananapibut and Dr. Pisit Puapan of the Fiscal Policy Office (Ministry of Finance) publicly examined wealth tax bases (ฐานภาษีความมั่งคั่ง). In 2015, the National Legislative Assembly passed the Inheritance Tax Act (พ.ร.บ. ภาษีการรับมรดก พ.ศ. 2558), but set a high threshold (100 million THB) with low rates (5–10%), generating negligible revenue (under 500M THB/year against an initial 4B THB target).
- **2019–2023 Move Forward Progressive Welfare Platform:** The Move Forward Party (พรรคก้าวไกล) incorporated a dedicated annual net wealth tax into its flagship "Progressive Thai Welfare" (สวัสดิการไทยก้าวหน้า) agenda. Led by economic spokesperson Sirikanya Tansakun and Think Forward Center Director Dr. Decharut Sukkumnoed, the proposal called for a 0.5% annual levy on net assets above 300 million THB, paired with an exit tax (ภาษีขาออก) and aggregate land taxation.
- **October 2023 Draft Wealth Tax Act (ร่าง พ.ร.บ. ภาษีความมั่งคั่ง พ.ศ. ....):** Sirikanya Tansakun and Move Forward MPs formally submitted the bill to the House of Representatives. Under Section 77 of the Constitution, it underwent public consultation via Secretariat of the House of Representatives Survey ID 305 between 2 October and 3 November 2023 (92.86% in favor). The Speaker ruled it a money bill (7 September 2023), which needs the Prime Minister's certification; the Prime Minister declined to certify it (letter of the Secretariat of the Prime Minister, 6 February 2025, under Paetongtarn Shinawatra), so it never reached the floor (House register 21/2566; see `skill/references/records/thailand.md`).
- **August 2024 Reconstitution as People's Party:** Following the Constitutional Court dissolution of Move Forward Party in August 2024, the reconstituted People's Party (พรรคประชาชน) retained all 143 MPs and reaffirmed the Draft Wealth Tax Act as part of its 8-bill equality legislative package.
- **Civil Society Parallel Campaign:** The We Fair coalition (เครือข่ายรัฐสวัสดิการเพื่อความเท่าเทียมและเป็นธรรม), coordinated academically by Assoc. Prof. Dr. Sustarum Thammaboosadee, drafted a parallel civil society wealth tax bill targeting fortunes over 30 million THB at a 1% rate to directly finance universal old-age pensions (3,000 THB/month).
- **Ministry of Finance Administrative Study:** In 2024, Permanent Secretary of the Ministry of Finance Lavaron Sangsnit acknowledged that inheritance tax has largely failed due to unpredictability and deferrals ("ภาษีจะเกิดขึ้นก็ต่อเมื่อเจ้าของทรัพย์สินเสียชีวิตเท่านั้น"), noting that an annual net wealth tax (Wealth Tax) on asset values represents an active administrative alternative under international OECD automatic data-exchange networks.

## 3. Legislatures and where their records are
- **Sapha Phuthaen Ratsadon (สภาผู้แทนราษฎร / House of Representatives):** Lower chamber, 500 members (400 constituency, 100 party list).
  - Portal: `https://www.parliament.go.th`
  - Section 77 Public Consultation Portal: `https://www.parliament.go.th/section77/` (Searchable by bill name and survey ID).
  - **Survey ID 305 (Draft Wealth Tax Act / ร่าง พ.ร.บ. ภาษีความมั่งคั่ง พ.ศ. ....):** Submitted by Sirikanya Tansakun and MPs; consultation ran 2 Oct – 3 Nov 2023; outcome report: `manage/files/file_20240220142504_2_305.pdf`.
  - **Survey ID 310 (Draft Aggregated Land Tax Act / ร่าง พ.ร.บ. ภาษีที่ดินรวมแปลง พ.ศ. ....):** Submitted by Sirikanya Tansakun and MPs (championed by Woraphop Viriyaroj); consultation report: `manage/files/file_20240122153357_2_310.pdf`. Single-asset real estate tax excluded from net wealth tax.
- **Wuthisapha (วุฒิสภา / Senate):** Upper chamber, 200 members chosen from 20 professional groups under the 2024 selection system.
  - Portal: `https://www.senate.go.th`

## 4. Parties
- **People's Party (พรรคประชาชน):** 143 seats in the House. Reconstituted from Move Forward in August 2024. Main proponent of net wealth taxation in Thailand.
- **Move Forward Party (พรรคก้าวไกล, 2020–2024):** Won the May 2023 general election with 151 seats. Dissolved August 2024. Submitted Draft Wealth Tax Act.
- **Pheu Thai Party (พรรคเพื่อไทย):** 141 seats. Government coalition leader. Favors consumption stimulation and Negative Income Tax (NIT); explicitly declined wealth tax proposals, citing fears of capital flight.
- **Bhumjaithai Party (พรรคภูมิใจไทย):** 71 seats. Coalition partner. Emphasizes decentralization and business deregulation; neutral to skeptical on asset taxation.
- **Conservative & Military-aligned Parties (Palang Pracharath, United Thai Nation):** Strongly oppose net wealth taxes, defending capital accumulation and foreign investment competitiveness.
- **Fair Party (พรรคเป็นธรรม):** Progressive minor party aligned with People's Party on human rights and social justice.

## 5. Government below national level
- **Structure:** Unitary structure divided into 76 Provinces (*changwat*) and Bangkok Special Administrative Area, subdivided into 928 Districts (*amphoe* / *khet*).
- **Taxation powers:** Local authorities (PAOs, municipalities, TAOs, BMA, Pattaya City) can collect local property taxes (Land and Building Tax, Signboard Tax, Local Development Tax) and receive surcharges on VAT and excise taxes. They possess no statutory jurisdiction to levy taxes on net personal or corporate wealth.
- **Official geographic source:** UN OCHA Common Operational Datasets (COD-AB) for Thailand on HDX (`cod-ab-tha`), CC BY-IGO, derived from the Royal Thai Survey Department. 928 districts form the interactive map boundary.
- **Local decision:** Skip local council sweeps. Local governments lack the legal power to tax wealth, and national policy debate is strictly concentrated in Bangkok / Ratthasapha.

## 6. Search terms
- **Primary Thai Terms (Included):**
  - `"ภาษีความมั่งคั่ง"` (*phasi khwam mang khang*): Wealth tax.
  - `"ภาษีความมั่งคั่งสุทธิ"` (*phasi khwam mang khang sutthi*): Net wealth tax.
  - `"ร่างพระราชบัญญัติภาษีความมั่งคั่ง"`: Draft Wealth Tax Act.
  - `"ภาษีคนรวย"` (*phasi khon ruai*): Tax on the rich (when referring to net worth or wealth).
  - `"ภาษีขาออก"`: Exit tax.
- **Ambiguous & Excluded Terms (Single-Asset Taxes):**
  - `"ภาษีที่ดินและสิ่งปลูกสร้าง"`: Land and Building Tax (real property tax only, enacted 2019).
  - `"ภาษีการรับมรดก"`: Inheritance Tax (transfer on death, enacted 2015).
  - `"ภาษีลาภลอย"`: Windfall tax.
  - `"ภาษีกำไรจากการขายหุ้น"`: Capital Gains Tax on stock transactions alone.

## 7. Media
- **Progressive / In-depth Analytical Outlets:**
  - *The 101 World* (`the101.world`): Regular long-form policy forums and economic analysis covering tax reform and welfare.
  - *Thai PBS Decode* (`thaipbs.or.th/decode`): Public broadcast analytical unit focusing on inequality, labour, and structural reform.
  - *The Matter* (`thematter.co`): Progressive youth and economic commentary, published influential op-eds on billionaire wealth taxes.
  - *Thairath Plus* (`plus.thairath.co.th`): Digital analysis desk of Thairath Media Group, editorializing in favor of wealth redistribution.
  - *ThaiPublica* (`thaipublica.org`): Investigative public policy journalism covering Ministry of Finance fiscal forums and tax policy.
  - *Prachatai* (`prachatai.com`): Independent civil society media outlet (requires desktop headers due to Cloudflare protection).
  - *Isranews Agency* (`isranews.org`): Investigative agency reporting on state budgets, university studies, and pension proposals.
- **Mainstream Newspapers:** *Matichon* (`matichon.co.th`), *Krungthep Turakij* (business daily, `bangkokbiznews.com`), *Bangkok Post*.

## 8. Registers
- **Royal Gazette (ราชกิจจานุเบกษา):** `http://www.ratchakitcha.soc.go.th` (Official publication of enacted statutes, royal decrees, and ministerial regulations).
- **Parliament Section 77 Portal:** `https://www.parliament.go.th/section77/` (Public consultations on all draft bills).
- **Department of Business Development (DBD):** `https://datawarehouse.dbd.go.th` (Corporate registry).
- **National Anti-Corruption Commission (NACC / ป.ป.ช.):** `https://www.nacc.go.th` (Mandatory asset and liability disclosures of MPs and ministers).

## 9. Known networks
- **We Fair (เครือข่ายรัฐสวัสดิการเพื่อความเท่าเทียมและเป็นธรรม):** Welfare state coalition uniting 12+ civil society, labour, and student organisations campaigning for tax-funded social security.
- **Think Forward Center (ศูนย์นโยบายเพื่ออนาคต):** Policy think tank aligned with Move Forward / People's Party, headed by Dr. Decharut Sukkumnoed.
- **Puey Ungphakorn Institute for Economic Research (PIER):** Bank of Thailand-affiliated research institute studying wealth inequality and micro-data.
- **Thai Social Security Watch / Social Security Progressive Movement:** Trade union coalition focusing on pension reform and SSO board governance.

## 10. Documented Exclusions
1. **Dr. Pan Ananapibut** (`X0001`, `out_of_definition`): 2012 presentation titled "ภาษีความมั่งคั่ง" actually proposed a Korean-style property/land and building tax on housing above 5 million THB rather than a net wealth tax on total assets minus debt.
2. **Sommai Phasee** (`X0002`, `out_of_definition`): Finance Minister (2014–2015) who enacted the 2015 Inheritance Tax Act and Land and Building Tax Act; while frequently referred to in media as taxing the wealthy, these are inheritance and real property taxes excluded under Section 2.
3. **Nitirat Sapsomboon**: the earlier exclusion based on a 2020 interview was superseded by his separately reported 2023 wealth-tax proposal; now A0014 (R008).
4. **Dr. Somchai Jitsuchon** (`X0004`, `out_of_definition`): Research Director for Inclusive Development at TDRI. While a leading academic voice on inequality and tax reform to finance pensions and child grants, his concrete proposals focus on land and building taxes, windfall taxes, capital gains taxes, and phased VAT increases, rather than an annual net wealth tax.
5. **Lavaron Sangsnit** (`X0005`, `insufficient_evidence`): Permanent Secretary of the Ministry of Finance. Frequently cited in economic media discussing the structural flaws of the inheritance tax and noting that a net wealth tax (Wealth Tax) could be a future policy alternative; his comments represent administrative feasibility review and technical study rather than personal or institutional advocacy.
6. **Pita Limjaroenrat** (`X0006`, `insufficient_evidence`): Former Move Forward Party leader. While campaigning on the party's 2023 Progressive Welfare platform, his public statements focused broadly on welfare spending and economic revitalization; specific legislative drafting and direct defense of the net wealth tax was spearheaded by Sirikanya Tansakun and Think Forward Center, with no distinct standalone net wealth tax quote in his personal capacity.
7. **Pasuk Phongpaichit**: the earlier exclusion is superseded by a 2018 report of her proposal for a tax on wealth including land; now A0018 (R010).
8. **P-Move (People's Movement for a Just Society)** (`X0008`, `out_of_definition`): Leading grassroots coalition representing peasant, indigenous, and urban poor networks. While campaigning for radical redistribution, its concrete legislative platform centers on the Progressive Land Tax Act (พ.ร.บ. ภาษีที่ดินอัตราก้าวหน้า) and the Land Bank Act (พ.ร.บ. ธนาคารที่ดิน), which are single-asset property taxes excluded from the net wealth tax definition.
9. **Dr. Pornchai Thiraveja** (`X0009`, `insufficient_evidence`): Director-General of the Fiscal Policy Office (FPO / สศค.), Ministry of Finance. In May 2025, he outlined that the FPO is actively studying the design and feasibility of a Net Wealth Tax (ภาษีความมั่งคั่ง) to expand direct tax revenue; however, as a civil service agency head directing technical exploratory research without personal or political advocacy, this does not constitute policy advocacy under project standards.
10. **Dr. Praipol Koomsup** (`X0010`, `insufficient_evidence`): Emeritus Professor of Economics and former Dean of Economics at Thammasat University. In his May 2023 public policy analysis 'เก็บภาษีจากคนรวย เพื่อช่วยคนจน' (Taxing the Rich to Help the Poor), he evaluated international precedents for wealth taxes (France, Spain, Switzerland) and raised cautionary considerations regarding administrative complexity and the narrow wealth tax base in developing countries, without advocating implementation.
11. **Dr. Nipon Poapongsakorn** (`X0011`, `out_of_definition`): Distinguished Fellow and former President of the Thailand Development Research Institute (TDRI). Prolific researcher on inequality and fiscal policy who champions the reform of the Land and Buildings Tax (ภาษีที่ดินและสิ่งปลูกสร้าง) and inheritance tax to empower local government finance, rather than an ongoing net wealth tax.
12. **Assoc. Prof. Dr. Veerayooth Kanchoochat** (`X0012`, `out_of_definition`): Associate Professor of Political Economy at GRIPS (Tokyo) and economic advisor to Move Forward / People's Party. While advising the party's broader platform, his specific public policy campaigns focused on industrial policy and enacting a Windfall Tax (ภาษีลาภลอย) on oil refinery excess margins during inflation, an excess profits tax excluded under Section 2.
13. **Woraphop Viriyaroj** (`X0013`, `out_of_definition`): Party List MP and Deputy Chair of the House Finance and Tax Committee. While a prominent economic spokesperson for Move Forward / People's Party, his specific legislative drafting and sponsorship centered on the Draft Aggregated Land Tax Act (ร่าง พ.ร.บ. ภาษีที่ดินรวมแปลง พ.ศ. ...., Survey ID 310) to deter land hoarding, which is a single-asset real property tax excluded under Section 2 criteria.
14. **Korn Chatikavanij** (`X0014`, `out_of_definition`): Former Minister of Finance. Publicly criticized that 99% of fiscal revenue is derived from wage earners and only 1% from wealth, but his concrete policy proposals focused on reforming corporate BOI privileges for foreign multinationals and merging tax collection departments rather than instituting a broad net wealth tax.
15. **Kim Edwards** (`X0015`, `out_of_definition`): Senior Economist at the World Bank for Thailand. While reported in domestic media as recommending taxation of high-net-worth individuals, his specific recommendations focused on raising top personal income tax brackets, capital gains, and local property taxes rather than a net wealth tax.
16. **Dr. Supavud Saicheua** (`X0016`, `opposes`): Chairman of the National Economic and Social Development Council (NESDC) and former economic advisor to KKP Financial Group and Pheu Thai Party. Acknowledged international theoretical arguments for wealth redistribution, but publicly cautioned that wealth taxation risks dampening investment and capital formation, and argued Move Forward's 300 million THB ceiling was too low.
17. **Dr. Anusorn Tamajai** (`X0017`, `out_of_definition`): Dean of the Faculty of Economics at University of the Thai Chamber of Commerce (UTCC) and former Bank of Thailand board director. Frequently analyzes acute wealth inequality; his concrete fiscal proposals center on capital gains taxation, a negative income tax (NIT), and progressive inheritance and land taxes rather than a net wealth tax.

## 11. Plan for future runs
- **Saturation Status:** Saturated across all core layers (parliamentary bill sponsorship, political parties, academic public finance, think tanks, civil society coalitions, and economic media).
1. **Parliamentary Progress Tracking:** Monitor parliamentary status of the Draft Wealth Tax Act should the House of Representatives resume consideration or if People's Party reintroduces an updated version in future legislative sessions.
2. **Civil Service Policy Papers:** Track Fiscal Policy Office (FPO) publications regarding wealth base taxation studies, particularly in relation to OECD Pillar 2 and international automated financial account information exchange (CRS/MCAA).
3. **Senate Committee Monitoring:** Track hearings in the Senate Standing Committee on Finance and Economic Affairs for any formal evaluations of progressive asset or wealth taxation.

## Audit — R006
- All 14 quotes were found on their pages. The seat chart was the 2023 House; Thailand voted again on 8 February 2026 (Bhumjaithai 192, People's Party 120, Pheu Thai 74, Klatham 58, Democrat 21, others 35), so the chart now shows the 27th House. Sirikanya Tansakun was re-elected on the People's Party list. Two rows were removed: Burin Adulwattana (his quote lists wealth tax among possible revenue sources in a forecast) and Thairath Plus (an explainer on the We Fair proposal, not an editorial position). Eleven supporters remain.

## Resources pass (1 November 2026)

Listed on the Resources page: the Draft Wealth Tax Act (Survey ID 305), read on the House of Representatives' Section 77 page (status "นายกรัฐมนตรีไม่รับรอง"). It is listed as `pending` by inference: the page shows no vote and no withdrawal, only that the Prime Minister did not certify the money bill.

Searched in Thai (ภาษีความมั่งคั่ง, โพล, นิด้าโพล, สวนดุสิต) for polls: none found. No academic or official paper on a net wealth tax found.

Leads not listed:
- Chulalongkorn University independent study "แนวทางในการจัดเก็บภาษีความมั่งคั่ง (Wealth Tax) ในประเทศไทย" (Phatnichanon Lapprasoeinlam, 2022, 130 pages, advisor Arm Tangniran): its abstract concentrates on the Land and Building Tax Act 2019 and property tax, so it is not clearly about a net wealth tax; the full text was not read.
- The We Fair network's parallel civil-society bill (1% on assets over 30 million THB for a 3,000 THB pension): no text or filing page was found.
- The Fiscal Policy Office's study of a net wealth tax (reported May 2025): no published document found.
- The Section 77 summary report of the hearing (the "รายงานสรุปความคิดเห็น" file on the same page) was not opened.

## Research follow-up - R007 (7 November 2026)

The official House HRIS directory now lists Sirikanya Tansakun as a People's Party party-list MP in the 27th House: https://hris.parliament.go.th/ss_th.php/ss_detail.php?lang=th&sapa_id=&ssp_id=34265. Her position record is checked against that directory. The IPU's final election record reports the 500-seat House with Bhumjaithai 192, People's Party 120, Pheu Thai 74, Kla Tham 58, Democrat 21, Thai Ruam Palang 6, Palang Pracharath 5, Prachachat 5 and others 19: https://data.ipu.org/parliament/TH/TH-LC01/election/TH-LC01-E20260208/. This resolves the provisional 191/192 discrepancy: the 499-member interim count reported on 4 March gave Bhumjaithai 191 before the last constituency was filled.

Added economist and researcher Supalak Bamrungkit (A0013), a co-author of a January 2022 report whose executive summary explicitly says a wealth tax is necessary to reduce inequality. His official 2026 candidate profile also says his research became Move Forward's wealth-tax policy. The report lists her as an author and gives the date, so the publication is grade A.

The People's Party's published 2026 election tax platform covers personal income tax, VAT and land/building tax but does not mention a net wealth tax: https://election69.peoplesparty.or.th/policy/3/A-3-2/. This is a current-platform omission only; no explicit retraction was found, so the existing party evidence remains unchanged.

## Next runs

1. Find and read the We Fair parallel bill or a current filing record; add named public sponsors only where the text and source qualify.
2. Check the public campaigners and researchers associated with the 2022 worker-welfare wealth-tax study for other explicit proposals, while avoiding duplicate co-authors already registered.
3. Monitor for a reintroduced bill or a direct current position from People's Party leaders; do not treat the 2026 platform omission as a retraction.
4. Resume a name-by-name 27th House sweep only if individual evidence or a bill/roll-call list gives it a high-yield basis.


## Research follow-up - R008 (7 November 2026)

A 12 October 2023 Isranews report attributes a proposal for wealth taxation of the very wealthy to We Fair director Nitirat Sapsomboon: https://www.isranews.org/article/isranews-scoop/122867-TCC-welfare-state-gov-PM-Srettha-criticize-report.html. This supersedes his prior exclusion, which only considered a 2020 interview. The wording about 1% is ambiguous, so the evidence is grade B and the design is unspecified.

We Fair published a joint 9 August 2023 proposal with the Four Regions Slum Network and the People’s Network for Welfare State explicitly naming a wealth tax: https://wefair.org/the-civil-society-sector-submits-a-letter-of-opposition-to-the-budget-cut-for-the-elderly-pension-scheme/. Both organisations are added at grade B on the coalition’s report of their joint proposal. The parallel bill text and any filing remain to be located.


## Research follow-up - R009 (7 November 2026)

Thai PBS interviewed Thammasat social policy researcher Kritsada Theerakosonphong on 29 December 2025; he named a wealth tax as a tax reform option to fund welfare: https://policywatch.thaipbs.or.th/article/government-252. He is added at grade B.

The Thailand Consumers Council reported a joint pension proposal that cites net wealth taxation among academic financing ideas; the source does not clearly establish that the council itself endorsed the tax. It is recorded as open lead D0001. The citizen pension bill mentions a wealth tax as a funding source, but is a pension bill, not the separate We Fair wealth-tax bill: https://policywatch.thaipbs.or.th/article/life-12. Locate the underlying proposal and bill before drawing a stronger conclusion.


## Research follow-up - R010 (7 November 2026)

The Thailand Consumers Council original policy proposal explicitly includes collecting net wealth tax among cited academic financing options for a universal pension: https://www.tcc.or.th/proposal/cash-allowance-elderly/. Added as A0019 at grade B and closed lead D0001. The page displays an April 2026 update; the underlying proposal relates to 2023.

A 2018 report of Pasuk Phongpaichit’s lecture attributes to her a proposal for a new wealth tax including land, at a low unspecified rate: https://www.matichon.co.th/weekly/deep/article_111290. This supersedes exclusion X0007, which overlooked that source; she is added as A0018 at grade B.


## Research follow-up - R011 (7 November 2026)

The consumer council published a transcript of the October 2023 welfare forum in which Nitirat directly names a proposed wealth tax and says We Fair intends to pursue the issue: https://www.tcc.or.th/tcc_media/180866_socialwelfare/. The transcript’s numerical wording is unclear, so no rate is inferred. Seminar notes from economist Theepakorn Jithitikulchai record Decharut proposing a net wealth tax above 300 million baht on 23 March 2023: https://theepakornblog.wordpress.com/2023/03/24/national_pension_seminar/. Added two statements to existing supporters.

The separate We Fair wealth-tax draft text and any official filing remain unlocated. The World Bank’s February 2025 Thailand Economic Monitor recommends expanding “wealth tax” collection, but does not establish that this means an included net-wealth tax: https://documents1.worldbank.org/curated/en/099021125051038392/pdf/P5080791f9e0bc03b1ab8019753dc6998d3.pdf. Do not infer endorsement from that phrase alone. A ThaiPublica column described foreign wealth taxes without clearly endorsing a Thai tax, so its author was not added.

## Research follow-up - R012 (7 November 2026)

Wiwatchai Atthakor recommends a wealth tax on Thai billionaires in his 2024 journal article: https://so03.tci-thaijo.org/index.php/ppmjournal/article/view/275011. His paper illustrates a 3% calculation using estimates of billionaire wealth but does not specify a complete tax base, so the design is recorded as unspecified.

A 2025 report attributes to Fiscal Policy Office director Pornchai Thiraveja a proposal to study the feasibility of a net wealth tax: https://www.thansettakij.com/economy/627454. This is a lead, not yet an endorsement of adoption. A 2018 thesis quotes Variya Namsiripongphan on progressive taxation of accumulated wealth within an inheritance-tax discussion; the original and its tax base remain to be checked. The separate We Fair wealth-tax bill and sponsors remain unverified. A Thanasak Jenmana interview discusses French proposals without clearly endorsing a Thai wealth tax.

## Research follow-up - R013 (7 November 2026)

A 2021 We Fair statement explicitly proposes a wealth tax to reduce inequality: https://www.matichon.co.th/weekly/hot-news/article_445769. Its 3.5% example is an illustrative academic estimate rather than a fully specified tax design. Added E00024 as independently accessible supporting evidence.

Thai PBS reports that a civil-society coalition filed an elderly and basic pensions bill with 43,826 names in December 2023 and discussed wealth-tax revenue: https://theactive.thaipbs.or.th/news/social-movement-20231221. This filing is for the pension bill, not evidence that a separate wealth-tax bill was filed. The separate draft text, any filing and sponsors remain unverified. The older E00010 source currently renders a rewritten summary without the quoted body, so its original Thai quotation could not be rechecked; verify the original before relying on that evidence. E00024 provides separately checked support for the coalition. Pornchai Thiraveja remains a lead because studying feasibility is not the same as supporting adoption. Parliamentary remarks by Viriya concern real estate, and the thesis quotation still needs its original context.

## Research follow-up - R014 (7 November 2026)

Revisited exclusion X0008: P-Move's 2024 platform called for a wealth tax on the richest 1% alongside separate land, capital-gains and inheritance taxes, and its 2026 platform repeats the distinct wealth-tax call. Sources: https://theactive.thaipbs.or.th/news/socialmovement-20240906 and https://theactive.thaipbs.or.th/news/social-movement-20260130. Added P-Move as A0021, with two evidence rows, and removed the superseded exclusion. The sources do not specify a complete net-wealth base, so the design remains unspecified.

Prachachat leader Tawee Sodsong reportedly supported all ten broad policy areas at the 2026 forum; the source does not confirm that he or the party endorsed every individual tax provision. Saved the party as lead D0003 for a direct statement rather than adding it as a supporter. The separate We Fair bill text and filing remain unverified.

## Research follow-up - R015 (7 November 2026)

Added economist Theepakorn Jithitikulchai based on the Puey Institute's report of his 2021 health-finance research presentation and his 2023 Thammasat article discussing wealth-tax benefits and political obstacles: https://www.pier.or.th/exchanges/2021/05/ and https://setthasarn.econ.tu.ac.th/blog/detail/645. The 2021 wording is a summary of research based on expert interviews; the article considers both benefits and objections. Neither provides a full tax design. Checked E00020's Thai quotation against the council's accessible proposal; a prior encoding display made the text appear corrupted, but the stored UTF-8 was intact.

Sarinee Achavanuntakul's article recommends considering a carbon-adjusted wealth tax on high-emission portfolios: https://climatefinancethai.com/how-climate-fund-can-give-justice-for-all/. Its illustration taxes emissions per tonne, and the underlying Climate Inequality Report treats it as a tax on carbon content that could complement a general wealth tax, so this alone does not establish support for an asset-value tax under this register's definition. No actor added on that basis. P-Move forum party and government official leads remain unresolved. A regional tax-justice workshop met in Bangkok in October 2026, but attendance alone does not establish a Thai organisation's position: https://saape.org/news-room/slug/regional-workshop-on-wealth-tax-wealth-tax-for-economic-justice-in-asia/.

## Research follow-up - R016 (7 November 2026)

Added Labour Network for People's Rights, a coalition of organised labour groups, after locating its 26 January 2021 open letter calling for a wealth tax on the richest 1% to support universal welfare: https://theactive.thaipbs.or.th/news/20210126. The 1% refers to the targeted population, not a proposed tax rate; the taxable base is unspecified. Prachatai identifies the network and its labour-coalition members in a separate 2020 statement: https://prachataienglish.com/node/8740. That membership list does not show individual members endorsing the later wealth-tax call, so they were not added on that basis.

No separately attributable Thai signatory of the regional wealth-tax petition was confirmed in this pass. Prachachat, Pornchai and the separate We Fair bill remain follow-up leads.

## Research follow-up - R017 (7 November 2026)

Added former Move Forward leader Pita Limjaroenrat: a 13 March 2023 report attributes to him a campaign call for a wealth tax to help fund universal pensions: https://www.matichon.co.th/politics/news_3870423. Removed superseded exclusion X0006, which had asserted that no individual statement had been found. The report does not specify a rate or base.

Found an explicit 2023 statement by Theepakorn supporting a wealth tax on substantial net assets, alongside other tax reforms: https://www.isranews.org/article/isranews-scoop/115254-forecast-budget-national-pension-3000-BAHT-policy-report.html. No frequency or numerical threshold is specified. Added a 2026 We Fair joint-statement source: https://theactive.thaipbs.or.th/news/welfare-20260316.

Saved housing association president Suntorn Sathaporn as D0004: https://reic.or.th/News/RealEstate/469278 names a wealth tax next to a windfall tax, while https://www.prachachat.net/hilight-prachachat/news-1717097 describes higher taxation of income from wealth. The sources do not establish a tax on the stock of wealth, so do not add him without clarification. Labour representatives were not attributed We Fair's forum proposal merely by appearing at the same event.

## Poll search (5 December 2026)

Searched for a published poll on a tax on net wealth (issue #562); none that qualifies was found, so `meta.json` has no poll. Web search in Thai (ภาษีความมั่งคั่ง, โพล, เศรษฐี) and English. Results were pre-election voting-intention polls and polls on other taxes and welfare, none on a tax on wealth. Not checked: the full NIDA Poll, Suan Dusit and Asian Barometer archives.
