export interface InspectorEvent {
  seq: number
  timestamp_utc?: string
  event_type: string
  action_id?: string | null
  action?: string | null
  decision?: string | null
  reason_code?: string | null
  resource?: string | null
  enforcement_layer?: string | null
  duration_ms?: number | null
  data: Record<string, unknown>
}

export interface ActionRecord {
  key: number
  actionId?: string
  proposal?: InspectorEvent
  decision?: InspectorEvent
  worker?: InspectorEvent
  events: InspectorEvent[]
}

const decisions = new Set(['ACTION_ALLOWED', 'ACTION_DENIED', 'ACTION_APPROVAL_REQUIRED'])
const standalone = new Set([
  'TASK_COMPLETED',
  'TASK_FAILED',
  'TASK_CANCELLED',
  'TASK_REJECTED',
  'ERROR',
  'PRIVILEGE_EXPANSION_REQUESTED',
  'PRIVILEGE_EXPANSION_APPROVED',
  'PRIVILEGE_EXPANSION_DENIED',
])
// Routine lifecycle and confinement telemetry with no action_id stays in Raw
// audit events instead of flooding the focused action list.
const routine = new Set([
  'TASK_STARTED',
  'TASK_STATE_CHANGED',
  'POLICY_VALIDATED',
  'POLICY_TRANSITION_ACCEPTED',
  'WORKER_STARTED',
  'CONFINEMENT_INSTALLED',
  'COMMAND_STARTED',
  'COMMAND_FINISHED',
  'PROCESS_SPAWNED',
  'PROCESS_TERMINATED',
])

export const denialTypes = ['FILESYSTEM_DENIAL', 'SYSCALL_DENIAL', 'CONFINEMENT_INSTALL_FAILED']

function subjectOf(record: ActionRecord) {
  const proposal = proposalFor(record)
  return String(proposal?.path ?? proposal?.target ?? proposal?.executable ?? '')
}

export function buildActionRecords(events: InspectorEvent[]): ActionRecord[] {
  const records: ActionRecord[] = []
  const byId = new Map<string, ActionRecord>()
  let pending: ActionRecord | undefined
  function create(event: InspectorEvent) {
    const record: ActionRecord = { key: event.seq, events: [] }
    if (event.action_id) { record.actionId = event.action_id; byId.set(event.action_id, record) }
    records.push(record)
    return record
  }
  for (const event of [...events].sort((a, b) => a.seq - b.seq)) {
    if (event.event_type === 'ACTION_PROPOSED') {
      const record = event.action_id ? byId.get(event.action_id) ?? create(event) : create(event)
      record.proposal = event
      record.events.push(event)
      pending = record
    } else if (decisions.has(event.event_type)) {
      let record = event.action_id ? byId.get(event.action_id) : undefined
      // The graph writes proposals before assigning an action ID. Only bind the
      // immediately pending, compatible proposal; never attach an orphan worker.
      if (!record && pending && !pending.actionId && pending.proposal?.action && pending.proposal.action === event.action) {
        const pendingSubject = subjectOf(pending)
        const decisionSubject = event.resource ? String(event.resource) : ''
        if (!pendingSubject || !decisionSubject || pendingSubject === decisionSubject) {
          record = pending
          if (event.action_id) { record.actionId = event.action_id; byId.set(event.action_id, record) }
        }
      }
      record ??= create(event)
      record.decision = event
      record.events.push(event)
      pending = undefined
    } else if (standalone.has(event.event_type)) {
      create(event).events.push(event)
      pending = undefined
    } else if (event.action_id) {
      const record = byId.get(event.action_id) ?? create(event)
      if (event.event_type === 'WORKER_FINISHED') record.worker = event
      record.events.push(event)
    } else if (event.event_type === 'WORKER_FINISHED' || event.event_type === 'FILESYSTEM_DENIAL') {
      const record = create(event)
      if (event.event_type === 'WORKER_FINISHED') record.worker = event
      record.events.push(event)
    } else if (!routine.has(event.event_type)) {
      // Unknown or unconsumed non-routine events stay visible, unassigned.
      create(event).events.push(event)
      pending = undefined
    }
  }
  return records
}

