// Called by pg_cron every 5 minutes (migration 006). Finds active users whose schedule_time,
// in their own timezone, fell within the last 5 minutes and asks the FastAPI backend to run
// their digest (the pipeline itself is Python and can't run here).
//
// Function secrets (`supabase secrets set ...`):
//   INTERNAL_SECRET  same value as the backend's .env; required on the incoming call and
//                    forwarded to the backend as X-Internal-Key
//   FASTAPI_URL      public base URL of the backend, e.g. https://api.example.com
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are injected by Supabase automatically.
import { createClient } from 'jsr:@supabase/supabase-js@2'

const WINDOW_MINUTES = 5

type Profile = {
  id: string
  digest_email: string
  career_role: string
  schedule_time: string // Postgres TIME, "HH:MM:SS"
  timezone: string
}

function safeEqual(a: string, b: string): boolean {
  const enc = new TextEncoder()
  const x = enc.encode(a)
  const y = enc.encode(b)
  let diff = x.length ^ y.length
  for (let i = 0; i < Math.max(x.length, y.length); i++) diff |= (x[i] ?? 0) ^ (y[i] ?? 0)
  return diff === 0
}

/** Minutes since midnight of `now` on the wall clock of `timeZone`. Throws on an invalid zone. */
function minutesInZone(now: Date, timeZone: string): number {
  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone,
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).formatToParts(now)
  const get = (type: string) => Number(parts.find((p) => p.type === type)?.value)
  return get('hour') * 60 + get('minute')
}

/** True if local time is in [schedule_time, schedule_time + 5 min), across midnight too. */
function isDue(profile: Profile, now: Date): boolean {
  const [h, m] = profile.schedule_time.split(':').map(Number)
  const scheduled = h * 60 + m
  const current = minutesInZone(now, profile.timezone)
  const elapsed = (current - scheduled + 1440) % 1440
  return elapsed < WINDOW_MINUTES
}

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

Deno.serve(async (req) => {
  if (req.method !== 'POST') return json({ error: 'Method not allowed' }, 405)

  const internalSecret = Deno.env.get('INTERNAL_SECRET') ?? ''
  if (!internalSecret) return json({ error: 'INTERNAL_SECRET is not set' }, 500)
  if (!safeEqual(req.headers.get('X-Internal-Key') ?? '', internalSecret)) {
    return json({ error: 'Unauthorized' }, 401)
  }

  // Service-role client: bypasses RLS to read every active profile. Never exposed to browsers.
  const supabase = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {
    auth: { persistSession: false },
  })
  const { data, error } = await supabase
    .from('user_profiles')
    .select('id, digest_email, career_role, schedule_time, timezone')
    .eq('is_active', true)
  if (error) {
    console.error('Failed to load profiles:', error.message)
    return json({ error: 'Failed to load profiles' }, 500)
  }

  const now = new Date()
  const due: Profile[] = []
  let skipped = 0
  for (const profile of (data ?? []) as Profile[]) {
    try {
      if (isDue(profile, now)) due.push(profile)
      else skipped++
    } catch {
      console.warn(`Skipping ${profile.id}: invalid timezone "${profile.timezone}"`)
      skipped++
    }
  }

  const fastapiUrl = (Deno.env.get('FASTAPI_URL') ?? '').replace(/\/+$/, '')
  let triggered = 0
  let failed = 0
  for (const profile of due) {
    if (!fastapiUrl) {
      console.error(`Due: ${profile.id}, but FASTAPI_URL is not set; not triggered`)
      failed++
      continue
    }
    try {
      const res = await fetch(`${fastapiUrl}/api/internal/run-scheduled-digests`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-Internal-Key': internalSecret },
        body: JSON.stringify({ user_id: profile.id, trigger: 'scheduled' }),
        signal: AbortSignal.timeout(15_000),
      })
      const text = await res.text()
      console.log(`Triggered ${profile.id}: HTTP ${res.status} ${text}`)
      if (res.ok) triggered++
      else failed++
    } catch (e) {
      console.error(`Trigger failed for ${profile.id}:`, e instanceof Error ? e.message : e)
      failed++
    }
  }

  console.log(`Run at ${now.toISOString()}: triggered=${triggered} skipped=${skipped} failed=${failed}`)
  return json({ triggered, skipped, failed })
})
