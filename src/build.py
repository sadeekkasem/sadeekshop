# -*- coding: utf-8 -*-
import json, html, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
# usage: python src/build.py <output folder>   (default: _site next to src)
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_site"))
from content import *
import services_content as SC
T.update(SC.S)
import offer_content as FO
T.update(FO.S)
import cro_content as CRO
T.update(CRO.S)
REQ_TYPES.insert(REQ_TYPES.index("other"), "landing")
if SC.SIKKA_ONLY:
    PAYHIP_STORE = ETSY_SHOP = ""  # no Payhip/Etsy links anywhere on the site
    for _p in PRODUCTS:
        for _k in ("payhip", "etsy", "gumroad", "store_url"):
            _p[_k] = ""
        _p["primary"] = "sikka"
        if not _p.get("sikka") and not _p.get("download"):
            _p["status"] = "soon"
def _offer_running():
    if os.environ.get("FREE_OFFER") == "0":
        return False
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return FO.is_on(os.environ.get("FREE_OFFER_TODAY") or datetime.now(ZoneInfo("Europe/Helsinki")).date().isoformat())
SIKKA_OFF = bool(getattr(SC, "SIKKA_SALES_OFF", False)) and (_offer_running() or not getattr(SC, "SIKKA_BACK_AFTER_OFFER", False))
if SIKKA_OFF:
    SIKKA_SHOP = ""  # no SIKKA store link in the hero, the footer, JSON-LD sameAs, llms.txt or the assistant
    for _p in PRODUCTS:
        _p["_sikka_saved"] = _p.get("sikka", "")
        _p["sikka"] = ""  # in memory only: products.json and the control panel keep their SIKKA links
