---
name: xlsx
description: >
  Create, edit, validate and verify Excel workbooks (.xlsx) with openpyxl, including sheets, styles, number formats, formulas, tables, conditional formatting, charts, data validation and large files.
  Use when the user asks for a spreadsheet, Excel file, workbook, budget sheet, tracker, dashboard tab, or to change cells, formulas, formatting or charts in a .xlsx file.
  Triggers include Excel, xlsx, spreadsheet, workbook, openpyxl, 表格, 工作簿, 公式, 数据透视, 条件格式, 下拉列表, 冻结窗格.
---

# XLSX

Purpose: build or change Excel workbooks in code so the structure, formulas and formatting are explicit and reviewable. openpyxl writes the file; it does not calculate formulas. Anything that depends on a calculated value must be recalculated by a spreadsheet engine before you trust it.

## When to use

- Creating a workbook with data sheets, summary sheets and formulas.
- Editing an existing workbook while keeping its other sheets intact.
- Adding formatting rules, data validation, charts or a table object.
- Not for analysis in pandas alone (use `data-analysis-pandas`), not for spreadsheet formula design only (use `formula-recipes`), and not for `.xls` or `.csv`, which need different handling.

## Core principles

- Values in data sheets, formulas in summary sheets. Keep raw inputs as values; derive everything else with formulas so the workbook stays live.
- openpyxl stores formula text, not results. A file written by openpyxl has no cached values until opened and saved by a calculating application.
- Keep one header row per table, no merged cells inside data ranges, and no blank rows or columns between data blocks.
- Use Excel Tables (ListObjects) for data that grows, and structured references only where the target application supports them.

## Workflow

1. Check the environment: `python -c "import openpyxl; print(openpyxl.__version__)"`. Read the installed version's docs for chart and table APIs.
2. Inspect any existing file without changing it:

```python
from openpyxl import load_workbook
wb = load_workbook("in.xlsx")                    # formulas as text
wbv = load_workbook("in.xlsx", data_only=True)   # cached results; None if never calculated
for ws in wb.worksheets:
    print(ws.title, ws.dimensions, ws.freeze_panes, list(ws.tables))
```

3. Write the build script under a scratch folder; save to a new path.
4. Recalculate with LibreOffice if formulas matter for the reader (see Verification).
5. Re-open, check values, formulas and errors, then render to inspect the layout.

### Build a workbook

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

wb = Workbook()
ws = wb.active
ws.title = "Sales"

headers = ["Region", "Month", "Units", "Price", "Revenue"]
ws.append(headers)
rows = [("North", "2026-01", 120, 9.5), ("South", "2026-01", 80, 9.5), ("North", "2026-02", 140, 10.0)]
for i, (region, month, units, price) in enumerate(rows, start=2):
    ws.append([region, month, units, price, f"=C{i}*D{i}"])   # formula text

for cell in ws[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F3A5F")
    cell.alignment = Alignment(horizontal="center", vertical="center")

for r in range(2, ws.max_row + 1):
    ws[f"D{r}"].number_format = '#,##0.00'
    ws[f"E{r}"].number_format = '#,##0.00'
    ws[f"C{r}"].number_format = '#,##0'

ws.freeze_panes = "A2"
ws.column_dimensions["A"].width = 14

table = Table(displayName="SalesTable", ref=f"A1:E{ws.max_row}")
table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws.add_table(table)

ws.conditional_formatting.add("E2:E100",
    CellIsRule(operator="lessThan", formula=["100"], fill=PatternFill("solid", fgColor="F8D7DA")))

dv = DataValidation(type="list", formula1='"North,South,East,West"', allow_blank=True)
ws.add_data_validation(dv)
dv.add("A2:A500")

wb.save("out/sales.xlsx")
```

- Table names cannot contain spaces. Header cells must be unique strings for a table to open cleanly.

### Charts

```python
from openpyxl.chart import BarChart, Reference

chart = BarChart()
chart.type = "col"
chart.title = "Revenue by month"
chart.y_axis.title = "Revenue"
data = Reference(ws, min_col=5, min_row=1, max_row=ws.max_row)
cats = Reference(ws, min_col=2, min_row=2, max_row=ws.max_row)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, "H2")
```

- Charts reference cell ranges on the same workbook; openpyxl writes the reference, not a rendered image.

### Large files

- Reading a large file: `load_workbook(path, read_only=True, data_only=True)` and iterate `ws.iter_rows(values_only=True)`. Close the workbook afterwards.
- Writing a large file: `Workbook(write_only=True)` and `ws.append()`. In write-only mode, styles, freeze panes and charts need care; check the docs of the installed version.

### Editing an existing workbook

- `load_workbook(path)` drops some features it does not model (certain charts, slicers, pivot caches, images in some versions). Compare sheet and chart counts before and after.
- Keep the original; save to a new name and report what was edited.

## Formulas

- Formulas are English function names with comma separators, starting with `=`.
- Avoid functions that need newer Excel (for example dynamic arrays such as `FILTER`, `UNIQUE`, `XLOOKUP`) unless the reader's Excel is known to support them; openpyxl may need the `_xlfn.` prefix for newer functions, for example `=_xlfn.XLOOKUP(...)`. Check the installed docs and test in the target.
- Keep formulas per row consistent; a mismatched formula in one row is the most common error.

## Verification

Recalculate and read back the results:

```bash
soffice --headless --convert-to xlsx --outdir recalc out/sales.xlsx
```

```python
from openpyxl import load_workbook
wb = load_workbook("recalc/sales.xlsx", data_only=True)
ws = wb["Sales"]
errors = [c.coordinate for row in ws.iter_rows() for c in row
          if isinstance(c.value, str) and c.value.startswith("#")]
print("error cells:", errors)
print("E2 =", ws["E2"].value)   # expected 1140.0
```

- A non-empty `errors` list means a formula failed (`#REF!`, `#DIV/0!`, `#NAME?`). Fix it before delivery.
- Render to PDF to check layout: `soffice --headless --convert-to pdf --outdir check out/sales.xlsx`, then `pdftoppm -r 80 -png`.

## Checklist

- Inputs are values on their own sheet; summaries are formulas.
- Headers bold, frozen, and unique; column widths set.
- Number formats set per column (currency, percent, date) rather than per value where possible.
- Tables have unique names without spaces.
- Recalculated copy checked for error values and spot-checked against a hand calculation.
- Output is a new file; the source workbook is untouched.

## Common pitfalls

- Reading formulas with `data_only=True` after openpyxl wrote them: the result is `None`. Recalculate first.
- Writing dates as strings. Write `datetime.date` values and set `number_format`.
- Merged cells in headers that break sorting, filtering and pandas import.
- Using whole-column references in large SUMIFS formulas, which slows the workbook.
- Expecting openpyxl to evaluate or preserve every Excel feature; pivot tables are not created by openpyxl.
- Hard-coded numbers inside formulas (`=C2*1.13`) instead of a labeled input cell.
