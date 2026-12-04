# Address Book

A standalone, local address-book app that keeps the Reliance Digital portal unchanged. It supports creating, viewing, editing, deleting, and searching contacts by name, phone, email, or postal address.

## Data and privacy

Contacts are stored in SQLite at `backend/data/contacts.sqlite3` and persist across backend restarts. The backend and frontend bind to loopback addresses for local use. The app has no authentication and is not intended to be exposed to a network; contact details are personal data.

## Run the backend

From `address-book/backend`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

The API is at `http://127.0.0.1:8001`; interactive API documentation is at `http://127.0.0.1:8001/docs`.

## Run the frontend

In a second terminal, from `address-book/frontend`:

```powershell
npm install
npm run dev
```

Open `http://127.0.0.1:5174`.

## Run backend tests

From `address-book/backend`:

```powershell
python -m pytest
```

Tests use temporary SQLite databases and do not touch the local address book.

## Design decisions

- The app is separate from the existing product catalogue.
- SQLite persistence was explicitly requested; the database file is excluded from version control.
- A contact requires a name. Phone, email, and postal address are optional.
- Email is validated at the API boundary. No external email-validation dependency is added.
