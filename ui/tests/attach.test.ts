// lib/attach.ts: a question and its files share one string, and typing never damages either.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { joinFiles, questionLine, splitFiles } from '../src/lib/attach.ts'

const A = '0123456789ab/my chart.png', B = 'ba9876543210/trades (1).csv'

test('what was typed comes back exactly, spaces and new lines at the end included', () => {
  for (const text of ['', 'why ', 'line\n', 'two\n\n', 'a [b] c'])
    assert.deepEqual(splitFiles(joinFiles(text, [A, B])), { text, files: [A, B] })
  assert.equal(joinFiles('hi ', []), 'hi ')
})

test('a list shows the words and the file names, also when the history cut a mark short', () => {
  assert.equal(questionLine(joinFiles('Is this a buy?', [A])), 'Is this a buy? (my chart.png)')
  assert.equal(questionLine(joinFiles('', [A])), '(my chart.png)')
  assert.equal(questionLine('Is this a buy?\n\n[Attached: 0123456789ab/my ch'), 'Is this a buy?')
})
