// The Signals kind of the Screener popup: every strategy written in code, by the symbol it holds or trades next. They act on whole baskets by the
// clock, so there is no entry, stop and target to grade as in a scan: the signal is what the strategy itself does on paper.
import { ChartCandlestick, ChevronRight } from 'lucide-react'
import { Fragment, useMemo, useState } from 'react'
import { api, useQuery, type Meta, type ScanKind, type SignalMarket, type SignalRow, type SignalTable } from '../api'
import { Info, More, Notice, Segmented, Skeleton } from '../components/ui'
import { Strength } from '../components/Strength'
import { fmtDate, fmtPrice } from '../lib/format'
import { nextText, NO_VOTE, votesText, whyText } from '../lib/signals'

const STEP = 60, FEW = 8
const SIDE = { long: 'Long', short: 'Short', hedged: 'Hedged' } as const

function Detail({ row, table, tz }: { row: SignalRow; table: SignalTable; tz: string }) {
  const votes = row.reasons.filter((r) => r.role === 'view'), rest = row.reasons.filter((r) => r.role !== 'view')
  const next = row.signals.filter((s) => s.next && s.next.does !== 'resize')
  const names = (rules: string[]) => rules.map((r) => table.accounts[r].name).join(', ')
  return (
    <tr className="scn-detail"><td colSpan={6}>
      <ul className="sig-list">
        {votes.map((r) => (
          <li key={r.idea}>
            <span className="ts-grade" data-grade={r.grade} aria-label={`Grade ${r.grade}`}>{r.grade}</span>
            <b className={r.side === 'long' ? 'up' : 'dn'}>{r.side && SIDE[r.side]}</b>
            <span className="sig-who"><b>{r.name}</b> <span className="mute">{names(r.rules)}</span></span>
            <span>{r.text}{r.why && <span className="mute"> Its order says: {r.why}.</span>}</span>
            <span className="mute">Leaves {r.exit}{r.stop != null && row.symbol ? `, stop ${fmtPrice(row.symbol, r.stop)}` : ''}{r.since ? `. In since ${fmtDate(r.since, tz)}` : ''}.</span>
          </li>
        ))}
      </ul>
      {next.length > 0 && <p className="sig-foot">Next: {next.slice(0, 4).map((s) => `${table.accounts[s.rule].name}, ${nextText(s.next)?.toLowerCase()}`).join('; ')}{next.length > 4 ? `; ${next.length - 4} more` : ''}.</p>}
      {rest.length > 0 && (
        <div className="sig-foot"><More label={`${rest.length} on this symbol without a vote`}>
          {rest.map((r) => <p key={r.idea}><b>{r.name}</b> ({names(r.rules)}). {r.role === 'low' && r.side && <><b className={r.side === 'long' ? 'up' : 'dn'}>{SIDE[r.side]}</b>, grade {r.grade}: {r.text} </>}{r.role !== 'view' && NO_VOTE[r.role]}</p>)}
        </More></div>
      )}
    </td></tr>
  )
}

const FILTERS = ['All', 'Strong', 'New today', 'Next orders']

