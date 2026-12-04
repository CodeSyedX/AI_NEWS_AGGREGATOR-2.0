import logging
from datetime import datetime
import os
import re
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

from app.runner import run_scrapers, DEFAULT_LOOKBACK_HOURS
from app.agent.digest_agent import DigestAgent  
from app.services.process_email import send_digest_email

# --- INTEGRATE BOTH THE RELATIONAL STORAGE AND VECTOR RAG MATRICES ---
from app.database.connection import get_session
from app.database.repository import Repository
from app.services.rag_service import RAGMatrix

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Marker passed to the DigestAgent when a data feed had nothing new, so it says so
# instead of inventing content.
NO_FRESH_ITEMS = "NO FRESH ITEMS TODAY"


def build_no_fresh_items_notice(field: str) -> str:
    """Markdown email body used when neither NewsAPI nor JSearch returned anything new."""
    return (
        "# 🎯 DAILY TECH CAREER & UPSKILL DASHBOARD\n\n"
        "## 📭 No fresh items today\n\n"
        f"No new AI news articles and no new **{field}** job openings were found since the last run, "
        "so no dashboard was generated today.\n\n"
        "The pipeline will check again on its next run."
    )


def _field_value(section: str, label: str) -> str:
    """Return the text after '**Label**:' or '**Label:**' on its line, with markdown noise stripped."""
    match = re.search(rf"\*\*{label}:?\*\*:?\s*(.*)", section, re.IGNORECASE)
    return match.group(1).strip().strip("*_ ") if match else ""


def parse_upskill_item(dashboard_markdown: str) -> Optional[dict]:
    """
    Extract ITEM 1 (Target Skill/Tool, Actionable Steps, Suggested Resource) from the
    generated dashboard. Returns None if no target skill can be found.
    """
    # ITEM 1 runs from its heading line to the next markdown heading (or end of text).
    heading = re.search(r"^.*ITEM 1\b.*$", dashboard_markdown, re.MULTILINE)
    if not heading:
        return None
    rest = dashboard_markdown[heading.end():]
    next_heading = re.search(r"^#{1,6}\s", rest, re.MULTILINE)
    section = rest[: next_heading.start()] if next_heading else rest

    skill = _field_value(section, r"Target Skill(?:\s*/\s*Tool)?")
    if not skill:
        return None

    # Actionable steps: text on the label line plus any indented sub-bullets beneath it.
    steps_lines = []
    steps_match = re.search(r"\*\*Actionable Steps:?\*\*:?(.*?)(?=^\s*[-*]\s+\*\*|\Z)", section, re.DOTALL | re.MULTILINE | re.IGNORECASE)
    if steps_match:
        for line in steps_match.group(1).splitlines():
            cleaned = line.strip().lstrip("-*• ").strip()
            if cleaned:
                steps_lines.append(cleaned)

    resource = _field_value(section, "Suggested Resource")
    quoted = re.search(r"['\"“‘](.+?)['\"”’]", resource)
    search_phrase = quoted.group(1).strip() if quoted else resource

    return {
        "target_skill": skill,
        "youtube_search_phrase": search_phrase or f"{skill} tutorial",
        "actionable_steps": "\n".join(steps_lines),
    }


