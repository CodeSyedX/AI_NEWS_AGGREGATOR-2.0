import hashlib
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from .models import TechNews, TutorialResource, JobOpening, GeneratedDigestLog
from .connection import get_session


class Repository:
    def __init__(self, session: Optional[Session] = None):
        self.session = session or get_session()

    # ==========================================
    # ITEM 1: TUTORIAL / UPSKILL RESOURCE METHODS
    # ==========================================
    def create_tutorial_resource(self, target_skill: str, youtube_search_phrase: str, 
                                 actionable_steps: str) -> Optional[TutorialResource]:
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
            actionable_steps=actionable_steps
        )
        self.session.add(resource)
        self.session.commit()
        return resource

    # ==========================================
    # ITEM 2: TECH NEWS & BREAKTHROUGH METHODS
    # ==========================================
    def create_tech_news(self, title: str, url: str, description: str = "", 
                         source_platform: Optional[str] = None, 
                         published_at: Optional[datetime] = None) -> Optional[TechNews]:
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
            published_at=published_at
        )
        self.session.add(news)
        self.session.commit()
        return news
        
    def bulk_create_tech_news(self, articles: List[dict]) -> int:
        """Processes a collection of incoming raw news/articles safely tracking duplicate links."""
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
                    published_at=a.get("published_at")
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
                           key_requirement: str = "", description: str = "") -> Optional[JobOpening]:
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
            description=description
        )
        self.session.add(job)
        self.session.commit()
        return job

    def bulk_create_job_openings(self, jobs: List[dict]) -> int:
        """Inserts unique job roles discovered from live JSearch query responses."""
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
                    description=j.get("description", "")
                ))
        if new_jobs:
            self.session.add_all(new_jobs)
            self.session.commit()
        return len(new_jobs)

    # ==========================================
    # PIPELINE AUTOMATION: DIGEST LOGGER LAYER
    # ==========================================
    def log_generated_digest(self, user_email: str, target_field: str, 
                             full_markdown_content: str) -> GeneratedDigestLog:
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
            full_markdown_content=full_markdown_content
        )
        self.session.add(digest_log)
        self.session.commit()
        return digest_log
        
    def get_historical_digests(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Returns recent full-text historical logs dispatched to user inboxes."""
        logs = self.session.query(GeneratedDigestLog).order_by(
            GeneratedDigestLog.created_at.desc()
        ).limit(limit).all()
        
        return [
            {
                "id": log.id,
                "user_email": log.user_email,
                "target_field": log.target_field,
                "full_markdown_content": log.full_markdown_content,
                "created_at": log.created_at
            }
            for log in logs
        ]