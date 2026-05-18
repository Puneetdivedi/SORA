import Head from 'next/head'
import PhoneMockup from '../components/PhoneMockup'
import AssistantOrb from '../components/AssistantOrb'

export default function Home() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-900">
      <Head>
        <title>Sora — Futuristic AI Assistant</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <main className="p-6 w-full max-w-6xl">
        <div className="flex gap-8 items-start">
          <PhoneMockup />
          <section className="flex-1 text-slate-300">
            <div className="mb-6">
              <AssistantOrb />
            </div>
            <h1 className="text-4xl font-extrabold mb-4">Sora — Your Futuristic AI Copilot</h1>
            <p className="mb-6 text-lg">Immersive assistant UI, cinematic animations, and real-time AI interactions.</p>
            <div className="space-y-4">
              <div className="p-4 bg-slate-800/50 rounded-xl backdrop-blur-md">Notes, reminders, planner, AI memory.</div>
              <div className="p-4 bg-slate-800/40 rounded-xl backdrop-blur-md">3D assistant orb, voice visualizer, holographic cards.</div>
            </div>
          </section>
        </div>
      </main>
    </div>
  )
}
