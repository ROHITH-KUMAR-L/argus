---
name: Argus
description: A restrained visual system for inspecting task-scoped privilege confinement.
colors:
  paper: "#fff"
  surface: "#fafafa"
  ink: "#202020"
  muted: "#5d5d60"
  line: "#e2e2e3"
  accent: "#374d6b"
  tint: "#f0f2f5"
  graphite: "#242426"
  graphite-hover: "#3c3c40"
  disabled: "#e6e6e8"
  warning: "#78592b"
  danger: "#963e3e"
  approval-paper: "#faf8f4"
  approval-line: "#d9cfbd"
typography:
  display:
    fontFamily: "'Geist', sans-serif"
    fontSize: "clamp(40px, 4.05vw, 58px)"
    fontWeight: 500
    lineHeight: 1.13
    letterSpacing: "-.035em"
  headline:
    fontFamily: "'Geist', sans-serif"
    fontSize: "clamp(29px, 3vw, 40px)"
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: "-.025em"
  title:
    fontFamily: "'Geist', sans-serif"
    fontSize: "28px"
    fontWeight: 500
    lineHeight: 1.25
    letterSpacing: "-.025em"
  body:
    fontFamily: "'Geist', sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.75
    letterSpacing: "-.01em"
  label:
    fontFamily: "'Geist', sans-serif"
    fontSize: "13px"
    fontWeight: 500
    letterSpacing: "normal"
  control:
    fontFamily: "'Geist', sans-serif"
    fontSize: "14px"
    fontWeight: 500
  code:
    fontFamily: "ui-monospace, SFMono-Regular, Consolas, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.9
rounded:
  stage-control: "5px"
  field: "6px"
  control: "7px"
  panel: "8px"
  walkthrough-card: "11px"
  console: "12px"
spacing:
  gap-small: "8px"
  gap-label: "12px"
  gap-control: "16px"
  gap-content: "18px"
  gap-panel: "20px"
  inset-compact: "22px"
  gap-section: "24px"
  inset-panel: "28px"
  gap-layout: "30px"
  inset-walkthrough: "33px"
  gap-major: "40px"
components:
  button-primary:
    backgroundColor: "{colors.graphite}"
    textColor: "{colors.paper}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "13px 18px"
    height: "auto"
  button-primary-hover:
    backgroundColor: "{colors.graphite-hover}"
  button-secondary:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "13px 18px"
  button-disabled:
    backgroundColor: "{colors.disabled}"
    textColor: "{colors.muted}"
  field:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.field}"
    padding: "10px 12px"
  stage-selected:
    backgroundColor: "{colors.tint}"
    textColor: "{colors.accent}"
    rounded: "{rounded.stage-control}"
    padding: "8px 11px"
  walkthrough-card:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.walkthrough-card}"
    padding: "33px"
  disclosure:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "15px"
---

# Design System: Argus

## Overview

The approved visual direction is a white canvas, locally hosted Geist, graphite action controls and muted slate-blue selections/status. Neutral borders and soft shadows keep technical evidence legible without turning the interface into a hardware illustration. The pinned walkthrough is the selected landing expression, not a requirement for every screen.

This is a source-derived record, not a new design or a rendered-style audit. Authority: `PRODUCT.md`, the approved `docs/superpowers/specs/2026-12-16-pinned-walkthrough-design.md`, the approved `docs/superpowers/specs/2026-12-16-focused-inspector-design.md`, and `web/src/{index.css,App.css,Refinements.css,FocusedExecution.css,LandingPage.css,PipelineWalkthrough.tsx,LandingPage.tsx,ActionInspector.tsx,actionRecords.ts}`. Shared refinements load after the base application stylesheet; `FocusedExecution.css` loads after refinements and scopes itself to `.execution-page` to own the Execution type and layout cascade. No new creative metaphor is invented.

**Key Characteristics:**
- White, neutral and border-led.
- Graphite actions; restrained slate-blue state.
- One sans-serif family with distinct prose, control and metadata roles.
- Code typography reserved for code, paths and data.
- Explanations and evidence remain visibly distinct from live execution.

## Colors

### Primary

- **Slate-blue accent:** `accent` identifies selected stages, readiness, active navigation borders and focus.
- **Graphite actions:** `graphite` and `graphite-hover` distinguish enabled primary controls from informational accent treatments.
- **Slate wash:** `tint` marks selected planner choices and the current run without introducing another accent.

