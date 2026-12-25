"""Saves the current stock to an Excel file."""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

import tracker

RED = PatternFill("solid", fgColor="F8CBAD")
BOLD = Font(bold=True)


def fill_sheet(sheet, headers, rows):
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = BOLD
    for row in rows:
        sheet.append(row)
    for column in sheet.columns:
        longest = max(len(str(cell.value)) for cell in column)
        sheet.column_dimensions[column[0].column_letter].width = longest + 3


def save(db, path, days=30):
    book = Workbook()

    stock = book.active
    stock.title = "Stock"
    rows = [
        (*row, "LOW" if row["in_stock"] < row["min_stock"] else "OK")
        for row in tracker.stock_levels(db)
    ]
    fill_sheet(stock, ["SKU", "Product", "In stock", "Pallets", "Minimum", "Status"], rows)
    for line in stock.iter_rows(min_row=2):
        if line[-1].value == "LOW":
            for cell in line:
                cell.fill = RED

    lost = book.create_sheet("Not scanned")
    rows = [tuple(row) for row in tracker.not_scanned(db, days)]
    fill_sheet(lost, ["Pallet", "Product", "Location", "Quantity", "Last scanned"], rows)

    book.save(path)
