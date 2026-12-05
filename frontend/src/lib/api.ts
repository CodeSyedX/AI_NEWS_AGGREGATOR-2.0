import { supabase } from './supabase'

/**
 * Call the FastAPI backend (proxied to :8000 by Vite in dev) with the user's
 * Supabase access token. Throws an Error with the server's `detail` message on failure.
 */
export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const {
    data: { session },
  } = await supabase.auth.getSession()
  if (!session) throw new Error('You are signed out. Please sign in again.')

  const base = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '')
  let response: Response
  try {
    response = await fetch(`${base}${path}`, {
      ...init,
      headers: {
        ...init.headers,
        Authorization: `Bearer ${session.access_token}`,
        'Content-Type': 'application/json',
      },
    })
  } catch {
    throw new Error('Could not reach the server. Is the backend running on port 8000?')
  }

  const body = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = body && typeof body.detail === 'string' ? body.detail : null
    throw new Error(detail ?? `Request failed (${response.status})`)
  }
  return body as T
}

export type RunDigestResponse = { status: 'queued'; user_id: string }

export const runDigest = () => apiFetch<RunDigestResponse>('/api/run-digest', { method: 'POST' })
