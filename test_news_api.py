import os
import requests
from dotenv import load_dotenv

# 1. Load the environment parameters from your .env file
load_dotenv()
api_key = os.getenv("NEWS_API_KEY")

print("=" * 60)
print("              NEWS API KEY VALIDATION SYSTEM            ")
print("=" * 60)

if not api_key:
    print("❌ ERROR: NEWS_API_KEY could not be found in your root .env file!")
    print("Please make sure you have added: NEWS_API_KEY=your_key_here")
    exit(1)

print(f"-> Found API Key: {api_key[:4]}...{api_key[-4:] if len(api_key) > 8 else ''} (Length: {len(api_key)})")

# 2. Attempt a minimal live headline fetch request
url = "https://newsapi.org/v2/top-headlines"
params = {
    "category": "technology",
    "language": "en",
    "pageSize": 3,
    "apiKey": api_key
}

try:
    print("\n🌐 Connecting to live NewsAPI endpoints...")
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        data = response.json()
        articles = data.get("articles", [])
        print("✅ SUCCESS: Your API Key is fully working and authenticated!")
        print(f"📦 Successfully retrieved {len(articles)} sample tech articles:")
        
        for idx, art in enumerate(articles, 1):
            print(f"  [{idx}] {art.get('title')} (Source: {art.get('source', {}).get('name')})")
            
    elif response.status_code == 401:
        print("❌ FAILED: Unauthorized (Status 401). Your API key is invalid or hasn't activated yet.")
        print(f"Message from server: {response.json().get('message')}")
    else:
        print(f"❌ FAILED: Server returned status code {response.status_code}")
        print(response.json())
        
except Exception as e:
    print(f"❌ network error: Could not reach the API endpoint. Error: {e}")

print("=" * 60)