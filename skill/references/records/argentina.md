# Argentina: where the official record is and how to read it

Written on 12 November 2026 and rewritten on 14 December 2026, when the Chamber of Deputies' site could be read for the first time. Routes were tested from a Windows machine in Europe. Nothing here is a source for a claim in the register; the register's own sources are. Country notes (seats, maps) are in `references/countries/ar.md`.

**What counts.** An annual or one-off tax on the stock of wealth: Ley 27.605 (Aporte Solidario y Extraordinario, 2020), Bienes Personales (Ley 23.966, Título VI), the IMAP bill (2026), and earlier or later bills for a tax on large fortunes. Income, property or windfall taxes do not count.

## 0. The short version

- **The Chamber's site opens in an ordinary browser (Claude in Chrome) but not to scripts.** On 14 December 2026 `curl` got 403 from `www.hcdn.gob.ar`, `rest.hcdn.gob.ar`, `datos.hcdn.gob.ar` and `votaciones.hcdn.gob.ar` (a Cloudflare block page, or "Acceso no disponible desde tu ubicación"). The same day `www.hcdn.gob.ar` loaded normally in Chrome, with no challenge. On 12 November nothing on those hosts loaded at all. Do not try to get round a block: if Chrome shows one, stop.
- **The Chamber's bill search is complete and fast** (section 1). It lists bills since December 1983 with their signers, blocs, committees, movements and, for some, the text.
- **The Chamber's documents are served through `www.hcdn.gob.ar/_ext/<host>/<path>`** (bill PDFs, committee reports, most session transcripts). `www3` and `www4` themselves did not load.
- **The Senate's site works with `curl`** and has the Senate's committee reports, transcripts and roll calls (sections 1 and 2).
- **Not read:** the speeches of the Chamber's 17 November 2020 debate. That transcript is listed but answered 404.

## 1. Bills, motions and proposals

**Chamber bill search.** Page: `https://www.hcdn.gob.ar/proyectos/buscador/?q=<words>`. One bill: `.../buscador/?proyecto=pap-<n>`. The page calls a public JSON interface, which can be read from the open page:

- `/proyectos/buscador/api/v1/proyectos?pagina=1&q=<words>` returns `items`, `total` and `por_pagina` (20). Each item has `clave` (`pap-<n>`), `expediente`, `titulo`, `sumario`, `autor`, `autor_bloque`, `cantidad_firmantes`, `estado`, `fecha_presentacion`.
- `/proyectos/buscador/api/v1/proyectos/<clave>` adds `firmantes` (name, bloc, district), `dictamenes` (committee report numbers), `movimientos`, `giros` and `texto_pdf`.

A run of 16 terms returned 837 bills; filter on the title for `FORTUNA|PATRIMONIO|RIQUEZA|APORTE (SOLIDARIO|EXTRAORDINARIO)` and on the period (128 starts in 2010).

**Bill texts.**

| Case | Address |
|---|---|
| `texto_pdf` is set | `/_ext/rest.hcdn.gob.ar/web/tramites-parlamentarios/render/adjunto/<texto_pdf>` |
| `texto_pdf` is empty | Open the Trámite Parlamentario issue named in the record: `/secparl/dsecretaria/s_t_parlamentario/tp-periodo-<period>-numero-<nnn>.html` (the yearly index is `tramites-parlamentarios-anio-<year>.html`). Each bill there links to its PDF on `rest.hcdn.gob.ar`; read the same path under `/_ext/rest.hcdn.gob.ar/` |

The signed list is at the end of the PDF. It can be shorter than the record's `firmantes` (0747-D-2022 prints three names, the record has four).

**Senate.** `https://www.senado.gob.ar/parlamentario/parlamentaria/` holds every Senate-origin bill since 1983 and every Chamber bill that reached the Senate; one record: `.../comisiones/verExp/49.20/CD/PL`. Use `curl`: Python `urllib` is served a CAPTCHA, which is never to be solved or evaded. The search form is a Symfony form with a CSRF token:

1. `curl -s -c cj.txt -b cj.txt -A 'Mozilla/5.0' https://www.senado.gob.ar/parlamentario/parlamentaria/ -o s0.html`, take `busqueda_proyectos[_token]` from it.
2. POST to `.../parlamentaria/avanzada` with that token, `busqueda_proyectos[palabra]=<term>`, `[opcion]=Y`, `[expedienteTipo]=PL` and the other fields empty. It matches whole words in the bill's one-line extract and shows ten rows.

**Search terms** (Spanish): `grandes fortunas`, `fortunas`, `grandes patrimonios`, `altos patrimonios`, `impuesto a la riqueza`, `aporte solidario`, `aporte extraordinario`, `bienes personales`, `patrimonio neto`, `millonarios`, `superricos`, `Zucman`. `patrimonio` mostly finds heritage bills; `aporte solidario` finds union dues.

**Laws.** `infoleg.gob.ar` and AFIP's library `biblioteca.afip.gob.ar/dcp/TOR_C_023966_1997_03_26`. The Boletín Oficial's front page loaded with `curl` on 14 December.

