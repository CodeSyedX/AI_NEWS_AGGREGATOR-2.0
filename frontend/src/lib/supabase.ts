import { createClient } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY

if (!supabaseUrl || !supabaseAnonKey) {
  throw new Error(
    'Missing VITE_SUPABASE_URL / VITE_SUPABASE_ANON_KEY. Copy frontend/.env.example to frontend/.env.',
  )
}

/**
 * The one shared client: always import it from here, never call createClient elsewhere,
 * or the session (and the user's JWT on Data API requests) won't carry over.
 */
export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    // PKCE: Google redirects back to /auth/callback?code=...
    flowType: 'pkce',
    // The client exchanges ?code= for a session itself while initialising.
    // Nothing else may call exchangeCodeForSession: a code can only be used once.
    detectSessionInUrl: true,
    persistSession: true,
    autoRefreshToken: true,
  },
})
