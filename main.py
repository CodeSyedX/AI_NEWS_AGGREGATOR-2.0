import os
import sys
from dotenv import load_dotenv

# 1. Force load the environment variables from the root .env immediately
load_dotenv()

# --- 🔍 ENV VARIABLE VERIFICATION SYSTEM ---
# Reports presence only. Never print secret values or lengths — that leaks
# into terminal scrollback, CI logs, and screen recordings.
REQUIRED_VARS = [
    "GEMINI_API_KEY",
    "NEWS_API_KEY",
    "RAPIDAPI_KEY",
    "RESEND_API_KEY",
    "DIGEST_TO_EMAIL",
]

print("=" * 60)
print("          ENV VARIABLE VERIFICATION SYSTEM          ")
print("=" * 60)

missing_vars = []
for name in REQUIRED_VARS:
    is_set = bool(os.getenv(name, "").strip())
    print(f"Is '{name}' found?   {'✅ YES' if is_set else '❌ NO'}")
    if not is_set:
        missing_vars.append(name)

print("=" * 60)
# ---------------------------------

# 2. Verify all required keys are present before attempting imports that use them
if missing_vars:
    print(f"❌ ERROR: Missing required variable(s): {', '.join(missing_vars)}")
    print("Please check that your .env file is in the root directory and configured correctly.")
    print("See .env.example for the full list of required variables.")
    sys.exit(1)

# 3. Safe to import the pipeline logic now
from app.daily_runner import run_daily_pipeline
from app.runner import DEFAULT_LOOKBACK_HOURS

def main(hours: int = DEFAULT_LOOKBACK_HOURS, top_n: int = 10, field: str = "AI/ML Engineer"):
    return run_daily_pipeline(hours=hours, top_n=top_n, field=field)

if __name__ == "__main__":
    hours = DEFAULT_LOOKBACK_HOURS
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