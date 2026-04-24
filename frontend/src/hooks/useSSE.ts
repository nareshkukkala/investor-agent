import { useState, useCallback } from 'react'
import { streamChatFetch } from '../api/chat'

export function useChatStream(agentSlug: string) {
  const [streaming, setStreaming] = useState(false)
  const [streamingText, setStreamingText] = useState('')

  const sendMessage = useCallback(async (
    message: string,
    conversationId: string | undefined,
    onConversationId: (id: string) => void,
    onComplete: (fullText: string) => void,
  ) => {
    setStreaming(true)
    setStreamingText('')
    let full = ''
    try {
      for await (const chunk of streamChatFetch(agentSlug, message, conversationId)) {
        if (chunk.conversation_id) onConversationId(chunk.conversation_id)
        if (chunk.text) {
          full += chunk.text
          setStreamingText(full)
        }
      }
      onComplete(full)
    } finally {
      setStreaming(false)
      setStreamingText('')
    }
  }, [agentSlug])

  return { streaming, streamingText, sendMessage }
}