import catalog
import b2ai
import seo as SEO
catalog.prepare_assets(OUT)
SITE_URL = "https://www.skillpostapp.com/"
L = "ar"
def t(k): return T[k][L]
def e(s): return html.escape(s, quote=True)
def tx(k, tag="span", cls="", attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{k}"{attrs}>{e(t(k))}</{tag}>'

ICON = {
 "pause": '<path d="M9 6v12M15 6v12"/>',
 "play": '<path d="M8 5l11 7-11 7z"/>',
 "lock": '<path d="M7 11V8a5 5 0 0 1 10 0v3"/><rect x="4" y="11" width="16" height="10" rx="2"/><circle cx="12" cy="16" r="1.5"/>',
 "cell": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 4v16"/><rect x="10" y="11" width="10" height="8" fill="#ffd54a" stroke="none"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
 "receipt": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
 "download": '<path d="M12 4v11M7 10l5 5 5-5"/><path d="M4 19h16"/>',
 "shield": '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/><path d="M3 4h2l2.5 11h11L21 7H6.2"/>',
 "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "chev": '<path d="M6 9l6 6 6-6"/>',
 "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
 "x": '<path d="M6 6l12 12M18 6L6 18"/>',
 "gift": '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M5 12v9h14v-9M12 8v13M12 8S10.5 3 8 4s0 4 4 4zm0 0s1.5-5 4-4 0 4-4 4z"/>',
}
def icon(n, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>'

def price(p):
    if not p:
        return {"ar": "مجاني", "en": "Free", "fi": "Ilmainen"}
    return {"ar": f"{p} €", "en": f"€{p}", "fi": f"{p} €"}

VIA = {"payhip": "Payhip", "etsy": "Etsy", "sikka": "SIKKA", "gumroad": "Gumroad"}

def buy_link(p):
    k = p.get("primary")  # the sale link typed in the control panel comes first
    if k in VIA and p.get(k):
        return p[k], VIA[k]
    if k == "store_url" and p.get("store_url"):
        from urllib.parse import urlparse
        return p["store_url"], (urlparse(p["store_url"]).hostname or "").removeprefix("www.")
    if p.get("payhip"):
        return p["payhip"], "Payhip"
    if p.get("etsy"):
        return p["etsy"], "Etsy"
    if p.get("sikka"):
        return p["sikka"], "SIKKA"
    if p.get("gumroad"):
        return p["gumroad"], "Gumroad"
    if p.get("store_url"):
        from urllib.parse import urlparse
        return p["store_url"], (urlparse(p["store_url"]).hostname or "").removeprefix("www.")
    return "", ""

# ---------- free-download offer (until 10 Jan 2027) ----------
# On while today (Finland time) is not after the last day. FREE_OFFER=0 switches it off for a build.
# A template gets the free button only when its full file is uploaded in the control panel (products.file_path, private bucket).
# FREE_OFFER_PREVIEW_ALL=1 is for screenshots only: it shows the button on every template that has a store link.
def _offer_on():
    if os.environ.get("FREE_OFFER") == "0":
        return False
    from datetime import datetime
    from zoneinfo import ZoneInfo
    # FREE_OFFER_TODAY=2027-01-11 pretends today is that day (tests only: proves the build gives the buy buttons back after the end)
    return FO.is_on(os.environ.get("FREE_OFFER_TODAY") or datetime.now(ZoneInfo("Europe/Helsinki")).date().isoformat())
OFFER_ON = _offer_on()
if OFFER_ON:
    # A product with its full file uploaded (e.g. dental-clinic-manager: no store link, so the panel marks it "soon") is free to download now,
    # so it is not "coming soon" while the offer runs. The build after the end date brings "soon" back by itself.
    for _p in PRODUCTS:
        if _p.get("status") == "soon" and _p.get("site") and not _p.get("download") and _p.get("id") not in FO.EXCLUDE:
            _p["status"] = ""

def free_ok(p):
    if not OFFER_ON or p.get("status") == "soon" or p.get("download") or p.get("id") in FO.EXCLUDE:
        return False
    return bool(p.get("site")) or (os.environ.get("FREE_OFFER_PREVIEW_ALL") == "1" and bool(p.get("sikka") or p.get("_sikka_saved")))

def was_price(p):
    """Regular price, crossed out, shown during the offer (CRO.SHOW_PRICE_IN_OFFER). Empty when the product has no price."""
    if not (CRO.SHOW_PRICE_IN_OFFER and p.get("price")):
        return ""
    pr = price(p["price"])
    return f"<s class=\"was\"><bdi data-price='{json.dumps(pr)}'>{pr[L]}</bdi></s>"

def offer_block(p):
    if not free_ok(p):
        return ""
    deal = ""
    wp = was_price(p)
    if wp:
        deal = f'<p class="offer-price">{tx("deal.was")} {wp} <b>{tx("deal.now")}</b></p>'
    extra = "".join(f'<p class="offer-fact">{icon("check","ic sm")}{tx(k)}</p>' for k in ("deal.scope", "deal.after") if k in T)
    return (f'<div class="offer" data-offer>{deal}<button type="button" class="btn btn-free" data-free-open="{e(p["id"])}">'
            f'{icon("download")}{tx("offer.btn")}</button><p class="offer-note">{tx("offer.note")}</p>{extra}</div>')

def sticky_bar(inner, watch):
    """Phone-only bar at the bottom with the page's main button. Hidden while `watch` (a CSS selector of the main buttons) is on screen."""
    return f'<div class="m-sticky" id="mSticky" data-watch="{e(watch)}" hidden>{inner}</div>'


def held(p):
    """During the offer the buy buttons of a template that has the free download are held back (sadeek, Dec 12 2026): hidden, no link, not clickable.
    Built this way only while the offer is on (FREE_OFFER=0 or after 10 Jan 2027 the build renders them as usual)."""
    return free_ok(p)

def hold(html):
    """Turn every link in html into a held one: href moves to data-hold-href, element is hidden and not focusable.
    offer.js puts the links back by itself after the end date (safety net for a cached page; the hourly rebuild does the same)."""
    return re.sub(r'(<a\b[^>]*?) href="([^"]*)"', lambda m: m.group(1) + ' data-hold aria-disabled="true" tabindex="-1" data-hold-href="' + m.group(2) + '"', html)

def offer_head(pid=""):
    """(stylesheet, settings + script). Product pages always get them: approved reviews stay visible after the offer ends."""
    from catalog import SB_URL, SB_KEY
    cfg = {"on": OFFER_ON, "end": FO.END_UTC, "sb": SB_URL, "key": SB_KEY, "api": SB_URL + "/functions/v1/free-offer", "pid": pid}
    return ('<link rel="stylesheet" href="assets/offer.css">',
            '<script>window.FREE_OFFER=' + json.dumps(cfg, separators=(",", ":")) + ';</script>\n<script src="assets/offer.js" defer></script>')

def offer_dialog():
    if not OFFER_ON:
        return ""
    return f'''<dialog class="fo-dlg" id="foDlg" data-offer aria-labelledby="foTitle">
  <form class="fo-box" id="foForm" novalidate>
    <button type="button" class="fo-x" data-fo-close aria-label="{e(t("offer.close"))}" data-i18n-aria="offer.close">{icon("x")}</button>
    <h2 id="foTitle" data-i18n="offer.dlg.title">{e(t("offer.dlg.title"))}</h2>
    <p class="fo-name" id="foName"></p>
    <div id="foAsk">
      <p class="fo-lead" data-i18n="offer.dlg.lead">{e(t("offer.dlg.lead"))}</p>
      <label for="foEmail" data-i18n="offer.email">{e(t("offer.email"))}</label>
      <input id="foEmail" name="email" type="email" inputmode="email" autocomplete="email" dir="ltr" maxlength="160" required>
      <input class="fo-hp" name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
      <label class="fo-check"><input id="foConsent" type="checkbox"><span data-i18n="offer.consent">{e(t("offer.consent"))}</span></label>
      <p class="fo-small"><a href="privacy.html" target="_blank" rel="noopener" data-i18n="offer.privacy">{e(t("offer.privacy"))}</a></p>
      <p class="fo-msg" id="foMsg" role="alert" hidden></p>
      <button type="submit" class="btn btn-buy btn-lg" id="foGo"><span data-i18n="offer.submit">{e(t("offer.submit"))}</span></button>
    </div>
    <div id="foOk" hidden>
      <p class="fo-lead" data-i18n="offer.ok.title">{e(t("offer.ok.title"))}</p>
      <a class="btn btn-dl btn-lg" id="foLink" href="#">{icon("download")}<span data-i18n="offer.ok.btn">{e(t("offer.ok.btn"))}</span></a>
      <p class="fo-small" data-i18n="offer.ok.hint">{e(t("offer.ok.hint"))}</p>
      <a class="btn btn-demo" id="foRev" href="#reviews"><span data-i18n="offer.ok.review">{e(t("offer.ok.review"))}</span></a>
    </div>
  </form>
</dialog>'''

def reviews_section():
    """Approved reviews (loaded by offer.js) and, during the offer, the form to write one. Hidden until there is something to show."""
    form = ""
    if OFFER_ON:
        stars = "".join(f'<label><input type="radio" name="rating" value="{n}"><span aria-hidden="true">★</span><span class="sr">{n}</span></label>' for n in range(1, 6))
        form = f'''<form class="rv-form" id="rvForm" data-offer novalidate>
      <h2 class="pp-h2" data-i18n="rev.form.title">{e(t("rev.form.title"))}</h2>
      <label for="rvName" data-i18n="rev.name">{e(t("rev.name"))}</label>
      <input id="rvName" name="author" type="text" maxlength="60" autocomplete="nickname">
      <fieldset class="rv-rate"><legend data-i18n="rev.rating">{e(t("rev.rating"))}</legend><div class="rv-stars" id="rvStars">{stars}</div></fieldset>
      <label for="rvBody" data-i18n="rev.body">{e(t("rev.body"))}</label>
      <textarea id="rvBody" name="body" rows="4" maxlength="1000"></textarea>
      <input class="fo-hp" name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
      <p class="fo-small" data-i18n="rev.note">{e(t("rev.note"))}</p>
      <p class="fo-msg" id="rvMsg" role="status" hidden></p>
      <button type="submit" class="btn btn-buy btn-lg" id="rvGo"><span data-i18n="rev.submit">{e(t("rev.submit"))}</span></button>
    </form>'''
    return (f'<section class="sec rv-sec" id="reviews"{"" if OFFER_ON else " hidden"}><div class="wrap narrow">'
            f'<div class="rv-head" id="rvHead" hidden><h2 class="pp-h2" data-i18n="rev.title">{e(t("rev.title"))}</h2></div>'
            f'<ul class="rv-list" id="rvList"></ul>{form}</div></section>')

# Product videos (vertical 9:16 mp4 + poster jpg in src/static/assets/video/). slug -> file name.
VIDEOS = {
    "free-dish-cost": "free-dish-cost",                 # «حاسبة تكلفة الطبق المجانية»
    "finnish-bookkeeping-vat": "finnish-bookkeeping-vat",  # «محاسبة الماركت وضريبة القيمة المضافة الفنلندية (ALV)»
    "family-expense-tracker": "family-expense-tracker",  # «ميزانية الأسرة ومتابعة المصاريف»
    "mishwar-car-expenses": "mishwar-car-expenses",  # «مشوار – مصاريف السيارة»
    "miaad-subscriptions-bills": "miaad-subscriptions-bills",  # «ميعاد – الاشتراكات والفواتير»
}

def notify_btn(p):
    """Coming soon: no buy/pay button. A mailto link lets the visitor ask to be told when it is out."""
    from urllib.parse import quote
    nm = (p.get("name") or {}).get("en") or p["id"]
    href = f"mailto:{EMAIL}?subject=" + quote(f"Notify me when available: {nm}")
    return f'<a class="btn btn-demo btn-notify" href="{e(href)}">{icon("mail")}{tx("card.notify")}</a>'

def page_of(pid):
    return f"product-{pid}.html"

def card(p, i):
    pid = p["id"]
    langs = "".join(f'<li class="lg lg-{l}">{tx("lang."+l)}</li>' for l in p["langs"])
    tags = "".join(f'<span class="tag tag-{g}">{tx("tag."+g)}</span>' for g in p["tags"])
    soon, dl, buy_url, buy_via = b2ai.commerce(p, buy_link)
    if soon:
        tags += f'<span class="tag tag-soon">{tx("card.soon")}</span>'
    if free_ok(p):
        tags += f'<span class="tag tag-free" data-offer>{tx("offer.tag")}</span>'
    pr = price(p["price"])
    own = False  # عرض فقط: لا دفع داخل الموقع، البيع عبر روابط المتاجر (Payhip / Etsy / Gumroad / SIKKA)
    alt_etsy = p.get('etsy') if p.get('etsy') and buy_via != "Etsy" and not soon and not dl and not own else ''
    show_sikka = bool(p.get('sikka') and buy_via != "SIKKA") and not soon and not dl and not own
    gum_ok = bool(p.get('gumroad') and buy_via != "Gumroad" and not soon and not dl and not own)
    alt = (f'''    <div class="stores-alt">{tx("card.also","span","also")}
      {('<a class="store store-etsy" href="'+e(p['etsy'])+'" target="_blank" rel="noopener">Etsy</a>') if alt_etsy else ''}{('<a class="store store-gum" href="'+e(p['gumroad'])+'" target="_blank" rel="noopener">Gumroad</a>') if gum_ok else ''}{('<a class="store store-sikka" href="'+e(p['sikka'])+'" target="_blank" rel="noopener">'+tx("card.sikka")+'</a>') if show_sikka else ''}
    </div>''') if (alt_etsy or gum_ok or show_sikka) else ''
    if alt and held(p):
        alt = hold(alt).replace('<div class="stores-alt">', '<div class="stores-alt" data-hold>', 1)
    lazy = 'loading="lazy" decoding="async"' if i > 2 else 'decoding="async"'
    media_img = f'<img src="assets/img/{pid}-480.webp" srcset="assets/img/{pid}-480.webp 480w, assets/img/{pid}-800.webp 800w" sizes="(max-width:640px) 92vw, (max-width:1024px) 46vw, {"560px" if pid in WIDE else "380px"}" width="800" height="600" {lazy} alt="{e(t(f"p.{pid}.name"))}" data-alt-key="p.{pid}.name">'
    tags_html = ('<div class="tags">'+tags+'</div>') if tags else ''
    if dl:
        media = f'<a class="card-media" href="{e(dl)}" download tabindex="-1" aria-hidden="true">\n    {media_img}\n    {tags_html}\n  </a>'
        action = f'<a class="btn btn-dl" href="{e(dl)}" download>{icon("download")}{tx("card.download")}</a>'
    elif soon or not buy_url:
        media = f'<a class="card-media" href="{page_of(pid)}" tabindex="-1" aria-hidden="true">\n    {media_img}\n    {tags_html}\n  </a>'
        action = (f'<span class="btn btn-soon" aria-disabled="true">{tx("card.soon")}</span>' + notify_btn(p)) if soon else ''
    elif held(p):
        media = f'<a class="card-media" href="{page_of(pid)}" tabindex="-1" aria-hidden="true">\n    {media_img}\n    {tags_html}\n  </a>'
        action = hold(f'<a class="btn btn-buy" href="{e(buy_url)}" target="_blank" rel="noopener">{icon("cart")}{tx("card.buy")}<small class="via">{buy_via}</small></a>')
    else:
        media = f'<a class="card-media" href="{e(buy_url)}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">\n    {media_img}\n    {tags_html}\n  </a>'
        action = f'<a class="btn btn-buy" href="{e(buy_url)}" target="_blank" rel="noopener">{icon("cart")}{tx("card.buy")}<small class="via">{buy_via}</small></a>'
    cart_btn = ''  # السلة والدفع الداخلي متوقفان
    df = {k: v for k, v in (p.get("demo_files") or {}).items() if k in ("ar", "en", "fi") and v}
    try_btn = ''
    if df and not soon and not dl:
        try_href = df.get(L) or df.get("ar") or df.get("en") or df.get("fi")
        try_btn = (
            f'<a class="btn btn-demo" href="{e(try_href)}" data-demo=\'{json.dumps(df, ensure_ascii=False)}\' '
            f'target="_blank" rel="noopener">{tx("card.try")}</a>'
        )
    video_btn = ''
    if pid in VIDEOS:
        video_btn = (
            f'<button type="button" class="btn btn-video" data-pv-open="{e(pid)}" aria-haspopup="dialog" aria-controls="pvDlg">'
            f'{icon("play")}{tx("card.video")}</button>'
        )
    return f'''
<article class="card{' wide' if pid in WIDE else ''}" data-cat="{p['cat']}" data-type="{p['type']}" data-pid="{pid}">
  {media}
  <div class="card-body">
    <ul class="langs">{langs}</ul>
    <h3 class="card-title"><a href="{page_of(pid)}" data-i18n="p.{pid}.name">{e(t(f"p.{pid}.name"))}</a></h3>
    <p class="card-text" data-i18n="p.{pid}.ben">{e(t(f"p.{pid}.ben"))}</p>
    <a class="card-more" href="{page_of(pid)}">{tx("card.more")}{icon("arrow","ic sm")}</a>
    <div class="card-foot">
      <div class="price"{' data-hold' if held(p) else ''}><bdi data-price='{json.dumps(pr)}'>{pr[L]}</bdi></div>
      <div class="actions">
        {cart_btn}{video_btn}{try_btn}{action}
      </div>
    </div>
    {offer_block(p)}
{alt}
  </div>
</article>'''

def header(pre, cur=""):
    skill_link = f'<a href="skill.html" data-i18n="nav.skill">{e(t("nav.skill"))}</a>' if SC.SKILL_PAGE_ON else ""
    h = f'''<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{pre or "#main"}" aria-label="SkillPostApp"><img src="assets/icon-72.png" width="36" height="36" alt=""><span>SkillPost<b>App</b></span></a>
    <nav class="nav" aria-label="main">
      <a href="{pre}#products" data-i18n="nav.products">{e(t("nav.products"))}</a>
      <a href="landing-page.html" data-i18n="nav.web">{e(t("nav.web"))}</a>
      <a href="{pre}#demo" data-i18n="nav.demo">{e(t("nav.demo"))}</a>
      <a href="{pre}#free" data-i18n="nav.free">{e(t("nav.free"))}</a>
      <a class="nav-cta" href="custom-template.html"{cur} data-i18n="nav.custom">{e(t("nav.custom"))}</a>
    </nav>
    <details class="more more-edge">
      <summary data-i18n="nav.more">{e(t("nav.more"))}</summary>
      <div class="more-menu">
        <a href="{pre}#why" data-i18n="nav.why">{e(t("nav.why"))}</a>
        <a href="{pre}#faq" data-i18n="nav.faq">{e(t("nav.faq"))}</a>
        <a href="{pre}#contact" data-i18n="nav.contact">{e(t("nav.contact"))}</a>
        <a href="articles.html" data-i18n="nav.articles">{e(t("nav.articles"))}</a>
        <a href="excel-functions.html" data-i18n="nav.functions">{e(t("nav.functions"))}</a>
        <a href="about.html" data-i18n="nav.about">{e(t("nav.about"))}</a>
        <a href="data-cleaning.html" data-i18n="nav.dataclean">{e(t("nav.dataclean"))}</a>
        <a href="finnish-vat-calculator.html" data-i18n="nav.vat">{e(t("nav.vat"))}</a>
        <a href="dish-cost-menu-pricing.html" data-i18n="nav.dish">{e(t("nav.dish"))}</a>
        <a href="shop-inventory.html" data-i18n="nav.stock">{e(t("nav.stock"))}</a>
        {skill_link}
      </div>
    </details>
    <details class="burger">
      <summary aria-label="menu"><span></span><span></span><span></span></summary>
      <div class="burger-menu" onclick="this.parentNode.removeAttribute('open')">
      <a href="{pre}#products" data-i18n="nav.products">{e(t("nav.products"))}</a>
      <a href="landing-page.html" data-i18n="nav.web">{e(t("nav.web"))}</a>
      <a href="{pre}#demo" data-i18n="nav.demo">{e(t("nav.demo"))}</a>
      <a href="{pre}#free" data-i18n="nav.free">{e(t("nav.free"))}</a>
      <a href="{pre}#why" data-i18n="nav.why">{e(t("nav.why"))}</a>
      <a href="{pre}#faq" data-i18n="nav.faq">{e(t("nav.faq"))}</a>
      <a href="{pre}#contact" data-i18n="nav.contact">{e(t("nav.contact"))}</a>
      <a href="articles.html" data-i18n="nav.articles">{e(t("nav.articles"))}</a>
      <a href="excel-functions.html" data-i18n="nav.functions">{e(t("nav.functions"))}</a>
      <a href="about.html" data-i18n="nav.about">{e(t("nav.about"))}</a>
      <a href="data-cleaning.html" data-i18n="nav.dataclean">{e(t("nav.dataclean"))}</a>
      <a href="finnish-vat-calculator.html" data-i18n="nav.vat">{e(t("nav.vat"))}</a>
      <a href="dish-cost-menu-pricing.html" data-i18n="nav.dish">{e(t("nav.dish"))}</a>
      <a href="shop-inventory.html" data-i18n="nav.stock">{e(t("nav.stock"))}</a>
      {skill_link}
      <a href="custom-template.html" data-i18n="nav.custom">{e(t("nav.custom"))}</a>
      </div>
    </details>
    <details class="lang-dd">
      <summary aria-label="{e(t("nav.lang"))}" data-i18n-aria="nav.lang">{icon("globe","ic sm")}<span data-i18n="lang.cur">{e(t("lang.cur"))}</span></summary>
      <div class="lang" role="group" aria-label="{e(t("nav.lang"))}" data-i18n-aria="nav.lang" onclick="this.parentNode.removeAttribute('open')">
        <button type="button" data-lang="ar" lang="ar" aria-pressed="true">العربية</button>
        <button type="button" data-lang="en" lang="en" aria-pressed="false">English</button>
        <button type="button" data-lang="fi" lang="fi" aria-pressed="false">Suomi</button>
      </div>
    </details>
  </div>
</header>'''
    return h

STRIP = "".join(f"<span>{tx(k)}</span>" for k in ("strip.1","strip.2","strip.3","strip.4","strip.5","strip.6"))
# Two filter rows: product type, then field. Only values that have at least one product are shown.
TYPE_ORDER = ["excel", "gsheets", "web", "n8n", "custom"]
CAT_ORDER = ["acc", "stock", "hr", "clinic", "price", "shop", "home", "auto", "edu"]
_types = [c for c in TYPE_ORDER if any(p["type"] == c for p in PRODUCTS)]
_cats = [c for c in CAT_ORDER if any(p["cat"] == c for p in PRODUCTS)]
def _chips(kind, keys, prefix, all_key):
    return "".join(f'<button type="button" class="chip{" is-on" if c=="all" else ""}" data-kind="{kind}" data-filter="{c}" aria-pressed="{"true" if c=="all" else "false"}">{tx(all_key if c=="all" else prefix+c)}</button>' for c in ["all"] + keys)
filters = ((f'<div class="chips-row"><span class="chips-label" data-i18n="filter.typeLabel">{e(t("filter.typeLabel"))}</span>{_chips("type", _types, "type.", "type.all")}</div>' if len(_types) > 1 else "")
           + f'<div class="chips-row"><span class="chips-label" data-i18n="filter.catLabel">{e(t("filter.catLabel"))}</span>{_chips("cat", _cats, "filter.", "filter.all")}</div>')
WIDE = {p["id"] for p in PRODUCTS if p.get("wide")}
cards = "".join(card(p, i) for i, p in enumerate(PRODUCTS))
minp = min((p["price"] for p in PRODUCTS if p["price"] > 0), default=0)

why = "".join(f'''<li class="why-item"><span class="why-ic">{icon(ic)}</span><h3 data-i18n="why.{n}t">{e(t(f"why.{n}t"))}</h3><p data-i18n="why.{n}d">{e(t(f"why.{n}d"))}</p></li>'''
              for n, ic in zip(range(1,7), ["lock","cell","globe","receipt","download","shield"]))
how = "".join(f'''<li class="step"><span class="step-n">{n}</span><span class="step-ic">{icon(ic)}</span><h3 data-i18n="how.{n}t">{e(t(f"how.{n}t"))}</h3><p data-i18n="how.{n}d">{e(t(f"how.{n}d"))}</p></li>'''
              for n, ic in zip(range(1,4), ["cart","download","cell"]))
faq = "".join(f'''<details class="qa"{" open" if n==1 else ""}><summary><span data-i18n="faq.{n}q">{e(t(f"faq.{n}q"))}</span>{icon("chev","ic chev")}</summary><p data-i18n="faq.{n}a">{e(t(f"faq.{n}a"))}</p></details>'''
              for n in range(1,7))

# ---- demo finder data ----
import shutil
SRC = os.path.dirname(os.path.abspath(__file__))
for f in ("demo.js", "demo.css"): shutil.copy(os.path.join(SRC, f), f"{OUT}/assets/{f}")
DEMO_DATA = []
for p in PRODUCTS:
    sl = []
    if not DEMO.get(p["id"]): continue
    for n, (en, ar, fi) in enumerate(DEMO[p["id"]], 1):
        src = f"assets/demo/{p['id']}-{n}.webp"
        assert os.path.exists(f"{OUT}/{src}"), src
        sl.append({"src": src, "cap": {"ar": ar, "en": en, "fi": fi}})
    _soon = p.get("status") == "soon" or held(p)  # coming soon, or buy held during the free offer: the tour shows no store/buy links
    d = {"id": p["id"], "name": p["name"], "payhip": "" if _soon else p["payhip"], "etsy": "" if _soon else p.get("etsy", ""), "gumroad": "" if _soon else p.get("gumroad", ""), "sikka": "" if _soon else p.get("sikka", ""), "demo_files": p.get("demo_files") or {}, "slides": sl}
    if p.get("gumroad") and not _soon: d["gumroad"] = p["gumroad"]
    DEMO_DATA.append(d)
DEMO_SEC = f'''
<section class="sec sec-tint" id="demo">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="demo.kicker">{e(t("demo.kicker"))}</p>
      <h2 data-i18n="demo.title">{e(t("demo.title"))}</h2>
    </div>
    <div class="demo" id="demoFinder" data-cart="{e(icon("cart"))}">
      <div class="demo-search">
        <label for="demoInput" data-i18n="demo.label">{e(t("demo.label"))}</label>
        <div class="demo-field">
          <input id="demoInput" type="text" autocomplete="off" spellcheck="false" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="demoList" placeholder="{e(t("demo.ph"))}" data-i18n-ph="demo.ph">
          <button type="button" class="demo-clear" id="demoClear" aria-label="{e(t("demo.clear"))}" data-i18n-aria="demo.clear">{icon("x","ic sm")}</button>
        </div>
        <ul class="demo-list" id="demoList" role="listbox" hidden></ul>
      </div>
      <p class="demo-hint" id="demoHint" role="status" aria-live="polite" data-i18n="demo.hint">{e(t("demo.hint"))}</p>
      <div class="demo-view" id="demoView" hidden>
        <h3 class="demo-name" id="demoName"></h3>
        <div class="demo-stage">
          <img id="demoImg" src="data:," alt="" width="1000" height="750" decoding="async">
          <span class="demo-count" id="demoCount" dir="ltr"></span>
          <button type="button" class="demo-nav demo-prev" id="demoPrev" aria-label="{e(t("demo.prev"))}" data-i18n-aria="demo.prev">{icon("arrow")}</button>
          <button type="button" class="demo-nav demo-next" id="demoNext" aria-label="{e(t("demo.next"))}" data-i18n-aria="demo.next">{icon("arrow")}</button>
        </div>
        <p class="demo-cap" id="demoCap" aria-live="polite"></p>
        <div class="demo-ctrl">
          <button type="button" class="demo-pp" id="demoPP" aria-pressed="false" aria-label="{e(t("demo.pause"))}">{icon("pause","ic sm pause")}{icon("play","ic sm play")}</button>
          <div class="demo-dots" id="demoDots"></div>
        </div>
        <div class="demo-buy" id="demoBuy"></div>
      </div>
    </div>
  </div>
</section>
'''

T["lang.cur"] = {"ar": "عربي", "en": "EN", "fi": "FI"}
T["stat.count"] = {"ar": str(len(PRODUCTS)), "en": str(len(PRODUCTS)), "fi": str(len(PRODUCTS))}
og_url = f'<meta property="og:url" content="{SITE_URL}">\n<link rel="canonical" href="{SITE_URL}">' if SITE_URL else ""
og_img = (SITE_URL + "assets/og-image.jpg") if SITE_URL else "assets/og-image.jpg"

ld = b2ai.homepage_graph(PRODUCTS, T, SITE_URL, EMAIL, WA_NUMBER, PAYHIP_STORE, ETSY_SHOP, SIKKA_SHOP, buy_link)

FOOT = f'''<footer class="foot">
  <div class="wrap foot-in">
    <div class="brand"><img src="assets/icon-72.png" width="28" height="28" alt="" loading="lazy"><span>SkillPost<b>App</b></span></div>
    <p data-i18n="footer.tagline">{e(t("footer.tagline"))}</p>
    <p class="foot-links">{"" if SIKKA_OFF else f'<a href="{SIKKA_SHOP}" target="_blank" rel="noopener">SIKKA</a> · '}<a class="yt" href="https://www.youtube.com/@SadeekShopExcel" target="_blank" rel="noopener"><svg class="yt-ic" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.7 15.1V8.9l5.8 3.1z"/></svg> <span data-i18n="footer.youtube">{e(t("footer.youtube"))}</span></a> · <a href="mailto:{EMAIL}"><bdi>{EMAIL}</bdi></a> · <a href="about.html" data-i18n="footer.about">{e(t("footer.about"))}</a> · <a href="privacy.html" data-i18n="footer.privacy">{e(t("footer.privacy"))}</a> · <a href="terms.html" data-i18n="footer.terms">{e(t("footer.terms"))}</a></p>
    <p class="tm"><span data-i18n="footer.tm">{e(t("footer.tm"))}</span><br>© 2026 SkillPostApp</p>
  </div>
</footer>'''

PV_ITEMS = []
for _p in PRODUCTS:
    _v = VIDEOS.get(_p["id"])
    if not _v: continue
    for _ext in (".mp4", "-poster.jpg"):
        assert os.path.exists(f"{OUT}/assets/video/{_v}{_ext}"), f"assets/video/{_v}{_ext}"
    PV_ITEMS.append(
        f'<figure class="pv-item" data-pv-pid="{e(_p["id"])}">'
        f'<video class="pv-video" controls playsinline preload="none" poster="assets/video/{_v}-poster.jpg" width="1080" height="1920">'
        f'<source src="assets/video/{_v}.mp4" type="video/mp4"></video>'
        f'<figcaption class="pv-title" data-i18n="p.{_p["id"]}.name">{e(_p["name"]["ar"])}</figcaption></figure>')
PV_DLG = (f'''<dialog class="pv-dlg" id="pvDlg" aria-labelledby="pvDlgTitle">
  <div class="pv-box">
    <div class="pv-head">
      <p class="pv-kicker" id="pvDlgTitle" data-i18n="video.title">{e(t("video.title"))}</p>
      <button type="button" class="pv-close" data-pv-close aria-label="{e(t("video.close"))}" data-i18n-aria="video.close">{icon("x")}</button>
    </div>
    {"".join(PV_ITEMS)}
  </div>
</dialog>''' if PV_ITEMS else "")
PV_JS = '<script src="assets/video.js" defer></script>\n' if PV_ITEMS else ""
OFFER_IDX = offer_head() if OFFER_ON else ("", "")

doc = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="meta.title">{e(t("meta.title"))}</title>
<meta name="description" content="{e(t("meta.desc"))}" data-i18n-content="meta.desc">
<meta name="theme-color" content="#0e5a35">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SkillPostApp">
<meta property="og:title" content="{e(t("meta.title"))}" data-i18n-content="meta.title">
<meta property="og:description" content="{e(t("meta.desc"))}" data-i18n-content="meta.desc">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="ar_AR"><meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="fi_FI">
<meta name="twitter:card" content="summary_large_image">
{og_url}
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">
<link rel="apple-touch-icon" href="assets/icon-180.png">
<link rel="preload" href="assets/fonts/cairo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/demo.css">
<link rel="stylesheet" href="assets/theme.css">
<link rel="stylesheet" href="assets/services.css">
{OFFER_IDX[0]}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script data-goatcounter="https://sadeekshop.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body>
<script>
/* After the shop takes skillpostapp.com, leftover religious hashes go to النور. */
(function(){{var h=(location.hash||"").replace(/^#/,"").split("/")[0];if(/^(home|quran-reader|adhkar-reader|prayer-tools)$/.test(h))location.replace("https://www.noorislamsite.com/"+location.hash);}})();
</script>
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>

{header("")}

<main id="main">

<section class="hero">
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="eyebrow" data-i18n="hero.eyebrow">{e(t("hero.eyebrow"))}</p>
      <h1 data-i18n="hero.title">{e(t("hero.title"))}</h1>
      <p class="lead" data-i18n="hero.lead">{e(t("hero.lead"))}</p>
      <div class="cta-row">
        <a class="btn btn-primary btn-lg" href="#products">{tx("hero.cta")}{icon("arrow","ic flip")}</a>
        <a class="btn btn-ghost btn-lg" href="#free">{icon("gift")}{tx("hero.cta2")}</a>
      </div>
      <ul class="stats">
        <li><b>{len(PRODUCTS)}</b>{tx("stat.templates")}</li>
        <li><b>3</b>{tx("stat.langs")}</li>
        <li>{tx("stat.from")}<b><bdi data-price='{json.dumps(price(minp))}'>{price(minp)[L]}</bdi></b></li>
        <li><b>{icon("check","ic sm")}</b>{tx("stat.nomacro")}</li>
      </ul>
      {"" if SIKKA_OFF else f'<p class="stores">{tx("hero.stores")} <a href="{SIKKA_SHOP}" target="_blank" rel="noopener">SIKKA</a></p>'}
    </div>
    <div class="hero-art" role="img" aria-label="{e(t("hero.alt"))}" data-i18n-aria="hero.alt">
      <img class="shot s1" src="assets/img/finnish-bookkeeping-vat-800.webp" width="800" height="600" alt="">
      <img class="shot s2" src="assets/img/sales-profit-dashboard-ar-480.webp" width="480" height="360" alt="">
      <img class="shot s3" src="assets/img/inventory-pro-480.webp" width="480" height="360" alt="">
      <span class="float f1">ALV 25,5 %</span>
      <span class="float f2"><span class="cellchip"></span>Excel</span>
    </div>
  </div>
</section>

<section class="sec paths-sec" id="start" aria-labelledby="pathsTitle">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="paths.kicker">{e(t("paths.kicker"))}</p>
      <h2 id="pathsTitle" data-i18n="paths.title">{e(t("paths.title"))}</h2>
    </div>
    <div class="paths">
      <a class="path" href="#products">
        <span class="path-ic">{icon("cell")}</span>
        <h3 data-i18n="path.xl.t">{e(t("path.xl.t"))}</h3>
        <p data-i18n="path.xl.d">{e(t("path.xl.d"))}</p>
        <span class="btn btn-primary">{tx("path.xl.cta")}{icon("arrow","ic flip")}</span>
      </a>
      <a class="path path-lp" href="landing-page.html">
        <span class="path-ic">{icon("globe")}</span>
        <h3 data-i18n="path.lp.t">{e(t("path.lp.t"))}</h3>
        <p data-i18n="path.lp.d">{e(t("path.lp.d"))}</p>
        <span class="btn btn-yellow">{tx("path.lp.cta")}{icon("arrow","ic flip")}</span>
      </a>
    </div>
    <p class="paths-tools">{tx("paths.tools")} <a href="finnish-vat-calculator.html" data-i18n="nav.vat">{e(t("nav.vat"))}</a> · <a href="dish-cost-menu-pricing.html" data-i18n="nav.dish">{e(t("nav.dish"))}</a> · <a href="shop-inventory.html" data-i18n="nav.stock">{e(t("nav.stock"))}</a></p>
  </div>
</section>

<div class="strip" aria-hidden="true"><div class="strip-track">{STRIP}{STRIP}</div></div>

<section class="sec" id="products">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="products.kicker">{e(t("products.kicker"))}</p>
      <h2 data-i18n="products.title">{e(t("products.title"))}</h2>
      <p class="sub" data-i18n="products.sub">{e(t("products.sub"))}</p>
    </div>
    <div class="chips" role="group">{filters}</div>
    <div class="grid">{cards}
    </div>
  </div>
</section>

{DEMO_SEC}
<section class="sec sec-web" id="web">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="web.kicker">{e(t("web.kicker"))}</p>
      <h2 data-i18n="web.title">{e(t("web.title"))}</h2>
      <p class="sub" data-i18n="web.sub">{e(t("web.sub"))}</p>
    </div>
    <div class="web-grid">
      <a class="web-demo" href="demo-restaurant.html" target="_blank" rel="noopener">
        <div class="mock" aria-hidden="true">
          <div class="mock-bar"><i></i><i></i><i></i><span>oasis-restaurant.example</span></div>
          <div class="mock-body"><div class="mock-hero"><b></b><em></em><u></u></div><div class="mock-cards"><s></s><s></s><s></s></div></div>
        </div>
        <div class="web-demo-txt">
          <span class="web-tag" data-i18n="web.demo.tag">{e(t("web.demo.tag"))}</span>
          <h3 data-i18n="web.demo.name">{e(t("web.demo.name"))}</h3>
          <p data-i18n="web.demo.desc">{e(t("web.demo.desc"))}</p>
          <span class="btn btn-primary">{tx("web.demo.cta")}{icon("arrow","ic flip")}</span>
        </div>
      </a>
      <ul class="web-feats">
        <li>{icon("cell")}<div><h3 data-i18n="web.i1t">{e(t("web.i1t"))}</h3><p data-i18n="web.i1d">{e(t("web.i1d"))}</p></div></li>
        <li>{icon("globe")}<div><h3 data-i18n="web.i2t">{e(t("web.i2t"))}</h3><p data-i18n="web.i2d">{e(t("web.i2d"))}</p></div></li>
        <li>{icon("cart")}<div><h3 data-i18n="web.i3t">{e(t("web.i3t"))}</h3><p data-i18n="web.i3d">{e(t("web.i3d"))}</p></div></li>
        <li>{icon("shield")}<div><h3 data-i18n="web.i4t">{e(t("web.i4t"))}</h3><p data-i18n="web.i4d">{e(t("web.i4d"))}</p></div></li>
      </ul>
    </div>
    <p class="web-cta"><a class="btn btn-yellow btn-lg" href="landing-page.html">{tx("web.cta")}</a></p>
  </div>
</section>
<section class="sec" id="free">
  <div class="wrap">
    <div class="free">
      <div class="free-copy">
        <span class="badge-free" data-i18n="free.badge">{e(t("free.badge"))}</span>
        <h2 data-i18n="free.title">{e(t("free.title"))}</h2>
        <p data-i18n="free.text">{e(t("free.text"))}</p>
        <ul class="ticks">
          <li>{icon("check","ic sm")}{tx("free.p1")}</li>
          <li>{icon("check","ic sm")}{tx("free.p2")}</li>
          <li>{icon("check","ic sm")}{tx("free.p3")}</li>
        </ul>
        <div class="cta-row">
          <a class="btn btn-yellow btn-lg" href="{e(FREE['url'])}" download>{icon("download")}{tx("free.cta")}</a>
        </div>
        <p class="free-more"><a href="product-profit-margin-pricing.html" data-i18n="free.more">{e(t("free.more"))}</a></p>
      </div>
      <div class="free-art"><img src="assets/img/free-calculator-800.webp" width="800" height="412" loading="lazy" decoding="async" alt="{e(t("free.alt"))}" data-alt-key="free.alt"></div>
    </div>
  </div>
</section>

<section class="sec sec-tint" id="why">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="why.kicker">{e(t("why.kicker"))}</p>
      <h2 data-i18n="why.title">{e(t("why.title"))}</h2>
    </div>
    <ul class="why">{why}</ul>
    <p class="about" data-i18n="about">{e(t("about"))}</p>
  </div>
</section>

<section class="sec" id="how">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="how.kicker">{e(t("how.kicker"))}</p>
      <h2 data-i18n="how.title">{e(t("how.title"))}</h2>
    </div>
    <ol class="steps">{how}</ol>
  </div>
</section>

<section class="sec sec-tint" id="faq">
  <div class="wrap narrow">
    <div class="sec-head">
      <p class="kicker" data-i18n="faq.kicker">{e(t("faq.kicker"))}</p>
      <h2 data-i18n="faq.title">{e(t("faq.title"))}</h2>
    </div>
    <div class="faq">{faq}</div>
  </div>
</section>

<section class="sec" id="custom">
  <div class="wrap">
    <div class="req-cta">
      <span class="contact-ic">{icon("cell")}</span>
      <div class="req-cta-copy">
        <p class="kicker" data-i18n="home.req.kicker">{e(t("home.req.kicker"))}</p>
        <h2 data-i18n="home.req.title">{e(t("home.req.title"))}</h2>
        <p data-i18n="home.req.text">{e(t("home.req.text"))}</p>
      </div>
      <a class="btn btn-primary btn-lg" href="custom-template.html">{tx("home.req.cta")}{icon("arrow","ic flip")}</a>
    </div>
  </div>
</section>

<section class="sec" id="contact">
  <div class="wrap">
    <div class="contact">
      <span class="contact-ic">{icon("mail")}</span>
      <p class="kicker" data-i18n="contact.kicker">{e(t("contact.kicker"))}</p>
      <h2 data-i18n="contact.title">{e(t("contact.title"))}</h2>
      <p data-i18n="contact.text">{e(t("contact.text"))}</p>
      <a class="btn btn-yellow btn-lg" href="https://wa.me/{WA_NUMBER}" target="_blank" rel="noopener">{icon("cart")}{tx("contact.wa")}</a>
      <a class="btn btn-ghost btn-lg" href="mailto:{EMAIL}">{icon("mail")}{tx("contact.cta")}</a>
      <p class="mail"><a href="mailto:{EMAIL}"><bdi>{EMAIL}</bdi></a></p>
    </div>
  </div>
</section>
</main>

{FOOT}

<script>window.SITE={{"wa":"{WA_NUMBER}"}};</script>
<script>window.I18N={json.dumps(T, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")};</script>
<script>window.DEMO={json.dumps(DEMO_DATA, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")};</script>
<script src="assets/app.js" defer></script>
<script src="assets/demo.js" defer></script>
<script src="assets/fx.js" defer></script>
<script src="assets/track.js" defer></script>
{OFFER_IDX[1]}
{offer_dialog()}
{PV_DLG}
{PV_JS}</body>
</html>
'''
open(f"{OUT}/index.html", "w", encoding="utf-8").write(doc)
print("written", len(doc))

# ---------- custom-template.html (Request a custom template) ----------
REQ_URL = SITE_URL + "custom-template.html"
req_steps = "".join(f'''<li class="step"><span class="step-n">{n}</span><span class="step-ic">{icon(ic)}</span><h3 data-i18n="req.how.{n}t">{e(t(f"req.how.{n}t"))}</h3><p data-i18n="req.how.{n}d">{e(t(f"req.how.{n}d"))}</p></li>'''
                    for n, ic in zip(range(1,4), ["mail","receipt","check"]))
req_opts = "".join(f'<option value="{k}" data-i18n="req.t.{k}">{e(t("req.t."+k))}</option>' for k in REQ_TYPES)
def lab(fid, key, req):
    extra = (f' <span class="req-star" aria-hidden="true">*</span><span class="sr" data-i18n="req.f.req">{e(t("req.f.req"))}</span>' if req
             else f' <span class="opt" data-i18n="req.f.opt">{e(t("req.f.opt"))}</span>')
    return f'<label for="{fid}"><span data-i18n="{key}">{e(t(key))}</span>{extra}</label>'
def err(fid, key):
    return f'<p class="f-err" id="{fid}-err" data-i18n="{key}" hidden>{e(t(key))}</p>'

req_types_li = "".join(f'<li>{icon("check","ic sm")}{tx("req.t."+k)}</li>' for k in REQ_TYPES[:5])

req_doc = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="req.meta.title">{e(t("req.meta.title"))}</title>
<meta name="description" content="{e(t("req.meta.desc"))}" data-i18n-content="req.meta.desc">
<meta name="author" content="Sadeek Trablsia">
<meta name="theme-color" content="#0e5a35">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SkillPostApp">
<meta property="og:title" content="{e(t("req.meta.title"))}" data-i18n-content="req.meta.title">
<meta property="og:description" content="{e(t("req.meta.desc"))}" data-i18n-content="req.meta.desc">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="ar_AR"><meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="fi_FI">
<meta property="og:url" content="{REQ_URL}">
<link rel="canonical" href="{REQ_URL}">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">
<link rel="apple-touch-icon" href="assets/icon-180.png">
<link rel="preload" href="assets/fonts/cairo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/theme.css">
<script data-goatcounter="https://sadeekshop.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body class="page-req">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>

{header("index.html", ' aria-current="page"')}

<main id="main">
<section class="req-hero">
  <div class="wrap narrow">
    <p class="eyebrow" data-i18n="req.kicker">{e(t("req.kicker"))}</p>
    <h1 data-i18n="req.title">{e(t("req.title"))}</h1>
    <p class="lead" data-i18n="req.lead">{e(t("req.lead"))}</p>
    <ul class="req-types">{req_types_li}</ul>
    <p class="req-by">{tx("req.by")}</p>
  </div>
</section>

<section class="sec" id="how">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="req.how.kicker">{e(t("req.how.kicker"))}</p>
      <h2 data-i18n="req.how.title">{e(t("req.how.title"))}</h2>
    </div>
    <ol class="steps">{req_steps}</ol>
  </div>
</section>

<section class="sec sec-tint" id="request">
  <div class="wrap narrow">
    <form class="req-form" id="reqForm" novalidate data-email="{EMAIL}" data-channel="email">
      <h2 data-i18n="req.form.title">{e(t("req.form.title"))}</h2>
      <p class="f-note" data-i18n="req.form.note">{e(t("req.form.note"))}</p>
      <div class="f-row2">
        <div class="f">{lab("f-name","req.f.name",True)}<input id="f-name" name="name" type="text" autocomplete="name" required maxlength="120" aria-describedby="f-name-err">{err("f-name","req.err.name")}</div>
        <div class="f">{lab("f-email","req.f.email",True)}<input id="f-email" name="email" type="email" autocomplete="email" required maxlength="160" dir="ltr" aria-describedby="f-email-err">{err("f-email","req.err.email")}</div>
      </div>
      <div class="f">{lab("f-type","req.f.type",False).replace(f' <span class="opt" data-i18n="req.f.opt">{e(t("req.f.opt"))}</span>',"")}<select id="f-type" name="type">{req_opts}</select></div>
      <div class="f">{lab("f-desc","req.f.desc",True)}<textarea id="f-desc" name="desc" rows="6" required maxlength="3000" placeholder="{e(t("req.f.desc.ph"))}" data-i18n-ph="req.f.desc.ph" aria-describedby="f-desc-err"></textarea>{err("f-desc","req.err.desc")}</div>
      <div class="f-row2">
        <div class="f">{lab("f-deadline","req.f.deadline",False)}<input id="f-deadline" name="deadline" type="date"></div>
        <div class="f">{lab("f-budget","req.f.budget",False)}<input id="f-budget" name="budget" type="text" maxlength="60" placeholder="{e(t("req.f.budget.ph"))}" data-i18n-ph="req.f.budget.ph"></div>
      </div>
      <button class="btn btn-primary btn-lg" type="submit">{icon("arrow","ic flip")}{tx("req.submit")}</button>
      <p class="f-ok" id="reqOk" role="status" data-i18n="req.ok" hidden>{e(t("req.ok"))}</p>
      <p class="f-fallback"><span data-i18n="req.fallback">{e(t("req.fallback"))}</span> <a href="mailto:{EMAIL}"><bdi>{EMAIL}</bdi></a></p>
      <div class="f-copy" id="reqCopy"><button type="button" class="btn btn-demo btn-sm" data-copy="text">{icon("copy")}{tx("req.copy.text")}</button><button type="button" class="btn btn-demo btn-sm" data-copy="email">{icon("copy")}{tx("req.copy.email")}</button><span class="f-copy-ok" id="reqCopyOk" role="status" hidden data-i18n="req.copy.done">{e(t("req.copy.done"))}</span></div>
      <p class="f-note f-copy-hint" data-i18n="req.copy.hint">{e(t("req.copy.hint"))}</p>
    </form>
  </div>
</section>
</main>

{FOOT}

<script>window.SITE={{"wa":"{WA_NUMBER}"}};</script>
<script>window.I18N={json.dumps(T, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")};</script>
<script src="assets/app.js" defer></script>
<script src="assets/request.js" defer></script>
<script src="assets/track.js" defer></script>
</body>
</html>
'''
open(f"{OUT}/custom-template.html", "w", encoding="utf-8").write(req_doc)
print("written custom-template.html", len(req_doc))

# ---------- store links -> product id (used by the sales statistics) ----------
from urllib.parse import urlparse as _up
def _norm(u):
    try:
        x = _up(u); return ((x.hostname or "").removeprefix("www.") + x.path).lower().rstrip("/")
    except Exception:
        return ""
LINKS = {}
for _p in PRODUCTS:
    for _k in ("payhip", "etsy", "sikka", "gumroad", "store_url"):
        _u = _p.get(_k) or (_p.get("_sikka_saved", "") if _k == "sikka" else "")
        if _u and _norm(_u):
            LINKS[_norm(_u)] = _p["id"]
open(f"{OUT}/assets/links.json", "w", encoding="utf-8").write(json.dumps(LINKS, ensure_ascii=False, separators=(",", ":")))
NAMES = {_p["id"]: (_p["name"].get("ar") or _p["name"].get("en") or _p["id"]) for _p in PRODUCTS}
open(f"{OUT}/assets/names.json", "w", encoding="utf-8").write(json.dumps(NAMES, ensure_ascii=False, separators=(",", ":")))
print("written assets/links.json", len(LINKS))

# ---------- checkout page ----------
PRICES = {pp["id"]: pp["price"] for pp in PRODUCTS}
co_doc = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="co.meta.title">{e(t("co.meta.title"))}</title>
<meta name="robots" content="noindex">
<script>if(!/[?&]paid=1\b/.test(location.search))location.replace("index.html#products");</script>
<meta name="theme-color" content="#0e5a35">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">
<link rel="preload" href="assets/fonts/cairo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/theme.css">
</head>
<body class="page-req">
{header("index.html")}
<main id="main">
<section class="req-hero">
  <div class="wrap narrow">
    <h1 data-i18n="co.title">{e(t("co.title"))}</h1>
    <p class="lead" data-i18n="co.lead">{e(t("co.lead"))}</p>
  </div>
</section>
<section class="sec sec-tint">
  <div class="wrap narrow">
    <div class="req-form co-box">
      <h2 data-i18n="co.items">{e(t("co.items"))}</h2>
      <ul class="co-list" id="coList"></ul>
      <div class="co-thanks" id="coThanks" hidden><h2 data-i18n="co.thanks.t">{e(t("co.thanks.t"))}</h2><p data-i18n="co.thanks.d">{e(t("co.thanks.d"))}</p><p class="f-ok" id="coWait" hidden data-i18n="co.dl.wait">{e(t("co.dl.wait"))}</p><div id="coFiles" class="co-files"></div><p class="f-err" id="coDlErr" hidden data-i18n="co.dl.err">{e(t("co.dl.err"))}</p><p class="f-note" data-i18n="co.dl.note">{e(t("co.dl.note"))}</p><a class="btn btn-ghost-dark" href="index.html#products">{tx("co.back")}</a></div>
      <p class="co-empty" id="coEmpty" hidden><span data-i18n="co.empty">{e(t("co.empty"))}</span> <a class="btn btn-primary" href="index.html#products">{tx("co.back")}</a></p>
      <div id="coForm">
        <p class="co-clearwrap"><button type="button" class="cart-clear" id="coClear" data-i18n="cart.clear">{e(t("cart.clear"))}</button></p>
        <div class="co-total"><span data-i18n="cart.total">{e(t("cart.total"))}</span><b id="coTotal"></b></div>
        <div class="f"><label for="coEmail" data-i18n="co.email">{e(t("co.email"))}</label><input id="coEmail" type="email" dir="ltr" autocomplete="email" maxlength="160"><p class="f-err" id="coErr" hidden data-i18n="co.err">{e(t("co.err"))}</p></div>
        <button class="btn btn-primary btn-lg co-pay" id="coPay" type="button">{icon("cart")}{tx("co.pay")}</button>
        <p class="f-err" id="coFail" role="alert" hidden data-i18n="co.fail">{e(t("co.fail"))}</p>
        <p class="f-ok" id="coSoon" role="status" hidden data-i18n="co.soon">{e(t("co.soon"))}</p>
        <p class="f-fallback"><a href="custom-template.html" data-i18n="co.custom">{e(t("co.custom"))}</a></p>
      </div>
    </div>
  </div>
</section>
</main>
{FOOT}
<script>window.SITE={{"wa":"{WA_NUMBER}","api":"https://opauvtpuiqrywpsgcorv.supabase.co/functions/v1","prices":{json.dumps(PRICES)}}};</script>
<script>window.I18N={json.dumps(T, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")};</script>
<script src="assets/app.js" defer></script>
<script src="assets/checkout.js" defer></script>
</body>
</html>
'''
open(f"{OUT}/checkout.html", "w", encoding="utf-8").write(co_doc)
print("written checkout.html", len(co_doc))


# ---------- privacy.html and terms.html (shop legal pages; replace leftover religious-site redirects) ----------
def legal_doc(slug, title_key, desc_key, section_keys):
    url = SITE_URL + slug
    secs = []
    for hkey, dkey in section_keys:
        secs.append(
            f'<section class="legal-sec">\n'
            f'    <h2 data-i18n="{hkey}">{e(t(hkey))}</h2>\n'
            f'    <p data-i18n="{dkey}">{e(t(dkey))}</p>\n'
            f'  </section>'
        )
    body = "\n    ".join(secs)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="{title_key}">{e(t(title_key))}</title>
<meta name="description" content="{e(t(desc_key))}" data-i18n-content="{desc_key}">
<meta name="theme-color" content="#0e5a35">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SkillPostApp">
<meta property="og:title" content="{e(t(title_key))}" data-i18n-content="{title_key}">
<meta property="og:description" content="{e(t(desc_key))}" data-i18n-content="{desc_key}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="ar_AR"><meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="fi_FI">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">
<link rel="apple-touch-icon" href="assets/icon-180.png">
<link rel="preload" href="assets/fonts/cairo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/theme.css">
<script data-goatcounter="https://sadeekshop.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body class="page-legal">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<section class="req-hero">
  <div class="wrap narrow">
    <h1 data-i18n="{title_key}">{e(t(title_key))}</h1>
    <p class="lead" data-i18n="{desc_key}">{e(t(desc_key))}</p>
  </div>
</section>
<section class="sec">
  <div class="wrap narrow legal">
    {body}
    <p class="legal-contact"><a href="mailto:{EMAIL}"><bdi>{EMAIL}</bdi></a> &middot; <a href="https://wa.me/{WA_NUMBER}" target="_blank" rel="noopener">WhatsApp</a></p>
  </div>
</section>
</main>
{FOOT}
<script>window.I18N={json.dumps(T, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")};</script>
<script src="assets/app.js" defer></script>
</body>
</html>
'''

PRIVACY_SECS = [
    ("legal.privacy.s1.t", "legal.privacy.s1.d"),
    ("legal.privacy.s2.t", "legal.privacy.s2.d"),
    ("legal.privacy.s3.t", "legal.privacy.s3.d"),
    ("legal.privacy.s4.t", "legal.privacy.s4.d"),
    ("legal.privacy.s5.t", "legal.privacy.s5.d"),
    ("legal.privacy.s6.t", "legal.privacy.s6.d"),
    ("legal.privacy.s7.t", "legal.privacy.s7.d"),
    ("legal.privacy.s9.t", "legal.privacy.s9.d"),
    ("legal.privacy.s8.t", "legal.privacy.s8.d"),
]
TERMS_SECS = [
    ("legal.terms.s1.t", "legal.terms.s1.d"),
    ("legal.terms.s2.t", "legal.terms.s2.d"),
    ("legal.terms.s3.t", "legal.terms.s3.d"),
    ("legal.terms.s4.t", "legal.terms.s4.d"),
    ("legal.terms.s5.t", "legal.terms.s5.d"),
    ("legal.terms.s6.t", "legal.terms.s6.d"),
]
open(f"{OUT}/privacy.html", "w", encoding="utf-8").write(legal_doc("privacy.html", "legal.privacy.title", "legal.privacy.desc", PRIVACY_SECS))
open(f"{OUT}/terms.html", "w", encoding="utf-8").write(legal_doc("terms.html", "legal.terms.title", "legal.terms.desc", TERMS_SECS))
ABOUT_SECS = [
    ("about.page.s1.t", "about.page.s1.d"),
    ("about.page.s2.t", "about.page.s2.d"),
    ("about.page.s3.t", "about.page.s3.d"),
    ("about.page.s4.t", "about.page.s4.d"),
    ("about.page.s5.t", "about.page.s5.d"),
]
about_html = legal_doc("about.html", "about.page.title", "about.page.desc", ABOUT_SECS)
about_html = about_html.replace(
    f'<p class="lead" data-i18n="about.page.desc">{e(t("about.page.desc"))}</p>',
    f'<p class="lead" data-i18n="about.page.lead">{e(t("about.page.lead"))}</p>',
    1)
open(f"{OUT}/about.html", "w", encoding="utf-8").write(about_html)
print("written privacy.html, terms.html and about.html")

# ---------- one page per product (so each template can be found on Google by its own name) ----------
T.update({
    "pp.back":   {"ar": "كل القوالب", "en": "All templates", "fi": "Kaikki pohjat"},
    "pp.langs":  {"ar": "لغات القالب", "en": "Template languages", "fi": "Pohjan kielet"},
    "pp.price":  {"ar": "السعر", "en": "Price", "fi": "Hinta"},
    "pp.shots":  {"ar": "من داخل الملف", "en": "Inside the file", "fi": "Tiedoston sisältä"},
    "pp.more":   {"ar": "قوالب أخرى قد تهمك", "en": "You may also like", "fi": "Saatat pitää myös näistä"},
    "pp.customq":{"ar": "تحتاج تعديلًا يناسب عملك؟", "en": "Need it adapted to your business?", "fi": "Tarvitsetko muokkauksia yrityksellesi?"},
    "pp.customa":{"ar": "اطلب قالبًا خاصًا", "en": "Request a custom template", "fi": "Pyydä räätälöity pohja"},
})

def product_jsonld(p, url, img):
    node = b2ai.product_node(p, SITE_URL, L, buy_link)
    node["@id"] = url + "#product"
    node["url"] = url
    node["image"] = img
    node["brand"] = {"@type": "Brand", "name": "SkillPostApp"}
    if free_ok(p):  # during the free offer the file is free to download right now
        node["offers"]["price"] = 0
        node["offers"]["availability"] = b2ai.IN_STOCK
        node["offers"]["priceValidUntil"] = "2027-01-10"
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "SkillPostApp", "item": SITE_URL},
        {"@type": "ListItem", "position": 2, "name": node["name"], "item": url}]}
    return {"@context": "https://schema.org", "@graph": [node, crumbs]}

def pp_sticky(p, soon, dl, buy_url, buy_via, pr):
    """Phone bar on a product page: the same main action as the page (free download during the offer, else buy / download)."""
    name = f'<span class="ms-name" data-i18n="p.{p["id"]}.name">{e(t("p."+p["id"]+".name"))}</span>'
    if free_ok(p):
        wp = was_price(p)
        inner = (f'<div class="ms-info">{name}<span class="ms-price">{wp} <b>{tx("deal.now")}</b></span></div>'
                 f'<button type="button" class="btn btn-free" data-free-open="{e(p["id"])}">{icon("download")}{tx("sticky.free")}</button>')
        return sticky_bar(inner, "[data-main-cta], .pp-info .offer, .fo-dlg[open], #reviews, .foot").replace('class="m-sticky"', 'class="m-sticky" data-offer', 1)
    if dl:
        btn = f'<a class="btn btn-dl" href="{e(dl)}" download>{icon("download")}{tx("card.download")}</a>'
    elif soon or not buy_url or held(p):
        return ""
    else:
        btn = f'<a class="btn btn-buy" href="{e(buy_url)}" target="_blank" rel="noopener">{icon("cart")}{tx("card.buy")}</a>'
    inner = f'<div class="ms-info">{name}<span class="ms-price"><bdi data-price=\'{json.dumps(pr)}\'>{pr[L]}</bdi></span></div>{btn}'
    return sticky_bar(inner, "[data-main-cta], .foot")

def product_doc(p):
    pid = p["id"]
    slug = page_of(pid)
    url = SITE_URL + slug
    name_k, ben_k = f"p.{pid}.name", f"p.{pid}.ben"
    img = SITE_URL + f"assets/img/{pid}-800.webp"
    T[f"pp.{pid}.title"] = {l: f"{T[name_k][l]} | SkillPostApp" for l in ("ar", "en", "fi")}
    if pid in SEO.TITLE:  # Arabic search title: says "قالب Excel" + what the file does
        T[f"pp.{pid}.title"]["ar"] = f"{SEO.TITLE[pid]} | SkillPostApp"
    title = T[f"pp.{pid}.title"][L] if L in T[f"pp.{pid}.title"] else f"{t(name_k)} | SkillPostApp"
    desc_k = f"pp.{pid}.desc"
    T[desc_k] = dict(T[ben_k])
    if pid in SEO.DESC:
        T[desc_k]["ar"] = SEO.DESC[pid]
    soon, dl, buy_url, buy_via = b2ai.commerce(p, buy_link)
    pr = price(p["price"])
    if dl:
        action = f'<a class="btn btn-dl" href="{e(dl)}" download>{icon("download")}{tx("card.download")}</a>'
    elif soon or not buy_url:
        action = (f'<span class="btn btn-soon" aria-disabled="true">{tx("card.soon")}</span>' + notify_btn(p)) if soon else ''
    else:
        action = f'<a class="btn btn-buy" href="{e(buy_url)}" target="_blank" rel="noopener">{icon("cart")}{tx("card.buy")}<small class="via">{buy_via}</small></a>'
        if held(p):
            action = hold(action)
    others = []
    if not soon and not dl:
        for k, lab in (("etsy", "Etsy"), ("gumroad", "Gumroad"), ("sikka", "SIKKA")):
            if p.get(k) and buy_via != lab:
                _o = f'<a class="store" href="{e(p[k])}" target="_blank" rel="noopener">{lab}</a>'
                others.append(hold(_o) if held(p) else _o)
    df = {k: v for k, v in (p.get("demo_files") or {}).items() if k in ("ar", "en", "fi") and v}
    try_btn = ''
    if df and not soon and not dl:
        th = df.get(L) or df.get("ar") or df.get("en") or df.get("fi")
        try_btn = f'<a class="btn btn-demo" href="{e(th)}" data-demo=\'{json.dumps(df, ensure_ascii=False)}\' target="_blank" rel="noopener">{tx("card.try")}</a>'
    langs = "".join(f'<li class="lg lg-{l}">{tx("lang."+l)}</li>' for l in p["langs"])
    tags = "".join(f'<span class="tag tag-{g}">{tx("tag."+g)}</span>' for g in p["tags"])
    if free_ok(p):
        tags += f'<span class="tag tag-free" data-offer>{tx("offer.tag")}</span>'
    shots = []
    for n, (cen, car, cfi) in enumerate(p["demo"], 1):
        if not os.path.exists(os.path.join(OUT, "assets", "demo", f"{pid}-{n}.webp")):
            continue
        ck = f"pp.{pid}.cap{n}"
        T[ck] = {"ar": car or cen, "en": cen or car, "fi": cfi or cen or car}
        shots.append(f'<figure class="pp-shot"><img src="assets/demo/{pid}-{n}.webp" loading="lazy" decoding="async" alt="{e(t(ck))}" data-alt-key="{ck}">'
                     f'<figcaption data-i18n="{ck}">{e(t(ck))}</figcaption></figure>')
    shots_html = (f'<section class="sec"><div class="wrap"><h2 class="pp-h2">{tx("pp.shots")}</h2><div class="pp-shots">{"".join(shots)}</div></div></section>') if shots else ''
    rel = [q for q in PRODUCTS if q["id"] != pid and q["cat"] == p["cat"]][:3]
    rel += [q for q in PRODUCTS if q["id"] != pid and q not in rel][:3 - len(rel)]
    rel_html = "".join(f'<a class="pp-rel" href="{page_of(q["id"])}"><img src="assets/img/{q["id"]}-480.webp" loading="lazy" decoding="async" width="480" height="360" alt=""><span data-i18n="p.{q["id"]}.name">{e(t("p."+q["id"]+".name"))}</span></a>' for q in rel)
    ld = json.dumps(product_jsonld(p, url, img), ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="pp.{pid}.title">{e(title)}</title>
<meta name="description" content="{e(t(desc_k))}" data-i18n-content="{desc_k}">
<meta name="theme-color" content="#0e5a35">
<meta property="og:type" content="product">
<meta property="og:site_name" content="SkillPostApp">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(t(desc_k))}">
<meta property="og:image" content="{img}">
<meta property="og:url" content="{url}">
<meta property="product:price:amount" content="{0 if free_ok(p) else p['price']}"><meta property="product:price:currency" content="EUR">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">
<link rel="apple-touch-icon" href="assets/icon-180.png">
<link rel="preload" href="assets/fonts/cairo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/theme.css">
<link rel="stylesheet" href="assets/services.css">
{offer_head(pid)[0]}
<script type="application/ld+json">{ld}</script>
<script data-goatcounter="https://sadeekshop.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body class="page-product">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<nav class="wrap pp-crumbs" aria-label="breadcrumb"><a href="index.html#products">{tx("pp.back")}</a> <span aria-hidden="true">›</span> <span data-i18n="{name_k}">{e(t(name_k))}</span></nav>
<section class="sec pp-top">
  <div class="wrap pp-grid">
    <div class="pp-media">
      <img src="assets/img/{pid}-800.webp" srcset="assets/img/{pid}-480.webp 480w, assets/img/{pid}-800.webp 800w" sizes="(max-width:800px) 92vw, 560px" width="800" height="600" decoding="async" alt="{e(t(name_k))}" data-alt-key="{name_k}">
      {('<div class="tags">'+tags+'</div>') if tags else ''}
    </div>
    <div class="pp-info">
      <h1 data-i18n="{name_k}">{e(t(name_k))}</h1>
      <p class="lead" data-i18n="{ben_k}">{e(t(ben_k))}</p>
      <div class="pp-row">{tx("pp.langs","b")}<ul class="langs">{langs}</ul></div>
      <div class="pp-row"{' data-hold' if held(p) else ''}>{tx("pp.price","b")}<div class="price"><bdi data-price='{json.dumps(pr)}'>{pr[L]}</bdi></div></div>
      <div class="actions pp-actions" data-main-cta>{try_btn}{action}</div>
      {offer_block(p)}
      {('<div class="stores-alt"'+(' data-hold' if held(p) else '')+'>'+tx("card.also","span","also")+" ".join(others)+'</div>') if others else ''}
      <p class="pp-custom">{tx("pp.customq")} <a href="custom-template.html">{tx("pp.customa")}</a></p>
    </div>
  </div>
</section>
{shots_html}
{reviews_section()}
<section class="sec"><div class="wrap"><h2 class="pp-h2">{tx("pp.more")}</h2><div class="pp-rels">{rel_html}</div></div></section>
</main>
{pp_sticky(p, soon, dl, buy_url, buy_via, pr)}
{FOOT}
{offer_dialog()}
<script>window.I18N={json.dumps(T, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")};</script>
<script src="assets/app.js" defer></script>
<script src="assets/track.js" defer></script>
<script src="assets/sticky.js" defer></script>
{offer_head(pid)[1]}
</body>
</html>
"""

for _p in PRODUCTS:
    open(f"{OUT}/{page_of(_p['id'])}", "w", encoding="utf-8").write(product_doc(_p))
print(f"written {len(PRODUCTS)} product pages")

# ---------- articles (guides that answer real searches and lead to a template) ----------
from articles import ARTICLES
T.update({
    "art.read":  {"ar": "اقرأ الدليل", "en": "Read the guide", "fi": "Lue opas"},
    "art.lead":  {"ar": "أدلة عملية بالعربي لإدارة محلك وحساباتك في Excel.", "en": "Practical guides (in Arabic) for running your shop and books in Excel.", "fi": "Käytännön oppaita (arabiaksi) kaupan ja kirjanpidon hoitoon Excelissä."},
    "art.cta":   {"ar": "القالب الجاهز لهذا الدليل", "en": "The ready-made template for this guide", "fi": "Valmis pohja tähän oppaaseen"},
    "art.more":  {"ar": "أدلة أخرى", "en": "More guides", "fi": "Lisää oppaita"},
})
_PBYID = {q["id"]: q for q in PRODUCTS}

def _page_head(title, desc, url, og_type="article", img=None, ld=None):
    ld_tag = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>') if ld else ''
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0e5a35">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="SkillPostApp">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{img or og_img}">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">
<link rel="apple-touch-icon" href="assets/icon-180.png">
<link rel="preload" href="assets/fonts/cairo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/theme.css">
{ld_tag}
<script data-goatcounter="https://sadeekshop.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>"""

def _page_tail():
    i18n = json.dumps(T, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""{FOOT}
<script>window.I18N={i18n};</script>
<script src="assets/app.js" defer></script>
<script src="assets/track.js" defer></script>
</body>
</html>
"""

def article_doc(a):
    url = SITE_URL + f"article-{a['slug']}.html"
    p = _PBYID.get(a["product"])
    img = SITE_URL + f"assets/img/{p['id']}-800.webp" if p else og_img
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
          "datePublished": a["date"], "dateModified": a["date"], "inLanguage": "ar", "image": img,
          "mainEntityOfPage": url, "author": {"@type": "Organization", "name": "SkillPostApp", "url": SITE_URL},
          "publisher": {"@type": "Organization", "name": "SkillPostApp", "url": SITE_URL}}
    cta = ""
    if p:
        pid = p["id"]
        soon, dl, buy_url, buy_via = b2ai.commerce(p, buy_link)
        df = {k: v for k, v in (p.get("demo_files") or {}).items() if v}
        try_btn = (f'<a class="btn btn-demo" href="{e(df.get("ar") or next(iter(df.values())))}" target="_blank" rel="noopener">{tx("card.try")}</a>') if df else ""
        buy_btn = (f'<a class="btn btn-buy" href="{e(buy_url)}" target="_blank" rel="noopener">{icon("cart")}{tx("card.buy")}<small class="via">{buy_via}</small></a>') if buy_url else ""
        if held(p):
            buy_btn = ""  # free offer: no buy button here (these pages have no offer script); the hourly build brings it back after the end
        pr = price(p["price"])
        name_k, ben_k = f"p.{pid}.name", f"p.{pid}.ben"
        cta = f"""<aside class="art-cta">
  <a class="art-cta-img" href="{page_of(pid)}"><img src="assets/img/{pid}-480.webp" width="480" height="360" loading="lazy" decoding="async" alt="{e(t(name_k))}"></a>
  <div>
    <div class="art-cta-k">{tx("art.cta")}</div>
    <h3><a href="{page_of(pid)}" data-i18n="{name_k}">{e(t(name_k))}</a></h3>
    <p data-i18n="{ben_k}">{e(t(ben_k))}</p>
    <div class="actions pp-actions"><span class="price">{'' if held(p) else f"<bdi data-price='{json.dumps(pr)}'>{pr[L]}</bdi>"}</span>{try_btn}{buy_btn}</div>
  </div>
</aside>"""
    others = "".join(f'<li><a href="article-{o["slug"]}.html">{e(o["title"])}</a></li>' for o in ARTICLES if o["slug"] != a["slug"])
    more = (f'<h2>{tx("art.more")}</h2><ul class="art-list">{others}</ul>') if others else ''
    return _page_head(a["title"] + " | SkillPostApp", a["desc"], url, "article", img, ld) + f"""
<body class="page-article">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<nav class="wrap narrow pp-crumbs" aria-label="breadcrumb"><a href="articles.html">{tx("nav.articles")}</a></nav>
<article class="sec"><div class="wrap narrow art">
  <h1>{e(a["title"])}</h1>
  <p class="art-desc">{e(a["desc"])}</p>
  {a["body"]}
  {cta}
  {more}
</div></article>
</main>
""" + _page_tail()

def articles_index():
    url = SITE_URL + "articles.html"
    cards = "".join(f'<li class="art-card"><a href="article-{a["slug"]}.html"><h2>{e(a["title"])}</h2><p>{e(a["desc"])}</p><span class="art-go">{tx("art.read")} ←</span></a></li>' for a in ARTICLES)
    return _page_head("مقالات ودروس Excel للمحلات والمشاريع الصغيرة | SkillPostApp", t("art.lead"), url, "website") + f"""
<body class="page-article">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<section class="req-hero"><div class="wrap narrow"><h1 data-i18n="nav.articles">{e(t("nav.articles"))}</h1><p class="lead" data-i18n="art.lead">{e(t("art.lead"))}</p></div></section>
<section class="sec"><div class="wrap narrow"><ul class="art-cards">{cards}</ul></div></section>
</main>
""" + _page_tail()

for _a in ARTICLES:
    if _a["product"] not in _PBYID:
        raise SystemExit(f"article {_a['slug']}: product {_a['product']} is not on the site")
    open(f"{OUT}/article-{_a['slug']}.html", "w", encoding="utf-8").write(article_doc(_a))
open(f"{OUT}/articles.html", "w", encoding="utf-8").write(articles_index())
print(f"written {len(ARTICLES)} articles and articles.html")

# ---------- Excel function guides: excel-<slug>.html + excel-functions.html ----------
from functions import FUNCTIONS
T.update({
    "nav.functions": {"ar": "دوال Excel", "en": "Excel functions", "fi": "Excel-funktiot"},
})

def product_cta(p, kicker):
    pid = p["id"]
    soon, dl, buy_url, buy_via = b2ai.commerce(p, buy_link)
    df = {k: v for k, v in (p.get("demo_files") or {}).items() if v}
    try_btn = (f'<a class="btn btn-demo" href="{e(df.get("ar") or next(iter(df.values())))}" target="_blank" rel="noopener">{tx("card.try")}</a>') if df else ""
    buy_btn = (f'<a class="btn btn-buy" href="{e(buy_url)}" target="_blank" rel="noopener">{icon("cart")}{tx("card.buy")}<small class="via">{buy_via}</small></a>') if buy_url else ""
    if held(p):
        buy_btn = ""  # free offer: see art_cta
    pr = price(p["price"])
    name_k, ben_k = f"p.{pid}.name", f"p.{pid}.ben"
    return f"""<aside class="art-cta">
  <a class="art-cta-img" href="{page_of(pid)}"><img src="assets/img/{pid}-480.webp" width="480" height="360" loading="lazy" decoding="async" alt="{e(t(name_k))}"></a>
  <div>
    <div class="art-cta-k">{e(kicker)}</div>
    <h3><a href="{page_of(pid)}" data-i18n="{name_k}">{e(t(name_k))}</a></h3>
    <p data-i18n="{ben_k}">{e(t(ben_k))}</p>
    <div class="actions pp-actions"><span class="price">{'' if held(p) else f"<bdi data-price='{json.dumps(pr)}'>{pr[L]}</bdi>"}</span>{try_btn}{buy_btn}</div>
  </div>
</aside>"""

def _fn_syntax(f):
    s = e(f["syntax"])
    for i, (arg, _, _) in enumerate(f["parts"]):
        if "," in arg:
            continue
        s = s.replace(e(arg), f'<span class="fa{i}">{e(arg)}</span>', 1)
    return s

def _fn_table(f):
    tb = f["table"]; r0 = tb["first_row"]
    cols = "ABC"
    h = '<tr><th></th>' + "".join(f"<th>{c}</th>" for c in cols) + '</tr>'
    h += f'<tr class="hd"><td class="rn">{r0-1}</td>' + "".join(f"<td>{e(x)}</td>" for x in tb["head"]) + '</tr>'
    for i, r in enumerate(tb["rows"]):
        h += f'<tr data-i="{i}"><td class="rn">{r0+i}</td>' + "".join(f"<td>{e(x)}</td>" for x in r) + '</tr>'
    return f'<div class="xl-wrap"><table class="xl" dir="ltr">{h}</table></div>'

def _fn_try(f):
    rows = json.dumps(f["table"]["rows"], ensure_ascii=False)
    if f["try"]["type"] == "lookup":
        opts = "".join(f'<option{" selected" if r[0]=="قهوة" else ""}>{e(r[0])}</option>' for r in f["table"]["rows"])
        ctrl = f'''<label>الصنف (B11) <select id="fnA">{opts}</select></label>
<label>رقم العمود <select id="fnB"><option value="2" selected>2 · السعر</option><option value="3">3 · المخزون</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB");function run(){const i=R.findIndex(r=>r[0]===A.value),c=+B.value;
F.textContent=`=VLOOKUP(B11,A2:C9,${c},FALSE)`;O.textContent=i<0?"#N/A":R[i][c-1];mark(x=>x===i,c)}A.onchange=B.onchange=run;run();'''
    elif f["try"]["type"] == "xlookup":
        opts = "".join(f'<option{" selected" if r[1]=="S106" else ""}>{e(r[1])}</option>' for r in f["table"]["rows"]) + '<option>S999</option>'
        ctrl = f'''<label>الكود (F2) <select id="fnA">{opts}</select></label>
<label>ترجع <select id="fnB"><option value="1" selected>الصنف (A)</option><option value="3">السعر (C)</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB");function run(){const i=R.findIndex(r=>r[1]===A.value),c=+B.value,L=c===1?"A2:A9":"C2:C9";
F.textContent=`=XLOOKUP(F2,B2:B9,${L},"غير موجود")`;O.textContent=i<0?"غير موجود":R[i][c-1];mark(x=>x===i,c)}A.onchange=B.onchange=run;run();'''
    elif f["try"]["type"] == "countifs":
        sts = []
        for r in f["table"]["rows"]:
            if r[1] not in sts: sts.append(r[1])
        opts = "".join(f'<option{" selected" if c=="غير مدفوعة" else ""}>{e(c)}</option>' for c in sts)
        ctrl = f'''<label>الحالة (F2) <select id="fnA">{opts}</select></label>
<label>المبلغ <select id="fnB"><option value="0" selected>أي مبلغ</option><option value="100">أكبر من 100</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB");function run(){const m=+B.value,ok=i=>R[i][1]===A.value&&(!m||+R[i][2]>m);let n=0;R.forEach((r,i)=>{if(ok(i))n++});
F.textContent=m?`=COUNTIFS(B2:B9,F2,C2:C9,">${m}")`:"=COUNTIFS(B2:B9,F2)";O.textContent=n;mark(ok,2)}A.onchange=B.onchange=run;run();'''
    elif f["try"]["type"] == "if":
        opts = "".join(f'<option value="{i}">{e(r[0])}</option>' for i, r in enumerate(f["table"]["rows"]))
        ctrl = f'''<label>البائع <select id="fnA">{opts}</select></label>
<label>الصيغة <select id="fnB"><option value="s" selected>IF بسيطة</option><option value="n">IF داخل IF</option><option value="i">IFS</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB");function run(){const i=+A.value,r=i+2,s=+R[i][1],t=+R[i][2],m=B.value;let v;
if(m==="s"){v=s>=t?"حقق الهدف":"لم يحقق";F.textContent=`=IF(B${r}>=C${r},"حقق الهدف","لم يحقق")`}
else{v=s>=t*1.2?"ممتاز":s>=t?"حقق":"لم يحقق";F.textContent=m==="n"?`=IF(B${r}>=C${r}*1.2,"ممتاز",IF(B${r}>=C${r},"حقق","لم يحقق"))`:`=IFS(B${r}>=C${r}*1.2,"ممتاز",B${r}>=C${r},"حقق",TRUE,"لم يحقق")`}
O.textContent=v;mark(x=>x===i,2)}A.onchange=B.onchange=run;run();'''
    elif f["try"]["type"] == "iferror":
        opts = "".join(f'<option value="{i}"{" selected" if i == 1 else ""}>{e(r[0])}</option>' for i, r in enumerate(f["table"]["rows"]))
        ctrl = f'''<label>الصنف <select id="fnA">{opts}</select></label>
<label>الصيغة <select id="fnB"><option value="0">بدون IFERROR</option><option value="1" selected>مع IFERROR</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB");function run(){const i=+A.value,r=i+2,s=+R[i][1],q=+R[i][2],w=B.value==="1";
F.textContent=w?`=IFERROR(B${r}/C${r},0)`:`=B${r}/C${r}`;O.textContent=q===0?(w?"0":"#DIV/0!"):(s/q).toFixed(2);mark(x=>x===i,3)}A.onchange=B.onchange=run;run();'''
    elif f["try"]["type"] == "unique":
        ctrl = '''<label>تبي <select id="fnA"><option value="a" selected>كل العملاء بدون تكرار</option><option value="s">مرتبين أبجديًا</option><option value="o">اللي اشتروا مرة وحدة بس</option></select></label>'''
        js = '''const A=$("fnA");function run(){const m=A.value,c={},first={};R.forEach((r,i)=>{c[r[1]]=(c[r[1]]||0)+1;if(!(r[1] in first))first[r[1]]=i});
let L=Object.keys(first);if(m==="s")L=L.slice().sort((a,b)=>a.localeCompare(b,"ar"));if(m==="o")L=L.filter(n=>c[n]===1);
F.textContent=m==="s"?"=SORT(UNIQUE(B2:B9))":m==="o"?"=UNIQUE(B2:B9,,TRUE)":"=UNIQUE(B2:B9)";
O.textContent=L.length+" · "+L.join("، ");mark(i=>m==="o"?c[R[i][1]]===1:first[R[i][1]]===i,2)}A.onchange=run;run();'''
    elif f["try"]["type"] == "dates":
        opts = "".join(f'<option value="{i}">{e(r[0])}</option>' for i, r in enumerate(f["table"]["rows"]))
        today = f["try"]["today"]
        ctrl = f'''<label>العميل <select id="fnA">{opts}</select></label>
<label>اليوم (F2): {e(today)} <select id="fnB"><option value="e" selected>تاريخ آخر قسط (EDATE)</option><option value="m">كم شهر مرّ (DATEDIF)</option><option value="r">كم شهر باقي</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB"),P=t=>{const[d,m,y]=t.split("/").map(Number);return{d,m,y}},TD=P("%s"),pad=n=>String(n).padStart(2,"0");
function edate(a,k){let m=a.m-1+k,y=a.y+Math.floor(m/12);m=((m%%12)+12)%%12;const last=new Date(Date.UTC(y,m+1,0)).getUTCDate();return pad(Math.min(a.d,last))+"/"+pad(m+1)+"/"+y}
const fm=n=>n===1?"شهر واحد":n===2?"شهران":n>=3&&n<=10?n+" أشهر":n+" شهرًا";function dif(a,b){return(b.y-a.y)*12+(b.m-a.m)-(b.d<a.d?1:0)}
function run(){const i=+A.value,r=i+2,a=P(R[i][1]),k=+R[i][2],m=B.value;let v;
if(m==="e"){v=edate(a,k);F.textContent=`=EDATE(B${r},C${r})`}else if(m==="m"){v=fm(dif(a,TD));F.textContent=`=DATEDIF(B${r},$F$2,"m")`}
else{v=fm(Math.max(0,k-dif(a,TD)));F.textContent=`=MAX(0,C${r}-DATEDIF(B${r},$F$2,"m"))`}
O.textContent=v;mark(x=>x===i,m==="e"?2:3)}A.onchange=B.onchange=run;run();''' % today
    elif f["try"]["type"] == "workdays":
        opts = "".join(f'<option value="{i}">{e(r[0])}</option>' for i, r in enumerate(f["table"]["rows"]))
        ctrl = f'''<label>الشهر <select id="fnA">{opts}</select></label>
<label>العطلة الأسبوعية <select id="fnB"><option value="1" selected>السبت والأحد</option><option value="7">الجمعة والسبت</option><option value="16">الجمعة فقط</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB"),W={"1":[6,0],"7":[5,6],"16":[5]},P=t=>{const[d,m,y]=t.split("/").map(Number);return Date.UTC(y,m-1,d)};
function run(){const i=+A.value,r=i+2,c=B.value,off=W[c];let n=0;for(let t=P(R[i][1]);t<=P(R[i][2]);t+=864e5){if(!off.includes(new Date(t).getUTCDay()))n++}
F.textContent=c==="1"?`=NETWORKDAYS(B${r},C${r})`:`=NETWORKDAYS.INTL(B${r},C${r},${c})`;O.textContent=n+" يوم عمل";mark(x=>x===i,0)}A.onchange=B.onchange=run;run();'''
    elif f["try"]["type"] == "dropdown":
        ch = f["try"]["options"]
        opts = "".join(f'<option>{e(c)}</option>' for c in ch)
        ctrl = f'''<label>اختر من القائمة <select id="fnA">{opts}</select></label>
<label>أو اكتب بنفسك <input id="fnB" type="text" autocomplete="off" placeholder="مثلًا: مدفوع"></label>'''
        js = '''const A=$("fnA"),B=$("fnB"),CH=%s;F.textContent="السماح: قائمة · المصدر: "+CH.join(",");
function run(src){if(src==="a")B.value="";const t=B.value.trim(),v=t||A.value;if(t&&!CH.includes(t)){O.textContent=`مرفوض ✗ «${t}» مو من القائمة، فـ Excel ما يقبلها`;mark(()=>false,0);return}
const n=R.filter(r=>r[2]===v).length,w=n===1?"صف واحد":n===2?"صفّان":n+" صفوف";O.textContent=`مقبول ✓ «${v}» · في الجدول ${w} بهذي الحالة`;mark(i=>R[i][2]===v,3)}
A.onchange=()=>run("a");B.oninput=()=>run("b");run("a");''' % json.dumps(ch, ensure_ascii=False)
    elif f["try"]["type"] == "pivot":
        ctrl = '''<label>الصفوف <select id="fnA"><option value="1" selected>الحساب</option><option value="0">الشهر</option></select></label>
<label>القيم <select id="fnB"><option value="s" selected>مجموع المبلغ</option><option value="c">عدد</option><option value="a">متوسط المبلغ</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB");function run(){const k=+A.value,m=B.value,G={};R.forEach(r=>{(G[r[k]]=G[r[k]]||[]).push(+r[2])});
const f=a=>m==="c"?a.length:m==="a"?(a.reduce((x,y)=>x+y,0)/a.length):a.reduce((x,y)=>x+y,0),fmt=v=>Number.isInteger(v)?String(v):v.toFixed(1),all=R.map(r=>+r[2]);
F.textContent="الصفوف: "+(k===1?"الحساب":"الشهر")+" · القيم: "+B.options[B.selectedIndex].text;
O.textContent=Object.keys(G).map(g=>g+": "+fmt(f(G[g]))).join(" · ")+" · الإجمالي: "+fmt(f(all));mark(()=>false,0)}A.onchange=B.onchange=run;run();'''
    elif f["try"]["type"] == "filter":
        cats = []
        for r in f["table"]["rows"]:
            if r[1] not in cats: cats.append(r[1])
        opts = "".join(f'<option{" selected" if c=="أكل" else ""}>{e(c)}</option>' for c in cats)
        ctrl = f'''<label>الفئة (F2) <select id="fnA">{opts}</select></label>
<label>المبلغ <select id="fnB"><option value="0" selected>أي مبلغ</option><option value="25">أكبر من 25</option><option value="50">أكبر من 50</option></select></label>'''
        js = '''const A=$("fnA"),B=$("fnB");function run(){const m=+B.value,ok=i=>R[i][1]===A.value&&(!m||+R[i][2]>m);const hit=R.filter((r,i)=>ok(i));
F.textContent=m?`=FILTER(A2:C9,(B2:B9=F2)*(C2:C9>${m}),"لا يوجد")`:`=FILTER(A2:C9,B2:B9=F2,"لا يوجد")`;
const n=hit.length;O.textContent=n?(n===1?"صف واحد: ":n===2?"صفّان: ":`${n} صفوف: `)+hit.map(r=>r[0]+" · "+r[2]+" €").join("، "):"لا يوجد";mark(ok,3)}A.onchange=B.onchange=run;run();'''
    else:
        cats = []
        for r in f["table"]["rows"]:
            if r[1] not in cats: cats.append(r[1])
        opts = "".join(f'<option{" selected" if c=="أكل" else ""}>{e(c)}</option>' for c in cats)
        ctrl = f'<label>الفئة (F2) <select id="fnA">{opts}</select></label>'
        js = '''const A=$("fnA");function run(){let s=0;R.forEach(r=>{if(r[1]===A.value)s+=+r[2]});
F.textContent="=SUMIFS(C2:C9,B2:B9,F2)";O.textContent=s;mark(i=>R[i][1]===A.value,3)}A.onchange=run;run();'''
    txt_f = f["try"]["type"] in ("dropdown", "pivot")
    txt_o = f["try"]["type"] in ("dropdown", "pivot", "unique", "filter", "if", "dates", "workdays")
    return f'''<div class="fn-try" id="fnTry">
<div class="fn-ctrl">{ctrl}</div>
<div class="fn-out"><code dir="{"rtl" if txt_f else "ltr"}" id="fnF"{' class="txt"' if txt_f else ""}></code><span>النتيجة:</span><b id="fnO"{' class="txt"' if txt_o else ""}></b></div>
</div>
<script>(()=>{{const $=id=>document.getElementById(id),R={rows},F=$("fnF"),O=$("fnO"),T=document.querySelectorAll(".fn-ex .xl tr[data-i]");
function mark(ok,col){{T.forEach((tr,i)=>{{const on=ok(i);tr.classList.toggle("on",on);[...tr.children].forEach((td,j)=>td.classList.toggle("hit",on&&j===col))}})}}
{js}}})();</script>'''

def _fn_video(f):
    if not f.get("video"):
        return "", None
    at = datetime.datetime.fromisoformat(f["video_at"])
    if datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) < at:
        return "", None
    vid = f["video"]
    html = f'''<figure class="fn-video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="شرح {e(f["name"])} في 30 ثانية" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></figure>'''
    vo = {"@type": "VideoObject", "name": f"دالة {f['name']} في 30 ثانية", "description": f["one"],
          "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", "uploadDate": f["video_at"] + "Z",
          "embedUrl": f"https://www.youtube.com/embed/{vid}", "contentUrl": f"https://www.youtube.com/shorts/{vid}"}
    return html, vo

def fn_doc(i, f):
    url = SITE_URL + f"excel-{f['slug']}.html"
    p = _PBYID.get(f["product"])
    img = SITE_URL + f"assets/img/{p['id']}-800.webp" if p else og_img
    video_html, vo = _fn_video(f)
    art = {"@type": "TechArticle", "headline": f["title"], "description": f["desc"], "datePublished": f["date"], "dateModified": _today_fn,
           "inLanguage": "ar", "image": img, "mainEntityOfPage": url, "about": f"Excel {f['name']} function",
           "author": {"@type": "Organization", "name": "SkillPostApp", "url": SITE_URL},
           "publisher": {"@type": "Organization", "name": "SkillPostApp", "url": SITE_URL}}
    if vo: art["video"] = vo
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "SkillPostApp", "item": SITE_URL},
        {"@type": "ListItem", "position": 2, "name": t("nav.functions"), "item": SITE_URL + "excel-functions.html"},
        {"@type": "ListItem", "position": 3, "name": f["name"], "item": url}]}
    ld = {"@context": "https://schema.org", "@graph": [art, crumbs]}
    parts = "".join(f'<li class="fa{j}"><code dir="ltr">{e(a)}</code><div><b>{e(q)}</b><p>{e(d)}</p></div></li>' for j, (a, q, d) in enumerate(f["parts"]))
    if f.get("syntax"):
        syn_block = f'<h2>الصيغة العامة</h2>\n  <pre class="fn-syn" dir="ltr">{_fn_syntax(f)}</pre>\n  <ol class="fn-parts">{parts}</ol>'
    else:  # a feature, not a function (dropdown list, PivotTable): numbered steps instead of a formula
        how = "".join(f'<li><b>{e(q)}</b><p>{e(d)}</p></li>' for _, q, d in f["parts"])
        syn_block = f'<h2>{e(f.get("steps_title", "طريقة العمل"))}</h2>\n  <ol class="fn-how">{how}</ol>'
    steps = "".join(f"<li>{s}</li>" for s in f["steps"])
    mistakes = "".join(f'<details class="fn-err"><summary>{e(a)}</summary><p>{b}</p></details>' for a, b in f["mistakes"])
    related = "".join(f'<li><code dir="ltr">{e(a)}</code> {e(b)}</li>' for a, b in f["related"])
    prv = FUNCTIONS[i - 1] if i > 0 else None
    nxt = FUNCTIONS[i + 1] if i + 1 < len(FUNCTIONS) else None
    pager = '<nav class="fn-pager">' + (f'<a href="excel-{prv["slug"]}.html">→ {e(prv["name"])}</a>' if prv else '<span></span>') + \
            '<a href="excel-functions.html">كل الدوال</a>' + (f'<a href="excel-{nxt["slug"]}.html">{e(nxt["name"])} ←</a>' if nxt else '<span></span>') + '</nav>'
    mid = ""
    if p:
        _pn = e(t("p." + p["id"] + ".name"))
        mid = f'<p class="fn-mid">تبي هذا شغّال جاهز بدون ما تكتب صيغ؟ <a href="{page_of(p["id"])}">شوف {_pn}</a></p>'
    cta = product_cta(p, "تبي النسخة الكاملة جاهزة؟") if p else ""
    return _page_head(f["title"] + " | SkillPostApp", f["desc"], url, "article", img, ld) + f"""
<body class="page-article page-fn">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<nav class="wrap narrow pp-crumbs" aria-label="breadcrumb"><a href="excel-functions.html">{tx("nav.functions")}</a> / <span dir="ltr">{e(f["name"])}</span></nav>
<article class="sec"><div class="wrap narrow art">
  <div class="fn-ep">{"دالة في 30 ثانية" if f.get("syntax") else "Excel في 30 ثانية"} · الحلقة {f["episode"]}</div>
  <h1>{e(f["title"])}</h1>
  <p class="fn-one"><b dir="ltr">{e(f["name"])}</b> {e(f["one"])}</p>
  {video_html}
  {syn_block}
  <h2>مثال عملي</h2>
  <div class="fn-ex">{_fn_table(f)}</div>
  <ol class="fn-steps">{steps}</ol>
  <h2>جرّبها هنا</h2>
  <p>غيّر الاختيار وشوف الصيغة والنتيجة، والصف المطابق يتلوّن في الجدول فوق.</p>
  {_fn_try(f)}
  {mid}
  <h2>أخطاء شائعة وكيف تتجنبها</h2>
  {mistakes}
  <h2>دوال مرتبطة وبدائل</h2>
  <ul class="fn-rel">{related}</ul>
  <h2>ملف Excel مجاني للتجربة</h2>
  <p>نفس المثال جاهز بالصيغ، مع قائمة منسدلة تغيّر منها وتشوف النتيجة.</p>
  <p><a class="btn btn-dl" href="{e(f["file"])}" download>{icon("download")}تحميل الملف المجاني (.xlsx)</a></p>
  {cta}
  {pager}
</div></article>
</main>
""" + _page_tail()

def functions_index():
    url = SITE_URL + "excel-functions.html"
    cards = "".join(f'<li class="art-card"><a href="excel-{f["slug"]}.html"><h2><span dir="ltr">{e(f["name"])}</span>: {e(f["one"])}</h2><p>الحلقة {f["episode"]} · {"صيغة" if f.get("syntax") else "خطوات"}، مثال، أخطاء شائعة، وملف مجاني</p><span class="art-go">{tx("art.read")} ←</span></a></li>' for f in FUNCTIONS)
    desc = "شرح دوال Excel بالعربي ببساطة: كل دالة بصيغتها وشرح كل جزء، مثال عملي، أخطاء شائعة، وملف Excel مجاني للتجربة."
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "شرح دوال Excel بالعربي", "description": desc, "url": url, "inLanguage": "ar"}
    return _page_head("شرح دوال Excel بالعربي مع أمثلة وملفات مجانية | SkillPostApp", desc, url, "website", None, ld) + f"""
<body class="page-article">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<section class="req-hero"><div class="wrap narrow"><h1>شرح دوال Excel بالعربي</h1><p class="lead">{e(desc)}</p></div></section>
<section class="sec"><div class="wrap narrow"><ul class="art-cards">{cards}</ul></div></section>
</main>
""" + _page_tail()

import datetime
_today_fn = datetime.date.today().isoformat()
for _i, _f in enumerate(FUNCTIONS):
    if _f["product"] not in _PBYID:
        raise SystemExit(f"function {_f['slug']}: product {_f['product']} is not on the site")
    if not os.path.exists(os.path.join(OUT, _f["file"])):
        raise SystemExit(f"function {_f['slug']}: free file {_f['file']} is missing")
    open(f"{OUT}/excel-{_f['slug']}.html", "w", encoding="utf-8").write(fn_doc(_i, _f))
open(f"{OUT}/excel-functions.html", "w", encoding="utf-8").write(functions_index())
print(f"written {len(FUNCTIONS)} function guides and excel-functions.html")

# ---------- landing-page service + free-tool pages (ALV, dish cost, shop inventory) ----------
def _head_i18n(title_key, desc_key, url, ld=None, og_type="website", img=None):
    ld_tag = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>') if ld else ''
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="{title_key}">{e(t(title_key))}</title>
<meta name="description" content="{e(t(desc_key))}" data-i18n-content="{desc_key}">
<meta name="theme-color" content="#0e5a35">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="SkillPostApp">
<meta property="og:title" content="{e(t(title_key))}" data-i18n-content="{title_key}">
<meta property="og:description" content="{e(t(desc_key))}" data-i18n-content="{desc_key}">
<meta property="og:image" content="{img or og_img}">
<meta property="og:locale" content="ar_AR"><meta property="og:locale:alternate" content="en_US"><meta property="og:locale:alternate" content="fi_FI">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">
<link rel="apple-touch-icon" href="assets/icon-180.png">
<link rel="preload" href="assets/fonts/cairo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/theme.css">
<link rel="stylesheet" href="assets/services.css">
{ld_tag}
<script data-goatcounter="https://sadeekshop.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>"""

def _tail_i18n(scripts=""):
    i18n = json.dumps(T, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""{FOOT}
<script>window.I18N={i18n};</script>
<script src="assets/app.js" defer></script>
{scripts}<script src="assets/track.js" defer></script>
</body>
</html>
"""

def _need_cta(p):
    """Product card for a free-tool page: same commerce rules as the shop (free = download, soon = no buy)."""
    pid = p["id"]
    soon, dl, buy_url, buy_via = b2ai.commerce(p, buy_link)
    pr = price(p["price"])
    if dl:
        act = f'<a class="btn btn-dl" href="{e(dl)}" download>{icon("download")}{tx("card.download")}</a>'
    elif soon or not buy_url:
        act = (f'<span class="btn btn-soon" aria-disabled="true">{tx("card.soon")}</span>' + notify_btn(p)) if soon else ''
    else:
        act = f'<a class="btn btn-buy" href="{e(buy_url)}" target="_blank" rel="noopener">{icon("cart")}{tx("card.buy")}<small class="via">{buy_via}</small></a>'
        if held(p):
            act = ""  # free offer: no buy button (the hourly build brings it back after the end)
    name_k, ben_k = f"p.{pid}.name", f"p.{pid}.ben"
    return f"""<aside class="art-cta">
  <a class="art-cta-img" href="{page_of(pid)}"><img src="assets/img/{pid}-480.webp" width="480" height="360" loading="lazy" decoding="async" alt="{e(t(name_k))}" data-alt-key="{name_k}"></a>
  <div>
    <h3><a href="{page_of(pid)}" data-i18n="{name_k}">{e(t(name_k))}</a></h3>
    <p data-i18n="{ben_k}">{e(t(ben_k))}</p>
    <div class="actions pp-actions"><span class="price">{'' if held(p) else f"<bdi data-price='{json.dumps(pr)}'>{pr[L]}</bdi>"}</span><a class="btn btn-demo" href="{page_of(pid)}">{tx("card.details")}</a>{act}</div>
  </div>
</aside>"""

T.setdefault("card.details", {"ar": "التفاصيل", "en": "Details", "fi": "Lisätiedot"})

def _field(name, key, value, attrs=""):
    return f'<div class="f"><label for="t-{name}" data-i18n="{key}">{e(t(key))}</label><input id="t-{name}" name="{name}" inputmode="decimal" value="{e(value)}" autocomplete="off" dir="ltr"{attrs}></div>'

def _out(key, out):
    return f'<div class="t-out"><span data-i18n="{key}">{e(t(key))}</span><b data-out="{out}" dir="ltr">–</b></div>'

def _tool(kind):
    if kind == "vat":
        rates = "".join(f'<option value="{v}"{" selected" if v == "25.5" else ""}>{lab_}</option>'
                        for v, lab_ in (("25.5", "25,5 %"), ("13.5", "13,5 %"), ("10", "10 %"), ("0", "0 %")))
        body = (f'<div class="f-row2">{_field("amount", "tool.amount", "100")}'
                f'<div class="f"><label for="t-rate" data-i18n="tool.rate">{e(t("tool.rate"))}</label><select id="t-rate" name="rate" dir="ltr">{rates}</select></div></div>'
                f'<fieldset class="t-mode"><legend data-i18n="tool.mode">{e(t("tool.mode"))}</legend>'
                f'<label><input type="radio" name="mode" value="net" checked> <span data-i18n="tool.mode.net">{e(t("tool.mode.net"))}</span></label>'
                f'<label><input type="radio" name="mode" value="gross"> <span data-i18n="tool.mode.gross">{e(t("tool.mode.gross"))}</span></label></fieldset>'
                f'<div class="t-outs" aria-live="polite">{_out("tool.net", "net")}{_out("tool.vat", "vat")}{_out("tool.gross", "gross")}</div>')
    elif kind == "dish":
        def _cell(n, key, extra=""):
            return f'<label class="t-c t-{n}"><span class="t-lbl" data-lbl="{key}">{e(t(key))}</span><input name="{n}"{extra}></label>'
        row = (f'<div class="t-row" data-row>{_cell("ing", "tool.ing", " maxlength=\"60\"")}'
               f'{_cell("qty", "tool.qty", " inputmode=\"decimal\" dir=\"ltr\"")}'
               f'{_cell("price", "tool.unitp", " inputmode=\"decimal\" dir=\"ltr\"")}'
               f'{_cell("yield", "tool.yield", " inputmode=\"decimal\" dir=\"ltr\"")}'
               f'<b class="t-line" data-out="line" dir="ltr">–</b><button type="button" class="t-del" data-del>{icon("x","ic sm")}</button></div>')
        body = (f'<div class="t-table"><div class="t-row t-hd"><span data-i18n="tool.ing">{e(t("tool.ing"))}</span><span data-i18n="tool.qty">{e(t("tool.qty"))}</span>'
                f'<span data-i18n="tool.unitp">{e(t("tool.unitp"))}</span><span data-i18n="tool.yield">{e(t("tool.yield"))}</span><span>€</span><span></span></div>'
                f'<div data-rows></div><template>{row}</template></div>'
                f'<p><button type="button" class="btn btn-demo" data-add data-i18n="tool.add">{e(t("tool.add"))}</button></p>'
                f'<div class="f-row2">{_field("target", "tool.target", "30")}<div></div></div>'
                f'<div class="t-outs" aria-live="polite">{_out("tool.cost", "cost")}{_out("tool.pnet", "pnet")}{_out("tool.pgross", "pgross")}</div>')
    else:
        body = (f'<div class="f-row2">{_field("onhand", "tool.onhand", "40")}{_field("daily", "tool.daily", "6")}</div>'
                f'<div class="f-row2">{_field("lead", "tool.lead", "4")}{_field("safety", "tool.safety", "2")}</div>'
                f'<div class="t-outs" aria-live="polite">{_out("tool.days", "days")}{_out("tool.ss", "ss")}{_out("tool.rop", "rop")}</div>'
                f'<p class="t-status" data-out="status" role="status"></p>')
    return f'''<div class="req-form tool" data-tool="{kind}">
      <h2 data-i18n="need.tool">{e(t("need.tool"))}</h2>
      {body}
      <p class="f-note" data-i18n="need.tool.note">{e(t("need.tool.note"))}</p>
    </div>'''

def need_doc(slug, k, pids, req_type, kind):
    url = SITE_URL + slug
    prods = [_PBYID[i] for i in pids if i in _PBYID]
    if not prods:
        raise SystemExit(f"{slug}: none of {pids} is on the site")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": t(f"{k}.meta.title"), "description": t(f"{k}.meta.desc"), "inLanguage": ["ar", "en", "fi"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SkillPostApp", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": t(f"{k}.title"), "item": url}]}]}
    hows = "".join(f'<li data-i18n="{k}.h{n}">{e(t(f"{k}.h{n}"))}</li>' for n in (1, 2, 3))
    extra = ""
    if k == "vat":
        rates = "".join(f'<li data-i18n="vat.r{n}">{e(t(f"vat.r{n}"))}</li>' for n in (1, 2, 3))
        extra = (f'<h2 data-i18n="vat.rates.title">{e(t("vat.rates.title"))}</h2><ul class="need-list">{rates}</ul>'
                 f'<p class="need-note" data-i18n="vat.note">{e(t("vat.note"))}</p>'
                 f'<p class="need-src"><a href="{SC.VAT_SOURCE_URL}" target="_blank" rel="noopener" data-i18n="vat.source">{e(t("vat.source"))}</a></p>')
    ctas = "".join(_need_cta(p) for p in prods)
    return _head_i18n(f"{k}.meta.title", f"{k}.meta.desc", url, ld) + f"""
<body class="page-need">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<section class="req-hero">
  <div class="wrap narrow">
    <p class="eyebrow" data-i18n="{k}.kicker">{e(t(f"{k}.kicker"))}</p>
    <h1 data-i18n="{k}.title">{e(t(f"{k}.title"))}</h1>
    <p class="lead" data-i18n="{k}.lead">{e(t(f"{k}.lead"))}</p>
  </div>
</section>
<section class="sec sec-tint">
  <div class="wrap narrow">
    {_tool(kind)}
  </div>
</section>
<section class="sec">
  <div class="wrap narrow art">
    <h2 data-i18n="need.how">{e(t("need.how"))}</h2>
    <ul class="need-list">{hows}</ul>
    {extra}
    <h2 data-i18n="need.products">{e(t("need.products"))}</h2>
    {ctas}
    <p class="pp-custom">{tx("need.custom.q")} <a href="custom-template.html?type={req_type}">{tx("need.custom.a")}</a></p>
  </div>
</section>
</main>
""" + _tail_i18n('<script src="assets/tools.js" defer></script>\n')

for _slug, _k, _pids, _rt, _kind in SC.NEED_PAGES:
    open(f"{OUT}/{_slug}", "w", encoding="utf-8").write(need_doc(_slug, _k, _pids, _rt, _kind))
print(f"written {len(SC.NEED_PAGES)} free-tool pages")

def landing_doc():
    url = SITE_URL + "landing-page.html"
    ld = {"@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "url": url,
          "name": t("lp.title"), "description": t("lp.meta.desc"), "serviceType": "Landing page design",
          "areaServed": "FI", "availableLanguage": ["ar", "en", "fi"],
          "provider": {"@type": "Person", "name": "Sadeek Trablsia", "email": EMAIL},
          "offers": {"@type": "Offer", "priceCurrency": "EUR", "price": CRO.LP_PRICE_FROM,
                     "priceSpecification": {"@type": "PriceSpecification", "minPrice": CRO.LP_PRICE_FROM, "priceCurrency": "EUR"}}}
    gets = "".join(f'<li>{icon("check","ic sm")}{tx(f"lp.g{n}")}</li>' for n in range(1, 6))
    steps = "".join(f'''<li class="step"><span class="step-n">{n}</span><span class="step-ic">{icon(ic)}</span><h3 data-i18n="lp.how.{n}t">{e(t(f"lp.how.{n}t"))}</h3><p data-i18n="lp.how.{n}d">{e(t(f"lp.how.{n}d"))}</p></li>'''
                    for n, ic in zip(range(1, 4), ["mail", "receipt", "check"]))
    return _head_i18n("lp.meta.title", "lp.meta.desc", url, ld) + f"""
<body class="page-req page-lp">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<section class="req-hero">
  <div class="wrap narrow">
    <p class="eyebrow" data-i18n="lp.kicker">{e(t("lp.kicker"))}</p>
    <h1 data-i18n="lp.title">{e(t("lp.title"))}</h1>
    <p class="lead" data-i18n="lp.lead">{e(t("lp.lead"))}</p>
    <p data-main-cta><a class="btn btn-yellow btn-lg" href="#request">{icon("mail")}{tx("lp.cta")}</a></p>
  </div>
</section>
<section class="sec">
  <div class="wrap narrow">
    <div class="sec-head"><h2 data-i18n="lp.get.title">{e(t("lp.get.title"))}</h2></div>
    <ul class="ticks lp-gets">{gets}</ul>
    <div class="lp-terms" id="price">
      <h3 data-i18n="lp.terms.title">{e(t("lp.terms.title"))}</h3>
      <ul>{"".join(f'<li>{icon(ic,"ic sm")}{tx("lp.terms."+k)}</li>' for k, ic in (("price","receipt"),("time","check"),("rev","check")))}</ul>
    </div>
  </div>
</section>
<section class="sec sec-tint" id="how">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="lp.how.kicker">{e(t("lp.how.kicker"))}</p>
      <h2 data-i18n="lp.how.title">{e(t("lp.how.title"))}</h2>
    </div>
    <ol class="steps">{steps}</ol>
  </div>
</section>
<section class="sec" id="sample">
  <div class="wrap narrow">
    <div class="lp-sample">
      <span class="web-tag" data-i18n="web.demo.tag">{e(t("web.demo.tag"))}</span>
      <h2 data-i18n="web.demo.name">{e(t("web.demo.name"))}</h2>
      <p data-i18n="lp.sample.text">{e(t("lp.sample.text"))}</p>
      <a class="btn btn-demo" href="demo-restaurant.html" target="_blank" rel="noopener">{tx("lp.sample.cta")}</a>
    </div>
  </div>
</section>
<section class="sec sec-tint" id="request">
  <div class="wrap narrow">
    <form class="req-form" id="reqForm" novalidate data-email="{EMAIL}" data-channel="email" data-subject="Landing page request">
      <h2 data-i18n="lp.form.title">{e(t("lp.form.title"))}</h2>
      <p class="f-note" data-i18n="req.form.note">{e(t("req.form.note"))}</p>
      <input type="hidden" name="type" value="landing">
      <div class="f-row2">
        <div class="f">{lab("f-name","req.f.name",True)}<input id="f-name" name="name" type="text" autocomplete="name" required maxlength="120" aria-describedby="f-name-err">{err("f-name","req.err.name")}</div>
        <div class="f">{lab("f-email","req.f.email",True)}<input id="f-email" name="email" type="email" autocomplete="email" required maxlength="160" dir="ltr" aria-describedby="f-email-err">{err("f-email","req.err.email")}</div>
      </div>
      <div class="f">{lab("f-desc","req.f.desc",True)}<textarea id="f-desc" name="desc" rows="6" required maxlength="3000" placeholder="{e(t("lp.f.desc.ph"))}" data-i18n-ph="lp.f.desc.ph" aria-describedby="f-desc-err"></textarea>{err("f-desc","req.err.desc")}</div>
      <div class="f-row2">
        <div class="f">{lab("f-deadline","req.f.deadline",False)}<input id="f-deadline" name="deadline" type="date"></div>
        <div class="f">{lab("f-budget","req.f.budget",False)}<input id="f-budget" name="budget" type="text" maxlength="60" placeholder="{e(t("req.f.budget.ph"))}" data-i18n-ph="req.f.budget.ph"></div>
      </div>
      <button class="btn btn-primary btn-lg" type="submit">{icon("mail")}{tx("req.submit")}</button>
      <p class="f-ok" id="reqOk" role="status" data-i18n="req.ok" hidden>{e(t("req.ok"))}</p>
      <p class="f-fallback"><span data-i18n="req.fallback">{e(t("req.fallback"))}</span> <a href="mailto:{EMAIL}?subject=Landing%20page%20request"><bdi>{EMAIL}</bdi></a></p>
      <div class="f-copy" id="reqCopy"><button type="button" class="btn btn-demo btn-sm" data-copy="text">{icon("copy")}{tx("req.copy.text")}</button><button type="button" class="btn btn-demo btn-sm" data-copy="email">{icon("copy")}{tx("req.copy.email")}</button><span class="f-copy-ok" id="reqCopyOk" role="status" hidden data-i18n="req.copy.done">{e(t("req.copy.done"))}</span></div>
      <p class="f-note f-copy-hint" data-i18n="req.copy.hint">{e(t("req.copy.hint"))}</p>
    </form>
  </div>
</section>
</main>
""" + sticky_bar(f'<div class="ms-info"><span class="ms-name" data-i18n="lp.title">{e(t("lp.title"))}</span></div><a class="btn btn-yellow" href="#request">{icon("mail")}{tx("lp.sticky")}</a>', "[data-main-cta], #request, .foot") + _tail_i18n('<script src="assets/request.js" defer></script>\n<script src="assets/sticky.js" defer></script>\n')

open(f"{OUT}/landing-page.html", "w", encoding="utf-8").write(landing_doc())
print("written landing-page.html")

def skill_doc():
    url = SITE_URL + "skill.html"
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "@id": url + "#app", "url": url,
          "name": "Skill", "description": t("sk.meta.desc"), "operatingSystem": "Windows 10, Windows 11",
          "applicationCategory": "BusinessApplication", "softwareVersion": SC.SKILL_VERSION,
          "downloadUrl": SC.SKILL_FILE, "inLanguage": ["ar", "en", "fi"],
          "author": {"@type": "Person", "name": "Sadeek Trablsia", "email": EMAIL}}
    feats = "".join(f'<li>{icon("check","ic sm")}{tx(f"sk.f{n}")}</li>' for n in range(1, 12))
    steps = "".join(f'''<li class="step"><span class="step-n">{n}</span><span class="step-ic">{icon(ic)}</span><h3 data-i18n="sk.how.{n}t">{e(t(f"sk.how.{n}t"))}</h3><p data-i18n="sk.how.{n}d">{e(t(f"sk.how.{n}d"))}</p></li>'''
                    for n, ic in zip(range(1, 4), ["download", "shield", "check"]))
    dl = f'<a class="btn btn-yellow btn-lg" href="{SC.SKILL_FILE}" download>{icon("download")}{tx("sk.cta")}</a>'
    return _head_i18n("sk.meta.title", "sk.meta.desc", url, ld) + f"""
<body class="page-req page-lp page-skill">
<a class="skip" href="#main" data-i18n="skip">{e(t("skip"))}</a>
{header("index.html")}
<main id="main">
<section class="req-hero">
  <div class="wrap narrow">
    <p class="eyebrow" data-i18n="sk.kicker">{e(t("sk.kicker"))}</p>
    <h1 data-i18n="sk.title">{e(t("sk.title"))}</h1>
    <p class="lead" data-i18n="sk.lead">{e(t("sk.lead"))}</p>
    <p>{dl}</p>
    <p class="sk-meta"><span data-i18n="sk.ver">{e(t("sk.ver"))}</span> <bdi class="sk-v" data-src="{SC.SKILL_UPDATE_TXT}">{SC.SKILL_VERSION}</bdi> · <span data-i18n="sk.meta">{e(t("sk.meta"))}</span></p>
  </div>
</section>
<section class="sec">
  <div class="wrap narrow">
    <figure class="sk-shot"><img src="assets/img/skill-app.webp" width="1100" height="620" loading="lazy" alt="{e(t("sk.shot"))}"><figcaption data-i18n="sk.shot">{e(t("sk.shot"))}</figcaption></figure>
    <div class="sec-head"><h2 data-i18n="sk.feat.title">{e(t("sk.feat.title"))}</h2></div>
    <ul class="ticks lp-gets">{feats}</ul>
  </div>
</section>
<section class="sec sec-tint" id="how">
  <div class="wrap">
    <div class="sec-head">
      <p class="kicker" data-i18n="sk.how.kicker">{e(t("sk.how.kicker"))}</p>
      <h2 data-i18n="sk.how.title">{e(t("sk.how.title"))}</h2>
    </div>
    <ol class="steps">{steps}</ol>
    <div class="sk-note">
      <h3 data-i18n="sk.warn.title">{e(t("sk.warn.title"))}</h3>
      <p data-i18n="sk.warn.text">{e(t("sk.warn.text"))}</p>
    </div>
  </div>
</section>
<section class="sec" id="licence">
  <div class="wrap narrow">
    <div class="lp-sample">
      <h2 data-i18n="sk.lic.title">{e(t("sk.lic.title"))}</h2>
      <p data-i18n="sk.lic.text">{e(t("sk.lic.text"))}</p>
      <p><a class="btn btn-primary" href="mailto:{EMAIL}?subject=Skill%20licence">{icon("mail")}{tx("sk.lic.cta")}</a></p>
      <p class="sk-req" data-i18n="sk.req">{e(t("sk.req"))}</p>
      <p>{dl}</p>
    </div>
  </div>
</section>
</main>
""" + _tail_i18n('<script src="assets/skill.js" defer></script>\n')

if SC.SKILL_PAGE_ON:
    open(f"{OUT}/skill.html", "w", encoding="utf-8").write(skill_doc())
    print("written skill.html")

# data-cleaning: Service JSON-LD from the visible prices on that page
WA_URL = f"https://wa.me/{WA_NUMBER}"
for _slug, _builder, *extra in (
    ("data-cleaning.html", b2ai.cleaning_jsonld, EMAIL),
):
    _path = os.path.join(OUT, _slug)
    _raw = open(_path, encoding="utf-8").read()
    _ld = _builder(_raw, SITE_URL, extra[0])
    if not _ld.get("offers"):
        raise SystemExit(f"{_slug}: could not read plan prices for JSON-LD")
    open(_path, "w", encoding="utf-8").write(b2ai.inject_jsonld(_raw, _ld))
print("written JSON-LD on data-cleaning.html")

import datetime
_today = datetime.date.today().isoformat()
_sitemap_pages = [
    ("", _today, "weekly", "1.0"),
    ("custom-template.html", _today, "monthly", "0.8"),
    ("landing-page.html", _today, "monthly", "0.9"),
    *([("skill.html", _today, "monthly", "0.9")] if SC.SKILL_PAGE_ON else []),
    ("finnish-vat-calculator.html", _today, "monthly", "0.8"),
    ("dish-cost-menu-pricing.html", _today, "monthly", "0.8"),
    ("shop-inventory.html", _today, "monthly", "0.8"),
    ("data-cleaning.html", _today, "monthly", "0.8"),
    ("about.html", _today, "monthly", "0.7"),
    ("privacy.html", _today, "yearly", "0.4"),
    ("terms.html", _today, "yearly", "0.4"),
]
_sitemap_pages += [(page_of(_p["id"]), _today, "monthly", "0.9") for _p in PRODUCTS]
_sitemap_pages += [("excel-functions.html", _today, "weekly", "0.8")] + [("excel-" + _f["slug"] + ".html", _today, "monthly", "0.8") for _f in FUNCTIONS]
_sitemap_pages += [("articles.html", _today, "weekly", "0.8")] + [("article-" + _a["slug"] + ".html", _a["date"], "monthly", "0.8") for _a in ARTICLES]
open(f"{OUT}/sitemap.xml", "w", encoding="utf-8").write(b2ai.sitemap_xml(SITE_URL, _today, _sitemap_pages))
_clean_html = open(os.path.join(OUT, "data-cleaning.html"), encoding="utf-8").read()
open(f"{OUT}/llms.txt", "w", encoding="utf-8").write(b2ai.llms_text(
    PRODUCTS, T, SITE_URL, EMAIL, WA_NUMBER, PAYHIP_STORE, ETSY_SHOP, SIKKA_SHOP, buy_link,
    cleaning_html=_clean_html))
print("written sitemap.xml and llms.txt")

# ---------- SkillPostApp help widget: knowledge file built from the content above ----------
import assistant_kb
assistant_kb.build(OUT, PRODUCTS, T, FREE, EMAIL, PAYHIP_STORE, ETSY_SHOP, SIKKA_SHOP)

# ---------- cache busting: every local .js/.css gets ?v=<content hash> so browsers never keep stale copies ----------
import re, hashlib, glob
def _v(rel):
    try:
        return hashlib.md5(open(os.path.join(OUT, rel), "rb").read()).hexdigest()[:8]
    except OSError:
        return None
_pat = re.compile(r'((?:src|href)=")((?:assets/)[\w./-]+\.(?:js|css))(")')
for _f in glob.glob(f"{OUT}/*.html"):
    _s = open(_f, encoding="utf-8").read()
    _n = _pat.sub(lambda m: f'{m.group(1)}{m.group(2)}?v={_v(m.group(2))}{m.group(3)}' if _v(m.group(2)) else m.group(0), _s)
    if _n != _s:
        open(_f, "w", encoding="utf-8").write(_n)
# stamp the knowledge-file hash on the widget script so it never keeps a stale assistant-kb.json
_kbv = _v("assets/assistant-kb.json")
if _kbv:
    _kbpat = re.compile(r'(<script src="assets/assistant\.js\?v=[0-9a-f]+")([\s>])')
    for _f in glob.glob(f"{OUT}/*.html"):
        _s = open(_f, encoding="utf-8").read()
        _n = _kbpat.sub(rf'\1 data-kb="{_kbv}"\2', _s)
        if _n != _s:
            open(_f, "w", encoding="utf-8").write(_n)
print("cache-busted asset links")