### Neutral

- **White canvas:** `paper` is the page, card and refined field background.
- **Quiet surface:** `surface` supports setup and explanatory areas.
- **Graphite text:** `ink` is the primary reading color; `muted` is supporting prose and metadata.
- **Neutral hairline:** `line` separates sections, cards, fields and table rows.
- **Disabled neutral:** `disabled` with `muted` labels identifies unavailable primary/secondary actions.

Warning and danger are semantic exceptions, not additional brand accents. `warning` marks caution/approval; `danger` marks denials and failures. Approval panels use `approval-paper` and `approval-line`.

**The State Is Not Permission Rule.** Accent styling never implies an operation was authorized or independently verified; preserve the textual status.

Legacy naming: `--green` aliases `--accent`; `--serif` aliases Geist. Neither name licenses a green palette or a serif face. Global text selection uses a separate pale slate (`#e1e6ed`).

## Typography

**Display and body font:** locally hosted Geist from `/fonts/geist-latin.woff2`, declared as a variable weight range (400–600), normal style, `font-display: swap`. Both `--sans` and the legacy `--serif` resolve to `'Geist', sans-serif`. Font synthesis is disabled. There is no external font request.

**Code font:** the system monospace stack in the frontmatter. Do not use it as the general interface voice.

### Hierarchy

- **Display:** the frontmatter role is the walkthrough heading; the intermediate layout fixes it at 44px, mobile at 34px/1.16. The approved desktop target is 54–58px; the implemented fluid rule can resolve smaller.
- **Headline:** evidence and closing headings use the fluid headline role.
- **Title:** walkthrough card titles use the title role; mobile reduces to 24px. General application section headings resolve to 25px/1.25; Baseline intro headings are 42px/1.15, tracking −.03em, and 34px on mobile. The Execution intro heading is 36px/1.2 (32px mobile).
- **Body:** walkthrough explanation uses the body role with a 43ch measure; mobile is 16px/1.65. Card explanation is 16px/1.6 (15px/1.55 mobile). Evidence/closing prose uses 1.75 leading with a 50ch measure. Application intro prose is 16px/1.7 with a 54ch measure (15px mobile). Execution owns a larger reading floor: prose, inputs and evidence copy are 18px/1.65, with inspector titles at 30px (28px mobile) and section headings at 22–26px.
- **Label/control:** field labels use the label role; primary/secondary buttons use the control role. Navigation is 14px desktop and 12px mobile. The wordmark is 21px/600, tracking −.025em (19px mobile). Execution inputs and buttons are 18px with a 52px minimum height.
- **Code/data:** walkthrough code uses the code role, reducing to 12px/1.7 on mobile. Stage numbers and landing evidence cells use tabular numerals. In Execution, timestamps, code, metadata and path rows are at least 16px; proposal facts use an 18px value beside a 16px label.

There is no single mathematical type scale; the built roles are purpose-specific.

**Observed legacy drift, not new tokens:** older rules still request weights 650, 680, 700 and 780 beyond the hosted range. Active navigation retains 650. Outside Execution, some timestamps/event metadata remain 9px, summaries and study metadata 10–11px, and descendant selectors retain the earlier compact summary sizes. These are existing exceptions elsewhere, not a recommended scale. In Execution, `FocusedExecution.css` deliberately overrides those compact rules; computed-size tests assert 18px prompts/prose and no visible evidence text below 16px at 1870/1440/935/390px.

## Layout

The global minimum page width is 320px. Application content is centered in a 1440px maximum width with `clamp(20px, 5vw, 76px)` horizontal insets. Landing content removes that maximum and uses percentage insets.

