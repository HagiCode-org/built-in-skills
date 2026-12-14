---
name: data-analysis-pandas
description: >
  Analyze tabular data with pandas: load and inspect a dataset, aggregate with groupby, pivot and merge safely, work with time series, vectorize slow loops, keep runs reproducible, and report findings with their uncertainty.
  Use when the user asks to analyze a dataset, compute summary statistics, compare groups, join two tables, build a trend or monthly metric, or explain what the numbers show from a CSV, Parquet or database extract.
  Triggers include pandas, data analysis, groupby, pivot table, merge join, time series, resample, cohort, A/B comparison, 数据分析, 透视表, 分组统计, 时间序列, 合并表.
---

# Data Analysis with pandas

Purpose: answer a question from data with code that another person can rerun, with the join and grouping logic checked, and with the uncertainty stated next to every headline number. Speed of the script matters less than whether the answer is right.

## When to use

- Exploring a table to find what it contains and where it is unreliable.
- Computing group summaries, rates, rankings, trends or comparisons.
- Joining tables and checking that the join did what was intended.
- Writing a short findings note backed by a script and a table.
- Not for cleaning raw files (use `csv-data-cleaning` first) and not for choosing a chart type (use `charts-dataviz`).

## Core principles

- Ask the question in one sentence before coding. Write down the unit of analysis (one row is one order, one customer, one day).
- Check every join and aggregation for row counts before and after. Most silent errors are fan-out joins or dropped groups.
- Report the sample size with every rate or mean. A 40 percent rate from 5 rows is not a finding.
- Separate what the data shows from why it happens. Correlation and group differences are not causes unless the design supports it.
- Make the run reproducible: fixed inputs, pinned random seeds, no manual edits in a spreadsheet.

## Workflow

1. Set up a script, not a notebook cell sequence, and print the pandas version.

```python
import numpy as np
import pandas as pd

print(pd.__version__)
pd.set_option("display.max_columns", 30)
rng = np.random.default_rng(20260101)     # seed for any sampling or bootstrap
```

2. Load with explicit dtypes and parse dates explicitly.

```python
orders = pd.read_csv("orders.csv", dtype={"order_id": "string", "customer_id": "string"},
                     parse_dates=["created_at"], na_values=["", "NA"])
customers = pd.read_parquet("customers.parquet")
```

- Parquet and database extracts keep types; CSV does not. Check `orders.dtypes` after loading.

3. Inspect before analysing.

```python
orders.info(memory_usage="deep")
print(orders.describe(include="all").T.head(20))
print(orders.isna().mean().sort_values(ascending=False).head(10))   # share missing per column
print("duplicate keys:", orders["order_id"].duplicated().sum())
print(orders["created_at"].agg(["min", "max"]))
```

4. Define the metric in code, with its denominator stated.

```python
paid = orders["status"].eq("paid")
summary = (orders.assign(paid=paid)
           .groupby(["region"], observed=True)
           .agg(orders=("order_id", "size"),
                paid_orders=("paid", "sum"),
                revenue=("amount", "sum")))
summary["paid_rate"] = summary["paid_orders"] / summary["orders"]
```

- Use named aggregation (`agg(name=(column, func))`) so output columns are self-describing.
- `observed=True` matters for categorical columns: without it, empty category combinations produce rows of zeros or NaN in some versions. Check the installed pandas docs.
- `dropna=False` in `groupby` keeps NaN groups; decide whether missing group labels are a category to report.

5. Joins: state the expected cardinality and let pandas enforce it.

```python
joined = orders.merge(customers, on="customer_id", how="left",
                      validate="many_to_one", indicator=True)
print(joined["_merge"].value_counts())
assert len(joined) == len(orders), "join fanned out"
```

- `validate="many_to_one"` raises if the right side has duplicate keys. This catches the most common error.
- After a left join, count unmatched rows (`_merge == "left_only"`) and report them.

6. Pivots: `pivot_table` aggregates duplicates; `pivot` raises on them. Choose on purpose.

```python
pt = pd.pivot_table(joined, index="region", columns="channel", values="amount",
                    aggfunc="sum", fill_value=0, margins=True)
```

- `margins=True` adds totals; check that the total equals a direct sum of the raw column.
- Pivot values with `fill_value=0` hide missing combinations. Report counts too when the table is sparse.

7. Time series.

```python
daily = (orders.set_index("created_at")
         .sort_index()
         .resample("D")["amount"].agg(["sum", "count"]))
weekly_mean = daily["sum"].rolling(7, min_periods=7).mean()
monthly = orders.set_index("created_at")["amount"].resample("MS").sum()
```

- Resample only after sorting the index. Decide on the time zone before grouping by day; convert with `tz_localize` and `tz_convert` explicitly.
- Count-based denominators per period matter: a month with 3 days of data is not comparable to a full month.

8. Vectorize: replace row loops and `apply` with column operations, `np.where`, `np.select`, `groupby.transform`. Measure with a timer on a realistic size before optimizing further.

9. Uncertainty: give an interval for every headline rate or difference.

```python
def bootstrap_ci(values, n=2000, alpha=0.05):
    values = np.asarray(values, dtype=float)
    means = np.array([rng.choice(values, size=values.size, replace=True).mean() for _ in range(n)])
    return np.quantile(means, [alpha / 2, 1 - alpha / 2])

lo, hi = bootstrap_ci(orders["amount"].dropna())
```

- For proportions with large samples, a normal approximation interval is adequate; for small samples, use an exact or bootstrap method and say so.
- Multiple comparisons: if you compare many groups, expect some apparent differences by chance; say so.

## Verification

- Row counts: input, after filter, after each join, after aggregation; each step explained.
- Totals: the sum of group totals equals the overall total from the raw column.
- Spot-check one group by filtering the raw data by hand in code and comparing the numbers.
- Rerun the script from a clean process and confirm identical output.
- For a finding that drives a decision, test its sensitivity: exclude outliers, change the time window, and see if the direction holds.

## Reporting

Write findings as short statements that carry the number, the base and the uncertainty:

- "Paid rate in the North region was 62 percent (1,240 of 2,000 orders; 95 percent interval 59 to 65 percent)."
- State data limits: date range, missing share in key columns, excluded rows and why.
- Separate observed facts, interpretation and recommendations, and label the interpretation as such.
- Save the summary table as CSV next to the script so the numbers can be checked.

## Checklist

- Unit of analysis and metric definitions written down in the script.
- Dtypes and date parsing explicit.
- Every merge has `validate=` and an unmatched-row count.
- Group and pivot totals reconciled with raw totals.
- Time zone and period completeness handled.
- Sample sizes and intervals reported with each headline number.
- Random operations seeded; script reruns cleanly.

## Common pitfalls

- Many-to-many joins that multiply rows; the totals then look inflated by an unexplained factor.
- Averaging averages: a mean of group means is not the overall mean when group sizes differ.
- Percentages computed over the wrong denominator (filtered rows instead of all rows).
- Chained assignment (`df[df.x > 0]["y"] = 1`) that may write to a copy; use `.loc` on one frame, and read the copy-on-write notes for the installed version.
- Silently dropping NaN in `mean`, `sum` and `groupby` without counting them.
- Dates in mixed time zones grouped by calendar day, shifting events across midnight.
- Reporting a p-value or a trend from a few points as if it were established.
