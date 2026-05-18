import { useEffect, useState } from 'react'
import api from '../utils/api'

export default function RagPage(){
  const [key, setKey] = useState('')
  const [content, setContent] = useState('')
  const [docs, setDocs] = useState([])
  const [notes, setNotes] = useState([])
  const [status, setStatus] = useState('')

  useEffect(()=>{ fetchDocs(); fetchNotes() }, [])

  async function fetchDocs(){
    try{
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE||'http://127.0.0.1:8000'}/api/rag/docs`)
      const j = await res.json()
      setDocs(j.docs||[])
    }catch(e){ setStatus('Failed to fetch docs') }
  }

  async function fetchNotes(){
    try{
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE||'http://127.0.0.1:8000'}/api/notes`)
      const j = await res.json()
      setNotes(j.notes || [])
    }catch(e){ /* ignore */ }
  }

  async function indexOne(){
    if(!key || !content) return setStatus('Key and content required')
    setStatus('Indexing...')
    try{
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE||'http://127.0.0.1:8000'}/api/rag/index`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({key, content})})
      const j = await res.json()
      setStatus('Indexed: '+(j.key||key))
      setKey(''); setContent('');
      fetchDocs()
    }catch(e){ setStatus('Index failed') }
  }

  async function bulkIndexNotes(){
    setStatus('Bulk indexing notes...')
    for(const n of notes){
      try{
        await fetch(`${process.env.NEXT_PUBLIC_API_BASE||'http://127.0.0.1:8000'}/api/rag/index`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({key: 'note-'+n.id, content: n.content})})
      }catch(e){ /* continue */ }
    }
    setStatus('Bulk indexed notes')
    fetchDocs()
  }

  return (
    <div className="p-6 max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">RAG Indexing</h1>
      <div className="mb-4">
        <input placeholder="doc key" value={key} onChange={e=>setKey(e.target.value)} className="border rounded px-3 py-2 mr-2 w-60" />
        <button onClick={indexOne} className="px-3 py-2 bg-cyan-500 text-black rounded">Index</button>
      </div>
      <div className="mb-4">
        <textarea placeholder="content" value={content} onChange={e=>setContent(e.target.value)} className="w-full border rounded px-3 py-2 h-32" />
      </div>
      <div className="mb-6">
        <button onClick={bulkIndexNotes} className="px-3 py-2 bg-violet-500 rounded">Bulk index notes ({notes.length})</button>
        <span className="ml-4 text-slate-400">{status}</span>
      </div>

      <h2 className="text-xl font-semibold mb-3">Indexed docs</h2>
      <div className="space-y-3">
        {docs.map(d=> (
          <div key={d.id} className="p-3 border rounded bg-white/3">
            <div className="text-sm text-slate-400">{d.doc_key} • {d.created_at}</div>
            <div className="mt-2">{d.content}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
