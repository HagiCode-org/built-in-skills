---
name: docx
description: >
  Create, edit and verify Word documents (.docx) programmatically with python-docx or the docx JavaScript library.
  Use when the user asks to make a Word file, Word report, memo, letter or template, or to change headings, styles, tables, images, headers, footers, page setup or CJK fonts in a .docx.
  Also use for words like Word document, docx file, Microsoft Word, 文档, 排版, 页眉页脚, 目录, 表格 in a .docx.
---

# DOCX

Purpose: build or modify `.docx` files from code so the result is repeatable, then prove the result by rendering it. Use the library that fits the host project: `python-docx` for Python workflows, the `docx` npm package for Node or browser workflows. Check the installed version's docs before relying on an API; both libraries change across major versions.

## When to use

- Generating reports, letters, contracts drafts or forms from data.
- Editing an existing `.docx` in place: replacing placeholder text, restyling, adding a table.
- Setting page size, margins, orientation, headers and footers, page numbers.
- Not for PDF output (use the `pdf` skill or convert with LibreOffice) and not for Markdown conversion (use `markdown-to-docx`).

## Core principles

- Style, do not format by hand. Put font, size and spacing in named styles (`Heading 1`, `Normal`, `Table Grid`) so the user can change them later in Word.
- A `.docx` is a zip of XML. Use the library API first; drop to XML only for features the API lacks (tracked changes, fields, bookmarks).
- Never mutate a template you were given. Open it, save to a new path.
- Verify by rendering. A file that opens in python-docx is not proof it looks right.

## Workflow

1. Read the requirements: page size (A4 or Letter), margins, fonts, language, whether the file is a template to fill.
2. Inspect any input file: `python -c` with `Document(path)` listing `doc.styles` names and `doc.paragraphs` styles. Do not guess style names; they differ between templates.
3. Build the document from a script under a scratch directory, not inside the deliverable folder.
4. Render to PDF and PNG, look at the pages, fix, repeat.

### python-docx

```python
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)   # A4
sec.left_margin = sec.right_margin = Cm(2.5)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
# East Asian text needs its own font slot, or Word falls back to a default
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

doc.add_heading("Quarterly report", level=1)
doc.add_paragraph("Body text goes here.")
doc.add_paragraph("First point", style="List Bullet")
doc.add_paragraph("Step one", style="List Number")

table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
for cell, text in zip(table.rows[0].cells, ["Item", "Qty", "Price"]):
    cell.text = text
    cell.paragraphs[0].runs[0].bold = True
row = table.add_row().cells
row[0].text, row[1].text, row[2].text = "Widget", "3", "9.00"

doc.add_picture("chart.png", width=Cm(14))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

header = sec.header.paragraphs[0]
header.text = "Internal draft"
doc.save("out/report.docx")
```

- Page number field in a footer needs raw XML: insert `w:fldSimple` with `instr="PAGE"` into the footer paragraph.
- Table column widths: set `cell.width` on every cell of the column, not only the first; set `table.autofit = False` first.
- `doc.add_heading` uses the built-in `Heading N` styles; a template may not define them, so check `doc.styles`.

### docx (JavaScript)

```js
import { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow,
         TableCell, WidthType, ImageRun, Header, AlignmentType } from "docx";
import { writeFileSync, readFileSync } from "node:fs";

const doc = new Document({
  styles: { default: { document: { run: { font: "Calibri", size: 22 } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 },
                          margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    headers: { default: new Header({ children: [new Paragraph("Internal draft")] }) },
    children: [
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Quarterly report")] }),
      new Paragraph({ children: [new TextRun({ text: "Bold lead ", bold: true }), new TextRun("then text.")] }),
      new Table({
        width: { size: 100, type: WidthType.PERCENTAGE },
        rows: [new TableRow({ children: [
          new TableCell({ children: [new Paragraph("Item")] }),
          new TableCell({ children: [new Paragraph("Qty")] }),
        ] })],
      }),
      new Paragraph({ children: [new ImageRun({ type: "png", data: readFileSync("chart.png"),
                                                transformation: { width: 480, height: 270 } })] }),
    ],
  }],
});
Packer.toBuffer(doc).then((buf) => writeFileSync("out/report.docx", buf));
```

- Page sizes in the `docx` package are in twips (1 inch = 1440). A4 is 11906 x 16838.
- Lists need a `numbering` config in the Document options; a bare `bullet` option may not exist in your version.
- `ImageRun` requires `type` in recent versions; pass PNG or JPEG bytes, and convert SVG first.

## Chinese, Japanese and Korean text

- Set `w:eastAsia` on the font (python-docx snippet above; in docx.js use `font: { ascii, eastAsia, hAnsi }` on the run).
- Common Windows CJK fonts: Microsoft YaHei, SimSun, SimHei. Linux renders need an installed CJK font (for example Noto Sans CJK) or the verification render will show boxes.
- Set `w:lang` to `zh-CN` on the default run style for correct line breaking and spell check.

## Editing an existing file

- Replace text per run, not per paragraph, or you lose mixed formatting. Search `paragraph.text`, then rewrite the runs of that paragraph, keeping the first run's formatting.
- Placeholders split across runs are common in Word files. Merge runs with the same formatting before replacing, or write the replacement into the first run and clear the others.
- Tracked changes: python-docx cannot create them. Insert `w:ins` and `w:del` elements with `w:author` and `w:date` by hand, and say so in the report. Do not accept or reject revisions unless asked.
- Comments: recent python-docx versions support them; check the installed version before use.

## Verification

```bash
soffice --headless --convert-to pdf --outdir out out/report.docx
pdftoppm -r 80 -png out/report.pdf out/page
```

- Open each PNG and check: heading levels, table widths, image size, header text, page breaks, CJK glyphs.
- Re-open the saved file with the same library and confirm the text and style names you expect.
- If `soffice` is missing, say so and state that only structural checks ran.

## Checklist

- Named styles used for all body text, headings and tables.
- Page size and margins match the request.
- East Asian font set when the text contains CJK.
- Images sized explicitly and at 150 dpi or more for print.
- Header, footer and page numbers checked on a multi-page render.
- Output saved to a new path; the input template untouched.

## Common pitfalls

- Setting `font.name` only changes ASCII text; CJK characters keep the default font.
- `Document()` with no template uses the default Word styles, which may not match a brand.
- Empty table cells made with `add_table` contain a paragraph; writing `cell.text` replaces it, but adding paragraphs leaves blank lines.
- Images over the text width overflow the margin silently.
- Line spacing in python-docx is in points or multiples; `Pt` and float values mean different things.
- A `.docx` saved by Word and re-saved by a library can lose features the library does not model (content controls, SmartArt).
