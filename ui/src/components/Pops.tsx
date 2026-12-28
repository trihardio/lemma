// The small line that drops from the top when something new fires, on every screen (Rassam's gmgn.ai picture, D-257): a strategy signal that became
// Medium or Strong, or a setup of the Setup Watch. One at a time; the pointer on it holds it. The bell keeps them all, its gear sets which ones.
import { ArrowDownRight, ArrowUpRight, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, useQuery, type WatchFeed } from '../api'
import { openSetup } from '../chart/openSetup'
import { fmtPrice, tickerOf } from '../lib/format'
import { setState } from '../lib/store'
import { Logo } from './Logo'
import { Bars } from './Strength'
import './pops.css'

type Note = WatchFeed['items'][number]
const SHOW_MS = 6000, GAP_MS = 350, MOST = 4 // more than MOST at once stay in the bell
const TRY = 'lemma:pop-try'
/** The gear's "Try it". */
export const tryPop = () => dispatchEvent(new Event(TRY))
const EXAMPLE: Note = { id: 'try', type: 'signal', time: 0, market: 'crypto', kind: 'swing', ticker: 'BTCUSDT', symbol: 'BINANCE:BTCUSDT.P', side: 'long',
  level: 'Strong', for: 3, against: 0, price: null, text: 'An example, not a signal.', read: true }

/** A click opens the chart: with the plan for a setup, without one for a signal (these strategies have no entry, stop and target). */
export function openNote(n: Note) {
  if (!n.read) api.watchRead([n.id]).catch(() => { /* it stays unread in the bell */ })
  if (n.type === 'setup') openSetup(n.symbol, { plan: n.entry != null && n.stop != null ? { side: n.side, entry: n.entry, stop: n.stop, targets: n.targets } : undefined })
  else if (n.symbol) openSetup(n.symbol)
  else setState({ view: 'screener', scanOpen: true, scanKind: 'Signals' })
}

export function Pops() {
  const q = useQuery('watch', api.watch, 60_000)
  const [queue, setQueue] = useState<Note[]>([])
  const box = useRef<HTMLDivElement>(null), clock = useRef(0), known = useRef<Set<string> | null>(null)
  const n = queue[0] as Note | undefined
  const details = useQuery(n?.symbol ? `sd-details:${n.symbol}` : null, () => api.symbolDetails(n!.symbol!))

  useEffect(() => { // only what arrived since the last look, never the backlog
    if (!q.data) return
    const before = known.current
    if (before) {
      const fresh = q.data.items.filter((x) => !x.read && !before.has(x.id)).slice(0, MOST)
      if (fresh.length) setQueue((old) => [...old, ...fresh])
    }
    known.current = new Set(q.data.items.map((x) => x.id))
  }, [q.data])
  useEffect(() => {
    const example = () => setQueue((old) => (old.some((x) => x.id === 'try') ? old : [...old, EXAMPLE]))
    addEventListener(TRY, example)
    return () => removeEventListener(TRY, example)
  }, [])

  const close = () => {
    clearTimeout(clock.current)
    box.current?.hidePopover()
    clock.current = window.setTimeout(() => setQueue((old) => old.slice(1)), GAP_MS) // it leaves with its words still on it
  }
  const hold = () => clearTimeout(clock.current)
  const run = () => { hold(); clock.current = window.setTimeout(close, SHOW_MS) }
  useEffect(() => {
    if (!n) return
    box.current?.showPopover()
    run()
    return hold
  }, [n?.id]) // eslint-disable-line react-hooks/exhaustive-deps

  const price = n && (n.type === 'setup' ? n.entry : n.price), Arrow = n?.side === 'short' ? ArrowDownRight : ArrowUpRight
  const name = n && (n.type === 'signal' ? n.ticker : tickerOf(n.symbol)).replace(/(USDT)?(\.P)?$/, '')
  return (
    <div ref={box} popover="manual" className="pop" role="status" data-side={n?.side} onPointerEnter={hold} onPointerLeave={() => { if (box.current?.matches(':popover-open')) run() }}>
      {n && (
        <>
          <button type="button" className="pop-body" title={n.type === 'signal' ? n.text ?? undefined : n.strategy} onClick={() => { close(); openNote(n) }}>
            <Arrow size={16} strokeWidth={2.4} aria-hidden="true" />
            <span className="pop-act">{n.type === 'setup' ? 'Setup ' : ''}{n.side === 'long' ? 'Long' : 'Short'}{price != null && <span className="num"> {fmtPrice(n.symbol ?? '', price)}</span>}</span>
            <Logo symbol={n.symbol ?? `:${name}`} url={details.data?.logo ?? null} />
            <b>{name}</b>
            {n.type === 'signal' ? <><Bars level={n.level} side={n.side} /><span className="sr-only">{n.level}</span></> : <span className="mute">{n.grade}</span>}
          </button>
          <button type="button" className="pop-x" onClick={close} aria-label="Close"><X size={12} strokeWidth={1.8} aria-hidden="true" /></button>
        </>
      )}
    </div>
  )
}
