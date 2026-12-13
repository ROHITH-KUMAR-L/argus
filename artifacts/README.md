# Argus publication artifacts

- `argus_project_report.docx` — rewritten, editable reference-style Experiential
  Learning Project Report, 2026–27; Roman front matter and Arabic body numbering.
- `argus_project_report.pdf` — verified 30-page A4 report, including cover,
  certificate, acknowledgement, abstract, contents, figure/table lists, chapters,
  references, and appendix. About 9,100 source words, eight figures, ten tables.
- `argus_project_report.layout.json` — measured contents/figure/table page references.
- `argus_ieee_research_paper.docx` — rewritten, editable reference-style paper;
  continuous columns, not seven manual breaks. Word pagination is renderer-dependent.
- `argus_ieee_research_paper.pdf` — verified 8-page, two-column paper; rewritten
  2026-12-13 with approximately 5,700 manuscript words, ten discussed related
  works, twelve references, four tables, an algorithm, equations, and five figures.

The source pipeline is under `publication/`. Rebuild figures with:

```bash
uv run python -m publication.scripts.figures --root .
uv run python -m publication.paper.figures
uv run python -m publication.report.figures
uv run python -m publication.report.build_report --root .
uv run python -m publication.paper.build_paper --root .
uv run python -m publication.scripts.verify_deliverables
```

Quantitative claims use `evaluation/results/batch-2026-11-03`. The paper's figure
builder recomputes the aggregates from raw JSONL records and checks agreement with
the retained metrics before exporting. No new model-driven batch is claimed.
The separate step-up workload, repeated-trial dependence, and external-work
comparisons are explained explicitly rather than hidden in aggregate scores.

Both report and paper have been rewritten in their respective reference styles.
The DOCX files remain editable; the PDF exports are the independently checked
30-page and 8-page layouts. No presentation has been redesigned.
