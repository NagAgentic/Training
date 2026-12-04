import argparse
import json
import sys
from typing import Any

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine


def normalize_select_query(query: str) -> str:
    statement = query.strip()
    if statement.endswith(";"):
        statement = statement[:-1].rstrip()

    if not statement or statement.split(maxsplit=1)[0].casefold() != "select":
        raise ValueError("Only SELECT queries are allowed.")
    if ";" in statement:
        raise ValueError("Only one SELECT query may be executed at a time.")
    return statement


def execute_select_query(query: str) -> list[dict[str, Any]]:
    statement = normalize_select_query(query)
    if engine is None:
        raise RuntimeError(
            "DATABASE_URL is not configured. Set it in backend/.env before running queries."
        )

    with engine.connect() as connection:
        result = connection.execute(text(statement))
        return [dict(row) for row in result.mappings()]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Execute one read-only SELECT query against the configured database."
    )
    parser.add_argument(
        "query",
        nargs="?",
        help="SQL SELECT statement; if omitted, read the query from standard input",
    )
    args = parser.parse_args()
    query = args.query if args.query is not None else sys.stdin.read()

    try:
        rows = execute_select_query(query)
    except (RuntimeError, ValueError, SQLAlchemyError) as error:
        print(f"Query failed: {error}", file=sys.stderr)
        return 1

    print(json.dumps(rows, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
