# -*- coding: utf-8 -*-
"""Date rule and texts of the free offer. Run: python tests/test_offer_content.py"""
import sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import offer_content as FO
from zoneinfo import ZoneInfo
from datetime import datetime

errs = []
def eq(a, b, m):
    if a != b: errs.append(f"{m}: got {a!r}, want {b!r}")

eq(FO.is_on("2026-12-12"), True, "today")
eq(FO.is_on("2027-01-10"), True, "last day is still on")
eq(FO.is_on("2027-01-11"), False, "first day after is off")
# the browser/function end time is exactly the end of the last day in Finland
end = datetime.fromisoformat(FO.END_UTC.replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Helsinki"))
eq(end.isoformat(), "2027-01-11T00:00:00+02:00", "END_UTC is the first instant of 11 Jan in Finland (= end of 10 Jan)")
# every text exists in the three site languages and is not empty
for k, v in FO.S.items():
    eq(sorted(v), ["ar", "en", "fi"], k)
    for l, s in v.items():
        if not s.strip(): errs.append(f"{k}.{l} empty")
txt = " ".join(s for v in FO.S.values() for s in v.values())
# sadeek: nobody may feel obliged to buy, so no price after the offer and no "then ..." wording in the offer copy
for k, v in FO.S.items():
    if k.startswith(("offer.", "rev.")):
        for l, s in v.items():
            if re.search(r"€|\$|\d\s?(eur|usd)|بعدها|\bthen\b|sen jälkeen", s, re.I): errs.append(f"{k}.{l} mentions a price or what comes after the offer: {s}")
eq(FO.S["offer.note"]["ar"].replace("\u2066", "").replace("\u2069", ""), "مجاني للتجربة حتى 10/1/2027 — بدون أي التزام، كل ما نطلبه رأيك", "Arabic note")
eq(FO.S["offer.note"]["en"], "Free to try until 10 Jan 2027 — no obligation, we just ask for your honest review", "English note")
if re.search(r"\bAI\b|ذكاء اصطناعي|artificial", txt, re.I): errs.append("mentions AI")
eq(sorted(FO.EXCLUDE), ["american-journal", "daily-autopost", "kirjanpito-n8n", "masarifi"], "excluded packs")
print("OK" if not errs else "\n".join(errs)); sys.exit(1 if errs else 0)