## 2. Debates and votes

| Record | Where | Notes |
|---|---|---|
| Chamber committee report (Orden del Día) | `/_ext/www3.hcdn.gob.ar/dependencias/dcomisiones/periodo-138/138-123.pdf` | Majority signers are named formal supporters; record them |
| Chamber session transcripts (Diario de Sesiones) | `/secparl/dtaqui/diario-de-sesiones.html`, then `/_ext/www3.hcdn.gob.ar/dependencias/dtaquigrafos/diarios/periodo-138/diario_<yyyymmddNN>.pdf` | Works for some sittings (30 November and 9 December 2020); 404 for 17 November 2020 |
| Chamber roll calls | `votaciones.hcdn.gob.ar`; also printed in the transcript | The host refused scripts; not tried in Chrome. The register's Chamber votes were read from the transcript on 2 November 2026 |
| Senate committee report | `senado.gob.ar/parlamentario/parlamentaria/ordenDelDiaResultadoLink/2020/622`, which links `.../parlamentaria/33699/downloadOrdenDia` | PDF, `curl` |
| Senate transcripts | `senado.gob.ar/parlamentario/sesiones/busquedaTac` lists every sitting; `.../sesiones/04-12-2020/26/downloadTac` | PDF, `curl`; inserted written speeches are at the end |
| Senate roll calls | `senado.gob.ar/votaciones/detalleActa/1257` | HTML, `curl` |

A speaker is introduced by "Tiene la palabra", and each turn starts `Sr. <name>.-` or `Sra. <name>.-`.

## 3. Members, parties, seats

`python skill/scripts/seats.py data/argentina` reads `diputados.gob.ar/diputados/` and `senado.gob.ar/senadores/listados/listaSenadoRes` (see `countries/ar.md`). `www.hcdn.gob.ar/diputados/` has the Chamber list in a browser. It prints birth dates; do not record them.

## 4. Other official records

AFIP/ARCA (Bienes Personales and Aporte Solidario statistics), the Ministerio de Economía and the court cases on Ley 27.605: not read.

## 5. Access notes

- Test order: (1) Senate with `curl`; (2) Chamber in Chrome; (3) if Chrome is blocked or times out, record the gap. The Internet Archive is for pages that are truly gone, not for pages that refuse us.
- Reading a PDF without saving it: for the Senate, `curl` into `pypdf` in memory (the installed `pdftotext` does not read from a pipe); for the Chamber, `fetch` the `_ext` address inside the open page and unpack the text there with `DecompressionStream`.
- `WebFetch` was no better than `curl` for the Chamber in November.
- Secondary sources (leads only): iprofesional.com, cronista.com, ambito.com, economis.com.ar, parlamentario.com, chequeado.com.

## 6. Coverage log

| Date | Run | Documents read | Result | Not read / open |
|---|---|---|---|---|
| 2026-11-12 | R017 | Senate record of 49/20 CD; text of 4534-D-2020 (Internet Archive copy); Senate bill search | Senate holds one wealth-tax bill | All Chamber records |
| 2026-12-14 | R023 | In full: 3963-D-2026 (IMAP), 0747-D-2022, 5967-D-2017, 0542-D-2019, Chamber O.D. 123, Senate O.D. 622, the supporters' speeches and inserted speeches of 4 December 2020. In part: 1338-D-2020 (articles), 1491-D-2017 (tax articles). Searched: Chamber bill search, 16 terms | 56 evidence rows, 4 new people | Chamber speeches of 17 November 2020; most opposition speeches in the Senate; Frente de Izquierda emergency bills that name a tax on fortunes as funding; 0738-S-2020's text; bills that only raise Bienes Personales (the search matches titles and summaries, so they were not all identified); bills before 2010 |
| 2026-12-19 | R024 | Ley 27.605 as published in the Boletín Oficial (opened in Chrome; `curl` gets 403 "Acceso automatizado no permitido"); Ley 23.966 Título VI in the AFIP legal library (`curl` works) | No new rows: the published text matches Orden del Día 622, and the law is signed only by the presiding officers (Ledesma Abdala, Massa) | Chamber speeches of 17 November 2020 (the transcript still answers 404 at `www4` and under `/_ext/www3`); opposition speeches in the Senate |

## 7. Known gaps and next steps

1. **Chamber debate of 17 November 2020:** try the transcript again; record the speeches and inserted speeches of supporters.
2. **Left bills:** read the texts of 6790-D-2024, 7091-D-2025, 6589-D-2025 and 0997-D-2025 and add signers where the bill itself creates a tax on large fortunes.
3. **Bienes Personales:** go through the bills that change Ley 23.966 and record those that raise rates or widen the tax (`defend_existing`).
4. **Resources page:** 1338-D-2020, 1491-D-2017 and 0747-D-2022 have no entry. Check first whether they have lapsed (the Chamber record still says `en trámite`).
