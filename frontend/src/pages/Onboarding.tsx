import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import AuroraBackground from '../components/AuroraBackground'
import { useAuth } from '../hooks/useAuth'
import { useProfile } from '../hooks/useProfile'
import { useToast } from '../hooks/useToast'
import { DEFAULT_TIMEZONE, getTimezones } from '../lib/timezones'
import { tapScale } from '../lib/motion'
import { ROLE_PICKS, isValidEmail } from '../lib/profileFields'

const STEPS = [
  'Where should we send your digest?',
  "What's your career focus?",
  'When do you want your digest?',
]

export default function Onboarding() {
  const { user } = useAuth()
  const { createProfile } = useProfile()
  const toast = useToast()
  const navigate = useNavigate()
  const timezones = useMemo(() => getTimezones(), [])

  const [step, setStep] = useState(0)
  const [digestEmail, setDigestEmail] = useState(user?.email ?? '')
  const [careerRole, setCareerRole] = useState('')
  const [scheduleTime, setScheduleTime] = useState('08:00')
  const [timezone, setTimezone] = useState(DEFAULT_TIMEZONE)
  const [touched, setTouched] = useState(false)

  const stepError =
    step === 0 && !isValidEmail(digestEmail)
      ? 'Enter a valid email address.'
      : step === 1 && !careerRole.trim()
        ? 'Tell us your role, or pick one below.'
        : step === 2 && !scheduleTime
          ? 'Pick a delivery time.'
          : null

  const next = (e: FormEvent) => {
    e.preventDefault()
    setTouched(true)
    if (stepError) return
    setTouched(false)
    if (step < STEPS.length - 1) {
      setStep(step + 1)
      return
    }
    createProfile.mutate(
      {
        digest_email: digestEmail.trim(),
        career_role: careerRole.trim(),
        schedule_time: scheduleTime,
        timezone,
      },
      {
        onSuccess: () => navigate('/dashboard', { replace: true }),
        onError: (err) => toast.error(err.message),
      },
    )
  }

  return (
    <div className="onboarding">
      <AuroraBackground />
      <motion.form
        className="glass-card onboarding__card"
        onSubmit={next}
        noValidate
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, ease: 'easeOut' }}
      >
        <div className="steps" aria-label={`Step ${step + 1} of ${STEPS.length}`}>
          {STEPS.map((_, i) => (
            <div key={i} className="steps__pill">
              <motion.div
                className="steps__fill"
                initial={false}
                animate={{ width: i <= step ? '100%' : '0%' }}
                transition={{ duration: 0.35, ease: 'easeOut' }}
              />
            </div>
          ))}
        </div>

        <AnimatePresence mode="wait">
          <motion.div
            key={step}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.3, ease: 'easeOut' }}
          >
            <p className="onboarding__eyebrow">
              Step {step + 1} of {STEPS.length}
            </p>
            <h1 className="onboarding__title">{STEPS[step]}</h1>

            <div className="onboarding__body">
              {step === 0 && (
                <label className="field">
                  <span className="field__label">Digest email</span>
                  <input
                    className="input"
                    type="email"
                    autoComplete="email"
                    value={digestEmail}
                    onChange={(e) => setDigestEmail(e.target.value)}
                    placeholder="you@example.com"
                    autoFocus
                  />
                </label>
              )}

              {step === 1 && (
                <>
                  <label className="field">
                    <span className="field__label">Career role</span>
                    <input
                      className="input"
                      value={careerRole}
                      onChange={(e) => setCareerRole(e.target.value)}
                      placeholder="e.g. ML Engineer"
                      autoFocus
                    />
                  </label>
                  <div className="chips" role="group" aria-label="Quick picks">
                    {ROLE_PICKS.map((role) => (
                      <motion.button
                        key={role}
                        type="button"
                        className={`chip ${careerRole === role ? 'chip--active' : ''}`}
                        whileTap={tapScale}
                        onClick={() => setCareerRole(role)}
                      >
                        {role}
                      </motion.button>
                    ))}
                  </div>
                </>
              )}

              {step === 2 && (
                <>
                  <label className="field">
                    <span className="field__label">Delivery time</span>
                    <input
                      className="input"
                      type="time"
                      value={scheduleTime}
                      onChange={(e) => setScheduleTime(e.target.value)}
                      autoFocus
                    />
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
                </>
              )}

              {touched && stepError && (
                <p className="field__error" role="alert">
                  {stepError}
                </p>
              )}
            </div>
          </motion.div>
        </AnimatePresence>

        <div className="onboarding__actions">
          <motion.button
            type="button"
            className="btn btn--ghost"
            whileTap={tapScale}
            onClick={() => setStep(step - 1)}
            disabled={step === 0 || createProfile.isPending}
            style={{ visibility: step === 0 ? 'hidden' : 'visible' }}
          >
            ← Back
          </motion.button>
          <motion.button type="submit" className="btn btn--primary" whileTap={tapScale} disabled={createProfile.isPending}>
            {createProfile.isPending && <span className="spinner" />}
            {step < STEPS.length - 1 ? 'Continue →' : 'Complete Setup →'}
          </motion.button>
        </div>
      </motion.form>
    </div>
  )
}
