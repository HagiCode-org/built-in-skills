---
name: planning-mermaid-rules
description: Shared Mermaid authoring rules for HagiCode planning directions. Included by the server into the flowchart, architecture and sequence directions (由 HagiCode 服务端注入，不要单独调用). Do not invoke this skill on its own.
---

**Mermaid authoring and accuracy rules** (apply to every diagram in this proposal):
- Type: use a flowchart for steps and data flow, a sequence diagram for ordered calls between parties, a state diagram for lifecycle or status changes, and an ER diagram for data-model changes. Draw a diagram only when it clarifies the proposal.
- Syntax: quote any label that contains special characters such as brackets, parentheses, colons, slashes or quotes. Labels are plain text with no HTML. Keep each diagram to about 15 nodes and split a larger one.
- Theme: do not set a theme, `%%{init}`, `style` or `classDef` colours. The application themes every diagram from its own tokens.
- Language: write labels in the language of the proposal content. Keep identifiers, file paths and protocol literals such as `POST /api/auth/login` unchanged.
- Names: use the same names as the code change table and the specs. Mark a component that does not exist yet with `(new)` in its label.
- Caption: give each diagram a one-line caption that says what it asserts and which section it supports.
