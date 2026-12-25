---
name: chinese-writing-style
description: >
  Write and edit natural, precise Simplified Chinese prose: punctuation, spacing between Chinese text and Latin letters or digits, register, headings and lists, removing translationese, and removing AI tone with a bundled scanner. The AI-tone pass is mandatory for documents (text saved to a file or meant to be published or kept): run it on every Chinese document you write, polish, translate or humanize before handing it over, even when the user does not ask. Direct output in the conversation does not need it unless the user asks. Use whenever you produce or edit Chinese docs, articles, UI copy, posts or announcements, including copy written with copywriting, copy-editing, internal-comms or humanizer.
  Triggers: 中文写作, 中文排版, 标点符号, 中英文混排, 去翻译腔, 润色中文, 书面语, 文风, 去AI味, AI味, AI腔, 像AI写的.
---

# Chinese writing style

**Standing rule: every Chinese document you write or edit for the user gets the AI-tone pass in [Removing AI tone](#removing-ai-tone) before you hand it over.** A document is text that goes into a file or is meant to be published or kept. The user does not have to ask for it. Text you only output in the conversation (a reply, an explanation, a status report) does not need the pass unless the user asks.

This skill covers Simplified Chinese prose for documentation, articles, product copy and announcements. The goal is text a native reader finds direct and easy to follow: correct punctuation, consistent spacing, a register that fits the audience, and sentences built the way Chinese sentences are built instead of word for word from English. Apply it after the content is settled. Polishing must never change a fact.

## When to use

- Drafting a new Chinese article, guide, README section or release note.
- Editing a machine translation or bilingual draft into natural Chinese.
- Reviewing Chinese text for punctuation, spacing and tone before publication.
- Deciding how to format headings, lists and emphasis in a Chinese document.
- Removing AI tone (去AI味): always as the last step on a document, and on any text when the user asks for it.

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
8. For a document, run the AI-tone pass below on the result.
9. Compare every fact against the source once more, reading the revised text only.

## Checklist

- [ ] Full-width punctuation in Chinese sentences; half-width only in code and URLs
- [ ] Spacing rule applied the same way at every Chinese-Latin and Chinese-number boundary
- [ ] No doubled punctuation and no mixed 。 and . at line ends
- [ ] 书名号 for titles; quotation marks for quoted speech and terms
- [ ] No 的 chains and no filler verbs unless the meaning needs them
- [ ] Numbers, names, versions and conditions unchanged from the source
- [ ] Hedges ("may", "in most cases", "only when") kept, not dropped for smoothness
- [ ] Headings and list items parallel in form
- [ ] For a document, AI-tone pass done: `ai_tone_scan.py --check --against <original>` passes, or each remaining A-level hit has a stated reason

## Common pitfalls

- Keeping the English clause order and producing long, nested Chinese sentences.
- Mixing Chinese and English punctuation in the same sentence.
- Inserting spaces inside a single name such as a product, package or API identifier.
- Smoothing a claim so it becomes stronger than the source: "may" turned into "will", or a limit removed.
- Over-formal wording (兹, 故此, 之) in ordinary documentation.
- Full-width letters or digits (ＡＢＣ, １２３) in technical text.
- Bold on every other sentence; use emphasis sparingly.

## Removing AI tone

This pass is required on every Chinese document you write or edit, not only when the user asks for 去AI味. Other text gets it only when the user asks. Follow [references/ai-tone.md](references/ai-tone.md). In short:

1. Before editing existing text, copy it to a temporary file (`orig=$(mktemp) && cp draft.md "$orig"`). Scan: `python3 scripts/ai_tone_scan.py <file>`, or `-` to read a draft from standard input. It counts contrast frames (不是A而是B), announcing colons (一句话总结：), throat-clearing openers, topic shells, signpost openers, dense pause-comma lists, long 的 chains, dashes and semicolons per 1,000 Han characters.
2. Review each hit and fix the ones that should change, without waiting for approval. Keep every fact: when a contrast frame denies a real claim, keep that claim as its own plain clause instead of deleting it ("真正的壁垒不是模型能力，而是工作流设计" becomes "真正的壁垒是工作流设计，模型能力算不上壁垒", not "真正的壁垒是工作流设计").
3. Rescan with `--check --against "$orig"` (no `--against` for a draft written from scratch). Exit code 1 means A-level hits remain or a claim the original denied is gone ("否定过的说法丢失"); write a missing claim back with its original words, fix the other hits, or give the reason each one stays.
4. Deliver the text and report the counts before and after, the hits kept, and any change that may affect meaning. Ask first only when a fix would drop or change a claim.

A hit marks a place to look at, never proof of who wrote the text. The reference file also lists popular "AI tells" that the underlying study rejected (ordinal headings, 这意味着, 首先/其次/总之); leave those alone.

## Output format

Return the revised text in full. Then give the AI-tone counts before and after, the hits you kept with a reason, and the changes that affect meaning, if any. When a source fact is unclear, keep the original wording and flag it in brackets for the author instead of guessing.
