"""Start the portal API against an in-memory, seeded SQLite database for E2E tests."""

import os
import sys
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[3] / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

# Override any developer DATABASE_URL before importing the application. This fixture
# deliberately uses an in-memory database and never connects to configured MySQL.
os.environ["DATABASE_URL"] = "sqlite://"

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.database as database  # noqa: E402


def main():
    database.engine.dispose()
    database.engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    database.SessionLocal = sessionmaker(bind=database.engine)
    database.Base.metadata.create_all(bind=database.engine)

    with database.SessionLocal() as session:
        session.add_all(
            [
                database.ProductRecord(
                    id=101,
                    name="4K Smart Television",
                    category="Televisions",
                    price=42999,
                    stock_quantity=12,
                    active=True,
                ),
                database.ProductRecord(
                    id=102,
                    name="Wireless Headphones",
                    category="Audio",
                    price=2499,
                    stock_quantity=4,
                    active=True,
                ),
                database.ProductRecord(
                    id=103,
                    name="Front Load Washing Machine",
                    category="Appliances",
                    price=31990,
                    stock_quantity=0,
                    active=True,
                ),
                database.ProductRecord(
                    id=104,
                    name="Inactive Product",
                    category="Other",
                    price=100,
                    stock_quantity=1,
                    active=False,
                ),
            ]
        )
        session.commit()

    import uvicorn  # noqa: E402

    from app.main import app  # noqa: E402

    try:
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")
    finally:
        database.engine.dispose()


if __name__ == "__main__":
    main()