- **Navigation:** sticky topbar, 82px high; 70px at widths ≤700px. Persistent Project / Execution / Baseline links use a bottom-border active state. The supplementary status is hidden at ≤900px.
- **Landing:** story height 535vh; sticky panel height `calc(100svh - 82px)`, minimum 640px. The two-column grid is `.93fr 1.07fr`, with an 8% gap and 6% side insets. Cards occupy a 495px stage.
- **At ≤1000px:** landing gap becomes 5%, side insets 5%, card padding 25px and stage height 510px.
- **At ≤700px:** landing becomes a vertical layout with 26px top / 5% horizontal / 50px bottom padding. Story height is 550vh; sticky height subtracts 70px. Cards use 20px padding in a 360px stage. Stage controls become six compact bars, retaining accessible names. Evidence becomes one column.
- **Short desktop (width ≥701px, height ≤740px):** stage height 430px, card padding 23px and smaller surrounding margins.
- **Shared linear reading mode:** reduced-motion preference, width ≤360px at any height, width ≤700px with height ≤800px, or width ≥701px with height ≤560px removes pinning and stacks all six cards in normal flow, each with a 360px minimum height. The same media query controls JavaScript behavior and applies the static layout class; copy has a 700px maximum width.
- **Execution:** a page-wide workspace up to 1728px with 4% side insets (5% mobile) and a Task setup / Run evidence switch. Task setup is a centered 980px quiet-surface card (28–32px insets, 22px mobile). Run evidence places the 360px action list beside the inspector pane with a 40px gap; at ≥1600px the list is 400px with a 48px gap, and at ≤1100px it is 300px with a 24px gap. At ≤900px the list stacks above the inspector; selecting a record scrolls the pane below the sticky header. The inspector pane has 32px insets (22px mobile) and a 600px minimum height on wide screens. Run metadata and artifacts sit behind a disclosure below the inspector.
- **Evidence/history:** horizontally scrollable table wrappers preserve data columns. Study table minimum width is 780px; category/scenario tables are 700px; general history tables are 650px. Landing evidence explicitly removes the table minimum and wraps cells.

Spacing values in the frontmatter are observed recurring distances, not CSS custom properties or a mandatory uniform grid. Small labels use 8–12px separations; controls/content use 16–24px; panel insets are 22–33px; major section gaps reach 40–44px. Landing evidence uses 75px vertical padding (45px mobile).

The old 680px breakpoint remains for intro/footer/table-control arrangements beneath the newer 700px breakpoint. Do not mistake it for the only mobile threshold.

## Elevation & Depth

Most surfaces are flat: white/near-white fills, neutral 1px borders and section dividers establish hierarchy. The walkthrough card is the deliberate exception, with a soft neutral shadow (`0 18px 46px -32px #00000028`) and a 1500px perspective stage. There is no general elevated-card shadow scale.

The walkthrough follows real scroll position, without intercepting scroll. A single requestAnimationFrame loop uses exponential smoothing (`1 - exp(-12 × dt)`, dt capped at .05s), then smoothstep interpolation for position, rotation, depth, opacity and scale. The spread reaches −90/+75px vertical travel, −80px depth, 38/−22deg X rotation, ±5deg Y rotation and .92 scale. Offscreen work pauses through IntersectionObserver; listeners, observer and pending frames are cleaned up.

Animated stage selection scrolls smoothly to a chapter. Both scroll measurement and chapter navigation account for the computed sticky-header inset, keeping the final card below the navbar.

In shared linear mode, animation transforms, opacity and stacking overrides are cleared, animation work stops, and all six cards are exposed to assistive technology. Stage selection updates the chapter/pressed state and uses `scrollIntoView({ block: 'center', behavior: 'instant' })`. The existing disclosure chevron rotates over 150ms with `ease`. Primary-button hover is an immediate color change, not a timed animation.

## Shapes

Controls and panels use gently curved rectangles: the frontmatter records the actual radii, from compact stage controls through fields/buttons to larger walkthrough and console containers. Code blocks use the control radius; stage number badges use the field radius. Borders are 1px; active navigation has a 2px bottom border. Readiness dots are circular.

The larger console clips its contents to its rounded boundary. The pinned stage clips animated cards; static/reduced layouts remove that clipping. Compact mobile stage controls use a smaller 3px radius.

## Components

### Buttons

Graphite primary controls have white text, 13px 18px padding and a 44px minimum height. Hover changes the fill without changing the graphite border. Secondary controls are white with a neutral border and ink text; no separate secondary hover fill is implemented. Both disabled variants use neutral fill/border, muted text, full opacity and a not-allowed cursor. Generic disabled buttons still use .48 opacity.

Text actions are unfilled, ink-colored and medium weight, with underline on hover; normal padding is 8px 0. Landing text actions are 14px, reducing to 13px on mobile. Landing primary controls also reduce their padding on mobile.

