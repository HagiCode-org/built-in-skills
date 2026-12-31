# Chart fence

Use a `chart` fence for a bar, horizontal bar, combo, line, area, pie, donut, rose, scatter, bubble, histogram, waterfall, heatmap, calendar heatmap, radar, funnel, box plot, candlestick, parallel coordinates, theme river, gauge, pictorial bar, effect scatter, gantt, treemap, sunburst, tree, sankey, graph, chord or routes chart, or for small multiples (`facet`). You declare the data and the intent, and the client draws the chart with the active theme, a legend, tooltips and an enlarge button. Do not write HTML, SVG or Chart.js code for these types.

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
| `type` | yes | `bar`, `line`, `area`, `pie`, `scatter`, `hbar`, `combo`, `donut`, `rose`, `bubble`, `histogram`, `waterfall`, `heatmap`, `calendar`, `radar`, `funnel`, `boxplot`, `candlestick`, `parallel`, `themeriver`, `gauge`, `pictorial`, `effectscatter`, `gantt`, `facet`, `treemap`, `sunburst`, `tree`, `sankey`, `graph`, `chord` or `routes` |
| `columns` | table types | Non-empty strings, no duplicates |
| `rows` | table types | 1 to 500 rows, each as long as `columns`; cells are strings, finite numbers or `null` |
| `x` | table types | One column. `pie`, `donut`, `rose` and `funnel` use it for slice or stage names. `scatter`, `effectscatter`, `bubble` and `histogram` require numbers; `gantt` uses it for task names; `calendar` requires dates; other types treat it as categories in row order |
| `y` | table types | A list of 1 to 8 distinct columns, not including `x`, holding numbers or `null`. `pie`, `donut`, `rose`, `funnel`, `waterfall` and `calendar` take exactly one; `heatmap` takes up to 24; `candlestick` takes four, `parallel` 2 to 12; `gauge` takes exactly one; `pictorial` up to 4; `histogram` and `gantt` take none |
| `mode` | no | `grouped` (default), `stacked` or `percent`. Used by `bar`, `hbar` and `area`, and by a `facet` of bars or areas |
| `chart`, `facet` | `facet` | The chart of each panel (`bar`, `line`, `area` or `scatter`) and the column that names the panel of a row |
| `lines` | `combo` | `y` columns drawn as lines; the other `y` columns are bars |
| `y2` | `combo` | `y` columns read on a right-hand axis |
| `size` | `bubble` | A column of numbers from 0 (or `null`) that sets the area of each bubble |
| `bins` | no | `histogram` only: 1 to 50 equal-width bins; chosen from the row count when absent |
| `totals` | no | `waterfall` only: `x` names of the rows that show the running total; their `y` is `null` |
| `min`, `max` | no | `gauge` only: the ends of the scale, 0 and 100 when absent |
| `start`, `end` | `gantt` | The columns holding the first and last day of each task |
| `group`, `progress` | no | `gantt` only: the column naming the group, and the column holding the percent done |
| `root` | `treemap`, `sunburst`, `tree` | `{ "name", "value"?, "children"? }`, nested |
| `nodes` | `sankey`, `graph`, `chord`, `routes` | `[{ "name", "group"?, "value"? }]`; `routes`: `[{ "name", "lon", "lat", "value"? }]` |
| `links` | `sankey`, `graph`, `chord`; `routes` optional | `[{ "source", "target", "value"? }]`; `source` and `target` are node names |
| `title` | no | Plain text |

