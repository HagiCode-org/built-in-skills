---
name: pdf
description: >
  Read, extract, split, merge, fill, generate, OCR and check PDF files with pypdf, pdfplumber, reportlab, poppler tools and OCR engines.
  Use when the user has a .pdf and asks to pull out text or tables, merge or split pages, fill a form field, make a PDF report or invoice, scan a picture PDF, read metadata, or check that a PDF renders correctly.
  Also use for phrases like extract text from PDF, fill PDF form, merge PDFs, scanned PDF OCR, 导出 PDF, 提取表格, 合并 PDF, 拆分 PDF, 填写表单.
---

# PDF

Purpose: handle PDF files reliably. A PDF is a page-description format, not a document format, so text order, tables and forms are inferred, not stored. Pick the tool by the task, check the result by rendering, and state what could not be verified.

## When to use

- Extracting text or tables from a digital (text-based) PDF.
- Merging, splitting, rotating, cropping or reordering pages.
- Filling AcroForm fields, or reading which fields exist.
- Generating a new PDF from data or HTML.
- Turning a scanned PDF into searchable text with OCR.
- Reading or setting metadata, or checking basic accessibility tags.

## Core principles

- Identify the kind of PDF first. Run `pdffonts` and `pdftotext` on a page: no fonts and empty text means a scan, and OCR is needed.
- Never overwrite the input. Write to a new file.
- Extracted tables are approximations. Always compare a sample against the rendered page.

## Tool choice

| Task | First choice | Notes |
| --- | --- | --- |
| Quick text dump | `pdftotext -layout in.pdf out.txt` (poppler) | Keeps columns roughly aligned |
| Text with positions, tables | `pdfplumber` | `page.extract_tables()` for ruled tables |
| Merge, split, rotate, fields | `pypdf` | Pure Python |
| Create from scratch | `reportlab` | Full layout control |
| Create from HTML/CSS | WeasyPrint, or headless Chromium print | Good for CJK when a font is installed |
| OCR scans | `ocrmypdf` (uses Tesseract) | Adds a text layer to the same pages |

## Workflow

1. Inspect: page count, fonts, text presence, metadata.

```bash
pdfinfo in.pdf                  # pages, page size, metadata
pdffonts in.pdf | head          # no fonts usually means a scan
pdftotext -f 1 -l 1 -layout in.pdf - | head -40
```

2. Choose the tool from the table above and do the operation on a copy.
3. Verify the output (see the Verification section).

### Extract text and tables (pdfplumber)

```python
import pdfplumber

with pdfplumber.open("in.pdf") as pdf:
    for i, page in enumerate(pdf.pages, start=1):
        text = page.extract_text() or ""
        tables = page.extract_tables()
        for t in tables:
            header, *rows = t
            # rows are lists of strings or None; normalise before use
            rows = [[(c or "").strip() for c in r] for r in rows]
```

- Borderless tables often need `page.extract_tables({"vertical_strategy": "text", "horizontal_strategy": "text"})`.

### Merge, split and rotate (pypdf)

```python
from pypdf import PdfReader, PdfWriter

writer = PdfWriter()
for path in ["a.pdf", "b.pdf"]:
    for page in PdfReader(path).pages:
        writer.add_page(page)
writer.add_metadata({"/Title": "Combined"})
with open("merged.pdf", "wb") as f:
    writer.write(f)

# split: pages 2-4 of one file
reader = PdfReader("in.pdf")
part = PdfWriter()
for page in reader.pages[1:4]:
    part.add_page(page)
with open("part.pdf", "wb") as f:
    part.write(f)
```


### Fill a form (pypdf)

```python
from pypdf import PdfReader, PdfWriter

reader = PdfReader("form.pdf")
fields = reader.get_fields() or {}      # name -> field dict; empty means no AcroForm
print(sorted(fields))                    # always list before filling

writer = PdfWriter(clone_from=reader)
writer.update_page_form_field_values(writer.pages[0], {"full_name": "Ada Lovelace"})
writer.set_need_appearances_writer(True)  # helps viewers redraw values
with open("filled.pdf", "wb") as f:
    writer.write(f)
```

- Checkboxes and radio buttons take the export value (the "on" state), not `True`. Read it from the field's `/AP` states.
- XFA forms are not AcroForms. If `get_fields()` is empty but the file opens in a viewer with fields, say the form may be XFA and stop.

### Generate a PDF (reportlab)

```python
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Spacer
from reportlab.lib.styles import getSampleStyleSheet

styles = getSampleStyleSheet()
doc = SimpleDocTemplate("out.pdf", pagesize=A4, title="Monthly summary",
                        author="Team", leftMargin=50, rightMargin=50)
story = [Paragraph("Monthly summary", styles["Title"]), Spacer(1, 12),
         Table([["Item", "Qty"], ["Widget", "3"]], style=[("GRID", (0, 0), (-1, -1), 0.5, "grey")])]
doc.build(story)
```

- Built-in fonts (Helvetica) have no CJK glyphs. Register a TTF font with `pdfmetrics.registerFont(TTFont(...))` and an installed CJK font file before writing Chinese or Japanese text.

### OCR a scan (ocrmypdf)

```bash
ocrmypdf --language eng+chi_sim --deskew --skip-text in.pdf out_ocr.pdf
```

- `--skip-text` leaves pages that already have text alone. `--force-ocr` replaces existing text, so use it only on purpose.
- OCR output is approximate. Spot-check numbers and names against the image.

## Metadata and accessibility

- Read: `PdfReader(path).metadata` (title, author, creator, producer).
- Set the title with `writer.add_metadata({"/Title": "..."})`; language (`/Lang`) needs the catalog object and is not covered here.
- Tagged PDF (structure tree, reading order, alt text) is not produced by reportlab or pypdf. To get tags, export from the source word processor with its accessibility option, or from LibreOffice with tagged PDF enabled. Report that the output is untagged when it is.

## Verification

```bash
pdftoppm -r 100 -png out.pdf check/page       # render every page
pdftotext -layout out.pdf - | grep -c "expected phrase"
```

- Look at every rendered page for clipped text, overlapping fields, missing glyphs (boxes) and wrong page order.
- For forms, render the filled file: viewers that ignore `NeedAppearances` show empty fields.

## Checklist

- Input kind identified (text, scan, form, encrypted).
- Output written to a new path.
- Page count and order match the request.
- Extracted tables spot-checked against the image.
- Anything unverifiable (tags, XFA, OCR accuracy) stated in the report.

## Common pitfalls

- Treating `extract_text()` output as reading order. Columns, footers and tables interleave.
- Blank output for scanned pages, then reporting "no text" as the answer. Run OCR first.
- Writing reportlab text without a CJK font: the characters silently disappear or show as boxes.
- Filling fields without listing field names first, so a typo creates nothing and no error appears.
- Merging files with different page sizes and not noticing the mismatch until print.
