# -*- coding: utf-8 -*-
"""Checks B2AI output in _site: JSON-LD parses and matches the visible cards, llms.txt, about, 404."""
import json, re, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "_site")
errors = []

def err(m):
    errors.append(m)

def load(name):
    p = SITE / name
    if not p.exists():
        err(f"missing {name}")
        return ""
    return p.read_text(encoding="utf-8")

def jsonlds(text):
    out = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        try:
            out.append(json.loads(m.group(1)))
        except json.JSONDecodeError as e:
            err(f"JSON-LD parse error: {e}")
    return out

def walk(obj, acc=None):
    if acc is None:
        acc = []
    if isinstance(obj, list):
        for i in obj:
            walk(i, acc)
    elif isinstance(obj, dict):
        acc.append(obj)
        if "@graph" in obj:
            walk(obj["@graph"], acc)
        for v in obj.values():
            if isinstance(v, (dict, list)) and v is not obj.get("@graph"):
                walk(v, acc)
    return acc

def types(obj):
    t = obj.get("@type")
    if isinstance(t, list):
        return t
    return [t] if t else []

index = load("index.html")
lds = jsonlds(index)
if not lds:
    err("index.html has no JSON-LD")
nodes = []
for b in lds:
    walk(b, nodes)

stores = [n for n in nodes if "Store" in types(n) or "Organization" in types(n)]
if not stores:
    err("no Store/Organization in homepage JSON-LD")
else:
    st = stores[0]
    for k in ("url", "description", "email", "contactPoint", "address", "sameAs", "name"):
        if not st.get(k):
            err(f"Store missing {k}")
    if st.get("name") != "SkillPostApp":
        err(f"Store name is {st.get('name')!r}, expected SkillPostApp")
    if st.get("alternateName") != "SadeekShop":
        err(f"alternateName is {st.get('alternateName')!r}")
    if not (st.get("url") or "").startswith("https://www.skillpostapp.com"):
        err(f"Store url unexpected: {st.get('url')}")
    cp = st.get("contactPoint") or {}
    if not cp.get("email") or not cp.get("contactType"):
        err("contactPoint missing email or contactType")
    addr = st.get("address") or {}
    if addr.get("addressCountry") != "FI":
        err(f"addressCountry {addr.get('addressCountry')}")

faqs = [n for n in nodes if "FAQPage" in types(n)]
if not faqs:
    err("no FAQPage")
else:
    ents = faqs[0].get("mainEntity") or []
    if len(ents) != 6:
        err(f"FAQPage has {len(ents)} questions, expected 6")
    # match visible FAQ
    vis_q = re.findall(r'data-i18n="faq\.(\d+)q">([^<]+)', index)
    if len(vis_q) != 6:
        err(f"visible FAQ questions: {len(vis_q)}")
    for item, (num, qtext) in zip(ents, vis_q):
        if item.get("name") != html.unescape(qtext):
            err(f"FAQ q{num} JSON-LD {item.get('name')!r} != visible {qtext!r}")

# Visible cards vs Product nodes
articles = re.findall(r'<article\b([^>]*)>(.*?)</article>', index, re.S)
vis = []
for attrs, body in articles:
    pid_m = re.search(r'data-pid="([^"]+)"', attrs)
    name_m = re.search(r'<h3 class="card-title"[^>]*>(.*?)</h3>', body, re.S)
    price_m = re.search(r'<div class="price"( data-hold)?><bdi[^>]*>([^<]+)</bdi>', body)
    soon = bool(re.search(r'class="btn btn-soon"|tag-soon', body))
    buy = re.search(r'<a class="btn btn-buy" href="([^"]+)"', body)
    dl = re.search(r'<a class="btn btn-dl" href="([^"]+)"', body)
    vis.append({
        "id": pid_m.group(1) if pid_m else None,
        "name": html.unescape(re.sub(r"<[^>]+>", "", name_m.group(1)).strip()) if name_m else None,
        "price": (price_m.group(2).strip() if price_m else None),
        "soon": soon,
        "buy": buy.group(1) if buy else None,
        "dl": dl.group(1) if dl else None,
    })

products = [n for n in nodes if "Product" in types(n) and n.get("offers")]
# exclude nested unique
by_sku = {}
for n in products:
    sku = n.get("sku") or n.get("@id")
    by_sku[sku] = n
products = list(by_sku.values())
if len(products) != len(vis):
    err(f"Product nodes {len(products)} != visible cards {len(vis)}")

def parse_visible_price(s):
    if not s:
        return None
    if s in ("مجاني", "Free", "Ilmainen"):
        return 0, "EUR"
    m = re.search(r"([\d.,]+)\s*€|€\s*([\d.,]+)", s)
    if not m:
        return None
    raw = (m.group(1) or m.group(2)).replace(",", "")
    n = float(raw)
    return (int(n) if n.is_integer() else n), "EUR"

