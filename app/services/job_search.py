import os
import http.client
import urllib.parse
import json
import logging

logger = logging.getLogger(__name__)

def fetch_fresh_jobs(query: str = "AI/ML Engineer") -> list:
    """
    Fetches real-time structured roles from JSearch using the verified /search-v2 endpoint.
    Extracts the jobs array from the nested data.jobs payload structure.
    """
    clean_query = query.replace("/", " ").strip()
    
    # URL encode parameters explicitly targeting the working structure
    encoded_params = urllib.parse.urlencode({
        "query": clean_query,
        "num_pages": "1",
        "date_posted": "all",
        "country": "us",
        "language": "en"
    })
    
    conn = http.client.HTTPSConnection("jsearch.p.rapidapi.com")
    
    api_key = os.getenv("RAPIDAPI_KEY") or os.getenv("RAPID_API_KEY")
    if not api_key:
        logger.error("RapidAPI Key missing.")
        return []
        
    headers = {
        'x-rapidapi-key': api_key.strip(),
        'x-rapidapi-host': "jsearch.p.rapidapi.com",
        'Content-Type': "application/json"
    }
    
    try:
        # 🟢 Verified working route
        url_route = f"/search-v2?{encoded_params}"
        
        conn.request("GET", url_route, headers=headers)
        res = conn.getresponse()
        
        if res.status != 200:
            logger.error(f"JSearch API returned status: {res.status}")
            return []
            
        raw_data = res.read().decode("utf-8")
        data = json.loads(raw_data)
        
        # 🟢 FIX: Access data -> jobs based on the actual dictionary response structure
        data_block = data.get("data", {})
        
        # Handle cases where data is a list instead of a dict, or grab jobs directly
        if isinstance(data_block, list):
            raw_jobs = data_block
        else:
            raw_jobs = data_block.get("jobs", [])
        
        structured_jobs = []
        for job in raw_jobs:
            # Check if the job entry is mistakenly formatted as a raw string
            if isinstance(job, str):
                try:
                    job = json.loads(job)
                except Exception:
                    continue
            
            # Defensive bypass to avoid 'str' object has no attribute 'get' errors
            if not isinstance(job, dict):
                continue
                
            structured_jobs.append({
                "title": job.get("job_title", "N/A"),
                "company": job.get("employer_name", "N/A"),
                "url": job.get("job_apply_link", "#"),
                "description": job.get("job_description", "No description provided.")
            })
            
        return structured_jobs
        
    except Exception as err:
        logger.error(f"Extraction error: {err}")
        return []
    finally:
        conn.close()