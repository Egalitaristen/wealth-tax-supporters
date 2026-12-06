# Indonesia: where the official record is and how to read it

Written in run R006 (2026-12-06) from the DPR RI portal (`www.dpr.go.id`), its news site `emedia.dpr.go.id` and web search restricted to DPR domains. Country guide for maps and seats: `skill/references/countries/indonesia.md`. Nothing here is a source for a claim in the register; the register's own sources are. Every URL below was tested on 2026-12-06; what failed is stated.

## 1. Bills, motions and proposals

**DPR portal search (needs the browser pane).** `https://www.dpr.go.id/search?keyword=<term>` searches bills (RUU), documents, news and members; it is a Next.js app over a GraphQL endpoint (`POST /gql`), and the page only fills in after JavaScript runs. `curl` returns **403 "Access Denied" (Akamai)** for every `www.dpr.go.id` path, so open it in the Claude browser pane (no captcha appears there). The parameter is `keyword`; a `search=` parameter is ignored (the page then shows the default list). GraphQL introspection answers with an internal error, so the queries were not reverse-engineered. The RUU hits are matched on the **title**.
**Result of the title search (6 RUU per term at most, "Lihat Lebih Banyak" not opened).** `pajak kekayaan`, `pajak orang kaya`, `pajak warisan`, `wealth tax`: bills found are only unrelated tax and state-property bills (RUU Pengampunan Pajak / Tax Amnesty, RUU Perubahan UU 7/2021 Harmonisasi Peraturan Perpajakan, RUU Pengelolaan Kekayaan Negara, RUU Ketentuan Umum dan Tata Cara Perpajakan, RUU Pajak atas Barang dan Jasa, RUU Penerimaan Negara Bukan Pajak). **No bill on a net-wealth, inheritance or super-rich tax appears in the Prolegnas or in the DPR's list of RUU.** "Kekayaan Negara" is state assets, not private wealth.
**Laws.** `https://www.dpr.go.id/dokumen/jdih/undang-undang` (browser only) lists enacted laws; the historical wealth tax was Law 24/1964 (Pajak Kekayaan), abolished by the 1985 tax reform (see the country guide).
**Search terms.** pajak kekayaan, pajak atas kekayaan, pajak orang super kaya / superkaya, pajak orang kaya, pajak miliarder, pajak warisan, pajak harta, kekayaan bersih (net wealth), "wealth tax". Beware "kekayaan negara" (state assets), "pajak kekayaan" in ASN asset-disclosure stories (LHKPN), and "pengampunan pajak" (tax amnesty).

## 2. Debates and votes

**Plenary and committee minutes (risalah).** Listed at `https://www.dpr.go.id/dokumen/persidangan-paripurna/risalah-rapat` and, for commission meetings, as PDFs at `berkas.dpr.go.id/akd/dokumen/K11-...pdf` (Komisi XI, finance) and `berkas.dpr.go.id/arsip/file/ParipurnaRisalah/ris_...pdf`. **`berkas.dpr.go.id` and `berkas2.dpr.go.id` answer 403 to scripts and to a fetch from inside the DPR page** (tested with a Komisi XI risalah and a plenary risalah). They were not read. The portal's newest PDFs are on `berkas2.dpr.go.id`.
**News (works from a script).** `https://emedia.dpr.go.id/news?search=<term>` (HTTP 200; fuzzy search over the DPR's own news, titles and bodies; `&page=` accepted) returns 12 links per page of the form `/news/<yyyy>/<mm>/<dd>/<slug>`; the articles are HTML and carry the member's name and commission. Also `https://emedia.dpr.go.id/rss.xml` and `/sitemap.xml`. Twelve terms (listed in section 6) gave 36 distinct articles; each was fetched and searched for the phrases pajak kekayaan, wealth tax, pajak orang super kaya, pajak warisan, pajak harta, kekayaan bersih, orang super kaya: **none of the 36 contains one**. The articles that did surface are about tax-base widening, chasing the 200 largest tax debtors, natural-resource companies, and the MUI fatwa on a fair tax (28 Nov 2025): none proposes a tax on net wealth.
**Roll calls.** Not tested: whether the DPR publishes per-member votes or only fraction positions.
**Speech texts.** Plenary speeches (naskah pidato) at `https://www.dpr.go.id/dokumen/persidangan-paripurna/naskah-pidato` (browser only, not read).

## 3. Members, parties, seats

- Members and leadership: `https://www.dpr.go.id/tentang-dpr/informasi-anggota-dewan` (browser only; two tabs, "Pimpinan DPR RI" and "Anggota DPR RI"; the leadership tab loads fraction, member id such as 341 or 385, name with titles, role, constituency such as "NUSA TENGGARA BARAT II"). The members tab was not expanded.
- Fractions (fraksi) of the 2024-2029 DPR: the member page names the fraction in full (Fraksi Partai Demokrasi Indonesia Perjuangan, Fraksi Partai Golongan Karya, Fraksi Partai Gerakan Indonesia Raya, Fraksi Partai NasDem, Fraksi Partai Kebangkitan Bangsa, and so on). Earlier terms: not found.

## 4. Other official records

- KPK, BPK, Kementerian Keuangan, DJP: not read. The Ministry's and DJP's reaction to the CELIOS proposal appears in the trade press (DDTC, Kontan) and is a lead, not a record.
- Constitutional Court (Mahkamah Konstitusi) rulings on tax law: not searched.
- `perpustakaan.dpr.go.id` (e-paper), `jdih.dpr.go.id` (news and laws) and `pa3kn.dpr.go.id` (research service of the DPR, Pusat Analisis Keparlemenan) all answer 403 to scripts; not opened in the browser.

## 5. Access notes

- Akamai blocks plain clients on `www.dpr.go.id`, `berkas*`, `jdih`, `perpustakaan` and `pa3kn`; the browser pane gets through `www.dpr.go.id` only. Nothing was bypassed. `emedia.dpr.go.id` is open.
- All text is in Indonesian; English-only searches return almost nothing (the English DPR site `www.dpr.go.id/en/` is blocked to scripts).

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-12-06 | R006 | DPR portal search by title for four terms (pajak kekayaan, pajak orang kaya, pajak warisan, wealth tax); e-media news search for 12 terms (pajak kekayaan, wealth tax, pajak orang super kaya, pajak orang kaya, pajak superkaya, pajak miliarder, pajak warisan, pajak harta, pajak kekayaan bersih, orang terkaya pajak, ketimpangan pajak kekayaan, pajak progresif orang kaya), 36 articles opened | No RUU and no news article on a wealth tax; no new actor | Risalah PDFs (blocked), speeches, members tab, Prolegnas lists, committee hearings (RDP/RDPU with CELIOS and PRAKARSA), earlier DPR terms, Constitutional Court |

## 7. Known gaps and next steps

1. Open the Komisi XI and Banggar risalah PDFs in the browser and search for "pajak kekayaan" (the CELIOS 2025-2026 reports and the 2025 hearings are the likeliest places).
2. Read the "Anggota DPR RI" tab and the Prolegnas 2025-2029 list (Perubahan UU PPh and Harmonisasi Perpajakan) for a wealth-tax provision.
3. Search the DPR news archive for a member's name from the register (the register holds Fraksi PKB DPR RI and, as party figures, Handi Risza and Muhaimin Iskandar; check whether any holds a DPR seat).