- The JSON is at most 64 KB, with no comments and no trailing commas.
- `pie`, `donut` and `rose` have at most 12 slices and no negative values.
- `hbar` is a bar chart turned on its side, with the first row at the top. It suits long category names.
- `waterfall` reads `y` as the change of each step, starting from 0.
- `histogram` takes raw values in `x`, one per row, and counts them.
- `heatmap` puts `x` along the bottom and one row of cells per `y` column.
- `calendar` needs distinct `YYYY-MM-DD` dates that span at most 366 days.
- `radar` takes 3 to 12 rows, one per axis, with no negative values; all axes share one scale.
- `funnel` keeps the rows in the order given and has the limits of `pie`.
- `combo` needs `lines` or `y2` with at least one column.
- A rose shows each value in both the angle and the radius.
- `percent` takes no negative values. Give raw values; the client scales each row to 100.
- `null` is a missing value: a gap in `line`, `area` and `scatter`, no bar or slice elsewhere.
- `boxplot` takes one sample per row: `x` is the group (at most 50) and each `y` column is a series. The client computes minimum, quartiles, median and maximum. The whiskers end at the minimum and maximum, so no point is drawn as an outlier.
- `candlestick` takes `y` in the order open, high, low, close. A row has all four or all `null`, with low and high enclosing open and close.
- `parallel` draws one line per row. Each `y` column is an axis, and `x` names the group of the line (at most 8 distinct).
- `themeriver` needs at least two rows, each with its own date in `x`, written `YYYY-MM-DD` and in no other form; each `y` column is a stream, with no negative values and `null` read as 0.
- In `boxplot`, `candlestick`, `parallel` and `themeriver`, each `y` column holds at least one number.
- `gauge` draws one dial per row, 1 to 4 rows, named by `x`. Each value is a number from `min` to `max`.
- `pictorial` is a bar chart built from repeated symbols, one shape per `y` column: at most 30 rows, 4 columns and no negative values.
- `effectscatter` is a `scatter` whose points ripple, for a few points that need attention: at most 50 rows. With reduced motion it is a plain scatter.
- `gantt` takes one task per row, at most 20, and no `y`. `start` and `end` are `YYYY-MM-DD`; the end day is part of the task, and a `null` `end` is a milestone on `start`. `group` has at most 8 distinct names and `progress` is 0 to 100 or `null`.
- `routes` and the tree and node-link types below take no `columns`, `rows`, `x` or `y`.

For `treemap`, `sunburst` and `tree`:

```json
{ "type": "treemap", "root": { "name": "all", "children": [{ "name": "a", "value": 3 }, { "name": "b", "value": 1 }] } }
```

- At most 200 nodes and 6 levels, the root included. Names are distinct in the whole tree.
- In `treemap` and `sunburst` every leaf has a `value` from 0, at least one above 0. A parent's `value` is optional and not below the sum of its children. The root is the whole chart and is not drawn.
- In `tree` values are optional.

For `sankey`, `graph` and `chord`:

```json
{ "type": "sankey", "nodes": [{ "name": "a" }, { "name": "b" }], "links": [{ "source": "a", "target": "b", "value": 5 }] }
```

- 2 to 50 nodes (`chord`: 16) and at most 100 links. `sankey` and `chord` need at least one link.
- Node names are distinct. A link joins two different nodes that exist, and no `source`/`target` pair repeats.
- A link `value` is above 0; `graph` may omit it. A node `value` is from 0.
- At most 8 distinct `group` names.
- `sankey` links form no cycle and span at most 8 layers.

For `routes`, points on the globe and the connections between them:

```json
{ "type": "routes", "nodes": [{ "name": "Shanghai", "lon": 121.47, "lat": 31.23 }, { "name": "Tokyo", "lon": 139.69, "lat": 35.69 }], "links": [{ "source": "Shanghai", "target": "Tokyo", "value": 30 }] }
```

- 2 to 30 nodes and at most 50 links. `lon` is -180 to 180 and `lat` -90 to 90, in degrees; give real coordinates, not guesses.
- A link joins two different nodes, is drawn as an arrow from `source` to `target`, and no pair repeats. A link `value` is above 0 and sets the line width.
- It is not a map: points sit on a longitude and latitude grid, with no coast, border or region. A `chart` fence draws no maps.

- There are no other options. Colours and sizes are the client's job, and extra fields are ignored.

## Small multiples

`facet` draws one small chart per value of the `facet` column, all on the same scales.

```json
{ "type": "facet", "chart": "bar", "columns": ["region", "quarter", "sales"], "rows": [["East", "Q1", 12], ["East", "Q2", 15], ["West", "Q1", 9], ["West", "Q2", 18]], "x": "quarter", "y": ["sales"], "facet": "region" }
```

- 2 to 9 panels, in the order the names first appear; every row names one. `facet` is not `x` or a `y` column.
- `x`, `y`, `rows` and `mode` follow the panel chart, with at most 8 `y` columns and 500 rows in all.
- In a `bar`, `line` or `area` panel each `x` appears once, and all panels share the `x` names; a panel without one has a gap. A `scatter` needs numbers in `x`.
- A facet takes `format`, `labels` and `marks`; its marks are drawn in every panel. It takes no `sort`.

## Optional fields

