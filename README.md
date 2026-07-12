# 🪐 Prepwise Intel Engine: Autonomous Hybrid-RAG Multi-Agent Pipeline

![Python](https://img.shields.io/badge/Python-3.11-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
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
- [🏗️ Enterprise Tech Stack Components](#️-enterprise-tech-stack-components)
- [📂 Monolithic Directory Architecture](#-monolithic-directory-architecture)
- [⚙️ Deterministic Installation Blueprint](#️-deterministic-installation-blueprint)
- [🗄️ Relational Database Instantiation](#️-relational-database-instantiation)
- [🔐 Secure Environmental Profiles](#-secure-environmental-profiles)
- [▶️ Operational Pipeline Execution](#-operational-pipeline-execution)
- [📈 Roadmap Scaling & Future Parity](#-roadmap-scaling--future-parity)
- [📄 Governance & Licensing](#-governance--licensing)

---

# 🚀 Architecture Core Features

* **Autonomous Semantic Aggregation:** Automated background hooks capturing continuous real-time machine learning updates and structural job vectors.
* **Transactional Hygiene Matrix:** Active PostgreSQL hash-deduplication filters protecting downstream storage layers from indexing repetitive web elements.
* **Decoupled Vector Embeddings:** Integrated `GeminiEmbeddingBridge` routing textual payloads cleanly to `gemini-embedding-2` to construct local ChromaDB collections.
* **Dynamic Content RAG Matrix:** Semantic vector proximity searches executing spatial coordinate matching to mathematically filter relevant pipeline data.
* **Deterministic Agent Generation:** A highly constrained `DigestAgent` utilizing zero-thinking token configuration parameters to guarantee stable, un-clipped markdown dispatches.
* **Telemetry Monitoring Interface:** A decoupled frontend UI mapped via Streamlit providing real-time vertical progress nodes of the core execution cycle.
* **Secure Downstream Distribution:** Asynchronous SMTP integration packaging AI markdown structures straight into native email client responsive views.

---

## 📸 System Telemetry Showcase

### 1. Live System Pipeline Blueprint UI
The interactive Streamlit interface provides an end-to-end telemetry map of the data parsing pipeline, eliminating standard command-line opacity.
![Live System Pipeline Blueprint](assets/dashboard_ui.png)

### 2. Synthesized Email Output
The production dashboard delivered via secured SMTP server infrastructure, containing dynamically extracted upskill roadmaps, breakthrough tech metrics, and contextual job openings.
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
* **Agentic Synthesis Core (Gemini-3.5-Flash):** Deployed a custom `DigestAgent` configured with an explicit output boundary (`max_output_tokens=1048`) and a zeroed reasoning budget (`"thinking_budget": 0`) to enforce rapid, stable, plain markdown returns easily read by standard SMTP delivery logic.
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
 │ • SMTP App Password   │        │ • Raw Web Parsers      │            │  & Sent Digests      │
 └───────────┬───────────┘        └───────────┬────────────┘            └──────────┬───────────┘
             │                                │                                    │
             │ (Pass Profile)                 │ (Fetch 168h Lookback)              │
             ▼                                ▼                                    │
 ┌───────────────────────┐        ┌────────────────────────┐                       │
 │  app_interface.py     │───────►│  app/runner.py          │                       │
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
        │ Use Scraped  │ │ Inject Safety │     │ Save to DB  │ │ Skip Duplicate│
        │ News Entries │ │ Mock Dict     │     │ Postgres    │ │ Entry Pass    │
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
           │ Fallback Capacity Check   │                         │
           │ (Ensures Content Length)  │                         │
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
 │  Output Rules Constraint:  [ max_output_tokens=1048 ]                  │                 │
 │  Performance Tuning parameters:                                        │                 │
 │  • thinking_config = {"thinking_budget": 0} -> Drops thought_signature │                 │
 │  • temperature = 0.7                         -> Assures Exactness      │                 │
 └──────────────────┬─────────────────────────────────────────────────────┘                 │
                    │                                                                       │
                    ▼ [Structured Plain Text Markdown Output]                               │
 ┌────────────────────────────────────────────────────────────────────────┐                 │
 │ Relational DB Cache Extraction                                         │                 │
 │ repo.create_tutorial_resource() -> Inserts items into Tutorial Table   │                 │
 └──────────────────┬─────────────────────────────────────────────────────┘                 │
                    │                                                                       │
                    ▼                                                                       │
 ┌────────────────────────────────────────────────────────────────────────┐                 │
 │  app/services/process_email.py                                         │                 │
 │  Assembles Layout Template Structure & Encrypts SMTP Socket Connection │                 │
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
## 📂 Project Structure

```text
AI_NEWS_AGGREGATOR/
│
├── agents/              # Modular LLM prompt engineering and AI agent logic
├── database/            # PostgreSQL models, database configuration, and repositories
├── embeddings/          # Custom Gemini Embedding Bridge implementation
├── scraper/             # Web scraping modules for news and job data ingestion
├── services/            # Business logic (RAG pipeline, email delivery, utilities)
├── assets/              # Screenshots, diagrams, and README images
├── app_interface.py     # Streamlit dashboard and user interface
├── main.py              # Main backend pipeline execution script
├── requirements.txt     # Python project dependencies
├── .env.example         # Example environment variables configuration
└── README.md            # Project documentation
```

---
---

# ⚙ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/AI_NEWS_AGGREGATOR.git
cd AI_NEWS_AGGREGATOR
```

> **Note:** Replace `<your-username>` with your actual GitHub username.

## 2. Create a Virtual Environment

```bash
python -m venv .venv
```

## 3. Activate the Virtual Environment

### Windows (Command Prompt)

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

## 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🗄️ Database Setup

Create a PostgreSQL database for the application.

```sql
CREATE DATABASE ai_news_aggregator;
```

---

# 🔐 Environment Variables

Create a `.env` file in the project's root directory and add the following configuration:

```ini
# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key

# PostgreSQL Database
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/ai_news_aggregator

# Email Configuration
EMAIL_USER=your_email@gmail.com
EMAIL_PASSWORD=your_16_character_google_app_password
```

> **⚠️ Security Note**
>
> Never use your regular Gmail password. Generate a **16-character App Password** from your Google Account after enabling **2-Step Verification**.

---

# ▶️ Running the Project

## Run the Backend Pipeline

```bash
python main.py
```

## Launch the Streamlit Dashboard

```bash
streamlit run app_interface.py
```

Once the server starts, open your browser and navigate to:

```text
http://localhost:8501
```

---

# 🚀 Future Improvements

- LangGraph orchestration
- Docker support
- Kubernetes deployment
- Cloud PostgreSQL
- Pinecone support
- OAuth authentication
- Scheduled daily digests
- CI/CD

---

# 📄 License

This repository is intended for educational and portfolio purposes.
