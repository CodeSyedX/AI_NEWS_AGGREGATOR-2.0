import os
import requests
import logging
from datetime import datetime, timedelta, timezone
from .database.repository import Repository

logger = logging.getLogger(__name__)

# Default NewsAPI lookback window (7 days). Callers may pass any other value.
DEFAULT_LOOKBACK_HOURS = 168

def run_scrapers(hours: int = DEFAULT_LOOKBACK_HOURS, user_id=None) -> dict:
    """
    Fetches uniform breaking technology headlines from a global news API service
    and synchronizes them into the local PostgreSQL and RAG matrix.
    user_id (optional) is stored as the owner of the inserted tech_news rows.
    """
    repo = Repository()
    api_key = os.getenv("NEWS_API_KEY")
    
    if not api_key:
        logger.warning("⚠️ NEWS_API_KEY not found in environment variables. Falling back to safety arrays.")
        return {"tech_news": []}
        
    # Define keywords matching your career focus areas
    query = "Generative AI OR LLM OR OpenAI OR Anthropic OR DeepLearning"
    
    # Calculate looking back window date anchor string format required by the API
    from_date = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime('%Y-%m-%dT%H:%M:%S')
    
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "from": from_date,
        "sortBy": "relevancy",
        "language": "en",
        "pageSize": 15,  # Fetch a tight, high-quality list
        "apiKey": api_key
    }
    
    all_scraped_items = []
    try:
        logger.info(f"🌐 Fetching live technical articles from NewsAPI since {from_date}...")
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            articles = data.get("articles", [])
            
            for a in articles:
                # Basic string filtering to ignore removed/purged source items
                if a.get("title") == "[Removed]" or not a.get("url"):
                    continue
                    
                # Cleanly handle timestamp formats coming back from the JSON response
                pub_date_str = a.get("publishedAt", "")[:19]
                try:
                    published_at = datetime.strptime(pub_date_str, '%Y-%m-%dT%H:%M:%S')
                except ValueError:
                    published_at = datetime.now()
                    
                all_scraped_items.append({
                    "title": a.get("title"),
                    "url": a.get("url"),
                    "description": a.get("description" or "") or a.get("content" or ""),
                    "source_platform": a.get("source", {}).get("name", "Tech News API"),
                    "published_at": published_at
                })
        else:
            logger.error(f"❌ NewsAPI request failed with status code: {response.status_code}")
            
    except Exception as e:
        logger.error(f"⚠️ News API pipeline ingestion faulted: {e}")

    # Bulk synchronize results directly into the PostgreSQL tech_news relational storage table
    if all_scraped_items:
        logger.info(f"⚙️ Logging {len(all_scraped_items)} fresh items into PostgreSQL TechNews index...")
        repo.bulk_create_tech_news(all_scraped_items, user_id=user_id)
        
    return {"tech_news": all_scraped_items}

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    results = run_scrapers()
    print(f"Total structured articles scraped via API: {len(results['tech_news'])}")