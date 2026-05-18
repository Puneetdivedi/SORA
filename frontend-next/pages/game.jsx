import { useState } from 'react'
import GameBoard from '../components/GameBoard'
import api from '../utils/api'

export default function GamePage(){
  const [level, setLevel] = useState(1)
  const [key, setKey] = useState('')
  const [player, setPlayer] = useState('')
  const [message, setMessage] = useState('')
  const [unlocked, setUnlocked] = useState(false)
  const [showLeaderboard, setShowLeaderboard] = useState(false)
  const [leaders, setLeaders] = useState([])

  async function tryUnlock(l){
    setMessage('Checking key...')
    try{
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE||'http://127.0.0.1:8000'}/api/game/unlock`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({key, level: l})})
      const j = await res.json()
      if(j.unlocked) { setUnlocked(true); setMessage('Level unlocked') }
      else setMessage('Key invalid: '+(j.reason||'denied'))
    }catch(e){ setMessage('Error validating key') }
  }

  async function onWin(result){
    setMessage('Level cleared! Submit score?')
    // auto-submit demo score
    try{
      await fetch(`${process.env.NEXT_PUBLIC_API_BASE||'http://127.0.0.1:8000'}/api/game/score`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({name: player || 'anon', score: result.score, level: result.level})})
      setMessage('Score submitted!')
    }catch(e){ setMessage('Failed to submit score') }
  }

  async function fetchLeaderboard(){
    try{
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE||'http://127.0.0.1:8000'}/api/game/leaderboard`)
      const j = await res.json()
      setLeaders(j.leaders||[])
      setShowLeaderboard(true)
    }catch(e){ setMessage('Failed to fetch leaderboard') }
  }

  return (
    <div style={{padding:20, fontFamily:'Inter, system-ui, sans-serif', color:'#e6eef2'}}>
      <h1 style={{marginBottom:6}}>Sora Mini-Game</h1>
      <p style={{marginTop:0, marginBottom:12, color:'#9fbab5'}}>Minimal palette interactive demo — unlock next levels with API keys.</p>

      <div style={{display:'flex',gap:16}}>
        <div>
          <GameBoard level={level} onWin={onWin} />
          <div style={{marginTop:12, display:'flex', gap:8, alignItems:'center'}}>
            <input placeholder="player name" value={player} onChange={e=>setPlayer(e.target.value)} style={{padding:8, borderRadius:8, border:'1px solid rgba(255,255,255,0.06)', background:'#0b0d10', color:'#e6eef2'}} />
            <input placeholder="api key (optional)" value={key} onChange={e=>setKey(e.target.value)} style={{padding:8, borderRadius:8, border:'1px solid rgba(255,255,255,0.06)', background:'#0b0d10', color:'#e6eef2'}} />
            <button onClick={()=>tryUnlock(level)} style={{padding:'8px 12px', borderRadius:8, background:'#63e6d8', color:'#031018', fontWeight:700}}>Unlock</button>
          </div>
          <div style={{marginTop:8, color:'#9fbab5'}}>{message}</div>
        </div>

        <div style={{width:280}}>
          <div style={{background:'#071014', padding:12, borderRadius:12}}>
            <h3 style={{marginTop:0}}>Controls</h3>
            <ul style={{marginTop:6, color:'#9fbab5'}}>
              <li>Click cyan targets to score.</li>
              <li>Reach required score before time runs out.</li>
              <li>Use API key to unlock higher levels.</li>
            </ul>
            <div style={{marginTop:12}}>
              <button onClick={()=>setLevel(l=>Math.max(1,l-1))} style={{marginRight:8,padding:8,borderRadius:8}}>Prev</button>
              <button onClick={()=>setLevel(l=>l+1)} style={{padding:8,borderRadius:8}}>Next (requires key)</button>
            </div>
            <div style={{marginTop:12}}>
              <button onClick={fetchLeaderboard} style={{padding:8,borderRadius:8, background:'#63e6d8', color:'#031018', fontWeight:700}}>Leaderboard</button>
            </div>
          </div>

          {showLeaderboard && (
            <div style={{marginTop:12, background:'#071014', padding:12, borderRadius:12}}>
              <h4 style={{marginTop:0}}>Leaderboard</h4>
              <ol>
                {leaders.map((r,i)=> (
                  <li key={i} style={{color:'#9fbab5'}}>{r.player_name} — {r.score} (L{r.level})</li>
                ))}
              </ol>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
