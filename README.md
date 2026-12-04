# 🪐 Prepwise Intel Engine: Autonomous Hybrid-RAG Multi-Agent Pipeline

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue)
![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-success)
![Gemini](https://img.shields.io/badge/LLM-Gemini%203.5%20Flash-orange)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![License](https://img.shields.io/badge/License-MIT-green)

An enterprise-grade, hybrid cloud-local intelligence pipeline that orchestrates distributed web ingestion hooks, strict transactional deduplication matrices, semantic vector-space mappings, and localized multi-agent inference nodes to synthesize and deliver hyper-personalized engineering roadmaps and real-time job market telemetry straight to a user's inbox.

---

# 📑 Table of Contents

- [🚀 Architecture Core Features](#-architecture-core-features)
- [📸 System Telemetry Showcase](#-system-telemetry-showcase)
- [📖 The Engineering Journey: Evolution & Paradigms](#-the-engineering-journey-evolution--paradigms)
- [🛠️ Deep-Dive System Flow Topology](#️-deep-dive-system-flow-topology)
- [📂 Project Structure](#-project-structure)
- [⚙️ Installation](#️-installation)
- [🔐 Environment Variables](#-environment-variables)
- [🗄️ Database Setup](#️-database-setup)
- [▶️ Running the Project](#️-running-the-project)
- [🚀 Future Improvements](#-future-improvements)
- [📄 License](#-license)

---

# 🚀 Architecture Core Features

* **Autonomous Semantic Aggregation:** Automated background hooks capturing continuous real-time machine learning updates and structural job vectors.
* **Transactional Hygiene Matrix:** Active PostgreSQL hash-deduplication filters protecting downstream storage layers from indexing repetitive web elements.
* **Decoupled Vector Embeddings:** Integrated `GeminiEmbeddingBridge` routing textual payloads cleanly to `gemini-embedding-2` to construct local ChromaDB collections.
* **Dynamic Content RAG Matrix:** Semantic vector proximity searches executing spatial coordinate matching to mathematically filter relevant pipeline data.
* **Deterministic Agent Generation:** A highly constrained `DigestAgent` utilizing zero-thinking token configuration parameters to guarantee stable, un-clipped markdown dispatches.
* **Telemetry Monitoring Interface:** A decoupled frontend UI mapped via Streamlit providing real-time vertical progress nodes of the core execution cycle.
* **Secure Downstream Distribution:** Resend API integration packaging AI markdown structures straight into native email client responsive views.

---

## 📸 System Telemetry Showcase

### 1. Live System Pipeline Blueprint UI
The interactive Streamlit interface provides an end-to-end telemetry map of the data parsing pipeline, eliminating standard command-line opacity.
![Live System Pipeline Blueprint](assets/dashboard_ui.png)

### 2. Synthesized Email Output
The production dashboard delivered through the Resend email API, containing dynamically extracted upskill roadmaps, breakthrough tech metrics, and contextual job openings.
![Dispatched Email Analytics Dashboard](assets/email_output.png)

---

## 📖 The Engineering Journey: Evolution & Paradigms

### A. What It Was Originally
The initial blueprint of this application was envisioned as a localized, linear Python data script. It was designed to run raw scrapers sequentially, gather high-level news descriptions, and pass the entire unformatted dump directly to a remote Large Language Model (LLM) prompt layer to compile a summary email.

### B. What It Lacked (The Engineering Problem)
During baseline iteration passes, several critical production flaws were discovered:
* **Contextual Redundancy:** Without structural history filters, the system repeatedly fetched and suggested the exact same tools day after day.
* **Token Inefficiency:** Passing un-indexed, raw textual masses directly to the LLM caused severe context window clutter, inflating API consumption costs and degrading the granularity of generation results.
* **Architecture Mismatches:** Legacy standalone text embedding calls returned `404 NOT_FOUND` routing errors on modern API versions due to endpoint deprecations.
* **Response Clipping:** Enabling native reasoning token budgets (`thought_signature`) on background automated execution tasks caused email parsers to encounter non-text payloads, leading to empty or truncated outputs.

### C. How We Wished to Change It
The core vision pivoted from a brittle background script to a decoupled, multi-tier data pipeline governed by two distinct database engines:
* A **Relational Database Management System (RDBMS)** to handle absolute transactional deduplication, logging consistency, and state history tracking.
* An **Unstructured Vector Space Matrix** to handle mathematical semantic queries, keeping the input context contextually lean and cost-effective.
* A **Real-Time Visualization UI** to replace terminal execution logs, allowing non-technical end-users to securely provision parameters on demand.

### D. What We Did & How We Did It
To achieve this architecture, the entire application layer was rebuilt into clear, modular separation of concerns:
* **Relational Persistence Layer (PostgreSQL):** Configured a relational schema instance mapped through SQLAlchemy. It transactionally hashes incoming job URLs and article payloads, preventing redundant database writes and enforcing structural lookback filters.
* **Semantic Retrieval-Augmented Generation (ChromaDB & RAG Matrix):** Implemented an open-source vector store running a custom `GeminiEmbeddingBridge`. This module captures inputs, routes them cleanly via HTTP POST to the modern `gemini-embedding-2` endpoint, maps text chunks into high-dimensional vector coordinates, and isolates contextual text matching using spatial vector distances.
* **Agentic Synthesis Core (Gemini-3.5-Flash):** Deployed a custom `DigestAgent` configured with an explicit output boundary (`max_output_tokens=1048`) and a zeroed reasoning budget (`"thinking_budget": 0`) to enforce rapid, stable, plain markdown returns easily rendered into the HTML email.
* **System Control Tower Frontend (Streamlit):** Developed a unified frontend dashboard utilizing dynamic state status objects, enabling real-time progression monitoring across the five sequential pipeline stages.

---

## 🛠️ Deep-Dive System Flow Topology

```text
==================================================================================================
                        PREPWISE INTEL ENGINE: END-TO-END TELEMETRY MAP
==================================================================================================

  [ USER LAYER ]                   [ INGESTION ENGINE ]                 [ TRANSACTIONAL FILTER ]
  Streamlit Frontend Input        Live Scrapers / API Hooks             PostgreSQL Relational DB
 ┌───────────────────────┐        ┌────────────────────────┐            ┌──────────────────────┐
 │ • Target Career Track │        │ • NewsAPI (Tech News)  │            │                      │
 │ • Recipient Email     │        │ • JSearch API (Jobs)   │            │  Historical Logs     │
 │                       │        │                        │            │  & Sent Digests      │
 └───────────┬───────────┘        └───────────┬────────────┘            └──────────┬───────────┘
             │                                │                                    │
             │ (Pass Profile)                 │ (Default 168h window)              │
             ▼                                ▼                                    │
 ┌───────────────────────┐        ┌────────────────────────┐                       │
 │  app_interface.py     │───────►│  app/runner.py         │                       │
 │  Initializes Context  │        │  Gathers Raw Payloads  │                       │
 └───────────────────────┘        └───────────┬────────────┘                       │
                                              │                                    │
                                              │ [Array of Dict Raw Entries]        │
                                              ▼                                    │
                                  ┌────────────────────────┐                       │
                                  │  app/daily_runner.py   │                       │
                                  │  Master Pipeline Loop  │                       │
                                  └───────────┬────────────┘                       │
                                              │                                    │
                           ┌──────────────────┴──────────────────┐                 │
                           ▼                                     ▼                 │
                 [ TECHNICAL ARTICLES ]                 [ LIVE JOB OPENINGS ]      │
                           │                                     │                 │
                           ▼                                     ▼                 │
                 ┌───────────────────┐                 ┌───────────────────┐       │
                 │   Check Data      │                 │  repo.is_job_duplicate()  │
                 │   Availability    │                 │  Queries DB URL Hash  │◄──┘
                 └─────────┬─────────┘                 └─────────┬─────────┘
                           │                                     │
                 ┌─────────┴─────────┐                 ┌─────────┴─────────┐
                 │ Data Present?     │                 │ Unique Job Entry? │
                 └─────┬─────────┬───┘                 └─────┬─────────┬───┘
                    Yes│       No│                        Yes│       No│
                       ▼         ▼                           ▼         ▼
        ┌──────────────┐ ┌───────────────┐     ┌─────────────┐ ┌───────────────┐
        │ Use Scraped  │ │ Log: No News  │     │ Save to DB  │ │ Skip Duplicate│
        │ News Entries │ │ (no fake data)│     │ Postgres    │ │ Entry Pass    │
        └──────┬───────┘ └───────┬───────┘     └──────┬──────┘ └───────────────┘
               │                 │                    │
               └────────┬────────┘                    │ [Clean Deduplicated String]
                        │                             ▼
                        │ [Formatted JSON Arrays]  ┌───────────────────────────┐
                        ▼                          │ Build Plain Text Block    │
           ┌───────────────────────────┐           │ (raw_jobs_text)           │
           │  app/services/rag_service │           └─────────────┬─────────────┘
           └────────────┬──────────────┘                         │
                        │                                        │
                        ▼                                        │
           ┌───────────────────────────┐                         │
           │  GeminiEmbeddingBridge    │                         │
           │  POST Request via HTTP    │                         │
           └────────────┬──────────────┘                         │
                        │                                        │
                        ▼ [1536-Dimensional Spatial Vectors]     │
           ┌───────────────────────────┐                         │
           │  Local ChromaDB Index     │                         │
           │  Stores & Refreshes Text  │                         │
           └────────────┬──────────────┘                         │
                        │                                        │
                        ▼ (Run Query: target_field matching)     │
           ┌───────────────────────────┐                         │
           │  Semantic Context Filter  │                         │
           │  Extract Top 5 Proximities│                         │
           └────────────┬──────────────┘                         │
                        │                                        │
                        ▼ [semantically_relevant_news String]    │
           ┌───────────────────────────┐                         │
           │ Empty? -> NO FRESH ITEMS  │                         │
           │ (no fabricated fallback)  │                         │
           └────────────┬──────────────┘                         │
                        │                                        │
                        ▼ [Clean Filtered News Matrix]           │
           ┌───────────────────────────┐                         │
           │  Build Combined Context   │                         │
           │  Appends Exclusion Clause │◄────────────────────────┼──────────────────────────┐
           └────────────┬──────────────┘                         │                          │
                        │                                        │                          │
                        ▼ [enriched_news_context String]         │                          │
           ┌───────────────────────────┐                         │                          │
           │   app/agent/digest_agent  │◄────────────────────────┘                          │
           │   Instantiates Inference  │                                                    │
           └────────────┬──────────────┘                                                    │
                        │                                                                   │
                        ▼                                                                   │
 ┌────────────────────────────────────────────────────────────────────────┐                 │
 │ GEMINI-3.5-FLASH INFRASTRUCTURE ENGINE                                 │                 │
 ├────────────────────────────────────────────────────────────────────────┤                 │
 │  Input Tokens Configured:  [ enriched_news_context + raw_jobs_text ]   │                 │
 │  Output Rules Constraint:  [ max_output_tokens=2048 ]                  │                 │
 │  Performance Tuning parameters:                                        │                 │
 │  • thinking_config = {"thinking_budget": 0} -> Drops thought_signature │                 │
 │  • temperature = 0.2                         -> Assures Exactness      │                 │
 └──────────────────┬─────────────────────────────────────────────────────┘                 │
                    │                                                                       │
                    ▼ [Structured Plain Text Markdown Output]                               │
 ┌────────────────────────────────────────────────────────────────────────┐                 │
 │ Relational DB Cache Extraction                                         │                 │
 │ parse_upskill_item() -> saves Gemini's ITEM 1 skill to the DB table    │                 │
 └──────────────────┬─────────────────────────────────────────────────────┘                 │
                    │                                                                       │
                    ▼                                                                       │
 ┌────────────────────────────────────────────────────────────────────────┐                 │
 │  app/services/process_email.py                                         │                 │
 │  Assembles Layout Template Structure & Sends via the Resend API        │                 │
 └──────────────────┬─────────────────────────────────────────────────────┘                 │
                    │                                                                       │
                    ▼                                                                       │
           ┌───────────────────────────┐                                                    │
           │ Email Delivery Dispatch?  │                                                    │
           └─────┬───────────────┬─────┘                                                    │
              Yes│             No│                                                          │
                 ▼               ▼                                                          │
 ┌────────────────────────┐  ┌───────────────────────┐                                      │
 │  repo.log_generated    │  │ Log Pipeline Terminal │                                      │
 │  _digest()             │  │ Error Stack Trace     │                                      │
 └───────────────┬────────┘  └───────────────────────┘                                      │
                 │                                                                          │
                 ▼ (Appends to PostgreSQL generated_digest_logs table)                      │
 ┌────────────────────────────────────────────────────────────────────────┐                 │
 │  🏁 PIPELINE TERMINATION: Terminal prints SUCCESS metrics & durations   │─────────────────┘
 └────────────────────────────────────────────────────────────────────────┘
==================================================================================================
```

If neither news nor jobs turn up anything new, the Gemini step is skipped and a short "No fresh items today" email is sent instead.

---

## 📂 Project Structure

```text
AI_NEWS_AGGREGATOR/
│
├── app/
│   ├── agent/
│   │   └── digest_agent.py      # Gemini DigestAgent: writes the 3-item markdown dashboard
│   ├── database/
│   │   ├── connection.py        # SQLAlchemy engine (DATABASE_URL or POSTGRES_* variables)
│   │   ├── models.py            # tech_news, tutorial_resources, job_openings, generated_digest_logs
│   │   ├── repository.py        # All database reads/writes and deduplication checks
│   │   ├── create_tables.py     # Creates missing tables (--reset drops everything first)
│   │   ├── migrate.py           # Applies migrations/*.sql in order (Supabase only)
│   │   ├── set_cron_secret.py   # Stores INTERNAL_SECRET in Supabase Vault for the pg_cron job
│   │   └── migrations/          # Numbered SQL migrations: user_profiles, user_id columns, RLS policies
│   ├── services/
│   │   ├── job_search.py        # JSearch (RapidAPI) job listings
│   │   ├── rag_service.py       # ChromaDB vector store + GeminiEmbeddingBridge
│   │   ├── process_email.py     # HTML email rendering (EmailAgent), send_digest_email
│   │   └── email_sender.py      # Resend API delivery from the single server address
│   ├── api/
│   │   └── main.py              # FastAPI backend for the web app (/api/run-digest, /api/me/profile)
│   ├── runner.py                # NewsAPI ingestion into the tech_news table
│   └── daily_runner.py          # run_daily_pipeline(): the end-to-end pipeline
│
├── frontend/                    # React + Vite web app (Supabase Google sign-in, onboarding, dashboard)
│   ├── src/pages/               # Landing, AuthCallback, Onboarding, Dashboard, Profile
│   ├── src/components/          # HeroMesh (3D), GlassCard, Sidebar, AuroraBackground, …
│   └── .env.example             # VITE_SUPABASE_URL / VITE_SUPABASE_ANON_KEY
├── supabase/
│   ├── config.toml              # Supabase CLI config (verify_jwt off for the cron-called function)
│   └── functions/send-scheduled-digests/index.ts  # Edge Function: finds due users, calls the backend
├── docker/
│   └── docker-compose.yml       # Local PostgreSQL 17
├── assets/                      # Screenshots used in this README
├── app_interface.py             # Streamlit dashboard
├── main.py                      # CLI entry point
├── check_db.py                  # Database connectivity / schema health check
├── pyproject.toml               # Project metadata and dependencies (managed by uv)
├── uv.lock                      # Locked dependency versions
├── .env.example                 # Template for your .env file
└── README.md
```

The local ChromaDB store is created at `app/chroma_db/` at runtime and cleared at the start of every run.

---

# ⚙️ Installation

### Prerequisites

- Python **3.12+**
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (Python package and project manager)
- [Docker](https://docs.docker.com/get-docker/) with Docker Compose (for the local PostgreSQL database)
- [Node.js](https://nodejs.org) 20+ (only for the web app in `frontend/`)

## 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/AI_NEWS_AGGREGATOR.git
cd AI_NEWS_AGGREGATOR
```

> **Note:** Replace `<your-username>` with your actual GitHub username.

## 2. Install Dependencies

```bash
uv sync
```

This creates a `.venv/` virtual environment in the project folder and installs the exact versions pinned in `uv.lock`. There is no need to create or activate a virtual environment by hand: prefix commands with `uv run` and they run inside it.

---

# 🔐 Environment Variables

Copy the template and fill in your own values:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | Yes | Google AI Studio key, used for Gemini generation and embeddings |
| `NEWS_API_KEY` | Yes | [NewsAPI](https://newsapi.org) key for AI news ingestion |
| `RAPIDAPI_KEY` | Yes | [RapidAPI](https://rapidapi.com) key with access to the JSearch API |
| `RESEND_API_KEY` | Yes | API key from [resend.com](https://resend.com/api-keys); every digest is sent through Resend |
| `RESEND_FROM_EMAIL` | No | Sender, e.g. `Prepwise Intel <digest@yourdomain.com>`, on a domain verified in Resend. Defaults to the test sender `onboarding@resend.dev` (see note below) |
| `INTERNAL_SECRET` | Scheduled digests | Random 32+ character secret shared by pg_cron, the Edge Function and `/api/internal/run-scheduled-digests` (see [Scheduled Digests](#scheduled-digests)) |
| `DIGEST_TO_EMAIL` | CLI / Streamlit | Where those digests are delivered. The web app sends to each user's `digest_email` instead |
| `POSTGRES_USER` | No (default `postgres`) | Database user |
| `POSTGRES_PASSWORD` | No (default `postgres`) | Database password |
| `POSTGRES_DB` | No (default `AI_NEWS_AGGREGATOR`) | Database name |
| `POSTGRES_HOST` | No (default `localhost`) | Database host |
| `POSTGRES_PORT` | No (default `5432`) | Database port |
| `SUPABASE_URL` | Web app only | `https://<project-ref>.supabase.co`, used to verify sign-in tokens |
| `SUPABASE_ANON_KEY` | No | Supabase publishable key (the frontend's `.env` uses the same value) |
| `SUPABASE_JWT_SECRET` | No | Only for Supabase projects still issuing legacy HS256 tokens |
| `DATABASE_URL` | No | Full connection URL, e.g. `postgresql://postgres:postgres@localhost:5432/AI_NEWS_AGGREGATOR`. If set, it is used instead of the `POSTGRES_*` variables |

The `POSTGRES_*` values are read both by the application and by `docker/docker-compose.yml`, so the database container and the app always agree.

> **⚠️ Security Note**
>
> Never commit your `.env` file. Users never give the app email credentials, only a destination address; all mail goes out from one sender through Resend.
>
> **Resend sender:** until you [verify a domain](https://resend.com/domains) and set `RESEND_FROM_EMAIL` on it, Resend only lets the test sender `onboarding@resend.dev` deliver to the email address of your own Resend account. To email other users of the web app, verify a domain first.

---

# 🗄️ Database Setup

## 1. Start PostgreSQL

```bash
docker compose -f docker/docker-compose.yml up -d
```

This starts PostgreSQL 17 on port `5432` and creates the `AI_NEWS_AGGREGATOR` database using the `POSTGRES_*` values from your `.env` (or the defaults above). Data is kept in a Docker volume between restarts.

## 2. Create the Tables

```bash
uv run python app/database/create_tables.py
```

This only creates tables that don't exist yet; existing data is never touched. To wipe the database and start over, add `--reset` (**this deletes all stored data**):

```bash
uv run python app/database/create_tables.py --reset
```

## 3. Apply the Migrations (Supabase only)

If `DATABASE_URL` points at Supabase, apply the SQL migrations in `app/database/migrations/` (user profiles, per-user `user_id` columns, row-level security policies). They are applied in filename order and tracked in a `schema_migrations` table, so running it again only applies new ones:

```bash
uv run python app/database/migrate.py            # apply pending migrations
uv run python app/database/migrate.py --status   # see what is applied / pending
```

They depend on Supabase's `auth` schema, so skip this step for the local Docker database. After `create_tables.py --reset` on Supabase, run `uv run python app/database/migrate.py --reapply 002`.

## 4. (Optional) Check the Connection

```bash
uv run python check_db.py
```

---

# ▶️ Running the Project

## Run the Pipeline from the CLI

```bash
uv run python main.py            # 168-hour (7-day) news lookback by default
uv run python main.py 24         # custom news lookback window in hours
```

## Launch the Streamlit Dashboard

```bash
uv run streamlit run app_interface.py
```

Once the server starts, open your browser and navigate to:

```text
http://localhost:8501
```

If neither NewsAPI nor JSearch returns anything new, no dashboard is generated: you receive a short "No fresh items today" email instead of made-up content.

## Run the Web App (React + FastAPI)

The web app lets people sign in with Google, set their digest preferences, and trigger a digest that is emailed to them. It needs Supabase as the database (see [Apply the Migrations](#3-apply-the-migrations-supabase-only)) and [Node.js](https://nodejs.org) 20+.

**One-time Supabase setup** (Dashboard → Authentication):

1. **Sign In / Providers → Google**: enable it and paste a Google OAuth client ID and secret ([Google Cloud Console](https://console.cloud.google.com/apis/credentials) → OAuth client ID → Web application). In Google, add the callback URL Supabase shows you as an *Authorized redirect URI*.
2. **URL Configuration**: set *Site URL* to `http://localhost:5173` and add `http://localhost:5173/auth/callback` to *Redirect URLs*.

**One-time frontend setup:**

```bash
cd frontend
npm install
cp .env.example .env      # then fill in VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY
```

**Run both** (two terminals):

```bash
# Terminal 1 (backend)
uv run uvicorn app.api.main:app --reload --port 8000

# Terminal 2 (frontend)
cd frontend && npm run dev
```

The frontend runs on http://localhost:5173 and proxies `/api/*` to the backend on `:8000`.

| Endpoint | Auth | Purpose |
|---|---|---|
| `GET /api/health` | — | Liveness check |
| `GET /api/me/profile` | Bearer | The caller's `user_profiles` row |
| `POST /api/run-digest` | Bearer | Queue a pipeline run for the caller: their `career_role` as the topic, emailed to their `digest_email`. Returns `202 {"status": "queued"}`; `409` if a run is already in progress |

Requests carry the user's Supabase access token. The backend verifies it against Supabase's public signing keys (ES256), so no JWT secret is needed; `SUPABASE_JWT_SECRET` is only used if a project still issues legacy HS256 tokens. Each digest goes to the user's `digest_email` from the server's Resend sender (`RESEND_FROM_EMAIL`), so `RESEND_API_KEY` and the other pipeline variables above are still required.


---

## Scheduled Digests

Each user picks a daily `schedule_time` and `timezone` during onboarding. Delivery runs like this:

```
pg_cron (every 5 min) ──► Edge Function send-scheduled-digests ──► FastAPI /api/internal/run-scheduled-digests ──► pipeline ──► Resend
                          (finds active users whose local time     (X-Internal-Key auth; runs queue one
                           is within 5 min after schedule_time)     at a time)
```

The pipeline is Python, so the Edge Function only decides *who* is due and asks the backend to run them. **The backend must therefore be reachable from the internet.** `localhost` is not: while developing, expose it with a tunnel, for example `cloudflared tunnel --url http://localhost:8000`, and use the HTTPS URL it prints as `FASTAPI_URL`.

**One-time setup:**

```bash
# 1. Database: pg_cron + pg_net, and the 5-minute job (migrations 005 and 006)
uv run python app/database/migrate.py

# 2. Put INTERNAL_SECRET (from .env) in Supabase Vault, where the cron job reads it
uv run python app/database/set_cron_secret.py

# 3. Supabase CLI (Supabase doesn't support `npm install -g supabase`; use npx)
npx supabase login
npx supabase link --project-ref dcuqbwmifkdiklsrwmlf

# 4. Function secrets: the same INTERNAL_SECRET, and where the backend is reachable
npx supabase secrets set INTERNAL_SECRET=<value from .env> FASTAPI_URL=https://<your-public-backend-url>

# 5. Deploy (verify_jwt is off in supabase/config.toml: the function checks X-Internal-Key itself)
npx supabase functions deploy send-scheduled-digests --no-verify-jwt
```

Keep the backend running (`uv run uvicorn app.api.main:app --port 8000`) with `RESEND_API_KEY` and `INTERNAL_SECRET` set. Every 5 minutes the function logs `triggered / skipped / failed` (Supabase Dashboard → Edge Functions → Logs).

- **Change the secret:** update `.env`, rerun `set_cron_secret.py`, rerun `npx supabase secrets set INTERNAL_SECRET=...`, and restart the backend.
- **Stop scheduling:** run `SELECT cron.unschedule('send-scheduled-digests');` in the SQL editor.
- **Job history:** `SELECT * FROM cron.job_run_details ORDER BY start_time DESC LIMIT 20;` and `SELECT * FROM net._http_response ORDER BY created DESC LIMIT 20;`

No service-role key is stored in the database or in `.env`: Supabase injects it into the Edge Function automatically.

---

# 🚀 Future Improvements

- LangGraph orchestration
- Kubernetes deployment
- Cloud PostgreSQL
- Pinecone support
- Host the backend publicly so scheduled digests run without a tunnel
- Database migrations (Alembic)
- Automated tests and CI/CD

---

# 📄 License

This repository is intended for educational and portfolio purposes.
