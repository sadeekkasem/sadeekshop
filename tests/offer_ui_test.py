# -*- coding: utf-8 -*-
"""Browser test of the free-download offer on a built site that has the offer switched on for every template:
    FREE_OFFER_PREVIEW_ALL=1 python src/build.py _site_preview && python tests/offer_ui_test.py _site_preview
The network is fake: nothing is sent to the real Supabase. Needs: pip install playwright (and its chromium)."""
import json, sys, threading, functools, http.server, socketserver, re
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "_site_preview").resolve()
SB = "https://opauvtpuiqrywpsgcorv.supabase.co"
END_MS = 1799618400000  # 2027-01-10T22:00:00Z
NEW4 = ("daily-autopost", "masarifi", "american-journal", "dental-clinic-manager")
errors, passed = [], 0

def check(cond, msg):
    global passed
    if cond: passed += 1
    else: errors.append(msg)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}/"

REVIEWS = [
    {"author": "<img src=x onerror=window.__xss=1>", "rating": 4, "body": "<b>bold?</b> line one\nline two", "created_at": "2026-12-20T10:00:00Z"},
    {"author": "Test", "rating": 5, "body": "fine", "created_at": "2026-12-21T10:00:00Z"},
]

def run():
    with sync_playwright() as p:
        b = p.chromium.launch()
        def new_page(now_ms=None, lang=None):
            ctx = b.new_context(viewport={"width": 1100, "height": 900})
            calls = []
            def route(r):
                req = r.request; u = req.url
                if u.startswith(SB + "/functions/v1/free-offer"):
                    if req.method == "OPTIONS": return r.fulfill(status=204, headers={"access-control-allow-origin": "*", "access-control-allow-headers": "*"})
                    calls.append(("offer", req.post_data_json))
                    return r.fulfill(status=200, headers={"access-control-allow-origin": "*", "content-type": "application/json"}, body=json.dumps({"url": BASE + "__dl"}))
                if u.startswith(SB + "/rest/v1/reviews"):
                    if req.method == "OPTIONS": return r.fulfill(status=204, headers={"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"})
                    if req.method == "POST":
                        calls.append(("review", req.post_data_json, dict(req.headers)))
                        return r.fulfill(status=201, headers={"access-control-allow-origin": "*"}, body="")
                    return r.fulfill(status=200, headers={"access-control-allow-origin": "*", "content-type": "application/json"}, body=json.dumps(REVIEWS))
                if u == BASE + "__dl": return r.fulfill(status=200, headers={"content-disposition": "attachment; filename=t.zip", "content-type": "application/zip"}, body="x")
                if u.startswith(BASE): return r.continue_()
                return r.fulfill(status=204, body="")   # goatcounter, fonts... nothing leaves the box
            ctx.route("**/*", route)
            if now_ms: ctx.add_init_script("(function(){var d=Date.now,t=%d;Date.now=function(){return t};})();" % now_ms)
            if lang: ctx.add_init_script("try{localStorage.setItem('lang','%s')}catch(e){}" % lang)
            pg = ctx.new_page(); return pg, calls, ctx

        # 1) offer on: homepage card, popup, validation, success
        pg, calls, ctx = new_page(now_ms=END_MS - 86400000)
        pg.goto(BASE + "index.html"); pg.wait_for_load_state("networkidle")
        btns = pg.locator("[data-free-open]")
        check(btns.count() == 25, f"free buttons on homepage (21 Excel templates + the 4 added on 12.12.2026): {btns.count()}")
        # sadeek (Dec 12 2026): during the offer the buy buttons of the 21 templates are hidden and cannot be clicked
        held_ids = [i for i in pg.eval_on_selector_all("[data-free-open]", "els => els.map(e => e.getAttribute('data-free-open'))")]
        for pid in held_ids:
            card = pg.locator(f'.card[data-pid="{pid}"]')
            check(card.locator("a.btn-buy:visible, .store:visible").count() == 0, f"{pid}: no visible buy/store button during the offer")
            check(card.locator("a[href^='http'][href*='sikka'], a[href^='http'][href*='payhip'], a[href^='http'][href*='etsy'], a[href^='http'][href*='gumroad']").count() == 0, f"{pid}: no store link left on the card")
            check(card.locator(".card-media").evaluate("e => e.tagName") == "DIV", f"{pid}: card image is not a link to a store")
            check(card.locator(".price:visible").count() == 0, f"{pid}: no visible price on the card during the offer")
        check(pg.locator("a.btn-buy[href]:visible").count() == len(pg.locator("a.btn-buy:visible").all()), "every visible buy button has a link")
        for ex in ("american-journal", "masarifi"):
            check(pg.locator(f'.card[data-pid="{ex}"] a.btn-buy:visible').count() == 0, f"{ex} (not in the offer): no SIKKA buy button (sales stopped 12.12.2026)")
        for ex in ("kirjanpito-n8n",):
            check(pg.locator(f'[data-free-open="{ex}"]').count() == 0 and pg.locator(f'.card[data-pid="{ex}"] .offer').count() == 0, f"{ex} is not part of the offer")
            check(pg.locator(f'.card[data-pid="{ex}"] .btn-buy').count() == 0, f"{ex} has no SIKKA buy button (sales stopped)")
        check(pg.locator(".card .offer-note").count() == 25, f"offer note on 25 cards: {pg.locator('.card .offer-note').count()}")
        for ex in NEW4:  # the 4 added on 12.12.2026: note + free button on the card, no 'coming soon', popup works up to the (faked) download link
            check(pg.locator(f'.card[data-pid="{ex}"] .offer-note').count() == 1 and pg.locator(f'.card[data-pid="{ex}"] [data-free-open="{ex}"]').count() == 1, f"{ex}: offer note and free button on the card")
            check(pg.locator(f'.card[data-pid="{ex}"] .btn-soon, .card[data-pid="{ex}"] .tag-soon').count() == 0, f"{ex}: not marked coming soon")
            n0 = len(calls)
            pg.locator(f'[data-free-open="{ex}"]').scroll_into_view_if_needed(); pg.locator(f'[data-free-open="{ex}"]').click()
            pg.fill("#foEmail", "a@b.co"); pg.check("#foConsent"); pg.click("#foGo"); pg.wait_for_selector("#foOk:not([hidden])")
            check(len(calls) == n0 + 1 and calls[-1][1]["slug"] == ex, f"{ex}: request carries its own slug")
            pg.reload(); pg.wait_for_load_state("networkidle")
        calls.clear()
        check(pg.locator(".offer-note").first.inner_text().replace("\u2066", "").replace("\u2069", "") == "مجاني للتجربة حتى 10/1/2027 — بدون أي التزام، كل ما نطلبه رأيك", "Arabic note text: " + pg.locator(".offer-note").first.inner_text())
        check(pg.locator(".btn-free").first.inner_text().strip() == "تحميل مجاني للتجربة", "free button label: " + pg.locator(".btn-free").first.inner_text())
        offer_copy = " ".join(pg.locator(".offer, .tag-free").all_inner_texts())
        check(not re.search(r"€|\$|بعدها|then|jälkeen", offer_copy), "no price or 'after' wording in the card offer copy: " + offer_copy[:120])
        check(pg.locator(".card .tag-free").count() == btns.count(), "tag on each card with a button")
        check(pg.locator("a.btn-buy[href], a[data-hold-href*='sikka'], a[href*='sikka']").count() == 0, "no SIKKA buy button or link anywhere on the homepage")
        btns.first.scroll_into_view_if_needed(); btns.first.click()
        check(pg.locator("#foDlg").evaluate("d=>d.open"), "popup opens")
        pg.click("#foGo"); check("بريد" in pg.inner_text("#foMsg") and calls == [], "bad email blocked, nothing sent")
        pg.fill("#foEmail", "a@b.co"); pg.click("#foGo"); check("حدّد" in pg.inner_text("#foMsg") and calls == [], "consent required, nothing sent")
        pg.check("#foConsent")
        pg.click("#foGo"); pg.wait_for_selector("#foOk:not([hidden])")
        check(len(calls) == 1 and calls[0][1]["email"] == "a@b.co" and calls[0][1]["lang"] == "ar" and re.match(r"^[a-z0-9-]+$", calls[0][1]["slug"]) and calls[0][1]["website"] == "", f"request body {calls}")
        check(pg.get_attribute("#foLink", "href").startswith(BASE), "download link set")
        check(not re.search(r"€|\$|بعدها", pg.inner_text("#foDlg")), "no price in the popup")
        check(pg.get_attribute("#foRev", "href").endswith("#reviews") and pg.get_attribute("#foRev", "href").startswith("product-"), "review link")
        ctx.close()

        # 1b) phone width: nothing makes the page wider than the screen (a hidden field once did)
        for url in ("index.html", "product-invoice-pro.html"):
            mctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            mctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(BASE) else r.fulfill(status=204, body=""))
            mp = mctx.new_page(); mp.goto(BASE + url); mp.wait_for_load_state("networkidle")
            check(mp.evaluate("document.documentElement.scrollWidth") <= 390, f"{url}: page wider than a 390px phone: {mp.evaluate('document.documentElement.scrollWidth')}")
            mctx.close()

        # 2) product page: list from the table (as text only), form posts a PENDING-compatible row, robot field blocks
        pg, calls, ctx = new_page(now_ms=END_MS - 86400000)
        pg.goto(BASE + "product-invoice-pro.html"); pg.wait_for_selector("#rvList li")
        check(pg.locator("#rvList li").count() == 2, "two approved reviews shown")
        check(pg.locator("a.btn-buy:visible, .store:visible, .stores-alt:visible").count() == 0, "product page: no visible buy/store button during the offer")
        check(pg.locator(".pp-actions a[href*='sikka'], .pp-actions a[href*='payhip'], .pp-actions a[href*='etsy'], a.btn-buy[href], a.store[href]").count() == 0, "product page: no store link in the page (nothing to click)")
        check(pg.locator(".btn-free:visible").count() == 1, "product page: the free button is the only action")
        check(pg.locator(".price:visible, .pp-row:has(.price):visible").count() == 0, "product page: no visible price during the offer")
        check(pg.evaluate("window.__xss") is None and pg.locator("#rvList img").count() == 0, "review text is never run as HTML")
        check("<b>bold?</b>" in pg.inner_text("#rvList"), "html shown as plain text")
        pg.click("#rvGo"); check("5" in pg.inner_text("#rvMsg") and not calls, "empty review blocked")
        pg.fill("#rvName", "Ali"); pg.fill("#rvBody", "Works well"); pg.locator("#rvStars label").nth(3).click()
        pg.click("#rvGo"); pg.wait_for_selector("#rvMsg.ok")
        r = [c for c in calls if c[0] == "review"]
        check(len(r) == 1 and r[0][1] == {"product_slug": "invoice-pro", "author": "Ali", "rating": 4, "body": "Works well", "lang": "ar"}, f"review row {r}")
        check(r and "status" not in r[0][1], "status is never sent by the page (database default 'pending')")
        ctx.close()

        # 3) after the end: offer parts removed, buy buttons stay, existing reviews still shown, no form
        for url in ("index.html", "product-invoice-pro.html"):
            pg, calls, ctx = new_page(now_ms=END_MS + 1000)
            pg.goto(BASE + url); pg.wait_for_load_state("networkidle")
            check(pg.locator("[data-offer]").count() == 0 and pg.locator("[data-free-open]").count() == 0, f"{url}: nothing of the offer left after the end")
            if url == "index.html":
                check(pg.locator("[data-hold]").count() == 0, "index: nothing held after the end")
                check(pg.locator('.card[data-pid="invoice-pro"] a.btn-buy').count() == 0, "index: invoice-pro buy button stays away after the end (SIKKA sales stopped)")
                check(pg.locator('.card[data-pid="invoice-pro"] .card-media').evaluate("e => e.tagName") == "DIV", "card image stays plain (rebuild restores the link)")
                check(pg.locator('.card[data-pid="invoice-pro"] .price:not([data-hold])').count() == 1 and "€" in pg.locator('.card[data-pid="invoice-pro"] .price').inner_text(), "index: invoice-pro price is back after the end")
            else:
                check(pg.locator("a.btn-buy").count() == 0 and pg.locator("[data-hold]").count() == 0, f"{url}: no SIKKA buy button after the end (sales stopped)")
                check(pg.locator(".pp-row .price:visible").count() == 1 and "€" in pg.locator(".pp-row .price").inner_text(), f"{url}: price is back after the end")
            if "product" in url: pg.wait_for_selector("#rvList li"); check(pg.locator("#rvForm").count() == 0, "review form removed after the end")
            ctx.close()

        # 4) languages: English and Finnish texts exist and switch
        for lang, expect in (("en", "Free to try until 10 Jan 2027 — no obligation, we just ask for your honest review"), ("fi", "Ilmainen kokeilu 10.1.2027 asti — ei velvoitetta, pyydämme vain rehellisen mielipiteesi")):
            pg, calls, ctx = new_page(now_ms=END_MS - 86400000, lang=lang)
            pg.goto(BASE + "index.html"); pg.wait_for_load_state("networkidle")
            check(pg.locator(".offer-note").first.inner_text() == expect, f"{lang} note: {pg.locator('.offer-note').first.inner_text()}")
            check(pg.evaluate("document.documentElement.dir") == "ltr", f"{lang} is left-to-right")
            ctx.close()
        b.close()

try:
    run()
finally:
    srv.shutdown()
html = (SITE / "index.html").read_text(encoding="utf-8") + (SITE / "product-invoice-pro.html").read_text(encoding="utf-8") + (SITE / "assets" / "offer.js").read_text(encoding="utf-8")
vis = re.sub(r"<script[^>]*>.*?</script>|<style.*?</style>", "", html, flags=re.S)
check(not re.search(r"\bAI\b|artificial|ذكاء اصطناعي|Codex|ChatGPT|GPT", re.sub(r"<[^>]+>", " ", vis) + (SITE / "assets" / "offer.js").read_text(encoding="utf-8"), re.I), "no mention of AI in the offer texts")
print(f"passed {passed}, failed {len(errors)}")
for e in errors: print("FAIL:", e)
sys.exit(1 if errors else 0)
