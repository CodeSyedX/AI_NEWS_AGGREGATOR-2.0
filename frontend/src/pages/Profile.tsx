import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import GlassCard from '../components/GlassCard'
import ConfirmModal from '../components/ConfirmModal'
import { useAuth } from '../hooks/useAuth'
import { toTimeInput, useProfile } from '../hooks/useProfile'
import type { UserProfile } from '../hooks/useProfile'
import { useToast } from '../hooks/useToast'
import { pageVariants, staggerContainer, tapScale } from '../lib/motion'
import { ROLE_PICKS, isValidEmail } from '../lib/profileFields'
import { getTimezones } from '../lib/timezones'

export default function Profile() {
  const { profile } = useProfile() // RequireProfile guarantees it is loaded
  if (!profile) return null
  // Re-mount the form when the saved profile changes so fields reset to saved values.
  return <ProfileForm key={profile.updated_at} profile={profile} />
}

function ProfileForm({ profile }: { profile: UserProfile }) {
  const { signOut } = useAuth()
  const { updateProfile, deleteProfile } = useProfile()
  const toast = useToast()
  const navigate = useNavigate()
  const timezones = useMemo(() => getTimezones(), [])

  const [digestEmail, setDigestEmail] = useState(profile.digest_email)
  const [careerRole, setCareerRole] = useState(profile.career_role)
  const [scheduleTime, setScheduleTime] = useState(toTimeInput(profile.schedule_time))
  const [timezone, setTimezone] = useState(profile.timezone)
  const [confirmOpen, setConfirmOpen] = useState(false)

  const emailError = !isValidEmail(digestEmail) ? 'Enter a valid email address.' : null
  const roleError = !careerRole.trim() ? 'Career role is required.' : null
  const dirty =
    digestEmail !== profile.digest_email ||
    careerRole !== profile.career_role ||
    scheduleTime !== toTimeInput(profile.schedule_time) ||
    timezone !== profile.timezone

  const save = (e: FormEvent) => {
    e.preventDefault()
    if (emailError || roleError || !scheduleTime) return
    updateProfile.mutate(
      { digest_email: digestEmail.trim(), career_role: careerRole.trim(), schedule_time: scheduleTime, timezone },
      {
        onSuccess: () => toast.success('Profile saved.'),
        onError: (err) => toast.error(err.message),
      },
    )
  }

  const deleteAccount = () => {
    deleteProfile.mutate(undefined, {
      onSuccess: async () => {
        await signOut()
        navigate('/', { replace: true })
      },
      onError: (err) => {
        setConfirmOpen(false)
        toast.error(err.message)
      },
    })
  }

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate">
      <header className="page-header">
        <p className="muted">Your digest preferences</p>
        <h1 className="page-header__title">Profile</h1>
      </header>

      <motion.div variants={staggerContainer} initial="initial" animate="animate">
        <GlassCard>
          <form onSubmit={save} noValidate>
            <div className="form-grid">
              <label className="field">
                <span className="field__label">Digest email</span>
                <input
                  className="input"
                  type="email"
                  value={digestEmail}
                  onChange={(e) => setDigestEmail(e.target.value)}
                  aria-invalid={!!emailError}
                />
                {emailError && <span className="field__error">{emailError}</span>}
              </label>

              <label className="field">
                <span className="field__label">Career role</span>
                <input
                  className="input"
                  list="role-picks"
                  value={careerRole}
                  onChange={(e) => setCareerRole(e.target.value)}
                  aria-invalid={!!roleError}
                />
                <datalist id="role-picks">
                  {ROLE_PICKS.map((r) => (
                    <option key={r} value={r} />
                  ))}
                </datalist>
                {roleError && <span className="field__error">{roleError}</span>}
              </label>

              <label className="field">
                <span className="field__label">Delivery time</span>
                <input className="input" type="time" value={scheduleTime} onChange={(e) => setScheduleTime(e.target.value)} />
              </label>

              <label className="field">
                <span className="field__label">Timezone</span>
                <select className="input" value={timezone} onChange={(e) => setTimezone(e.target.value)}>
                  {timezones.map((tz) => (
                    <option key={tz} value={tz}>
                      {tz}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <div className="form-actions">
              <motion.button
                type="submit"
                className="btn btn--primary"
                whileTap={tapScale}
                disabled={!dirty || !!emailError || !!roleError || updateProfile.isPending}
              >
                {updateProfile.isPending && <span className="spinner" />}
                Save Changes
              </motion.button>
            </div>
          </form>
        </GlassCard>

        <GlassCard danger className="danger-zone">
          <div>
            <h2 className="danger-zone__title">Danger zone</h2>
            <p className="muted">Delete your profile and stop all digests. This cannot be undone.</p>
          </div>
          <motion.button className="btn btn--danger" whileTap={tapScale} onClick={() => setConfirmOpen(true)}>
            Delete Account
          </motion.button>
        </GlassCard>
      </motion.div>

      <ConfirmModal
        open={confirmOpen}
        title="Delete your account?"
        confirmLabel="Delete forever"
        busy={deleteProfile.isPending}
        onConfirm={deleteAccount}
        onCancel={() => setConfirmOpen(false)}
      >
        <p>
          This permanently deletes your Prepwise profile and stops all scheduled digests, then signs you out. Signing in
          with Google again will start a fresh setup.
        </p>
      </ConfirmModal>
    </motion.div>
  )
}
