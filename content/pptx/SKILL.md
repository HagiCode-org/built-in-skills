---
name: pptx
description: >
  Create or edit PowerPoint (.pptx) decks programmatically with python-pptx or pptxgenjs: layouts and masters, text that fits, images, tables, native charts, speaker notes, a consistent theme, and rendering to images for checking.
  Use when the user asks to generate a slide deck, fill a PowerPoint template, add slides or notes to an existing .pptx, convert data into slides, or check a deck for overflow and alignment.
  Triggers include PowerPoint, pptx, slides, deck, presentation, python-pptx, pptxgenjs, speaker notes, 幻灯片, 演示文稿, PPT, 讲稿, 模板套用.
---

# PPTX

Purpose: produce decks whose structure lives in layouts and placeholders, so the result stays editable and consistent. Build with python-pptx when working in Python or editing an existing deck, and with pptxgenjs when working in Node. Render every deck to images before handing it over; PowerPoint's autofit is applied only when someone edits the text, so the file alone does not prove the slides fit.

## When to use

- Generating a deck from data, a report or an outline.
- Filling a corporate template: replacing placeholder text, swapping images, keeping the master.
- Adding speaker notes, slide numbers or a table or chart to an existing deck.
- Checking a deck for overflow, overlaps and unreadable contrast.
- Not for the narrative itself (use `slide-storytelling` to plan the message first) and not for Word or Excel output.

## Core principles

- Use layouts and placeholders, not free text boxes for titles and body. Placeholders carry the theme's fonts and positions and show up in the outline view.
- Titles are claims. Body text is short. Put detail in notes or an appendix.
- One font family for headings and one for body; sizes from a small fixed scale (for example 40, 24, 18, 14 points for a 16:9 deck).
- Keep at least 0.5 inch of margin from the slide edges and consistent positions across similar slides.
- Verify by rendering. Text fit cannot be confirmed from the XML alone.

## Workflow

1. Confirm the target: slide size (16:9 is 13.333 by 7.5 inches in python-pptx terms), template file if any, language, and whether notes are needed.
2. Inspect a template before writing code: list layouts with their placeholders.
3. Write a build script that takes a data structure (title, bullets, image, table, notes) per slide.
4. Save to a new file, render to PDF and PNG, review every slide, fix, rebuild.

### python-pptx

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE

prs = Presentation()                          # or Presentation("template.pptx")
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

# Inspect layouts once: for i, l in enumerate(prs.slide_layouts): print(i, l.name, [p.placeholder_format.idx for p in l.placeholders])
title_only = prs.slide_layouts[5]
title_body = prs.slide_layouts[1]

s = prs.slides.add_slide(title_body)
s.shapes.title.text = "Churn fell 18 percent after the onboarding change"
body = s.placeholders[1].text_frame
body.clear()
for i, text in enumerate(["Trial users reached first value in 2 days, down from 5",
                          "Paid conversion rose from 3.1 to 3.9 percent"]):
    p = body.paragraphs[0] if i == 0 else body.add_paragraph()
    p.text = text
    p.level = 0
    p.font.size = Pt(20)
s.notes_slide.notes_text_frame.text = "Source: onboarding cohort export, Jan to Mar."

s2 = prs.slides.add_slide(title_only)
s2.shapes.title.text = "Search delivered the most sign-ups"
chart_data = CategoryChartData()
chart_data.categories = ["Search", "Social", "Email"]
chart_data.add_series("Sign-ups", (4200, 2900, 1800))
frame = s2.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.7), Inches(1.6),
                            Inches(11.9), Inches(5.2), chart_data)

s3 = prs.slides.add_slide(title_only)
pic = s3.shapes.add_picture("photo.jpg", Inches(0.7), Inches(1.6), width=Inches(6))
prs.save("out/deck.pptx")
```

- Native charts (`add_chart`) stay editable in PowerPoint; images of charts do not. Prefer native charts for data the audience may edit.
- Tables: `shapes.add_table(rows, cols, x, y, cx, cy).table`, then set `cell.text` and `cell.text_frame.paragraphs[0].font.size`.
- Set `text_frame.word_wrap = True` on every text box; without it, long lines run off the slide.
- `MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE` only sets a flag that PowerPoint applies on edit; python-pptx does not shrink text. Size text yourself.
- Remove an unused placeholder rather than leaving "Click to add text" on the slide.

### pptxgenjs

```js
import PptxGenJS from "pptxgenjs";

