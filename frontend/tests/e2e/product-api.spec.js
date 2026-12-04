import { test, expect } from "./fixtures.js";

const API_URL = "http://127.0.0.1:8000";

async function attachResponse(testInfo, name, response, method = "GET") {
  let body;
  try {
    body = await response.json();
  } catch {
    body = await response.text();
  }
  await testInfo.attach(name, {
    body: Buffer.from(
      JSON.stringify(
        {
          method,
          path: new URL(response.url()).pathname,
          status: response.status(),
          body,
        },
        null,
        2,
      ),
    ),
    contentType: "application/json",
  });
  return body;
}

test("product details endpoint returns a product and a 404 for an unknown ID", async ({
  page,
}, testInfo) => {
  await page.goto("/");
  const detail = await page.request.get(`${API_URL}/api/products/101`);
  const product = await attachResponse(testInfo, "product-detail.json", detail);

  expect(detail.status()).toBe(200);
  expect(product).toMatchObject({
    id: 101,
    name: "4K Smart Television",
    category: "Televisions",
  });

  const missing = await page.request.get(`${API_URL}/api/products/999`);
  const missingBody = await attachResponse(
    testInfo,
    "missing-product-detail.json",
    missing,
  );
  expect(missing.status()).toBe(404);
  expect(missingBody).toMatchObject({ detail: "Product not found" });
});

test("low-stock threshold and stock update are isolated to the disposable backend", async ({
  page,
}, testInfo) => {
  await page.goto("/");
  const api = page.request;

  // Reset to the known fixture value so retries remain deterministic.
  const reset = await api.put(`${API_URL}/api/products/102/stock`, {
    data: { stock_quantity: 4 },
  });
  await attachResponse(testInfo, "stock-fixture-reset.json", reset, "PUT");
  expect(reset.status()).toBe(200);

  const initialLowStock = await api.get(
    `${API_URL}/api/products/low-stock?threshold=5`,
  );
  const initialProducts = await attachResponse(
    testInfo,
    "low-stock-default.json",
    initialLowStock,
  );
  expect(initialLowStock.status()).toBe(200);
  expect(initialProducts.map((product) => product.id)).toEqual([102, 103]);

  const zeroThreshold = await api.get(
    `${API_URL}/api/products/low-stock?threshold=0`,
  );
  const zeroProducts = await attachResponse(
    testInfo,
    "low-stock-zero-threshold.json",
    zeroThreshold,
  );
  expect(zeroThreshold.status()).toBe(200);
  expect(zeroProducts.map((product) => product.id)).toEqual([103]);

  const update = await api.put(`${API_URL}/api/products/102/stock`, {
    data: { stock_quantity: 6 },
  });
  const updatedProduct = await attachResponse(
    testInfo,
    "stock-update-response.json",
    update,
    "PUT",
  );
  expect(update.status()).toBe(200);
  expect(updatedProduct.stock_quantity).toBe(6);

  const updatedLowStock = await api.get(
    `${API_URL}/api/products/low-stock?threshold=5`,
  );
  const updatedProducts = await attachResponse(
    testInfo,
    "low-stock-after-update.json",
    updatedLowStock,
  );
  expect(updatedLowStock.status()).toBe(200);
  expect(updatedProducts.map((product) => product.id)).toEqual([103]);

  const boundary = await api.get(
    `${API_URL}/api/products/low-stock?threshold=6`,
  );
  const boundaryProducts = await attachResponse(
    testInfo,
    "low-stock-boundary.json",
    boundary,
  );
  expect(boundary.status()).toBe(200);
  expect(boundaryProducts.map((product) => product.id)).toEqual([102, 103]);
});

test("inventory endpoint rejects invalid quantities and unavailable products", async ({
  page,
}, testInfo) => {
  await page.goto("/");
  const api = page.request;
  let index = 0;
  for (const payload of [
    { stock_quantity: -1 },
    { stock_quantity: 1.5 },
    { stock_quantity: "invalid" },
    {},
  ]) {
    const response = await api.put(`${API_URL}/api/products/101/stock`, {
      data: payload,
    });
    await attachResponse(
      testInfo,
      `invalid-stock-payload-${index}.json`,
      response,
      "PUT",
    );
    expect(response.status()).toBe(422);
    index += 1;
  }

  for (const productId of [999, 104]) {
    const response = await api.put(
      `${API_URL}/api/products/${productId}/stock`,
      { data: { stock_quantity: 8 } },
    );
    await attachResponse(
      testInfo,
      `unavailable-stock-product-${productId}.json`,
      response,
      "PUT",
    );
    expect(response.status()).toBe(404);
  }
});
