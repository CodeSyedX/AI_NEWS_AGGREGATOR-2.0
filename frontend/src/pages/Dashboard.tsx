import { useMutation } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import GlassCard from '../components/GlassCard'
import { InboxIllustration } from '../components/Icons'
import { useAuth, userDisplayName } from '../hooks/useAuth'
import { useProfile } from '../hooks/useProfile'
import { useToast } from '../hooks/useToast'
import { runDigest } from '../lib/api'
import { pageVariants, staggerContainer, tapScale } from '../lib/motion'
import { formatDate, formatScheduleTime } from '../lib/profileFields'

export default function Dashboard() {
  const { user } = useAuth()
  const { profile } = useProfile() // RequireProfile guarantees it is loaded
  const toast = useToast()

  const run = useMutation({
    mutationFn: runDigest,
    onSuccess: () => toast.success('Digest queued! Check your inbox soon.'),
    onError: (err) => toast.error(err.message),
  })

  if (!profile) return null

  const firstName = userDisplayName(user).split(' ')[0]

  const stats = [
    {
      label: 'Digest Status',
      value: (
        <>
          <span className={`status-dot ${profile.is_active ? '' : 'status-dot--off'}`} />
          {profile.is_active ? 'Active' : 'Inactive'}
        </>
      ),
      hint: profile.is_active ? 'Delivering on schedule' : 'Paused',
    },
    { label: 'Next Run', value: formatScheduleTime(profile.schedule_time, profile.timezone), hint: 'Daily, in ' + profile.timezone },
    { label: 'Career Role', value: profile.career_role, hint: `Sent to ${profile.digest_email}` },
    { label: 'Member Since', value: formatDate(profile.created_at), hint: 'Welcome aboard' },
  ]

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate">
      <header className="page-header">
        <p className="muted">Good to see you, {firstName}</p>
        <h1 className="page-header__title">Dashboard</h1>
      </header>

      <motion.div className="stats" variants={staggerContainer} initial="initial" animate="animate">
        {stats.map((s) => (
          <GlassCard key={s.label} hover>
            <div className="stat__label">{s.label}</div>
            <div className="stat__value">{s.value}</div>
            <div className="stat__hint">{s.hint}</div>
          </GlassCard>
        ))}
      </motion.div>

      <motion.div variants={staggerContainer} initial="initial" animate="animate">
        <GlassCard className="action-card">
          <div>
            <h2 className="action-card__title">Run Your Digest Now</h2>
            <p className="muted">Fetch today&apos;s news, jobs &amp; upskill picks</p>
          </div>
          <motion.button
            className="btn btn--primary btn--lg"
            whileTap={tapScale}
            onClick={() => run.mutate()}
            disabled={run.isPending}
            aria-busy={run.isPending}
          >
            {run.isPending ? <span className="spinner" /> : <span aria-hidden="true">▶</span>}
            {run.isPending ? 'Queuing…' : 'Run Digest'}
          </motion.button>
        </GlassCard>

        <h2 className="section-title">Recent Digests</h2>
        <GlassCard>
          <div className="empty-state">
            <InboxIllustration />
            <p>Your digest history will appear here</p>
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