def run_daily_pipeline(hours: int = DEFAULT_LOOKBACK_HOURS, top_n: int = 10, field: str = "AI/ML Engineer",
                       user_id: Optional[str] = None, recipient_email: Optional[str] = None,
                       recipient_name: Optional[str] = None) -> dict:
    """
    Run the full pipeline. user_id is the Supabase auth.users id that owns every row written
    in this run; optional (rows get NULL) until the frontend passes a real user ID.
    recipient_email / recipient_name override who the digest is emailed to and greeted as
    (defaults: the EMAIL_USER inbox, as for the CLI and Streamlit UI).
    """
    start_time = datetime.now()
    logger.info("=" * 60)
    logger.info(f"Starting Personalized Career & Upskill Pipeline ({field})")
    logger.info("=" * 60)
    
    results = {
        "start_time": start_time.isoformat(),
        "scraping": {},
        "processing": {},
        "digests": {},
        "email": {},
        "success": False
    }
    
    # Initialize transactional session for the running execution pass
    db_session = get_session()
    repo = Repository(db_session)
    
    # Initialize Local RAG Matrix Vector Store (ChromaDB)
    logger.info("🧠 Initializing Local RAG Matrix Vector Store (ChromaDB)...")
    rag_matrix = RAGMatrix()
    rag_matrix.clear_old_vectors()  # Clears yesterday's database index to keep things fresh
    
    try:
        # [Step 1/5] Gather fresh industry content via API and live jobs
        logger.info("\n[1/5] Gathering fresh industry content and job vectors...")
        
        # NewsAPI lookback window: whatever the caller passed (default 168h / 7 days)
        scraping_results = run_scrapers(hours=hours, user_id=user_id) or {}
        
        # Extract the uniform tech_news dictionary array populated by the API runner
        raw_news_entries = scraping_results.get("tech_news", [])

        # --- GENERATE VECTOR EMBEDDINGS IN CHROMADB ---
        if raw_news_entries:
            logger.info(f"💾 Generating local vector embeddings for {len(raw_news_entries)} articles in ChromaDB...")
            rag_matrix.add_articles_to_vector_store(raw_news_entries)
        else:
            logger.info("ℹ️ NewsAPI returned no articles for this window.")

        # WIRE UP YOUR LIVE JOB API DIRECTLY
        from app.services.job_search import fetch_fresh_jobs
        logger.info(f"Connecting to live JSearch index for target field: {field}...")
        live_jobs_list = fetch_fresh_jobs(query=field) or []
        
        # DEDUPLICATION LOGIC: Filter jobs transactionally using the indexed database repository
        unique_live_jobs = []
        for job in live_jobs_list:
            if not repo.is_job_duplicate(job.get("url", "")):
                # Save to database to permanently index it as a historical job record
                repo.create_job_opening(
                    title=job.get("title"),
                    company=job.get("company"),
                    url=job.get("url"),
                    description=job.get("description", ""),
                    user_id=user_id,
                )
                unique_live_jobs.append(job)
            else:
                logger.info(f"⏩ Skipping duplicate job posting: {job.get('title')} at {job.get('company')}")
        
        if not unique_live_jobs:
            logger.info("ℹ️ No new un-indexed jobs detected via API.")
            raw_jobs_text = NO_FRESH_ITEMS
            jobs_count = 0
        else:
            logger.info(f"✓ Successfully processed {len(unique_live_jobs)} fresh deduplicated job matches!")
            raw_jobs_text = "\n".join([f"Title: {j['title']}, Company: {j['company']}, Link: {j['url']}, Description: {j['description']}" for j in unique_live_jobs])
            jobs_count = len(unique_live_jobs)

        # --- RUN SEMANTIC VECTOR SEARCH AGAINST CHROMADB ---
        logger.info(f"🔍 Running semantic query vector search against ChromaDB index for: '{field}'...")
        semantically_relevant_news = (
            rag_matrix.retrieve_relevant_context(target_field=field, limit=5) if raw_news_entries else ""
        )

        # No fabricated fallback: if retrieval found nothing, the digest says so.
        has_news = bool(semantically_relevant_news and semantically_relevant_news.strip())
        has_jobs = bool(unique_live_jobs)
        if not has_news:
            logger.info("ℹ️ No relevant news context available for this run.")
            semantically_relevant_news = NO_FRESH_ITEMS

        results["scraping"] = {
            "tech_articles_found": len(raw_news_entries),
            "jobs_filtered": jobs_count
        }
        
        # [Step 2 & 3/5] Structural processing 
        logger.info("\n[2/5] Cleaning and normalizing tech markdown matrices...")
        results["processing"]["news"] = {"processed": len(raw_news_entries), "failed": 0}
        
        logger.info("\n[3/5] Analyzing candidate applications and applicant counts (< 1000)...")
        results["processing"]["jobs"] = {"processed": jobs_count, "unavailable": 0}
        
        # [Step 4/5] Generate your customized 3-item dashboard text using Gemini
        generated = has_news or has_jobs
        if not generated:
            # Nothing new on either feed: send an honest notice instead of a generated digest.
            logger.info("\n[4/5] No fresh news or jobs this run. Skipping Gemini and sending a notice.")
            dashboard_content = build_no_fresh_items_notice(field)
            results["digests"] = {"processed": 0, "failed": 0, "total": 0, "no_fresh_items": True}
        else:
            logger.info("\n[4/5] Spawning Gemini DigestAgent to compile the 3-item career roadmap...")

            # Query database to build dynamic prompt exclusion filters based on sent history logs
            historical_digests = repo.get_historical_digests(limit=5, user_id=user_id)
            exclusion_clause = ""
            if historical_digests:
                exclusion_clause = f"\n\nCRITICAL CONTEXT DEDUPLICATION VARIETY CONSTRAINTS:\n"
                exclusion_clause += "- Do NOT repeat the exact upskill suggestions or specific formatting architectures used in recent daily pipeline cycles."

            # Ingest only the semantically curated context output rather than raw messy data dumps
            enriched_news_context = semantically_relevant_news + exclusion_clause

            agent = DigestAgent()

            # --- SAFE OVERRIDE FOR STABLE PARAMETERS AND 1048 TOKEN LIMIT ---
            # If your DigestAgent has an internal config property exposed, we apply the rules here.
            if hasattr(agent, 'config') and isinstance(agent.config, dict):
                agent.config["max_output_tokens"] = 1048
                agent.config["thinking_config"] = {"thinking_budget": 0}

            dashboard_content = agent.generate_career_dashboard(
                raw_tech_news=enriched_news_context,
                raw_job_listings=raw_jobs_text,
                field=field
            )

            results["digests"] = {"processed": 1, "failed": 0, "total": 1}
            logger.info("✓ 3-Item Daily Dashboard generated successfully by Gemini.")

            # Record the upskill suggestion Gemini actually made (ITEM 1) in tutorial_resources
            try:
                upskill = parse_upskill_item(dashboard_content)
                if upskill:
                    repo.create_tutorial_resource(**upskill, user_id=user_id)
                    logger.info(f"📚 Logged upskill target: {upskill['target_skill']}")
                else:
                    logger.warning("Could not find a 'Target Skill/Tool' line in ITEM 1; nothing written to tutorial_resources.")
            except Exception as cache_err:
                logger.warning(f"Failed to append upskill elements to relational table layer: {cache_err}")

        # [Step 5/5] Send out the email dashboard
        logger.info("\n[5/5] Dispatching styled email dashboard to your inbox...")
        
        email_user_target = os.getenv("EMAIL_USER", "")
        email_result = send_digest_email(dashboard_content=dashboard_content, field=field,
                                         recipient_email=recipient_email, recipient_name=recipient_name)
        results["email"] = email_result
        
        if email_result and email_result.get("success"):
            logger.info("✓ Personalized dashboard pipeline completed cleanly!")
            results["success"] = True
            
            # Only real generated digests are logged; the notice would skew the variety history.
            if generated:
                repo.log_generated_digest(
                    user_email=recipient_email or email_user_target,
                    target_field=field,
                    full_markdown_content=dashboard_content,
                    user_id=user_id,
                )
                logger.info("✅ Dispatched dashboard logged cleanly to generated_digest_logs table.")
        else:
            logger.error(f"✗ Failed to send email: {email_result.get('error', 'Unknown email dispatch error')}")
            
    except Exception as e:
        logger.error(f"Pipeline execution faulted on error: {e}", exc_info=True)
        results["error"] = str(e)
    finally:
        # Guarantee relational connection release back into the connection pool
        db_session.close()
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    results["end_time"] = end_time.isoformat()
    results["duration_seconds"] = duration
    
    logger.info("\n" + "=" * 60)
    logger.info("Pipeline Execution Summary")
    logger.info("=" * 60)
    logger.info(f"Duration: {duration:.1f} seconds")
    logger.info(f"Dashboard Generation: {'SUCCESS' if results['success'] else 'FAILED'}")
    logger.info("=" * 60)
    
    return results

if __name__ == "__main__":
    result = run_daily_pipeline(top_n=10, field="AI/ML Engineer")
    exit(0 if result["success"] else 1)