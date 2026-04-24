import { apiJson } from './client'
import type { FormResult } from '../types'

export const listFormResults = (agentSlug: string) =>
  apiJson<FormResult[]>(`/analyze/${agentSlug}/results`)

export async function* streamAnalyzeFetch(
  agentSlug: string,
  inputData: Record<string, unknown>,
): AsyncGenerator<{ text?: string; result_id?: string }> {
  const res = await fetch(`/analyze/${agentSlug}`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(inputData),
  })
  if (!res.ok) throw new Error(`Analyze failed: ${res.status}`)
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
