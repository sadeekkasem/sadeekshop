# Free-download offer until 10 Jan 2027 — how it works and how to switch it on

Nothing here is live until it is pushed (site) and applied/deployed (Supabase). Order matters: 1 → 2 → 3 → 4.

1. **Database** — apply `supabase/migrations/20261212145024_free_offer_reviews_and_leads.sql` (tables `reviews`, `free_offer_leads` with RLS). Tested on a local Postgres: `bash tests/offer_rls_test.sh`.
2. **Edge function** — deploy the folder `supabase/functions/free-offer/` (index.ts is the entry, handler.ts the logic) with *Verify JWT* off (same as `sales-webhook`). No secrets to add. It refuses everything after `2027-01-10T22:00:00Z` (= end of 10 Jan, Finland). Tested: `deno test --allow-env tests/free_offer_test.ts`.
3. **Files** — in the control panel (dashboard.html → المنتجات → edit → upload file) upload the FULL file of each template. A template gets the free button on the site only when it has an uploaded file. The offer covers the 21 Excel templates only: `kirjanpito-n8n`, `daily-autopost` (n8n) and `american-journal`, `masarifi` (Windows apps) are excluded in `src/offer_content.py` (EXCLUDE). The old `invoice-pro` file (`Mostaql_Excel_Experience_Proof.xlsx`) is not the template: upload the real one as a new version.
4. **Site** — merge this branch to `main`. The hourly build adds the button to every template that has a file; "نشر الآن" in the dashboard does it at once.

Ending: the browser removes the offer after the end time, the function refuses, and the next hourly build no longer prints it. Approved reviews stay on the product pages. `FREE_OFFER=0` switches the offer off for a build.

Reviews and emails: dashboard.html → 💬 الآراء. A review appears on the site only after «اعتماد». The email list can be copied there.

Preview of every template with a button (screenshots only): `FREE_OFFER_PREVIEW_ALL=1 python src/build.py _site_preview`.

## Buy buttons during the offer (sadeek, Dec 12 2026)
- While the offer is on, the buy button, the extra store links (Etsy / Gumroad / SIKKA) and the card-image link of each of the 21 templates are held back: hidden, no link, not clickable. Only the free button is shown. The 4 excluded packs keep their buy button.
- Build time: `held(p)` in src/build.py (same rule as the free button: the template has an uploaded file). After 10 Jan 2027 (Finland) or with `FREE_OFFER=0` the hourly build renders the buttons as before. Nothing to change by hand.
- Browser safety net: held links keep their address in `data-hold-href`; offer.js gives them back after the end date on a cached page. Article and tool pages simply have no buy button during the offer and get it back on the next hourly build.
- Tests: tests/offer_buy_hold_test.py (build level, offer on / FREE_OFFER=0 / after the end) and tests/offer_ui_test.py (browser, before and after the end).

## Price hidden during the offer (sadeek, Dec 12 2026)
- The price next to the free button is hidden for the 21 templates while the offer is on: card price, product-page price row (label included). Held with data-hold like the buy buttons; offer.js shows it again after the end date. Article and tool pages have no offer script, so their price is left out at build time and comes back with the hourly build after the end.
- FREE_OFFER=0 or after 10 Jan 2027: prices are shown as before. The 4 excluded packs keep their price.
