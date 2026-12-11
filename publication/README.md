# Argus publication pipeline

This directory contains the reproducible manifest, metrics, figures, and document builders for the Argus project report and IEEE-style paper. The primary evidence source is the verified 153-run batch under `evaluation/results/batch-2026-11-03`.

Run `uv run python -m publication.scripts.verify_deliverables` after rebuilding. The pipeline never reads or emits secret values from `.env`.
