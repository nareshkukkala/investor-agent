import { apiJson } from './client'
import type { User } from '../types'

export const getMe = () => apiJson<User>('/auth/me')
export const logout = () => fetch('/auth/logout', { method: 'POST', credentials: 'include' })
export const loginWithGoogle = () => { window.location.href = '/auth/google' }
