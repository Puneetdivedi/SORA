import { motion } from 'framer-motion'
import AssistantOrb from './AssistantOrb'
import Link from 'next/link'

export default function Layout({ children }){
  return (
    <div className="min-h-screen bg-gradient-to-b from-[#05060a] to-[#071025] text-slate-100">
      <header className="w-full p-4 flex items-center justify-between max-w-7xl mx-auto">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-cyan-400 to-violet-500 flex items-center justify-center font-extrabold text-black">S</div>
          <div>
            <div className="text-lg font-semibold">Sora</div>
            <div className="text-xs text-slate-400">Futuristic AI Copilot</div>
          </div>
        </div>

        <nav className="flex items-center gap-4">
          <Link href="/chat"><a className="px-3 py-2 rounded-md bg-white/5">Chat</a></Link>
          <Link href="/notes"><a className="px-3 py-2 rounded-md bg-white/5">Notes</a></Link>
          <Link href="/reminders"><a className="px-3 py-2 rounded-md bg-white/5">Reminders</a></Link>
          <Link href="/plan"><a className="px-3 py-2 rounded-md bg-white/5">Planner</a></Link>
        </nav>

        <div className="flex items-center gap-4">
          <button className="px-3 py-2 rounded-md bg-gradient-to-r from-cyan-400 to-violet-400 text-black font-semibold">Wake</button>
          <AssistantOrb />
        </div>
      </header>

      <motion.main initial={{opacity:0,y:8}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-6}} transition={{duration:0.4}} className="max-w-6xl mx-auto p-6">
        {children}
      </motion.main>
    </div>
  )
}
