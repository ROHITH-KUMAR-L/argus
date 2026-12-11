# Argus publication artifacts

- `argus_project_report.docx` — editable 30-page Experiential Learning Project Report, 2026–27.
- `argus_project_report.pdf` — 30-page PDF export.
- `argus_ieee_research_paper.docx` — editable IEEE-style paper.
- `argus_ieee_research_paper.pdf` — 8-page two-column PDF export.

The source pipeline is under `publication/`. Rebuild figures with:

```bash
uv run python -m publication.scripts.figures --root .
uv run python -m publication.report.build_report --root .
uv run python -m publication.paper.build_paper --root .
uv run python -m publication.scripts.verify_deliverables
```

Quantitative claims are generated from `evaluation/results/batch-2026-11-03`. A model endpoint was configured, but a new model-driven batch was not admitted because the hardened worker image could not be rebuilt after a pinned base-image download timeout; the status is preserved under `publication/data/model-evaluation/status.json`.