These only decorate a chart. A client that does not know them still draws a correct chart, so they never change the meaning of the data.

| Field | Required | Types that use it | Rule |
|---|---|---|---|
| `format` | optional | `bar`, `line`, `area`, `pie`, `scatter`, `hbar`, `combo`, `donut`, `rose`, `waterfall`, `heatmap`, `radar`, `funnel`, `boxplot`, `candlestick`, `gauge`, `pictorial`, `effectscatter`, `treemap`, `sunburst`, `sankey`, `chord`, `facet` | How the values are written: `{ "prefix"?, "suffix"?, "decimals"?, "thousands"?, "compact"? }` |
| `labels` | optional | `bar`, `line`, `area`, `pie`, `scatter`, `hbar`, `combo`, `donut`, `rose`, `radar`, `pictorial`, `effectscatter`, `facet` | `true` writes the values on the chart |
| `sort` | optional | `bar`, `hbar`, `pie`, `donut`, `rose`, `pictorial` | `asc` or `desc`: orders the rows by the sum of their `y` values |
| `marks` | optional | `bar`, `line`, `area`, `scatter`, `hbar`, `combo`, `bubble`, `waterfall`, `boxplot`, `candlestick`, `effectscatter`, `facet` | 1 to 6 reference lines, bands and annotations |

A type that is not listed ignores the field, like any extra field. On a listed type a value that breaks its rule rejects the declaration.

- `format`: `prefix` and `suffix` are at most 12 characters, without `{`, `}` or `|`. `decimals` is 0 to 6. `thousands` (digit grouping) is on unless `false`. `compact` writes 1200 as 1.2K, with K, M, B and T. It never scales a value: a `suffix` of `%` writes 0.3 as `0.3%`, not 30%, so give the numbers in the unit you name. Axis ticks keep more decimals than asked when rounding would show a wrong tick.
- `format` writes the value axis (`y`; `x` of `hbar`), the values in tooltips and the labels. On a scatter it is for `y` only. A `combo` with `y2` takes `y2Format`, of the same shape, for the right axis; `format` then covers the left side only. In `percent` mode `format` is ignored, as the chart shows shares.
- `labels` that would overlap are left out; the tooltip still has every value. `waterfall`, `heatmap`, `funnel`, `treemap` and `sunburst` write their values without it.
- `sort` is for categories without an order of their own. It is not offered for lines, areas or funnels, whose order is the meaning. Rows with no value go last.
- `marks` is a list. Each mark is one of `{ "value": 80 }` (a line at a value), `{ "from": 60, "to": 80 }` (a band, `from` below `to`) or `{ "x": "Q2" }` (a line across at one `x`), each with an optional `label` of at most 40 characters. `x` is one of the names in the `x` column, or a number on `scatter`, `effectscatter`, `bubble` and a scatter `facet`. Values are read on the value axis (the left one of a `combo`; in `percent` mode, in percent). The axis stretches to show every mark.

```json
{ "type": "line", "columns": ["day", "p95"], "rows": [["Mon", 180], ["Tue", 320]], "x": "day", "y": ["p95"], "marks": [{ "value": 300, "label": "Limit" }, { "x": "Tue", "label": "Release" }], "format": { "suffix": " ms" }, "labels": true }
```

## Controls of the client

These need no field. The reader has them on a drawn chart.

- **Download**: a PNG of the chart as shown, and the data as CSV. The CSV holds the declared cells in the declared order; a text cell that starts with `=`, `+`, `-`, `@`, a tab or a return gets an apostrophe in front, so a spreadsheet does not run it. Trees are written as `name,parent,value`; node-link charts as one row per node and per link.
- **Zoom**: on `bar`, `line`, `area`, `scatter`, `hbar`, `combo`, `bubble`, `histogram`, `waterfall`, `heatmap`, `boxplot`, `candlestick`, `pictorial`, `effectscatter`, `gantt`, `facet` charts, off until the reader turns it on. On the web: drag to select a box, wheel to zoom, a slider to move. On the phone, in the full view: pinch and drag.

A declaration that breaks a rule is shown as source code, not as a chart.

## When not to use it

A `chart` fence does not support maps (coastlines, countries or regions; `routes` draws none of them) or 3D charts. Do not declare them as a `chart`.

Diagrams that need hand-placed positions, data beyond the limits above, and visuals with their own controls stay in a `visualizer` fence (see `charts.md`).
