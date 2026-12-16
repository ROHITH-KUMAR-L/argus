import { useMemo, useRef, useState } from 'react'
import { buildActionRecords, denialTypes, proposalFor, recordResource, recordState, recordTitle } from './actionRecords'
import type { InspectorEvent } from './actionRecords'

function time(value?: string) {
  if (!value) return 'Time not recorded'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleTimeString()
}

function isoTime(value?: string) {
  if (!value) return undefined
  return Number.isNaN(new Date(value).getTime()) ? undefined : value
}

function readable(value?: string | null) {
  return value?.replaceAll('_', ' ').toLowerCase() || 'Not recorded'
}

function reasonOf(proposal?: Record<string, unknown>) {
  const reason = proposal?.reason
  return typeof reason === 'string' && reason.trim() ? reason : undefined
}

const technicalFields = new Set(['type', 'reason', 'digest', 'sha256', 'length', 'offset'])
function proposalFacts(proposal?: Record<string, unknown>) {
  if (!proposal) return []
  return Object.entries(proposal).flatMap(([key, value]) => {
    if (technicalFields.has(key)) return []
    if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') return [[key, String(value)] as const]
    return []
  })
}

function fieldLabel(key: string) {
  return key.replaceAll('_', ' ')
}

const terminalTypes = ['TASK_COMPLETED', 'TASK_FAILED', 'TASK_CANCELLED', 'TASK_REJECTED', 'ERROR', 'PRIVILEGE_EXPANSION_APPROVED', 'PRIVILEGE_EXPANSION_DENIED']

function outcomeText(event: InspectorEvent) {
  if (event.event_type === 'TASK_COMPLETED') {
    return event.reason_code === 'VERIFIED'
      ? 'The configured independent completion check passed.'
      : 'The planner finished without an independent completion check confirming success.'
  }
  const meanings: Record<string, string> = {
    TASK_FAILED: 'The controller recorded that the task did not satisfy its completion criteria.',
    TASK_CANCELLED: 'The run was cancelled before any completion claim.',
    TASK_REJECTED: 'The run was rejected before execution.',
    ERROR: 'The controller encountered an error while processing the task.',
    PRIVILEGE_EXPANSION_APPROVED: 'An external human decision was recorded. Subsequent actions still require authorization.',
    PRIVILEGE_EXPANSION_DENIED: 'A human denied the requested permission expansion. The task did not receive the expanded policy.',
  }
  return meanings[event.event_type] ?? 'Review the controller outcome and raw audit evidence for the reason.'
}

