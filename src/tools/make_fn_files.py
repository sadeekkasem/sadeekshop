# -*- coding: utf-8 -*-
"""Builds the free practice workbooks for the function guides (run once, commit the .xlsx)."""
import os, sys, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "static", "downloads")
G = "107C41"; HEAD = Font(bold=True, color="FFFFFF", size=12); FILL = PatternFill("solid", fgColor=G)
IN = PatternFill("solid", fgColor="FFF7D6"); RES = PatternFill("solid", fgColor="DFF3E7")
thin = Side(style="thin", color="D4D4D4"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
C = Alignment(horizontal="center", vertical="center")

def base(title):
    wb = Workbook(); ws = wb.active; ws.title = title; ws.sheet_view.rightToLeft = True
    for col, w in zip("ABCDEFG", (16, 14, 14, 4, 22, 16, 4)): ws.column_dimensions[col].width = w
    return wb, ws

def table(ws, head, rows):
    for j, h in enumerate(head):
        c = ws.cell(1, j + 1, h); c.font = HEAD; c.fill = FILL; c.alignment = C; c.border = BOX
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = ws.cell(i + 2, j + 1, v); c.alignment = C; c.border = BOX

def footer(ws, row, text, url):
    ws.cell(row, 5, "تبي النسخة الكاملة؟").font = Font(bold=True, color=G)
    c = ws.cell(row + 1, 5, text); c.hyperlink = url; c.font = Font(color="0563C1", underline="single")
    c = ws.cell(row + 3, 5, "شروحات دوال Excel: skillpostapp.com"); c.hyperlink = "https://www.skillpostapp.com/excel-functions.html"
    c.font = Font(color="0563C1", underline="single", size=9)

def vlookup():
    wb, ws = base("VLOOKUP")
    items = [("حليب", 1.20, 24), ("أرز", 3.50, 40), ("زيت", 4.80, 18), ("شاي", 2.90, 30), ("سكر", 1.60, 22), ("قهوة", 6.40, 15), ("طحين", 1.10, 35), ("عسل", 8.90, 9)]
    table(ws, ["الصنف", "السعر €", "المخزون"], items)
    for r in range(2, 10): ws.cell(r, 2).number_format = "0.00"
    ws["A11"] = "الصنف:"; ws["B11"] = "قهوة"; ws["B11"].fill = IN
    ws["A12"] = "السعر €:"; ws["B12"] = "=VLOOKUP(B11,A2:C9,2,FALSE)"; ws["B12"].number_format = "0.00"
    ws["A13"] = "المخزون:"; ws["B13"] = "=VLOOKUP(B11,A2:C9,3,FALSE)"
    ws["A14"] = "بدون خطأ:"; ws["B14"] = '=IFERROR(VLOOKUP(B11,A2:C9,2,FALSE),"غير موجود")'
    for a in ("A11", "A12", "A13", "A14"): ws[a].font = Font(bold=True)
    for a in ("B12", "B13", "B14"): ws[a].fill = RES; ws[a].font = Font(bold=True)
    for a in ("B11", "B12", "B13", "B14"): ws[a].alignment = C; ws[a].border = BOX
    dv = DataValidation(type="list", formula1="=$A$2:$A$9", allow_blank=False); ws.add_data_validation(dv); dv.add("B11")
    ws["E1"] = "جرّب:"; ws["E1"].font = Font(bold=True, size=13, color=G)
    ws["E2"] = "1) اختر صنفًا من القائمة في B11"; ws["E3"] = "2) شوف السعر والمخزون يتغيرون"
    ws["E4"] = "3) اكتب صنفًا غير موجود وشوف #N/A"; ws["E5"] = "    وكيف تعالجه IFERROR في B14"
    footer(ws, 8, "قالب Inventory Pro للمخزون والأسعار", "https://www.skillpostapp.com/product-inventory-pro.html")
    return wb

def sumifs():
    wb, ws = base("SUMIFS")
    rows = [(1, "أكل", 42), (2, "فواتير", 120), (3, "أكل", 35), (5, "مواصلات", 25), (7, "أكل", 58), (9, "ملابس", 60), (11, "أكل", 27), (12, "فواتير", 45)]
    table(ws, ["التاريخ", "الفئة", "المبلغ €"], [(datetime.date(2026, 12, d), c, a) for d, c, a in rows])
    for r in range(2, 10): ws.cell(r, 1).number_format = "d/m"
    ws["E2"] = "الفئة:"; ws["F2"] = "أكل"; ws["F2"].fill = IN
    ws["E3"] = "مجموع الفئة €:"; ws["F3"] = "=SUMIFS(C2:C9,B2:B9,F2)"
    ws["E4"] = "المبالغ الأكبر من 50:"; ws["F4"] = '=SUMIFS(C2:C9,C2:C9,">50")'
    ws["E5"] = "الفئة + من تاريخ 5/12:"; ws["F5"] = '=SUMIFS(C2:C9,B2:B9,F2,A2:A9,">="&DATE(2026,12,5))'
    for a in ("E2", "E3", "E4", "E5"): ws[a].font = Font(bold=True)
    for a in ("F3", "F4", "F5"): ws[a].fill = RES; ws[a].font = Font(bold=True)
    for a in ("F2", "F3", "F4", "F5"): ws[a].alignment = C; ws[a].border = BOX
    dv = DataValidation(type="list", formula1='"أكل,فواتير,مواصلات,ملابس"', allow_blank=False); ws.add_data_validation(dv); dv.add("F2")
    ws["E7"] = "جرّب: غيّر الفئة في F2 من القائمة"; ws["E7"].font = Font(bold=True, color=G)
    footer(ws, 9, "قالب ميزانية الأسرة ومتابعة المصاريف", "https://www.skillpostapp.com/product-family-expense-tracker.html")
    return wb

def xlookup():
    wb, ws = base("XLOOKUP")
    items = [("شامبو", "S101", 4.50), ("صابون", "S102", 1.20), ("معجون", "S103", 2.80), ("فرشاة", "S104", 1.90),
             ("مناديل", "S105", 2.30), ("منظف", "S106", 3.70), ("كريم", "S107", 5.60), ("عطر", "S108", 12.90)]
    table(ws, ["الصنف", "الكود", "السعر €"], items)
    for r in range(2, 10): ws.cell(r, 3).number_format = "0.00"
    ws["E2"] = "الكود:"; ws["F2"] = "S106"; ws["F2"].fill = IN
    ws["E3"] = "الصنف:"; ws["F3"] = '=_xlfn.XLOOKUP(F2,B2:B9,A2:A9,"غير موجود")'
    ws["E4"] = "السعر €:"; ws["F4"] = '=_xlfn.XLOOKUP(F2,B2:B9,C2:C9,"غير موجود")'; ws["F4"].number_format = "0.00"
    for a in ("E2", "E3", "E4"): ws[a].font = Font(bold=True)
    for a in ("F3", "F4"): ws[a].fill = RES; ws[a].font = Font(bold=True)
    for a in ("F2", "F3", "F4"): ws[a].alignment = C; ws[a].border = BOX
    dv = DataValidation(type="list", formula1="=$B$2:$B$9", allow_blank=False, showErrorMessage=False); ws.add_data_validation(dv); dv.add("F2")
    ws["E6"] = "جرّب: اختر كودًا في F2، أو اكتب كودًا غير موجود"; ws["E6"].font = Font(bold=True, color=G)
    ws["E7"] = "يحتاج Excel 2021 أو 365 أو Excel على الويب"; ws["E7"].font = Font(size=9, color="666666")
    footer(ws, 9, "قالب مخزون وأرباح المحل", "https://www.skillpostapp.com/product-shop-stock-profit.html")
    return wb

def countifs():
    wb, ws = base("COUNTIFS")
    ws.column_dimensions["A"].width = 18
    rows = [("مطعم الياسمين", "مدفوعة", 80), ("محل النور", "غير مدفوعة", 150), ("صالون ريم", "مدفوعة", 45), ("مطعم الياسمين", "غير مدفوعة", 60),
            ("مكتب أمل", "غير مدفوعة", 220), ("محل النور", "مدفوعة", 130), ("صالون ريم", "غير مدفوعة", 110), ("مكتب أمل", "مدفوعة", 300)]
    table(ws, ["العميل", "الحالة", "المبلغ €"], rows)
    ws["E2"] = "الحالة:"; ws["F2"] = "غير مدفوعة"; ws["F2"].fill = IN
    ws["E3"] = "عدد الفواتير:"; ws["F3"] = "=COUNTIFS(B2:B9,F2)"
    ws["E4"] = "منها فوق 100 €:"; ws["F4"] = '=COUNTIFS(B2:B9,F2,C2:C9,">100")'
    for a in ("E2", "E3", "E4"): ws[a].font = Font(bold=True)
    for a in ("F3", "F4"): ws[a].fill = RES; ws[a].font = Font(bold=True)
    for a in ("F2", "F3", "F4"): ws[a].alignment = C; ws[a].border = BOX
    dv = DataValidation(type="list", formula1='"مدفوعة,غير مدفوعة"', allow_blank=False); ws.add_data_validation(dv); dv.add("F2")
    ws["E6"] = "جرّب: غيّر الحالة في F2 من القائمة"; ws["E6"].font = Font(bold=True, color=G)
    footer(ws, 8, "قالب الفواتير Invoice Pro", "https://www.skillpostapp.com/product-invoice-pro.html")
    return wb

def filter_file(path):
    """FILTER spills, so it is written with XlsxWriter as a dynamic-array formula (openpyxl cannot mark one)."""
    import xlsxwriter
    wb = xlsxwriter.Workbook(path); ws = wb.add_worksheet("FILTER"); ws.right_to_left()
    for col, w in zip("ABCDEFG", (14, 14, 14, 4, 16, 16, 14)): ws.set_column(f"{col}:{col}", w)
    head = wb.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#" + G, "align": "center", "border": 1, "border_color": "#D4D4D4", "font_size": 12})
    cell = wb.add_format({"align": "center", "border": 1, "border_color": "#D4D4D4"})
    date = wb.add_format({"align": "center", "border": 1, "border_color": "#D4D4D4", "num_format": "d/m"})
    bold = wb.add_format({"bold": True}); title = wb.add_format({"bold": True, "font_color": "#" + G, "font_size": 13})
    inp = wb.add_format({"align": "center", "border": 1, "border_color": "#D4D4D4", "bg_color": "#FFF7D6", "bold": True})
    res = wb.add_format({"align": "center", "bg_color": "#DFF3E7", "bold": True})
    resd = wb.add_format({"align": "center", "bg_color": "#DFF3E7", "bold": True, "num_format": "d/m"})
    link = wb.add_format({"font_color": "#0563C1", "underline": 1}); small = wb.add_format({"font_size": 9, "font_color": "#666666"})
    rows = [(2, "أكل", 18), (4, "بنزين", 40), (6, "أكل", 32), (8, "فواتير", 95), (10, "أكل", 26), (13, "ملابس", 70), (15, "بنزين", 38), (18, "أكل", 44)]
    for j, h in enumerate(["التاريخ", "الفئة", "المبلغ €"]): ws.write(0, j, h, head)
    for i, (d, c, a) in enumerate(rows):
        ws.write_datetime(i + 1, 0, datetime.datetime(2026, 12, d), date); ws.write(i + 1, 1, c, cell); ws.write_number(i + 1, 2, a, cell)
    ws.write("E2", "الفئة:", bold); ws.write("F2", "أكل", inp)
    ws.data_validation("F2", {"validate": "list", "source": ["أكل", "بنزين", "فواتير", "ملابس"]})
    ws.write("E4", "النتيجة تنزل وحدها هنا:", title)
    ws.set_column("E:E", 16, resd); ws.set_column("F:G", 14, res)
    ws.write_dynamic_array_formula("E5", '=FILTER(A2:C9,B2:B9=F2,"لا يوجد")')
    ws.write("E15", "مجموع الفئة €:", bold); ws.write_dynamic_array_formula("F15", "=SUM(FILTER(C2:C9,B2:B9=F2,0))", res)
    ws.write("E16", "عدد الصفوف:", bold); ws.write_formula("F16", "=COUNTIFS(B2:B9,F2)", res)
    ws.write("A12", "جرّب:", title)
    ws.write("A13", "1) غيّر الفئة في F2 من القائمة")
    ws.write("A14", "2) شوف الصفوف تتغيّر تحت E5")
    ws.write("A15", "3) لا تكتب شي تحت E5 وإلا يطلع #SPILL!")
    ws.write("A16", "يحتاج Excel 2021 أو 365 أو Excel على الويب", small)
    ws.write("A18", "تبي النسخة الكاملة؟", wb.add_format({"bold": True, "font_color": "#" + G}))
    ws.write_url("A19", "https://www.skillpostapp.com/product-family-expense-tracker.html", link, "قالب ميزانية الأسرة ومتابعة المصاريف")
    ws.write_url("A21", "https://www.skillpostapp.com/excel-functions.html", wb.add_format({"font_color": "#0563C1", "underline": 1, "font_size": 9}), "شروحات دوال Excel: skillpostapp.com")
    wb.close()

def label(ws, ref, text):
    ws[ref] = text; ws[ref].font = Font(bold=True)

def result(ws, ref, formula, fmt=None):
    ws[ref] = formula; ws[ref].fill = RES; ws[ref].font = Font(bold=True); ws[ref].alignment = C; ws[ref].border = BOX
    if fmt: ws[ref].number_format = fmt

def note(ws, ref, text, size=None, color=None):
    ws[ref] = text; ws[ref].font = Font(bold=size is None, size=size or 11, color=color or G)

def if_file():
    wb, ws = base("IF")
    rows = [("سامي", 5200, 5000), ("ليلى", 3900, 4000), ("خالد", 6100, 5000), ("منى", 4500, 4500),
            ("رامي", 2800, 4000), ("هدى", 5600, 5000), ("يوسف", 4100, 4500), ("نور", 4800, 4000)]
    table(ws, ["البائع", "المبيعات €", "الهدف €"], rows)
    for col, w in zip("DEFGH", (14, 12, 4, 24, 14)): ws.column_dimensions[col].width = w
    for j, h in enumerate(["IF", "IF داخل IF"]):
        c = ws.cell(1, 4 + j, h); c.font = HEAD; c.fill = FILL; c.alignment = C; c.border = BOX
    for r in range(2, 10):
        result(ws, f"D{r}", f'=IF(B{r}>=C{r},"حقق الهدف","لم يحقق")')
        result(ws, f"E{r}", f'=IF(B{r}>=C{r}*1.2,"ممتاز",IF(B{r}>=C{r},"حقق","لم يحقق"))')
    label(ws, "G2", "عدد اللي حققوا الهدف:"); result(ws, "H2", '=COUNTIF(D2:D9,"حقق الهدف")')
    label(ws, "G3", "عدد «ممتاز»:"); result(ws, "H3", '=COUNTIF(E2:E9,"ممتاز")')
    note(ws, "G5", "جرّب: غيّر المبيعات أو الهدف في B وC"); note(ws, "G6", "وشوف النتيجة تتغيّر في D وE", size=10, color="333333")
    ws["G9"] = "تبي النسخة الكاملة؟"; ws["G9"].font = Font(bold=True, color=G)
    c = ws["G10"]; c.value = "لوحة المبيعات والمصروفات والأرباح"; c.hyperlink = "https://www.skillpostapp.com/product-sales-profit-dashboard-ar.html"; c.font = Font(color="0563C1", underline="single")
    c = ws["G12"]; c.value = "شروحات دوال Excel: skillpostapp.com"; c.hyperlink = "https://www.skillpostapp.com/excel-functions.html"; c.font = Font(color="0563C1", underline="single", size=9)
    return wb

def iferror_file():
    wb, ws = base("IFERROR")
    rows = [("حليب", 48, 40), ("أرز", 0, 0), ("زيت", 96, 20), ("شاي", 58, 20), ("سكر", 0, 0), ("قهوة", 128, 20), ("طحين", 22, 20), ("عسل", 89, 10)]
    table(ws, ["الصنف", "المبيعات €", "الكمية"], rows)
    for col, w in zip("DEFGH", (14, 16, 4, 22, 16)): ws.column_dimensions[col].width = w
    for j, h in enumerate(["بدون IFERROR", "مع IFERROR"]):
        c = ws.cell(1, 4 + j, h); c.font = HEAD; c.fill = FILL; c.alignment = C; c.border = BOX
    for r in range(2, 10):
        result(ws, f"D{r}", f"=B{r}/C{r}", "0.00"); result(ws, f"E{r}", f"=IFERROR(B{r}/C{r},0)", "0.00")
    label(ws, "G2", "الصنف:"); ws["H2"] = "قهوة"; ws["H2"].fill = IN; ws["H2"].alignment = C; ws["H2"].border = BOX
    dv = DataValidation(type="list", formula1="=$A$2:$A$9", allow_blank=False, showErrorMessage=False); ws.add_data_validation(dv); dv.add("H2")
    label(ws, "G3", "المبيعات € (بحث):"); result(ws, "H3", '=IFERROR(VLOOKUP(H2,A2:C9,2,FALSE),"غير موجود")')
    label(ws, "G5", "مجموع العمود D:"); result(ws, "H5", "=SUM(D2:D9)")
    label(ws, "G6", "مجموع العمود E:"); result(ws, "H6", "=SUM(E2:E9)", "0.00")
    note(ws, "G8", "لاحظ: خطأ واحد في D يخرّب المجموع"); note(ws, "G9", "اكتب صنف غير موجود في H2 وشوف الرسالة", size=10, color="333333")
    ws["G11"] = "تبي النسخة الكاملة؟"; ws["G11"].font = Font(bold=True, color=G)
    c = ws["G12"]; c.value = "قالب Inventory Pro للمخزون والأسعار"; c.hyperlink = "https://www.skillpostapp.com/product-inventory-pro.html"; c.font = Font(color="0563C1", underline="single")
    c = ws["G14"]; c.value = "شروحات دوال Excel: skillpostapp.com"; c.hyperlink = "https://www.skillpostapp.com/excel-functions.html"; c.font = Font(color="0563C1", underline="single", size=9)
    return wb

def unique_file(path):
    import xlsxwriter
    wb = xlsxwriter.Workbook(path); ws = wb.add_worksheet("UNIQUE"); ws.right_to_left()
    for col, w in zip("ABCDEFGH", (12, 18, 12, 4, 18, 18, 18, 4)): ws.set_column(f"{col}:{col}", w)
    head = wb.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#" + G, "align": "center", "border": 1, "border_color": "#D4D4D4", "font_size": 12})
    cell = wb.add_format({"align": "center", "border": 1, "border_color": "#D4D4D4"})
    date = wb.add_format({"align": "center", "border": 1, "border_color": "#D4D4D4", "num_format": "d/m"})
    res = wb.add_format({"align": "center", "bg_color": "#DFF3E7", "bold": True})
    bold = wb.add_format({"bold": True}); title = wb.add_format({"bold": True, "font_color": "#" + G, "font_size": 12})
    rows = [(1, "محل النور", 120), (2, "مطعم الياسمين", 80), (4, "محل النور", 60), (5, "صالون ريم", 45),
            (7, "مكتب أمل", 200), (8, "مطعم الياسمين", 95), (10, "محل النور", 150), (12, "مخبز السنابل", 70)]
    for j, h in enumerate(["التاريخ", "العميل", "المبلغ €"]): ws.write(0, j, h, head)
    for i, (d, c, a) in enumerate(rows):
        ws.write_datetime(i + 1, 0, datetime.datetime(2026, 12, d), date); ws.write(i + 1, 1, c, cell); ws.write_number(i + 1, 2, a, cell)
    for j, h in enumerate(["UNIQUE", "SORT + UNIQUE", "مرة وحدة بس"]): ws.write(0, 4 + j, h, head)
    ws.set_column("E:G", 18, res)
    ws.write_dynamic_array_formula("E2", "=UNIQUE(B2:B9)")
    ws.write_dynamic_array_formula("F2", "=SORT(UNIQUE(B2:B9))")
    ws.write_dynamic_array_formula("G2", "=UNIQUE(B2:B9,,TRUE)")
    ws.write("E11", "عدد العملاء:", bold); ws.write_dynamic_array_formula("F11", "=COUNTA(UNIQUE(B2:B9))", res)
    ws.write("A12", "جرّب:", title)
    ws.write("A13", "1) غيّر اسم عميل في العمود B")
    ws.write("A14", "2) شوف القوائم تتحدّث وحدها")
    ws.write("A15", "3) لا تكتب شي تحت E2 وF2 وG2 وإلا يطلع #SPILL!")
    ws.write("A16", "يحتاج Excel 2021 أو 365 أو Excel على الويب", wb.add_format({"font_size": 9, "font_color": "#666666"}))
    ws.write("A18", "تبي النسخة الكاملة؟", wb.add_format({"bold": True, "font_color": "#" + G}))
    ws.write_url("A19", "https://www.skillpostapp.com/product-pulse-crm.html", wb.add_format({"font_color": "#0563C1", "underline": 1}), "نظام إدارة العملاء Pulse CRM")
    ws.write_url("A21", "https://www.skillpostapp.com/excel-functions.html", wb.add_format({"font_color": "#0563C1", "underline": 1, "font_size": 9}), "شروحات دوال Excel: skillpostapp.com")
    wb.close()

def dates_file():
    wb, ws = base("DATEDIF و EDATE")
    rows = [("سامي", (2026, 3, 15), 12), ("ليلى", (2026, 6, 1), 6), ("خالد", (2025, 1, 10), 24), ("منى", (2026, 9, 20), 10),
            ("رامي", (2025, 11, 5), 18), ("هدى", (2026, 12, 1), 3), ("يوسف", (2026, 2, 28), 12), ("نور", (2026, 8, 31), 6)]
    table(ws, ["العميل", "أول قسط", "عدد الأشهر"], [(n, datetime.date(*d), m) for n, d, m in rows])
    for r in range(2, 10): ws.cell(r, 2).number_format = "dd/mm/yyyy"
    for col, w in zip("DEFGHI", (16, 12, 12, 4, 18, 14)): ws.column_dimensions[col].width = w
    for j, h in enumerate(["آخر قسط", "مرّ (أشهر)", "باقي (أشهر)"]):
        c = ws.cell(1, 4 + j, h); c.font = HEAD; c.fill = FILL; c.alignment = C; c.border = BOX
    label(ws, "H2", "اليوم:"); ws["I2"] = datetime.date(2027, 1, 1); ws["I2"].number_format = "dd/mm/yyyy"; ws["I2"].fill = IN; ws["I2"].alignment = C; ws["I2"].border = BOX
    for r in range(2, 10):
        result(ws, f"D{r}", f"=EDATE(B{r},C{r})", "dd/mm/yyyy")
        result(ws, f"E{r}", f'=DATEDIF(B{r},$I$2,"m")')
        result(ws, f"F{r}", f'=MAX(0,C{r}-DATEDIF(B{r},$I$2,"m"))')
    note(ws, "H4", "جرّب: غيّر «اليوم» في I2"); note(ws, "H5", "أو اكتب فيها =TODAY()", size=10, color="333333")
    note(ws, "H6", "في الصفحة «اليوم» في F2، هنا في I2", size=9, color="666666")
    ws["H9"] = "تبي النسخة الكاملة؟"; ws["H9"].font = Font(bold=True, color=G)
    c = ws["H10"]; c.value = "نظام الأقساط والمديونيات"; c.hyperlink = "https://www.skillpostapp.com/product-installments-pro-ar.html"; c.font = Font(color="0563C1", underline="single")
    c = ws["H12"]; c.value = "شروحات دوال Excel: skillpostapp.com"; c.hyperlink = "https://www.skillpostapp.com/excel-functions.html"; c.font = Font(color="0563C1", underline="single", size=9)
    return wb

def networkdays_file():
    wb, ws = base("NETWORKDAYS")
    ar = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس"]
    rows = []
    for m, n in enumerate(ar, 1):
        a = datetime.date(2027, m, 1); b = datetime.date(2027, m + 1, 1) - datetime.timedelta(1); rows.append((n, a, b))
    table(ws, ["الشهر", "أول يوم", "آخر يوم"], rows)
    for r in range(2, 10):
        for c in (2, 3): ws.cell(r, c).number_format = "dd/mm/yyyy"
    for col, w in zip("DEFGHI", (14, 14, 12, 4, 22, 14)): ws.column_dimensions[col].width = w
    for j, h in enumerate(["السبت والأحد", "الجمعة والسبت", "الجمعة فقط"]):
        c = ws.cell(1, 4 + j, h); c.font = HEAD; c.fill = FILL; c.alignment = C; c.border = BOX
    for r in range(2, 10):
        result(ws, f"D{r}", f"=NETWORKDAYS(B{r},C{r})")
        result(ws, f"E{r}", f"=NETWORKDAYS.INTL(B{r},C{r},7)")
        result(ws, f"F{r}", f"=NETWORKDAYS.INTL(B{r},C{r},16)")
    label(ws, "H2", "إجازات رسمية:")
    for i, d in enumerate([datetime.date(2027, 1, 1), datetime.date(2027, 1, 6), None]):
        c = ws.cell(3 + i, 8, d); c.number_format = "dd/mm/yyyy"; c.fill = IN; c.alignment = C; c.border = BOX
    label(ws, "H7", "يناير مع الإجازات:"); result(ws, "I7", "=NETWORKDAYS(B2,C2,$H$3:$H$5)")
    note(ws, "H9", "جرّب: غيّر تواريخ الإجازات في H3:H5"); note(ws, "H10", "الأمثلة تواريخ للتجربة، اكتب إجازات بلدك", size=9, color="666666")
    ws["H12"] = "تبي النسخة الكاملة؟"; ws["H12"].font = Font(bold=True, color=G)
    c = ws["H13"]; c.value = "مسير الرواتب Payroll Pro"; c.hyperlink = "https://www.skillpostapp.com/product-payroll-pro.html"; c.font = Font(color="0563C1", underline="single")
    c = ws["H15"]; c.value = "شروحات دوال Excel: skillpostapp.com"; c.hyperlink = "https://www.skillpostapp.com/excel-functions.html"; c.font = Font(color="0563C1", underline="single", size=9)
    return wb

def dropdown_file():
    wb, ws = base("القائمة المنسدلة")
    ws.column_dimensions["A"].width = 18
    rows = [("مطعم الياسمين", 80, "مدفوعة"), ("محل النور", 150, "غير مدفوعة"), ("صالون ريم", 45, "مدفوعة"), ("مكتب أمل", 220, "متأخرة"),
            ("مخبز السنابل", 70, "مدفوعة"), ("محل النور", 130, "غير مدفوعة"), ("صالون ريم", 110, "متأخرة"), ("مكتب أمل", 300, "مدفوعة")]
    table(ws, ["العميل", "المبلغ €", "الحالة"], rows)
    for r in range(2, 10): ws.cell(r, 3).fill = IN
    dv = DataValidation(type="list", formula1='"مدفوعة,غير مدفوعة,متأخرة"', allow_blank=True, showErrorMessage=True,
                        errorTitle="قيمة غير مقبولة", error="اختر من القائمة: مدفوعة أو غير مدفوعة أو متأخرة")
    ws.add_data_validation(dv); dv.add("C2:C30")
    for col, w in zip("EF", (22, 12)): ws.column_dimensions[col].width = w
    label(ws, "E2", "مدفوعة:"); result(ws, "F2", '=COUNTIFS(C2:C30,"مدفوعة")')
    label(ws, "E3", "غير مدفوعة:"); result(ws, "F3", '=COUNTIFS(C2:C30,"غير مدفوعة")')
    label(ws, "E4", "متأخرة:"); result(ws, "F4", '=COUNTIFS(C2:C30,"متأخرة")')
    label(ws, "E5", "مبلغ المتأخرة €:"); result(ws, "F5", '=SUMIFS(B2:B30,C2:C30,"متأخرة")')
    note(ws, "E7", "جرّب: اختر حالة من السهم في العمود C"); note(ws, "E8", "واكتب «مدفوع» بيدك وشوف Excel يرفضها", size=10, color="333333")
    note(ws, "E9", "القائمة جاهزة لين الصف 30 لفواتير جديدة", size=9, color="666666")
    ws["E11"] = "تبي النسخة الكاملة؟"; ws["E11"].font = Font(bold=True, color=G)
    c = ws["E12"]; c.value = "قالب الفواتير Invoice Pro"; c.hyperlink = "https://www.skillpostapp.com/product-invoice-pro.html"; c.font = Font(color="0563C1", underline="single")
    c = ws["E14"]; c.value = "شروحات Excel: skillpostapp.com"; c.hyperlink = "https://www.skillpostapp.com/excel-functions.html"; c.font = Font(color="0563C1", underline="single", size=9)
    return wb

def pivot_file():
    wb, ws = base("البيانات")
    rows = [("يناير", "إيجار", 800), ("يناير", "كهرباء", 150), ("فبراير", "إيجار", 800), ("فبراير", "كهرباء", 170),
            ("مارس", "إيجار", 800), ("مارس", "كهرباء", 140), ("أبريل", "إيجار", 800), ("أبريل", "كهرباء", 160)]
    table(ws, ["الشهر", "الحساب", "المبلغ €"], rows)
    ws.column_dimensions["E"].width = 44
    note(ws, "E1", "جرّب الجدول المحوري:")
    for i, t in enumerate(["1) اضغط على أي خلية في الجدول", "2) إدراج ← PivotTable ← ورقة عمل جديدة ← موافق",
                           "3) اسحب «الحساب» إلى الصفوف، و«المبلغ» إلى القيم", "4) قارن نتيجتك بورقة «الملخّص للمقارنة»",
                           "5) أضف صف جديد، وبعدين زر أيمن ← تحديث"]):
        ws.cell(2 + i, 5, t)
    ws["E9"] = "تبي النسخة الكاملة؟"; ws["E9"].font = Font(bold=True, color=G)
    c = ws["E10"]; c.value = "اليومية الأمريكية وميزان المراجعة"; c.hyperlink = "https://www.skillpostapp.com/product-american-journal.html"; c.font = Font(color="0563C1", underline="single")
    c = ws["E12"]; c.value = "شروحات Excel: skillpostapp.com"; c.hyperlink = "https://www.skillpostapp.com/excel-functions.html"; c.font = Font(color="0563C1", underline="single", size=9)
    s2 = wb.create_sheet("الملخّص للمقارنة"); s2.sheet_view.rightToLeft = True
    for col, w in zip("ABDE", (14, 14, 14, 14)): s2.column_dimensions[col].width = w
    for j, h in enumerate(["الحساب", "المجموع €"]):
        c = s2.cell(1, 1 + j, h); c.font = HEAD; c.fill = FILL; c.alignment = C; c.border = BOX
    for i, a in enumerate(["إيجار", "كهرباء"]):
        s2.cell(2 + i, 1, a).border = BOX; result(s2, f"B{2+i}", f"=SUMIFS('البيانات'!C2:C9,'البيانات'!B2:B9,A{2+i})")
    s2["A4"] = "الإجمالي"; s2["A4"].font = Font(bold=True); result(s2, "B4", "=SUM(B2:B3)")
    for j, h in enumerate(["الشهر", "المجموع €"]):
        c = s2.cell(1, 4 + j, h); c.font = HEAD; c.fill = FILL; c.alignment = C; c.border = BOX
    for i, m in enumerate(["يناير", "فبراير", "مارس", "أبريل"]):
        s2.cell(2 + i, 4, m).border = BOX; result(s2, f"E{2+i}", f"=SUMIFS('البيانات'!C2:C9,'البيانات'!A2:A9,D{2+i})")
    s2["A7"] = "هذه الورقة بصيغ SUMIFS، عشان تتأكد إن جدولك المحوري صح."; s2["A7"].font = Font(size=10, color="666666")
    return wb

os.makedirs(OUT, exist_ok=True)
ONLY = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
def want(name): return ONLY is None or name in ONLY
if want("vlookup"): vlookup().save(os.path.join(OUT, "free-vlookup-example.xlsx"))
if want("sumifs"): sumifs().save(os.path.join(OUT, "free-sumifs-example.xlsx"))
if want("xlookup"): xlookup().save(os.path.join(OUT, "free-xlookup-example.xlsx"))
if want("countifs"): countifs().save(os.path.join(OUT, "free-countifs-example.xlsx"))
if want("filter"): filter_file(os.path.join(OUT, "free-filter-example.xlsx"))
if want("if"): if_file().save(os.path.join(OUT, "free-if-example.xlsx"))
if want("iferror"): iferror_file().save(os.path.join(OUT, "free-iferror-example.xlsx"))
if want("unique"): unique_file(os.path.join(OUT, "free-unique-example.xlsx"))
if want("dates"): dates_file().save(os.path.join(OUT, "free-datedif-edate-example.xlsx"))
if want("networkdays"): networkdays_file().save(os.path.join(OUT, "free-networkdays-example.xlsx"))
if want("dropdown"): dropdown_file().save(os.path.join(OUT, "free-dropdown-list-example.xlsx"))
if want("pivot"): pivot_file().save(os.path.join(OUT, "free-pivot-table-example.xlsx"))
print("ok")
