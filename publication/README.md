# Argus publication pipeline

The research paper was rewritten on 2026-12-13. Its source is
`publication/paper/manuscript.md`, shared by the PDF and editable DOCX exporters.
It follows the supplied research-paper reference: full-width title and four
author blocks, Times-like serif text, two flowing columns, Roman-numbered
sections, lettered subsections, numbered citations, and captioned tables/figures.
There are no artificial paper page breaks, discarded overflow lines, banners,
or absolute-positioned figures.

## Build

Use the repository's Python 3.12 environment:

```bash
uv sync
uv pip install -r publication/requirements.txt
uv run python -m publication.paper.figures
uv run python -m publication.paper.build_paper
uv run pytest publication/tests -q
uv run python -m publication.scripts.verify_deliverables
```

PDF typography uses the installed Liberation Serif family at
`/usr/share/fonts/liberation/` and Noto Sans Math at
`/usr/share/fonts/noto/NotoSansMath-Regular.ttf`. The mathematics face is required
because the serif face lacks the subset symbol in the ratchet invariant. DOCX
uses editable Times New Roman paragraphs and continuous one-column/two-column
sections; its pagination depends on the Word-compatible renderer and installed
fonts. The PDF is the verified eight-page layout.

## Content and evidence

The primary evidence is `evaluation/results/batch-2026-11-03`. Paper figure
generation recomputes `evaluation.metrics.compute(runs.jsonl)` and requires exact
agreement with `metrics.json` before using the measurements. Performance
measurements come from `perf.json`. No new model-driven trial is claimed.

The manuscript includes ten discussed related works, twelve references, four
tables, a dispatch algorithm, formal policy/metric definitions, implementation
parameters, explicit test counts, five diagrams/charts, comparative results,
limitations, and reproducibility guidance.

The 21/21 ordinary completion figure excludes the separate too-narrow-policy
scenario. All-eight-scenario counts and the step-up behavior are shown separately.
Trial-level intervals are not treated as proof of independence across repeated
fixtures. Progent is explicitly credited for the monotonic privilege principle.

## Verification and scope

Checks cover manuscript depth, complete paragraph preservation in the PDF,
substantive text in both columns of every page, figure/text non-overlap, font
glyph coverage, source-data agreement, decompressed-DOCX secret scanning, and
embedded images. Visual inspection is still required; numerical page counts do
not establish design quality.

The project-report generator remains separate under `publication/report/`.
This paper revision does not claim to have redesigned the report or a slide deck.
