# -*- coding: utf-8 -*-
"""Texts of the free-download offer (until 10 Jan 2027) and of the reviews, in Arabic, English and Finnish.
The Arabic date uses isolate marks (U+2066/U+2069) so 10/1/2027 is not flipped inside right-to-left text."""

END_DATE = "2027-01-10"                 # last day of the offer, Finland time
END_UTC = "2027-01-10T22:00:00Z"        # = 23:59:59 on 10 Jan 2027 in Finland (UTC+2 in January)

# Not part of the free offer. Since 12.12.2026 (sadeek) the n8n/Windows packs daily-autopost, masarifi and american-journal
# and the dental clinic file are included: a product is in the offer when its full file is uploaded (products.file_path).
# kirjanpito-n8n stays out (sadeek did not ask for it and it has no file).
EXCLUDE = frozenset({"kirjanpito-n8n"})

def is_on(today_iso):
    """The offer is on up to and including its last day. today_iso is today's date in Finland, like 2026-12-12."""
    return today_iso <= END_DATE

def _d(ar, en, fi): return {"ar": ar, "en": en, "fi": fi}

S = {
 # one line under the button: free to try, no duty to buy, we only ask for an honest review. No price after the offer is mentioned anywhere.
 "offer.note":  _d("مجاني للتجربة حتى \u206610/1/2027\u2069 — بدون أي التزام، كل ما نطلبه رأيك",
                   "Free to try until 10 Jan 2027 — no obligation, we just ask for your honest review",
                   "Ilmainen kokeilu 10.1.2027 asti — ei velvoitetta, pyydämme vain rehellisen mielipiteesi"),
 "offer.tag":   _d("مجاني حتى \u206610/1\u2069", "Free until 10 Jan", "Ilmainen 10.1. asti"),
 "offer.btn":   _d("تحميل مجاني للتجربة", "Free download to try", "Lataa ilmaiseksi kokeiltavaksi"),
 "offer.dlg.title": _d("حمّل القالب مجاناً", "Download the template free", "Lataa pohja ilmaiseksi"),
 "offer.dlg.lead": _d("اكتب بريدك الإلكتروني ليبدأ التحميل. لا التزام بأي شراء، وكل ما نطلبه أن تكتب رأيك الصادق في القالب هنا على الموقع بعد تجربته.",
                      "Enter your email to start the download. There is no obligation to buy; we only ask that you write your honest opinion of the template here on the site after trying it.",
                      "Kirjoita sähköpostisi, niin lataus alkaa. Ostovelvoitetta ei ole; pyydämme vain, että kokeilun jälkeen kirjoitat rehellisen mielipiteesi pohjasta tälle sivustolle."),
 "offer.email": _d("بريدك الإلكتروني", "Your email", "Sähköpostisi"),
 "offer.consent": _d("أوافق أن يراسلني SkillPostApp مرة أو مرتين ليسألني عن رأيي في القالب.",
                     "I agree that SkillPostApp may email me once or twice to ask what I think of the template.",
                     "Hyväksyn, että SkillPostApp voi lähettää minulle sähköpostia kerran tai kahdesti ja kysyä mielipidettäni pohjasta."),
 "offer.privacy": _d("كيف نحفظ بريدك", "How we keep your email", "Miten säilytämme sähköpostisi"),
 "offer.submit": _d("ابدأ التحميل", "Start download", "Aloita lataus"),
 "offer.wait":  _d("لحظة…", "One moment…", "Hetki…"),
 "offer.err.email": _d("اكتب بريداً صحيحاً.", "Please enter a valid email.", "Kirjoita kelvollinen sähköpostiosoite."),
 "offer.err.consent": _d("حدّد خانة الموافقة للمتابعة.", "Tick the box to continue.", "Rastita ruutu jatkaaksesi."),
 "offer.err.closed": _d("انتهى العرض المجاني.", "The free offer has ended.", "Ilmainen tarjous on päättynyt."),
 "offer.err.nofile": _d("هذا القالب غير متاح للتحميل المجاني الآن.", "This template is not available for free download right now.", "Tämä pohja ei ole nyt ladattavissa ilmaiseksi."),
 "offer.err.busy": _d("الطلبات كثيرة الآن. حاول بعد قليل.", "Too many requests right now. Please try again shortly.", "Liikaa pyyntöjä juuri nyt. Yritä hetken kuluttua uudelleen."),
 "offer.err.net": _d("تعذّر الاتصال. حاول مرة أخرى بعد قليل.", "Could not connect. Please try again shortly.", "Yhteys epäonnistui. Yritä hetken kuluttua uudelleen."),
 "offer.ok.title": _d("جاهز! إذا لم يبدأ التحميل اضغط الزر.", "Ready! If the download does not start, press the button.", "Valmis! Jos lataus ei käynnisty, paina painiketta."),
 "offer.ok.btn": _d("حمّل الملف", "Download the file", "Lataa tiedosto"),
 "offer.ok.hint": _d("الرابط يعمل دقيقتين فقط. بعد التجربة اكتب رأيك:", "The link works for two minutes only. After trying it, write your opinion:", "Linkki toimii vain kaksi minuuttia. Kokeilun jälkeen kirjoita mielipiteesi:"),
 "offer.ok.review": _d("اكتب رأيك في القالب", "Write your opinion", "Kirjoita mielipiteesi"),
 "offer.close": _d("إغلاق", "Close", "Sulje"),
 "rev.title":   _d("آراء من جرّبوا القالب", "What people who tried it say", "Mitä pohjan kokeilleet sanovat"),
 "rev.form.title": _d("جرّبت القالب؟ اكتب رأيك", "Tried the template? Write your opinion", "Kokeilitko pohjaa? Kirjoita mielipiteesi"),
 "rev.name":    _d("اسمك (يظهر على الموقع)", "Your name (shown on the site)", "Nimesi (näkyy sivustolla)"),
 "rev.rating":  _d("التقييم", "Rating", "Arvosana"),
 "rev.body":    _d("رأيك في القالب", "Your opinion of the template", "Mielipiteesi pohjasta"),
 "rev.submit":  _d("أرسل رأيي", "Send my opinion", "Lähetä mielipiteeni"),
 "rev.note":    _d("يظهر رأيك على الموقع بعد أن نراجعه.", "Your opinion appears on the site after we review it.", "Mielipiteesi ilmestyy sivustolle tarkistuksemme jälkeen."),
 "rev.thanks":  _d("شكراً لك! سيظهر رأيك بعد أن نراجعه.", "Thank you! Your opinion will appear after we review it.", "Kiitos! Mielipiteesi ilmestyy tarkistuksemme jälkeen."),
 "rev.err.input": _d("اكتب اسمك ورأيك (5 أحرف على الأقل) واختر التقييم.", "Please enter your name, your opinion (at least 5 characters) and a rating.", "Kirjoita nimesi, mielipiteesi (vähintään 5 merkkiä) ja valitse arvosana."),
 "rev.err.net": _d("تعذّر إرسال رأيك. حاول بعد قليل.", "Could not send your opinion. Please try again shortly.", "Mielipiteen lähetys epäonnistui. Yritä hetken kuluttua uudelleen."),
 "rev.stars":   _d("نجوم", "stars", "tähteä"),
 "legal.privacy.s9.t": _d("التحميل المجاني والآراء", "Free downloads and reviews", "Ilmaiset lataukset ja arvostelut"),
 "legal.privacy.s9.d": _d(
    "في فترة العرض المجاني، إذا طلبت تحميل قالب نحفظ بريدك الإلكتروني واللغة والقالب وتاريخ الطلب في قاعدة بيانات Supabase، لنفتح لك رابط التحميل ولنسألك مرة أو مرتين عن رأيك في القالب. لا نبيع البريد ولا نشاركه. إذا كتبت رأيًا نحفظ الاسم الذي كتبته والتقييم والنص، ولا يظهر على الموقع إلا بعد مراجعتنا. لحذف بريدك أو رأيك راسلنا على البريد المذكور أسفل الصفحة.",
    "During the free offer, if you ask to download a template we store your email, language, the template and the date in a Supabase database, so we can open your download link and ask you once or twice what you thought of the template. We do not sell or share the email. If you write a review we store the name you typed, the rating and the text; it appears on the site only after we review it. To have your email or review deleted, write to the address at the bottom of the page.",
    "Ilmaisen tarjouksen aikana, jos lataat pohjan, tallennamme sähköpostisi, kielen, pohjan ja päivämäärän Supabase-tietokantaan, jotta voimme avata latauslinkin ja kysyä kerran tai kahdesti mielipidettäsi pohjasta. Emme myy tai jaa sähköpostia. Jos kirjoitat arvostelun, tallennamme nimen, arvosanan ja tekstin; se näkyy sivustolla vasta tarkistuksemme jälkeen. Jos haluat sähköpostisi tai arvostelusi poistettavaksi, kirjoita sivun alalaidassa olevaan osoitteeseen."),
}
