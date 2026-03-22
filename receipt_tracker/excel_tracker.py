"""
Excel Tracker - Manages an Excel workbook to store and organize receipt data.
"""

from pathlib import Path
from datetime import datetime
from typing import Optional
import openpyxl
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

from receipt_extractor import ReceiptData


# Column definitions for the main receipts sheet
RECEIPT_COLUMNS = [
    ("Date", 12),
    ("Vendor", 25),
    ("Category", 15),
    ("Subtotal", 12),
    ("Tax", 10),
    ("Tip", 10),
    ("Discount", 10),
    ("Total", 12),
    ("Payment Method", 16),
    ("Receipt #", 14),
    ("Currency", 10),
    ("Items Count", 12),
    ("Notes", 30),
    ("Image File", 30),
]

# Style constants
HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
ALT_ROW_FILL = PatternFill(start_color="EBF3FA", end_color="EBF3FA", fill_type="solid")
BORDER_SIDE = Side(style="thin", color="BFBFBF")
CELL_BORDER = Border(
    left=BORDER_SIDE, right=BORDER_SIDE,
    top=BORDER_SIDE, bottom=BORDER_SIDE
)
CURRENCY_FORMAT = '#,##0.00'
DATE_FORMAT = 'YYYY-MM-DD'


class ExcelTracker:
    def __init__(self, filepath: str | Path = "receipts_tracker.xlsx"):
        self.filepath = Path(filepath)
        self.wb: Optional[openpyxl.Workbook] = None
        self._load_or_create()

    def _load_or_create(self):
        """Load existing workbook or create a new one."""
        if self.filepath.exists():
            self.wb = openpyxl.load_workbook(self.filepath)
        else:
            self.wb = openpyxl.Workbook()
            self._setup_workbook()

    def _setup_workbook(self):
        """Initialize the workbook with sheets and formatting."""
        # Main receipts sheet
        ws_receipts = self.wb.active
        ws_receipts.title = "Receipts"
        self._setup_receipts_sheet(ws_receipts)

        # Items detail sheet
        ws_items = self.wb.create_sheet("Item Details")
        self._setup_items_sheet(ws_items)

        # Summary sheet
        ws_summary = self.wb.create_sheet("Summary")
        self._setup_summary_sheet(ws_summary)

        self.wb.save(self.filepath)

    def _apply_header_style(self, cell, value: str):
        cell.value = value
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER

    def _setup_receipts_sheet(self, ws):
        ws.row_dimensions[1].height = 30
        for col_idx, (header, width) in enumerate(RECEIPT_COLUMNS, start=1):
            cell = ws.cell(row=1, column=col_idx)
            self._apply_header_style(cell, header)
            ws.column_dimensions[get_column_letter(col_idx)].width = width

        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(RECEIPT_COLUMNS))}1"

    def _setup_items_sheet(self, ws):
        headers = [
            ("Receipt Row", 12), ("Date", 12), ("Vendor", 25),
            ("Item Description", 35), ("Quantity", 10),
            ("Unit Price", 12), ("Item Total", 12),
        ]
        ws.row_dimensions[1].height = 30
        for col_idx, (header, width) in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col_idx)
            self._apply_header_style(cell, header)
            ws.column_dimensions[get_column_letter(col_idx)].width = width

        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}1"

    def _setup_summary_sheet(self, ws):
        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["C"].width = 18

        ws["A1"] = "Receipt Expense Summary"
        ws["A1"].font = Font(bold=True, size=14, color="1F4E79")
        ws["A1"].alignment = Alignment(horizontal="left")

        ws["A3"] = "Last Updated:"
        ws["B3"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        ws["A3"].font = Font(italic=True, color="595959")
        ws["B3"].font = Font(italic=True, color="595959")

        # Section headers
        for cell_ref, label in [("A5", "OVERVIEW"), ("A13", "BY CATEGORY")]:
            ws[cell_ref] = label
            ws[cell_ref].font = Font(bold=True, size=11, color="FFFFFF")
            ws[cell_ref].fill = HEADER_FILL
            ws[cell_ref].alignment = Alignment(horizontal="left")

        overview_labels = [
            ("A6", "Total Receipts"), ("A7", "Total Spent"),
            ("A8", "Total Tax"), ("A9", "Total Tips"),
            ("A10", "Total Discounts"), ("A11", "Average Receipt"),
        ]
        for cell_ref, label in overview_labels:
            ws[cell_ref] = label
            ws[cell_ref].font = Font(bold=True)

    def _next_row(self, ws) -> int:
        """Find the next empty row in a sheet."""
        return ws.max_row + 1 if ws.max_row > 1 or ws.cell(1, 1).value else 2

    def add_receipt(self, receipt: ReceiptData, image_file: str = "") -> int:
        """Add a receipt to the tracker. Returns the row number."""
        ws_receipts = self.wb["Receipts"]
        ws_items = self.wb["Item Details"]

        row = self._next_row(ws_receipts)

        # Write receipt row
        receipt_row_data = [
            receipt.date,
            receipt.vendor_name,
            receipt.category,
            receipt.subtotal,
            receipt.tax,
            receipt.tip,
            receipt.discount,
            receipt.total,
            receipt.payment_method,
            receipt.receipt_number,
            receipt.currency,
            len(receipt.items),
            receipt.notes,
            image_file,
        ]

        for col_idx, value in enumerate(receipt_row_data, start=1):
            cell = ws_receipts.cell(row=row, column=col_idx, value=value)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(vertical="center")

            # Alternate row shading
            if row % 2 == 0:
                cell.fill = ALT_ROW_FILL

            # Format currency columns (Subtotal, Tax, Tip, Discount, Total)
            if col_idx in (4, 5, 6, 7, 8) and value is not None:
                cell.number_format = CURRENCY_FORMAT

        # Write item detail rows
        items_row = self._next_row(ws_items)
        for item in receipt.items:
            item_data = [
                row,
                receipt.date,
                receipt.vendor_name,
                item.description,
                item.quantity,
                item.unit_price,
                item.total,
            ]
            for col_idx, value in enumerate(item_data, start=1):
                cell = ws_items.cell(row=items_row, column=col_idx, value=value)
                cell.border = CELL_BORDER
                cell.alignment = Alignment(vertical="center")
                if items_row % 2 == 0:
                    cell.fill = ALT_ROW_FILL
                if col_idx in (6, 7) and value is not None:
                    cell.number_format = CURRENCY_FORMAT
            items_row += 1

        self._update_summary()
        self.wb.save(self.filepath)
        return row

    def _update_summary(self):
        """Refresh the Summary sheet with current data."""
        ws_receipts = self.wb["Receipts"]
        ws_summary = self.wb["Summary"]

        # Collect data from receipts
        totals_by_category: dict[str, float] = {}
        total_spent = 0.0
        total_tax = 0.0
        total_tips = 0.0
        total_discounts = 0.0
        receipt_count = 0

        for row in ws_receipts.iter_rows(min_row=2, values_only=True):
            if not row[0]:  # Skip empty rows
                continue
            receipt_count += 1
            total = row[7] or 0
            tax = row[4] or 0
            tip = row[5] or 0
            discount = row[6] or 0
            category = row[2] or "Other"

            total_spent += total
            total_tax += tax
            total_tips += tip
            total_discounts += discount
            totals_by_category[category] = totals_by_category.get(category, 0) + total

        avg_receipt = total_spent / receipt_count if receipt_count else 0

        # Update timestamp
        ws_summary["B3"] = datetime.now().strftime("%Y-%m-%d %H:%M")

        # Overview values
        overview_values = [
            ("B6", receipt_count),
            ("B7", total_spent),
            ("B8", total_tax),
            ("B9", total_tips),
            ("B10", total_discounts),
            ("B11", avg_receipt),
        ]
        for cell_ref, value in overview_values:
            ws_summary[cell_ref] = value
            if cell_ref != "B6":
                ws_summary[cell_ref].number_format = CURRENCY_FORMAT
                ws_summary[cell_ref].font = Font(bold=True)

        # Clear old category data (rows 14+)
        for row in ws_summary.iter_rows(min_row=14, max_row=ws_summary.max_row):
            for cell in row:
                cell.value = None

        # Category headers
        for cell_ref, label in [("A13", "BY CATEGORY"), ("B13", "Amount"), ("C13", "% of Total")]:
            ws_summary[cell_ref] = label
            ws_summary[cell_ref].font = Font(bold=True, color="FFFFFF")
            ws_summary[cell_ref].fill = HEADER_FILL

        # Category rows
        for i, (category, amount) in enumerate(
            sorted(totals_by_category.items(), key=lambda x: x[1], reverse=True),
            start=14
        ):
            pct = (amount / total_spent * 100) if total_spent else 0
            ws_summary.cell(row=i, column=1, value=category)
            ws_summary.cell(row=i, column=2, value=amount).number_format = CURRENCY_FORMAT
            ws_summary.cell(row=i, column=3, value=round(pct, 1))

            if i % 2 == 0:
                for col in range(1, 4):
                    ws_summary.cell(row=i, column=col).fill = ALT_ROW_FILL

    def get_summary(self) -> dict:
        """Return a summary dict of the tracker data."""
        ws = self.wb["Receipts"]
        receipt_count = 0
        total_spent = 0.0
        categories: dict[str, float] = {}

        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            receipt_count += 1
            total = row[7] or 0
            category = row[2] or "Other"
            total_spent += total
            categories[category] = categories.get(category, 0) + total

        return {
            "receipt_count": receipt_count,
            "total_spent": total_spent,
            "categories": categories,
            "filepath": str(self.filepath),
        }
