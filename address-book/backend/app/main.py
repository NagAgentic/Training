from contextlib import asynccontextmanager
from pathlib import Path
import sqlite3
from typing import Iterator

from fastapi import Depends, FastAPI, HTTPException, Path as PathParameter, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.database import DEFAULT_DATABASE_PATH, initialize_database
from app.models import Contact, ContactInput


def get_connection(request: Request) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(request.app.state.database_path)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def create_app(database_path: Path = DEFAULT_DATABASE_PATH) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        initialize_database(database_path)
        yield

    app = FastAPI(title="Address Book API", version="1.0.0", lifespan=lifespan)
    app.state.database_path = database_path
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5174"],
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/contacts", response_model=list[Contact])
    def list_contacts(
        search: str | None = Query(default=None, max_length=100),
        connection: sqlite3.Connection = Depends(get_connection),
    ) -> list[Contact]:
        search_term = (search or "").strip()
        if search_term:
            pattern = f"%{search_term}%"
            rows = connection.execute(
                """
                SELECT id, name, phone, email, postal_address
                FROM contacts
                WHERE name LIKE ?
                   OR COALESCE(phone, '') LIKE ?
                   OR COALESCE(email, '') LIKE ?
                   OR COALESCE(postal_address, '') LIKE ?
                ORDER BY name COLLATE NOCASE, id
                """,
                (pattern, pattern, pattern, pattern),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT id, name, phone, email, postal_address
                FROM contacts
                ORDER BY name COLLATE NOCASE, id
                """
            ).fetchall()
        return [Contact(**dict(row)) for row in rows]

    @app.post("/api/contacts", response_model=Contact, status_code=201)
    def create_contact(
        contact: ContactInput,
        connection: sqlite3.Connection = Depends(get_connection),
    ) -> Contact:
        values = contact.model_dump()
        cursor = connection.execute(
            """
            INSERT INTO contacts (name, phone, email, postal_address)
            VALUES (?, ?, ?, ?)
            """,
            (
                values["name"],
                values["phone"],
                values["email"],
                values["postal_address"],
            ),
        )
        connection.commit()
        if cursor.lastrowid is None:
            raise RuntimeError("SQLite did not return the new contact ID.")
        return Contact(id=cursor.lastrowid, **values)

    @app.get("/api/contacts/{contact_id}", response_model=Contact)
    def get_contact(
        contact_id: int = PathParameter(ge=1),
        connection: sqlite3.Connection = Depends(get_connection),
    ) -> Contact:
        row = connection.execute(
            """
            SELECT id, name, phone, email, postal_address
            FROM contacts
            WHERE id = ?
            """,
            (contact_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Contact not found")
        return Contact(**dict(row))

    @app.put("/api/contacts/{contact_id}", response_model=Contact)
    def update_contact(
        contact: ContactInput,
        contact_id: int = PathParameter(ge=1),
        connection: sqlite3.Connection = Depends(get_connection),
    ) -> Contact:
        values = contact.model_dump()
        cursor = connection.execute(
            """
            UPDATE contacts
            SET name = ?, phone = ?, email = ?, postal_address = ?
            WHERE id = ?
            """,
            (
                values["name"],
                values["phone"],
                values["email"],
                values["postal_address"],
                contact_id,
            ),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Contact not found")
        connection.commit()
        return Contact(id=contact_id, **values)

    @app.delete(
        "/api/contacts/{contact_id}",
        status_code=204,
        response_class=Response,
    )
    def delete_contact(
        contact_id: int = PathParameter(ge=1),
        connection: sqlite3.Connection = Depends(get_connection),
    ) -> Response:
        cursor = connection.execute(
            "DELETE FROM contacts WHERE id = ?",
            (contact_id,),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Contact not found")
        connection.commit()
        return Response(status_code=204)

    return app


app = create_app()
