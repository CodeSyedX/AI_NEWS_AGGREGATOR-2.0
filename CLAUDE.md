# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

"Prepwise Intel Engine": a daily pipeline that pulls AI news (NewsAPI) and job listings (JSearch via RapidAPI), dedupes them in PostgreSQL, embeds the news into a local ChromaDB, retrieves the items most relevant to a target career field, has Gemini write a 3-item markdown "career dashboard", and emails it over Gmail SMTP. You can run it from the CLI or from a Streamlit UI.

## Commands

The project uses `uv` (`pyproject.toml` + `uv.lock`, Python >=3.12). There is no `requirements.txt` and no dev dependency group. Manage dependencies with `uv add` / `uv remove` so `uv.lock` stays in sync.

```bash
uv sync                                                    # Create .venv and install locked deps
docker compose -f docker/docker-compose.yml up -d          # Postgres 17 on :5432, db AI_NEWS_AGGREGATOR
uv run python app/database/create_tables.py                # Create missing tables only (non-destructive)
uv run python app/database/create_tables.py --reset        # DROP all tables + data, then recreate
uv run python check_db.py                                  # Connectivity / schema / dedup write health check
uv run python main.py [hours] [top_n]                      # Full pipeline from CLI (hours default 168; field fixed to "AI/ML Engineer")
uv run streamlit run app_interface.py                      # UI on http://localhost:8501
uv run python -m app.runner                                # Only the NewsAPI ingestion step
```

There is no test suite, linter or formatter. `test_*.py` and `verify_*.py` in the repo root are gitignored scratch scripts that hit live APIs, not unit tests.

If a shell has an old `VIRTUAL_ENV` activated (for example from before the project moved into `Portfolio/`), `uv` ignores it and uses the project `.venv`. Plain `python` would use the stale env, so prefer `uv run`.

## Environment

`.env` sits at the repo root and is loaded with `python-dotenv` in several modules. `.env.example` is the template and lists every variable. The README has the same list as a table; keep the two in step.

- **Required by `main.py`** (it exits early if any is missing): `GEMINI_API_KEY`, `NEWS_API_KEY`, `RAPIDAPI_KEY`, `EMAIL_USER`, `EMAIL_PASSWORD` (a Gmail app password). `job_search.py` also falls back to `RAPID_API_KEY`, but `main.py`'s check only accepts `RAPIDAPI_KEY`.
- **Database:** `app/database/connection.py::get_database_url()` uses `DATABASE_URL` if set (it rewrites a legacy `postgres://` scheme to `postgresql://`). Otherwise it builds the URL from `POSTGRES_USER/PASSWORD/HOST/PORT/DB`, whose defaults match `docker/docker-compose.yml`. Postgres database names are case-sensitive: the DB is `AI_NEWS_AGGREGATOR`, not `ai_news_aggregator`.

## Architecture

The live pipeline is `app/daily_runner.py::run_daily_pipeline(hours=168, top_n, field)`. Both `main.py` and `app_interface.py` call it. The Streamlit UI passes the user's email and password by setting `os.environ["EMAIL_USER"/"EMAIL_PASSWORD"]` before it calls the pipeline. Stages:

1. **Ingest news**: `app/runner.py::run_scrapers(hours)` queries NewsAPI with a lookback of `hours`. The default is `DEFAULT_LOOKBACK_HOURS = 168` in `app/runner.py`, the single source of that default; `daily_runner.py` and `main.py` import it. Results are bulk-inserted into `tech_news`.
2. **Vectorize**: `app/services/rag_service.py::RAGMatrix` keeps a persistent ChromaDB at `app/chroma_db/` (gitignored and untracked, cleared on every run via `clear_old_vectors()`). Embeddings come from the custom `GeminiEmbeddingBridge` (`gemini-embedding-2`).
3. **Jobs and dedup**: `app/services/job_search.py::fetch_fresh_jobs` fetches listings. `Repository.is_job_duplicate(url)` filters out jobs already stored, and new ones are inserted into `job_openings`.
4. **Retrieve**: `retrieve_relevant_context(field, limit=5)` returns the top semantic matches. It is only called if news was ingested.
5. **Generate**: `app/agent/digest_agent.py::DigestAgent` (`gemini-3.5-flash`, temperature 0.2, `max_output_tokens=2048`) writes the dashboard. The prompt requires a fixed markdown structure (title + ITEM 1/2/3). When digests exist in `generated_digest_logs`, an extra clause asking for variety is appended to the news context.
6. **Record upskill**: `parse_upskill_item()` in `daily_runner.py` reads the ITEM 1 section and extracts `Target Skill/Tool`, `Actionable Steps` and the quoted `Suggested Resource` phrase into `tutorial_resources`. If no skill line is found (for example Gemini's error notice), nothing is written. `create_tutorial_resource` skips skills already stored (keyed on an md5 of the lowercased name).
7. **Email and log**: `app/services/process_email.py::send_digest_email` renders HTML via `EmailAgent` / `CareerDashboardResponse.to_html()` (newspaper-style template; `EmailAgent` makes its own Gemini call for the greeting) and sends via `smtp.gmail.com:587`. Only after a successful send of a *generated* digest is it written to `generated_digest_logs`.

### No fabricated content

There are no hardcoded fallback articles, jobs or RAG context. Keep it that way:
- When a feed has nothing new, the pipeline passes the marker `NO_FRESH_ITEMS = "NO FRESH ITEMS TODAY"` in place of that input. The prompt's "MISSING DATA RULE" makes Gemini write "_No fresh tech news today._" / "_No fresh job openings today._" for ITEM 2 / ITEM 3 and forbids inventing articles, companies, jobs or links.
- When **both** news and jobs are empty, Gemini is skipped. `build_no_fresh_items_notice(field)` is emailed instead, `results["digests"]["no_fresh_items"]` is `True`, and the notice is **not** logged to `generated_digest_logs` (that table feeds the variety clause). A sent notice still counts as `success`.
- Job dedup means repeated runs often find no *new* jobs, so ITEM 3's empty-state line is a normal outcome.

### Persistence

`app/database/models.py` defines 4 SQLAlchemy tables: `tech_news`, `tutorial_resources`, `job_openings`, `generated_digest_logs`. All DB access goes through `app/database/repository.py::Repository`, which creates its own session if none is passed. There are no Alembic migrations. `create_tables.py` only runs `create_all`, which never alters existing tables: a new column on an existing model needs `--reset` (wipes data) or a migration tool.

### Layout

```
app/
  agent/digest_agent.py           # DigestAgent (Gemini dashboard writer)
  database/                       # connection, models, repository, create_tables
  services/job_search.py          # JSearch
  services/rag_service.py         # ChromaDB + GeminiEmbeddingBridge
  services/process_email.py       # EmailAgent + HTML template + SMTP send
  runner.py                       # NewsAPI ingestion, DEFAULT_LOOKBACK_HOURS
  daily_runner.py                 # run_daily_pipeline, NO_FRESH_ITEMS, parse_upskill_item
docker/docker-compose.yml
app_interface.py  main.py  check_db.py  .env.example
```

The earlier scraper-based version (`app/scrapers/`, `app/config.py`, `curator_agent.py`, `process_anthropic/youtube/curator/digest.py`, `services/email.py`, `youtube_lookup.py`, `agent/email_agent.py`, `app/profiles/`, `INDEX.html`, `history.json`) has been deleted. `EmailAgent` was merged into `process_email.py` before `email_agent.py` was removed. Don't reintroduce imports of those modules.
