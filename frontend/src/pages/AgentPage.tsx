import { useParams, Navigate } from 'react-router-dom'
import { AGENT_BY_SLUG } from '../constants/agents'
import ChatAgent from '../components/ChatAgent'
import FormAgent from '../components/FormAgent'

export default function AgentPage() {
  const { slug } = useParams<{ slug: string }>()
  if (!slug || !AGENT_BY_SLUG[slug]) return <Navigate to="/" replace />
  const agent = AGENT_BY_SLUG[slug]
  return agent.type === 'chat' ? <ChatAgent agent={agent} /> : <FormAgent agent={agent} />
}
