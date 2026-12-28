// How strong a symbol's signals are: the side, three bars and the word (src/lemma/forwardtest/signals.py, `strength`).
import type { SignalRead } from '../api'
import './pops.css'

const BARS = { Strong: 3, Medium: 2, Weak: 1, Split: 0 } as const

export function Bars({ level, side }: Pick<SignalRead, 'level' | 'side'>) {
  return <span className="str-bars" data-side={side ?? undefined} aria-hidden="true">{[1, 2, 3].map((n) => <i key={n} data-on={n <= BARS[level ?? 'Split'] || undefined} />)}</span>
}

export function Strength({ level, side }: Pick<SignalRead, 'level' | 'side'>) {
  if (!level) return <span className="mute">No view</span>
  return (
    <span className="str">
      <b className={side === 'long' ? 'up' : side === 'short' ? 'dn' : 'mute'}>{side === 'long' ? 'Long' : side === 'short' ? 'Short' : 'Split'}</b>
      <Bars level={level} side={side} />
      <span className="mute">{level === 'Split' ? 'They disagree' : level}</span>
    </span>
  )
}
