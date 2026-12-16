<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 5 Admin UI & Runtime Management · fetched 2026-11-19 -->

# Admin UI & Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/conftest.py](e2e/conftest.py)
- [e2e/test_admin_apply.py](e2e/test_admin_apply.py)
- [e2e/test_admin_assets.py](e2e/test_admin_assets.py)
- [e2e/test_admin_integrations.py](e2e/test_admin_integrations.py)
- [e2e/test_progressive_startup.py](e2e/test_progressive_startup.py)
- [src/free_claude_code/api/admin_routes.py](src/free_claude_code/api/admin_routes.py)
- [src/free_claude_code/api/admin_static/admin.css](src/free_claude_code/api/admin_static/admin.css)
- [src/free_claude_code/api/admin_static/admin.js](src/free_claude_code/api/admin_static/admin.js)
- [src/free_claude_code/api/admin_static/index.html](src/free_claude_code/api/admin_static/index.html)
- [src/free_claude_code/api/ports.py](src/free_claude_code/api/ports.py)
- [src/free_claude_code/runtime/application.py](src/free_claude_code/runtime/application.py)
- [tests/api/test_admin.py](tests/api/test_admin.py)
- [tests/api/test_vscode_integration.py](tests/api/test_vscode_integration.py)
- [tests/config/test_config.py](tests/config/test_config.py)
- [tests/runtime/test_application_runtime.py](tests/runtime/test_application_runtime.py)

</details>



The Admin UI and Runtime Management layer provides a unified interface for configuring the Free Claude Code proxy and managing the lifecycle of its underlying provider resources, harnesses, code sessions, and persistent SQLite storage. It bridges the gap between static environment configuration and a dynamic, hot-reloadable runtime environment.

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Admin UI & API](#5.1)
- [ApplicationRuntime & Provider Generation Leases](#5.2)
- [Editor & Desktop Harness Integrations](#5.3)
- [Code Sessions & Codex App Server](#5.4)
- [SQLite Persistence & Migrations](#5.5)

---

## 5.1 Admin UI & API

The Admin UI is a local-only web interface accessible via `/admin`, `/admin/model_config`, `/admin/messaging`, and `/admin/integrations` [src/free_claude_code/api/admin_routes.py:111-118](). It provides a structured form interface built with `admin.js` [src/free_claude_code/api/admin_static/admin.js:1-25]() for editing settings defined in configuration manifests.

Security is strictly enforced via loopback-only middleware, rejecting non-local requests with `403 Forbidden` [src/free_claude_code/api/admin_routes.py:121-125](). The backend API routes (`/admin/api/*`) handle configuration application, provider status polling, connected account OAuth flows, and integration sync [src/free_claude_code/api/admin_routes.py:128-202]().

**Admin Configuration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User in Admin UI"]
    end

    subgraph "Code Entity Space"
        UI["admin.js"]
        Routes["admin_routes.py"]
        AppRuntime["ApplicationRuntime"]
        Port["AdminRuntimePort"]
        EnvFile[".env"]
    end

    User -- "Clicks Apply" --> UI
    UI -- "POST /admin/api/config/apply" --> Routes
    Routes -- "apply_admin_config()" --> Port
    Port -- "ApplicationRuntime.apply_admin_config" --> AppRuntime
    AppRuntime -- "Writes Managed Config" --> EnvFile
```
*Sources: [src/free_claude_code/api/admin_static/admin.js:1-25](), [src/free_claude_code/api/admin_routes.py:128-151](), [src/free_claude_code/api/ports.py:20-28]()*, [src/free_claude_code/runtime/application.py:101-163]()*

For details, see [Admin UI & API](#5.1).

---

## 5.2 ApplicationRuntime & Provider Generation Leases

The runtime layer ensures the proxy remains stable even as its configuration changes. The `ApplicationRuntime` class [src/free_claude_code/runtime/application.py:101-163]() owns every process-lifetime resource, managing startup and shutdown ordering across messaging bridges, background synchronization tasks, and provider runtimes.

To prevent active request streams from breaking when a user changes configuration, `ProviderRuntimeManager` utilizes **generation leases**. Updates create a new generation while older generations remain active (draining) until all active request leases complete [src/free_claude_code/runtime/application.py:101-177]().

**Runtime Resource Ownership**
```mermaid
classDiagram
    class ApplicationRuntime {
        +ProviderRuntimeManager provider_manager
        +start()
        +close()
    }
    class ProviderRuntimeManager {
        +current_settings()
    }
    ApplicationRuntime *-- ProviderRuntimeManager
```
*Sources: [src/free_claude_code/runtime/application.py:101-145]()*, [e2e/conftest.py:46-51]()*

For details, see [ApplicationRuntime & Provider Generation Leases](#5.2).

---

## 5.3 Editor & Desktop Harness Integrations

The harnesses subsystem (`src/free_claude_code/harnesses/`) manages onboarding, configuration syncing, and integrations for external tools and editors [e2e/conftest.py:33-40](). This includes Claude Code onboarding, Claude VS Code extension sync, VS Code Chat configuration, Claude Desktop, JetBrains ACP, and `dsh` desktop/config files.

Background integration services automatically sync state with running IDE configurations and perform cleanups when integrations are uninstalled or disconnected via the Admin UI [src/free_claude_code/api/ports.py:35-86]().

*Sources: [e2e/conftest.py:33-40](), [src/free_claude_code/api/ports.py:35-86]()*

For details, see [Editor & Desktop Harness Integrations](#5.3).

---

## 5.4 Code Sessions & Codex App Server

The code sessions feature (`free_claude_code.application.code_sessions`) [src/free_claude_code/runtime/application.py:12-12]() provides dedicated runtime support for advanced coding sessions and agent loops. It integrates with `codex_app_server` and `codex_protocol` to power session controls inside the Admin UI (`code_sessions.js`, `session_ui.js`) [src/free_claude_code/api/admin_static/index.html:9-10]().

These sessions manage tool execution context, permission prompts, and token-usage accounting across local subprocess boundaries.

*Sources: [src/free_claude_code/runtime/application.py:12-12](), [src/free_claude_code/api/admin_static/index.html:9-10]()*

For details, see [Code Sessions & Codex App Server](#5.4).

---

## 5.5 SQLite Persistence & Migrations

Persistent storage for messaging trees, session metadata, and historical records is managed via SQLite databases located in the `.fcc` configuration layout (`runtime/sqlite_database.py`, `code_sessions_sqlite`) [src/free_claude_code/runtime/application.py:50-51](). 

The schema versioning and migration framework (`sqlite_migrations` packages v0001-v0003) ensures schema upgrades run deterministically on startup, alongside messaging import/export bridges and managed configuration path resolution [tests/config/test_config.py:31-35]().

*Sources: [tests/config/test_config.py:31-35](), [src/free_claude_code/runtime/application.py:50-51]()*

For details, see [SQLite Persistence & Migrations](#5.5).

---

