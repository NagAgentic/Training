from fastapi.testclient import TestClient
import pytest

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "contacts.sqlite3")) as test_client:
        yield test_client


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_contact(client):
    response = client.post(
        "/api/contacts",
        json={
            "name": "  Alex Morgan  ",
            "phone": " 555-0100 ",
            "email": "alex@example.com",
            "postal_address": "  10 Main Street  ",
        },
    )

    assert response.status_code == 201
    contact = response.json()
    assert contact["name"] == "Alex Morgan"
    assert contact["phone"] == "555-0100"
    assert contact["postal_address"] == "10 Main Street"
    assert client.get(f"/api/contacts/{contact['id']}").json() == contact


def test_list_and_search_contacts(client):
    client.post(
        "/api/contacts",
        json={"name": "Alex Morgan", "email": "alex@example.com"},
    )
    client.post(
        "/api/contacts",
        json={"name": "Sam Lee", "phone": "555-0123"},
    )

    all_contacts = client.get("/api/contacts")
    email_search = client.get(
        "/api/contacts",
        params={"search": "ALEX@EXAMPLE.COM"},
    )
    phone_search = client.get("/api/contacts", params={"search": "555-0123"})

    assert all_contacts.status_code == 200
    assert len(all_contacts.json()) == 2
    assert [contact["name"] for contact in email_search.json()] == ["Alex Morgan"]
    assert [contact["name"] for contact in phone_search.json()] == ["Sam Lee"]


def test_update_and_delete_contact(client):
    created = client.post(
        "/api/contacts",
        json={"name": "Alex Morgan"},
    ).json()

    updated = client.put(
        f"/api/contacts/{created['id']}",
        json={
            "name": "Alex M.",
            "phone": "555-0100",
            "email": "alex.m@example.com",
            "postal_address": "10 Main Street",
        },
    )
    deleted = client.delete(f"/api/contacts/{created['id']}")
    missing = client.get(f"/api/contacts/{created['id']}")

    assert updated.status_code == 200
    assert updated.json()["name"] == "Alex M."
    assert deleted.status_code == 204
    assert missing.status_code == 404


def test_validation_rejects_blank_name_and_invalid_email(client):
    blank_name = client.post(
        "/api/contacts",
        json={"name": "   "},
    )
    invalid_email = client.post(
        "/api/contacts",
        json={"name": "Alex Morgan", "email": "not-an-email"},
    )

    assert blank_name.status_code == 422
    assert invalid_email.status_code == 422


def test_contacts_persist_after_app_restart(tmp_path):
    database_path = tmp_path / "contacts.sqlite3"
    with TestClient(create_app(database_path)) as first_client:
        created = first_client.post(
            "/api/contacts",
            json={"name": "Alex Morgan"},
        ).json()

    with TestClient(create_app(database_path)) as second_client:
        response = second_client.get(f"/api/contacts/{created['id']}")

    assert response.status_code == 200
    assert response.json()["name"] == "Alex Morgan"
