---
name: csv-data-cleaning
description: >
  Clean messy CSV and tabular files with pandas: fix encoding and delimiters, types, missing values, duplicates, dates, outliers and inconsistent labels, then write a reproducible script and a validation report.
  Use when the user has a .csv, .tsv or Excel export that will not load cleanly, has mixed date formats, numbers stored as text, duplicated rows, odd category spellings, or asks to normalize, deduplicate or validate a dataset.
  Triggers include clean csv, messy data, data cleaning, dedupe, encoding error, garbled Chinese, 清洗数据, 去重, 编码, 缺失值, 日期格式.
---

# CSV Data Cleaning

Purpose: turn a raw tabular file into a clean, typed, documented dataset, with every change traceable to a rule. Cleaning removes information when done carelessly; every rule must be stated, counted and reversible from the original file. Keep the raw file untouched.

## When to use

- A CSV fails to load, loads with garbled characters, or splits into the wrong number of columns.
- Columns that should be numeric or dates are stored as text.
- Duplicates, inconsistent category names, stray whitespace or sentinel values such as `N/A`, `-`, `999`.
- The user asks for a cleaned file plus an account of what changed.
- Not for statistical analysis (use `data-analysis-pandas`) or for Excel workbooks (use `xlsx`).

## Core principles

- The raw file is read-only. Write cleaned output to a new path, and keep the script that produced it.
- Every rule is counted. Report how many rows or cells each rule changed, before and after.
- Do not guess. When a value is ambiguous (for example `03/04/2026`), flag it, do not silently pick a reading.
- Validate at the end against explicit expectations: row counts, unique keys, allowed values, date ranges.

## Workflow

1. Inspect the raw bytes and structure before loading.

```bash
file -b raw.csv                # encoding hint and line endings
head -c 300 raw.csv | od -c | head -5   # BOM? CRLF? delimiter?
wc -l raw.csv
```

2. Load with explicit arguments, never with defaults you have not checked.

```python
import pandas as pd

df = pd.read_csv(
    "raw.csv",
    encoding="utf-8-sig",          # strips a UTF-8 BOM if present
    sep=None, engine="python",     # sniff delimiter; or pass sep=";" explicitly
    dtype=str,                     # load everything as text first; type later
    keep_default_na=False,         # keep "NA" literal until you decide
    na_values=["", "NA", "N/A", "-", "null"],
)
print(df.shape)
print(df.head(3).T)
```

- If the file is GBK or another legacy encoding, try `encoding="gb18030"` (a superset of GBK) and check a Chinese string in the output. A failed decode raises `UnicodeDecodeError`; do not pass `errors="ignore"`, which drops characters silently.
- Quoted fields with embedded newlines are valid CSV; pandas handles them. Splitting by lines with `split("\n")` does not.

3. Normalize structure: column names, whitespace, and duplicates of the header.

```python
df.columns = (df.columns.str.strip().str.lower()
              .str.replace(r"[^0-9a-z_]+", "_", regex=True).str.strip("_"))
for col in df.select_dtypes("object"):
    df[col] = df[col].str.strip().str.replace(r"\s+", " ", regex=True)
```

4. Convert types deliberately, with errors surfaced.

```python
df["amount"] = pd.to_numeric(df["amount"].str.replace(",", "", regex=False), errors="coerce")
raw_dates = df["order_date"]
df["order_date"] = pd.to_datetime(raw_dates, format="%Y-%m-%d", errors="coerce")
review_dates = df.loc[df["order_date"].isna() & raw_dates.notna(), ["order_id", "order_date"]]
```

- Count the coercions: `n_bad = df["amount"].isna().sum()` before and after the conversion, and keep the rows that became NA for review.
- Use an explicit `format=` for dates. Without it, pandas infers the format from the first value, so mixed formats mis-parse silently in some versions. Check the installed pandas docs for the inference behavior.
- Ambiguous day-month dates: parse only when one format is known for the source. Otherwise write those rows to a review file.

5. Handle missing values by column, not globally: drop rows only for required keys; fill only with a rule that the user accepts (for example `0` for counts, `"unknown"` for a label). Record each rule.

6. Deduplicate with a stated key.

```python
dupes = df[df.duplicated(subset=["order_id"], keep=False)]
df_clean = df.drop_duplicates(subset=["order_id"], keep="last")
```

- Exact duplicates (`df.duplicated()` over all columns) and key duplicates are different problems. Report both.
- Keep the first or last by a timestamp, not by file position, when the file is not sorted.

7. Standardize categories with an explicit mapping table, not fuzzy matching by default.

```python
mapping = {"bj": "Beijing", "beijing": "Beijing", "北京": "Beijing"}
df["city_clean"] = df["city"].str.lower().map(mapping).fillna(df["city"])
unmapped = df.loc[~df["city"].str.lower().isin(mapping), "city"].value_counts()
```

8. Outliers: flag them with a rule (for example outside a physically possible range, or beyond 3 median absolute deviations) and keep them in the data unless the user confirms they are errors.

9. Write outputs: the cleaned CSV (UTF-8, `index=False`), the rejected-rows file, and the report.

```python
df_clean.to_csv("clean.csv", index=False, encoding="utf-8")
rejected.to_csv("rejected_rows.csv", index=False, encoding="utf-8")
```

## Validation report

Write the report as a short Markdown or text file next to the output. Include:

- Source file name, size, row and column counts before and after.
- Encoding and delimiter used, and why.
- Each rule: what it did, how many rows or cells it touched, and the resulting counts.
- Remaining issues and rows sent to review.
- Assertions that passed, for example `assert df_clean["order_id"].is_unique`, `assert df_clean["amount"].ge(0).all()`, date range within expected bounds.

## Verification

- Re-load `clean.csv` with the same encoding and dtypes and confirm the shape and types.
- Compare totals before and after (sum of amounts with and without rejected rows) and explain any gap.
- Spot-check 5 random rows against the raw file, including one changed by each rule.
- Confirm a Chinese or accented string survived the round trip.

## Checklist

- Raw file untouched; cleaning script saved and re-runnable.
- Encoding and delimiter explicit.
- Types set for every column that is used downstream.
- Missing value rules stated per column.
- Duplicates counted under both exact and key definitions.
- Category mapping lists unmapped values instead of hiding them.
- Report lists every rule with counts.

## Common pitfalls

- `errors="ignore"` or `errors="replace"` in decoding: data disappears or turns into replacement characters.
- Converting `"0"`-leading IDs to numbers, losing the leading zeros. Keep identifiers as text.
- Using `fillna(0)` on the whole frame, which turns missing prices into free items.
- Dropping duplicates before deciding which record is the current one.
- Treating `-` or `N/A` in a numeric column as data after loading it as text.
- Excel saving a CSV with a semicolon delimiter in some locales; check the separator before assuming commas.
- Writing the cleaned file with a BOM by default in other tools; choose `utf-8` or `utf-8-sig` deliberately and say which.