Shared focus styling uses a 3px accent outline offset by 4px on buttons, links, summaries and most fields. Preserve the visible focus treatment.

### Inputs / Fields

Selects and text inputs are white, neutral-bordered, with 10px 12px padding, 44px minimum height and 15px type. Selects retain native appearance. Planner choices use a neutral border and 6px corners, 62px minimum height and 9px 12px padding; selection adds accent border and slate wash.

**Resolved textarea exception:** the more-specific prompt-field rule keeps its textarea square, near-white and 12px/1.55, with 118px minimum height and vertical resizing. Its focus remains the older 2px accent outline with 2px offset. The generic refinement does not override those properties. This is legacy drift, not the canonical field treatment.

### Navigation

The shared navigation is typographic, not pill-based. Muted links become ink with a slate-blue bottom border when active. Keep route labels and browser-navigation behavior; do not use status color alone to convey the selected page.

### Cards / Containers

Walkthrough cards are white with neutral borders, the single soft shadow and frontmatter insets/radius. Each contains metadata, a title, a bordered preformatted code/data block, explicit status, explanatory note and separated footer. The code block uses a local near-white fill (`#f8f8f8`), local hairline (`#e8e8e9`) and cool graphite text (`#41444c`); these local values are not global palette roles.

The Execution workspace uses a quiet-surface setup card and a white inspector pane, not floating cards. The result banner uses a slate-wash tint with a neutral-blue border; approval panels retain a warm semantic tint. Current history rows use slate wash. Action selector rows are bordered white rectangles; the selected row uses slate wash and an accent border.

### Stage controls / Status

Stage buttons use 12px regular Geist, neutral borders, white fill and a 36px minimum height. Selected state uses accent border/text and tint fill. At mobile sizes their labels become visually hidden by zero font size and the controls become 28px-high bars; accessible button names remain. Status text uses accent or danger with an accompanying icon/label.

### Disclosures / Evidence

Prompt and execution-guide disclosures use white fill, neutral borders, control corners and 18px/1.65 text inside Execution (15px padding); summaries remain button-like and 18px. Effective prompt/context stays attached to the selected run, not an unrelated draft. Baseline and history tables remain real data tables; illustrative walkthrough statuses never substitute for actual run outcomes.

The Execution action inspector keeps honesty visible: a proposal expresses intent only, authorization labels the Rust authority decision, worker output reports the confined worker result, and verification is claimed only when a recorded independent check passes. An **Enforcement** section surfaces confinement denials on the record itself (event, enforcement layer, reason, resource and message) instead of hiding them in raw JSON; confinement setup failure, authority denial, kernel denial and worker failure use distinct state wording. Unmatched approval, cancellation, rejection and unknown events remain visible as their own records, while routine lifecycle telemetry stays in Raw audit events. Each record lists its attached events; the Raw audit events view shows every original event JSON verbatim. A proposal displays its reason and readable fields first, with the full JSON behind a disclosure. Worker output is shown as recorded, including empty-excerpt notices. Narrow-width selection measures the sticky topbar and scrolls the focused pane below it.

Remaining specificity drift elsewhere includes the stronger result-failure selector retaining the danger color as intended, and older run-summary selectors retaining dense sizes outside Execution. Do not silently normalize those areas while documenting.

## Do's and Don'ts

### Do:
- **Do** preserve locally hosted Geist and distinguish prose, controls, metadata and actual code.
- **Do** use graphite for primary actions and slate-blue for state/focus.
- **Do** retain explicit illustration labels, evidence limits and authorization/verification distinctions.
- **Do** retain keyboard-accessible stage controls and the reduced-motion reading layout.
- **Do** check selector specificity before assuming a refinement changes a legacy component.
- **Do** keep Execution evidence at the 18px prose / 16px metadata floor, including real run details, raw audit entries and long code.

### Don't:
- **Don't** reintroduce a green theme, violet glow, hardware models or laptop imagery.
- **Don't** promote legacy font weights, tiny metadata or square prompt textareas into the recommended system.
- **Don't** treat scroll-linked cards as the mandatory composition for application or study pages.
- **Don't** replace actual API-backed results with illustrative completion data.
- **Don't** silently rewrite unrelated source to eliminate documented drift.
- **Don't** present raw JSON dumps as the primary reading surface when a readable fact list preserves the same evidence.
