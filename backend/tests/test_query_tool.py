import pytest

from app.query import normalize_select_query


def test_normalize_select_query_removes_optional_terminator():
    assert normalize_select_query("  SELECT id FROM products;  ") == (
        "SELECT id FROM products"
    )


@pytest.mark.parametrize(
    "query",
    ["", "DELETE FROM products", "WITH p AS (SELECT 1) SELECT * FROM p"],
)
def test_normalize_select_query_rejects_non_select_statements(query):
    with pytest.raises(ValueError, match="Only SELECT queries are allowed"):
        normalize_select_query(query)


def test_normalize_select_query_rejects_multiple_statements():
    with pytest.raises(ValueError, match="Only one SELECT query"):
        normalize_select_query("SELECT id FROM products; DROP TABLE products")
