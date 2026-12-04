-- Give every pipeline row an owning user.
-- Nullable on purpose: existing rows have no owner, and no data is dropped or rewritten.
-- ON DELETE CASCADE matches user_profiles: deleting an auth user removes their rows.
--
-- Idempotent: the user_id column itself is also declared in app/database/models.py, so on a
-- fresh database create_tables.py may already have added it (without FK/index). This file
-- then only adds what is missing. Safe to re-run, e.g. after `create_tables.py --reset`.

DO $$
DECLARE
    t TEXT;
BEGIN
    FOREACH t IN ARRAY ARRAY['tech_news', 'job_openings', 'generated_digest_logs', 'tutorial_resources']
    LOOP
        EXECUTE format('ALTER TABLE public.%I ADD COLUMN IF NOT EXISTS user_id UUID', t);

        IF NOT EXISTS (
            SELECT 1 FROM pg_constraint
            WHERE conname = t || '_user_id_fkey' AND conrelid = format('public.%I', t)::regclass
        ) THEN
            EXECUTE format(
                'ALTER TABLE public.%I ADD CONSTRAINT %I FOREIGN KEY (user_id) '
                'REFERENCES auth.users(id) ON DELETE CASCADE',
                t, t || '_user_id_fkey'
            );
        END IF;

        EXECUTE format('CREATE INDEX IF NOT EXISTS %I ON public.%I (user_id)', 'idx_' || t || '_user_id', t);
    END LOOP;
END
$$;
