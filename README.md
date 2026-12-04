qq hhhhtrtttttttttttttttttt# Reliance Digital – Store Operations Portal

A small starter repository for the Reliance Digital case study. It provides a product catalogue and inventory view that can be extended by a development team using an AI coding assistant.

## Technology stack
- Backend: Python 3.11+, FastAPI
- Frontend: React 18, Vite, JavaScript
- Tests: pytest

## Repository layout
```text
reliance-digital-store-portal/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   └── services/
│   │       └── product_service.py
│   ├── tests/
│   │   └── test_products.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── main.jsx
│   ├── index.html
│   └── package.json
└── README.md
```

## Run the backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API: http://127.0.0.1:8000  
API docs: http://127.0.0.1:8000/docs

## Run the frontend
In a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (normally http://localhost:5173).

## Run backend tests
```bash
cd backend
pytest
```

## Run isolated Playwright tests

The browser suite covers product search and the user-facing stock update using
deterministic mocked API responses. Product details and low-stock/inventory
endpoint behavior are exercised separately through Playwright's API request
context against a temporary in-memory SQLite backend seeded for the test run.
Stock changes made by those API tests exist only in that disposable fixture;
the suite does not connect to configured MySQL.

Use Node.js 20 or newer, install the backend requirements in the Python
environment available on `PATH`, then run:

```bash
cd backend
python -m pip install -r requirements.txt
cd ../frontend
npm install
npx playwright install chromium
npm run test:e2e
```

The Playwright config starts a dedicated backend fixture and Vite on their
usual local ports and fails rather than reusing an existing server. A port
already in use must be freed before running. Results, traces, failure
screenshots, and attached console/network evidence are written under
`frontend/test-results/` (ignored by Git). Review and sanitize artifacts before
sharing them.

The workspace MCP config also includes the official Playwright MCP server
invocation (`npx -y @playwright/mcp@latest`). Reload the VS Code MCP servers
after ensuring Node.js is available. See the
[official Playwright MCP project](https://github.com/microsoft/playwright-mcp)
for current server options.

## MySQL database
The portal reads product data from a local MySQL 8 database. The setup script creates the `reliance_digital` database and `products` table, then inserts the four sample products without overwriting existing rows.

### Start the local Windows server
This setup stores database files under `%LOCALAPPDATA%\RelianceDigital\MySQL\data` and binds MySQL to loopback only. Start the server in a PowerShell terminal and keep that terminal open:

```powershell
$mysqlBase = 'C:\Program Files\MySQL\MySQL Server 8.4'
& "$mysqlBase\bin\mysqld.exe" `
  --basedir="$mysqlBase" `
  --datadir="$env:LOCALAPPDATA\RelianceDigital\MySQL\data" `
  --bind-address=127.0.0.1 `
  --port=3306 `
  --mysqlx=0
```

The server is not installed as a Windows service, so start it again after a reboot. The MySQL root password is stored encrypted with Windows user-level protection under `%LOCALAPPDATA%\RelianceDigital\MySQL\root-password.dpapi`. The portal's generated read-only database credential is in the ignored `backend/.env`.

### Initialize another database
If setting up a fresh MySQL instance, install and start MySQL Server 8, then initialize the database from the repository root:

```powershell
Get-Content backend\database\init.sql | & 'C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe' -u root -p
```

1. Create a MySQL account with `SELECT` access to `reliance_digital.products`:
   ```sql
   CREATE USER 'reliance_app'@'127.0.0.1' IDENTIFIED BY '<choose-a-local-password>';
   GRANT SELECT ON reliance_digital.products TO 'reliance_app'@'127.0.0.1';
   ```
   Copy `backend\.env.example` to `backend\.env` and set `DATABASE_URL` to that account's connection URL. URL-encode special characters in the password. Keep `.env` local and do not commit credentials.
2. Install backend requirements and run the backend from `backend/`:
   ```powershell
   python -m pip install -r requirements.txt
   python -m uvicorn app.main:app --reload
   ```

The backend uses only the configured database; it does not fall back to in-memory product data. Backend tests use a temporary SQLite database and do not require or modify MySQL.

### Run read-only queries
From `backend/`, pass one SQL `SELECT` statement to the CLI. Results are printed as JSON. The CLI uses the configured database account, which currently has read-only access to the `products` table, and rejects non-SELECT or multiple statements.

```powershell
python -m app.query "SELECT id, name, category, price, stock_quantity FROM products ORDER BY id"
```

You can also pipe a query to `python -m app.query` through standard input.

## Current functionality
- List products
- View a product by ID
- Search products by name
- View low-stock products
- Update stock quantities for active products
- Chat with the store knowledge assistant about product details and inventory

Stock updates use `PUT /api/products/{product_id}/stock` with a JSON body such as
`{"stock_quantity": 12}`. Quantities must be whole numbers greater than or equal
to zero. Missing or inactive products return `404`.

The assistant is available at `POST /api/assistant/ask` with
`{"question": "Which products are low stock?"}`. It retrieves matching active
products from the configured catalogue using local keyword matching, then
returns a concise answer and the product records used as sources. This starter
implementation has no external model or embedding service; answers are
assembled only from current catalogue fields.
The frontend presents this as a chat; conversation history stays in the current
browser page and is cleared when it is reloaded.

## Case-study extension
The development team wants AI-assisted changes to follow consistent repository conventions, project-specific expectations, quality practices, and safe-change boundaries. Use this repository to inspect the existing application and establish a consistent approach before asking the coding assistant to implement a new feature.

Do not assume that every future project will use this technology stack. The practices you establish should be adaptable to other languages and frameworks.

## AI-assisted development agents
Workspace agent definitions are in `.github/agents/`. Use the **Reliance Store Coordinator** for portal changes; it delegates bounded work to the backend developer, frontend developer, test engineer, and code reviewer, then integrates their reports and resolves issues. Specialists must report defects they discover in their own changes to the coordinator rather than fixing those defects themselves.

The agents target the VS Code Copilot harness. The coordinator should inspect the integrated diff and run the relevant validation before summarizing the result. Backend changes use `python -m pytest` from `backend/`; frontend changes use `npm run build` from `frontend/`.

The **ops** agent audits project and operational documentation on every push to
`main`. Its read-only GitHub Agentic Workflow is defined in
`.github/workflows/main-docs-audit.md` and compiled to the adjacent `.lock.yml`
file. For this personal repository, add a fine-grained personal access token
with the **Copilot Requests: Read** account permission as the
`COPILOT_GITHUB_TOKEN` Actions secret in the repository settings. Do not put
the token in source files. Audit results are available in the workflow run in
the repository's Actions tab.

## SharePoint Embedded MCP server
The workspace MCP configuration in `.vscode/mcp.json` includes Microsoft's preview SharePoint Embedded MCP server (`@microsoft/spe-mcp`). It starts in **read-only mode**, so mutating tools are not advertised or callable. On first use, install Node.js 22, 24, or 26 and the Azure CLI, then sign in with `az login --allow-no-subscriptions`. The server uses your local Azure CLI identity; no credentials belong in this repository. Restart or reload the MCP server from VS Code after updating its configuration.

Microsoft documents these 40 server tools. The read-only configuration exposes only tools the server annotates as read-only; the rest of the catalog is listed here for reference and is not callable in the current configuration.

### Provisioning and status
- `status_get` — signed-in identity and provisioning readiness
- `project_app_create` — create the owning Entra application
- `project_provision` — orchestrate app, container type, registration, and container provisioning
- `container_type_create`, `container_type_register`, `container_create` — create provisioning resources
- `container_type_list`, `container_list`, `container_get`, `container_type_get` — list or inspect resources
- `container_type_update`, `container_type_delete` — update or delete a container type
- `container_type_grant_owner`, `container_type_revoke_owner`, `container_type_owners_list` — manage container-type owners
- `container_type_registration_app_grant_add`, `container_type_registration_app_grant_remove`, `container_type_registration_app_grants_list` — manage app grants

### Billing
- `azure_subscriptions_list`, `azure_resource_groups_list` — list Azure billing destinations
- `billing_setup` — configure standard billing
- `billing_check` — inspect billing status

### Project scaffolding and deployment
- `project_scaffold` — create a reference application
- `project_hydrate_config` — write project configuration from provisioning state
- `project_seed_sample_data` — seed sample content
- `project_run_local` — run the scaffolded application locally
- `project_deploy` — deploy the project to Azure

### Content and lifecycle
- `content_access_grant`, `content_access_revoke` — grant or revoke content access
- `content_file_upload`, `content_folder_create`, `content_search`, `content_file_preview` — manage or search content
- `content_sharing_manage`, `container_permissions_manage` — manage sharing and permissions
- `container_archive_restore`, `container_delete` — archive, restore, or delete containers
- `project_cleanup` — remove provisioned resources and the owning app

### Documentation
- `docs_search` — search Microsoft Learn documentation
- `docs_fetch` — retrieve a Microsoft Learn page

See Microsoft's [SharePoint Embedded MCP server documentation](https://github.com/microsoft/SharePoint-Embedded-MCP-Server) for current tool details and setup. This server targets **SharePoint Embedded**, not ordinary SharePoint Online sites and document libraries. It is preview software; review its permissions and operation requirements before enabling write access.
