---
name: formula-recipes
description: >
  Write, fix and audit spreadsheet formulas for Excel and Google Sheets: lookups with XLOOKUP and INDEX MATCH, conditional sums and counts, dates, text cleanup, dynamic arrays, error handling and formula auditing.
  Use when the user asks how to write a formula, why a VLOOKUP or SUMIFS returns the wrong value or an error, how to look up a value across sheets, count by condition, convert text dates, or speed up a slow workbook.
  Triggers include Excel formula, Google Sheets formula, XLOOKUP, VLOOKUP, INDEX MATCH, SUMIFS, COUNTIFS, FILTER, UNIQUE, IFERROR, #N/A, #REF, 公式, 查找, 条件求和, 日期公式.
---

# Spreadsheet Formula Recipes

Purpose: give the right formula for a spreadsheet task, explain why it works, and make it auditable. Recipes below use Excel 365 and Google Sheets names; a few functions need the newest Excel versions. Check the target application before using a dynamic array function in a workbook someone else opens.

## When to use

- A lookup returns `#N/A`, the wrong row, or a value from the wrong column.
- Summing, counting or averaging with one or more conditions.
- Working with dates: months, quarters, age, business days, date parts from text.
- Cleaning text: trimming, splitting, joining, extracting numbers.
- Replacing a stack of nested IFs or copy-pasted formulas with a single formula, or making a workbook faster.
- Not for building the whole workbook (use `xlsx` for openpyxl generation) and not for pandas code.

## Core principles

- Use the function that matches the question and the data shape: exact match lookups, conditional aggregations, dynamic arrays.
- Keep inputs in labeled cells, not in formulas. `=SUMIFS(Sales, Region, $B$1)` beats `=SUMIFS(Sales, Region, "North")`.
- Bounded ranges beat whole columns in heavy workbooks, and Tables or named ranges make them readable.
- Handle errors where they are expected, not everywhere. `IFERROR` that hides every problem hides bugs.
- Test a formula on one row by hand before filling it down.

## Lookups

```excel
=XLOOKUP(A2, Products[SKU], Products[Price], "not found", 0)
```

- Signature: lookup value, lookup array, return array, if not found, match mode (0 exact). Available in Excel 2021 and 365 and in Google Sheets.
- Left lookup, search right to left, and multiple results are all built in.

```excel
=INDEX(Products!$C:$C, MATCH(A2, Products!$A:$A, 0))
```

- INDEX MATCH works in every version and lets the return column sit anywhere. Use `0` as the third argument for exact match; the default is approximate and is a common bug.
- For a 2-D lookup: `=INDEX(grid, MATCH(row_key, row_labels, 0), MATCH(col_key, col_labels, 0))`.

```excel
=VLOOKUP(A2, Products!$A:$D, 3, FALSE)
```

- VLOOKUP's column index is fragile when columns are inserted; prefer XLOOKUP or INDEX MATCH for new work.
- A `#N/A` means no match. Common causes: trailing spaces, numbers stored as text, different case is fine but different characters are not. Check with `=LEN(A2)` and `=ISTEXT(A2)`.

## Conditional aggregation

```excel
=SUMIFS(Sales[Amount], Sales[Region], $B$1, Sales[Date], ">="&$B$2, Sales[Date], "<"&EDATE($B$2,1))
=COUNTIFS(Orders[Status], "paid", Orders[Region], $B$1)
=AVERAGEIFS(Scores[Value], Scores[Group], "A")
```

- Criteria with operators are text joined to the cell: `">="&$B$2`.
- SUMIFS takes the sum range first; SUMIF takes it last. Mixing them up is a common error.
- Blank criteria cells match nothing or everything depending on the function; test with a known total.
- For OR conditions, add the SUMIFS results rather than using one formula with arrays, unless dynamic arrays are available: `=SUM(SUMIFS(..., {"North","South"}))`.

```excel
=SUMPRODUCT((Sales[Region]=$B$1)*(YEAR(Sales[Date])=2026)*Sales[Amount])
```

- SUMPRODUCT handles conditions that SUMIFS cannot express (computed conditions). It is slower on large ranges.

## Dates

```excel
=EOMONTH(A2, 0)                       # last day of the month of A2
=EDATE(A2, 3)                         # same day three months later
=DATE(YEAR(A2), MONTH(A2), 1)         # first of the month
=NETWORKDAYS(A2, B2, Holidays)        # business days, inclusive
=DATEDIF(A2, TODAY(), "Y")            # whole years; works in Excel, undocumented in some UIs
=DATE(LEFT(A2,4), MID(A2,6,2), RIGHT(A2,2))   # text yyyy-mm-dd to a date
```