for card in vis:
    node = by_sku.get(card["id"])
    if not node:
        err(f"no JSON-LD Product for card {card['id']} ({card['name']})")
        continue
    if node.get("name") != card["name"]:
        err(f"{card['id']}: name {node.get('name')!r} != card {card['name']!r}")
    offer = node["offers"]
    if isinstance(offer, list):
        offer = offer[0]
    got_price = offer.get("price")
    exp = parse_visible_price(card["price"])
    if not exp:
        err(f"{card['id']}: could not parse visible price {card['price']!r}")
    else:
        n, cur = exp
        if got_price != n:
            err(f"{card['id']}: price {got_price!r} != visible {n!r} ({card['price']})")
        if offer.get("priceCurrency") != cur:
            err(f"{card['id']}: currency {offer.get('priceCurrency')}")
    avail = offer.get("availability") or ""
    if card["soon"]:
        if "PreOrder" not in avail:
            err(f"{card['id']}: soon card should be PreOrder, got {avail}")
        if offer.get("url"):
            err(f"{card['id']}: soon card should not have a buy url in Offer, got {offer.get('url')}")
    else:
        if "InStock" not in avail:
            err(f"{card['id']}: available card should be InStock, got {avail}")
        if card["buy"] and offer.get("url") != card["buy"]:
            err(f"{card['id']}: offer url {offer.get('url')!r} != buy button {card['buy']!r}")
        if card["dl"]:
            expected = card["dl"] if card["dl"].startswith("http") else "https://www.skillpostapp.com/" + card["dl"]
            if offer.get("url") != expected:
                err(f"{card['id']}: free offer url {offer.get('url')!r} != {expected!r}")

# Service pages
ship = load("shipops-sales.html")
slds = jsonlds(ship)
if not slds:
    err("shipops-sales.html has no JSON-LD")
else:
    n = slds[0]
    if "SoftwareApplication" not in types(n) and "Product" not in types(n) and "Service" not in types(n):
        err(f"shipops type {n.get('@type')}")
    offers = n.get("offers") or []
    vis_p = re.findall(r'<div class="p">(15\$|150\$)</div>', ship)
    if {o.get("price") for o in offers} != {15, 150}:
        err(f"shipops offer prices { [o.get('price') for o in offers] }")
    if any(o.get("priceCurrency") != "USD" for o in offers):
        err("shipops currency should be USD")

clean = load("data-cleaning.html")
clds = jsonlds(clean)
if not clds:
    err("data-cleaning.html has no JSON-LD")
else:
    n = clds[0]
    if "Service" not in types(n) and "Product" not in types(n):
        err(f"data-cleaning type {n.get('@type')}")
    if {o.get("price") for o in n.get("offers") or []} != {15, 35}:
        err(f"cleaning offer prices {[o.get('price') for o in (n.get('offers') or [])]}")
    if any(o.get("priceCurrency") != "EUR" for o in n.get("offers") or []):
        err("cleaning currency should be EUR")

# llms.txt
llms = load("llms.txt")
if not llms:
    pass
else:
    if "SkillPostApp" not in llms or "When to use" not in llms:
        err("llms.txt missing title or when-to-use")
    if "sadeekkasem@gmail.com" not in llms or "wa.me/358402550588" not in llms:
        err("llms.txt missing contact")
    if "sitemap.xml" not in llms:
        err("llms.txt missing sitemap")
    for card in vis:
        if card["name"] and card["name"] not in llms:
            err(f"llms.txt missing product {card['name']}")

# about
about = load("about.html")
if about:
    main = re.search(r"<main\b[^>]*>(.*?)</main>", about, re.S)
    body = main.group(1) if main else about
    text = html.unescape(re.sub(r"<script\b[^>]*>.*?</script>", "", body, flags=re.S))
    text = re.sub(r"<style\b[^>]*>.*?</style>", "", text, flags=re.S)
    vis_text = re.sub(r"<[^>]+>", " ", text)
    vis_text = re.sub(r"\s+", " ", vis_text).strip()
    # exclude nav leftovers if any; main should be enough
    if len(vis_text) < 500:
        err(f"about.html visible main text is {len(vis_text)} chars, need >500")
    for needle in ("Sadeek Trablsia", "فنلندا", "Excel", "ShipOps", "SkillPostApp"):
        if needle not in about:
            err(f"about.html missing {needle}")
    if "assistant.js" not in about:
        err("about.html missing help widget script")
    if 'href="about.html"' not in about:
        # footer/nav should link to itself; nav has about.html
        pass

# sitemap
sm = load("sitemap.xml")
if "about.html" not in sm:
    err("sitemap missing about.html")
if "2026-11-27" in sm:
    err("sitemap lastmod still 2026-11-27")
if "https://www.skillpostapp.com/about.html" not in sm:
    err("sitemap about loc missing")

# 404
four = load("404.html")
if not four:
    # may be copied as 404.html
    pass
else:
    if 'legacyHome' in four and '"/about"' in four.split("legacyHome")[1][:400]:
        err("404 legacyHome still contains /about")
    if "noorislamsite.com" in four and "location.replace" in four:
        # about must be handled before that redirect
        about_idx = four.find('path === "/about"')
        legacy_idx = four.find("legacyHome")
        if about_idx < 0:
            err("404 has no /about -> about.html guard")
        elif legacy_idx >= 0 and about_idx > legacy_idx:
            err("404 /about guard must run before legacyHome")

# widget still on homepage
if "assistant.js" not in index:
    err("index.html missing assistant.js")

if errors:
    print("FAIL:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("OK: JSON-LD, cards, services, llms.txt, about, sitemap, 404, widget")
print(f"  cards={len(vis)} products={len(products)} faq=6 about_main_checked")
