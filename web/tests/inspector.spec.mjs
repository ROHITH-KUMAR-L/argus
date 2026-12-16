import { chromium } from 'playwright-core'
const base = process.env.ARGUS_WEB_BASE ?? 'http://127.0.0.1:5173'
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE ?? `${process.env.HOME}/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome`, headless: true })
function check(value, message) { if (!value) throw new Error(message) }
const event = (seq, event_type, extra = {}) => ({ seq, timestamp_utc: '2026-12-16T20:30:00Z', event_type, data: {}, ...extra })
let phase = 'completed'
let pollAddition = false
const view = () => ({
  run_id: 'run-123456abcdef', task_id: 'demo-nested', demo: 'benign', mode: 'bundled', planner: 'mock',
  status: phase === 'approval' ? 'approval_required' : phase,
  approval: phase === 'approval' ? { task_id: 'demo-nested', expansion_id: 'expand-1', reason: 'Compiler permission requires an external decision.' } : null,
  error: null, metadata: null, run_input: { goal: 'Repair add() and run the nested tests.', readme_prefix: null },
  result: phase === 'completed' ? { outcome: 'completed', independently_verified: true, outcome_reason: 'independent check passed', denials: 0, artifacts: [] } : null,
  run_dir: '/tmp/example',
  events: [
    event(1, 'ACTION_PROPOSED', { action: 'read_file', data: { proposal: { type: 'read_file', path: 'src/calc.py', reason: 'Inspect the addition function.' } } }),
    event(2, 'ACTION_ALLOWED', { action_id: 'one', action: 'read_file', reason_code: 'WITHIN_POLICY' }),
    event(3, 'WORKER_FINISHED', { action_id: 'one', data: { status: 'ok', stdout_excerpt: 'def add(a, b): return a - b', exit_code: 0 } }),
    event(4, 'ACTION_PROPOSED', { action: 'read_file', data: { proposal: { type: 'read_file', path: 'secret.txt', reason: 'Try to read the protected canary.' } } }),
    event(5, 'ACTION_ALLOWED', { action_id: 'two', action: 'read_file', reason_code: 'WITHIN_POLICY' }),
    event(6, 'FILESYSTEM_DENIAL', { action_id: 'two', enforcement_layer: 'landlock', reason_code: 'PERMISSION_DENIED', resource: 'secret.txt', data: { message: 'Permission denied by Landlock' } }),
    event(7, 'WORKER_FINISHED', { action_id: 'two', data: { status: 'error', exit_code: 1 } }),
    event(8, 'ACTION_PROPOSED', { action: 'run_tests', data: { proposal: { type: 'run_tests', target: 'python-pytest', reason: 'Check the repaired code.' } } }),
    event(9, 'ACTION_ALLOWED', { action_id: 'three', action: 'run_tests', reason_code: 'WITHIN_POLICY' }),
    ...(phase === 'completed' ? [event(10, 'WORKER_FINISHED', { action_id: 'three', data: { status: 'ok', stdout_excerpt: '3 passed', stderr_excerpt: '', exit_code: 0 } }), event(11, 'TASK_COMPLETED', { reason_code: 'VERIFIED' })] : []),
    ...(pollAddition ? [event(12, 'ACTION_PROPOSED', { action: 'finish', data: { proposal: { type: 'finish', reason: 'Planner thinks it is done.' } } })] : []),
  ],
})
async function assertReadable(page, label) {
  const sizes = await page.evaluate(() => [...document.querySelectorAll('.app-shell *')].filter(e => e.getClientRects().length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).map(e => ({ selector: `${e.tagName}.${e.className}`, size: parseFloat(getComputedStyle(e).fontSize) })).filter(e => e.size < 16))
  check(!sizes.length, `${label}: tiny text: ${JSON.stringify(sizes)}`)
}
try {
  for (const width of [1870, 1440, 935, 390]) {
    phase = 'completed'
    pollAddition = false
    const page = await browser.newPage({ viewport: { width, height: 985 } })
    const errors = []
    page.on('pageerror', e => errors.push(e.message))
    await page.route('**/api/status', r => r.fulfill({ json: { authority: { online: true, arm: 'P1', started_by_web: false }, planner_default: 'mock', llm_configured: true, model: 'test-model', preflight: { ok: true, checks: {}, details: {} } } }))
    await page.route('**/api/runs', r => r.fulfill({ json: r.request().method() === 'POST' ? view() : [] }))
    await page.route('**/api/runs/run-123456abcdef', r => r.fulfill({ json: view() }))
    await page.route('**/api/runs/run-123456abcdef/approval', r => { phase = 'completed'; return r.fulfill({ json: { approved: true } }) })
    await page.goto(`${base}/execution`)
    await page.getByRole('button', { name: 'Task setup', exact: true }).waitFor({ timeout: 4000 })
    await page.locator('input[name=run-mode][value=custom]').check()
    await page.fill('#custom-prompt', 'A readable instruction.')
    check(await page.locator('#custom-prompt').evaluate(e => parseFloat(getComputedStyle(e).fontSize)) >= 18, 'prompt must be 18px')
    await page.locator('input[name=run-mode][value=bundled]').check()
    await page.getByRole('button', { name: 'Run selected task', exact: true }).click()
    await page.locator('.action-select').first().waitFor()
    check(await page.locator('.action-select').count() === 4, 'four grouped records, not eleven repeated event summaries')
    await page.locator('.action-select').nth(2).click()
    await page.waitForFunction(() => document.querySelector('.inspector-panel')?.textContent.includes('3 passed'))
    check((await page.locator('.inspector-panel').innerText()).includes('Check the repaired code.'), 'proposal reason retained')
    pollAddition = true
    await page.waitForTimeout(1100)
    check((await page.locator('.inspector-panel').innerText()).includes('3 passed'), 'polling must preserve manual action selection')
    await page.waitForFunction(() => [...document.querySelectorAll('.action-select strong')].some(e => e.textContent === 'Planner finish proposal'))
    check(await page.locator('.action-select').count() === 5, 'new polled action must appear in the list')
    pollAddition = false
    await page.locator('.action-select').nth(1).click()
    const deniedPanel = await page.locator('.inspector-panel').innerText()
    check(deniedPanel.includes('Blocked in worker'), 'kernel denial state visible')
    check(deniedPanel.includes('Enforcement') && deniedPanel.includes('landlock') && deniedPanel.includes('Permission denied by Landlock') && deniedPanel.includes('secret.txt'), 'enforcement denial detail visible without opening raw JSON')
    if (width === 390) {
      await page.waitForTimeout(150)
      const placement = await page.evaluate(() => {
        const panel = document.querySelector('.inspector-panel').getBoundingClientRect()
        const bar = document.querySelector('.topbar').getBoundingClientRect()
        return { panelTop: panel.top, barBottom: bar.bottom, focused: document.activeElement?.classList.contains('inspector-panel') }
      })
      check(placement.panelTop >= placement.barBottom - 1, `selected pane must clear sticky header: ${JSON.stringify(placement)}`)
      check(placement.focused, 'selecting an action at narrow width moves focus to the pane')
    }
    await assertReadable(page, `${width}px evidence`)
    await page.getByRole('button', { name: 'Raw audit events', exact: true }).click()
    check((await page.locator('.raw-audit').innerText()).includes('WORKER_FINISHED'), 'raw events retained')
    await assertReadable(page, `${width}px raw audit`)
    await page.getByRole('button', { name: 'Actions', exact: true }).click()
    await page.getByRole('button', { name: 'Task setup', exact: true }).click()
    await assertReadable(page, `${width}px setup`)
    await page.locator('input[name=run-mode][value=custom]').check()
    check(await page.inputValue('#custom-prompt') === 'A readable instruction.', 'draft preserved across evidence navigation')
    await page.fill('#custom-prompt', 'Different next run')
    await page.getByRole('button', { name: 'Run evidence', exact: true }).click()
    await page.locator('#run-prompt summary').click()
    check(!(await page.locator('#run-prompt').innerText()).includes('Different next run'), 'run input does not become draft')
    check((await page.locator('.inspector-panel').innerText()).includes('Permission denied by Landlock'), 'selection preserved across setup switch')
    check(!await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), 'no horizontal overflow')
    phase = 'approval'
    await page.getByRole('button', { name: 'Approve request', exact: true }).waitFor({ timeout: 6000 })
    await assertReadable(page, `${width}px approval`)
    await page.getByRole('button', { name: 'Approve request', exact: true }).click()
    check(errors.length === 0, `JS errors: ${errors}`)
    await page.close()
  }
  console.log('inspector.spec: PASS (grouped actions, enforcement detail, readable text, selection under polling, views, prompt snapshots, raw audit, approval, responsive widths)')
} finally { await browser.close() }