/** `hold`: only the ideas held that long, a short list on top of the swing or intraday scan. */
export function SignalsView({ market, label, meta, hold, onChart }: { market: SignalMarket; label: string; meta: Meta; hold?: ScanKind; onChart: (symbol: string) => void }) {
  const q = useQuery(`signals:${market}:${hold ?? ''}`, () => api.signals(market, hold), 120_000)
  const [find, setFind] = useState(''), [only, setOnly] = useState('All'), [open, setOpen] = useState<string | null>(null), [shown, setShown] = useState(hold ? FEW : STEP)
  const rows = useMemo(() => {
    const word = find.trim().toLowerCase(), accounts = q.data?.accounts ?? {}
    return (q.data?.rows ?? []).filter((r) => (only === 'All' || (only === 'Strong' ? r.level === 'Strong' : (only === 'New today' ? r.new : r.next) > 0))
      && (!word || r.ticker.toLowerCase().includes(word) || r.reasons.some((x) => x.name.toLowerCase().includes(word)) || r.signals.some((s) => accounts[s.rule].name.toLowerCase().includes(word))))
  }, [q.data, find, only])
  const t = q.data
  if (!t) return q.error
    ? <Notice title="The signals did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
    : <div className="sig-wait"><Skeleton w="100%" h={36} /><Skeleton w="100%" h={36} /><Skeleton w="100%" h={36} /></div>
  const active = new Set(t.rows.flatMap((r) => r.signals.map((s) => s.rule))).size
  return (
    <>
      <p className="scn-note">
        {active === 1 ? '1 strategy' : `${active} strategies`} on {t.rows.length} {label} {t.rows.length === 1 ? 'symbol' : 'symbols'}, the strongest agreement first.
        <Info label="How strength is counted">Strategies that share an idea have one vote, and only grade A strategies vote. The rest and hedges are listed without a vote. Strong: three or more ideas of different kinds agree and
          little speaks against it. Medium: two agree. Weak: one alone. It measures agreement; an older version that let every grade vote did not reliably earn more when Strong, and this one is not tested on new days yet. These strategies trade on paper and leave by their own rule,
          so there is no fixed target. No bot trades from this list.</Info>
      </p>
      <div className="sig-bar">
        <input className="input scr-search" type="search" placeholder="Search a symbol or strategy" aria-label="Search a symbol or strategy" value={find}
          onChange={(e) => { setFind(e.target.value); setShown(STEP) }} />
        <Segmented options={FILTERS} value={only} onChange={(v) => { setOnly(v); setShown(STEP) }} label="Which signals" />
      </div>
      {rows.length ? (
        <div className="scn-wrap">
          <table className="scn-table sig-table">
            <thead><tr>
              <th scope="col" className="scn-left">Symbol</th><th scope="col" className="scn-left">Signal</th><th scope="col" className="scn-left">Why</th>
              <th scope="col" className="scn-left">Agreement</th><th scope="col">Price</th><th scope="col"><span className="sr-only">Chart</span></th>
            </tr></thead>
            <tbody>
              {rows.slice(0, shown).map((r) => {
                const on = open === r.ticker
                return (
                  <Fragment key={r.ticker}>
                    <tr className="scn-row" onClick={(e) => { if (!(e.target as Element).closest('button')) setOpen(on ? null : r.ticker) }}>
                      <th scope="row" className="scn-left">
                        <button type="button" className="scn-name" aria-expanded={on} onClick={() => setOpen(on ? null : r.ticker)}><ChevronRight size={14} strokeWidth={1.8} aria-hidden="true" /><b>{r.ticker}</b></button>
                      </th>
                      <td className="scn-left"><Strength level={r.level} side={r.side} /></td>
                      <td className="scn-left sig-why">{r.level ? whyText(r) : <span className="mute">{r.reasons[0] && r.reasons[0].role !== 'view' ? NO_VOTE[r.reasons[0].role] : ''}</span>}</td>
                      <td className="scn-left">{r.level ? votesText(r) : <span className="mute">—</span>}{r.new > 0 && <span className="sig-new">New</span>}</td>
                      <td className="num">{r.price != null ? fmtPrice(r.symbol ?? '', r.price) : <span className="mute">—</span>}</td>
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
      ) : <p className="scn-empty mute">{find ? 'Nothing matches that search.' : only === 'All' ? hold ? `None of your new ${label} strategies has ${hold === 'swing' ? 'a swing' : 'an intraday'} signal now.` : `No strategy holds ${label} now. Each one buys when its own rule says so.` : only === 'Strong' ? 'No symbol has three different ideas behind it now.' : only === 'New today' ? 'No strategy changed sides in the last 24 hours.' : 'No order is written down now.'}</p>}
      {!hold && t.idle.length > 0 && (
        <More label={`${t.idle.length} of these strategies hold nothing now`}><p>{t.idle.map((r) => t.accounts[r].name).join(', ')}.</p></More>
      )}
    </>
  )
}
