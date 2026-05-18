import Link from 'next/link'
import PhoneMockup from '../components/PhoneMockup'

export default function NotesPage(){
  return (
    <div className="min-h-screen p-6 bg-gradient-to-b from-slate-900 to-slate-800 text-slate-200">
      <main className="max-w-5xl mx-auto">
        <h2 className="text-2xl font-bold mb-4">Notes</h2>
        <div className="grid grid-cols-2 gap-6">
          <div className="p-4 bg-white/5 rounded-lg">Your notes workspace (placeholder)</div>
          <div className="p-4 bg-white/5 rounded-lg">AI summaries & quick actions</div>
        </div>
        <div className="mt-6">
          <Link href="/chat"><a className="text-cyan-400">Back to chat</a></Link>
        </div>
      </main>
    </div>
  )
}
