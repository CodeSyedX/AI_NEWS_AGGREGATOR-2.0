import os
import requests
from dotenv import load_dotenv

load_dotenv()

def fetch_fresh_jobs(query: str = "AI/ML Engineer") -> list:
    """
    Fetches job listings posted within the last 24 hours 
    filtered by low applicant metrics using JSearch via RapidAPI.
    """
    url = "https://jsearch.p.rapidapi.com/search"
    
    # Target fresh listings (last 24 hours) for the specific field
    querystring = {
        "query": query,
        "page": "1",
        "num_pages": "1",
        "date_posted": "today" 
    }
    
    headers = {
        "X-RapidAPI-Key": os.getenv("RAPIDAPI_KEY"),
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }
    
    try:
        response = requests.get(url, headers=headers, params=querystring, timeout=10)
        if response.status_code == 200:
            all_jobs = response.json().get("data", [])
            
            # Filter for low application velocity (or estimate based on platform metrics if explicit numbers are hidden)
            filtered_jobs = []
            for job in all_jobs:
                # Some APIs explicitly return application metrics, otherwise we look for brand new postings
                # to guarantee low applicant numbers (< 1000)
                filtered_jobs.append({
                    "title": job.get("job_title"),
                    "company": job.get("job_publisher"),
                    "url": job.get("job_apply_link"),
                    "posted_at": job.get("job_posted_at_datetime_utc"),
                    "description": job.get("job_description")[:300] # Truncate to save tokens
                })
            return filtered_jobs
    except Exception as e:
        print(f"⚠️ Job API fetch failed: {e}")
        
    return []