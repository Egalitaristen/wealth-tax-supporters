# Area profile — Ghana

Seed pass of 2026-11-03 (run R001). Every line has a source; web-search summaries were only used to find pages, and each quote was checked on the page itself.

## 1. Scope
- Area: Ghana; type: country
- Depth: Seed, national level only. No regional (Regional Coordinating Councils) or district sweep.
- Register: the 16 regions and the 260 Metropolitan, Municipal and District Assemblies (MMDAs), the local tier, with OCHA P-codes.
- Languages searched: English only. Akan, Ewe and other national languages were not searched.
- Map: OCHA / HDX COD-AB Ghana (Survey and Mapping Division of Ghana, 2018 boundaries), CC BY-IGO. The HDX download links answer scripts with a bot challenge, which was not bypassed; the same unmodified COD-AB layers were taken from the mirror at data.fieldmaps.io (`cod/originals/gha.gpkg.zip`) and converted with the standard library.

## 2. Wealth tax history and live proposals (2010 onwards)
- **In force:** none. Ghana has no tax on net wealth. The "Growth and Sustainability Levy" is a levy on company profits; the 2018 "high net worth income tax" was an income-tax band ([Citi Newsroom](https://citinewsroom.com/2018/08/30/35-income-tax-hits-mps-as-they-lament-ghc2000-cut-in-salaries/)); property rates are local. The Ghana Revenue Authority's High Net Worth Office enforces income tax on wealthy individuals ([MyJoyOnline](https://www.myjoyonline.com/taxation-of-high-net-worth-individuals-in-ghana/)). None of these counts.
- **Bills and motions:** none found. No wealth-tax bill or motion in Parliament turned up in web searches; parliament.gh and Hansard were not read, so this is not proof of absence. `resources_proposed.jsonl` holds the one document found.
- **Live debate:** carried by economists and civil society rather than legislators. Prof Godfred Bokpin (University of Ghana) asked for a wealth tax in January 2022 and for annual taxation of net worth in August 2026. AbibiNsroma Foundation and two other Ghana-based organisations are on the November 2025 pan-African open letter asking South Africa's G20 presidency to champion a 1% wealth tax on Africa's richest 1%.
- **Government and opposition tone:** the Minority has vowed to block new taxes and levies ([MyJoyOnline](https://www.myjoyonline.com/minority-vows-to-block-new-taxes-cites-hardship-on-ghanaians/)); the TUC and ICU object to new taxes that fall on workers. Neither side was found asking for a tax on wealth.

## 3. Legislature
- Parliament of Ghana, one chamber ([parliament.gh](https://www.parliament.gh)). Not read; no MP supporter found, so no seat chart and no positions.

## 4. Parties
- NDC (governing since January 2025), NPP (opposition; its 2024 manifesto promised a business-friendly flat tax), CPP, PNC, GUM, GCPP. No party document was read; no party wealth-tax position found.

## 5. Government below national level
- 16 regions and 260 MMDAs. Local assemblies levy property rates and fees, not wealth taxes. Not sampled.

## 6. Search terms
- wealth tax; net wealth tax; tax the rich / super-rich; billionaire tax; high-net-worth individuals (mostly income-tax compliance: out of definition); property tax (excluded); source-of-wealth law (anti-corruption, excluded); G20 / African Union tax on the super-rich.

## 7. Media
- Ghana News Agency (gna.org.gh), MyJoyOnline, Graphic Online, Citi Newsroom, Ghanaian Times, B&FT, ModernGhana (returns an empty page to scripts), GhanaWeb.

## 9. Known networks
- Oxfam in Ghana and SEND-Ghana (Commitment to Reducing Inequality index, tax dialogues); Tax Justice Coalition Ghana (property and direct taxes, tax incentives; no wealth-tax call found); ISODEC; GCAP Ghana; AbibiNsroma Foundation.

## 10. Plan for the next runs
1. parliament.gh and Hansard: "wealth tax", "billionaire", "tax the rich" in the 2025 budget, mid-year review and Finance Bill debates; NDC, CPP and PNC 2024 manifestos.
2. Oxfam Ghana's January 2025 tax dialogue, the 2021 CRI report and forum slides: first-hand statements to upgrade the B rows.
3. ATAF's 14-administration study on taxing the wealthy in Africa.
4. TUC Ghana, GAWU and ICU congress resolutions; Christian Council and Catholic Bishops' Conference statements; academics at KNUST and UG beyond Bokpin.
5. Wayback copies for ModernGhana pages; local-language coverage.

## 12. Searched, nothing found
- Nothing found: an MP bill or motion for a wealth tax; a TUC Ghana, GAWU or ICU call for one; a church council call; a party manifesto plank; a poll on a wealth tax in Ghana.
- Rejected as out of definition (see `exclusions.csv`): Bokpin's February 2025 call on high-net-worth taxation, the Tax Justice Coalition's "direct taxes on incomes, wealth and property", Vitus Azeem's property tax, Daniel Domelevo's source-of-wealth law, the 2018 high-net-worth income tax.
- Round 2 (R002), nothing new: web searches for Hansard debates, Mahama or NDC statements, TUC Ghana, GAWU, Catholic and Christian Council statements and ISSER/IFS economists found no wealth-tax call. The NDC 2024 manifesto (abridged PDF) and Mahama's campaign document contain no wealth-tax wording. Prof Peter Quartey (ISSER) wants the rich taxed through property rates only (excluded). parliament.gh's search answers scripts with a redirect and empty body, so Hansard itself was not read.
- Round 3 (R003), directions tried and yield: Ghanaian press for ministers, MPs, clergy and economists calling for a tax on the super-rich: only Bokpin (already in). UN tax convention texts (Ghana's 2024 and 2025 inputs): no wealth-tax wording. CPP 2024 manifesto: no wealth-tax wording. IMANI, CDD-Ghana, ACEP, Occupy Ghana, ISODEC, SEND Ghana: no statement found. G20 billionaire-tax letter signers: no Ghanaian name found. A January 2020 inequality statement asks for "wealth taxes" but shows no issuer (lead D0007). Nothing added.
- Round 4 (R004), directions tried and yield: Ghanaians named in global wealth-tax documents (AU, ATAF, UN tax convention, G20 letters, Africa Tax Spotlight): none found. Government statements (Forson 2026 budget, Mahama): widen the tax net, no wealth levy. Polls: Afrobarometer Round 8 asks about higher tax rates on the rich, not net wealth, so not added. Papers: no Ghana wealth-tax study from ISSER, IFS, CDD, ACEP or IMANI found, so `resources_proposed.jsonl` is unchanged. Hansard: the Wayback Machine has no copy of parliament.gh pages and no non-blocked mirror turned up. Nothing added.
- **Verdict:** after four rounds Ghana is a dead end for web search for now; only a hand read of Hansard or a first-hand Oxfam Ghana source could change that.
- Round 5 (R005), directions tried and yield: other registers and leads searched for Ghana (data/*/actors, leads, `au`, `supranational.json`, `home_countries.csv`): no Ghanaian national with wealth-tax evidence elsewhere; one lead, Frank Adu of ACET (from the Tanzania register), whose op-ed sits behind a Cloudflare challenge (also in the Wayback copy), so not read (D0008). Wikidata: 80 living Ghanaian economists, academics and politicians listed; name searches for Aryeetey, Oduro, Fosu, Adei, Annim and Pianim found no net-wealth call (Pianim wants a tax on unfinished buildings, excluded). Diaspora (UK, US, Canada): no one found. Polls: Afrobarometer only asks about higher rates on the rich. Nothing added.
- Not done: `archive_url` is empty (the Wayback lookup was not run).
- Quotes: all 7 checked by `checkquotes` (7 found, 0 missing).

## Yield, honestly
6 actors: one economist, three Ghana-based organisations, two campaigners (one an Oxfam International researcher who spoke at a Ghana forum). No legislator, party, union or church voice. GCAP Ghana and the Northern Recovery Project are on a signatory list only and stay grade B.

## Poll search (30 November 2026)

No published poll on a wealth tax found, so `meta.json` has none.

- Web searches in English (wealth tax with poll, survey, Global InfoAnalytics, CDD): no poll. The CDD-Ghana website refused the script reader (403).
- Searched the text of Afrobarometer's own Ghana questionnaires for Round 9 and Round 10 for wealth, the rich, fortune and net worth, and looked through the lines mentioning tax. No wealth-tax question.
- Asuming and others, IGC working paper on a survey of about 3,000 Ghanaian households (October 2023): the text never uses the word wealth; it covers other taxes, including property tax.
- Oxfam, *Africa's Inequality Crisis and the Rise of the Super-Rich* (July 2025): its box on opinion says polling on a net wealth tax is sparse in most African countries and cites Earth4All 2024 figures for Kenya and South Africa only.
