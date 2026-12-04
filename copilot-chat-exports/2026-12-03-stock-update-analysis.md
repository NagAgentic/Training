# Product stock updates — analysis

- Created: 2026-12-03
- Workspace: `C:\Agentic\Training`
- Status: completed

## User

Explore the existing Reliance Digital Store Operations project.

I want to add a feature that allows store employees to update the stock quantity
of a product.

First, understand the existing project architecture, backend APIs, frontend
components, product models and testing approach.

Explain:

1. Which files need to be modified?
2. What changes are required in the backend and frontend?
3. How should invalid quantities and unavailable products be handled?
4. What test cases should be created?
5. Divide the implementation into clear tasks and identify their dependencies.
6. Provide an implementation plan with completed, pending and next steps.

Do not modify any files. Only analyse the project and provide the
implementation plan.

## Assistant

I’ll inspect the portal’s README, backend API/model/service/tests, and frontend
API/UI, then map the minimal change scope and test plan without editing files.

The existing path is intentionally small: FastAPI routes delegate database
reads to a service, while React calls a thin fetch wrapper and renders the
catalogue. I’m checking for any existing stock-write convention and frontend
test setup before recommending the precise API and error behavior.

## Existing architecture

The portal has a compact FastAPI/SQLAlchemy backend and React/Vite frontend.
Product data already includes `stock_quantity`, which is stored as a non-null
integer with a non-negative database constraint. The catalogue filters out
inactive products; the existing single-product lookup does not.

Backend tests use `TestClient` with a temporary SQLite database and dependency
overrides. The frontend has no configured test script or existing
component-test setup.

## 1. Files to modify

**Core implementation**

- [backend/app/models.py](C:/Agentic/Training/backend/app/models.py) — add a
  request model for a stock update, requiring a non-negative integer.
- [backend/app/services/product_service.py](C:/Agentic/Training/backend/app/services/product_service.py)
  — add the database update operation.
- [backend/app/main.py](C:/Agentic/Training/backend/app/main.py) — expose the
  update endpoint and handle unavailable products.
- [frontend/src/api.js](C:/Agentic/Training/frontend/src/api.js) — add a
  function to submit the new quantity.
- [frontend/src/App.jsx](C:/Agentic/Training/frontend/src/App.jsx) — add
  quantity-edit controls and show save/error state.
- [backend/tests/test_products.py](C:/Agentic/Training/backend/tests/test_products.py)
  — cover success and failure cases using its existing temporary-database
  fixture.

**Documentation**

- [README.md](C:/Agentic/Training/README.md) — update the current functionality
  list and, if useful, describe the new endpoint.

No database migration or schema change appears necessary:
`stock_quantity` already exists and is constrained to be non-negative.

## 2. Backend and frontend changes

**Backend:** Add an endpoint such as `PUT /api/products/{product_id}/stock`
with a JSON body like `{"stock_quantity": 12}`. Since the request sets the
complete desired quantity, PUT is a natural fit. Validate in the request model,
find an eligible product in the service, update and commit the record, and
return the updated `Product`. Treat inactive products as unavailable for stock
edits, consistent with the catalogue’s active-product behavior. The update
lookup should enforce that explicitly rather than relying on the current
`get_product` behavior.

**Frontend:** Add a quantity input and save action for each displayed product.
Submit through `api.js`; on success, replace the displayed quantity with the
server’s returned value. Show validation/API errors and a saving state, and
prevent duplicate submissions while a save is in progress.

## 3. Invalid quantities and unavailable products

- Accept only whole-number quantities greater than or equal to zero; zero is
  valid.
- Reject negative, fractional, missing, or non-numeric values with **422
  Unprocessable Entity**. Make backend validation authoritative; frontend
  validation is a usability aid.
- Return **404 Not Found** for both nonexistent and inactive products, with a
  clear product-unavailable message. This avoids allowing edits to products
  hidden from the active catalogue.
- Surface API failures in the UI; do not silently keep a stale quantity as
  though the update succeeded.

## 4. Tests to create

In `test_products.py`, using the existing fixture:

- A valid update returns success and the updated quantity.
- Setting quantity to zero succeeds.
- The updated value is reflected when products are fetched again.
- Negative, fractional, non-numeric, and missing quantities are rejected.
- A nonexistent product returns 404.
- An inactive product returns 404.

There is no established frontend test runner in `frontend/package.json`. For
the first implementation, validate the UI with the production build and a
manual save/error smoke test; add a frontend test framework only if the
feature’s testing requirements justify introducing one.

## 5. Implementation tasks and dependencies

| Task | Depends on |
|---|---|
| Define the update request model and quantity validation | — |
| Add service logic to update an active product and persist the result | Request model |
| Add the API route and unavailable-product response | Request model, service logic |
| Add API client function and UI controls/state handling | API route contract |
| Add backend tests for validation, persistence, and unavailable products | Request model, service logic, route |
| Update README and verify backend/frontend | Implementation |

## 6. Plan status

**Completed:** Inspected the project README, API routes, product/service/database
models, database schema, frontend entry point/API/UI, and existing backend tests.
Confirmed the stock column and non-negative constraint already exist, and found
no existing stock-update endpoint or frontend test script.

**Pending:** All feature implementation and feature-specific tests. No files
have been modified.

**Next:** Implement the request model and service/route first, then add backend
tests; build the frontend controls against that API contract, update the README,
and run backend tests from `backend/` plus `npm run build` from `frontend/`.
