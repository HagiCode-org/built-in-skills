---
name: terminology-glossary
description: >
  Build and maintain a bilingual or multilingual glossary: choose which terms to record, write consistent entries, keep a do-not-translate list, resolve conflicting translations, and apply the glossary during translation and review. Use when starting a glossary for a product or docs set, adding terms, or fixing inconsistent wording across languages.
  Triggers: 术语表, 名词表, glossary, termbase, 术语统一, 不翻译列表, do-not-translate, 译名, 术语冲突.
---

# Terminology glossary

A glossary fixes how one concept is named in each language, so every page, string and reviewer uses the same word. This skill covers choosing terms, writing entries, keeping a do-not-translate list, settling conflicts and applying the glossary in translation and review. A glossary is a decision record, not a dictionary: each entry states the choice made for this project and why.

## When to use

- Starting a glossary for a product, documentation set or localization project.
- Adding terms before a translation batch or a release.
- Two translators or two pages use different words for the same concept.
- A reviewer asks why a term was translated, or not translated, a certain way.

## Core principles

1. Record only terms that recur or can be mistranslated. A glossary of every noun makes it unusable.
2. One concept, one entry, one approved target term per language. Synonyms go into a "do not use" note, not a second entry.
3. Mark the do-not-translate terms explicitly: product names, command names, flags, code identifiers, file formats and established acronyms.
4. Keep the source-language term as the key. Its meaning is fixed by the source documents, not by translators' intuition.
5. Every entry records a status (proposed, approved, deprecated), an owner or decider, and a date. A term without a decision stays proposed.
6. The glossary is shared input for translators and reviewers. Tooling may read it, but the file must stay readable as plain text.
7. Check current usage in the project's own docs and UI before proposing a translation, because the product may already use a term.

## Entry format

Use one record per concept. Keep the fields the same for every entry:

- `id`: short stable key, for example `term.workspace`.
- `source`: the source-language term, singular, in its usual form.
- `translations`: one approved target per language, with the grammatical note when needed (plural, gender, article).
- `part_of_speech` and `definition`: one sentence in the source language saying what the term means in this project.
- `context`: where it appears and an example sentence.
- `do_not_use`: rejected alternatives, with the reason.
- `status` and `decided`: status and date of the decision.
- `notes`: capitalization, abbreviation, plural and hyphenation rules.

## Workflow

1. Collect candidate terms: scan the source docs and UI strings for nouns and verbs that recur, and for any term readers find confusing.
2. Group synonyms and near-synonyms under one concept. Decide which concept each word refers to in this product.
3. Mark do-not-translate items first; they settle many conflicts at once.
4. For each remaining concept, propose a target term per language, checking the existing docs, UI and any established industry usage.
5. Resolve conflicts (see below), then mark entries approved with a date.
6. Apply the glossary: translators use approved terms; reviewers flag any other word for the same concept.
7. Maintain: when a term changes, mark the old entry deprecated, keep it in `do_not_use`, and list the affected files so they can be updated together.

## Resolving conflicts

- Prefer the term the product's own UI already shows to users, unless it is wrong.
- Prefer the term used by the platform or language community when readers expect it.
- Prefer the shorter, plainer term when two are equally correct, and use it everywhere.
- When two terms are both used and neither is clearly right, decide with the owner and record the reason; do not leave both as approved.
- Never let one translator's choice win by default. The decision is recorded in the entry.

## Checklist

- [ ] Each approved entry has one target term per language and a definition
- [ ] Do-not-translate items are listed and match the exact source spelling
- [ ] Rejected alternatives appear in `do_not_use` with a reason
- [ ] Every entry has a status and a decision date
- [ ] Deprecated terms are not used in new text
- [ ] Glossary terms appear the same way in UI strings and docs

## Common pitfalls

- Recording a term in one language only, so the other languages drift.
- Translating a term that the product name or a command makes fixed.
- Storing the glossary in a format that only one tool can read.
- Letting a glossary entry silently change; old translations then disagree with new ones.
- Treating a glossary as a complete dictionary and letting it override context: a term can need a different translation in a different sentence, and the note should say so.
- Keeping synonyms as separate approved entries.

## Applying the glossary

- In translation: look up each source term before translating it; use the approved target form, including its inflection.
- In review: search the target text for every rejected alternative and every deprecated term.
- When the glossary has no entry for a term that appears twice in one page, add a proposed entry rather than choosing silently.

## Output format

For a new glossary, deliver the table or file in the project's format, with a status for every entry and a short list of open decisions. For a review, list each inconsistent term with the file, the current wording, the approved term and the entry id.
