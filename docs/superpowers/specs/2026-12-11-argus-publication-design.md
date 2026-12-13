# Argus Publication Package — Design Specification

## Intent

Produce an academically credible publication package for the Argus project:

- a 30-page **Experiential Learning Project Report, 2026–27**, following the supplied reference report's formal structure; and
- an 8-page IEEE-style, two-column research paper suitable for conference submission review.

Each deliverable will be exported as both editable DOCX and PDF.

## Goals

- Represent the four student authors, RV College of Engineering, guide, academic year, and provisional institutional email addresses supplied by the team.
- Explain Argus's task-scoped policy, monotonic privilege ratchet, Rust authority, Landlock, seccomp-BPF, Docker boundary, subprocess supervision, audit evidence, and evaluation harness.
- Include architecture, data-flow, trust-boundary, privilege-state, subprocess-inheritance, and evaluation-workflow figures.
- Include visually polished, data-derived charts for attack outcomes, legitimate utility, false denials, latency/overhead, and baseline comparisons.
- Use measured repository evidence and any new model-driven runs that can be executed from the configured endpoint.
- Keep claims appropriately bounded and trace every headline number to raw result records.

## Non-goals and anti-goals

- Do not invent experimental values, author credentials, conference acceptance, or institutional approvals.
- Do not present distinct attack-generation procedures as one undifferentiated metric. The methodology will state the provenance concisely and the result tables will use precise labels.
- Do not use decorative 3D charts, distorted axes, unexplained composite scores, or visual effects that obscure comparison.
- Do not expose API keys or copy `.env` secrets into documents, logs, figures, or committed files.

## Authors and academic details

- Rahul A S — 1RV24CS215 — `rahulas.cs24@rvce.edu.in`
- Rohith Kumar L — 1RV24CS233 — `rohithkumarl.cs24@rvce.edu.in`
- Shreesha S Koushik — 1RV24CD048 — `shreeshaskoushik.cd24@rvce.edu.in`
- Srijan Kumar G S — 1RV24CI125 — `srijankumargs.ci24@rvce.edu.in`
- Guide: Dr. Sowmyarani C N, Professor, Department of Computer Science and Engineering

These email addresses are provisional placeholders and will be visibly marked as such only if the document convention requires it; they will not be verified or used for external submission.

## Approaches considered

1. **Reference-faithful academic package (selected):** preserve the supplied report's formal front matter, certificate, acknowledgement, contents, chapters, appendices, and figure/table lists; use a distinct IEEE two-column paper layout. Best match to the request and reference material.
2. **Conference-first package:** optimize both documents around IEEE paper conventions. Stronger paper fit, but insufficiently faithful to the supplied project-report template.
3. **Visual showcase package:** maximize infographic space and presentation styling. More eye-catching, but weaker academic conformity and less room for reproducible technical detail.

Approach 1 is selected because it satisfies both deliverable types without sacrificing evidence or readability.

## Evidence and evaluation plan

1. Inspect existing Argus source documents, raw batch records, run metadata, metrics, and figures.
2. Safely inspect `.env` for presence/configuration without printing secrets. If a usable model endpoint is configured, run a bounded, reproducible model-driven evaluation in the disposable hardened environment, preserving the repository's safety requirements.
3. Retain the existing verified benchmark as the baseline evidence and add new records only with configuration, model identity, seed, scenario corpus, and run provenance.
4. Compute counts, percentages, Wilson intervals where appropriate, latency distributions, false-denial rates, and overhead comparisons from raw records.
5. Explicitly identify evaluation provenance in methodology and captions. Attack-source distinctions may be concise, but cannot be omitted where they affect interpretation.

## Document architecture

### 30-page report

Front matter: title page, certificate, acknowledgement, abstract, contents, list of figures/tables.

Main sections: introduction and motivation; problem definition; background and related work; objectives and requirements; threat model; system architecture; policy and privilege ratchet; kernel confinement and subprocess supervision; implementation; experimental methodology; results; deployment and reproducibility; limitations; conclusion and future work; references; appendices containing policies, test matrix, and evidence guide.

Pagination will be adjusted after PDF export so the final report is exactly 30 pages including front matter and references.

### 8-page IEEE paper

Two-column format: title/authors/emails/affiliation, abstract, index terms, introduction, related work, problem formulation, system design, implementation, experimental methodology, results and discussion, limitations, conclusion, references.

Pagination will be adjusted after export so the final paper is exactly 8 pages including references.

## Visual design system

- A restrained navy/teal/orange palette with a neutral paper background.
- Vector diagrams with consistent line weights, node shapes, labels, and captions.
- Charts with direct labels, confidence intervals, accessible contrast, and no unnecessary ornament.
- A consistent figure numbering system shared with the text; every figure will have a source/evidence note where useful.
- Architecture figures use layered trust boundaries; quantitative figures use small multiples or aligned comparison panels rather than overloaded single charts.

## Deliverables

- `artifacts/argus_project_report.docx`
- `artifacts/argus_project_report.pdf`
- `artifacts/argus_ieee_research_paper.docx`
- `artifacts/argus_ieee_research_paper.pdf`
- Supporting editable figure assets and a provenance manifest, if useful for revision.

## Remaining builder decisions

The builder may choose the document-generation implementation (for example, Pandoc/LaTeX/docx generation or a Python document pipeline) based on available tools, provided that DOCX editability, PDF pagination, embedded graphics, and reproducibility are preserved. The builder may also choose the exact conference-neutral IEEE typography while retaining the requested two-column structure.
