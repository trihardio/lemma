// The scan popup: Chart rules scrolls up until it fills the window, and closing the popup (Esc, or a coin's chart) keeps the place,
// the search and the open row. Run it on the app after work on that popup:
//   playwright-cli -s=scan open http://localhost:8000/ && playwright-cli -s=scan run-code --filename=ui/tests/look/scan-scroll.js
// An empty `wrong` is a pass. It presses nothing that trades or starts a scan.
async page => {
  const wrong = []
  page.setDefaultTimeout(15000)
  await page.waitForSelector('.app'); await page.waitForTimeout(1500)
  await page.evaluate(() => [...document.querySelectorAll('button')].find((b) => b.innerText.trim() === 'Skip the tour')?.click())
  const open = async () => { await page.keyboard.press('Meta+j'); await page.waitForSelector('.dlg.scn[open]') }
  const shut = async () => { await page.keyboard.press('Escape'); await page.waitForTimeout(300) }
  const pick = (t) => page.locator('.scn-bar button', { hasText: new RegExp(`^${t}$`) }).first().click()
  const state = () => page.evaluate(() => { const b = document.querySelector('.scn-body'), h = document.querySelector('.scn-rules h3')
    return { top: Math.round(b.scrollTop), gap: h && Math.round(h.getBoundingClientRect().top - b.getBoundingClientRect().top), openRows: b.querySelectorAll('.scn-name[aria-expanded=true]').length } })
  for (const [width, height] of [[1512, 860], [1920, 1080], [1000, 640]]) {
    await page.setViewportSize({ width, height }); await open(); await pick('Crypto'); await pick('Swing'); await page.waitForSelector('.sig-table'); await page.waitForTimeout(1500)
    const box = await page.locator('.scn-body').boundingBox(); await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2)
    await page.evaluate(() => document.querySelector('.scn-rules').scrollIntoView()); await page.waitForTimeout(150)
    const s = await state(); if (s.gap > 40) wrong.push(`${width}x${height}: Chart rules stops ${s.gap} px below the top`)
    await shut()
  }
  await open(); await page.locator('.sig-table .scn-name').nth(3).click(); await page.evaluate(() => { document.querySelector('.scn-body').scrollTop = 200 }); await page.waitForTimeout(150)
  const was = JSON.stringify(await state())
  await shut(); await open(); if (JSON.stringify(await state()) !== was) wrong.push(`after Esc: ${JSON.stringify(await state())}, was ${was}`)
  await page.locator('.sig-table .scr-icon').nth(3).click(); await page.waitForTimeout(2000); await open(); await page.waitForTimeout(1500)
  if (JSON.stringify(await state()) !== was) wrong.push(`after a chart: ${JSON.stringify(await state())}, was ${was}`)
  await shut()
  return JSON.stringify({ wrong })
}
