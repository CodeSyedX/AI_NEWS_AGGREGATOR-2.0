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

/** Short timezone name, e.g. "IST", "PST", "CET"; falls back to "GMT+5:30" style. */
export function timezoneAbbreviation(timeZone: string, at: Date = new Date()): string {
  let fallback = timeZone
  for (const locale of ['en-US', 'en-IN', 'en-GB', 'en-AU']) {
    try {
      const name = new Intl.DateTimeFormat(locale, { timeZone, timeZoneName: 'short' })
        .formatToParts(at)
        .find((part) => part.type === 'timeZoneName')?.value
      if (!name) continue
      if (!/^(GMT|UTC)/.test(name)) return name
      if (fallback === timeZone) fallback = name
    } catch {
      return timeZone // unknown zone: show it as stored
    }
  }
  return fallback
}

/** schedule_time is wall-clock time in the user's own timezone: "08:00:00" → "08:00 AM IST". */
export function formatScheduleTime(time: string, timeZone: string): string {
  const [h, m] = time.split(':').map(Number)
  if (Number.isNaN(h) || Number.isNaN(m)) return time
  const hour12 = h % 12 === 0 ? 12 : h % 12
  const clock = `${String(hour12).padStart(2, '0')}:${String(m).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`
  return `${clock} ${timezoneAbbreviation(timeZone)}`
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' })
}
