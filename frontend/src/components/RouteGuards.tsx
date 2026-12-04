import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { useProfile } from '../hooks/useProfile'

export function PageLoader({ label = 'Loading…' }: { label?: string }) {
  return (
    <div className="page-loader">
      <div>
        <div className="spinner spinner--lg" style={{ margin: '0 auto 1rem' }} />
        <p className="muted">{label}</p>
      </div>
    </div>
  )
}

/** Protected route: redirects to / when there is no session. */
export function RequireAuth() {
  const { session, loading } = useAuth()
  if (loading) return <PageLoader />
  if (!session) return <Navigate to="/" replace />
  return <Outlet />
}

/** Dashboard pages need a profile; send first-time users through onboarding. */
export function RequireProfile() {
  const { profile, isLoading, error } = useProfile()
  if (isLoading) return <PageLoader label="Loading your profile…" />
  if (error) return <PageLoader label={`Could not load your profile: ${error.message}`} />
  if (!profile) return <Navigate to="/onboarding" replace />
  return <Outlet />
}

/** Onboarding is shown once: users who already have a profile go to the dashboard. */
export function RequireNoProfile() {
  const { profile, isLoading } = useProfile()
  if (isLoading) return <PageLoader />
  if (profile) return <Navigate to="/dashboard" replace />
  return <Outlet />
}
