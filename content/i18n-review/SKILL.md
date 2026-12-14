---
name: i18n-review
description: >
  Review localized UI strings and documentation for correctness and fit: placeholders and ICU MessageFormat, plural forms, length expansion, context, terminology consistency, untranslatable items and locale formatting of dates, numbers and currency. Use when checking translation files, a localized release, or a translator's pull request.
  Triggers: i18n review, l10n review, 本地化检查, 翻译审校, 多语言, 占位符, 复数规则, ICU, 语言包, locale.
---

# i18n review

This skill is a checklist-driven review of localized text: UI strings in resource or message files, and translated documentation. Its job is to find strings that will break at runtime, read wrongly to a native speaker, overflow their layout, or contradict the glossary. It reviews the translation against the source and the product context. It does not rewrite the whole translation unless asked.

## When to use

- A translator submits new or changed locale files.
- A feature adds strings and the other languages need checking before release.
- Users report a garbled, untranslated or wrongly formatted string.
- A translated documentation page needs a consistency pass against the source.

## Core principles

1. Runtime correctness comes first. A missing placeholder, a broken ICU block or an unescaped brace is a blocker, whatever the wording.
2. Compare every translation with its source string and with the context where it appears (button, tooltip, error, email, page body). The same English word can need different translations in each place.
3. Placeholders are data. Each variable, tag and markup token in the source must appear in the translation, unchanged in name and count, and not translated.
4. Plurals and gender follow the target language's rules (CLDR categories such as one, few, many, other), not the English singular and plural split.
5. Assume expansion and contraction. Check the layout with the longest realistic translation, not the average.
6. Terminology must match the project glossary. Inconsistent terms are defects even when each one is grammatical.
7. Dates, numbers, currencies, lists and sort order come from locale-aware formatting (for example the platform's Intl facilities or the framework's formatter), not from hard-coded strings in one language.

## Workflow

1. Identify the file format and the message syntax (plain keys, ICU MessageFormat, printf-style, mustache-style, Markdown or MDX).
2. Diff the key set against the source locale: list missing keys, extra keys and renamed keys. Untranslated keys that still hold English are findings too.
3. For each changed string, check placeholders: names, count, order where the syntax depends on it, and escaping.
4. Check the ICU or plural structure: every branch present for the target language, `other` present, braces balanced, no text outside the branches that the grammar cannot take.
5. Check meaning against context: the sentence says what the source says, with the same strength, negation and conditions.
6. Check terminology against the glossary. Flag any term that is translated two ways in one locale.
7. Check length in the UI: buttons, tabs, table headers, badges and mobile widths. Look for truncation, wrapping and clipping, using the real rendering if one is available.
8. Check "do not translate" items: product names, command names, code, keyboard keys, file names and brand words.
9. Check locale formatting: date order, 24-hour time, decimal and grouping separators, currency placement, and right-to-left layout for RTL languages.
10. Write findings with the key, the source, the translation, the problem and a suggested fix.

## Checklist

- [ ] Every placeholder and markup token from the source appears, unchanged, exactly once where expected
- [ ] Plural and select blocks cover the target language's categories and include `other`
- [ ] Quotes, apostrophes and braces escaped as the message syntax requires
- [ ] No English left in a value unless the term is a do-not-translate item
- [ ] Terms match the glossary and are used the same way across the file
- [ ] Button and label strings fit the longest realistic layout
- [ ] Dates, numbers and currency are produced by formatting code, not typed in
- [ ] Sentence meaning, strength and negation match the source

## Common pitfalls

- Concatenating translated fragments to build a sentence; word order differs by language, so use one message with placeholders.
- Translating a placeholder name, which breaks the substitution at runtime.
- Treating the English plural rule as universal and shipping only `one` and `other` where the language needs more.
- Reviewing a string without its screen, so a correct word is wrong for the button it sits on.
- Translating a brand, command or code identifier that should stay as written.
- Accepting a literal translation of an idiom that loses the intended meaning.
- Hard-coding a date format or a currency symbol in a translated string.

## Output format

Report findings grouped by severity: blocker (runtime break or wrong meaning), defect (terminology, missing key, layout risk), and polish (wording). Each finding names the file, the key, the source text, the current translation and the suggested replacement. End with the counts per severity and any items you could not verify, such as layouts you did not render.
