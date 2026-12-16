# Local patches

This folder is a copy of `pbakaus/impeccable`, path `.agents/skills/impeccable`, at ref `637e3adaa1adc72a38bbb80c82e1f200f239ceec` (version 4.13.16). The files listed below differ from that upstream ref. Every other upstream file is kept byte-for-byte.

## Patched upstream files

Each patched file gets a short gate paragraph that points to `reference/data-preview.md`. The paragraph sits before a fixed step, so the command shows an SVG preview and asks Ask User Question before it acts. `audit` and `critique` show the preview inside their report and ask their follow-up question there.

- `reference/extract.md`: gate before Step 4.
- `reference/document.md`: gate before Step 3 of Scan mode. Seed mode has no preview.
- `reference/optimize.md`: gate before Optimization Strategy.
- `reference/audit.md`: preview after the Audit Health Score table. The closing follow-up prose is replaced with an Ask User Question choice.
- `reference/critique.md`: preview after the Design Health Score. "Ask the User" uses Ask User Question. Its existing rules are kept.
- `reference/overdrive.md`: direction-comparison preview before the pick, drawn as one in-context SVG of the surface with a labelled panel per direction. Stop is added as an option.
- `reference/bolder.md`: gate before The amplification. The gate paragraph draws the one planned move in place on the surface.
- `reference/quieter.md`: gate before Refine the Design. The gate paragraph places current and planned intensity as labelled marks on the in-context drawing of the surface.
- `reference/colorize.md`: gate before Apply at system scale.
- `reference/animate.md`: gate before Choose material by meaning. The gate paragraph places the motion timeline as an annotation on the in-context drawing of the moving element.
- `reference/delight.md`: gate before Build for the emotional moment.
- `reference/typeset.md`: gate before Apply. The gate paragraph places the stepped type-scale bars as an annotation on the in-context drawing.
- `reference/layout.md`: gate before Apply. The gate paragraph places the stepped spacing bars as an annotation on the in-context drawing.
- `reference/distill.md`: gate before Simplify the Design. The gate paragraph places the removal-and-merge bars as an annotation on the in-context drawing.

- `scripts/impeccable.cmd`: stored with CRLF line endings, as a Windows launcher should be; upstream stores LF. Recorded in `patches/impeccable/crlf.txt`.

## Added files

- `reference/data-preview.md`: the shared rules for the preview gate. Which commands it covers, the values each preview may show, what the one SVG depicts for data and interface-changing commands, how to draw it, and how the confirmation works.
- `LOCAL-PATCHES.md`: this file.
- `LICENSE` and `NOTICE.md`: upstream license and notice, carried over unchanged, as listed in the repository README.

## Reapplying after a re-vendor

The edits are recorded in `patches/impeccable/` (see the repository README, "Local patches") and replayed by the tool:

1. `python3 scripts/built_in_skills.py update impeccable --dry-run`, then without `--dry-run`.
2. When a patch no longer applies, run `update impeccable --no-patches`, redo the gate paragraphs in the files listed above against the new upstream text (a three-way merge of old upstream, this folder and new upstream finds most of them), put `reference/data-preview.md`, `LICENSE` and `NOTICE.md` back, write the new hash with `hash impeccable` into the lock, and run `capture-patches impeccable`.
3. Update the file list above to match the new diff, then run `verify`.
