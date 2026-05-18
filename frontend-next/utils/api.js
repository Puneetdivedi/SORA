const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000'

function getConvId(){
  try{ return localStorage.getItem('sora_conv_id') }
  catch(e){ return null }
}

function setConvId(id){
  try{ localStorage.setItem('sora_conv_id', id) }catch(e){}
}

export async function sendMessage(message){
  const conversation_id = getConvId()
  const payload = { message }
  if(conversation_id) payload.conversation_id = conversation_id

  const res = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)
  })
  if(!res.ok) throw new Error('Network error')
  const data = await res.json()
  if(data.conversation_id) setConvId(data.conversation_id)
  return data
}

export function clearConversation(){
  try{ localStorage.removeItem('sora_conv_id') }catch(e){}
}

export async function ttsSpeak(text){
  const res = await fetch(`${API_BASE}/api/voice/tts`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({text})})
  if(!res.ok) throw new Error('TTS error')
  const data = await res.json()
  return data.audio_base64
}

export async function ragIndex(key, content){
  const res = await fetch(`${API_BASE}/api/rag/index`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({key, content})})
  if(!res.ok) throw new Error('RAG index error')
  return res.json()
}

export async function ragList(){
  const res = await fetch(`${API_BASE}/api/rag/docs`)
  if(!res.ok) throw new Error('RAG list error')
  return res.json()
}

export async function ragQuery(query){
  const res = await fetch(`${API_BASE}/api/rag/query`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({query})})
  if(!res.ok) throw new Error('RAG query error')
  return res.json()
}

// Game helpers
export async function generateGameKey(allowed_levels){
  const res = await fetch(`${API_BASE}/api/game/generate-key`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({allowed_levels})})
  if(!res.ok) throw new Error('generate key failed')
  return res.json()
}

export async function unlockLevel(key, level){
  const res = await fetch(`${API_BASE}/api/game/unlock`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({key, level})})
  if(!res.ok) throw new Error('unlock failed')
  return res.json()
}

export async function submitScore(name, score, level){
  const res = await fetch(`${API_BASE}/api/game/score`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({name, score, level})})
  if(!res.ok) throw new Error('submit score failed')
  return res.json()
}

export async function getLeaderboard(){
  const res = await fetch(`${API_BASE}/api/game/leaderboard`)
  if(!res.ok) throw new Error('leaderboard failed')
  return res.json()
}

export default { sendMessage, clearConversation }
