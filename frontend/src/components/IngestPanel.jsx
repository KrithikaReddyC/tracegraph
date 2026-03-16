import { useState } from 'react'
import axios from 'axios'

export default function IngestPanel({ onIngested }) {
  const [form, setForm] = useState({ url: '', title: '', content: '' })
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  const submit = async () => {
    if (!form.url || !form.content) return
    setLoading(true)
    try {
      const { data } = await axios.post('/api/ingest', form)
      setStatus({ ok: true, msg: `Ingested! Graph: ${data.graph_nodes} nodes, ${data.graph_edges} edges` })
      setForm({ url: '', title: '', content: '' })
      onIngested?.()
    } catch (e) {
      setStatus({ ok: false, msg: e.response?.data?.detail || e.message })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-4">
      <h2 className="text-lg font-semibold text-gray-200">Add a page to your graph</h2>

      {[
        { key: 'url',     label: 'URL',     placeholder: 'https://example.com/article' },
        { key: 'title',   label: 'Title',   placeholder: 'Article title' },
      ].map(({ key, label, placeholder }) => (
        <div key={key} className="flex flex-col gap-1">
          <label className="text-xs text-gray-400">{label}</label>
          <input
            className="bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-indigo-500"
            placeholder={placeholder}
            value={form[key]}
            onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))}
          />
        </div>
      ))}

      <div className="flex flex-col gap-1">
        <label className="text-xs text-gray-400">Page Content</label>
        <textarea
          rows={8}
          className="bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-indigo-500 resize-none"
          placeholder="Paste the page text here..."
          value={form.content}
          onChange={e => setForm(f => ({ ...f, content: e.target.value }))}
        />
      </div>

      <button
        onClick={submit}
        disabled={loading || !form.url || !form.content}
        className="px-5 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-sm disabled:opacity-50 self-start"
      >
        {loading ? 'Adding...' : 'Add to Graph'}
      </button>

      {status && (
        <p className={`text-sm ${status.ok ? 'text-emerald-400' : 'text-red-400'}`}>
          {status.msg}
        </p>
      )}
    </div>
  )
}
