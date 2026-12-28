// chart/input.ts: a press on a drawn line belongs to the line, except while bar replay waits for its start bar (D-250).
// And with a tool in hand, ⌘ (Ctrl off the Mac) snaps the crosshair before anything is placed.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { registerHooks, stripTypeScriptTypes } from 'node:module'
import { test } from 'node:test'

registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
  load: (url, ctx, next) => url.endsWith('/tvpresets.ts') // it reads his TradingView files with Vite's glob
    ? { format: 'module', shortCircuit: true, source: "import { fromTradingView } from './drawstyle.ts'\nexport const TV_DEFAULTS = fromTradingView(null), TV_TEMPLATES = []" }
    : url.includes('/src/') // some of it is TypeScript that Node cannot only strip
      ? { format: 'module', shortCircuit: true, source: stripTypeScriptTypes(readFileSync(new URL(url), 'utf8'), { mode: 'transform' }) }
      : next(url, ctx),
})
const none = () => {}
Object.assign(globalThis, {
  location: { hash: '' }, localStorage: { getItem: () => null, setItem: none }, addEventListener: none, removeEventListener: none,
})
Object.assign(globalThis, { window: globalThis })
const { attachInput } = await import('../src/chart/input.ts')
const { addDrawing, draw } = await import('../src/chart/drawings.ts')

test('while replay waits for its start bar, a press on a line or with a tool in hand reaches the chart', () => {
  const sym = 'BINANCE:BTCUSDT', id = addDrawing(sym, { kind: 'hline', p: 100 })!
  let picking = false
  const on: Record<string, (e: unknown) => void> = {}
  attachInput({
    el: { dataset: {}, getBoundingClientRect: () => ({ left: 0, top: 0 }), addEventListener: (n: string, f: (e: unknown) => void) => { if (n === 'mousedown') on.down = f }, removeEventListener: none },
    chart: { timeScale: () => ({ coordinateToLogical: () => 0 }), paneSize: () => ({ width: 500, height: 500 }) },
    series: () => ({ coordinateToPrice: () => 100, priceToCoordinate: () => 50 }), prim: { hit: () => ({ id, part: 'hline' }), rangeAt: () => null },
    candles: () => [{ t: 0, o: 1, h: 1, l: 1, c: 1, v: 1 }], symbol: () => sym, copies: () => [], positions: () => [], picking: () => picking,
  } as unknown as Parameters<typeof attachInput>[0])
  /** Whether the chart under the drawings gets this press too. */
  const press = () => { let through = true; on.down({ button: 0, clientX: 50, clientY: 50, preventDefault: none, stopPropagation: () => { through = false } }); return through }

  picking = true
  draw.set({ selected: null, tool: 'cursor' })
  assert.deepEqual([press(), draw.get().selected], [true, null])
  draw.set({ tool: 'trend' })
  assert.equal(press(), true)
  draw.set({ tool: 'cursor' })
  picking = false
  assert.deepEqual([press(), draw.get().selected], [false, id])
})

test('⌘ with a tool in hand snaps the crosshair at once, before the first point and with the mouse still', () => {
  const on: Record<string, (e: unknown) => void> = {}, shown: number[] = []
  const add = (n: string, f: (e: unknown) => void) => { const was = on[n]; on[n] = was ? (e) => { was(e); f(e) } : f }
  Object.assign(globalThis, { addEventListener: add })
  attachInput({
    el: { dataset: {}, getBoundingClientRect: () => ({ left: 0, top: 0 }), addEventListener: add, removeEventListener: none },
    chart: { timeScale: () => ({ coordinateToLogical: () => 0 }), paneSize: () => ({ width: 500, height: 500 }), setCrosshairPosition: (p: number) => shown.push(p) },
    series: () => ({ coordinateToPrice: (y: number) => y, priceToCoordinate: (p: number) => p, dataByIndex: () => ({ time: 0 }) }), prim: { hit: () => null, rangeAt: () => null },
    candles: () => [{ t: 0, o: 100, h: 140, l: 60, c: 120, v: 1 }], symbol: () => 'BINANCE:ETHUSDT', copies: () => [], positions: () => [], picking: () => false,
  } as unknown as Parameters<typeof attachInput>[0])
  Object.assign(globalThis, { addEventListener: none })
  const key = (held: boolean) => ({ metaKey: held, ctrlKey: held })
  const move = (y: number, held = false) => on.mousemove({ clientX: 50, clientY: y, ...key(held) })

  draw.set({ tool: 'cursor', magnet: false, magnetMode: 'strong', draft: null })
  move(131); on.keydown(key(true)); on.keyup(key(false))
  assert.deepEqual(shown, []) // no tool: the crosshair is the chart's
  draw.set({ tool: 'trend' })
  move(131)
  assert.deepEqual(shown, []) // magnet off: free
  on.keydown(key(true)); move(66, true); on.keyup(key(false))
  assert.deepEqual(shown, [140, 60, 66]) // snapped on the press, follows the mouse, free again on release
  draw.set({ draft: { kind: 'trend', a: { t: 0, p: 100 }, b: null } })
  move(131); on.keydown(key(true))
  assert.equal(draw.get().draft?.b?.p, 140) // the line being drawn snaps too, without a move
  on.keyup(key(false))
  shown.length = 0
  draw.set({ tool: 'brush', draft: null }); move(131); on.keydown(key(true))
  assert.deepEqual(shown, [131]) // a brush never snaps
  on.keyup(key(false)); draw.set({ tool: 'cursor' })
})
