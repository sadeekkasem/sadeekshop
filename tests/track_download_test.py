# -*- coding: utf-8 -*-
"""Browser test of the visit counter (assets/track.js): free-download clicks are saved as kind "click", store "download",
and the existing visit / seen / store-click counting still works.
    python src/build.py _site && python tests/track_download_test.py _site
The network is fake: requests to Supabase are caught and recorded, nothing is sent. Needs playwright and its chromium.
The counter only runs on https and skips automated browsers, so the test serves the site as https://www.skillpostapp.com
from the local folder and makes the page look like a normal browser."""
import sys, json, functools, http.server, socketserver, threading, ssl, subprocess, tempfile, os
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve()
SB = "opauvtpuiqrywpsgcorv.supabase.co"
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
tmp = tempfile.mkdtemp()
subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", "/CN=www.skillpostapp.com",
                "-keyout", f"{tmp}/k.pem", "-out", f"{tmp}/c.pem"], check=True, capture_output=True)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(f"{tmp}/c.pem", f"{tmp}/k.pem")
srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "https://www.skillpostapp.com/"

events = []
def run():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--ignore-certificate-errors",
                                    f"--host-resolver-rules=MAP www.skillpostapp.com 127.0.0.1:{PORT}, MAP {SB} 127.0.0.1:9"])
        c = b.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36", ignore_https_errors=True, viewport={"width": 1280, "height": 900}, accept_downloads=True)
        c.add_init_script("Object.defineProperty(Navigator.prototype,'webdriver',{get:()=>false});")
        def on_request(q):
            if "/rest/v1/events" in q.url and q.method == "POST":
                try: events.extend(json.loads((q.post_data_buffer or b"[]").decode("utf-8")))
                except Exception as ex: print("parse", ex)
        c.on("request", on_request)
        # nothing reaches the real Supabase: every call to it is answered locally
        c.route(f"https://{SB}/**", lambda r: r.fulfill(status=201, headers={"access-control-allow-origin": "*", "access-control-allow-headers": "*"}, body="" if "/events" in r.request.url else "[]"))
        pg = c.new_page()
        pg.goto(BASE, wait_until="load"); pg.wait_for_timeout(800)
        check(any(e["kind"] == "view" for e in events), "home page visit (view) is counted")

        # free-download button on a card
        btn = pg.locator('[data-free-open="american-journal"]').first
        btn.scroll_into_view_if_needed(); btn.click(); pg.wait_for_timeout(600)
        dl = [e for e in events if e["kind"] == "click" and e.get("store") == "download"]
        check(len(dl) == 1 and dl[0]["product"] == "american-journal", f"card free-download button counted once for american-journal, got {dl}")
        check(pg.locator("dialog#foDlg[open]").count() == 1, "the download dialog still opens")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(300)

        # direct download link of a free calculator (card button)
        a = pg.locator('article[data-pid="free-dish-cost"] a.btn-dl[download]').first
        a.scroll_into_view_if_needed()
        with pg.expect_download():
            a.click()
        pg.wait_for_timeout(500)
        dl = [e for e in events if e["kind"] == "click" and e.get("store") == "download"]
        check(len(dl) == 2 and dl[1]["product"] == "free-dish-cost", f"direct download counted for free-dish-cost, got {dl}")

        # product page: free-download button
        pg.goto(BASE + "product-dental-clinic-manager.html", wait_until="load"); pg.wait_for_timeout(500)
        pg.locator('[data-free-open="dental-clinic-manager"]').first.click(); pg.wait_for_timeout(500)
        dl = [e for e in events if e["kind"] == "click" and e.get("store") == "download"]
        check(len(dl) == 3 and dl[2]["product"] == "dental-clinic-manager", f"product page free-download counted, got {dl}")
        check(pg.locator("dialog#foDlg[open]").count() == 1, "product page download dialog still opens")

        # product page: direct download
        pg.goto(BASE + "product-free-profit-margin-mini.html", wait_until="load"); pg.wait_for_timeout(500)
        with pg.expect_download():
            pg.locator("a.btn-dl[download]").first.click()
        pg.wait_for_timeout(500)
        dl = [e for e in events if e["kind"] == "click" and e.get("store") == "download"]
        check(len(dl) == 4 and dl[3]["product"] == "free-profit-margin-mini", f"product page direct download counted, got {dl}")

        # seen events still recorded
        pg.goto(BASE, wait_until="load")
        pg.locator('article[data-pid="dental-clinic-manager"]').scroll_into_view_if_needed(); pg.wait_for_timeout(500)
        pg.evaluate("window.dispatchEvent(new Event('pagehide'))"); pg.wait_for_timeout(500)
        check(any(e["kind"] == "seen" for e in events), "card impressions (seen) still counted")
        views_before = sum(1 for e in events if e["kind"] == "view")
        pg.goto(BASE + "product-pulse-crm.html", wait_until="load"); pg.wait_for_timeout(800)
        check(sum(1 for e in events if e["kind"] == "view") == views_before, "a product page visit is not counted as a visit (as before)")
        b.close()

try:
    run()
finally:
    srv.shutdown()
print(f"passed {passed}, failed {len(errors)}")
for e in errors: print(" -", e)
sys.exit(1 if errors else 0)

