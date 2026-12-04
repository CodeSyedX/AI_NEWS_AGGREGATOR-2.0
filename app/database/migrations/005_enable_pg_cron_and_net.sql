-- Extensions for scheduled digests (see 006).
-- pg_net: async HTTP from Postgres. Its functions always live in the `net` schema
-- (net.http_post), whatever schema the extension itself is registered in.
CREATE EXTENSION IF NOT EXISTS pg_net SCHEMA extensions;
-- pg_cron: job scheduler (creates the `cron` schema).
CREATE EXTENSION IF NOT EXISTS pg_cron;
GRANT USAGE ON SCHEMA cron TO postgres;
