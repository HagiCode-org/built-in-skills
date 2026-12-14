---
name: chinese-writing-style
description: >
  Write and edit natural, precise Simplified Chinese prose: punctuation, spacing between Chinese text and Latin letters or digits, register, headings and lists, and removing translationese. Use when drafting or polishing Chinese docs, articles, UI copy or announcements.
  Triggers: 中文写作, 中文排版, 标点符号, 中英文混排, 去翻译腔, 润色中文, 书面语, 文风.
---

# Chinese writing style

This skill covers Simplified Chinese prose for documentation, articles, product copy and announcements. The goal is text a native reader finds direct and easy to follow: correct punctuation, consistent spacing, a register that fits the audience, and sentences built the way Chinese sentences are built instead of word for word from English. Apply it after the content is settled. Polishing must never change a fact.

## When to use

- Drafting a new Chinese article, guide, README section or release note.
- Editing a machine translation or bilingual draft into natural Chinese.
- Reviewing Chinese text for punctuation, spacing and tone before publication.
- Deciding how to format headings, lists and emphasis in a Chinese document.

## Core principles

1. Use full-width punctuation in Chinese sentences: ，。：；！？“”‘’（）《》. Half-width punctuation belongs only to code, URLs and Latin-only fragments.
2. Write the ellipsis as two full-width dots (……), not three periods.
3. Mark titles of books, articles and documents with 书名号《》. Use quotation marks for quoted speech and for terms being discussed.
4. Choose one spacing rule for mixed Chinese and Latin text (for example a space between Han characters and Latin letters or digits) and apply it everywhere in the document. If the project has a style guide, it wins.
5. Keep product names, API names, commands and version strings exactly as the source writes them, with no added spaces or translated parts.
6. Use Arabic digits for technical values and keep one number style per document (for example 50% everywhere, not a mix with 百分之五十).
7. Put the subject and the action early. Break up chains of 的 ("……的……的……") and long attributive clauses into two sentences.
8. Remove translationese and filler: 进行 before a plain verb, 对于……来说, 被……所, 通过……的方式, 这个/那个 as padding, and pronouns (他/她/它) where the subject is already clear.
9. Hold one register per document. Reference docs use plain 书面语 and address the reader as 你. Avoid slang or internet phrasing unless the audience expects it.

Example of translationese and a plain rewrite: "对于用户来说，该功能的使用进行了简化" becomes "这个功能现在更容易使用。" Keep the claim as strong as the source makes it.

## Workflow

1. Read the source and list the facts that must survive: numbers, names, versions, conditions, limits and caveats.
2. Decide the audience and register (docs, article, UI string, announcement).
3. Draft in Chinese from the meaning. Do not translate sentence by sentence.
4. Fix punctuation: full-width marks in Chinese context, spacing at Chinese-Latin and Chinese-digit boundaries, quotation marks, ellipsis.
5. Cut filler and translationese. Split any sentence that needs a second read to parse.
6. Check headings: short, parallel in form, no trailing punctuation, English words in their own casing.
7. Check lists: items share one grammatical form, and end punctuation is consistent across the list.
8. Compare every fact against the source once more, reading the revised text only.

## Checklist

- [ ] Full-width punctuation in Chinese sentences; half-width only in code and URLs
- [ ] Spacing rule applied the same way at every Chinese-Latin and Chinese-number boundary
- [ ] No doubled punctuation and no mixed 。 and . at line ends
- [ ] 书名号 for titles; quotation marks for quoted speech and terms
- [ ] No 的 chains and no filler verbs unless the meaning needs them
- [ ] Numbers, names, versions and conditions unchanged from the source
- [ ] Hedges ("may", "in most cases", "only when") kept, not dropped for smoothness
- [ ] Headings and list items parallel in form

## Common pitfalls

- Keeping the English clause order and producing long, nested Chinese sentences.
- Mixing Chinese and English punctuation in the same sentence.
- Inserting spaces inside a single name such as a product, package or API identifier.
- Smoothing a claim so it becomes stronger than the source: "may" turned into "will", or a limit removed.
- Over-formal wording (兹, 故此, 之) in ordinary documentation.
- Full-width letters or digits (ＡＢＣ, １２３) in technical text.
- Bold on every other sentence; use emphasis sparingly.

## Output format

Return the revised text in full. Then list only the changes that affect meaning, if any. When a source fact is unclear, keep the original wording and flag it in brackets for the author instead of guessing.
