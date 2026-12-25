# Removing AI tone from Chinese prose

Removing AI tone is a standing requirement for documents, not an optional extra. Every Chinese document you write or edit for the user goes through this pass before you hand it over: an article, a docs page, a README, release notes, a post or other copy, whether you write it new, polish or translate it, or use another writing skill. A document is text that goes into a file or is meant to be published or kept. The user does not have to say 去AI味. Text you only output in the conversation (a reply, an explanation, a status report) does not need the pass; run it there only when the user asks. Skip it for a document only when the user says so, or when the text is code, data, a direct quotation or a fixed legal or official form that must not change.

The pass is narrow: find a small set of sentence patterns that a corpus study found far more often in model output than in human writing and change those places, keeping every fact. It is not a style rewrite, and a hit never proves who wrote the text.

## Workflow

1. **Keep the original, then scan.** When you rewrite existing text, first copy it to a temporary file outside the repository; step 4 compares against it. Then run the bundled scanner on the text. Use a file when there is one, or `-` and standard input for a draft that only exists in the conversation:

   ```bash
   orig=$(mktemp) && cp draft.md "$orig"                           # before any edit
   python3 scripts/ai_tone_scan.py draft.md --json > before.json   # keep the counts
   python3 scripts/ai_tone_scan.py - <<'EOF'                        # a draft not in a file yet
   ...text...
   EOF
   ```

   Run it from the skill folder, or give the script its full path. It counts each marker per 1,000 Han characters of body text and prints up to three example lines per marker. Code, front matter, tables, block quotes and MDX/JSX lines are skipped. Under 300 Han characters densities mean nothing, so read every hit one by one.
2. **Review every hit yourself.** The scanner uses regular expressions, so expect false hits: a contrast the reader really needs, a list of config keys, a semicolon between real parallel items. Mark each hit "change", "keep (reason)" or "false hit". Do not drop a hit silently.
3. **Fix without waiting.** Change every hit marked "change", one marker at a time, following the rules below. Do not stop to ask first: the user has already asked for this pass on every Chinese document. Record each change as `original → new (marker)`.
4. **Rescan with the gate.** Run `python3 scripts/ai_tone_scan.py <file or -> --check --against "$orig"` on the new text (leave out `--against` only for a draft written from scratch). Exit code 1 means A-level hits remain, or a claim that a contrast frame in the original denied is gone from the rewrite ("否定过的说法丢失"): fix each one, or keep it with a reason you will give in the report. A missing claim is fixed by writing it back as a plain sentence with its original words; drop it only when it is a straw man nobody holds, and list that as a meaning change. Do not chase F-level densities or sentence-length numbers to a target.
5. **Deliver and report.** Hand over the text the way the request asks: edit the file in place when the user asked you to edit that file, otherwise return the text or write the file the task names. Then add a short report: the counts before and after per marker, the hits you kept and why, and every change that may affect meaning. Ask before you deliver only when the fix cannot be made without dropping or changing a claim; then show that sentence with the options.

When you draft from scratch, apply the rules while writing and still run steps 1 to 5 on the draft; writing carefully does not replace the scan.

## Rewrite rules

These rules decide every change. When one conflicts with a marker, the rule wins.

- **Smallest change.** Fix the pattern and nothing else. Do not polish neighbouring words, tone or length.
- **Keep every fact.** Names, numbers, dates, quotes, sources, conditions and hedges survive. "可能" never becomes "一定". Every content word in the new sentence must trace back to the old one.
- **Keep the structure.** Headings, their numbering, section and paragraph order, lists, tables, quotes and code stay where they are.
- **Do not fake rhythm.** Do not make sentences alternately long and short to look human. The study found no human-machine difference in sentence or paragraph length spread.
- **The author's style wins.** If the project has a style guide or the author clearly favours a form (say, dashes), that is not AI tone.
- **Leave alone:** dialogue and spoken style, questions and rhetorical questions, literary prose, genre conventions (academic, news and official writing need not add 我/你), code, foreign-language passages and quotations.

## Markers

