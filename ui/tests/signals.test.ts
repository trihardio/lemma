// lib/signals.ts: the words and chart marks of the strategies written in code (D-254).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { nextText, shareText, readText, signalMarks, votesText, whyText } from '../src/lib/signals.ts'

test('the words say which way and when', () => {
  assert.deepEqual([readText({ side: 'long', level: 'Strong' }), readText({ side: null, level: 'Split' }), readText({ side: null, level: null })], ['long, strong', 'split', 'no view'])
  assert.deepEqual([votesText({ for: 3, against: 1 }), votesText({ for: 1, against: 0 })], ['3 ideas agree, 1 against', '1 idea'])
  const idea = (name: string, side: 'long' | 'short', role: 'view' | 'hedge' = 'view') => ({ idea: name, name, side, role, text: `${name}.` }) as never
  assert.equal(whyText({ side: 'long', reasons: [idea('A', 'long'), idea('B', 'short'), idea('C', 'long', 'hedge')] }), 'A.')
  assert.equal(whyText({ side: 'long', reasons: ['A', 'B', 'C', 'D'].map((n) => idea(n, 'long')) }), 'A, B, C, 1 more')
  assert.deepEqual([shareText(0.0201), shareText(0.0004)], ['2.0% of its money', 'under 0.1% of its money'])
  const n = { side: 'long' as const, why: null, weight: 0.1 }
  assert.equal(nextText({ ...n, does: 'enter', at: 'open' }), 'Buys at the next open')
  assert.equal(nextText({ ...n, does: 'exit', side: 'short', at: 'close' }), 'Buys back at the next close')
  assert.equal(nextText({ ...n, does: 'enter', at: 'at 47475.7 or lower' }), 'Buys at 47475.7 or lower')
  assert.equal(nextText(null), null)
})

test('one mark a candle and side; one strategy alone also shows its way out', () => {
  const c = (t: number, rule: string, side: 'long' | 'short' | null) => ({ t, rule, side, was: null, price: null })
  const list = [c(11, 'a', 'long'), c(12, 'b', 'long'), c(13, 'c', 'short'), c(25, 'a', null), c(2, 'a', 'long')]
  const at = (t: number) => (t < 10 ? null : Math.floor(t / 10) * 10)
  assert.deepEqual(signalMarks(list, null, at), [{ t: 10, side: 'long', n: 2 }, { t: 10, side: 'short', n: 1 }])
  assert.deepEqual(signalMarks(list, 'a', at), [{ t: 10, side: 'long', n: 1 }, { t: 20, side: 'out', n: 1 }])
})
