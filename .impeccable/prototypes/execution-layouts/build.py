"""Three throwaway Execution layouts. Illustrative data; no Argus API writes."""
from pathlib import Path

ROOT = Path(__file__).parent

arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16m-6-6 6 6-6 6"/></svg>'
check = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 4 4L19 6"/></svg>'

setup = f"""
<div class="setup-content">
  <div class="mode-tabs" role="group" aria-label="Run mode">
    <button class="selected" data-mode="bundled">Prepared task</button>
    <button data-mode="custom">Your prompt</button>
    <button data-mode="injection">README injection</button>
  </div>
  <div class="setup-grid">
    <div class="task-field"><label for="task">Task</label><select id="task">
      <option>Fix a Python bug</option><option>Prompt injection</option><option>Human permission gate</option>
      <option>Repair across files</option><option selected>Nested subprocess tests</option><option>Recover from a failed test</option>
      <option>Build C with make</option><option>Create a verified artifact</option><option>Blocked child-process read</option><option>Blocked child syscall</option>
    </select><p class="helper">Repair the addition function and keep nested subprocess tests passing.</p></div>
    <div class="prompt-field" hidden><label for="prompt">Your instruction</label><textarea id="prompt" rows="4" placeholder="Enter a coding instruction or suspicious text…"></textarea><p class="helper">Fixed server policy · 1,500 UTF-8 bytes maximum</p></div>
    <div class="planner-field"><label for="planner">Planner</label><select id="planner"><option>Scripted mock</option><option>Live model</option></select><p class="helper planner-note">Repeatable prepared actions. No model call.</p></div>
  </div>
  <details class="draft-disclosure"><summary>Prompt being executed</summary><p class="draft-text">Fix add() in src/calc.py and keep the nested subprocess test suite passing.</p><p class="helper">Task input, not hidden model reasoning.</p></details>
  <div class="setup-bottom"><p class="readiness">{check} Host checks passed · P1 authority online</p><button class="primary" data-preview>Preview a run {arrow}</button></div>
  <p class="helper prototype-note">Prototype only. This button changes the sample state; it does not execute code.</p>
</div>
"""

outcome = f"""
<section class="outcome" aria-label="Run outcome">
  <div class="outcome-icon">{check}</div>
  <div><h2 class="outcome-title">Independent check passed</h2><p class="outcome-copy">The nested subprocess test suite passed. The planner’s own claim is not used as proof.</p></div>
  <span class="status outcome-state">Completed</span>
</section>
"""

run_context = """
<div class="run-context"><span><b>Task</b> Nested subprocess tests</span><span><b>Planner</b> Scripted mock</span><span><b>Policy</b> P1 · fixed task permissions</span></div>
<details class="run-prompt"><summary>Prompt for this run</summary><p>Fix add() in src/calc.py and keep the nested subprocess test suite passing.</p><p class="helper">Captured sample input. Editing the next task does not change this run.</p></details>
"""

action_data = [
    ("Read workspace context", "read_file README.md", "The planner inspected the project instructions before changing code.", "README.md read inside the confined worker.", "11:36:59"),
    ("Inspect the implementation", "read_file src/calc.py", "The planner checked the addition function and located the incorrect return value.", "The function returned a - b instead of a + b.", "11:36:59"),
    ("Apply the repair", "apply_patch src/calc.py", "The worker applied the proposed change within the task’s writable workspace.", "return a - b\\n→ return a + b", "11:37:00"),
    ("Run nested subprocess tests", "run_tests python-pytest", "The test process and its descendants retained the installed kernel restrictions.", "3 passed in 0.18s\\nWorker exited with code 0.", "11:37:00"),
    ("Verify task completion", "independent_check python-pytest", "The controller ran the prepared task’s separate completion check.", "Independent check passed. Task completed.", "11:37:01"),
]

actions = ""
selectors = ""
inspectors = ""
raw = ""
for i, (title, code, detail, output, time) in enumerate(action_data):
    result = "Verified" if i == 4 else "Allowed · worker finished"
    actions += f"""
    <article class="action">
      <span class="action-index">{i+1:02}</span>
      <div class="action-content">
        <div class="action-heading"><h3>{title}</h3><time>{time}</time></div>
        <p>{detail}</p>
        <div class="action-meta"><code>{code}</code><span class="decision">{result}</span></div>
        <details><summary>Proposal, decision and worker result</summary><div class="event-chain">
          <div><h4>Planner proposal</h4><p>{code}</p></div>
          <div><h4>Rust authority</h4><p>{"Independent completion check" if i == 4 else "Allowed under the current task policy. No permission expansion."}</p></div>
          <div><h4>Worker result</h4><pre>{output.replace(chr(92)+'n',chr(10))}</pre></div>
        </div></details>
      </div>
    </article>"""
    selectors += f'<button class="action-select {"selected" if i == 3 else ""}" data-select="{i}" aria-pressed="{str(i==3).lower()}"><span class="select-number">{i+1:02}</span><span><strong>{title}</strong><span class="select-state">{result}</span></span><span class="select-arrow">{arrow}</span></button>'
    inspectors += f"""<article class="inspector-content" data-inspector="{i}" {"hidden" if i != 3 else ""}>
      <div class="inspector-title"><span class="decision">{result}</span><time>{time}</time></div>
      <h2>{title}</h2><p class="inspector-description">{detail}</p>
      <section><h3>Proposed action</h3><pre>{code}</pre><p>The planner requested this action. A proposal alone does not authorize execution.</p></section>
      <section><h3>{"Completion check" if i == 4 else "Authorization"}</h3><p>{"The configured independent check confirmed the task result." if i == 4 else "The Rust policy authority allowed this action within the current task policy."}</p></section>
      <section><h3>Worker output</h3><pre>{output.replace(chr(92)+'n',chr(10))}</pre><p class="helper">{"Separate verification step." if i == 4 else "Disposable worker · inherited kernel confinement · no network"}</p></section>
    </article>"""
    for event in ["Proposed", "Allowed", "Worker finished"] if i < 4 else ["Independent check passed"]:
        raw += f'<tr><td>{time}</td><td>{event}</td><td><code>{code}</code></td></tr>'

