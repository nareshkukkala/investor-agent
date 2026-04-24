import { NavLink } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { AGENTS_BY_CATEGORY } from '../constants/agents'

const CATEGORY_LABELS = {
  sourcing: 'Sourcing',
  underwriting: 'Underwriting',
  portfolio: 'Portfolio & Ops',
}

export default function Sidebar() {
  const { user, logout } = useAuth()

  return (
    <aside className="w-52 bg-slate-900 border-r border-slate-800 flex flex-col py-4 flex-shrink-0">
      <div className="px-4 pb-4 border-b border-slate-800 mb-2">
        <div className="text-blue-400 font-bold text-sm">Investor AI</div>
        <div className="text-slate-500 text-xs mt-0.5 truncate">{user?.email}</div>
      </div>

      <NavLink
        to="/"
        end
        className={({ isActive }) =>
          `mx-2 px-3 py-2 rounded-md text-sm font-semibold mb-2 ${isActive ? 'bg-blue-900 text-blue-300' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'}`
        }
      >
        🏠 Agent Hub
      </NavLink>

      {(Object.entries(AGENTS_BY_CATEGORY) as [keyof typeof AGENTS_BY_CATEGORY, typeof AGENTS_BY_CATEGORY['sourcing']][]).map(([cat, agents]) => (
        <div key={cat} className="mb-2">
          <div className="px-5 py-1 text-slate-600 text-xs font-bold uppercase tracking-widest">
            {CATEGORY_LABELS[cat]}
          </div>
          {agents.map(agent => (
            <NavLink
              key={agent.slug}
              to={`/agent/${agent.slug}`}
              className={({ isActive }) =>
                `mx-2 px-3 py-1.5 rounded-md text-xs block ${isActive ? 'bg-blue-900 text-blue-300' : 'text-slate-500 hover:text-slate-300 hover:bg-slate-800'}`
              }
            >
              {agent.icon} {agent.name}
            </NavLink>
          ))}
        </div>
      ))}

      <div className="mt-auto px-4">
        <button
          onClick={logout}
          className="text-slate-600 hover:text-slate-400 text-xs"
        >
          Sign out
        </button>
      </div>
    </aside>
  )
}
