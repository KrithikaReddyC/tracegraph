import { useEffect, useState, useCallback } from 'react'
import ReactFlow, { Background, Controls, MiniMap, useNodesState, useEdgesState } from 'reactflow'
import 'reactflow/dist/style.css'
import axios from 'axios'

const NODE_COLORS = { page: '#6366f1', entity: '#10b981' }

function toFlow(data) {
  const nodes = data.nodes.map((n, i) => ({
    id: n.id,
    data: { label: n.title || n.text || n.id.slice(0, 30) },
    position: { x: (i % 10) * 180, y: Math.floor(i / 10) * 120 },
    style: {
      background: NODE_COLORS[n.type] || '#374151',
      color: '#fff', border: 'none', borderRadius: 8,
      fontSize: 11, padding: '6px 10px', maxWidth: 160,
    },
  }))
  const edges = data.edges.map((e, i) => ({
    id: `e${i}`,
    source: e.source,
    target: e.target,
    label: e.relation,
    style: { stroke: '#4b5563' },
    labelStyle: { fontSize: 9, fill: '#9ca3af' },
  }))
  return { nodes, edges }
}

export default function GraphView() {
  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])
  const [stats, setStats] = useState({ nodes: 0, edges: 0 })

  useEffect(() => {
    axios.get('/api/graph').then(({ data }) => {
      const { nodes: n, edges: e } = toFlow(data)
      setNodes(n)
      setEdges(e)
      setStats({ nodes: data.nodes.length, edges: data.edges.length })
    })
  }, [])

  return (
    <div className="flex flex-col gap-3 h-full">
      <div className="flex gap-4 text-sm text-gray-400">
        <span>Nodes: <b className="text-indigo-400">{stats.nodes}</b></span>
        <span>Edges: <b className="text-indigo-400">{stats.edges}</b></span>
        <span className="flex items-center gap-2 ml-4">
          <span className="w-3 h-3 rounded-full bg-indigo-500 inline-block"/> Pages
          <span className="w-3 h-3 rounded-full bg-emerald-500 inline-block ml-2"/> Entities
        </span>
      </div>
      <div className="flex-1 rounded-xl overflow-hidden border border-gray-800" style={{ height: '70vh' }}>
        <ReactFlow nodes={nodes} edges={edges}
          onNodesChange={onNodesChange} onEdgesChange={onEdgesChange}
          fitView>
          <Background color="#1f2937" gap={20} />
          <Controls />
          <MiniMap nodeColor={n => n.style?.background || '#374151'} maskColor="#0f172a88" />
        </ReactFlow>
      </div>
    </div>
  )
}
