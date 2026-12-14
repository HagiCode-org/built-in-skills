---
name: fact-check
description: >
  Verify factual claims in a text: extract the checkable claims, find primary sources, check numbers, dates, names and quotations, assign a verdict on a fixed scale, and write corrections that a reader can act on. Use when asked to check an article, a release note, a slide, a marketing page or an answer before it is published or relied on.
  Triggers: fact check, verify claims, check the facts, is this true, 事实核查, 核实, 校对事实, 辟谣, 数据核对, 引语核对, 更正.
---

# Fact-check

Fact-checking tests whether a specific claim is supported by reliable evidence, as of a stated date. The work is claim by claim: pull out what can be checked, find the best source for each, compare exactly what the source says with what the text says, and record a verdict. Opinions, predictions and vague praise are not checked as facts, but they are noted when they are presented as facts.

## When to use

- Before publishing an article, documentation page, release note or announcement.
- Before a claim is repeated to a user, a customer or a decision-maker.
- When a statistic, quotation, date or product capability seems doubtful.
- When asked to correct a text that already contains an error.

## Core principles

1. Check the claim as written, including its numbers, units, scope, date and hedges. "About 30%" and "30% of paying users" are different claims.
2. Prefer primary sources: the original data, the official specification or documentation, the person's own statement, the court or regulator record. Use news and aggregators only to locate the primary source.
3. Read the source in context. A figure may be quoted correctly but refer to a different period, region or definition.
4. Record the date of the check. Facts about software, prices, laws and rankings change; say which state you verified.
5. Do not trust a claim because it is repeated. Trace it back to its origin.
6. Separate the verdict from the explanation. The verdict is one value; the explanation shows the evidence.

## Verdict scale

Use these five verdicts and no others:

- **Supported**: a reliable source says what the claim says, at the stated scope and date.
- **Mostly supported**: the core is right; a detail (a figure, a date, a qualifier) is slightly off or missing.
- **Unsupported**: no reliable source found after a reasonable search. Say what was searched.
- **Contradicted**: a reliable source says otherwise. Give the source and the difference.
- **Unverifiable**: the claim cannot be checked with available sources, for example private data or a future event.

## Workflow

1. **Extract claims.** Go through the text sentence by sentence. List each claim that names a number, date, quantity, quotation, comparison, ranking, legal or price fact, product capability or attribution. Number them.
2. **Triage.** Drop opinions, forecasts and definitions. Keep a note of any prediction presented as fact.
3. **Locate sources.** For each claim, identify the primary source first. Record its title, publisher, date and version.
4. **Compare precisely.** Check the number and unit, the date or period, the population or scope, the condition or hedge, and the exact wording of any quotation.
5. **Check quotations.** Find the words in the original, in context. Check the speaker, the date and whether the text was edited. Mark omissions.
6. **Check numbers.** Recompute derived figures (percentages, totals, differences). Check that rounding did not change the meaning.
7. **Assign a verdict** from the scale, with the evidence and the check date.
8. **Write the correction** where needed (see below).

## Checklist

- [ ] Every number, date, name, quotation and comparison in the text was extracted
- [ ] Each verdict cites a primary source where one exists
- [ ] Scope, period, unit and hedges were compared, not only the headline number
- [ ] Quotations were checked against the original, with context
- [ ] Derived figures were recomputed
- [ ] Each verdict states the date the check was made
- [ ] Opinions and forecasts were not graded as facts

## Writing corrections

- State the original sentence, the problem, the verified fact and the source with its date.
- Make the smallest change that fixes the error. Do not add new claims while correcting.
- Keep the tone factual. Do not say "fake" or "false" about a sentence where the error is a wrong date or a rounding issue.
- If the correction changes a conclusion, say so explicitly, and check the paragraphs that depend on it.
- When a claim is unverifiable, recommend attributing it ("according to the company") or removing it, rather than deleting it silently.

## Common pitfalls

- Confirming a claim by finding the same claim on other sites.
- Checking the headline figure and missing that the scope or period differs.
- Using a secondary summary of a report instead of the report.
- Ignoring the date: an answer that was right last year may be wrong now.
- Marking a claim "supported" because the source is authoritative, without reading the sentence the claim relies on.
- Treating a failed search as proof of falsehood. It only means the claim is unsupported so far.

## Output format

A table with one row per claim: number, the claim as written, verdict, primary source (title, publisher, date, link), the evidence in one or two sentences, and the check date. Follow it with the list of corrections, each in the format above, and the list of unverifiable items with a recommendation.
