// Files added to a question travel inside its text as marks (src/lemma/core/attachments.py), so a draft, the history and a
// follow-up keep them. On screen the marks are drawn as small previews, never as text.
const MARK = /(?:\n\n|\n)?\[Attached: ([0-9a-f]{12}\/[^\]\n/\\]{1,90})\]/g
const CUT = /\n*\[Attached: [^\]\n]*$/ // the history shortens long questions, sometimes in the middle of a mark

export function splitFiles(question: string): { text: string; files: string[] } {
  return { text: question.replace(MARK, '').replace(CUT, ''), files: [...new Set([...question.matchAll(MARK)].map((m) => m[1]))] }
}
export const joinFiles = (text: string, files: string[]) => (files.length ? `${text}\n\n${files.map((f) => `[Attached: ${f}]`).join('\n')}` : text)

export const fileName = (file: string) => file.slice(file.indexOf('/') + 1)
export const isPicture = (file: string) => /\.(png|jpg|gif|webp)$/.test(file)

/** One line for a list: the words, then the file names. */
export function questionLine(question: string): string {
  const { text, files } = splitFiles(question)
  return files.length ? `${text.trim()} (${files.map(fileName).join(', ')})`.trim() : text
}
