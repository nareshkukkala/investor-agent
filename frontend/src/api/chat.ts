import { apiJson } from './client'
import type { Conversation, Message } from '../types'

export const listConversations = (agentSlug: string) =>
  apiJson<Conversation[]>(`/chat/${agentSlug}/conversations`)

export const getMessages = (conversationId: string) =>
  apiJson<Message[]>(`/chat/conversations/${conversationId}/messages`)

export async function* streamChatFetch(
  agentSlug: string,
  message: string,
  conversationId?: string,
  signal?: AbortSignal,
): AsyncGenerator<{ text?: string; conversation_id?: string; tool?: string }> {
  const res = await fetch(`/chat/${agentSlug}`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, conversation_id: conversationId ?? null }),
    signal,
  })
  if (!res.ok) throw new Error(`Chat failed: ${res.status}`)
  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''
    for (const line of lines) {
      if (line.startsWith('data: ') && line !== 'data: [DONE]') {
        yield JSON.parse(line.slice(6))
      }
    }
  }
}
