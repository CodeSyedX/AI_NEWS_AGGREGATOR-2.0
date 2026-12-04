import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AppShell from './components/AppShell'
import { RequireAuth, RequireNoProfile, RequireProfile } from './components/RouteGuards'
import Landing from './pages/Landing'
import AuthCallback from './pages/AuthCallback'
import Onboarding from './pages/Onboarding'
import Dashboard from './pages/Dashboard'
import Profile from './pages/Profile'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/auth/callback" element={<AuthCallback />} />

        {/* Everything below requires a Supabase session. */}
        <Route element={<RequireAuth />}>
          {/* First login only: users who already have a profile skip it. */}
          <Route element={<RequireNoProfile />}>
            <Route path="/onboarding" element={<Onboarding />} />
          </Route>

          {/* Needs a profile; users without one are sent to onboarding. */}
          <Route element={<RequireProfile />}>
            <Route element={<AppShell />}>
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/profile" element={<Profile />} />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