export function recordState(record: ActionRecord): string {
  const last = record.events.at(-1)
  if (last?.event_type === 'TASK_COMPLETED') return last.reason_code === 'VERIFIED' ? 'Independent check passed' : 'Finished unverified'
  if (last?.event_type === 'TASK_FAILED') return 'Task failed'
  if (last?.event_type === 'TASK_CANCELLED') return 'Task cancelled'
  if (last?.event_type === 'TASK_REJECTED') return 'Task rejected'
  if (last?.event_type === 'ERROR') return 'Controller error'
  if (last?.event_type === 'PRIVILEGE_EXPANSION_APPROVED') return 'Human approval recorded'
  if (last?.event_type === 'PRIVILEGE_EXPANSION_DENIED') return 'Human approval denied'
  if (last?.event_type === 'PRIVILEGE_EXPANSION_REQUESTED') return 'Approval requested'
  if (record.events.some(event => event.event_type === 'CONFINEMENT_INSTALL_FAILED')) return 'Confinement setup failed'
  if (record.events.some(event => ['FILESYSTEM_DENIAL', 'SYSCALL_DENIAL'].includes(event.event_type))) return 'Blocked in worker'
  if (record.decision?.event_type === 'ACTION_DENIED') return 'Denied by authority'
  if (record.worker) {
    const { status, exit_code } = record.worker.data
    if (['failed', 'error', 'timeout', 'signaled', 'confinement_failed'].includes(String(status)) || (typeof exit_code === 'number' && exit_code !== 0)) return 'Worker failed'
    if (['ok', 'completed'].includes(String(status))) return 'Worker finished'
    return 'Worker returned'
  }
  if (record.decision?.event_type === 'ACTION_APPROVAL_REQUIRED') return 'Approval required'
  if (record.decision?.event_type === 'ACTION_ALLOWED') return 'Allowed · awaiting worker'
  return record.proposal ? 'Proposed' : 'Recorded event'
}

export function proposalFor(record: ActionRecord): Record<string, unknown> | undefined {
  const proposal = record.proposal?.data.proposal
  return proposal && typeof proposal === 'object' ? proposal as Record<string, unknown> : undefined
}

export function recordTitle(record: ActionRecord): string {
  const proposal = proposalFor(record)
  const action = String(proposal?.type ?? record.proposal?.action ?? record.decision?.action ?? '')
  const titles: Record<string, string> = {
    read_file: 'Read a file', list_files: 'Inspect workspace files', apply_patch: 'Apply a code change',
    write_file: 'Write a file', run_tests: 'Run the test suite', run_command: 'Run a command',
    request_permission: 'Request additional permission', finish: 'Planner finish proposal',
    narrow_policy: 'Narrow task permissions',
  }
  if (titles[action]) return titles[action]
  const type = record.events.at(-1)?.event_type
  const eventTitles: Record<string, string> = {
    TASK_COMPLETED: 'Task completion',
    TASK_FAILED: 'Task did not complete',
    TASK_CANCELLED: 'Task cancelled',
    TASK_REJECTED: 'Task rejected',
    ERROR: 'Controller error',
    PRIVILEGE_EXPANSION_REQUESTED: 'Permission expansion request',
    PRIVILEGE_EXPANSION_APPROVED: 'Human permission decision',
    PRIVILEGE_EXPANSION_DENIED: 'Human permission decision',
  }
  if (type && eventTitles[type]) return eventTitles[type]
  const fallback = action || type || ''
  if (!fallback) return record.worker ? 'Worker result' : 'Recorded action'
  const text = fallback.replaceAll('_', ' ').toLowerCase()
  return text.charAt(0).toUpperCase() + text.slice(1)
}

export function recordResource(record: ActionRecord): string {
  const proposal = proposalFor(record)
  return String(proposal?.path ?? proposal?.target ?? proposal?.executable ?? record.decision?.resource ?? '')
}
