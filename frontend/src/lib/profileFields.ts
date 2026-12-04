/** Quick-pick chips for career_role (Onboarding step 2). */
export const ROLE_PICKS = [
  'ML Engineer',
  'Data Scientist',
  'Product Manager',
  'Full Stack Developer',
  'AI Researcher',
  'DevOps Engineer',
]

export const isValidEmail = (value: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim())

/** "08:00" / "08:00:00" → "8:00 AM" in the user's locale. */
export function formatTime(time: string): string {
  const [h, m] = time.split(':').map(Number)
  if (Number.isNaN(h) || Number.isNaN(m)) return time
  const d = new Date()
  d.setHours(h, m, 0, 0)
  return d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' })
}
