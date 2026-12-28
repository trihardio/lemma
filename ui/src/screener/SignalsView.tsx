// The Signals kind of the Screener popup: every strategy written in code, by the symbol it holds or trades next. They act on whole baskets by the
// clock, so there is no entry, stop and target to grade as in a scan: the signal is what the strategy itself does on paper.
import { ChartCandlestick, ChevronRight } from 'lucide-react'
import { Fragment, useMemo, useState } from 'react'
import { api, useQuery, type Meta, type SignalMarket, type SignalRow, type SignalTable } from '../api'
import { Info, More, Notice, Segmented, Skeleton } from '../components/ui'
import { fmtDate } from '../lib/format'
import { nextText, shareText, sidesText } from '../lib/signals'

const STEP = 60
const SIDE = { long: 'Long', short: 'Short', hedged: 'Hedged' } as const

function Detail({ row, table, tz }: { row: SignalRow; table: SignalTable; tz: string }) {
  return (
    <tr className="scn-detail"><td colSpan={5}>
      <ul className="sig-list">
        {row.signals.map((s) => {
          const a = table.accounts[s.rule], next = nextText(s.next)
          return (
            <li key={s.rule}>
              <span className="ts-grade" data-grade={a.grade} aria-label={`Grade ${a.grade}`}>{a.grade}</span>
              <span className="sig-who"><b>{a.name}</b>{a.no_money && <span className="mute"> · no real money</span>}</span>
              <span className={s.side === 'long' ? 'up' : s.side === 'short' ? 'dn' : 'mute'}>{s.side ? SIDE[s.side] : 'Not in yet'}</span>
              <span className="num mute">{s.side ? shareText(s.weight) : ''}</span>
              <span className="mute">{s.side ? (s.since ? `since ${fmtDate(s.since, tz)}` : `before ${fmtDate(table.began, tz)}`) : ''}</span>
              {next && <span className="sig-next"><b>{next}</b>{s.next?.why && <span className="mute">: {s.next.why}</span>}</span>}
            </li>
          )
        })}
      </ul>
    </td></tr>
  )
}

export function SignalsView({ market, label, meta, onChart }: { market: SignalMarket; label: string; meta: Meta; onChart: (symbol: string) => void }) {
  const q = useQuery(`signals:${market}`, () => api.signals(market), 120_000)
  const [find, setFind] = useState(''), [only, setOnly] = useState('All'), [open, setOpen] = useState<string | null>(null), [shown, setShown] = useState(STEP)
  const rows = useMemo(() => {
    const word = find.trim().toLowerCase(), accounts = q.data?.accounts ?? {}
    return (q.data?.rows ?? []).filter((r) => (only === 'All' || (only === 'New today' ? r.new : r.next) > 0)
      && (!word || r.ticker.toLowerCase().includes(word) || r.signals.some((s) => accounts[s.rule].name.toLowerCase().includes(word))))
  }, [q.data, find, only])
  const t = q.data
  if (!t) return q.error
    ? <Notice title="The signals did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
    : <div className="sig-wait"><Skeleton w="100%" h={36} /><Skeleton w="100%" h={36} /><Skeleton w="100%" h={36} /></div>
  const active = new Set(t.rows.flatMap((r) => r.signals.map((s) => s.rule))).size
  return (
    <>
      <p className="scn-note">
        {active === 1 ? '1 strategy written in code has' : `${active} strategies written in code have`} a signal on {t.rows.length} {label} symbols.
        <Info label="What a signal is here">What the strategy itself does with pretend money: a side it holds now, or an order it has written down. Most are not proven yet, so read them as a paper test,
          not as advice. Several strategies share an idea, so ten longs are not ten separate reasons. No bot trades from this list.</Info>
      </p>
      <div className="sig-bar">
        <input className="input scr-search" type="search" placeholder="Search a symbol or strategy" aria-label="Search a symbol or strategy" value={find}
          onChange={(e) => { setFind(e.target.value); setShown(STEP) }} />
        <Segmented options={['All', 'New today', 'Next orders']} value={only} onChange={(v) => { setOnly(v); setShown(STEP) }} label="Which signals" />
      </div>
      {rows.length ? (
        <div className="scn-wrap">
          <table className="scn-table sig-table">
            <thead><tr>
              <th scope="col" className="scn-left">Symbol</th><th scope="col" className="scn-left">Strategies</th><th scope="col">New today</th>
              <th scope="col" className="scn-left">Next</th><th scope="col"><span className="sr-only">Chart</span></th>
            </tr></thead>
            <tbody>
              {rows.slice(0, shown).map((r) => {
                const on = open === r.ticker, sure = r.long + r.short, next = r.signals.find((s) => s.next && s.next.does !== 'resize')
                return (
                  <Fragment key={r.ticker}>
                    <tr className="scn-row" onClick={(e) => { if (!(e.target as Element).closest('button')) setOpen(on ? null : r.ticker) }}>
                      <th scope="row" className="scn-left">
                        <button type="button" className="scn-name" aria-expanded={on} onClick={() => setOpen(on ? null : r.ticker)}><ChevronRight size={14} strokeWidth={1.8} aria-hidden="true" /><b>{r.ticker}</b></button>
                      </th>
                      <td className="scn-left">
                        <span className="sig-sides">
                          <span className="sig-split" aria-hidden="true">{sure > 0 && <><i data-side="long" style={{ flexGrow: r.long }} /><i data-side="short" style={{ flexGrow: r.short }} /></>}</span>
                          <span className={r.long > r.short ? 'up' : r.short > r.long ? 'dn' : 'mute'}>{sidesText(r)}</span>
                        </span>
                      </td>
                      <td className="num">{r.new || '—'}</td>
                      <td className="scn-left">{next ? <>{nextText(next.next)}{r.next > 1 && <span className="mute"> and {r.next - 1} more</span>}</> : <span className="mute">—</span>}</td>
                      <td>{r.symbol && (
                        <button type="button" className="scr-icon" title="Open the chart" aria-label={`Open the ${r.ticker} chart`} onClick={() => onChart(r.symbol!)}><ChartCandlestick size={15} strokeWidth={1.6} /></button>
                      )}</td>
                    </tr>
                    {on && <Detail row={r} table={t} tz={meta.display_timezone} />}
                  </Fragment>
                )
              })}
            </tbody>
          </table>
          {rows.length > shown && <button type="button" className="btn btn-quiet sig-more" onClick={() => setShown(shown + STEP * 2)}>Show more ({rows.length - shown} left)</button>}
        </div>
      ) : <p className="scn-empty mute">{find ? 'Nothing matches that search.' : only === 'All' ? `No strategy holds ${label} now. Each one buys when its own rule says so.` : only === 'New today' ? 'No strategy changed sides in the last 24 hours.' : 'No order is written down now.'}</p>}
      {t.idle.length > 0 && (
        <More label={`${t.idle.length} of these strategies hold nothing now`}><p>{t.idle.map((r) => t.accounts[r].name).join(', ')}.</p></More>
      )}
    </>
  )
}
