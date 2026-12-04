import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import Logo from './Logo'
import { useAuth } from '../hooks/useAuth'
import { tapScale } from '../lib/motion'

/** Landing navigation: no bar, just the brand left and links floating top-right. */
export default function Navbar({ onSignIn }: { onSignIn: () => void }) {
  const { session } = useAuth()

  return (
    <nav className="landing__nav" aria-label="Main">
      <Link to="/" aria-label="Prepwise Intel home">
        <Logo />
      </Link>
      <div className="landing__links">
        <a href="#features">Features</a>
        {session ? (
          <Link to="/dashboard" className="btn btn--ghost">
            Dashboard
          </Link>
        ) : (
          <motion.button className="btn btn--ghost" whileTap={tapScale} onClick={onSignIn}>
            Sign in
          </motion.button>
        )}
      </div>
    </nav>
  )
}