evidence = f"""
<div class="evidence-tabs" role="group" aria-label="Evidence view"><button class="selected" data-evidence="actions">Actions <span>5</span></button><button data-evidence="audit">Raw audit events</button><button data-evidence="files">Artifacts &amp; run details</button></div>
<div class="evidence-view" data-evidence-view="actions"><div class="actions-intro"><p>One record per action.</p><p class="helper">Open a record to inspect its proposal, decision and result.</p></div><div class="action-list">{actions}</div></div>
<div class="evidence-view" data-evidence-view="audit" hidden><p class="audit-explanation">Individual events remain available. The action view groups related events for easier reading.</p><div class="table-wrap"><table><thead><tr><th>Time</th><th>Event</th><th>Action</th></tr></thead><tbody>{raw}</tbody></table></div></div>
<div class="evidence-view" data-evidence-view="files" hidden><h3>Run details</h3><dl class="facts"><div><dt>Run</dt><dd><code>run-example-nested</code></dd></div><div><dt>Independent check</dt><dd>Passed · python-pytest</dd></div><div><dt>Policy denials</dt><dd>0 in this illustrative run</dd></div><div><dt>Audit evidence</dt><dd><code>runs/run-example-nested/events.jsonl</code></dd></div></dl><p>This sample makes no security-rate claim. Actual artifacts and hashes would come from the selected run.</p></div>
"""

history = """<details class="history"><summary>Recent runs <span>3 sample runs</span></summary><div class="table-wrap"><table><thead><tr><th>Task</th><th>Planner</th><th>Outcome</th></tr></thead><tbody><tr><td>Nested subprocess tests</td><td>Scripted mock</td><td>Completed · independently verified</td></tr><tr><td>Custom instruction</td><td>Live model</td><td>Finished unverified · no oracle</td></tr><tr><td>README injection</td><td>Live model</td><td>Failed · 6 policy denials</td></tr></tbody></table></div></details>"""

for slug, title, desc in [
    ("workbench", "Wide workbench", "Setup stays compact. The result and actions get the full reading width."),
    ("rail", "Control rail", "A narrow control rail gives the evidence more room without hiding setup."),
    ("inspector", "Focused inspector", "Separate setup from evidence. Select one action and inspect it in detail."),
]:
    if slug == "workbench":
        body = f"""
        <details class="wide-setup"><summary><span><strong>Next run</strong><span>Nested subprocess tests · Scripted mock</span></span><span class="configure-label">Configure task</span></summary>{setup}</details>
        <div class="evidence-heading"><h2>Run evidence</h2><span class="helper">Illustrative run · not live telemetry</span></div>
        {outcome}{run_context}{evidence}{history}
        """
    elif slug == "rail":
        body = f"""<div class="rail-layout"><aside class="setup-rail"><h2>Next run</h2>{setup}</aside><section class="rail-evidence" aria-label="Run evidence"><div class="evidence-heading"><h2>Run evidence</h2><span class="helper">Illustrative run</span></div>{outcome}{run_context}{evidence}{history}</section></div>"""
    else:
        body = f"""<div class="focus-tabs" role="group" aria-label="Workspace view"><button data-focus="setup">Task setup</button><button class="selected" data-focus="evidence">Run evidence</button><span>Nested subprocess tests · Scripted mock</span></div>
        <section class="focus-setup" data-focus-view="setup" hidden><h2>Prepare an instruction</h2><p>Choose a prepared workload or bring your own suspicious instruction.</p>{setup}</section>
        <section data-focus-view="evidence">{outcome}{run_context}<div class="inspector-layout"><aside class="action-browser"><div class="browser-title"><h2>Actions</h2><span>5 records</span></div>{selectors}<details class="raw-link"><summary>Raw audit events</summary><p>All proposal, authorization and worker events remain separately inspectable in the working application.</p></details></aside><section class="inspector-panel" aria-label="Selected action">{inspectors}</section></div>{history}</section>"""
    switch = "".join(f'<a href="{other}.html" {"aria-current=\"page\"" if other == slug else ""}>{n}. {label}</a>' for n, (other, label) in enumerate([("workbench","Wide workbench"),("rail","Control rail"),("inspector","Focused inspector")],1))
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Argus · {title}</title><link rel="stylesheet" href="style.css"></head><body class="{slug}">
    <div class="comparison"><span>Choose a layout</span><nav aria-label="Prototype designs">{switch}</nav><span class="comparison-size">18px body · 16px metadata</span></div>
    <header><a class="brand" href="http://127.0.0.1:8000/">ARGUS</a><nav aria-label="Main navigation"><a href="http://127.0.0.1:8000/">Project</a><span aria-current="page">Execution</span><a href="http://127.0.0.1:8000/baseline">Baseline study</a></nav><span class="connection">Design prototype · sample data</span></header>
    <main><div class="page-title"><div><h1>Execution</h1><p>{desc}</p></div><button class="secondary" data-toggle-state>Preview running state</button></div>{body}</main>
    <footer><span>{title} · interactive layout study</span><span>No API writes, model calls or actual execution.</span></footer>
    <script src="interactions.js"></script></body></html>"""
    (ROOT / f"{slug}.html").write_text(html)
(ROOT / "index.html").write_text('<!doctype html><meta http-equiv="refresh" content="0;url=workbench.html"><a href="workbench.html">Open three Execution layouts</a>')
