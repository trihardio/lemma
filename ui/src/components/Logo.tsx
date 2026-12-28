// The logo of a coin or a company, or its first letter on its own colour when no free source has one.
import { useEffect, useState } from 'react'
import { tickerOf } from '../lib/format'
import './symbol-details.css' // .sd-logo

export function Logo({ symbol, url }: { symbol: string; url: string | null }) {
  const [bad, setBad] = useState(false)
  useEffect(() => setBad(false), [url])
  const t = tickerOf(symbol)
  if (url && !bad) return <img className="sd-logo" src={url} alt="" referrerPolicy="no-referrer" onError={() => setBad(true)} />
  const hue = [...t].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) % 360, 7)
  return <span className="sd-logo" style={{ background: `hsl(${hue} 42% 34%)` }} aria-hidden="true">{t.replace(/^\d+/, '').charAt(0)}</span>
}
