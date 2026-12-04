# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

"Prepwise Intel Engine": a daily pipeline that pulls AI news (NewsAPI) and job listings (JSearch via RapidAPI), dedupes them in PostgreSQL, embeds the news into a local ChromaDB, retrieves the items most relevant to a target career field, has Gemini write a 3-item markdown "career dashboard", and emails it through the Resend API. You can run it from the CLI or from a Streamlit UI.

## Commands

The project uses `uv` (`pyproject.toml` + `uv.lock`, Python >=3.12). There is no `requirements.txt` and no dev dependency group. Manage dependencies with `uv add` / `uv remove` so `uv.lock` stays in sync.

```bash
uv sync                                                    # Create .venv and install locked deps
docker compose -f docker/docker-compose.yml up -d          # Postgres 17 on :5432, db AI_NEWS_AGGREGATOR
uv run python app/database/create_tables.py                # Create missing tables only (non-destructive); enables RLS on Supabase
uv run python app/database/create_tables.py --reset        # DROP all tables + data, then recreate
uv run python app/database/migrate.py                      # Supabase only: apply pending SQL migrations (--status, --reapply, --mark-applied)
uv run python app/database/set_cron_secret.py              # Copy INTERNAL_SECRET from .env into Supabase Vault (read by the pg_cron job)
npx supabase functions deploy send-scheduled-digests --no-verify-jwt   # Deploy the scheduler Edge Function (after `npx supabase login` + `link`)
uv run python check_db.py                                  # Connectivity / schema / dedup write health check
uv run python main.py [hours] [top_n]                      # Full pipeline from CLI (hours default 168; field fixed to "AI/ML Engineer")
uv run streamlit run app_interface.py                      # UI on http://localhost:8501
uv run python -m app.runner                                # Only the NewsAPI ingestion step
uv run uvicorn app.api.main:app --reload --port 8000       # Web app backend (FastAPI)
cd frontend && npm install && npm run dev                  # Web app frontend on :5173 (proxies /api → :8000)
cd frontend && npm run build && npm run lint               # Type-check (tsc -b), production build, oxlint
```

There is no test suite, linter or formatter. `test_*.py` and `verify_*.py` in the repo root are gitignored scratch scripts that hit live APIs, not unit tests.

If a shell has an old `VIRTUAL_ENV` activated (for example from before the project moved into `Portfolio/`), `uv` ignores it and uses the project `.venv`. Plain `python` would use the stale env, so prefer `uv run`.

## Environment

`.env` sits at the repo root and is loaded with `python-dotenv` in several modules. `.env.example` is the template and lists every variable. The README has the same list as a table; keep the two in step.

- **Required by `main.py`** (it exits early if any is missing): `GEMINI_API_KEY`, `NEWS_API_KEY`, `RAPIDAPI_KEY`, `RESEND_API_KEY`, `DIGEST_TO_EMAIL` (where CLI digests go). Optional `RESEND_FROM_EMAIL` sets the sender; it must be on a domain verified in Resend, otherwise the default test sender `onboarding@resend.dev` can only deliver to the Resend account owner's address. No one supplies mailbox credentials; there is no SMTP anywhere. `job_search.py` also falls back to `RAPID_API_KEY`, but `main.py`'s check only accepts `RAPIDAPI_KEY`.
- **Database:** `app/database/connection.py::get_database_url()` uses `DATABASE_URL` if set (it rewrites a legacy `postgres://` scheme to `postgresql://`). Otherwise it builds the URL from `POSTGRES_USER/PASSWORD/HOST/PORT/DB`, whose defaults match `docker/docker-compose.yml`. Postgres database names are case-sensitive: the local DB is `AI_NEWS_AGGREGATOR`, not `ai_news_aggregator`.
- **Supabase (current setup):** the local `.env` sets `DATABASE_URL` to the Supabase **session pooler** (`aws-0-ap-southeast-1.pooler.supabase.com:5432`, user `postgres.<project-ref>`, db `postgres`). While it is set, every entry point uses Supabase and ignores the Docker DB; comment it out to go back to local. Don't switch to the direct host `db.<project-ref>.supabase.co`: it is IPv6-only and this dev machine has no IPv6. Passwords in the URL must be URL-encoded and must not keep the `[ ]` from Supabase's template.

## Architecture

The live pipeline is `app/daily_runner.py::run_daily_pipeline(hours=168, top_n, field, user_id=None)`. Both `main.py` and `app_interface.py` call it. The Streamlit UI asks only for a destination address and passes it as `recipient_email`. Stages:

