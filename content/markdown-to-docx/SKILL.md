---
name: markdown-to-docx
description: >
  Convert Markdown into Word (.docx) or PDF with pandoc, using reference documents for styling, and check the result for fidelity gaps.
  Use when the user has a .md file or Markdown notes and asks for a Word version, a PDF version, a styled report, a table of contents, numbered sections, citations, or a branded template applied to converted output.
  Triggers include convert markdown to word, md to docx, pandoc, reference docx, 转 Word, Markdown 转 PDF, 生成 docx, 目录, 参考文献.
---

# Markdown to DOCX

Purpose: turn Markdown source into a Word or PDF file that looks deliberate, using pandoc for the conversion and a reference document for the styling. Markdown is the source of truth; the Word file is an output. Expect some features not to carry over, and check for them instead of discovering them in front of the reader.

## When to use

- A Markdown report, memo, specification or chapter must be delivered as `.docx` or `.pdf`.
- The same Markdown must produce a branded Word file through a shared template.
- Citations, a table of contents or numbered headings are needed.
- Not for editing an existing Word file (use `docx`), and not for a slide deck (use `pptx`).

## Core principles

- Keep the Markdown clean: one H1 per document title, consistent heading levels, no raw HTML if the output is Word.
- Style through the reference document, not through post-processing. Pandoc maps Markdown elements to named Word styles, and the reference file decides how those styles look.
- Check the pandoc version and run `pandoc --version` first; flags and defaults changed across releases.
- Verify by rendering the output, then by opening the `.docx` structure for style names.

## Workflow

1. Confirm the tools: `pandoc --version`. For PDF, a PDF engine is needed (LaTeX such as `xelatex` for CJK, or LibreOffice to convert the docx).
2. Make or obtain a reference document:

```bash
pandoc -o custom-reference.docx --print-default-data-file reference.docx
```

3. Edit the reference document's styles (Heading 1-3, Normal, Body Text, First Paragraph, Compact, Table, Source Code, Caption, Title) with python-docx, keeping the file otherwise intact:

```python
from docx import Document
from docx.shared import Pt, RGBColor

ref = Document("custom-reference.docx")
ref.styles["Heading 1"].font.size = Pt(18)
ref.styles["Heading 1"].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
ref.styles["Normal"].font.name = "Calibri"
ref.styles["Source Code"].font.name = "Consolas"
ref.save("custom-reference.docx")
```

4. Convert:

```bash
pandoc report.md -o report.docx \
  --reference-doc=custom-reference.docx \
  --toc --toc-depth=2 --number-sections \
  --metadata title="Quarterly report" --metadata lang=en-GB
```

5. Verify (see below), fix the Markdown or the reference, and re-run. Keep the command in a script so the conversion is repeatable.

## Features and how they map

| Markdown | Word result | Notes |
| --- | --- | --- |
| `#` to `###` | Heading 1-3 styles | Used by the TOC and navigation pane |
| Pipe tables | Word table, style `Table` | Wide tables overflow; shorten cells or split the table |
| Fenced code | `Source Code` paragraphs | Syntax colors are lost or simplified; use a monospace style |
| `![alt](img.png){width=70%}` | Inline picture | Pandoc attribute syntax sets width; pixels for big images need a dpi check |
| `[^1]` footnotes | Word footnotes | Work in docx output |
| `- [ ]` task lists | Plain checkbox characters | Not interactive Word checkboxes |
| Raw HTML | Dropped or unformatted | Rewrite in Markdown |
| Math `$x$` | OMML equations | Generally fine for simple formulas; check complex ones |
| Citations `[@key]` | Formatted references | Needs `--citeproc --bibliography refs.bib --csl style.csl` |

## Citations and bibliography

```bash
pandoc paper.md -o paper.docx --citeproc \
  --bibliography refs.bib --csl apa.csl \
  --reference-doc=custom-reference.docx
```

- Pandoc 3 and later include citeproc under `--citeproc`; older guides use `pandoc-citeproc`, which is obsolete. Check `pandoc --help`.
- Use a CSL style file from the citation style repository, and keep the license of that file in mind.
- Keep the bibliography in a `refs.bib` next to the Markdown so the source remains self-contained.

## PDF output

Two routes, pick one and state which in the report.

```bash
# Route A: LaTeX engine; set a CJK-capable font for Chinese text
pandoc report.md -o report.pdf --pdf-engine=xelatex \
  -V mainfont="Noto Serif CJK SC" -V geometry:margin=2.5cm

# Route B: convert the verified docx with LibreOffice; keeps the Word styling
soffice --headless --convert-to pdf --outdir out report.docx
```

- Route A is closer to typeset output but uses LaTeX rules for tables and floats.
- Route B reproduces exactly what the `.docx` shows, including its styles, so check it against the Word file.
- Font names must exist on the machine that builds the PDF; otherwise the engine fails or substitutes.

## Verification

```bash
pandoc report.md -t plain | head -60            # confirm the text and order survived
soffice --headless --convert-to pdf --outdir check report.docx
pdftoppm -r 80 -png check/report.pdf check/page
python -c "from docx import Document; d=Document('report.docx'); print(sorted({p.style.name for p in d.paragraphs}))"
```

- Check the style list: headings must appear as `Heading 1`, `Heading 2` and so on, not as `Normal`. If they do not, the TOC and navigation pane will be empty.
- Look at the rendered pages: table widths, code blocks wrapping, image sizes, the TOC page, footers.
- Count the tables, images and footnotes in the source and the output. A mismatch means something was dropped.

## Checklist

- Markdown lints clean: single title, consistent heading levels, relative image paths resolve.
- Reference document defines every style the document uses.
- TOC and section numbering appear in the output, and the TOC is updated in Word (or generated by LibreOffice on open) when needed.
- Images sized explicitly and checked for legibility at print size.
- Wide tables fit within the text width.
- Citations resolve; no `[@key]` text left in the output.
- The conversion command is stored in a script or Makefile.

## Common pitfalls

- Expecting pandoc to honor CSS or HTML styling. It does not apply it to docx.
- Forgetting that `--toc` generates a field that Word may ask to update on open; LibreOffice renders it differently.
- Using the default reference document and then complaining the output looks generic. Customize it once and reuse it.
- Relative image paths that work from the source folder but not from the build folder: run pandoc from the source directory or set `--resource-path`.
- CJK text in PDF Route A without setting a CJK main font: characters are missing or the build fails.
- Tables with long unbreakable strings (URLs, identifiers) that run off the page; allow wrapping by inserting spaces or shortening.
- Treating a converted file as final without a visual pass. Pandoc output is a draft layout.
