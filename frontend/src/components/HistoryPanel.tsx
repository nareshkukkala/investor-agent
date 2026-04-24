import { useEffect, useState } from 'react'
import { listConversations } from '../api/chat'
import type { Conversation } from '../types'

interface Props {
  agentSlug: string
  activeId: string | undefined
  onSelect: (conv: Conversation) => void
  onNew: () => void
  refreshKey: number
}

export default function HistoryPanel({ agentSlug, activeId, onSelect, onNew, refreshKey }: Props) {
  const [conversations, setConversations] = useState<Conversation[]>([])

  useEffect(() => {
    listConversations(agentSlug).then(setConversations).catch(console.error)
  }, [agentSlug, refreshKey])

  return (
    <div className="w-56 border-r border-slate-800 flex flex-col py-4 flex-shrink-0">
      <button
        onClick={onNew}
        className="mx-3 mb-4 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold py-2 px-3 rounded-lg"
      >
        + New Chat
      </button>
      <div className="text-slate-600 text-xs font-bold uppercase tracking-widest px-4 mb-2">History</div>
      <div className="flex-1 overflow-y-auto">
        {conversations.length === 0 && (
          <div className="px-4 text-slate-600 text-xs">No past sessions</div>
        )}
        {conversations.map(conv => (
          <button
            key={conv.id}
            onClick={() => onSelect(conv)}
            className={`w-full text-left px-4 py-2.5 text-xs truncate ${conv.id === activeId ? 'bg-slate-800 text-slate-200' : 'text-slate-500 hover:text-slate-300 hover:bg-slate-800'}`}
          >
            {conv.title}
          </button>
        ))}
      </div>
    </div>
  )
}
