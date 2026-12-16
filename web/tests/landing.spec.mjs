import { chromium } from 'playwright-core'
const base = process.env.ARGUS_WEB_BASE ?? 'http://127.0.0.1:5173'
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_EXECUTABLE
    ?? `${process.env.HOME}/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome`,
  headless: true,
})
function check(value, message) { if (!value) throw new Error(message) }
try {
  for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }, { width: 1280, height: 600 }]) {
    const page = await browser.newPage({ viewport })
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    await page.goto(base)
    await page.getByRole('heading', { name: 'Follow the action. Understand the boundary.' }).waitFor({ timeout: 4000 })
    check(await page.locator('.pipeline-card').count() === 6, 'six pipeline cards required')
    await page.getByRole('button', { name: 'Step 4: Kernel confinement' }).click()
    await page.waitForFunction(() => document.querySelector('[data-active-step]')?.dataset.activeStep === '3')
    const card = await page.locator('.pipeline-card').nth(3).boundingBox()
    check(card.y >= 70 && card.y + card.height <= viewport.height, `active card clipped: ${JSON.stringify(card)}`)
    check(!await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), 'horizontal overflow')
    await page.getByRole('link', { name: 'Execution', exact: true }).click()
    await page.locator('#demo-select').waitFor()
    check(new URL(page.url()).pathname === '/execution', 'execution URL')
    await page.getByRole('link', { name: 'Project', exact: true }).click()
    await page.goBack()
    await page.locator('#demo-select').waitFor()
    check(errors.length === 0, `JS errors: ${errors}`)
    await page.close()
  }
  const reduced = await browser.newPage({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' })
  await reduced.goto(base)
  await reduced.locator('.pipeline-card').first().waitFor()
  const boxes = await reduced.locator('.pipeline-card').evaluateAll(cards => cards.map(card => card.getBoundingClientRect().top))
  check(boxes.every((y, i) => i === 0 || y > boxes[i - 1] + 100), 'reduced motion must show sequential readable cards')
  console.log('landing.spec: PASS (stages, keyboard-compatible navigation, routes, mobile/short viewport, reduced motion)')
} finally { await browser.close() }
