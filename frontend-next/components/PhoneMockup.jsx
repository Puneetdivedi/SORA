import { motion } from 'framer-motion'
import { useState, useRef, useEffect } from 'react'
import { useRouter } from 'next/router'
import api from '../utils/api'

export default function PhoneMockup(){
  const [messages, setMessages] = useState([
    { id: 1, role: 'assistant', text: "Hi — I'm Sora. How can I assist today?" }
  ])
  const [input, setInput] = useState('')
  const [typing, setTyping] = useState(false)
  const [conversationId, setConversationId] = useState(null)
  const scrollRef = useRef(null)

  useEffect(() => {
    if(scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight
  }, [messages, typing])

  async function send(){
    if(!input.trim()) return
    const userMsg = { id: Date.now(), role: 'user', text: input }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setTyping(true)

    // Prefer websocket streaming when available
    let usedWs = false
    try{
      const wsUrl = (process.env.NEXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000').replace('http','ws') + '/ws/chat'
      const ws = new WebSocket(wsUrl)
      usedWs = true
      let partialText = ''
      const ackPromise = new Promise((resolve, reject)=>{
        ws.onmessage = (ev)=>{
          try{
            const msg = JSON.parse(ev.data)
            if(msg.type === 'ack'){
              if(msg.conversation_id) setConversationId(msg.conversation_id)
              resolve(msg.conversation_id)
            } else if(msg.type === 'partial'){
              partialText += msg.chunk
              // update last assistant bubble
              setMessages(prev => {
                const withoutTyping = prev.filter(m => m.id !== 'typing')
                return [...withoutTyping, { id: 'typing', role: 'assistant', text: partialText }]
              })
            } else if(msg.type === 'done'){
              ws.close()
            } else if(msg.type === 'error'){
              ws.close()
            }
          }catch(e){ }
        }
        ws.onopen = ()=>{
          ws.send(JSON.stringify({message: userMsg.text, conversation_id: conversationId}))
        }
        ws.onerror = ()=>{ reject(new Error('ws error')) }
      })
      await ackPromise
      // wait a short moment for streaming to finish
      await new Promise(r=>setTimeout(r, 300))
      // replace typing bubble id with final
      setMessages(prev => prev.map(m => m.id === 'typing' ? { ...m, id: Date.now()+1 } : m))
    }catch(e){
      usedWs = false
    }

    if(!usedWs){
      try{
        const data = await api.sendMessage(userMsg.text)
        const assistantText = data.response || 'No response'
        if(data.conversation_id) setConversationId(data.conversation_id)
        setMessages(prev => [...prev, { id: Date.now()+1, role: 'assistant', text: assistantText }])
      // play TTS (demo) if available
      try{
        const b64 = await api.ttsSpeak(assistantText)
        if(b64){
          const audio = new Audio('data:audio/wav;base64,'+b64)
          audio.play().catch(()=>{})
        }
      }catch(e){
        // ignore TTS errors in demo
      }
    }catch(err){
      setMessages(prev => [...prev, { id: Date.now()+1, role: 'assistant', text: "Unable to reach backend." }])
    }finally{
      setTyping(false)
    }
  }

  return (
    <div className="w-[380px] max-w-[48vw]">
      <motion.div
        initial={{ scale: 0.96, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.6 }}
        className="rounded-3xl border border-white/6 shadow-2xl overflow-hidden bg-gradient-to-b from-slate-800/40 to-slate-900/40"
      >
        <div className="p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-cyan-400 to-violet-500 flex items-center justify-center text-slate-900 font-bold">S</div>
            <div className="flex-1 overflow-auto pr-2" ref={scrollRef}>
              <div className="space-y-3">
                {messages.map(m => (
                  <div key={m.id} className={`inline-block p-3 rounded-xl max-w-[78%] ${m.role==='assistant' ? 'bg-white/6 text-cyan-100' : 'ml-auto bg-gradient-to-r from-cyan-400 to-violet-400 text-slate-900'}`}>
                    {m.text}
                  </div>
                ))}
                {typing && <div className="inline-block bg-white/6 text-cyan-100 p-3 rounded-xl max-w-[20%]">• • •</div>}
              </div>
            </div>

            <div className="pt-3">
              <div className="flex gap-3 items-center">
                <input value={input} onChange={e=>setInput(e.target.value)} placeholder="Ask Sora anything..." className="flex-1 rounded-full px-4 py-3 bg-white/6 placeholder:text-slate-300 focus:outline-none" onKeyDown={e=>{if(e.key==='Enter') send()}} />
                <button onClick={send} className="rounded-full px-4 py-2 bg-gradient-to-r from-cyan-400 to-violet-500 text-slate-900 font-semibold">Send</button>
                <button onClick={()=>{ setMessages(prev=>[...prev, { id: Date.now()+2, role: 'assistant', text: 'Voice demo: listening... (not implemented)' }]) }} className="rounded-full p-2 bg-white/5 text-slate-200">🎤</button>
              </div>
            </div>
          </div>
        </div>
      </motion.div>
      <nav className="mt-4 flex gap-2 justify-between">
        {/* bottom nav duplicate for full page navigation */}
        <BottomNav />
      </nav>
    </div>
  )
}

function BottomNav(){
  const router = useRouter()
  const path = router.pathname
  const items = [
    { key: 'chat', label: 'Chat', href: '/chat' },
    { key: 'notes', label: 'Notes', href: '/notes' },
    { key: 'reminders', label: 'Reminders', href: '/reminders' },
    { key: 'plan', label: 'Plan', href: '/plan' },
  ]

  return (
    <div className="w-full flex gap-2">
      {items.map(i => (
        <button key={i.key} onClick={()=>router.push(i.href)} className={`flex-1 py-2 rounded-lg font-semibold ${path===i.href ? 'bg-cyan-500 text-black' : 'bg-white/5 text-slate-300'}`}>
          {i.label}
        </button>
      ))}
    </div>
  )
}
