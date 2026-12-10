import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = Path(
    os.getenv("WIREMIT_DB_PATH", str(BASE_DIR / "app.db"))
)

SQL_DIR = BASE_DIR / "files"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection

def initialise_database():
    connection = get_connection()

    try:
        existing_table = connection.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name = 'customers'
            """
        ).fetchone()

        if existing_table:
            print("Database already initialised.")
            return

        for filename in ["schema.sql", "seed.sql"]:
            sql = (SQL_DIR / filename).read_text(encoding="utf-8")
            connection.executescript(sql)

        connection.commit()

    finally:
        connection.close()

if __name__ == "__main__":
    initialise_database()
    print("Database initialisation complete!")