Levels: **A** means change by default; **B** means judge each hit; **F** means a density signal only (a single model's habit), changed only where a specific use is clearly weaker. Reference densities are per 1,000 Han characters from the first round of the study (human / AI corpus); a dash means the study gave no usable figure.

| Marker | Level | Human / AI ref | What to do |
| --- | --- | --- | --- |
| Contrast frame: 不是A而是B, 并非……而是, 与其说……不如说, 看似……实则, 你以为……其实 | A | 0.22 / 0.73 | State B directly. When A is a claim the text makes (B is true and A is false), keep it as its own plain clause from the same words: "真正的壁垒不是模型能力，而是工作流设计" becomes "真正的壁垒是工作流设计，模型能力算不上壁垒". Drop A only when it is a straw man nobody in the audience believes, and list that drop as a meaning change. |
| Announcing colon: 一句话总结：, 关键在于：, 核心是：, 原因很简单： | A | 0.08 / 0.29 | If the lead-in carries no information, delete it and write the point. If it links to the previous sentence, keep it and swap the colon for a full stop or comma. |
| Throat-clearing opener: 说白了, 说到底, 先说结论, 不得不说 | A | – | Delete it and give the judgement. |
| Topic shell: 对于……来说/而言, 就……而言, 在……方面， | A | – | When the following clause is about that same thing, make it the subject. |
| Signpost opener at sentence start: 然而，因此，此外，值得注意的是，归根结底， | B | – | Move it after the subject or use 不过/其实. Keep it where the argument needs the signpost. Prioritise runs of paragraphs that all open this way. |
| Pause-comma list of three or more in one clause (A、B、C) | B | 1.78 / 3.21 | Summarise when you can. When every item must stay, give one item a different grammatical shape. Lists of rules, settings or fields stay. |
| Long pre-modifier: three or more 的 in one clause | B | – | Split into two clauses so the head noun comes early. Terms and fixed names stay. |
| Em dash —— | F | 0.80 / – | Above about 2 per 1,000, check each one: a dash that only delays a plain statement becomes the statement; a dash carrying an aside stays. Never add dashes. |
| Full-width semicolon ； | F | – | Split into sentences where nothing is lost; keep real parallel structure. |

Two patterns the scanner cannot see are still worth a reader's eye. Adjacent sentences with the same skeleton (same order, same commas, same ending), especially three in a row: break one of them up by merging, splitting or reordering. Personified metaphors for tools ("像一位不知疲倦的导师"): list them for the author, do not judge whether they fit, and change one only when the author asks.

## Not AI tone: do not change

The study tested these popular "AI tells" against matched human texts and found no difference or the reverse. The scanner does not count them, and a rewrite must not remove them.

- Ordinal headings (一、二、三, 第一/第二).
- Restatements with 这意味着 / 这表明.
- A sentence ending in a colon that introduces a list ("常见的情况有三种：").
- 首先 / 其次 / 最后 / 总之.
- Buzzword blacklists (赋能, 闭环, 抓手).
- Precise numbers, nominalisation, similes, rhetorical questions, vague quantifiers.
- Even or uneven sentence and paragraph length.

## Reporting limits

- A density above the human reference shows where to look. It is not a test of this article, and the report must not claim that the text was machine-written or which model wrote it.
- Report "no hits" markers briefly too, so the author sees what was checked.
- The scanner covers only patterns that a regular expression can find. Semantic problems (renaming the same thing with synonyms paragraph after paragraph, long chains of connective sentences) need a reader.

## Sources

The marker selection, the "not AI tone" list and the reference densities summarise the published research of the `lieflat-less-ai-tone` project by shiujan (<https://github.com/larashero3-dotcom/lieflat-less-ai-tone>, `RESEARCH.md`, read on 2026-12-22): a first round of 629 human and model articles and a second round of 270 same-topic, same-facts pairs. Only the findings are used here. The wording of this file and `scripts/ai_tone_scan.py` were written for HagiCode and contain no code or text from that project, whose current release is licensed CC BY-NC 4.0.
