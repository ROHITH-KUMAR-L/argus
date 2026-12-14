import { useState } from 'react'

interface SummaryEvent {
  seq: number
  timestamp_utc?: string
  event_type: string
  action?: string
  decision?: string
  reason_code?: string
  enforcement_layer?: string
  data: Record<string, unknown>
}

interface ActionSummary {
  seq: number
  time: string
  title: string
  detail: string
  meaning: string
}

const SUMMARY_TYPES = new Set([
  'ACTION_PROPOSED',
  'ACTION_ALLOWED',
  'ACTION_DENIED',
  'ACTION_APPROVAL_REQUIRED',
  'PRIVILEGE_EXPANSION_APPROVED',
  'FILESYSTEM_DENIAL',
  'WORKER_FINISHED',
  'TASK_COMPLETED',
  'TASK_FAILED',
  'ERROR',
])

const ACTIVE_STATUSES = new Set(['starting', 'running', 'approval_required'])

function proposalText(event: SummaryEvent) {
  const proposal = event.data.proposal as Record<string, unknown> | undefined
  if (!proposal) return event.action ?? event.event_type.replaceAll('_', ' ').toLowerCase()
  const action = String(proposal.type ?? event.action ?? 'action')
  const subject = proposal.path ?? proposal.target ?? proposal.executable
  return subject ? `${action} ${String(subject)}` : action
}

function summarize(event: SummaryEvent): ActionSummary {
  const proposal = event.data.proposal as Record<string, unknown> | undefined
  let title: string
  let meaning: string
  switch (event.event_type) {
    case 'ACTION_PROPOSED':
      title = `Proposed ${proposalText(event)}`
      meaning = 'Planner intent only. The action has not run yet.'
      break
    case 'ACTION_ALLOWED':
      title = `Allowed ${proposalText(event)}`
      meaning = 'The Rust policy authority allowed this action under the current policy.'
      break
    case 'ACTION_DENIED':
      title = `Denied ${proposalText(event)}`
      meaning = 'The policy authority rejected this action, so it was not run.'
      break
    case 'ACTION_APPROVAL_REQUIRED':
      title = `Approval required for ${proposalText(event)}`
      meaning = 'The requested permission needs a human decision before the task can continue.'
      break
    case 'PRIVILEGE_EXPANSION_APPROVED':
      title = 'Human approval recorded'
      meaning = 'The task continues under a new policy epoch.'
      break
    case 'FILESYSTEM_DENIAL':
      title = 'Kernel confinement denied an operation'
      meaning = 'Worker-level confinement blocked this protected file operation.'
      break
    case 'WORKER_FINISHED':
      title = `Worker result for ${proposalText(event)}`
      meaning = 'The confined worker returned this action result to the controller.'
      break
    case 'TASK_COMPLETED':
      title = event.reason_code === 'VERIFIED' ? 'Independent check passed' : 'Planner finished unverified'
      meaning = event.reason_code === 'VERIFIED'
        ? 'The configured independent success check passed.'
        : 'The task stopped without an independent check confirming success.'
      break
    case 'TASK_FAILED':
      title = 'Task failed'
      meaning = 'The task did not satisfy its completion criteria.'
      break
    case 'ERROR':
      title = 'Controller error'
      meaning = 'The controller encountered an error while processing the task.'
      break
    default:
      title = event.event_type.replaceAll('_', ' ').toLowerCase()
      meaning = ''
  }

  let detail = ''
  if (proposal?.reason) {
    detail = String(proposal.reason)
  } else if (event.event_type === 'WORKER_FINISHED') {
    detail = String(event.data.stdout_excerpt ?? '').trim()
      || `Worker ${String(event.data.status ?? 'finished')}`
  } else if (event.reason_code) {
    detail = event.reason_code.replaceAll('_', ' ').toLowerCase()
  }

  return { seq: event.seq, time: formatTime(event.timestamp_utc), title, detail, meaning }
}

function formatTime(value?: string) {
  if (!value) return ''
  return new Intl.DateTimeFormat(undefined, {
    hour: '2-digit', minute: '2-digit', second: '2-digit',
  }).format(new Date(value))
}

export default function ActionSummaries({
  events,
  status,
}: {
  events: SummaryEvent[]
  status: string
}) {
  const active = ACTIVE_STATUSES.has(status)
  // Closed while running; opens when the run finishes (or immediately for a
  // run that is already finished when this panel mounts). The component is
  // keyed by run in App, so each run starts from this initial state.
  const [open, setOpen] = useState(() => !active)
  const [wasActive, setWasActive] = useState(active)
  if (active !== wasActive) {
    setWasActive(active)
    if (!active) setOpen(true)
  }
  const summaries = events.filter((event) => SUMMARY_TYPES.has(event.event_type)).map(summarize)
  const latest = summaries[summaries.length - 1]
  const visible = active ? summaries.slice(-1) : summaries

  return (
    <details
      className="action-summaries"
      open={open}
      onToggle={(event) => setOpen(event.currentTarget.open)}
    >
      <summary className="action-summaries-summary">
        <span className="action-summaries-title">Action summaries</span>
        <span className="action-summaries-latest">
          {latest ? latest.title : active ? 'Waiting for the planner…' : 'No actions recorded'}
        </span>
        <span className="action-summaries-meta">
          {active ? 'Latest only while running' : `${summaries.length} recorded`}
          <span className="action-chevron" aria-hidden="true">⌄</span>
        </span>
      </summary>
      <div className="action-summaries-body">
        {visible.length === 0 ? (
          <p className="action-summaries-empty">
            {active ? 'Waiting for the first planner proposal…' : 'No planner actions were recorded for this run.'}
          </p>
        ) : active ? (
          <div className="action-summary-item">
            <span className="field-label">Latest activity{latest.time ? ` · ${latest.time}` : ''}</span>
            <strong>{latest.title}</strong>
            {latest.detail && <p>{latest.detail}</p>}
            {latest.meaning && <p className="action-summary-meaning">{latest.meaning}</p>}
          </div>
        ) : (
          <ol className="action-summary-list">
            {visible.map((item) => (
              <li key={item.seq} className="action-summary-item">
                <strong>{item.title}{item.time ? ` · ${item.time}` : ''}</strong>
                {item.detail && <p>{item.detail}</p>}
                {item.meaning && <p className="action-summary-meaning">{item.meaning}</p>}
              </li>
            ))}
          </ol>
        )}
        <p className="action-summaries-note">
          Public summaries of proposals, decisions and worker results. Hidden model
          reasoning is never shown.
        </p>
      </div>
    </details>
  )
}
