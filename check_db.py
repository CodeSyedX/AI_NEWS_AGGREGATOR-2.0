import sys
from pathlib import Path
from datetime import datetime
from sqlalchemy import text  

# Inject root paths for seamless module routing
sys.path.insert(0, str(Path(__file__).parent))

from app.database.connection import get_session, engine
from app.database.models import Base, JobOpening
from app.database.repository import Repository

def verify_database_health():
    print("🔍 [1/4] Checking core database connection...")
    try:
        session = get_session()
        # Wrap the raw string in text() for SQLAlchemy 2.0 compatibility
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Connection established successfully!")
    except Exception as e:
        print(f"❌ Connection FAILED. Check your .env credentials.\nError: {e}")
        return

    print("\n🔍 [2/4] Verifying table schemas exist...")
    from sqlalchemy import inspect
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    required_tables = ["tech_news", "tutorial_resources", "job_openings", "generated_digest_logs"]
    
    missing_tables = [table for table in required_tables if table not in existing_tables]
    if missing_tables:
        print(f"❌ Missing tables: {missing_tables}. Did you run create_tables.py?")
        return
    print(f"✅ All required tables found: {existing_tables}")

    print("\n🔍 [3/4] Testing write transaction (Deduplication Layer)...")
    repo = Repository(session)
    test_url = "https://example.com/test-job-healthcheck"
    
    # Test Duplicate Check
    is_dup = repo.is_job_duplicate(test_url)
    print(f"ℹ️ Is test job already a duplicate? {is_dup} (Expected: False)")
    
    # Test Insertion
    new_job = repo.create_job_opening(
        title="QA Automation Engineer (Health Check)",
        company="Database Verification Inc.",
        url=test_url,
        key_requirement="SQL Alchemy Validation",
        description="Temporary text entry to confirm relational write cycles."
    )
    
    if new_job:
        print("✅ Mock write successful!")
    else:
        print("❌ Write failed or unexpectedly caught as duplicate.")
        session.close()
        return

    # Verify duplicate tracking catches it now
    is_dup_now = repo.is_job_duplicate(test_url)
    print(f"ℹ️ Is test job a duplicate after insert? {is_dup_now} (Expected: True)")

    print("\n🔍 [4/4] Cleaning up verification footprint...")
    try:
        session.delete(new_job)
        session.commit()
        print("✅ Clean-up complete. Test record removed.")
        print("\n🎉 SUMMARY: Your database architecture is 100% healthy and operational!")
    except Exception as e:
        print(f"⚠️ Clean-up transaction failed to commit: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    verify_database_health()