from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base

Base = declarative_base()


def user_id_column() -> Column:
    """
    Owning user (Supabase auth.users.id). Nullable until the frontend passes a real user ID.
    The foreign key to auth.users and the index live in migrations/002_add_user_id_columns.sql,
    because the auth schema only exists on Supabase (create_all must still work on plain Postgres).
    """
    return Column(UUID(as_uuid=True), nullable=True)

class TechNews(Base):
    """
    Stores raw or parsed incoming technology innovations and breaking news 
    harvested from various web/API sources (corresponds to ITEM 2).
    """
    __tablename__ = "tech_news"
    
    id = Column(String, primary_key=True)  # Can be a unique hash of the URL or GUID
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    description = Column(Text)
    source_platform = Column(String, nullable=True)  # e.g., 'Anthropic', 'OpenAI', 'TechCrunch'
    published_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = user_id_column()


class TutorialResource(Base):
    """
    Tracks educational resources, upskill focus tools, and YouTube tutorial query tracks 
    suggested to the candidate (corresponds to ITEM 1).
    """
    __tablename__ = "tutorial_resources"
    
    id = Column(String, primary_key=True)
    target_skill = Column(String, nullable=False)  # e.g., 'Model Context Protocol'
    youtube_search_phrase = Column(String, nullable=False)  # The exact search instruction string
    actionable_steps = Column(Text, nullable=False)  # Serialized text or details of steps
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = user_id_column()


class JobOpening(Base):
    """
    Stores fresh live targeted job applications pulled from the JSearch engine 
    featuring low applicant thresholds (corresponds to ITEM 3).
    """
    __tablename__ = "job_openings"
    
    job_id = Column(String, primary_key=True)  
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    url = Column(String, nullable=False)
    key_requirement = Column(String, nullable=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = user_id_column()


class GeneratedDigestLog(Base):
    """
    Maintains a record of every complete 3-item dashboard generated and dispatched 
    to the user's inbox for historical validation and pipeline analytics.
    """
    __tablename__ = "generated_digest_logs"
    
    id = Column(String, primary_key=True)  # Unique ID or date stamp string
    user_email = Column(String, nullable=False)
    target_field = Column(String, default="AI/ML Engineer")
    full_markdown_content = Column(Text, nullable=False)  # Stores the complete generated email body
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = user_id_column()
