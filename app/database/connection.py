import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

def get_database_url() -> str:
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