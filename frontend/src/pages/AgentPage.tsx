import { useParams } from 'react-router-dom'
import { AGENT_BY_SLUG } from '../constants/agents'

export default function AgentPage() {
  const { slug } = useParams<{ slug: string }>()
  const agent = slug ? AGENT_BY_SLUG[slug] : null
  if (!agent) return <div className="p-8 text-slate-400">Agent not found.</div>
  return <div className="p-8 text-slate-300">{agent.icon} {agent.name} — coming soon</div>
}
