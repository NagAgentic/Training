import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, ProductRecord, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        db.add_all(
            [
                ProductRecord(
                    id=101,
                    name="4K Smart Television",
                    category="Televisions",
                    price=42999,
                    stock_quantity=12,
                ),
                ProductRecord(
                    id=102,
                    name="Wireless Headphones",
                    category="Audio",
                    price=2499,
                    stock_quantity=4,
                ),
                ProductRecord(
                    id=103,
                    name="Front Load Washing Machine",
                    category="Appliances",
                    price=31990,
                    stock_quantity=0,
                ),
                ProductRecord(
                    id=104,
                    name="Android Smartphone",
                    category="Mobiles",
                    price=18999,
                    stock_quantity=25,
                ),
                ProductRecord(
                    id=105,
                    name="Inactive Product",
                    category="Other",
                    price=100,
                    stock_quantity=1,
                    active=False,
                ),
            ]
        )
        db.commit()

    def override_get_db():
        with TestingSessionLocal() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_products(client):
    response = client.get("/api/products")
    assert response.status_code == 200
    assert len(response.json()) == 4


def test_search_products(client):
    response = client.get("/api/products?search=headphones")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 102


def test_search_escapes_sql_wildcards(client):
    response = client.get("/api/products?search=%25")
    assert response.status_code == 200
    assert response.json() == []


def test_product_assistant_answers_from_relevant_active_catalog_records(client):
    response = client.post(
        "/api/assistant/ask",
        json={"question": "Which products are low stock?"},
    )

    assert response.status_code == 200
    result = response.json()
    assert "Wireless Headphones" in result["answer"]
    assert "4 units in stock (low stock)" in result["answer"]
    assert [source["id"] for source in result["sources"]] == [102, 103]
    assert result["sources"][1]["stock_quantity"] == 0


def test_product_assistant_returns_no_sources_for_unmatched_question(client):
    response = client.post(
        "/api/assistant/ask",
        json={"question": "Tell me about garden furniture"},
    )

    assert response.status_code == 200
    assert response.json()["sources"] == []
    assert "couldn't find relevant information" in response.json()["answer"]


@pytest.mark.parametrize("question", ["", "   "])
def test_product_assistant_rejects_blank_questions(client, question):
    response = client.post("/api/assistant/ask", json={"question": question})
    assert response.status_code == 422


def test_product_not_found(client):
    response = client.get("/api/products/999")
    assert response.status_code == 404


def test_low_stock_products(client):
    response = client.get("/api/products/low-stock?threshold=5")
    assert response.status_code == 200
    assert {item["id"] for item in response.json()} == {102, 103}


def test_update_product_stock(client):
    response = client.put(
        "/api/products/101/stock", json={"stock_quantity": 18}
    )
    assert response.status_code == 200
    assert response.json()["stock_quantity"] == 18

    product_response = client.get("/api/products/101")
    assert product_response.status_code == 200
    assert product_response.json()["stock_quantity"] == 18


def test_update_product_stock_allows_zero(client):
    response = client.put(
        "/api/products/101/stock", json={"stock_quantity": 0}
    )
    assert response.status_code == 200
    assert response.json()["stock_quantity"] == 0


@pytest.mark.parametrize(
    "payload",
    [
        {"stock_quantity": -1},
        {"stock_quantity": 1.5},
        {"stock_quantity": "invalid"},
        {},
    ],
)
def test_update_product_stock_rejects_invalid_quantities(client, payload):
    response = client.put("/api/products/101/stock", json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize("product_id", [999, 105])
def test_update_stock_rejects_unavailable_products(client, product_id):
    response = client.put(
        f"/api/products/{product_id}/stock", json={"stock_quantity": 8}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found or unavailable"
