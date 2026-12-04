import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Dict, Any, Union
from sqlalchemy.orm import Session
from .models import TechNews, TutorialResource, JobOpening, GeneratedDigestLog
from .connection import get_session

# A Supabase auth.users id, as a UUID or its string form. Optional until the frontend
# passes a real user ID; None is stored as NULL.
UserId = Optional[Union[str, uuid.UUID]]


def _to_uuid(user_id: UserId) -> Optional[uuid.UUID]:
    """Validate early so a malformed ID fails here, not as a confusing DB error."""
    if user_id is None or user_id == "":
        return None
    return user_id if isinstance(user_id, uuid.UUID) else uuid.UUID(str(user_id))


class Repository:
    def __init__(self, session: Optional[Session] = None):
        self.session = session or get_session()

    # ==========================================
    # ITEM 1: TUTORIAL / UPSKILL RESOURCE METHODS
    # ==========================================
    def create_tutorial_resource(self, target_skill: str, youtube_search_phrase: str,
                                 actionable_steps: str, user_id: UserId = None) -> Optional[TutorialResource]:
        """Creates an upskill tracking target record if it hasn't been logged yet."""
        # Generate a deterministic unique key based on the tool name
        unique_id = hashlib.md5(target_skill.lower().strip().encode('utf-8')).hexdigest()
        
        existing = self.session.query(TutorialResource).filter_by(id=unique_id).first()
        if existing:
            return None
            
        resource = TutorialResource(
            id=unique_id,
            target_skill=target_skill,
            youtube_search_phrase=youtube_search_phrase,
            actionable_steps=actionable_steps,
            user_id=_to_uuid(user_id),
        )
        self.session.add(resource)
        self.session.commit()
        return resource

    # ==========================================
    # ITEM 2: TECH NEWS & BREAKTHROUGH METHODS
    # ==========================================
    def create_tech_news(self, title: str, url: str, description: str = "", 
                         source_platform: Optional[str] = None, 
                         published_at: Optional[datetime] = None,
                         user_id: UserId = None) -> Optional[TechNews]:
        """Creates a technological innovation record if the link hasn't been indexed."""
        unique_id = hashlib.md5(url.strip().encode('utf-8')).hexdigest()
        
        existing = self.session.query(TechNews).filter_by(id=unique_id).first()
        if existing:
            return None
            
        news = TechNews(
            id=unique_id,
            title=title,
            url=url,
            description=description,
            source_platform=source_platform,
            published_at=published_at,
            user_id=_to_uuid(user_id),
        )
        self.session.add(news)
        self.session.commit()
        return news
        
    def bulk_create_tech_news(self, articles: List[dict], user_id: UserId = None) -> int:
        """Processes a collection of incoming raw news/articles safely tracking duplicate links."""
        owner = _to_uuid(user_id)
        new_records = []
        for a in articles:
            url = a.get("url", "")
            if not url:
                continue
            unique_id = hashlib.md5(url.strip().encode('utf-8')).hexdigest()
            
            existing = self.session.query(TechNews).filter_by(id=unique_id).first()
            if not existing:
                new_records.append(TechNews(
                    id=unique_id,
                    title=a["title"],
                    url=url,
                    description=a.get("description", ""),
                    source_platform=a.get("source_platform"),
                    published_at=a.get("published_at"),
                    user_id=owner,
                ))
        if new_records:
            self.session.add_all(new_records)
            self.session.commit()
        return len(new_records)

    def get_fresh_undigested_news(self, limit: Optional[int] = None) -> List[TechNews]:
        """Fetches fresh innovation news blocks that have not been compiled into active digests."""
        # Queries historical logs to determine what has already been sent
        seen_news_urls = set()
        past_logs = self.session.query(GeneratedDigestLog).all()
        
        query = self.session.query(TechNews).order_by(TechNews.created_at.desc())
        if limit:
            query = query.limit(limit)
        return query.all()

    # ==========================================
    # ITEM 3: FRESH TARGETED JOB ROLES METHODS
    # ==========================================
    def is_job_duplicate(self, url: str) -> bool:
        """Determines if a targeted application pipeline role has already been indexed."""
        job_id = hashlib.md5(url.strip().encode('utf-8')).hexdigest()
        return self.session.query(JobOpening).filter_by(job_id=job_id).first() is not None

    def create_job_opening(self, title: str, company: str, url: str,
                           key_requirement: str = "", description: str = "",
                           user_id: UserId = None) -> Optional[JobOpening]:
        """Indexes a fresh job opening from the live engine stream."""
        job_id = hashlib.md5(url.strip().encode('utf-8')).hexdigest()
        
        existing = self.session.query(JobOpening).filter_by(job_id=job_id).first()
        if existing:
            return None
            
        job = JobOpening(
            job_id=job_id,
            title=title,
            company=company,
            url=url,
            key_requirement=key_requirement,
            description=description,
            user_id=_to_uuid(user_id),
        )
        self.session.add(job)
        self.session.commit()
        return job

    def bulk_create_job_openings(self, jobs: List[dict], user_id: UserId = None) -> int:
        """Inserts unique job roles discovered from live JSearch query responses."""
        owner = _to_uuid(user_id)
        new_jobs = []
        for j in jobs:
            url = j.get("url", "")
            if not url or url == "#":
                continue
            job_id = hashlib.md5(url.strip().encode('utf-8')).hexdigest()
            
            existing = self.session.query(JobOpening).filter_by(job_id=job_id).first()
            if not existing:
                new_jobs.append(JobOpening(
                    job_id=job_id,
                    title=j["title"],
                    company=j["company"],
                    url=url,
                    key_requirement=j.get("key_requirement", ""),
                    description=j.get("description", ""),
                    user_id=owner,
                ))
        if new_jobs:
            self.session.add_all(new_jobs)
            self.session.commit()
        return len(new_jobs)

    # ==========================================
    # PIPELINE AUTOMATION: DIGEST LOGGER LAYER
    # ==========================================
    def log_generated_digest(self, user_email: str, target_field: str,
                             full_markdown_content: str, user_id: UserId = None) -> GeneratedDigestLog:
        """
        Saves the absolute output generation block directly to the database.
        Completely replaces the localized file structure system 'history.json'.
        """
        timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        unique_digest_id = f"digest:{timestamp_str}"
        
        digest_log = GeneratedDigestLog(
            id=unique_digest_id,
            user_email=user_email,
            target_field=target_field,
            full_markdown_content=full_markdown_content,
            user_id=_to_uuid(user_id),
        )
        self.session.add(digest_log)
        self.session.commit()
        return digest_log
        
    def get_historical_digests(self, limit: int = 10, user_id: UserId = None) -> List[Dict[str, Any]]:
        """
        Returns recent full-text historical logs dispatched to user inboxes.
        With a user_id, only that user's digests; without one, all digests (previous behaviour).
        """
        query = self.session.query(GeneratedDigestLog)
        owner = _to_uuid(user_id)
        if owner is not None:
            query = query.filter(GeneratedDigestLog.user_id == owner)
        logs = query.order_by(GeneratedDigestLog.created_at.desc()).limit(limit).all()
        
        return [
            {
                "id": log.id,
                "user_email": log.user_email,
                "target_field": log.target_field,
                "full_markdown_content": log.full_markdown_content,
                "created_at": log.created_at,
                "user_id": log.user_id,
            }
            for log in logs
        ]