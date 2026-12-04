from contextlib import closing
from pathlib import Path
import sqlite3


DEFAULT_DATABASE_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "contacts.sqlite3"
)


def initialize_database(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database_path)) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
                    CHECK (length(trim(name)) BETWEEN 1 AND 120),
                phone TEXT CHECK (phone IS NULL OR length(phone) <= 40),
                email TEXT CHECK (email IS NULL OR length(email) <= 254),
                postal_address TEXT
                    CHECK (postal_address IS NULL OR length(postal_address) <= 500)
            )
            """
        )
        connection.commit()
