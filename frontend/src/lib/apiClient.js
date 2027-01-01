import { supabase } from './supabase'

const API_URL = import.meta.env.VITE_API_URL

export async function apiRequest(path, options = {}) {
  const { data } = await supabase.auth.getSession()
  const token = data.session?.access_token

  const headers = {
    ...(options.headers || {}),
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  // Don't set JSON Content-Type when uploading FormData (PDFs)
  if (!(options.body instanceof FormData) && options.body && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json'
  }

  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  })

  if (res.status === 401) {
    await supabase.auth.signOut()
    throw new Error('Session expired. Please log in again.')
  }

  if (res.status === 204) {
    return null
  }

  const body = await res.json().catch(() => null)
  if (!res.ok) {
    throw new Error(body?.error?.message || body?.detail || `Request failed (${res.status})`)
  }

  return body
}