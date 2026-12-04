"""
Apply the SQL migrations in app/database/migrations/ to the database in DATABASE_URL.

Migrations run in filename order (001_, 002_, ...). Each one runs in its own transaction
together with its row in public.schema_migrations, so a failed migration leaves no trace.
They depend on Supabase's auth schema, so this refuses to run against plain PostgreSQL.

Usage:
    uv run python app/database/migrate.py                    # apply all pending migrations
    uv run python app/database/migrate.py --status           # list applied / pending
    uv run python app/database/migrate.py --mark-applied F   # record F as applied without running it
    uv run python app/database/migrate.py --reapply F        # run an (idempotent) migration again
"""
import argparse
import sys
from pathlib import Path

# Force target root resolution
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from sqlalchemy import text

from app.database.connection import engine, is_supabase, redact_password

MIGRATIONS_DIR = Path(__file__).parent / "migrations"

TRACKING_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS public.schema_migrations (
    filename   TEXT PRIMARY KEY,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
-- Internal bookkeeping only: no policies, so the Data API can't read or write it.
ALTER TABLE public.schema_migrations ENABLE ROW LEVEL SECURITY;
"""


def migration_files() -> list[Path]:
    return sorted(MIGRATIONS_DIR.glob("*.sql"))


def resolve(name: str) -> Path:
    """Accept '002', '002_add_user_id_columns' or the full filename."""
    matches = [f for f in migration_files() if f.name == name or f.stem == name or f.name.startswith(f"{name}_")]
    if len(matches) != 1:
        sys.exit(f"❌ '{name}' matches {len(matches)} migration files; be more specific.")
    return matches[0]


def applied_set(conn) -> set[str]:
    return set(conn.execute(text("SELECT filename FROM public.schema_migrations")).scalars())


def run_file(path: Path, record: bool) -> None:
    """Execute one migration file and (optionally) record it, all in a single transaction."""
    raw = engine.raw_connection()  # psycopg2 connection; executes multi-statement SQL as-is
    try:
        with raw.cursor() as cur:
            cur.execute(path.read_text(encoding="utf-8"))
            if record:
                cur.execute(
                    "INSERT INTO public.schema_migrations (filename) VALUES (%s) "
                    "ON CONFLICT (filename) DO UPDATE SET applied_at = NOW()",
                    (path.name,),
                )
        raw.commit()
    except Exception:
        raw.rollback()
        raise
    finally:
        raw.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply SQL migrations from app/database/migrations/.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--status", action="store_true", help="List applied and pending migrations.")
    group.add_argument("--mark-applied", nargs="+", metavar="FILE",
                       help="Record migrations as applied without running them (for ones applied by hand).")
    group.add_argument("--reapply", metavar="FILE",
                       help="Run an already-applied migration again. Only for idempotent migrations.")
    args = parser.parse_args()

    with engine.begin() as conn:
        if not is_supabase(conn):
            sys.exit("❌ Not a Supabase database: these migrations need Supabase's auth schema. "
                     "Check DATABASE_URL.")
        conn.execute(text(TRACKING_TABLE_SQL))
        applied = applied_set(conn)

    if args.status:
        for f in migration_files():
            print(f"{'✅ applied ' if f.name in applied else '⏳ pending '} {f.name}")
        return

    if args.mark_applied:
        with engine.begin() as conn:
            for name in args.mark_applied:
                path = resolve(name)
                conn.execute(
                    text("INSERT INTO public.schema_migrations (filename) VALUES (:f) ON CONFLICT DO NOTHING"),
                    {"f": path.name},
                )
                print(f"📝 Marked as applied (not run): {path.name}")
        return

    if args.reapply:
        targets = [resolve(args.reapply)]
    else:
        targets = [f for f in migration_files() if f.name not in applied]
        if not targets:
            print("✅ No pending migrations.")
            return

    for path in targets:
        print(f"🚀 Applying {path.name} ...")
        try:
            run_file(path, record=True)
        except Exception as e:
            sys.exit(f"❌ {path.name} failed and was rolled back ({type(e).__name__}): {redact_password(str(e))}")
        print(f"✅ Applied {path.name}")


if __name__ == "__main__":
    main()
