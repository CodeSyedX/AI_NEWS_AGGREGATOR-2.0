import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { supabase } from '../lib/supabase'
import { PageLoader } from '../components/RouteGuards'
import AuroraBackground from '../components/AuroraBackground'

/**
 * Google redirects here with ?code=... (PKCE). The shared client exchanges the code itself
 * (detectSessionInUrl: true); this page waits until that session is fully established, then
 * routes: no user_profiles row → /onboarding, otherwise → /dashboard.
 */
export default function AuthCallback() {
  const navigate = useNavigate()
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    const run = async () => {
      const params = new URLSearchParams(window.location.search)
      const oauthError = params.get('error_description') ?? params.get('error')
      if (oauthError) throw new Error(oauthError)

      // getSession() waits for the client's initialisation, which includes the automatic
      // ?code= exchange, so once it resolves the session (and its JWT) is in place.
      const {
        data: { session },
        error: sessionError,
      } = await supabase.auth.getSession()
      if (sessionError) throw sessionError
      if (!session) throw new Error('Sign-in did not complete. Please try again.')

      // This request now carries the user's access token, so RLS sees auth.uid().
      const { data: profile, error: profileError } = await supabase
        .from('user_profiles')
        .select('id')
        .eq('id', session.user.id)
        .maybeSingle()
      if (profileError) throw profileError

      if (!cancelled) navigate(profile ? '/dashboard' : '/onboarding', { replace: true })
    }

    run().catch((e: unknown) => {
      if (!cancelled) setError(e instanceof Error ? e.message : 'Sign-in failed.')
    })
    return () => {
      cancelled = true
    }
  }, [navigate])

  if (!error) return <PageLoader label="Signing you in…" />

  return (
    <div className="page-loader">
      <AuroraBackground />
      <div className="glass-card" style={{ maxWidth: 440, zIndex: 1 }}>
        <h1 style={{ fontSize: '1.5rem', marginBottom: '0.75rem' }}>Sign-in failed</h1>
        <p className="muted" style={{ marginBottom: '1.5rem' }}>
          {error}
        </p>
        <Link to="/" className="btn btn--primary">
          Back to home
        </Link>
      </div>
    </div>
  )
}
