import { test, expect } from "./fixtures.js";

test("search and save stock through the user interface using mocked API calls", async ({
  page,
}) => {
  const product = {
    id: 102,
    name: "Wireless Headphones",
    category: "Audio",
    price: 2499,
    stock_quantity: 4,
    active: true,
  };

  await page.route(
    "http://127.0.0.1:8000/api/products**",
    async (route) => {
      const request = route.request();
      const url = new URL(request.url());

      if (request.method() === "GET" && url.pathname === "/api/products") {
        const search = url.searchParams.get("search")?.trim().toLowerCase();
        const results =
          search && !product.name.toLowerCase().includes(search)
            ? []
            : [product];
        await route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify(results),
        });
        return;
      }

      if (
        request.method() === "PUT" &&
        url.pathname === "/api/products/102/stock"
      ) {
        const quantity = JSON.parse(request.postData()).stock_quantity;
        await route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify({ ...product, stock_quantity: quantity }),
        });
        return;
      }

      await route.fulfill({ status: 404, json: { detail: "Not mocked" } });
    },
  );

  await page.goto("/");
  await page.getByRole("textbox", { name: "Search products" }).fill("headphones");

  const row = page.getByRole("row", { name: /Wireless Headphones/ });
  await expect(row).toBeVisible();
  await expect(row.getByRole("cell").nth(3)).toHaveText("4");

  await page
    .getByRole("spinbutton", {
      name: "Stock quantity for Wireless Headphones",
    })
    .fill("7");
  await row.getByRole("button", { name: "Save" }).click();

  await expect(page.getByRole("status")).toHaveText(
    "Wireless Headphones stock updated.",
  );
  await expect(row.getByRole("cell").nth(3)).toHaveText("7");

  await page.getByRole("textbox", { name: "Search products" }).fill("no match");
  await expect(page.getByText("No products found.")).toBeVisible();
});
