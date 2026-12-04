import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.database import ensure_database

if __name__ == "__main__":
    ensure_database()
    print("Database initialized with timetables (no pre-seeded users).")
