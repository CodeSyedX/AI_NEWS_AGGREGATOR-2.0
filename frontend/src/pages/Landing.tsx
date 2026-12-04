import { Suspense, lazy } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import Navbar from '../components/Navbar'
import GlassCard from '../components/GlassCard'
import AuroraBackground from '../components/AuroraBackground'
import { useAuth } from '../hooks/useAuth'
import { useToast } from '../hooks/useToast'
import { pageVariants, staggerContainer, tapScale } from '../lib/motion'

// three.js is large: load the 3D hero in its own chunk so the text paints first.
const HeroMesh = lazy(() => import('../components/HeroMesh'))

const YEAR = new Date().getFullYear()

const FEATURES = [
  { icon: '📰', title: 'Daily News Digest', body: 'The top AI stories for your role, filtered by semantic search so only what matters reaches you.' },
  { icon: '💼', title: 'Job Alerts', body: 'Matching openings via JSearch, deduplicated so you never see the same listing twice.' },
  { icon: '🧠', title: 'Upskill Picks', body: 'Curated learning resources: one focused skill, concrete next steps and where to learn it.' },
]

export default function Landing() {
  const { session, signInWithGoogle } = useAuth()
  const navigate = useNavigate()
  const toast = useToast()

  const getStarted = async () => {
    if (session) {
      navigate('/dashboard')
      return
    }
    try {
      await signInWithGoogle()
    } catch (e) {
      toast.error(e instanceof Error ? e.message : 'Could not start Google sign-in.')
    }
  }

  return (
    <div className="landing">
      <AuroraBackground />
      <Navbar onSignIn={getStarted} />

      <motion.section className="hero" variants={pageVariants} initial="initial" animate="animate">
        <div>
          <h1 className="hero__title">
            Your Career Intel, <em>Delivered</em> Daily
          </h1>
          <p className="hero__subtitle">
            AI-curated news, jobs &amp; upskill paths — sent to your inbox on your schedule.
          </p>
          <div className="hero__cta">
            <motion.button
              className="btn btn--primary btn--lg"
              whileHover={{ scale: 1.04 }}
              whileTap={tapScale}
              onClick={getStarted}
            >
              Get Started Free →
            </motion.button>
          </div>
        </div>

        <div className="hero__visual">
          <Suspense fallback={<div />}>
            <HeroMesh />
          </Suspense>
        </div>
      </motion.section>

      <section className="features" id="features">
        <h2 className="features__heading">Three things worth opening, every morning.</h2>
        <motion.div
          className="features__grid"
          variants={staggerContainer}
          initial="initial"
          whileInView="animate"
          viewport={{ once: true, amount: 0.3 }}
        >
          {FEATURES.map((f) => (
            <GlassCard key={f.title} hover>
              <div className="feature__icon" aria-hidden="true">
                {f.icon}
              </div>
              <h3 className="feature__title">{f.title}</h3>
              <p className="muted">{f.body}</p>
            </GlassCard>
          ))}
        </motion.div>
      </section>

      <footer className="footer">© {YEAR} Prepwise Intel · Built with Gemini, Supabase &amp; React</footer>
    </div>
  )
}