const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_WIDE";                   // 13.33 x 7.5 in
pptx.defineSlideMaster({ title: "Main", background: { color: "FFFFFF" },
  objects: [{ text: { text: "Q3 review", options: { x: 0.5, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: "666666" } } }] });

const s = pptx.addSlide({ masterName: "Main" });
s.addText("Churn fell 18 percent after the onboarding change",
  { x: 0.6, y: 0.4, w: 12.1, h: 1.0, fontSize: 32, bold: true, color: "1F3A5F" });
s.addText([{ text: "Trial users reached first value in 2 days" }],
  { x: 0.6, y: 1.7, w: 6, h: 3, fontSize: 20, bullet: true });
s.addChart(pptx.ChartType.bar,
  [{ name: "Sign-ups", labels: ["Search", "Social", "Email"], values: [4200, 2900, 1800] }],
  { x: 7.0, y: 1.7, w: 5.8, h: 4.5, barDir: "bar", showValue: true });
s.addNotes("Source: onboarding cohort export, Jan to Mar.");

await pptx.writeFile({ fileName: "out/deck.pptx" });
```

- pptxgenjs writes new decks; it cannot edit an existing one reliably. Use python-pptx for template editing.
- Check the installed pptxgenjs docs for option names on images and charts; they vary by version.

## Text fitting

- Estimate lines: at 20 pt, a 12 inch wide box holds roughly 90 to 100 characters per line in a sans-serif font. Measure with the render, not with this estimate.
- Limit: 6 bullets per slide, 2 lines per bullet, title one or two lines.
- If text overflows, shorten it first, then reduce size within the type scale. Do not go below 14 pt for body text on a projected slide.
- Set anchor to top for body text and bottom or middle only for single-line titles.

## Images and tables

- Insert images at the size you need, or scale them proportionally; crop with `crop_left` and similar properties in python-pptx rather than distorting.
- Image resolution: at least 150 dpi at the displayed size for projected slides.
- Tables: at most 6 rows and 5 columns per slide; header row bold; numbers right-aligned; units in the header.
- Give every image meaningful alt text: `pic._element.nvPicPr.cNvPr.set("descr", "Bar chart of sign-ups by channel")`.

## Verification

```bash
soffice --headless --convert-to pdf --outdir check out/deck.pptx
pdftoppm -r 60 -png check/deck.pdf check/slide
```

- Review each PNG for: text cut off or overlapping, titles wrapping into the body, images distorted, low-contrast text, empty placeholders, inconsistent positions.
- Re-open the saved file and count slides, notes and placeholders to confirm the build did what the script says.
- Check the file with the outline view mentally: each slide's title should read as a complete claim when listed alone.
- State that rendering used LibreOffice, which can differ slightly from PowerPoint in fonts and spacing.

## Checklist

- Layouts and placeholders used; no stray empty placeholders.
- Titles are claims; body text within the bullet and length limits.
- Type scale fixed; theme font applied to every run.
- Native charts for editable data; alt text on images.
- Speaker notes added where the presenter needs sources or detail.
- Slide size set once and matched to the template.
- Rendered and reviewed slide by slide.

## Common pitfalls

- Setting font size per run in a dozen places, so later changes miss some text.
- Copying a template's slides with python-pptx by duplicating XML; this can produce duplicate IDs and a repair prompt. Add new slides from layouts instead.
- Forgetting `word_wrap`, so text extends past the slide edge.
- Fonts that are not installed on the viewer's machine, causing reflow; embed or use common fonts.
- Pasting high-resolution photos without resizing; file size balloons.
- Leaving the default 4:3 size when the template is 16:9, or the reverse.
- Speaker notes that duplicate the slide instead of adding the explanation the slide cannot hold.
