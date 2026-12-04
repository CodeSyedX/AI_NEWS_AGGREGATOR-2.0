-- Let signed-in users reach user_profiles through the Supabase Data API.
--
-- Tables created by the `postgres` role in this project only get REFERENCES/TRIGGER/TRUNCATE
-- for anon/authenticated by default (newer Supabase projects don't expose new tables to the
-- Data API automatically). Without table privileges Postgres rejects every request with
-- "permission denied for table user_profiles" before RLS is even evaluated.
--
-- Granted to `authenticated` only (never `anon`). Row-level security still limits each user
-- to their own row via the policies in 001/003 (auth.uid() = id).
-- The pipeline tables (tech_news, job_openings, ...) are deliberately NOT granted: the frontend
-- never reads them directly; they are only accessed server-side as `postgres`.

GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public.user_profiles TO authenticated;
