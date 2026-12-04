import argparse
import sys
from pathlib import Path

# Force target root resolution
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.models import Base
from app.database.connection import engine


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

    print("✅ Schema is up to date.")


if __name__ == "__main__":
    main()
