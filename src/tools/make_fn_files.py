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

os.makedirs(OUT, exist_ok=True)
ONLY = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
def want(name): return ONLY is None or name in ONLY
if want("vlookup"): vlookup().save(os.path.join(OUT, "free-vlookup-example.xlsx"))
if want("sumifs"): sumifs().save(os.path.join(OUT, "free-sumifs-example.xlsx"))
if want("xlookup"): xlookup().save(os.path.join(OUT, "free-xlookup-example.xlsx"))
if want("countifs"): countifs().save(os.path.join(OUT, "free-countifs-example.xlsx"))
if want("filter"): filter_file(os.path.join(OUT, "free-filter-example.xlsx"))
print("ok")
