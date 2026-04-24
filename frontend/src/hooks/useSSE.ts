import { useState, useCallback, useRef, useEffect } from 'react'
import { streamChatFetch } from '../api/chat'

export function useChatStream(agentSlug: string) {
  const [streaming, setStreaming] = useState(false)
  const [streamingText, setStreamingText] = useState('')
  const abortRef = useRef<AbortController | null>(null)

  useEffect(() => {
    return () => { abortRef.current?.abort() }
  }, [])

  const sendMessage = useCallback(async (
    message: string,
    conversationId: string | undefined,
    onConversationId: (id: string) => void,
    onComplete: (fullText: string) => void,
  ) => {
    abortRef.current?.abort()
    const controller = new AbortController()
    abortRef.current = controller

    setStreaming(true)
    setStreamingText('')
    let full = ''
    try {
      for await (const chunk of streamChatFetch(agentSlug, message, conversationId, controller.signal)) {
        if (chunk.conversation_id) onConversationId(chunk.conversation_id)
        if (chunk.text) {
          full += chunk.text
          setStreamingText(full)
        }
      }
      onComplete(full)
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') return
      throw err
    } finally {
      setStreaming(false)
      setStreamingText('')
    }
  }, [agentSlug])

  return { streaming, streamingText, sendMessage }
}
