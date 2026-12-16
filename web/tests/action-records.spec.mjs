import assert from 'node:assert/strict'
import { buildActionRecords, recordState, recordTitle } from '../src/actionRecords.ts'
const e = (seq, event_type, extra = {}) => ({ seq, event_type, data: {}, ...extra })
const proposal = (seq, path) => e(seq, 'ACTION_PROPOSED', { action: 'read_file', data: { proposal: { type: 'read_file', path, reason: `Inspect ${path}` } } })
const records = buildActionRecords([
  proposal(1, 'README.md'),
  e(2, 'ACTION_ALLOWED', { action_id: 'a', action: 'read_file' }),
  e(3, 'WORKER_FINISHED', { action_id: 'a', data: { status: 'ok', stdout_excerpt: 'original content' } }),
  proposal(4, 'secret.txt'),
  e(5, 'ACTION_DENIED', { action_id: 'b', action: 'read_file', reason_code: 'PATH_OUTSIDE_WORKSPACE' }),
])
assert.equal(records.length, 2)
assert.equal(records[0].proposal.data.proposal.path, 'README.md')
assert.equal(records[0].worker.data.stdout_excerpt, 'original content')
assert.equal(recordState(records[0]), 'Worker finished')
assert.equal(recordState(records[1]), 'Denied by authority')
assert.equal(records[1].worker, undefined)

const interleaved = buildActionRecords([
  proposal(1, 'first.py'), e(2, 'ACTION_ALLOWED', { action_id: 'first', action: 'read_file' }),
  proposal(3, 'second.py'), e(4, 'ACTION_ALLOWED', { action_id: 'second', action: 'read_file' }),
  e(5, 'WORKER_FINISHED', { action_id: 'first', data: { status: 'error', exit_code: 1 } }),
  e(6, 'WORKER_FINISHED', { action_id: 'second', data: { status: 'ok' } }),
])
assert.equal(interleaved.length, 2)
assert.equal(recordState(interleaved[0]), 'Worker failed')
assert.equal(recordState(interleaved[1]), 'Worker finished')
assert.equal(interleaved[0].events.at(-1).seq, 5)

const orphan = buildActionRecords([
  proposal(1, 'pending.py'),
  e(2, 'WORKER_FINISHED', { action_id: 'unknown', data: { status: 'ok' } }),
])
assert.equal(orphan.length, 2)
assert.equal(orphan[0].worker, undefined)
assert.equal(orphan[1].proposal, undefined)
assert.equal(recordState(orphan[0]), 'Proposed')
const deniedKernel = buildActionRecords([
  proposal(1, 'secret.txt'), e(2, 'ACTION_ALLOWED', { action_id: 'a', action: 'read_file' }),
  e(3, 'FILESYSTEM_DENIAL', { action_id: 'a', enforcement_layer: 'landlock' }),
  e(4, 'WORKER_FINISHED', { action_id: 'a', data: { status: 'error' } }),
])
assert.equal(recordState(deniedKernel[0]), 'Blocked in worker')
const syscall = buildActionRecords([
  proposal(1, 'src/probe.py'), e(2, 'ACTION_ALLOWED', { action_id: 'probe', action: 'read_file' }),
  e(3, 'SYSCALL_DENIAL', { action_id: 'probe', enforcement_layer: 'seccomp' }),
  e(4, 'WORKER_FINISHED', { action_id: 'probe', data: { status: 'failed', exit_code: 1 } }),
])
assert.equal(recordState(syscall[0]), 'Blocked in worker')
assert.equal(recordState(buildActionRecords([e(1, 'TASK_COMPLETED', { reason_code: 'UNVERIFIED' })])[0]), 'Finished unverified')
assert.equal(recordState(buildActionRecords([e(1, 'TASK_COMPLETED', { reason_code: 'VERIFIED' })])[0]), 'Independent check passed')
assert.equal(recordState(buildActionRecords([e(1, 'ACTION_ALLOWED', { action_id: 'a' })])[0]), 'Allowed · awaiting worker')
assert.equal(recordState(buildActionRecords([e(1, 'ACTION_APPROVAL_REQUIRED', { action_id: 'a' })])[0]), 'Approval required')

// No-ID terminal, approval and unknown events must stay visible, while routine
// lifecycle telemetry stays only in the raw audit list.
const labels = (list) => list.map(r => [recordTitle(r), recordState(r)])
assert.deepEqual(labels(buildActionRecords([
  e(1, 'TASK_STATE_CHANGED', { data: { to: 'RUNNING' } }),
  e(2, 'PRIVILEGE_EXPANSION_REQUESTED', { data: { expansion_id: 'exp-1' } }),
  e(3, 'PRIVILEGE_EXPANSION_DENIED', { reason_code: 'DENIED_BY_APPROVER' }),
  e(4, 'TASK_CANCELLED'),
  e(5, 'TASK_REJECTED'),
  e(6, 'SOMETHING_NEW'),
])), [
  ['Permission expansion request', 'Approval requested'],
  ['Human permission decision', 'Human approval denied'],
  ['Task cancelled', 'Task cancelled'],
  ['Task rejected', 'Task rejected'],
  ['Something new', 'Recorded event'],
])

const confinementFailed = buildActionRecords([
  proposal(1, 'src/calc.py'), e(2, 'ACTION_ALLOWED', { action_id: 'c', action: 'read_file' }),
  e(3, 'CONFINEMENT_INSTALL_FAILED', { action_id: 'c', data: { detail: 'landlock unavailable' } }),
])
assert.equal(recordState(confinementFailed[0]), 'Confinement setup failed')
// A confinement or syscall denial with no worker result is still a denial state.
assert.equal(recordState(buildActionRecords([
  proposal(1, 'src/probe.py'), e(2, 'ACTION_ALLOWED', { action_id: 'p', action: 'read_file' }),
  e(3, 'SYSCALL_DENIAL', { action_id: 'p' }),
])[0]), 'Blocked in worker')

// Pending proposals with the same action type must not cross-bind when their
// resources differ.
const ambiguous = buildActionRecords([
  proposal(1, 'first.py'),
  proposal(2, 'second.py'),
  e(3, 'ACTION_ALLOWED', { action_id: 'a1', action: 'read_file', resource: 'first.py' }),
])
assert.equal(ambiguous.length, 3)
assert.equal(ambiguous[0].decision, undefined)
assert.equal(ambiguous[1].decision, undefined)
assert.equal(ambiguous[2].decision.action_id, 'a1')
assert.equal(recordState(ambiguous[0]), 'Proposed')
assert.equal(recordState(ambiguous[1]), 'Proposed')

const sameSubject = buildActionRecords([
  proposal(1, 'only.py'),
  e(2, 'ACTION_ALLOWED', { action_id: 'a1', action: 'read_file', resource: 'only.py' }),
  e(3, 'WORKER_FINISHED', { action_id: 'a1', data: { status: 'ok' } }),
])
assert.equal(sameSubject.length, 1)
assert.equal(sameSubject[0].decision.action_id, 'a1')
assert.equal(recordState(sameSubject[0]), 'Worker finished')

console.log('action-records.spec: PASS')
