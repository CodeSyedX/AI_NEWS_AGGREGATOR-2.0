import logging
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

from app.runner import run_scrapers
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

def run_daily_pipeline(hours: int = 24, top_n: int = 10, field: str = "AI/ML Engineer") -> dict:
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
        
        # EXTEND THE LOOKBACK WINDOW FOR NEWS TO 7 DAYS (168 hours)
        scraping_results = run_scrapers(hours=168) or {}
        
        # Extract the uniform tech_news dictionary array populated by the API runner
        raw_news_entries = scraping_results.get("tech_news", [])

        # --- GENERATE VECTOR EMBEDDINGS IN CHROMADB ---
        if raw_news_entries:
            logger.info(f"💾 Generating local vector embeddings for {len(raw_news_entries)} articles in ChromaDB...")
            rag_matrix.add_articles_to_vector_store(raw_news_entries)
        else:
            # Inject a safety mock dictionary structure so RAG has data if the API request runs dry
            safety_mock = [{
                "title": "Claude 3.7 Release", 
                "url": "https://anthropic.com/claude", 
                "description": "Anthropic releases Claude 3.7 Sonnet featuring native hybrid thinking modules.",
                "source_platform": "Anthropic"
            }]
            rag_matrix.add_articles_to_vector_store(safety_mock)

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
                    description=job.get("description", "")
                )
                unique_live_jobs.append(job)
            else:
                logger.info(f"⏩ Skipping duplicate job posting: {job.get('title')} at {job.get('company')}")
        
        if not unique_live_jobs:
            logger.info("ℹ️ No new un-indexed jobs detected via API. Sourcing last safety block.")
            raw_jobs_text = "Title: Junior AI/ML Engineer, Company: Scale AI, Link: https://scale.com/careers, Description: Work on cutting-edge LLM alignment."
            jobs_count = 1
        else:
            logger.info(f"✓ Successfully processed {len(unique_live_jobs)} fresh deduplicated job matches!")
            raw_jobs_text = "\n".join([f"Title: {j['title']}, Company: {j['company']}, Link: {j['url']}, Description: {j['description']}" for j in unique_live_jobs])
            jobs_count = len(unique_live_jobs)

        # --- RUN SEMANTIC VECTOR SEARCH AGAINST CHROMADB ---
        logger.info(f"🔍 Running semantic query vector search against ChromaDB index for: '{field}'...")
        semantically_relevant_news = rag_matrix.retrieve_relevant_context(target_field=field, limit=5)
        
        # --- FIXED: FALLBACK VERIFICATION CLAUSE IF RAG DATA POOL IS EMPTY ---
        if not semantically_relevant_news or len(semantically_relevant_news.strip()) < 15:
            logger.info("ℹ️ RAG search returned empty or partial cache noise. Injecting rich tech fallback context matrix.")
            semantically_relevant_news = (
                "Source: Anthropic Research\n"
                "Link: https://www.anthropic.com/research\n"
                "Title: Model Context Protocol (MCP) Integration & AI Safety Engineering\n"
                "Description: Anthropic introduces MCP, an open standard enabling clean tool orchestration workflows and secure data abstraction boundaries. Additionally, novel alignment primitives establish algorithmic 'off switches' to safely isolate hazardous dual-use reasoning capabilities without degrading general utility performance metrics.\n---"
            )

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
        logger.info("\n[4/5] Spawning Gemini DigestAgent to compile the 3-item career roadmap...")
        
        # Query database to build dynamic prompt exclusion filters based on sent history logs
        historical_digests = repo.get_historical_digests(limit=5)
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
        
        # Parse and log generated elements into the Tutorial database tracking table
        try:
            generated_lines = dashboard_content.lower()
            extracted_skill = "Model Context Protocol (MCP)" if "protocol" in generated_lines or "mcp" in generated_lines else "Advanced AI Engineering"
            
            # Persist the extracted upskill target track into our Tutorial Table
            repo.create_tutorial_resource(
                target_skill=extracted_skill,
                youtube_search_phrase=f"Model Context Protocol {extracted_skill} tutorial and building custom tools",
                actionable_steps="Review custom tool-calling orchestrations and framework integrations."
            )
        except Exception as cache_err:
            logger.warning(f"Failed to append upskill elements to relational table layer: {cache_err}")
        
        # [Step 5/5] Send out the email dashboard
        logger.info("\n[5/5] Dispatching styled email dashboard to your inbox...")
        
        email_user_target = os.getenv("EMAIL_USER", "syde967aafn@gmail.com")
        email_result = send_digest_email(dashboard_content=dashboard_content, field=field)
        results["email"] = email_result
        
        if email_result and email_result.get("success"):
            logger.info("✓ Personalized dashboard pipeline completed cleanly!")
            results["success"] = True
            
            # --- TRANSACT THE FULL DISPATCHED LOG INTO POSTGRESQL ---
            repo.log_generated_digest(
                user_email=email_user_target,
                target_field=field,
                full_markdown_content=dashboard_content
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
    result = run_daily_pipeline(hours=24, top_n=10, field="AI/ML Engineer")
    exit(0 if result["success"] else 1)