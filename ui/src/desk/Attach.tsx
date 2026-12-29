// Adding pictures and files to a question, the same in every box that asks an AI: the paperclip, a paste, or a drop.
import { FileText, Paperclip, X } from 'lucide-react'
import { useRef, useState, type ClipboardEvent, type DragEvent } from 'react'
import { api } from '../api'
import { fileName, isPicture, joinFiles, splitFiles } from '../lib/attach'
import './attach.css'

const MAX = 8
const hasFiles = (d: DataTransfer | null) => Boolean(d?.types.includes('Files'))

// a file dropped beside a box would replace the whole app with that file
window.addEventListener('dragover', (e) => { if (hasFiles(e.dataTransfer) && !e.defaultPrevented) { e.preventDefault(); e.dataTransfer!.dropEffect = 'none' } })
window.addEventListener('drop', (e) => { if (hasFiles(e.dataTransfer)) e.preventDefault() })

/** `value` is the question with its marks; `text` is what the box shows. Spread `zone` on the element that takes a paste or a drop. */
export function useAttach(value: string, onChange: (value: string) => void) {
  const { text, files } = splitFiles(value)
  const now = useRef({ value, onChange }) // an upload ends later: it goes into the question as it is then
  now.current = { value, onChange }
  const [adding, setAdding] = useState<string[]>([])
  const [problem, setProblem] = useState('')
  const [over, setOver] = useState(false)
  const put = (t: string, f: string[]) => { const v = joinFiles(t, f); now.current.value = v; now.current.onChange(v) }

  async function add(list: File[]) {
    if (!list.length) return
    const room = Math.max(0, MAX - files.length - adding.length), take = list.slice(0, room)
    setProblem(list.length > room ? `A question takes up to ${MAX} files.` : '')
    setAdding((a) => [...a, ...take.map((f) => f.name)])
    for (const f of take) {
      try {
        const { file } = await api.attach(f)
        const q = splitFiles(now.current.value)
        put(q.text, [...q.files, file])
      } catch (e) {
        setProblem(`${f.name} was not added. ${e instanceof Error ? e.message : String(e)}`)
      }
      setAdding((a) => { const i = a.indexOf(f.name); return a.filter((_, j) => j !== i) })
    }
  }

  const zone = {
    'data-drop': over || undefined,
    onPaste: (e: ClipboardEvent) => {
      const d = e.clipboardData, list = [...d.files]
      if (!list.length || (d.types.includes('text/html') && d.types.includes('text/plain'))) return // cells from Excel come with a picture of themselves: the text is wanted
      e.preventDefault()
      void add(list)
    },
    onDragOver: (e: DragEvent) => { if (hasFiles(e.dataTransfer)) { e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; setOver(true) } },
    onDragLeave: (e: DragEvent) => { if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setOver(false) },
    onDrop: (e: DragEvent) => { if (hasFiles(e.dataTransfer)) { e.preventDefault(); setOver(false); void add([...e.dataTransfer.files]) } },
  }
  return { text, files, adding, problem, zone, busy: adding.length > 0, add, set: (t: string) => { setProblem(''); put(t, splitFiles(now.current.value).files) }, remove: (file: string) => put(text, files.filter((f) => f !== file)) }
}
export type Attach = ReturnType<typeof useAttach>

export function AttachButton({ attach }: { attach: Attach }) {
  const pick = useRef<HTMLInputElement>(null)
  return (
    <>
      <button type="button" className="ask-mic" aria-label="Attach pictures or files" title="Attach pictures or files. You can also paste or drop them." onClick={() => pick.current?.click()}>
        <Paperclip size={18} strokeWidth={2} aria-hidden="true" />
      </button>
      <input ref={pick} type="file" multiple hidden onChange={(e) => { void attach.add([...(e.target.files ?? [])]); e.target.value = '' }} />
    </>
  )
}

function Chip({ file, onRemove }: { file: string; onRemove?: () => void }) {
  const name = fileName(file)
  return (
    <li className="att" title={name}>
      {isPicture(file) ? <img src={`/api/attachments/${file.split('/').map(encodeURIComponent).join('/')}`} alt="" /> : <FileText size={16} strokeWidth={1.6} aria-hidden="true" />}
      <span>{name}</span>
      {onRemove && <button type="button" aria-label={`Remove ${name}`} title="Remove" onClick={onRemove}><X size={14} strokeWidth={1.8} aria-hidden="true" /></button>}
    </li>
  )
}

/** Under or over the box: what is attached, what is still being added, and what went wrong. */
export function AttachList({ attach: { files, adding, problem, remove } }: { attach: Attach }) {
  if (!files.length && !adding.length && !problem) return null
  return (
    <div className="att-tray">
      {(files.length > 0 || adding.length > 0) && (
        <ul className="att-list" aria-label="Attached files">
          {files.map((f) => <Chip key={f} file={f} onRemove={() => remove(f)} />)}
          {adding.map((n, i) => <li key={n + i} className="att" data-adding><Paperclip size={16} strokeWidth={1.6} aria-hidden="true" /><span>Adding {n}</span></li>)}
        </ul>
      )}
      {problem && <p role="alert">{problem}</p>}
    </div>
  )
}

/** A question that was sent: its words, and its files under them. */
export function Asked({ question }: { question: string }) {
  const { text, files } = splitFiles(question)
  return <>{text.trim()}{files.length > 0 && <ul className="att-list" aria-label="Attached files">{files.map((f) => <Chip key={f} file={f} />)}</ul>}</>
}
