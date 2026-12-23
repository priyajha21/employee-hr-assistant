
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "hr_assistant.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def initialize_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        schema = SCHEMA_PATH.read_text()
        connection.executescript(schema)

    print("Database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
