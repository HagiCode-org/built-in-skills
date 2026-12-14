---
name: charts-dataviz
description: >
  Choose and build honest, readable charts: pick the chart type for the question, set encodings, colors, labels and axes, and produce figures with matplotlib or plotly that work for color-blind and print readers.
  Use when the user asks for a chart, graph, plot, figure, dashboard panel, infographic data graphic, or to fix a misleading or cluttered chart in a PNG, SVG, HTML or notebook.
  Triggers include chart, graph, plot, matplotlib, plotly, bar chart, line chart, scatter, heatmap, small multiples, colorblind palette, axis, legend, 图表, 画图, 可视化, 配色, 柱状图, 折线图.
---

# Charts and Data Visualization

Purpose: make a chart that answers one question quickly and cannot be misread. The chart type, the encoding (position, length, color, area) and the labels matter more than decoration. Build the chart from code so it can be regenerated when data changes.

## When to use

- A user needs a figure for a report, slide, dashboard or article from a dataset.
- An existing chart is cluttered, uses 3D or pie charts for many parts, starts the axis at a misleading value, or is hard to read in grayscale.
- Choosing between chart types for a comparison, trend, distribution, relationship or composition.
- Not for building slide layouts (use `pptx` or `slide-storytelling`) and not for the analysis itself (use `data-analysis-pandas`).

## Core principles

- State the message in the title. "Churn doubled after the price change" beats "Churn by month".
- Pick the encoding by how well people judge it: position on a common scale is best, then length, then angle and area. Avoid pies beyond a few slices and avoid 3D.
- Zero baseline for bar charts, always. Lines may use a non-zero baseline when the question is about change, but label the axis clearly.
- Direct labels beat legends when the number of series is small. Sort categories by value unless a natural order exists.
- Color carries meaning, not decoration. Use one hue for emphasis, grey for context, and a checked palette for categories.
- Every chart needs units, a source line, and the period covered.

## Choosing the chart

| Question | Good choice | Avoid |
| --- | --- | --- |
| Compare values across a few categories | Horizontal bar, sorted | Pie, 3D bars |
| Change over time | Line (few series), area only for a single series with zero baseline | Dual axes with unrelated scales |
| Distribution of one variable | Histogram, box plot, strip plot | Bar of means only |
| Relationship between two variables | Scatter, with a trend line if useful | Line connecting unordered points |
| Part of a whole, few parts | Stacked bar with 2 to 4 parts, or a single bar with labels | Donut with many slices |
| Two variables across a grid | Heatmap with a sequential colormap and labeled values | Rainbow colormaps |
| Many groups over time | Small multiples with shared axes | One plot with 15 lines |

## Workflow

1. Write the question and the message in one sentence each.
2. Choose the chart from the table, then sketch it: which axis holds what, what is highlighted.
3. Prepare the data in a tidy frame: one row per mark, columns for x, y, group.
4. Build the chart in code, set the size for the destination (for example 6.5 by 3.8 inches for a half-page print figure).
5. Export at the target resolution (300 dpi for print, SVG for vector use), and check it at the size it will be used.
6. Review with the checklist below, then fix and regenerate.

### matplotlib

```python
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

df = pd.DataFrame({"channel": ["Search", "Social", "Email", "Referral"],
                   "signups": [4200, 2900, 1800, 600]}).sort_values("signups")

fig, ax = plt.subplots(figsize=(6.5, 3.6), dpi=150)
bars = ax.barh(df["channel"], df["signups"], color="#B0B7C3")
bars[-1].set_color("#1F6FB2")                 # emphasize the leader
ax.set_xlim(0, df["signups"].max() * 1.15)    # zero baseline, room for labels
for y, v in enumerate(df["signups"]):
    ax.text(v + 60, y, f"{v:,}", va="center")
ax.set_xlabel("Sign-ups, Q3 2026")
ax.set_title("Search drove the most sign-ups in Q3", loc="left", fontweight="bold")
fig.text(0.01, 0.01, "Source: internal analytics export", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig("signups.png")
fig.savefig("signups.svg")
```

- Use `ax.plot` for lines with `marker="o"` and label the last point directly instead of a legend.
- Set `plt.rcParams["font.family"]` to a font that has the needed CJK glyphs (for example Noto Sans CJK), and set `axes.unicode_minus` to `False` if minus signs render wrongly.
- Small multiples: `fig, axes = plt.subplots(1, 4, sharey=True)` so the scales match.
- Check the installed matplotlib docs for the exact `bar_label` helper if you prefer it to manual text.

### plotly

```python
import plotly.express as px

fig = px.line(df_long, x="month", y="revenue", color="region",
              title="Monthly revenue by region", labels={"revenue": "Revenue (k USD)"},
              color_discrete_sequence=px.colors.qualitative.Safe)
fig.update_yaxes(rangemode="tozero")
fig.write_html("revenue.html", include_plotlyjs="cdn")
# Static image needs the kaleido package in the installed version:
# fig.write_image("revenue.png", scale=2)
```

- Plotly HTML is interactive; use it for dashboards and hover details. Use matplotlib or a static export for print.
- Check the installed Plotly docs for the image export requirements; they changed across versions.

## Color

- Categorical palette: use a checked palette, such as the Okabe-Ito set (eight colors designed for color-vision deficiency), and no more than about six categories per chart.
- Sequential data: one hue from light to dark. Diverging data: two hues meeting at a neutral midpoint at the meaningful zero.
- Never rely on red and green alone to encode a difference. Add labels, shapes or position.
- Check the figure in grayscale: each series or category must still be distinguishable.
- Contrast: text on the background should reach a contrast ratio of at least 4.5 to 1.

## Labels and axes

- Axis titles with units; tick labels in the same unit as the data.
- Number formats: thousands separators, fixed decimals, percent where the data is a share.
- Do not truncate the y-axis of bar charts. For a line chart, say so when the baseline is not zero.
- Remove gridlines that do not help reading; light grey gridlines are enough when values must be estimated.
- Annotate the event that explains a change, with a short text near the data point.
- Legends: place at the end of lines or next to the bars when possible.

## Verification

- Open the exported PNG or SVG at the size it will be shown, and read it as a stranger would: is the message in the title true for this chart?
- Check that every bar starts at zero and that every number in the labels matches the table.
- Compare the chart total to the source total.
- Look at the grayscale version and a colorblind simulation if the palette is new.
- For SVG and HTML, open the file in a browser; for matplotlib PNG, confirm no text is clipped by the canvas.

## Checklist

- One message, stated in the title.
- Chart type matches the question; no pie with many slices, no 3D.
- Zero baseline for bars; axis ranges justified for lines.
- Units, period and source shown.
- Sorted categories; direct labels where possible.
- Palette checked for color-blind and grayscale reading.
- Figure exported at the target size and resolution.

## Common pitfalls

- Dual y-axes with arbitrary scales that create false crossings.
- Stacked bars where the reader must compare the middle segments, which are hard to judge.
- Averages shown without spread; add a range, interval or distribution when variation matters.
- Smoothing lines that invent values between observations.
- Default rainbow or unsorted categories that bury the point.
- Missing data plotted as zero instead of as a gap.
- Exported images at screen resolution used in print, which look blurred.
