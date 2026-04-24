import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { AGENTS_BY_CATEGORY } from '../constants/agents'

const CATEGORY_LABELS = {
  sourcing: 'Sourcing & Research',
  underwriting: 'Underwriting',
  portfolio: 'Portfolio & Ops',
}

export default function Home() {
  const { user } = useAuth()
  const firstName = user?.name?.split(' ')[0] ?? 'there'

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-white mb-1">Good morning, {firstName}</h1>
      <p className="text-slate-500 text-sm mb-8">Select an agent to get started.</p>

      {(Object.entries(AGENTS_BY_CATEGORY) as [keyof typeof AGENTS_BY_CATEGORY, typeof AGENTS_BY_CATEGORY['sourcing']][]).map(([cat, agents]) => (
        <div key={cat} className="mb-8">
          <h2 className="text-slate-500 text-xs font-bold uppercase tracking-widest mb-3">
            {CATEGORY_LABELS[cat]}
          </h2>
          <div className={`grid gap-4 ${cat === 'portfolio' ? 'grid-cols-5' : cat === 'underwriting' ? 'grid-cols-3' : 'grid-cols-2'}`}>
            {agents.map(agent => (
              <Link
                key={agent.slug}
                to={`/agent/${agent.slug}`}
                className="bg-slate-800 border border-slate-700 rounded-xl p-4 hover:border-blue-600 hover:bg-slate-750 transition-colors group"
              >
                <div className="text-2xl mb-2">{agent.icon}</div>
                <div className="text-white font-semibold text-sm mb-1">{agent.name}</div>
                <div className="text-slate-500 text-xs leading-relaxed">{agent.description}</div>
                <div className="mt-3">
                  <span className={`text-xs px-2 py-0.5 rounded ${agent.type === 'form' ? 'bg-blue-950 text-blue-400' : 'bg-green-950 text-green-400'}`}>
                    {agent.type === 'form' ? 'Form' : 'Chat'}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
