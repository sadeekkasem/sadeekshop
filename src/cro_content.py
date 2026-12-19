# -*- coding: utf-8 -*-
"""Mobile and conversion texts (sadeek, 19 Dec 2026): price next to the free/buy button, sticky phone bar,
"details" link on every card, copy buttons on the request forms. Arabic, English and Finnish.

Lines that need sadeek's answer are kept as None: a None line is not printed on the site.
When he answers, put the confirmed text in place of None (all three languages) and build again."""

def _d(ar, en, fi): return {"ar": ar, "en": en, "fi": fi}

# Show the regular price, crossed out, beside the free button while the offer runs.
# (On 12 Dec 2026 the price was hidden during the offer; on 19 Dec sadeek asked for the price to be clear near the button.)
# False = back to the 12 Dec behaviour (price hidden during the offer).
SHOW_PRICE_IN_OFFER = True

# --- waiting for sadeek's answer: not printed while None ---
# What the free download is: the full template, or a limited version?
#   proposal if full:    _d("تحميل النسخة الكاملة من القالب، بكل أوراقه ومعادلاته.", "The full template, with all its sheets and formulas.", "Koko pohja, kaikki välilehdet ja kaavat.")
# Confirmed by sadeek 19.12.2026: the free download is the full template.
OFFER_SCOPE = _d("التحميل المجاني هو القالب كاملًا، بكل أوراقه ومعادلاته.",
                 "The free download is the full template, with all its sheets and formulas.",
                 "Ilmainen lataus on koko pohja, kaikkine välilehtineen ja kaavoineen.")
# What happens after 10 Jan 2027 (does the downloaded file keep working? what is the price then?)
#   proposal:            _d("بعد ‎10/1/2027 يعود السعر إلى 5 € ويبقى الملف الذي حمّلته يعمل عندك.", ...)
# Confirmed by sadeek 19.12.2026: after 10.1.2027 every template is back at 5 € with its payment link.
OFFER_AFTER = _d("بعد \u206610/1/2027\u2069 يعود سعر القالب إلى 5 € مع رابط الدفع، والملف الذي حمّلته يبقى يعمل عندك.",
                 "After 10 Jan 2027 the template is back at €5 with its payment link, and the file you downloaded keeps working.",
                 "10.1.2027 jälkeen pohjan hinta on taas 5 € ja maksulinkki palaa; lataamasi tiedosto toimii edelleen.")

# Landing-page service terms, agreed by sadeek 19.12.2026.
LP_PRICE_FROM = 49      # €, one page in one language
LP_EXTRA_LANG = 15      # € per extra language

S = {
 "lp.terms.title": _d("السعر والمدة", "Price and timing", "Hinta ja aikataulu"),
 "lp.terms.price": _d("السعر يبدأ من 49 € لصفحة واحدة بلغة واحدة، وتُضاف 15 € لكل لغة إضافية.",
                      "From €49 for one page in one language, +€15 for each extra language.",
                      "Alkaen 49 € yhdestä sivusta yhdellä kielellä, +15 € jokaisesta lisäkielestä."),
 "lp.terms.time":  _d("التسليم خلال 3–5 أيام عمل بعد استلام النصوص والصور والاتفاق على التفاصيل.",
                      "Delivery in 3–5 working days after I receive your texts and photos and we agree on the details.",
                      "Toimitus 3–5 arkipäivässä, kun olen saanut tekstit ja kuvat ja olemme sopineet yksityiskohdista."),
 "lp.terms.rev":   _d("جولتا تعديل مشمولتان في السعر، وأي تعديل بعدهما نتفق على سعره.",
                      "Two rounds of changes are included; anything after that we price together first.",
                      "Kaksi muutoskierrosta sisältyy hintaan; niiden jälkeiset muutokset hinnoitellaan erikseen."),
 "deal.was":   _d("السعر المعتاد", "Regular price", "Normaalihinta"),
 "deal.now":   _d("مجاني الآن", "Free now", "Nyt ilmainen"),
 "card.more":  _d("التفاصيل والصور", "Details & screenshots", "Lisätiedot ja kuvat"),
 "sticky.free": _d("تحميل مجاني", "Free download", "Lataa ilmaiseksi"),
 "lp.sticky":  _d("اطلب صفحتك", "Order your page", "Tilaa sivusi"),
 "req.copy.text":  _d("انسخ نص الطلب", "Copy the request", "Kopioi pyyntö"),
 "req.copy.email": _d("انسخ البريد", "Copy the email address", "Kopioi osoite"),
 "req.copy.done":  _d("تم النسخ ✓", "Copied ✓", "Kopioitu ✓"),
 "req.copy.hint":  _d("يمكنك لصق الطلب في أي تطبيق بريد وإرساله إلى العنوان أعلاه.",
                      "You can paste the request into any email app and send it to the address above.",
                      "Voit liittää pyynnön mihin tahansa sähköpostisovellukseen ja lähettää sen yllä olevaan osoitteeseen."),
}
if OFFER_SCOPE: S["deal.scope"] = OFFER_SCOPE
if OFFER_AFTER: S["deal.after"] = OFFER_AFTER
