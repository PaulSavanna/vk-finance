from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from io import BytesIO


def export_to_excel(expenses: list[dict], month: int, year: int, stats: dict) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = f"Расходы {month:02d}.{year}"

    header_font = Font(bold=True, size=12, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_align = Alignment(horizontal="center")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    headers = ["Дата", "Категория", "Сумма", "Описание"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border

    for row, expense in enumerate(expenses, 2):
        ws.cell(row=row, column=1, value=expense["expense_date"]).border = thin_border
        ws.cell(row=row, column=2, value=f"{expense['category_emoji']} {expense['category_name']}").border = thin_border
        ws.cell(row=row, column=3, value=expense["amount"]).border = thin_border
        ws.cell(row=row, column=3).number_format = '#,##0.00'
        ws.cell(row=row, column=4, value=expense["description"]).border = thin_border

    summary_row = len(expenses) + 3
    ws.cell(row=summary_row, column=1, value="ИТОГО:").font = Font(bold=True, size=12)
    ws.cell(row=summary_row, column=3, value=stats["total"]).font = Font(bold=True, size=12)
    ws.cell(row=summary_row, column=3).number_format = '#,##0.00'

    summary_row += 2
    ws.cell(row=summary_row, column=1, value="По категориям:").font = Font(bold=True, size=11)
    for i, cat in enumerate(stats["categories"], 1):
        ws.cell(row=summary_row + i, column=1, value=f"{cat['emoji']} {cat['name']}")
        ws.cell(row=summary_row + i, column=3, value=cat["total"])
        ws.cell(row=summary_row + i, column=3).number_format = '#,##0.00'

    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 25
    ws.column_dimensions["C"].width = 15
    ws.column_dimensions["D"].width = 30

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf
