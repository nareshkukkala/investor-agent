export interface User {
  id: string
  email: string
  name: string
  avatar_url: string | null
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

export interface Conversation {
  id: string
  agent_name: string
  title: string
  created_at: string
}

export interface FormResult {
  id: string
  agent_name: string
  input_data: Record<string, unknown>
  output_data: Record<string, unknown> | null
  created_at: string
}