Spreadsheet formulas take no `#` or `'` comments; the notes above are for reading only.

- Dates are serial numbers. A date that is left-aligned is probably text: fix the source before writing formulas.
- Use `TEXT(A2, "yyyy-mm")` for labels; the format string is locale sensitive in some installations.
- Time zones are not handled by spreadsheet date functions; convert upstream.

## Text

```excel
=TRIM(CLEAN(A2))                                   ' remove extra spaces and non-printing characters
=TEXTJOIN(", ", TRUE, FILTER(Names, Dept=$B$1))    ' join matches; FILTER needs dynamic arrays
=TEXTBEFORE(A2, "-")                               ' Excel 365 and recent Sheets
=VALUE(SUBSTITUTE(SUBSTITUTE(A2, ",", ""), "¥", ""))   ' numbers with separators
=REGEXEXTRACT(A2, "[0-9]+")                        # Google Sheets
```

- Use `TEXTJOIN` only with an explicit delimiter and `ignore_empty` set.
- Regex functions differ: `REGEXEXTRACT` and `REGEXREPLACE` exist in Google Sheets; recent Excel 365 builds have their own regex functions. Check the target before using them.

## Dynamic arrays

```excel
=UNIQUE(Orders[Customer])
=SORT(FILTER(Orders, Orders[Amount] > 1000), 2, -1)
=LET(total, SUM(Sales[Amount]), share, Sales[Amount]/total, share)
```

- A dynamic array spills into the cells below and right. A `#SPILL!` error means something blocks the spill range.
- Use `LET` to name intermediate values and shorten a formula. It needs Excel 2021 or 365, and it exists in recent Google Sheets.
- Do not mix spilled ranges and hand-typed values in the same spill area.

## Error handling

```excel
=IFERROR(XLOOKUP(A2, Keys, Values), "")
=IF(ISNA(MATCH(A2, Keys, 0)), "missing", "ok")
=IF(B2=0, "", A2/B2)                              ' prefer an explicit test over IFERROR for division
```

- Handle the specific error (`ISNA`, `IF(B2=0)`) when you know the cause.
- Use `IFERROR` for display cells only; a hidden error in a calculation chain spreads silently.

## Audit and performance

- Trace precedents and dependents to see what a formula uses. Evaluate Formula steps through the formula bar tools to find which part produces the error.
- Use a check cell that must equal zero, for example total from the summary minus total from the raw sheet.
- Replace whole-column references in SUMIFS and COUNTIFS with Table columns or bounded ranges in large sheets.
- Avoid volatile functions (`TODAY`, `NOW`, `INDIRECT`, `OFFSET`) in long chains; they recalculate on every change.
- Avoid array formulas repeated across thousands of rows when one `FILTER` or `SUMIFS` on a helper column does the job.
- Name ranges and inputs with clear labels: `TaxRate`, `StartDate`.

## Verification

- Test each formula on a row where the answer is known by hand; check the boundary cases: zero, blank, first and last date of a month, duplicate keys.
- Compare a summary total with the raw data total using a check cell.
- Search the sheet for `#N/A`, `#DIV/0!`, `#REF!`, `#VALUE!`, `#NAME?` and `#SPILL!` after changes.
- If the formula will run in another application, re-test it there, since function availability differs.

## Checklist

- Question and data shape identified before picking the function.
- Criteria and parameters in labeled input cells.
- Exact-match flag set on every lookup.
- Dates are real dates, not text.
- Error handling limited to expected cases.
- Dynamic array and newer functions confirmed for the target application.
- Check cells reconcile summary and source.

## Common pitfalls

- Approximate match (the default in MATCH and old VLOOKUP) returning a wrong row on unsorted data.
- Numbers stored as text in the lookup key, producing `#N/A` that looks like missing data.
- SUMIFS criteria built with `=` concatenated inconsistently, or with decimal separators that differ by locale.
- Relative references that shift when a formula is copied, changing the lookup table.
- `IFERROR` masking a real failure, so totals look complete while they are short.
- Using functions that exist only in the newest Excel, then sharing the file with a reader on an older version who sees `#NAME?`.
- Formulas that work on the sample but break when the table grows because the range is fixed; use Tables.
