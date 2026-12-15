# New Zealand: seats and geography

## Seats
parliament.nz answers scripts with a bot check, so the adapter (`new_zealand()` in `skill/scripts/seats.py`) fetches nothing. It reads pages saved from your own browser. If the browser shows a CAPTCHA, solve it yourself or leave the data as it is; do not use a reader proxy or a mirror.

1. Open the current list, https://www3.parliament.nz/en/mps-and-electorates/members-of-parliament , and save it with Ctrl+S ("Webpage, HTML only").
2. Open the former list, https://www3.parliament.nz/en/mps-and-electorates/former-members-of-parliament/ , and save every page of it (200 rows a page: `?page=2` and so on).
3. Optional: save the page of a newly lit member, which has the date they were first elected. Without it the adapter keeps the start date the register holds, and a new member's start stays empty.
4. Run it, one `--local URL=FILE` for each saved page (`--dry-run` first):

```powershell
python skill/scripts/seats.py data/new-zealand --local "https://www3.parliament.nz/en/mps-and-electorates/members-of-parliament=members.html" --local "https://www3.parliament.nz/en/mps-and-electorates/former-members-of-parliament/=former1.html" --local "https://www3.parliament.nz/en/mps-and-electorates/former-members-of-parliament/?page=2=former2.html" --dry-run
```

The adapter counts party rows from the current list. The stated House size supplies the total; a difference of one or two is Vacant. It stops if a page is missing or incomplete, or if the roster has repeated members. Labour Party is normalised to Labour, NZ First Party to New Zealand First and non-party-affiliated members to Independent. Other labels match the actors. A new party needs a colour and a place in the adapter's order. The CSV citations are Parliament's own addresses. No party roster is evidence of wealth-tax support.

Historical Wellington offices are maintained separately in positions.csv and are preserved by parliamentary refreshes: Wade-Brown's mayoralty and two councillor periods are from DPMC's 2017 honours citation; Paul's term is from Wellington City Council's 2023/24 annual report, volume 1 p142. There is no council seat chart. Findlay and Billot are candidates/party officers without a verified elected office: do not invent positions for them.

## Geography
All 67 territorial authorities are map units; 16 regions are overlays. Stats NZ official three-digit territorial codes (2026), two-digit regional codes (2025), CC BY 4.0. Sources: ArcGIS items b7f8726da7f6467a9cb42221b0013938 (territorial) and e83157765acf4fca90a255888a368182 (regional). Download the agency layers, retain official names/codes, project to NZTM2000 and simplify for display. Clip coastal regional overlays to the territorial union without moving inland regional lines. Cross-region territorial authorities and Chatham Islands remain country children rather than receiving a false single region. Boundaries retain licence/source attribution. See data/new-zealand/area_profile.md for the five-city sample and pending coverage.
