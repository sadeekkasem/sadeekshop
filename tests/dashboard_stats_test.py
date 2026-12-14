# -*- coding: utf-8 -*-
"""Browser test of the dashboard statistics tab (dashboard.html): the top boxes must show numbers, not "undefined" or "NaN".
    python src/build.py _site && python tests/dashboard_stats_test.py _site
Runs the real loadStats() of the built dashboard with a fake database (a mocked sb), so no login and no network are needed.
Needs playwright and its chromium. Optional 2nd argument: another dashboard.html to test (e.g. the live one)."""
import sys, threading, functools, http.server, socketserver
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve()
PAGE = sys.argv[2] if len(sys.argv) > 2 else "dashboard.html"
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

MOCK = """
(() => {
  const stats = {views: 100, clicks: 9, by_day: [], by_ref: [], by_device: [], by_lang: [], by_page: [],
                 by_store: [{k: 'download', n: 3}],
                 by_product: [{k: 'american-journal', seen: 50, clicks: 4}, {k: 'free-dish-cost', seen: 40, clicks: 5}]};
  const downloads = [{product: 'american-journal'}, {product: 'american-journal'}, {product: 'free-dish-cost'}];
  function q(result) {
    const o = {};
    for (const m of ['select','order','limit','eq','gte','lt','neq','in','is']) o[m] = () => o;
    o.then = (res, rej) => Promise.resolve(result).then(res, rej);
    return o;
  }
  return {
    rpc: async () => ({data: stats, error: null}),
    from: (table) => q(table === 'events' ? {data: downloads, error: null} : {data: [], error: null}),
  };
})()
"""

try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page()
        pgerrors = []
        pg.on("pageerror", lambda e: pgerrors.append(str(e)[:120]))
        pg.route("https://cdn.jsdelivr.net/**", lambda r: r.fulfill(status=200, content_type="application/javascript",
                 body="window.supabase={createClient:function(){return {auth:{getSession:async()=>({data:{session:null}}),onAuthStateChange:function(){}},from:function(){},rpc:async function(){return {}}}}};"))
        # the dashboard script is wrapped in a closure: serve a copy that exposes loadStats and lets the test swap in the fake database
        src = (SITE / PAGE).read_text(encoding="utf-8")
        assert src.count("\nboot();\n})();") == 1, "dashboard script shape changed"
        src = src.replace("\nboot();\n})();", "\nwindow.__dash = {load: function(){ return loadStats(); }, setSb: function(x){ sb = x; }};\nboot();\n})();")
        pg.route("**/__dash_test.html", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=src))
        pg.goto(f"http://127.0.0.1:{PORT}/__dash_test.html", wait_until="load")
        pg.wait_for_timeout(500)
        pg.evaluate("window.__dash.setSb(" + MOCK.strip() + ")")
        pg.evaluate("window.__dash.load()")
        pg.wait_for_timeout(500)
        kpi = pg.evaluate("[...document.querySelectorAll('#sKpi .stat')].map(s=>[s.querySelector('span').textContent, s.querySelector('b').textContent])")
        print("KPI:", kpi)
        d = dict((k, v) for k, v in kpi)
        text = " ".join(v for _, v in kpi)
        check("undefined" not in text, f"no box shows undefined: {kpi}")
        check("NaN" not in text, f"no box shows NaN: {kpi}")
        check(d.get("ضغط «اشترِ»") == "6", f"store clicks = 9 - 3 downloads = 6, got {d.get('ضغط «اشترِ»')}")
        check(d.get("تحميل") == "3", f"downloads = 3, got {d.get('تحميل')}")
        check(d.get("نسبة الضغط") == "6.0%", f"click rate = 6/100 = 6.0%, got {d.get('نسبة الضغط')}")
        rows = pg.evaluate("[...document.querySelectorAll('#sFunnel tr')].map(r=>[...r.children].map(c=>c.textContent))")
        print("table:", rows)
        aj = [r for r in rows if len(r) > 3 and r[1] == "50"]  # american-journal: seen 50
        check(bool(aj) and aj[0][2] == "2" and aj[0][3] == "2", f"product table: american-journal store clicks 4-2=2, downloads 2, got {aj}")
        check(not pgerrors, f"no JS errors: {pgerrors}")
        b.close()
finally:
    srv.shutdown()
print(f"passed {passed}, failed {len(errors)}")
for e in errors: print(" -", e)
sys.exit(1 if errors else 0)

