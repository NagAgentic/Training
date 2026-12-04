const API_BASE_URL = "http://127.0.0.1:8000";

export async function fetchProducts(searchTerm = "") {
  const query = searchTerm ? `?search=${encodeURIComponent(searchTerm)}` : "";
  const response = await fetch(`${API_BASE_URL}/api/products${query}`);
  if (!response.ok) {
    throw new Error("Unable to load products");
  }
  return response.json();
}

export async function askProductAssistant(question) {
  const response = await fetch(`${API_BASE_URL}/api/assistant/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!response.ok) {
    if (response.status === 422) {
      throw new Error("Enter a question of up to 500 characters");
    }
    throw new Error("Unable to get an answer from the product assistant");
  }
  return response.json();
}

export async function updateProductStock(productId, stockQuantity) {
  const response = await fetch(
    `${API_BASE_URL}/api/products/${productId}/stock`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ stock_quantity: stockQuantity }),
    },
  );
  if (!response.ok) {
    if (response.status === 422) {
      throw new Error(
        "Enter a whole-number stock quantity greater than or equal to zero",
      );
    }
    if (response.status === 404) {
      throw new Error("Product not found or unavailable");
    }
    throw new Error("Unable to update product stock");
  }
  return response.json();
}
