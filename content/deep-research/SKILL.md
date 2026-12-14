---
name: deep-research
description: >
  Run a multi-step research workflow on an open question: scope it, plan the queries, triage sources by quality, cross-check claims, synthesize findings and state uncertainty. Use when asked to investigate a topic, compare options, survey a field or answer a question that a single search cannot settle.
  Triggers: deep research, research this, investigate, literature review, survey the options, 深入研究, 调研, 文献综述, 资料搜集, 对比分析.
---

# Deep research

Deep research answers a question that needs several sources and some judgment: what is known, how sure we are, and where the evidence stops. The output is a synthesis with its sources and its uncertainty visible, not a list of links. Work in stages, and keep a running log of what you searched, what you kept and why, so the answer can be checked and repeated.

## When to use

- A question has no single authoritative answer, or the answer depends on several sources.
- The user wants a comparison of tools, methods, standards or prices.
- A topic needs a survey of the current state, with dates and versions.
- A first search turned up conflicting claims that need to be resolved.

Do not use it for a fact that one primary source settles. Check that source directly and cite it (see the source-citation skill).

## Core principles

1. Scope before searching. A question with no boundaries produces an endless search. Write down what is in, what is out, the time window and the decision the answer supports.
2. Prefer primary sources: official documentation, specifications, standards, original papers, datasets, release notes, maintainers' statements. Use secondary sources (reviews, news, blogs) to find leads, then go to the primary source.
3. Keep a search log: query, source, date read, verdict (kept, rejected, lead). It makes the work auditable.
4. Cross-check every load-bearing claim in at least two independent sources, or accept that it rests on one and say so.
5. Separate what sources state, what you infer, and what you could not find.
6. Check dates and versions. A correct answer about an old version is a wrong answer for today. Re-check current documentation for anything that changes often.
7. Stop when new searches stop changing the answer, or when the remaining gap does not affect the decision.

## Workflow

1. **Scope.** Restate the question in one sentence. List the sub-questions, the constraints (region, language, version, budget) and the output the user needs.
2. **Plan queries.** For each sub-question write two or three query variants: the plain term, the official name with "documentation" or "specification", and a negative or comparison form. Note the expected primary source for each.
3. **Search and triage.** Run queries and record candidates. Triage each source for authority (who wrote it, do they have a stake), date (when published and last updated), and fit (does it answer this sub-question, at the right version).
4. **Read and extract.** Pull the specific claims, figures and conditions, with the locator (section, page, timestamp). Do not extract a claim you have not read in context.
5. **Cross-check.** Compare claims across sources. Where they disagree, find the cause: different versions, different definitions, a later correction, or an error.
6. **Iterate.** Use what you learned to add queries: new names, terms used in the primary sources, and gaps left by the first pass.
7. **Synthesize.** Answer the question first, then the supporting evidence, then the open points. Group by sub-question, not by source.
8. **Report uncertainty.** Mark each finding as well supported, single-source, conflicting or not found.

## Checklist

- [ ] The question, scope, time window and decision are written down
- [ ] Each load-bearing claim has a primary source or is flagged as secondary
- [ ] Every figure, date and version has a source and a date read
- [ ] Conflicts between sources are explained, not averaged away
- [ ] Anything that changes often was checked against current documentation
- [ ] Inference is labelled as inference
- [ ] Gaps and things not found are listed

## Common pitfalls

- Stopping at the first confident-sounding answer that matches the question's wording.
- Treating a repeated claim across blogs as independent confirmation; most copy the same origin.
- Mixing versions or definitions, so two correct statements appear to conflict.
- Using a cached or outdated page without checking its date.
- Padding the answer with sources that were never read.
- Burying the answer under the method. Give the answer first, then how it was reached.

## Output format

1. **Answer.** Two to five sentences that answer the question directly, with the confidence level.
2. **Findings by sub-question.** Each finding with its supporting sources (title, publisher, date, version, link).
3. **Conflicts and gaps.** What disagrees, and what could not be found or verified.
4. **Method note.** Queries used, the number of sources read, and anything excluded and why.
5. **Next checks.** What would change the answer, and how to verify it.
