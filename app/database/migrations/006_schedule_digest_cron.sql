-- Every 5 minutes, call the send-scheduled-digests Edge Function, which emails every active
-- user whose schedule_time (in their timezone) falls in the last 5 minutes.
--
-- No secret is stored in this file. The job reads the shared secret from Supabase Vault at run
-- time (store it with `uv run python app/database/set_cron_secret.py`); until it exists the job
-- does nothing. The function checks X-Internal-Key itself and is deployed with verify_jwt = false
-- (supabase/config.toml), so no service-role key is ever placed in the database.
--
-- cron.schedule() with an existing job name replaces that job, so re-running this is safe.
-- To stop the schedule: SELECT cron.unschedule('send-scheduled-digests');
SELECT cron.schedule(
  'send-scheduled-digests',
  '*/5 * * * *',
  $job$
  SELECT net.http_post(
    url := 'https://dcuqbwmifkdiklsrwmlf.supabase.co/functions/v1/send-scheduled-digests',
    headers := jsonb_build_object(
      'Content-Type', 'application/json',
      'X-Internal-Key', s.decrypted_secret
    ),
    body := '{}'::jsonb,
    timeout_milliseconds := 30000
  )
  FROM vault.decrypted_secrets s
  WHERE s.name = 'internal_secret';
  $job$
);
