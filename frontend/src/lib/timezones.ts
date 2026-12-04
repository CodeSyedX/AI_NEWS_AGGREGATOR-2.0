export const DEFAULT_TIMEZONE = 'Asia/Calcutta'

const FALLBACK_TIMEZONES = [
  'UTC',
  'Asia/Calcutta',
  'Asia/Dubai',
  'Asia/Singapore',
  'Asia/Tokyo',
  'Australia/Sydney',
  'Europe/Berlin',
  'Europe/London',
  'America/New_York',
  'America/Chicago',
  'America/Denver',
  'America/Los_Angeles',
]

/**
 * Full IANA timezone list from the browser. Browsers list the canonical
 * 'Asia/Kolkata'; the legacy alias 'Asia/Calcutta' (the DB default) is kept in the list too
 * so an existing value always shows as selected.
 */
export function getTimezones(): string[] {
  let zones: string[]
  try {
    zones = Intl.supportedValuesOf('timeZone')
  } catch {
    zones = FALLBACK_TIMEZONES
  }
  const set = new Set(zones)
  set.add(DEFAULT_TIMEZONE)
  set.add('UTC')
  return [...set].sort((a, b) => a.localeCompare(b))
}
