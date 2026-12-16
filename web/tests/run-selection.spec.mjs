import { chromium } from 'playwright-core'
const base = process.env.ARGUS_WEB_BASE ?? 'http://127.0.0.1:5173'
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE ?? `${process.env.HOME}/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome`, headless: true })
let release
const oldResponse = new Promise(resolve => { release = resolve })
let started
const requested = new Promise(resolve => { started = resolve })
const oldId = 'run-aaaaaaaaaaaa', newId = 'run-bbbbbbbbbbbb'
const run = id => ({ run_id: id, mode: 'custom', task_id: id, demo: null, planner: 'llm', status: 'finished_unverified', approval: null, error: null, metadata: null, result: null, events: [], run_dir: '/tmp/example', run_input: { goal: id === newId ? 'NEW SELECTED INPUT' : 'OLD INPUT', readme_prefix: null } })
try {
  const page = await browser.newPage()
  await page.route('**/api/runs', r => r.fulfill({ json: [oldId, newId].map(id => ({ ...run(id), outcome: null })) }))
  await page.route(`**/api/runs/${oldId}`, async r => { started(); await oldResponse; await r.fulfill({ json: run(oldId) }) })
  await page.route(`**/api/runs/${newId}`, r => r.fulfill({ json: run(newId) }))
  await page.goto(`${base}/execution`)
  await requested
  await page.getByRole('button', { name: newId, exact: true }).click()
  await page.locator('#run-prompt summary').click()
  await page.waitForFunction(() => document.querySelector('#run-prompt')?.textContent.includes('NEW SELECTED INPUT'))
  release()
  await page.waitForTimeout(350) // the withheld older response must be processed
  if (!(await page.locator('#run-prompt').textContent()).includes('NEW SELECTED INPUT')) throw new Error('stale response replaced the selected run')
  console.log('run-selection.spec: PASS')
} finally { release(); await browser.close() }
