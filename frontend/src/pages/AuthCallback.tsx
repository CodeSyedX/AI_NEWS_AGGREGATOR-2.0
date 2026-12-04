import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { supabase } from '../lib/supabase'
import { PageLoader } from '../components/RouteGuards'
import AuroraBackground from '../components/AuroraBackground'

/**
 * Google redirects here with ?code=... (PKCE). Exchange it for a session, then route:
 * no user_profiles row → /onboarding, otherwise → /dashboard.
 */
export default function AuthCallback() {
  const navigate = useNavigate()
  const [error, setError] = useState<string | null>(null)
  // React StrictMode runs effects twice in dev; a PKCE code can only be exchanged once.
  const started = useRef(false)

  useEffect(() => {
    if (started.current) return
    started.current = true

    const run = async () => {
      const params = new URLSearchParams(window.location.search)
      const oauthError = params.get('error_description') ?? params.get('error')
      if (oauthError) throw new Error(oauthError)

      const code = params.get('code')
      if (code) {
        const { error: exchangeError } = await supabase.auth.exchangeCodeForSession(code)
        if (exchangeError) throw exchangeError
      }

      const {
        data: { session },
      } = await supabase.auth.getSession()
      if (!session) throw new Error('Sign-in did not complete. Please try again.')

      const { data: profile, error: profileError } = await supabase
        .from('user_profiles')
        .select('id')
        .eq('id', session.user.id)
        .maybeSingle()
      if (profileError) throw profileError

      navigate(profile ? '/dashboard' : '/onboarding', { replace: true })
    }

    run().catch((e: unknown) => setError(e instanceof Error ? e.message : 'Sign-in failed.'))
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
