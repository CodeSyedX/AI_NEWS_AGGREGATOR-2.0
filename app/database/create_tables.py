import argparse
import sys
from pathlib import Path

# Force target root resolution
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from sqlalchemy import text

from app.database.models import Base
from app.database.connection import engine, is_supabase


def enable_rls_if_supabase() -> None:
    """
    On Supabase, tables in the public schema are exposed through its Data API, and
    without row-level security anyone with the publishable key can read/write them.
    Enabling RLS with no policies blocks that API access; the pipeline connects as
    'postgres', which bypasses RLS, so it is unaffected. No-op on plain PostgreSQL.
    """
    with engine.begin() as conn:
        if not is_supabase(conn):
            return
        preparer = engine.dialect.identifier_preparer
        for table in Base.metadata.sorted_tables:
            conn.execute(text(f"ALTER TABLE {preparer.format_table(table)} ENABLE ROW LEVEL SECURITY"))
            print(f"🔒 Row-level security enabled on {table.name}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create any missing tables. Existing tables and data are left untouched."
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="DESTRUCTIVE: drop every table (and all stored data) before recreating the schema.",
    )
    args = parser.parse_args()

    if args.reset:
        print("⚠️  --reset given: dropping all tables and their data...")
        Base.metadata.drop_all(engine)

    print("🚀 Creating any missing tables...")
    Base.metadata.create_all(engine)

    # Runs after every create/reset so freshly (re)created tables are never left open.
    enable_rls_if_supabase()

    print("✅ Schema is up to date.")

    if args.reset:
        with engine.connect() as conn:
            on_supabase = is_supabase(conn)
        if on_supabase:
            # The reset dropped the user_id foreign keys/indexes that migration 002 added.
            print("ℹ️  Re-add the user_id foreign keys and indexes with:\n"
                  "    uv run python app/database/migrate.py --reapply 002")


if __name__ == "__main__":
    main()
