import { useState } from 'react'
import GraphView from './components/GraphView'
import QueryPanel from './components/QueryPanel'
import IngestPanel from './components/IngestPanel'

export default function App() {
  const [tab, setTab] = useState('graph')
  const [refreshKey, setRefreshKey] = useState(0)

  return (
    <div className="min-h-screen flex flex-col">
      <header className="px-6 py-4 border-b border-gray-800 flex items-center gap-6">
        <h1 className="text-xl font-bold text-indigo-400">⬡ TraceGraph</h1>
        <p className="text-sm text-gray-400">Your browsing history as a knowledge graph</p>
        <nav className="ml-auto flex gap-3">
          {['graph', 'query', 'ingest'].map(t => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-4 py-1.5 rounded text-sm capitalize transition
                ${tab === t ? 'bg-indigo-600 text-white' : 'text-gray-400 hover:text-white'}`}
            >
              {t}
            </button>
          ))}
        </nav>
      </header>

      <main className="flex-1 p-6">
        {tab === 'graph'  && <GraphView key={refreshKey} />}
        {tab === 'query'  && <QueryPanel />}
        {tab === 'ingest' && <IngestPanel onIngested={() => setRefreshKey(k => k + 1)} />}
      </main>
    </div>
  )
}
