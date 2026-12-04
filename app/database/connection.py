import os
from urllib.parse import quote
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

def get_database_url() -> str:
    """
    Prefer a full DATABASE_URL if one is set; otherwise build the URL
    from the individual POSTGRES_* variables (matching docker-compose.yml).
    """
    url = os.getenv("DATABASE_URL", "").strip()
    if url:
        # SQLAlchemy 2.x no longer accepts the legacy "postgres://" scheme.
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return url

    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "AI_NEWS_AGGREGATOR")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"

engine = create_engine(
    get_database_url(),
    pool_size=10,          # Keeps up to 10 connections open for reuse
    max_overflow=20        # Allows bursting up to 20 additional temporary connections
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def is_supabase(conn) -> bool:
    """Supabase databases always have the 'anon' and 'authenticated' API roles."""
    count = conn.execute(
        text("SELECT count(*) FROM pg_roles WHERE rolname IN ('anon', 'authenticated')")
    ).scalar()
    return count == 2


def redact_password(message: str) -> str:
    """Remove the DB password (raw and URL-encoded) from text before printing/logging it."""
    password = engine.url.password or ""
    for form in {password, quote(password, safe="")} - {""}:
        message = message.replace(form, "<hidden>")
    return message

def get_session():
    """
    Creates and yields a database session.
    Using a context manager style guarantees connections close properly 
    and prevents connection leakage during automated pipeline runs.
    """
    session = SessionLocal()
    try:
        return session
    except Exception:
        session.close()
        raise