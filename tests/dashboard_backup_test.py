# -*- coding: utf-8 -*-
"""Browser test of the backup buttons in dashboard.html (download all as ZIP, download one file). Fake database, no login, no network.
    python src/build.py _site && python tests/dashboard_backup_test.py _site path/to/jszip.min.js
Needs playwright and its chromium. The second argument is a local copy of jszip 3.10.1 (dist/jszip.min.js)."""
import sys, io, json, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE, JSZIP = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).read_text(encoding="utf-8")
errors, passed = [], 0
def check(c, m):
    global passed
    if c: passed += 1
    else: errors.append(m)

MOCK = """(bad) => {
  window.calls = [];
  const P = [
    {slug:'a-one', name_ar:'قالب أول', price_eur:5, version:2, file_path:'a-one/v2-one.xlsx', active:true, category:'acc', product_type:'excel', badges:[], languages:['ar'], gallery:[]},
    {slug:'b-two', name_ar:'=HYPERLINK("x")', price_eur:5, version:1, file_path:'b-two/v1-two.zip', active:true, category:'acc', product_type:'excel', badges:[], languages:['ar'], gallery:[]},
    {slug:'c-none', name_ar:'بلا ملف', price_eur:5, version:0, file_path:null, active:false, category:'acc', product_type:'excel', badges:[], languages:['ar'], gallery:[]}];
  const files = [{product_slug:'a-one',version:2,file_path:'a-one/v2-one.xlsx',created_at:'2026-12-01'},{product_slug:'a-one',version:1,file_path:'a-one/v1-one.xlsx',created_at:'2026-11-01'}];
  const q = (t, r) => { const o = {}; for (const m of ['select','order','eq','limit']) o[m] = () => o;
    for (const m of ['insert','update','delete','upsert']) o[m] = () => { window.calls.push(m); return o; };
    o.then = (a, b) => Promise.resolve(r).then(a, b); return o; };
  return {
    from: t => q(t, {data: t === 'products' ? P : t === 'product_files' ? files : [], error: null}),
    storage: {from: b => ({
      download: async path => { window.calls.push('download:' + b + ':' + path);
        if (bad.includes(path)) return {data: null, error: {message: 'Object not found'}};
        if (bad.includes('empty:' + path)) return {data: new Blob([]), error: null};
        return {data: new Blob(['DATA ' + path]), error: null}; },
      remove: async () => { window.calls.push('remove'); return {}; }, upload: async () => { window.calls.push('upload'); return {}; }})}};
}"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    src = (SITE / "dashboard.html").read_text(encoding="utf-8")
    assert src.count("\nboot();\n})();") == 1, "dashboard script shape changed"
    src = src.replace("\nboot();\n})();", "\nwindow.__dash={load:function(){show(true);return loadProducts();},edit:function(i){openDlg(products[i]);},setSb:function(x){sb=x;}};\nboot();\n})();")
    def page(bad):
        pg = b.new_page(accept_downloads=True); pg.errs = []
        pg.on("pageerror", lambda e: pg.errs.append(str(e)[:200]))
        pg.route("**/*", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=src) if r.request.url.endswith("/t.html")
                 else r.fulfill(status=200, content_type="application/javascript", body=JSZIP) if "jszip" in r.request.url
                 else r.fulfill(status=200, content_type="application/javascript", body="window.supabase={createClient:function(){return {auth:{getSession:async()=>({data:{session:null}}),onAuthStateChange:function(){}}}}};") if "supabase" in r.request.url
                 else r.fulfill(status=404, body=""))
        pg.goto("http://dash.test/t.html"); pg.wait_for_timeout(300)
        pg.evaluate("bad => window.__dash.setSb((" + MOCK + ")(bad))", bad)
        pg.evaluate("window.__dash.load()"); pg.wait_for_timeout(200)
        return pg
    def zip_of(pg):
        with pg.expect_download() as d: pg.click("#bkAll")
        pg.wait_for_selector("#bkMsg:not([hidden])")
        return d.value.suggested_filename, zipfile.ZipFile(io.BytesIO(Path(d.value.path()).read_bytes()))

    pg = page([]); name, z = zip_of(pg)
    check(name.startswith("SkillPost-Backup-") and "INCOMPLETE" not in name, name)
    check(set(z.namelist()) >= {"a-one/v2-one.xlsx", "b-two/v1-two.zip", "_list.csv", "_products.json"}, z.namelist())
    check(z.read("a-one/v2-one.xlsx") == b"DATA a-one/v2-one.xlsx", "content")
    csv = z.read("_list.csv").decode("utf-8-sig")
    check("قالب أول" in csv and '"no file"' in csv and "\"'=HYPERLINK" in csv, csv)
    check(len(json.loads(z.read("_products.json"))) == 3, "products json")
    m = pg.inner_text("#bkMsg"); check("كاملة: 2" in m and "بلا ملف مرفوع (1)" in m, m)
    check(pg.is_enabled("#bkAll") and "نسخة احتياطية" in pg.inner_text("#bkAll"), "button restored")
    check(pg.locator("#pBody button", has_text="تنزيل").count() == 2, "one download button per product with a file")
    with pg.expect_download() as d: pg.locator("#pBody button", has_text="تنزيل").first.click()
    check(d.value.suggested_filename == "a-one-v2-one.xlsx", d.value.suggested_filename)
    if len(sys.argv) > 3: pg.set_viewport_size({"width": 1200, "height": 620}); pg.screenshot(path=sys.argv[3])
    pg.evaluate("window.__dash.edit(0)"); pg.wait_for_timeout(300)
    check(pg.locator("#fileList button", has_text="تنزيل").count() == 2, "download button on every version")
    with pg.expect_download() as d: pg.locator("#fileList button", has_text="تنزيل").nth(1).click()
    check(d.value.suggested_filename == "a-one-v1-one.xlsx", d.value.suggested_filename)
    c = pg.evaluate("window.calls"); check(all(x.startswith("download:paid-files:") for x in c), f"read only: {c}")
    check(not pg.errs, pg.errs)

    for bad in ("b-two/v1-two.zip", "empty:b-two/v1-two.zip"):
        pg = page([bad]); name, z = zip_of(pg)
        check("INCOMPLETE" in name, name); m = pg.inner_text("#bkMsg")
        check("ناقصة: نزل 1 من 2" in m and "HYPERLINK" in m, m); check("FAILED" in z.read("_list.csv").decode(), "list marks failure")

    pg = page(["a-one/v2-one.xlsx", "b-two/v1-two.zip"]); got = []; pg.on("download", lambda d: got.append(1))
    pg.click("#bkAll"); pg.wait_for_selector("#bkMsg:not([hidden])"); pg.wait_for_timeout(300)
    check(not got and "لم تُنشأ" in pg.inner_text("#bkMsg"), "all refused: no zip, clear message")
    b.close()
print(f"passed {passed}, failed {len(errors)}")
for e in errors: print(" -", e)
sys.exit(1 if errors else 0)
