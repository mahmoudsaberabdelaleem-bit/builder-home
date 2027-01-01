# -*- coding: utf-8 -*-
"""Build «شيت تحليل سعر البند» for the site (brand workbook, working formulas)."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

NAVY = "0C1526"
BLUE = "9DC0FF"
INPUT = "FFF7DC"
CALC = "EEF2F8"
GREY = "5A6472"

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "تحليل سعر البند"
ws.sheet_view.rightToLeft = True

thin = Side(style="thin", color="C9D2E0")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

# title block
ws.merge_cells("A1:M1")
c = ws["A1"]
c.value = "شيت تحليل سعر البند — المكتب الفني بالعربي"
c.font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
c.fill = PatternFill("solid", fgColor=NAVY)
c.alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 30

ws.merge_cells("A2:M2")
c = ws["A2"]
c.value = ("املا الأعمدة الصفراء بس (البند، الوحدة، الكمية، سعر المواد، المصنعية، المعدات، نسبة الهالك، الهامش). "
           "الأعمدة الرمادية بتحسب لوحدها.")
c.font = Font(name="Calibri", size=10, color="FFFFFF")
c.fill = PatternFill("solid", fgColor="1B2740")
c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[2].height = 30

headers = [
    ("البند", 26), ("الوحدة", 10), ("الكمية", 10),
    ("سعر المواد / وحدة", 14), ("سعر المصنعية / وحدة", 14), ("سعر المعدات / وحدة", 14),
    ("نسبة الهالك %", 11), ("تكلفة الوحدة بعد الهالك", 15), ("إجمالي تكلفة البند", 15),
    ("هامش الربح المستهدف %", 13), ("السعر المقترح / وحدة", 15),
    ("إجمالي السعر المقترح", 16), ("الربح", 13),
]
HR = 4
for i, (name, width) in enumerate(headers, start=1):
    cell = ws.cell(row=HR, column=i, value=name)
    cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=NAVY)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = box
    ws.column_dimensions[get_column_letter(i)].width = width
ws.row_dimensions[HR].height = 34

first, last = HR + 1, HR + 20
for r in range(first, last + 1):
    ws.cell(row=r, column=8, value=f"=IF(SUM(D{r}:F{r})=0,\"\",SUM(D{r}:F{r})*(1+IF(G{r}=\"\",0,G{r})))")
    ws.cell(row=r, column=9, value=f"=IF(H{r}=\"\",\"\",H{r}*C{r})")
    ws.cell(row=r, column=11, value=f"=IF(OR(H{r}=\"\",J{r}=\"\"),\"\",IF(J{r}>=1,\"\",H{r}/(1-J{r})))")
    ws.cell(row=r, column=12, value=f"=IF(K{r}=\"\",\"\",K{r}*C{r})")
    ws.cell(row=r, column=13, value=f"=IF(L{r}=\"\",\"\",L{r}-I{r})")
    for col in range(1, 14):
        cell = ws.cell(row=r, column=col)
        cell.border = box
        cell.font = Font(name="Calibri", size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        if col in (4, 5, 6, 9, 11, 12, 13):
            cell.number_format = "#,##0.00"
        if col == 7:
            cell.number_format = "0.0%"
        if col == 10:
            cell.number_format = "0.0%"
        if col in (1, 2):
            cell.alignment = Alignment(horizontal="right", vertical="center")
        cell.fill = PatternFill("solid", fgColor=INPUT if col in (1, 2, 3, 4, 5, 6, 7, 10) else CALC)

# two labelled example rows
examples = [
    ("مثال: خرسانة مسلحة للقواعد (استبدله)", "م3", 40, 2100, 320, 90, 0.05, 0.12),
    ("مثال: مبانٍ بالطوب الأحمر (استبدله)", "م2", 120, 190, 85, 12, 0.03, 0.10),
]
for i, ex in enumerate(examples):
    r = first + i
    ws.cell(row=r, column=1, value=ex[0])
    ws.cell(row=r, column=2, value=ex[1])
    ws.cell(row=r, column=3, value=ex[2])
    ws.cell(row=r, column=4, value=ex[3])
    ws.cell(row=r, column=5, value=ex[4])
    ws.cell(row=r, column=6, value=ex[5])
    ws.cell(row=r, column=7, value=ex[6])
    ws.cell(row=r, column=10, value=ex[7])
    ws.cell(row=r, column=1).font = Font(name="Calibri", size=10, italic=True)

# totals
TR = last + 1
ws.cell(row=TR, column=1, value="الإجمالي")
ws.merge_cells(start_row=TR, start_column=1, end_row=TR, end_column=8)
for col, letter in ((9, "I"), (12, "L"), (13, "M")):
    ws.cell(row=TR, column=col, value=f"=SUM({letter}{first}:{letter}{last})")
for col in range(1, 14):
    cell = ws.cell(row=TR, column=col)
    cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=NAVY)
    cell.border = box
    cell.alignment = Alignment(horizontal="center", vertical="center")
    if col in (9, 12, 13):
        cell.number_format = "#,##0.00"
ws.row_dimensions[TR].height = 24

# margin check row
MR = TR + 2
ws.cell(row=MR, column=1, value="هامش الربح الفعلي على الإجمالي")
ws.merge_cells(start_row=MR, start_column=1, end_row=MR, end_column=8)
ws.cell(row=MR, column=9, value=f"=IF(L{TR}=0,\"\",M{TR}/L{TR})")
ws.cell(row=MR, column=9).number_format = "0.0%"
ws.cell(row=MR, column=9).font = Font(name="Calibri", size=11, bold=True)
ws.cell(row=MR, column=9).fill = PatternFill("solid", fgColor=CALC)
ws.cell(row=MR, column=9).border = box
ws.cell(row=MR, column=1).font = Font(name="Calibri", size=10, bold=True)

NOTE = MR + 2
ws.merge_cells(start_row=NOTE, start_column=1, end_row=NOTE, end_column=13)
c = ws.cell(row=NOTE, column=1)
c.value = ("الشيت أداة تحليل وتقدير مبدئي. أسعار المواد والمصنعية لازم تتأكد من مورد أو عرض سعر فعلي قبل التقديم؛ "
           "الأرقام اللي فيه مسؤوليتك. السعر المقترح = التكلفة ÷ (1 − الهامش)، مش تكلفة + هامش.")
c.font = Font(name="Calibri", size=9, color=GREY)
c.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
ws.row_dimensions[NOTE].height = 30

FOOT = NOTE + 2
ws.merge_cells(start_row=FOOT, start_column=1, end_row=FOOT, end_column=13)
c = ws.cell(row=FOOT, column=1)
c.value = "المكتب الفني بالعربي — mahmoudsaberabdelaleem-bit.github.io/builder-home"
c.font = Font(name="Calibri", size=9, bold=True, color=BLUE)
c.alignment = Alignment(horizontal="center", vertical="center")

ws.freeze_panes = f"A{HR+1}"
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
ws.page_setup.orientation = "landscape"
ws.page_setup.paperSize = ws.PAPERSIZE_A4
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.print_title_rows = f"{HR}:{HR}"

# ---- second sheet: how to use
g = wb.create_sheet("طريقة الاستخدام")
g.sheet_view.rightToLeft = True
g.column_dimensions["A"].width = 6
g.column_dimensions["B"].width = 96
g.merge_cells("A1:B1")
c = g["A1"]
c.value = "طريقة استخدام شيت تحليل سعر البند"
c.font = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
c.fill = PatternFill("solid", fgColor=NAVY)
c.alignment = Alignment(horizontal="center", vertical="center")
g.row_dimensions[1].height = 28

steps = [
    "اكتب اسم البند والوحدة (م3، م2، طن، عدد) والكمية المطلوبة.",
    "حط سعر المواد للوحدة الواحدة من عرض مورد أو فاتورة، مش من الذاكرة.",
    "حط سعر المصنعية للوحدة (يومية العمالة ÷ إنتاجية اليوم للوحدة).",
    "حط سعر المعدات للوحدة (إيجار المعدة ÷ إنتاجيتها في اليوم).",
    "اكتب نسبة الهالك المتوقعة (5% في الخرسانة، 3-5% في المباني، أعلى في التشطيبات).",
    "اكتب هامش الربح المستهدف. الشيت بيحسب السعر المقترح على أساس التكلفة ÷ (1 − الهامش).",
    "اتأكد إن الهامش الفعلي على الإجمالي قريب من الهامش اللي اخترته. لو بعيد، فيه بند شاذ.",
    "قارن السعر المقترح بسعر السوق أو بأسعار المناقصة قبل ما تسلّم أي عرض.",
    "",
    "ملاحظة مهمة: الهالك في الشيت بيتحسب على (مواد + مصنعية + معدات). لو الهالك عندك مواد بس،",
    "احسبه في عمود المواد واترك نسبة الهالك صفر.",
    "",
    "الملف ده أداة تقدير مبدئي. مش بديل عن عرض سعر مورد أو تحليل مناقصة كامل.",
]
for i, s in enumerate(steps, start=2):
    cell = g.cell(row=i, column=2, value=s)
    cell.font = Font(name="Calibri", size=11)
    cell.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)

out = "/downloads/item-price-analysis.xlsx"
wb.save(out)
print("saved", out)