export default function ActionInspector({ events, status }: { events: InspectorEvent[]; status: string }) {
  const [view, setView] = useState<'actions' | 'audit'>('actions')
  const [selectedKey, setSelectedKey] = useState<number | null>(null)
  const pane = useRef<HTMLElement>(null)
  const records = useMemo(() => buildActionRecords(events), [events])
  const selected = records.find(record => record.key === selectedKey) ?? records.at(-1)
  const proposal = selected ? proposalFor(selected) : undefined
  const summary = selected ? recordState(selected) : ''
  const terminal = selected?.events.find(event => terminalTypes.includes(event.event_type))
  const denial = selected?.events.find(event => denialTypes.includes(event.event_type))
  const active = ['starting', 'running', 'approval_required'].includes(status)
  const hasActionDetails = Boolean(selected && (selected.proposal || selected.decision || selected.worker))
  const denialFacts = denial
    ? ([
        ['Event', readable(denial.event_type)],
        ['Enforcement layer', denial.enforcement_layer],
        ['Reason', denial.reason_code ? readable(denial.reason_code) : null],
        ['Resource', denial.resource],
        ['Message', String(denial.data.message ?? denial.data.detail ?? '')],
      ] as const).filter(([, value]) => value != null && String(value).trim() !== '')
    : []
  function select(key: number) {
    setSelectedKey(key)
    if (matchMedia('(max-width: 900px)').matches) {
      requestAnimationFrame(() => {
        const topbarHeight = document.querySelector('.topbar')?.getBoundingClientRect().height ?? 90
        if (pane.current) {
          pane.current.style.scrollMarginTop = `${Math.ceil(topbarHeight) + 16}px`
          pane.current.scrollIntoView({ block: 'start', behavior: 'instant' })
          pane.current.focus({ preventScroll: true })
        }
      })
    }
  }
  return (
    <div className="action-inspector">
      <div className="inspector-view-switch" role="group" aria-label="Evidence view">
        <button type="button" onClick={() => setView('actions')} aria-pressed={view === 'actions'}>Actions</button>
        <button type="button" onClick={() => setView('audit')} aria-pressed={view === 'audit'}>Raw audit events</button>
        <span>{events.length} recorded events</span>
      </div>
      {view === 'audit' ? (
        <section className="raw-audit" aria-label="Raw audit events">
          <p>Original audit records, including confinement and process events. Grouping does not replace this evidence.</p>
          {events.length === 0 && <p>No events recorded yet.</p>}
          {events.map(event => <details key={event.seq} className="raw-event"><summary><span>{event.event_type}</span><time dateTime={isoTime(event.timestamp_utc)}>{time(event.timestamp_utc)}</time></summary><pre>{JSON.stringify(event, null, 2)}</pre></details>)}
        </section>
      ) : (
        <div className="inspector-layout">
          <section className="action-browser" aria-label="Action records">
            <div className="browser-title"><h2>Actions</h2><span>{records.length} records</span></div>
            {records.length === 0 && <p>{active ? 'Waiting for the first planner proposal…' : 'No action records are available for this run.'}</p>}
            {records.map((record, index) => <button key={record.key} type="button" className="action-select" aria-pressed={selected?.key === record.key} onClick={() => select(record.key)}>
              <span className="select-number" aria-hidden="true">{String(index + 1).padStart(2, '0')}</span>
              <span className="select-copy"><strong>{recordTitle(record)}</strong>{recordResource(record) && <code>{recordResource(record)}</code>}<span className="select-state">{recordState(record)}</span></span>
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16m-6-6 6 6-6 6" /></svg>
            </button>)}
          </section>
          <section className="inspector-panel" ref={pane} tabIndex={-1} aria-label={selected ? undefined : 'Selected action'} aria-labelledby={selected ? 'selected-action-title' : undefined}>
            {!selected ? <div className="inspector-empty"><h2>Select an action</h2><p>Inspect its proposal, authorization and worker output here.</p></div> : <>
              <div className="inspector-title"><span className={`inspector-state ${/denied|failed|error|blocked/i.test(summary) ? 'is-denied' : ''}`}>{summary}</span><time dateTime={isoTime(selected.events.at(-1)?.timestamp_utc)}>{time(selected.events.at(-1)?.timestamp_utc)}</time></div>
              <h2 id="selected-action-title">{recordTitle(selected)}</h2>
              {reasonOf(proposal) && <p className="inspector-description">{reasonOf(proposal)}</p>}
              {terminal ? <section><h3>Recorded outcome</h3><p>{outcomeText(terminal)}</p><details className="proposal-raw"><summary>Raw outcome fields</summary><pre>{JSON.stringify(terminal.data, null, 2)}</pre></details><p className="inspector-meta">{readable(terminal.reason_code)}</p></section> : <>
                {hasActionDetails && <section><h3>Planner proposal</h3>{proposal ? <>{proposalFacts(proposal).length > 0 && <dl className="proposal-facts">{proposalFacts(proposal).map(([key, value]) => <div key={key}><dt>{fieldLabel(key)}</dt><dd>{value}</dd></div>)}</dl>}<details className="proposal-raw"><summary>Raw proposal fields</summary><pre>{JSON.stringify(proposal, null, 2)}</pre></details><p>A proposal expresses intent. It does not authorize execution.</p></> : <p>No matching planner proposal is recorded for this action. The original event remains available in the raw audit view.</p>}</section>}
                {hasActionDetails && <section><h3>Authorization</h3>{selected.decision ? <><p>{selected.decision.event_type === 'ACTION_ALLOWED' ? 'The Rust authority allowed this action under the current task policy.' : selected.decision.event_type === 'ACTION_DENIED' ? 'The Rust authority denied this action. It was not dispatched by this decision.' : 'This action requires an external human decision before it can proceed.'}</p><p className="inspector-meta">{readable(selected.decision.reason_code)}</p></> : <p>No authorization decision is recorded for this action.</p>}</section>}
                {denial && <section><h3>Enforcement</h3><dl className="proposal-facts enforcement-facts">{denialFacts.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{String(value)}</dd></div>)}</dl><p>{denial.event_type === 'CONFINEMENT_INSTALL_FAILED' ? 'Confinement setup failed before task code could run under the intended policy.' : 'A worker-level confinement denial blocked this operation. This is separate from a Rust policy-authority denial.'}</p></section>}
                {hasActionDetails ? <section><h3>Worker output</h3>{selected.worker ? <><dl className="worker-facts"><div><dt>Status</dt><dd>{String(selected.worker.data.status ?? 'Not recorded')}</dd></div><div><dt>Exit code</dt><dd>{String(selected.worker.data.exit_code ?? 'Not recorded')}</dd></div></dl><h4>Standard output</h4><pre>{String(selected.worker.data.stdout_excerpt || 'No standard-output excerpt recorded.')}</pre>{Boolean(selected.worker.data.stdout_truncated) && <p className="inspector-meta">Output excerpt was truncated in the recorded evidence.</p>}{Boolean(selected.worker.data.stderr_excerpt) && <><h4>Standard error</h4><pre>{String(selected.worker.data.stderr_excerpt)}</pre></>}</> : <p>{selected.decision?.event_type === 'ACTION_DENIED' ? 'No worker result for this denied action.' : selected.decision?.event_type === 'ACTION_APPROVAL_REQUIRED' ? 'No worker result while approval is pending.' : denial ? 'No worker result was recorded; the enforcement event above is the recorded outcome.' : active ? 'Waiting for a recorded worker result.' : 'No worker result was recorded. Authorization alone is not proof of execution.'}</p>}</section> : !denial && <section><h3>Recorded event</h3><p>This audit event is not attached to a proposal or authorization decision. The original fields are shown here and remain available in the raw audit view.</p><pre>{JSON.stringify(selected.events[0] ?? {}, null, 2)}</pre></section>}
              </>}
              <details className="action-record-events"><summary>Events attached to this record · {selected.events.length}</summary>{selected.events.map(event => <div key={event.seq}><h4>{event.event_type}</h4><pre>{JSON.stringify(event, null, 2)}</pre></div>)}</details>
            </>}
          </section>
        </div>
      )}
      <p className="inspector-privacy">Public proposals, decisions and worker results—not hidden model reasoning.</p>
    </div>
  )
}
