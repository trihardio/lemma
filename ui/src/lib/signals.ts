// The words and chart marks of the signals of strategies written in code (GET /api/signals, src/lemma/forwardtest/signals.py).
import type { Signal, SignalChange, SignalRead, SignalReason } from '../api'

/** "long, strong": the one-line reading for the chart. */
export const readText = (r: Pick<SignalRead, 'side' | 'level'>): string => (!r.level ? 'no view' : r.side ? `${r.side}, ${r.level.toLowerCase()}` : 'split')

/** "Buying and funding, Crowd forced out, 2 more": the ideas on the winning side, by name; a lone idea says its reason. */
export const whyText = (r: Pick<SignalRead, 'side' | 'reasons'>): string => {
  const votes = r.reasons.filter((x) => x.role === 'view' && (!r.side || x.side === r.side))
  return votes.length === 1 ? votes[0].text ?? votes[0].name : votes.slice(0, 3).map((x) => x.name).join(', ') + (votes.length > 3 ? `, ${votes.length - 3} more` : '')
}

/** "2.0% of its money"; a sliver is not called zero. */
export const shareText = (w: number): string => `${w < 0.001 ? 'under 0.1' : (w * 100).toFixed(1)}% of its money`

const WHEN: Record<string, string> = { open: 'at the next open', close: 'at the next close' }

/** What a strategy will do next: "Buys at the next open". Null when it has nothing written down. */
export const nextText = (n: Signal['next']): string | null => {
  if (!n) return null
  const does = n.does === 'resize' ? 'Changes its size' : n.does === 'exit' ? (n.side === 'short' ? 'Buys back' : 'Sells') : n.side === 'short' ? 'Sells short' : 'Buys'
  return n.at ? `${does} ${WHEN[n.at] ?? n.at}` : does
}

export interface SignalMark { t: number; side: 'long' | 'short' | 'out'; n: number }
/** The changes as marks, one for each candle and side. `rule`: only that strategy's. `at` gives a time's candle, null when it is off the chart. */
export function signalMarks(changes: SignalChange[], rule: string | null, at: (t: number) => number | null): SignalMark[] {
  const out = new Map<string, SignalMark>()
  for (const c of changes) {
    if (rule && c.rule !== rule) continue
    const side = c.side === 'long' || c.side === 'short' ? c.side : 'out'
    if (side === 'out' && !rule) continue // for all strategies together only new sides are marked
    const t = at(c.t)
    if (t === null) continue
    const m = out.get(`${t}${side}`)
    if (m) m.n += 1
    else out.set(`${t}${side}`, { t, side, n: 1 })
  }
  return [...out.values()].sort((a, b) => a.t - b.t)
}

/** "3 ideas agree, 1 against". */
export const votesText = (r: Pick<SignalRead, 'for' | 'against'>): string =>
  `${r.for} ${r.for === 1 ? 'idea' : 'ideas agree'}${r.against ? `, ${r.against} against` : ''}`

/** Why an idea that is on the symbol has no vote. */
export const NO_VOTE: Record<Exclude<SignalReason['role'], 'view'>, string> = {
  low: 'Not grade A, so no vote.', split: 'Its own versions disagree.', hedge: 'Only a hedge, not a view on the price.', copy: 'Adds up the other strategies.',
  waiting: 'Waits for a crash, far below the price.', leaving: 'On its way out.', stopped: 'Hit its loss limit: no real money.',
}
