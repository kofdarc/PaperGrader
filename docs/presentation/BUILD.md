# Rebuilding the final presentation

`deck.json` is the source. Both files below are generated from it; edit `deck.json`, never the binaries.

| Output | Command (run from the repository root) | Python |
| --- | --- | --- |
| `PaperRanker_final_presentation.pdf` | `python -E docs/presentation/builder/scripts/build_deck.py docs/presentation/deck.json -o docs/presentation/PaperRanker_final_presentation.pdf` | needs matplotlib, reportlab and **pypdf below 7** (pypdf 7 removed a call the builder uses) |
| `PaperRanker_final_presentation.pptx` | `python scripts/build_presentation_pptx.py` | needs python-pptx; also copies each slide's section of `speaker_notes.md` into the notes pane |

- `builder/` is a copy of the john-slides deck builder that made the PDF: `scripts/build_deck.py`,
  `scripts/lint_deck.py`, `assets/theme.json`, and the Urbanist and Plus Jakarta Sans fonts with their SIL Open
  Font Licence files. `rules.md` and `spec.md` describe the house rules and the `deck.json` format. The build
  lints the spec and stops on overflowing text or overlapping chart labels instead of writing a broken PDF.
- The PPTX names the same fonts; PowerPoint substitutes a default font where they are not installed, which
  changes line breaks but no content. The PDF is the reference if the two ever differ.
- `PaperRanker_instructor_deck.pptx` is an older, separate deck; neither command touches it.
- Check after a rebuild: every slide title in `deck.json` appears on the same page of the PDF and the same slide
  of the PPTX, and no `[DATA NEEDED` text remains.
