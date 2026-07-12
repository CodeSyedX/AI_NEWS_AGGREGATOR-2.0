import os
import sys
from dotenv import load_dotenv

# 1. Force load the environment variables from the root .env immediately
load_dotenv()

# --- 🔍 DYNAMIC ACCURACY CHECK ---
print("=" * 60)
print("          ENV VARIABLE VERIFICATION SYSTEM          ")
print("=" * 60)
all_keys = list(os.environ.keys())

print(f"Is 'GEMINI_API_KEY' found?   {'✅ YES' if 'GEMINI_API_KEY' in all_keys else '❌ NO'}")
print(f"Is 'EMAIL_USER' found?       {'✅ YES' if 'EMAIL_USER' in all_keys else '❌ NO'}")
print(f"Is 'EMAIL_PASSWORD' found?   {'✅ YES' if 'EMAIL_PASSWORD' in all_keys else '❌ NO'}")

raw_user = os.getenv("EMAIL_USER", "")
raw_pass = os.getenv("EMAIL_PASSWORD", "")

if raw_user:
    print(f"-> Loaded EMAIL_USER value:  '{raw_user.strip()}' (Length: {len(raw_user)})")
else:
    print("-> Loaded EMAIL_USER value:  **EMPTY OR MISSING**")

if raw_pass:
    print(f"-> Loaded EMAIL_PASSWORD value: '{raw_pass.strip()}' (Length: {len(raw_pass)} chars)")
else:
    print("-> Loaded EMAIL_PASSWORD value: **EMPTY OR MISSING**")
print("=" * 60)
# ---------------------------------

# 2. Verify the key is present before attempting imports that use it
if not os.getenv("GEMINI_API_KEY"):
    print("❌ ERROR: GEMINI_API_KEY could not be found in your root .env file!")
    print("Please check that your .env file is in the root directory and configured correctly.")
    sys.exit(1)

# 3. Safe to import the pipeline logic now
from app.daily_runner import run_daily_pipeline

def main(hours: int = 24, top_n: int = 10, field: str = "AI/ML Engineer"):
    return run_daily_pipeline(hours=hours, top_n=top_n, field=field)

if __name__ == "__main__":
    hours = 24
    top_n = 10
    target_field = "AI/ML Engineer"  # Target field customization
    
    # Parse command line arguments if provided
    if len(sys.argv) > 1:
        hours = int(sys.argv[1])
    if len(sys.argv) > 2:
        top_n = int(sys.argv[2])
    
    print(f"🚀 Initializing Career Pipeline for {target_field} (Lookback: {hours} hours, Top N: {top_n})...")
    result = main(hours=hours, top_n=top_n, field=target_field)
    
    # Safely handle exit status checks
    if result and isinstance(result, dict) and result.get("success"):
        sys.exit(0)
    else:
        print("❌ Pipeline run completed with errors.")
        sys.exit(1)