1. **Ingest news**: `app/runner.py::run_scrapers(hours)` queries NewsAPI with a lookback of `hours`. The default is `DEFAULT_LOOKBACK_HOURS = 168` in `app/runner.py`, the single source of that default; `daily_runner.py` and `main.py` import it. Results are bulk-inserted into `tech_news`.

**`user_id`:** every row the pipeline writes (all four tables) is stamped with the `user_id` passed to `run_daily_pipeline`, which threads it through `run_scrapers` and every `Repository` create method; `get_historical_digests(user_id=...)` scopes the variety clause to that user. It is optional for now: `main.py` and the Streamlit UI pass nothing, so rows get NULL. It becomes required once the React frontend passes a real Supabase user ID. `Repository` validates it as a UUID up front (`ValueError` if malformed), and the DB foreign key rejects IDs not in `auth.users`. Dedup keys are still global (job/news `id` = md5 of URL, tutorial `id` = md5 of skill), so two users cannot yet own the same job, article or skill; per-user keys are needed before multi-user.
2. **Vectorize**: `app/services/rag_service.py::RAGMatrix` keeps a persistent ChromaDB at `app/chroma_db/` (gitignored and untracked, cleared on every run via `clear_old_vectors()`). Embeddings come from the custom `GeminiEmbeddingBridge` (`gemini-embedding-2`). **Each text must be sent as its own `types.Content`**: `gemini-embedding-2` treats a plain list of strings as parts of *one* input and returns a single embedding, which makes Chroma fail with `Inconsistent number of IDs, embeddings, documents…`. The bridge batches 100 per request and raises if the count comes back wrong. `add_articles_to_vector_store` embeds explicitly, skips articles with no URL (the ID) or no text, drops repeated URLs in a batch, never writes `None` metadata, asserts ids/embeddings/documents line up, and logs what it skipped.
3. **Jobs and dedup**: `app/services/job_search.py::fetch_fresh_jobs` fetches listings. `Repository.is_job_duplicate(url)` filters out jobs already stored, and new ones are inserted into `job_openings`.
4. **Retrieve**: `retrieve_relevant_context(field, limit=5)` returns the top semantic matches. It is only called if news was ingested.
5. **Generate**: `app/agent/digest_agent.py::DigestAgent` (`gemini-3.5-flash`, temperature 0.2, `max_output_tokens=2048`) writes the dashboard. The prompt requires a fixed markdown structure (title + ITEM 1/2/3). When digests exist in `generated_digest_logs`, an extra clause asking for variety is appended to the news context.
6. **Record upskill**: `parse_upskill_item()` in `daily_runner.py` reads the ITEM 1 section and extracts `Target Skill/Tool`, `Actionable Steps` and the quoted `Suggested Resource` phrase into `tutorial_resources`. If no skill line is found (for example Gemini's error notice), nothing is written. `create_tutorial_resource` skips skills already stored (keyed on an md5 of the lowercased name).
7. **Email and log**: `app/services/process_email.py::send_digest_email` renders HTML via `EmailAgent` / `CareerDashboardResponse.to_html()` (newspaper-style template; `EmailAgent` makes its own Gemini call for the greeting) and sends via `app/services/email_sender.py::send_html_email` (Resend SDK; returns a dict, never raises; the API key is read at send time, not import). Only after a successful send of a *generated* digest is it written to `generated_digest_logs`.

### Web app (`frontend/` + `app/api/main.py`)

- **Frontend:** React 19 + Vite + TypeScript (strict: `verbatimModuleSyntax` → use `import type`; unused locals are errors). There is exactly one Supabase JS client, `src/lib/supabase.ts` (PKCE, `detectSessionInUrl: true`); always import it, never call `createClient` elsewhere. The client exchanges `?code=` itself on load; `pages/AuthCallback.tsx` only awaits `getSession()` (which waits for that exchange) before querying `user_profiles` and navigating. **Never also call `exchangeCodeForSession`**: a code can only be used once. `useProfile` queries only when a session is confirmed.
- **Routing** (`App.tsx`): `RequireAuth` (session) → `RequireNoProfile` (`/onboarding`, first login only) or `RequireProfile` → `AppShell` (aurora + sidebar) for `/dashboard`, `/profile`. Profile data goes straight to Supabase via `hooks/useProfile.ts` (React Query), relying on the RLS own-row policies from migrations 001/003. Only pipeline runs go through FastAPI.
- **Design system** lives in `src/styles/globals.css` (CSS variables: `--bg-base #0D0F1A`, violet `#7C3AED`, amber for highlights only, rose for alerts/errors only; **no green, no cyan, no pure black #000 colours**; Syne headings / Inter body). Motion presets in `src/lib/motion.ts` (page fade+rise 0.4s, card stagger 0.08s, tap scale 0.97). `HeroMesh` (three.js) is lazy-loaded so it stays in its own chunk; keep it that way.
- **Backend auth:** this Supabase project signs user JWTs with **ES256**, so `verify_supabase_token` validates against the JWKS at `{SUPABASE_URL}/auth/v1/.well-known/jwks.json` (cached 10 min, refetched on unknown `kid`), checking audience `authenticated` and issuer `{SUPABASE_URL}/auth/v1`. `SUPABASE_JWT_SECRET` is only used for HS256 tokens and is empty here. The algorithm is pinned per token to an allow-list; never accept `none` or let the header choose freely.
- **`POST /api/run-digest`** loads the caller's profile (404 if none, 409 if `is_active` is false) and runs `run_daily_pipeline(user_id=sub, field=career_role, recipient_email=digest_email, recipient_name=<Google name>)` in a worker thread, returning 202 immediately. A process-wide lock allows **one run at a time** (409 otherwise), because every run clears and rebuilds the shared ChromaDB store. The lock is per process, so with several uvicorn workers that guarantee breaks; a real queue is needed before scaling out.
- `send_digest_email` / `run_daily_pipeline` take optional `recipient_email` / `recipient_name`; when omitted (CLI) the digest goes to `DIGEST_TO_EMAIL`. The result dict's `recipient` is what gets logged.
- **Scheduled digests:** pg_cron job `send-scheduled-digests` (migration 006, every 5 min) calls the Edge Function `supabase/functions/send-scheduled-digests` with `X-Internal-Key` read from **Vault** (`internal_secret`). The function (service-role client, injected by Supabase) selects active profiles whose local time is in `[schedule_time, +5 min)` (wraps midnight) and POSTs each `user_id` to `{FASTAPI_URL}/api/internal/run-scheduled-digests`. That endpoint has no JWT: it checks `X-Internal-Key` against `INTERNAL_SECRET` with `hmac.compare_digest` (503 if unset), looks up the profile and the Google name from `auth.users`, and starts a run that **waits** for the pipeline lock (user-triggered runs still get 409); a user already queued gets `already_queued`. **Never put a key in a migration file**: secrets live in `.env`, Vault and function secrets only. pg_net's function is `net.http_post` (not `extensions.`). The backend must be publicly reachable (tunnel while local); the function cannot reach `localhost`. A missed cron tick means that day's digest is skipped (no catch-up, no per-day dedup column).
- **Not built yet:** "Recent Digests" is a placeholder; "Delete Account" deletes the `user_profiles` row and signs out, but the `auth.users` record remains (deleting it needs the service-role key server-side); the Settings nav item is a placeholder.

### No fabricated content

There are no hardcoded fallback articles, jobs or RAG context. Keep it that way:
- When a feed has nothing new, the pipeline passes the marker `NO_FRESH_ITEMS = "NO FRESH ITEMS TODAY"` in place of that input. The prompt's "MISSING DATA RULE" makes Gemini write "_No fresh tech news today._" / "_No fresh job openings today._" for ITEM 2 / ITEM 3 and forbids inventing articles, companies, jobs or links.
- When **both** news and jobs are empty, Gemini is skipped. `build_no_fresh_items_notice(field)` is emailed instead, `results["digests"]["no_fresh_items"]` is `True`, and the notice is **not** logged to `generated_digest_logs` (that table feeds the variety clause). A sent notice still counts as `success`.
- Job dedup means repeated runs often find no *new* jobs, so ITEM 3's empty-state line is a normal outcome.

### Persistence

`app/database/models.py` defines 4 SQLAlchemy tables: `tech_news`, `tutorial_resources`, `job_openings`, `generated_digest_logs`, each with a nullable `user_id` UUID (no FK in the ORM, because `auth` only exists on Supabase). All DB access goes through `app/database/repository.py::Repository`, which creates its own session if none is passed. `create_tables.py` only runs `create_all`, which never alters existing tables.

**Migrations (Supabase only):** plain SQL files in `app/database/migrations/`, applied in filename order by `app/database/migrate.py`, which records each in `public.schema_migrations` (RLS on) and runs each file plus its record in one transaction. It refuses to run on plain PostgreSQL. Schema changes to existing tables go in a new numbered migration, not in `create_tables.py`.

Setup order on a new Supabase database:
1. `create_tables.py` creates the 4 pipeline tables (with `user_id`) and enables RLS.
2. `migrate.py` applies, in order:
   - `001_add_user_profiles.sql`: `user_profiles` (PK/FK to `auth.users`, cascade delete), RLS, SELECT/INSERT/UPDATE own-row policies.
   - `002_add_user_id_columns.sql`: on the 4 pipeline tables, adds `user_id` if missing, FK `<table>_user_id_fkey` to `auth.users` (`ON DELETE CASCADE`) and index `idx_<table>_user_id`. **Idempotent** (it must be: `create_tables.py` may already have added the column).
   - `003_user_profiles_updated_at_and_delete_policy.sql`: `public.set_updated_at()` (pinned `search_path`) + `BEFORE UPDATE` trigger on `user_profiles`, and the DELETE own-row policy.
   - `004_grant_user_profiles_to_authenticated.sql`: `GRANT SELECT, INSERT, UPDATE, DELETE` on `user_profiles` to `authenticated` (not `anon`).
   - `005_enable_pg_cron_and_net.sql`: `pg_net`, `pg_cron`.
   - `006_schedule_digest_cron.sql`: the 5-minute `cron.schedule` job (idempotent by job name). Then run `set_cron_secret.py`.

**Table grants are separate from RLS.** In this project, tables created as `postgres` give `anon`/`authenticated` only REFERENCES/TRIGGER/TRUNCATE by default, so a table the frontend reads through the Data API needs an explicit `GRANT ... TO authenticated` migration, or every request fails with `permission denied for table <name>` before RLS runs. That error is a missing GRANT, not a missing JWT or policy. Grant only what the browser needs; the pipeline tables are intentionally not granted.

After `create_tables.py --reset` on Supabase the FKs/indexes from 002 are gone but it is still recorded as applied: run `migrate.py --reapply 002` (the script prints this reminder). Migrations applied by hand can be recorded with `--mark-applied`. Never edit a migration that is applied on a shared DB unless the result is identical (002 was rewritten to be idempotent with the same names) and keep new ones idempotent where practical.

**Row-level security on Supabase:** Supabase exposes `public` tables through its Data API, so a table without RLS is readable and writable by anyone holding the project's publishable key. After every create or `--reset`, `create_tables.py::enable_rls_if_supabase()` enables RLS (with no policies) on every table in `Base.metadata`. It detects Supabase by the presence of the `anon` and `authenticated` roles, and does nothing on plain PostgreSQL. The pipeline connects as `postgres`, which bypasses RLS, so it is unaffected. Any new table must be created through `create_tables.py` (or have RLS enabled by hand); do not add permissive policies unless a client genuinely needs Data API access.

### Layout

```
app/
  agent/digest_agent.py           # DigestAgent (Gemini dashboard writer)
  database/                       # connection, models, repository, create_tables, migrate
  database/migrations/*.sql       # numbered Supabase SQL migrations (run by migrate.py)
  services/job_search.py          # JSearch
  services/rag_service.py         # ChromaDB + GeminiEmbeddingBridge
  services/process_email.py       # EmailAgent + HTML template + send_digest_email
  services/email_sender.py        # Resend delivery (single server sender)
  runner.py                       # NewsAPI ingestion, DEFAULT_LOOKBACK_HOURS
  daily_runner.py                 # run_daily_pipeline, NO_FRESH_ITEMS, parse_upskill_item
  api/main.py                     # FastAPI: JWT auth, /api/run-digest, /api/me/profile, /api/health
frontend/                         # React + Vite web app (see 'Web app' above)
supabase/functions/send-scheduled-digests/  # Deno Edge Function for scheduled runs; supabase/config.toml
docker/docker-compose.yml
app_interface.py  main.py  check_db.py  .env.example
```

The earlier scraper-based version (`app/scrapers/`, `app/config.py`, `curator_agent.py`, `process_anthropic/youtube/curator/digest.py`, `services/email.py`, `youtube_lookup.py`, `agent/email_agent.py`, `app/profiles/`, `INDEX.html`, `history.json`) has been deleted. `EmailAgent` was merged into `process_email.py` before `email_agent.py` was removed. Don't reintroduce imports of those modules.
