import { useState, useRef, useEffect } from 'react'
import { getMessages } from '../api/chat'
import { useChatStream } from '../hooks/useSSE'
import StreamingMessage from './StreamingMessage'
import HistoryPanel from './HistoryPanel'
import type { AgentMeta } from '../constants/agents'
import type { Message, Conversation } from '../types'

export default function ChatAgent({ agent }: { agent: AgentMeta }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [conversationId, setConversationId] = useState<string | undefined>()
  const [input, setInput] = useState('')
  const [historyKey, setHistoryKey] = useState(0)
  const bottomRef = useRef<HTMLDivElement>(null)
  const { streaming, streamingText, toolStatus, sendMessage } = useChatStream(agent.slug)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingText])

  const loadConversation = async (conv: Conversation) => {
    setConversationId(conv.id)
    try {
      const msgs = await getMessages(conv.id)
      setMessages(msgs)
    } catch {
      setMessages([])
    }
  }

  const startNew = () => {
    setConversationId(undefined)
    setMessages([])
  }

  const send = async () => {
    if (!input.trim() || streaming) return
    const text = input.trim()
    setInput('')
    const userMsg: Message = { id: crypto.randomUUID(), role: 'user', content: text, created_at: new Date().toISOString() }
    setMessages(prev => [...prev, userMsg])

    await sendMessage(
      text,
      conversationId,
      (id) => {
        setConversationId(id)
        setHistoryKey(k => k + 1)
      },
      (fullText) => {
        const assistantMsg: Message = { id: crypto.randomUUID(), role: 'assistant', content: fullText, created_at: new Date().toISOString() }
        setMessages(prev => [...prev, assistantMsg])
      },
    )
  }

  return (
    <div className="flex h-full">
      <HistoryPanel agentSlug={agent.slug} activeId={conversationId} onSelect={loadConversation} onNew={startNew} refreshKey={historyKey} />

      <div className="flex-1 flex flex-col">
        <div className="px-6 py-3 border-b border-slate-800">
          <div className="text-white font-semibold text-sm">{agent.icon} {agent.name}</div>
          <div className="text-slate-500 text-xs">{agent.description}</div>
        </div>

        <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-3">
          {messages.length === 0 && !streaming && (
            <div className="bg-slate-800 rounded-xl px-4 py-3 max-w-[85%]">
              <div className="text-blue-400 text-xs font-bold mb-1">AGENT</div>
              <div className="text-slate-400 text-sm">{agent.name} ready. How can I help?</div>
            </div>
          )}
          {messages.map(msg => (
            <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`rounded-xl px-4 py-3 max-w-[85%] ${msg.role === 'user' ? 'bg-blue-900 text-blue-100' : 'bg-slate-800 text-slate-300'}`}>
                {msg.role === 'user' && <div className="text-blue-400 text-xs font-bold mb-1">YOU</div>}
                {msg.role === 'assistant' && <div className="text-blue-400 text-xs font-bold mb-1">AGENT</div>}
                <div className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</div>
              </div>
            </div>
          ))}
          {toolStatus && (
            <div className="flex justify-start">
              <div className="text-slate-500 text-xs px-2 py-1">⚡ {toolStatus}</div>
            </div>
          )}
          {streaming && streamingText && (
            <div className="flex justify-start">
              <StreamingMessage text={streamingText} />
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="p-4 border-t border-slate-800">
          <div className="flex gap-3">
            <textarea
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); void send() } }}
              placeholder="Type your message… (Enter to send, Shift+Enter for newline)"
              className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-sm text-slate-200 placeholder-slate-500 resize-none focus:outline-none focus:border-blue-600"
              rows={2}
              disabled={streaming}
            />
            <button
              onClick={() => void send()}
              disabled={streaming || !input.trim()}
              className="bg-blue-600 hover:bg-blue-700 disabled:opacity-40 text-white text-sm font-semibold px-5 rounded-lg"
            >
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
