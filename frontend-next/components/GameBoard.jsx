import { useEffect, useRef, useState } from 'react'

export default function GameBoard({ level=1, onWin }){
  // simple click-target game: targets appear, click N targets within time
  const [targets, setTargets] = useState([])
  const [score, setScore] = useState(0)
  const [timeLeft, setTimeLeft] = useState(10 - level) // higher level less time
  const timerRef = useRef(null)
  const needed = 5 + level*2

  useEffect(()=>{
    setScore(0)
    setTargets([])
    setTimeLeft(Math.max(4, 10 - level))
    timerRef.current = setInterval(()=>{
      setTimeLeft(t=>{
        if(t<=1){
          clearInterval(timerRef.current)
          return 0
        }
        return t-1
      })
    },1000)
    return ()=> clearInterval(timerRef.current)
  },[level])

  useEffect(()=>{
    if(timeLeft>0){
      // spawn a random target occasionally
      const id = setTimeout(()=>{
        const newT = { id: Date.now(), x: Math.random()*80 + 10, y: Math.random()*60 + 10 }
        setTargets(t=>[...t, newT].slice(-6))
      }, 800 - level*60)
      return ()=> clearTimeout(id)
    } else {
      // time ended
      if(score >= needed){
        onWin && onWin({level, score})
      }
    }
  },[timeLeft, level, score])

  function clickTarget(id){
    setTargets(t=>t.filter(x=>x.id!==id))
    setScore(s=>s+1)
  }

  return (
    <div style={{width:340, height:520, borderRadius:18, background:'#0b0d10', padding:18, color:'#e6eef2'}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',marginBottom:12}}>
        <div style={{fontWeight:700}}>Level {level}</div>
        <div style={{fontSize:12,opacity:0.7}}>Time: {timeLeft}s</div>
      </div>
      <div style={{height:400, position:'relative', borderRadius:12, background:'#0f1316', overflow:'hidden'}}>
        {targets.map(t=> (
          <button key={t.id} onClick={()=>clickTarget(t.id)} style={{position:'absolute', left: `${t.x}%`, top:`${t.y}%`, transform:'translate(-50%,-50%)', background:'#63e6d8', border:'none', borderRadius:'50%', width:48, height:48, boxShadow:'0 6px 18px rgba(99,230,216,0.14)'}}>
            
          </button>
        ))}
      </div>
      <div style={{display:'flex',justifyContent:'space-between',marginTop:12}}>
        <div>Score: {score}</div>
        <div>Need: {needed}</div>
      </div>
    </div>
  )
}
