# تحسينات الجوال وطلبات الشراء — 19.12.2026 (غير منشورة)

لا شيء هنا على الموقع الحي حتى يُدمج الفرع في `main`.

## ما تغيّر
- صفحة كل قالب: داخل مربع العرض المجاني سطر «السعر المعتاد ~~5 €~~ مجاني الآن» (السعر يُقرأ من بيانات القالب نفسه، لا يُكتب يدويًا). للرجوع لإخفاء السعر أثناء العرض: `SHOW_PRICE_IN_OFFER = False` في `src/cro_content.py`.
- سطرا «التحميل المجاني هو القالب كاملًا» و«بعد 10/1/2027 يعود السعر إلى 5 € مع رابط الدفع، والملف المحمَّل يبقى يعمل» (أكّدهما صادق 19.12.2026). النصوص في `src/cro_content.py`.
- روابط SIKKA متوقفة أثناء العرض فقط، وتعود وحدها مع أول بناء بعد 10/1/2027 (`SIKKA_BACK_AFTER_OFFER` في `src/services_content.py`).
- شريط ثابت أسفل شاشة الجوال (صفحة القالب وصفحة الهبوط) بالزر الرئيسي، يختفي عندما يكون الزر الأصلي أو النموذج أو التذييل ظاهرًا. `assets/sticky.js`.
- رابط «التفاصيل والصور» في كل بطاقة، وصورة البطاقة تفتح صفحة القالب بدل أن تكون غير قابلة للضغط أثناء العرض.
- نموذجا الطلب (صفحة الهبوط والقالب الخاص): زرّا «انسخ نص الطلب» و«انسخ البريد» لمن لا يفتح عنده تطبيق بريد على الهاتف. الطلب ما زال بالبريد فقط.

## روابط مباشرة لوصف فيديوهات يوتيوب (✓ = له فيديو على الموقع)
| القالب | الرابط | فيديو |
|---|---|---|
| ما لك وما عليك | https://www.skillpostapp.com/product-ma-laka-wa-ma-alayk.html |
| محاسبة الماركت مع n8n | https://www.skillpostapp.com/product-kirjanpito-n8n.html |
| حاسبة هامش الربح وسعر البيع – قالب اكسل مجاني (بالإنجليزية) | https://www.skillpostapp.com/product-free-profit-margin-mini.html |
| حساب تكلفة الوجبة وتسعير المنيو – قالب اكسل مجاني | https://www.skillpostapp.com/product-free-dish-cost.html | ✓
| اليومية الأمريكية وميزان المراجعة – قالب اكسل مجاني | https://www.skillpostapp.com/product-american-journal.html |
| مصروفي الذكي | https://www.skillpostapp.com/product-masarifi.html |
| النشر التلقائي اليومي | https://www.skillpostapp.com/product-daily-autopost.html |
| محاسبة المحل والماركت مع ضريبة ALV – قالب اكسل مجاني | https://www.skillpostapp.com/product-finnish-bookkeeping-vat.html | ✓
| لوحة المبيعات والمصروفات والأرباح – النسخة العربية | https://www.skillpostapp.com/product-sales-profit-dashboard-ar.html |
| لوحة المبيعات والمصروفات والأرباح – بالإنجليزية والفنلندية | https://www.skillpostapp.com/product-sales-profit-dashboard-en-fi.html |
| لوحة أرباح بائعي Etsy | https://www.skillpostapp.com/product-etsy-seller-dashboard.html |
| نظام إدارة العملاء Pulse CRM – قالب Excel عربي | https://www.skillpostapp.com/product-pulse-crm.html |
| إدارة المخازن Inventory Pro | https://www.skillpostapp.com/product-inventory-pro.html |
| تكاليف الوصفات وتسعير المنيو للمطاعم والمقاهي | https://www.skillpostapp.com/product-restaurant-food-cost.html |
| حاسبة الهامش الربحي والتسعير | https://www.skillpostapp.com/product-profit-margin-pricing.html |
| نظام الرواتب Payroll Pro | https://www.skillpostapp.com/product-payroll-pro.html |
| دفتر الخزينة: الصندوق والبنوك | https://www.skillpostapp.com/product-treasury-cash-bank-book.html |
| منشئ الفواتير Invoice Pro | https://www.skillpostapp.com/product-invoice-pro.html |
| مخزون المحل وربح كل صنف | https://www.skillpostapp.com/product-shop-stock-profit.html |
| تحويلات المخزون بين 3 مستودعات | https://www.skillpostapp.com/product-warehouse-transfers.html |
| دفتر حركات البيع والشراء | https://www.skillpostapp.com/product-movements-ledger.html |
| ميزانية الأسرة ومتابعة المصاريف | https://www.skillpostapp.com/product-family-expense-tracker.html | ✓
| مشوار – مصاريف السيارة | https://www.skillpostapp.com/product-mishwar-car-expenses.html | ✓
| ميعاد – الاشتراكات والفواتير | https://www.skillpostapp.com/product-miaad-subscriptions-bills.html | ✓
| نظام الأقساط والمديونيات | https://www.skillpostapp.com/product-installments-pro-ar.html |
| نظام إدارة العقارات والإيجارات | https://www.skillpostapp.com/product-realestate-pro-ar.html |
| نظام إدارة العقارات والإيجارات (بالإنجليزية) | https://www.skillpostapp.com/product-realestate-pro-en.html |
| حاسبة ALV المجانية | https://www.skillpostapp.com/finnish-vat-calculator.html |
| حاسبة تكلفة الأطباق | https://www.skillpostapp.com/dish-cost-menu-pricing.html |
| مخزون المحل | https://www.skillpostapp.com/shop-inventory.html |
| دالة VLOOKUP | https://www.skillpostapp.com/excel-vlookup.html |
| دالة SUMIFS | https://www.skillpostapp.com/excel-sumifs.html |
| تصميم صفحة هبوط | https://www.skillpostapp.com/landing-page.html |
