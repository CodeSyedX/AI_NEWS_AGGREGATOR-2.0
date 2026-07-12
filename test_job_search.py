import os
import http.client
import json
import urllib.parse
from dotenv import load_dotenv

# Load your .env credentials
load_dotenv()

print("=" * 60)
print("📡 VERIFIED /search-v2 LIVE INLINE TEST")
print("=" * 60)

api_key = os.getenv("RAPIDAPI_KEY") or os.getenv("RAPID_API_KEY")
if not api_key:
    print("❌ ERROR: No RapidAPI key found in your .env file!")
    exit(1)

# Establish connection using the dashboard settings
conn = http.client.HTTPSConnection("jsearch.p.rapidapi.com")

headers = {
    'x-rapidapi-key': api_key.strip(),
    'x-rapidapi-host': "jsearch.p.rapidapi.com",
    'Content-Type': "application/json"
}

# Encode parameters targeting the v2 search architecture
params = urllib.parse.urlencode({
    "query": "AI ML Engineer",
    "num_pages": "1",
    "date_posted": "all"
})

try:
    # 🟢 Using the exact path working on your tier
    target_route = f"/search-v2?{params}"
    print(f"📡 Sending Request to: {target_route}")
    
    conn.request("GET", target_route, headers=headers)
    res = conn.getresponse()
    
    print(f"📡 Server HTTP Response Status: {res.status}")
    raw_payload = res.read().decode("utf-8")
    
    data = json.loads(raw_payload)
    job_records = data.get("data", [])
    
    if res.status == 200 and job_records:
        print(f"🎉 SUCCESS! Connected and retrieved {len(job_records)} live records.")
        print("-" * 60)
        for index, item in enumerate(job_records[:2], 1):
            print(f"Job #{index}:")
            print(f"  🔹 Title:   {item.get('job_title')}")
            print(f"  🔹 Company: {item.get('employer_name')}")
            print(f"  🔹 Link:    {item.get('job_apply_link')[:60]}...")
            print("-" * 60)
    else:
        print(f"⚠️ Status {res.status} returned, but no job data inside.")
        print(f"Server Raw Output: {raw_payload[:300]}")

except Exception as err:
    print(f"❌ Connection error: {err}")
finally:
    conn.close()

print("=" * 60)