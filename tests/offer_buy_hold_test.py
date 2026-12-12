# -*- coding: utf-8 -*-
"""Build-level test: while the offer is on, the 25 free products have no buy link in the built HTML; with FREE_OFFER=0 or after 10 Jan 2027 they are rendered as before.
    python tests/offer_buy_hold_test.py        (builds three temporary sites with src/build.py, no network writes)"""
import os, re, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SIM_FILES = "daily-autopost,masarifi,american-journal,dental-clinic-manager"  # the 4 added on 12.12.2026: simulated as uploaded (no database change)
NEW4 = ("daily-autopost", "masarifi", "american-journal", "dental-clinic-manager")
errors, passed = [], 0
def check(c, m):
    global passed
    if c: passed += 1
    else: errors.append(m); print("FAIL", m)
def build(name, **env):
    out = Path(tempfile.gettempdir()) / ("bh_" + name)
    e = dict(os.environ, **env)
    for k in ("FREE_OFFER", "FREE_OFFER_PREVIEW_ALL", "FREE_OFFER_TODAY"): e.pop(k, None)
    e["SIM_FILES"] = SIM_FILES
    e.update(env)
    r = subprocess.run([sys.executable, "tests/build_sim.py", str(out)], cwd=ROOT, env=e, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-800:], r.stderr[-800:]); sys.exit(1)
    return out
STORE = re.compile(r'(?<![-\w])href="https?://[^"]*(sikka|payhip|etsy|gumroad)[^"]*"', re.I)
def card_html(site, pid):
    h = (site / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<article class="card[^"]*"[^>]*data-pid="%s".*?</article>' % re.escape(pid), h, re.S)
    return m.group(0) if m else ""
def pp_actions(site, pid):
    h = (site / f"product-{pid}.html").read_text(encoding="utf-8")
    m = re.search(r'<div class="actions pp-actions">.*?</div>', h, re.S)
    return (m.group(0) if m else "") + "".join(re.findall(r'<div class="stores-alt".*?</div>', h, re.S))

on = build("on", FREE_OFFER_PREVIEW_ALL="1")
off = build("off", FREE_OFFER="0", FREE_OFFER_PREVIEW_ALL="1")
after = build("after", FREE_OFFER_TODAY="2027-01-11", FREE_OFFER_PREVIEW_ALL="1")
free_ids = [p for p in re.findall(r'data-free-open="([^"]+)"', (on / "index.html").read_text(encoding="utf-8"))]
check(len(set(free_ids)) == 25, f"25 products have the free button while the offer is on: {len(set(free_ids))}")
check(all(n in free_ids for n in NEW4), "the 4 added products have the free button")
for pid in sorted(set(free_ids)):
    c = card_html(on, pid)
    check(c != "" and not STORE.search(c), f"{pid}: card has no store link during the offer")
    check("data-hold" in c or "btn-buy" not in c, f"{pid}: buy parts are held (hidden) during the offer")
    pa = pp_actions(on, pid)
    check(pa != "" and not STORE.search(pa), f"{pid}: product page has no store link during the offer")
    check(re.search(r'<div class="price" data-hold>', c) is not None and not re.search(r'<div class="price">', c), f"{pid}: card price is hidden during the offer")
    ph = (on / f"product-{pid}.html").read_text(encoding="utf-8")
    check('<div class="pp-row" data-hold>' in ph, f"{pid}: product page price row is hidden during the offer")
for ex in ("kirjanpito-n8n",):
    c = card_html(on, ex)
    check(c != "" and STORE.search(c) is None, f"{ex}: SIKKA sales stopped (12.12.2026), no buy link")
    check(re.search(r'<div class="price">', c) is not None and "data-free-open" not in c, f"{ex}: not in the offer, keeps its price")
c = card_html(on, "dental-clinic-manager")
check("tag-soon" not in c and "btn-soon" not in c and "btn-notify" not in c, "dental: not marked 'coming soon' while it is free")
for name, site in (("FREE_OFFER=0", off), ("after the end date", after)):
    idx = (site / "index.html").read_text(encoding="utf-8")
    check("data-hold" not in idx and "data-free-open" not in idx, f"{name}: nothing held, no free button in the page")
    ok = sum(1 for pid in set(free_ids) if STORE.search(card_html(site, pid)) and "btn-buy" in card_html(site, pid))
    check(ok == 0, f"{name}: SIKKA sales stopped, buy buttons do not come back on the cards ({ok}/25 have store links)")
    for pid in sorted(set(free_ids))[:3]:
        check(STORE.search(pp_actions(site, pid)) is None, f"{name}: {pid} product page has no SIKKA buy link")
    check("data-hold" not in idx and all(re.search(r'<div class="price">', card_html(site, pid)) for pid in set(free_ids)), f"{name}: card prices are shown again")
    check(all('<div class="pp-row">' in (site / f"product-{pid}.html").read_text(encoding="utf-8") and "€" in (site / f"product-{pid}.html").read_text(encoding="utf-8") for pid in set(free_ids)), f"{name}: product page prices are shown again")
print(f"passed {passed}, failed {len(errors)}")
sys.exit(1 if errors else 0)
