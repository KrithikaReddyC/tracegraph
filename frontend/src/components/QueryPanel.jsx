import { useState } from 'react'
import axios from 'axios'

export default function QueryPanel() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const ask = async () => {
    if (!question.trim()) return
    setLoading(true)
    try {
      const { data } = await axios.post('/api/query', { question })
      setResult(data)
    } catch (e) {
      setResult({ answer: 'Error: ' + (e.response?.data?.detail || e.message), sources: [] })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-4">
      <h2 className="text-lg font-semibold text-gray-200">Ask your browsing history</h2>
      <div className="flex gap-2">
        <input
          className="flex-1 bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-indigo-500"
          placeholder="What did I read about machine learning?"
          value={question}
          onChange={e => setQuestion(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && ask()}
        />
        <button
          onClick={ask}
          disabled={loading}
          className="px-5 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-sm disabled:opacity-50"
        >
          {loading ? '...' : 'Ask'}
        </button>
      </div>

      {result && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5 flex flex-col gap-3">
          <p className="text-gray-100 text-sm leading-relaxed">{result.answer}</p>
          {result.sources?.length > 0 && (
            <div className="text-xs text-gray-500">
              <span className="text-gray-400 font-medium">Sources: </span>
              {result.sources.map((s, i) => (
                <a key={i} href={s} target="_blank" rel="noreferrer"
                  className="text-indigo-400 hover:underline mr-2">{s}</a>
              ))}
            </div>
          )}
          {result.graph_nodes_used !== undefined && (
            <p className="text-xs text-gray-600">Graph nodes in context: {result.graph_nodes_used}</p>
          )}
        </div>
      )}
    </div>
  )
}
