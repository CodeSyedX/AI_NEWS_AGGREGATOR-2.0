import sys
from pathlib import Path

# Force target root resolution
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.models import Base
from app.database.connection import engine

if __name__ == "__main__":
    print("🔄 Dropping old legacy tables...")
    Base.metadata.drop_all(engine)
    
    print("🚀 Initializing updated production schema structures...")
    Base.metadata.create_all(engine)
    
    print("✅ Tables created successfully!")
