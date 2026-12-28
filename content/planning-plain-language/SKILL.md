---
name: planning-plain-language
description: Planning direction for HagiCode proposals (plain-language). Injected by the HagiCode server during proposal generation (由 HagiCode 服务端在提案生成时注入，不要单独调用). Do not invoke this skill on its own.
---

- Plain language: explain new or internal terms where the reader first meets them. Typical outputs: a short glossary in the proposal.

### `plain-language` direction
If enabled, write `proposal.md` for a reader who knows the product but not this area of the code, and add a `Terms` section.
- List each abbreviation, internal name or new concept the proposal relies on, with one sentence saying what it means here and one concrete example when the sentence alone is not enough.
- Prefer the plain word in the text when it says the same thing; a term that is avoided needs no entry.
- Leave out terms the project's own documents already use everywhere.
**Example Terms Table**:
| Term | What it means here | Example |
|------|--------------------|---------|
|      |                    |         |
