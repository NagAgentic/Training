# Reliance coordinator and SharePoint MCP

- Created: 2026-12-03
- Workspace: `C:\Agentic\Training`
- Status: completed

## User

Create main coordinating agent for the Reliance Digital Store Operations
project.

Divide the project into other agents like backend development, frontend
development, testing and code review tasks.

This main agent will assign each task to the appropriate specialised agent.
Coordinate their work, review the results, resolve any conflicts and provide a
final implementation summary.

Ensure existing application features are not affected.

If a specialist agent finds a bug in its own work, it is not allowed to correct
itself; the main coordinator should resolve it.

## Assistant

I’ll inspect the project’s existing instructions and repository layout first,
then add a coordinating-agent definition that fits the current apps without
changing their runtime behavior.

The workspace already defines separate portal/address-book boundaries and
validation commands. I’m checking the supported custom-agent format so the
coordinator and specialist agents are discoverable and their handoffs are
explicit.

I’ll add a Copilot-compatible coordinator plus four role-specific agents, with
the coordinator retaining ownership of defects specialists discover in their
own work. I’ll also document how to invoke it; these are workflow-only changes,
so portal code and features remain untouched.

Created a **Reliance Store Coordinator** and four specialist agents for
backend, frontend, testing, and code review. The coordinator assigns scoped
work, integrates results, handles defects specialists find in their own
changes, and summarizes validation. Documented the workflow in
[README.md](C:/Agentic/Training/README.md).

Agent files: [coordinator](C:/Agentic/Training/.github/agents/reliance-store-coordinator.agent.md),
[backend](C:/Agentic/Training/.github/agents/reliance-backend-developer.agent.md),
[frontend](C:/Agentic/Training/.github/agents/reliance-frontend-developer.agent.md),
[testing](C:/Agentic/Training/.github/agents/reliance-test-engineer.agent.md),
and [code review](C:/Agentic/Training/.github/agents/reliance-code-reviewer.agent.md).

Parsed all five agent frontmatter definitions successfully. No application code
changed; tests were not run because this change only adds agent configuration
and documentation.

## User

Create a SharePoint MCP server and provide me the list of tools available.

## Assistant

I’ll check the workspace’s MCP configuration and look up available SharePoint
MCP setup/tool capabilities, then configure it without exposing credentials.

Thanks—SharePoint Embedded it is. I’ll configure Microsoft’s preview
`@microsoft/spe-mcp` server in the workspace MCP config and verify its
documented tool names before listing them; no tenant credentials will be added
to source files.

Microsoft documents 40 tools for this server. I’ll add it alongside the
existing GitHub server, but configure it in read-only mode: this avoids
exposing provisioning, upload, deletion, sharing, and deployment actions by
default. I’ll document the complete 40-tool catalog and how to enable it
locally.

Configured Microsoft’s **SharePoint Embedded** MCP server in
[`.vscode/mcp.json`](C:/Agentic/Training/.vscode/mcp.json) and documented setup
in [`README.md`](C:/Agentic/Training/README.md). It runs in **read-only mode**;
mutating tools are hidden and rejected. The config parsed successfully, and
the documented catalog contains 40 unique tool names.

**Provisioning/status:** `status_get`, `project_app_create`,
`project_provision`, `container_type_create`, `container_type_register`,
`container_create`, `container_type_list`, `container_list`, `container_get`,
`container_type_get`, `container_type_update`, `container_type_delete`,
`container_type_grant_owner`, `container_type_revoke_owner`,
`container_type_owners_list`, `container_type_registration_app_grant_add`,
`container_type_registration_app_grant_remove`,
`container_type_registration_app_grants_list`.

**Billing:** `azure_subscriptions_list`, `azure_resource_groups_list`,
`billing_setup`, `billing_check`.

**Scaffolding/deployment:** `project_scaffold`, `project_hydrate_config`,
`project_seed_sample_data`, `project_run_local`, `project_deploy`.

**Content/lifecycle:** `content_access_grant`, `content_access_revoke`,
`content_file_upload`, `content_folder_create`, `content_search`,
`content_file_preview`, `content_sharing_manage`,
`container_permissions_manage`, `container_archive_restore`,
`container_delete`, `project_cleanup`.

**Documentation:** `docs_search`, `docs_fetch`.

To connect, reload the MCP server in VS Code. First use requires Node.js 22, 24,
or 26, Azure CLI, and `az login --allow-no-subscriptions`. No credentials were
added to the workspace. The server is a Microsoft preview and applies to
**SharePoint Embedded**, not regular SharePoint Online sites or libraries.
