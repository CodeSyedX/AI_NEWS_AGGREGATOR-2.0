"""
Store INTERNAL_SECRET from .env in Supabase Vault as `internal_secret`, where the pg_cron job
from migration 006 reads it. Run again after changing INTERNAL_SECRET. Never prints the value.

    uv run python app/database/set_cron_secret.py
"""
import os
import sys

from dotenv import load_dotenv
from sqlalchemy import text

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app.database.connection import engine, is_supabase  # noqa: E402

SECRET_NAME = "internal_secret"


def main() -> int:
    load_dotenv()
    secret = os.getenv("INTERNAL_SECRET", "").strip()
    if len(secret) < 32:
        print("❌ INTERNAL_SECRET in .env is missing or shorter than 32 characters.")
        return 1
    with engine.begin() as conn:
        if not is_supabase(conn):
            print("❌ Not a Supabase database; Vault is only available there.")
            return 1
        existing = conn.execute(
            text("SELECT id FROM vault.secrets WHERE name = :n"), {"n": SECRET_NAME}
        ).scalar()
        if existing:
            conn.execute(text("SELECT vault.update_secret(:id, :s)"), {"id": existing, "s": secret})
            print(f"✅ Updated Vault secret '{SECRET_NAME}'.")
        else:
            conn.execute(
                text("SELECT vault.create_secret(:s, :n, 'Shared key for scheduled digest triggers')"),
                {"s": secret, "n": SECRET_NAME},
            )
            print(f"✅ Created Vault secret '{SECRET_NAME}'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
