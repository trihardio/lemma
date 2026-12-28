// Beside the chart: every strategy written in code that holds the open symbol or trades it next. Pressing one shows only its arrows on the chart.
import { useState } from 'react'
import { api, useQuery } from '../api'
import { prefs } from '../chart/prefs'
import { fmtDate, tickerOf } from '../lib/format'
import { nextText, shareText, votesText } from '../lib/signals'
import { setState } from '../lib/store'
import { BOOK_KEY } from '../tester/groups'
import { Strength } from './Strength'
import { Info, Notice, Skeleton } from './ui'
import '../tester/tester.css' // .ts-grade

const FEW = 6
const SIDE = { long: 'Long', short: 'Short', hedged: 'Hedged' } as const

export function SymbolSignals({ symbol, tz, picked }: { symbol: string; tz: string; picked: string | null }) {
  const q = useQuery(`symbol-signals:${symbol}`, () => api.symbolSignals(symbol), 120_000), d = q.data
  const [all, setAll] = useState(false)
  const arrows = prefs.use((p) => p.signals)
  const only = d?.now.some((s) => BOOK_KEY + s.rule === picked) || d?.changes.some((c) => BOOK_KEY + c.rule === picked)
  return (
    <section className="sys" aria-label="Strategies on this symbol">
      <header className="sys-head">
        <h3>Strategies on {tickerOf(symbol)}
          <Info label="Where these come from">What each strategy written in code does with pretend money: the side it holds now, or its next order. Most are not proven yet.
            {d?.began ? ` Arrows mark each change since ${fmtDate(d.began, tz)}, when the record began; earlier ones only where the account kept a date.` : ''}</Info></h3>
        <button type="button" className="pc-toggle" aria-pressed={arrows} onClick={() => prefs.set({ signals: !arrows })}>{arrows ? 'Arrows on' : 'Arrows off'}</button>
      </header>
      {!d ? (q.error ? <Notice title="The signals did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
        : <div className="ev-pad"><Skeleton h={54} /></div>)
        : !d.now.length ? <p className="ev-pad mute">None of them holds it or has an order for it now.</p>
        : (
          <>
            <p className="sys-sum"><Strength level={d.level} side={d.side} />{d.level && <span className="mute"> {votesText(d)}</span>}</p>
            {d.reasons.some((r) => r.role === 'view') && (
              <ul className="sys-why">
                {d.reasons.filter((r) => r.role === 'view').map((r) => <li key={r.idea}><b className={r.side === 'long' ? 'up' : 'dn'}>{r.side === 'long' ? 'Long' : 'Short'}</b> {r.text}</li>)}
              </ul>
            )}
            <ul className="sys-list">
              {d.now.slice(0, all ? undefined : FEW).map((s) => {
                const a = d.accounts[s.rule], key = BOOK_KEY + s.rule, next = nextText(s.next)
                return (
                  <li key={s.rule}>
                    <button type="button" className="sys-row" aria-pressed={picked === key} onClick={() => setState({ strategy: picked === key ? null : key })}>
                      <span className="ts-grade" data-grade={a.grade} aria-label={`Grade ${a.grade}`}>{a.grade}</span>
                      <span className="sys-name">{a.name}</span>
                      <b className={s.side === 'long' ? 'up' : s.side === 'short' ? 'dn' : 'mute'}>{s.side ? SIDE[s.side] : 'Next'}</b>
                      <span className="sys-sub mute">
                        {[s.side && shareText(s.weight), s.side && s.since && `since ${fmtDate(s.since, tz)}`, next, a.no_money && 'no real money'].filter(Boolean).join(' · ')}
                      </span>
                    </button>
                  </li>
                )
              })}
            </ul>
            {d.now.length > FEW && <button type="button" className="btn btn-quiet btn-sm sys-more" onClick={() => setAll(!all)}>{all ? 'Show fewer' : `Show all ${d.now.length}`}</button>}
          </>
        )}
      {only && arrows && <p className="ev-pad mute">The chart shows this strategy's arrows only. <button type="button" className="btn btn-quiet btn-sm" onClick={() => setState({ strategy: null })}>Show every strategy's</button></p>}
    </section>
  )
}
