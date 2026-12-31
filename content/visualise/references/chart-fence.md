# Chart fence

Use a `chart` fence for a bar, line, area, pie or scatter chart. You declare the data and the intent, and the client draws the chart with the active theme, a legend, tooltips and an enlarge button. Do not write HTML, SVG or Chart.js code for these five types.

The body is one JSON object:

```chart
{
  "type": "bar",
  "mode": "stacked",
  "title": "Quarterly revenue",
  "columns": ["quarter", "Product A", "Product B"],
  "rows": [["Q1", 12, 8], ["Q2", 19, 11]],
  "x": "quarter",
  "y": ["Product A", "Product B"]
}
```

| Field | Required | Rule |
|---|---|---|
| `type` | yes | `bar`, `line`, `area`, `pie` or `scatter` |
| `columns` | yes | Non-empty strings, no duplicates |
| `rows` | yes | 1 to 500 rows, each as long as `columns`; cells are strings, finite numbers or `null` |
| `x` | yes | One column. `pie` uses it for slice names. `scatter` requires numbers; other types treat it as categories in row order |
| `y` | yes | A list of 1 to 8 distinct columns, not including `x`, holding numbers or `null`. `pie` takes exactly one |
| `mode` | no | `grouped` (default), `stacked` or `percent`. Used by `bar` and `area` |
| `title` | no | Plain text |

- The JSON is at most 64 KB, with no comments and no trailing commas.
- `pie` has at most 12 slices and no negative values.
- `percent` takes no negative values. Give raw values; the client scales each row to 100.
- `null` is a missing value: a gap in `line`, `area` and `scatter`, no bar or slice elsewhere.
- There are no other options. Colours, sizes and labels are the client's job, and extra fields are ignored.

A declaration that breaks a rule is shown as source code, not as a chart.

## When not to use it

Heatmaps, Sankey diagrams, graphs, maps, 3D charts, two y-axes, mixed series types, and visuals with their own controls stay in a `visualizer` fence (see `charts.md`).
