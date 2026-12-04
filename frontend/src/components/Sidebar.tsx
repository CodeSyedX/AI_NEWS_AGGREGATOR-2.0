import { NavLink, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import Logo from './Logo'
import { DashboardIcon, ProfileIcon, SettingsIcon, SignOutIcon } from './Icons'
import { useAuth, userAvatarUrl, userDisplayName } from '../hooks/useAuth'
import { tapScale } from '../lib/motion'

/** Glass sidebar on desktop; becomes a bottom tab bar under 768px (see globals.css). */
export default function Sidebar() {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()
  const name = userDisplayName(user)
  const avatar = userAvatarUrl(user)

  const handleSignOut = async () => {
    await signOut()
    navigate('/', { replace: true })
  }

  return (
    <aside className="sidebar">
      <Logo />

      <nav className="sidebar__nav" aria-label="Dashboard">
        <NavLink to="/dashboard" className="sidebar__link">
          <DashboardIcon className="sidebar__icon" />
          <span>Dashboard</span>
        </NavLink>
        <NavLink to="/profile" className="sidebar__link">
          <ProfileIcon className="sidebar__icon" />
          <span>Profile</span>
        </NavLink>
        <span className="sidebar__link sidebar__link--disabled" aria-disabled="true" title="Coming soon">
          <SettingsIcon className="sidebar__icon" />
          <span>Settings</span>
          <span className="sidebar__soon">Soon</span>
        </span>
      </nav>

      <div className="sidebar__user">
        <div className="user-chip">
          {avatar ? (
            <img className="avatar" src={avatar} alt="" referrerPolicy="no-referrer" />
          ) : (
            <span className="avatar" aria-hidden="true">
              {name.charAt(0).toUpperCase()}
            </span>
          )}
          <div className="user-chip__text">
            <div className="user-chip__name">{name}</div>
            <div className="user-chip__email">{user?.email}</div>
          </div>
        </div>
        <motion.button className="btn btn--ghost sidebar__signout" whileTap={tapScale} onClick={handleSignOut}>
          <SignOutIcon className="sidebar__icon" />
          <span>Sign Out</span>
        </motion.button>
      </div>
    </aside>
  )
}
