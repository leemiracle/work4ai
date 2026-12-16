<!-- source: DeepWiki mcp.deepwiki.com · repo infiniflow/ragflow · page 11 Administration and Operations · fetched 2026-11-19 -->

# Administration and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/admin/handler.go](internal/admin/handler.go)
- [internal/admin/router.go](internal/admin/router.go)
- [internal/admin/service.go](internal/admin/service.go)
- [internal/cli/admin_command.go](internal/cli/admin_command.go)
- [internal/cli/admin_parser.go](internal/cli/admin_parser.go)
- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/cli_http.go](internal/cli/cli_http.go)
- [internal/cli/common_command.go](internal/cli/common_command.go)
- [internal/cli/http_client.go](internal/cli/http_client.go)
- [internal/cli/lexer.go](internal/cli/lexer.go)
- [internal/cli/parser.go](internal/cli/parser.go)
- [internal/cli/response.go](internal/cli/response.go)
- [internal/cli/types.go](internal/cli/types.go)
- [internal/cli/user_command.go](internal/cli/user_command.go)
- [internal/cli/user_parser.go](internal/cli/user_parser.go)
- [internal/router/router.go](internal/router/router.go)

</details>



This page provides a high-level technical overview of RAGFlow's administrative and operational infrastructure. RAGFlow features a robust Go-native administration layer (`internal/admin/`) [internal/admin/router.go:24-33](), a recursive-descent CLI utility (`internal/cli/`) [internal/cli/parser.go:27-32](), secure sandboxed code execution for agent components, comprehensive system testing frameworks, and migration utilities.

For detailed documentation, refer to the respective child pages:
- [Admin Service, CLI and Admin UI](#11.1) — internal/admin service/handler/router, enterprise (_ee) variants, the ragflow-cli lexer/parser/command model, and the web admin pages for users, services and monitoring.
- [Sandbox Code Executor](#11.2) — internal/agent/sandbox providers (local, self-managed gVisor containers, Aliyun, E2B), the Code component integration, limits and security.
- [Testing Infrastructure](#11.3) — Go unit/integration tests, test/testcases REST API pytest suites, sdk/python tests, Playwright e2e, benchmarks, and how to run them against different backends.
- [Migration and Utility Tools](#11.4) — tools/: ES-to-OceanBase migration, firecrawl, canvas migration, component parity generator, chatgpt-on-wechat plugins, git hooks, install scripts, ragflow_deps and scripts/.

---

## Admin Service, CLI and Admin UI

The administrative infrastructure manages system-wide operations, multi-tenant boundaries, service health probes, and role-based access control.

*   **Go Admin Backend**: Implemented in `internal/admin/`, the admin service defines routing `Router` structures [internal/admin/router.go:24-33]() and request handlers `Handler` [internal/admin/handler.go:41-52]() that handle superuser authentication [internal/admin/handler.go:89-132]() and resource coordination. The `Service` struct [internal/admin/service.go:53-81]() encapsulates various DAO instances for interacting with the database.
*   **Enterprise Variants**: Enterprise-specific administration extensions are integrated via `SetupEERouter` and `RegisterEERouter` [internal/admin/router.go:37,125]() to provide additional functionality.
*   **RAGFlow CLI (`ragflow-cli`)**: Located in `internal/cli/`, the CLI uses a recursive-descent `Parser` [internal/cli/parser.go:27-32]() to translate SQL-like administration statements into authenticated HTTP requests across `AdminMode` and `APIMode` [internal/cli/cli_http.go:25-36](). The `Command` struct [internal/cli/types.go:20-23]() represents a parsed CLI command.
*   **Web Admin Pages**: The frontend interacts with backend endpoints to present control panels for user lifecycle management, service inspection, configuration overrides, and task queues.

For details, see [Admin Service, CLI and Admin UI](#11.1).

Sources:
- `internal/admin/router.go` [24-33](), [37](), [125]()
- `internal/admin/handler.go` [41-52](), [89-132]()
- `internal/admin/service.go` [53-81]()
- `internal/cli/cli_http.go` [25-36]()
- `internal/cli/parser.go` [27-32]()
- `internal/cli/types.go` [20-23]()

---

## Sandbox Code Executor

RAGFlow integrates isolated script execution environments to support the **Code** component within visual workflows and agent tool loops.

*   **Sandbox Providers**: The system supports multiple backend providers (local execution, containerized gVisor, Aliyun, and E2B) managed through `internal/agent/sandbox` [internal/admin/service.go:31]() and exposed via admin configuration endpoints [internal/admin/router.go:116-121]().
*   **Security and Limits**: Unsafe code supplied by agent nodes is constrained within ephemeral sandboxes to prevent unauthorized filesystem access, network queries, or resource exhaustion on the host server.

For details, see [Sandbox Code Executor](#11.2).

Sources:
- `internal/admin/router.go` [116-121]()
- `internal/admin/service.go` [31]()

---

## Testing Infrastructure

To maintain stability across polyglot storage backends and AI model providers, RAGFlow employs a multi-tiered testing suite.

*   **Backend Validation**: Go unit and integration tests verify DAO operations, service business logic, and server bootstrap phases.
*   **API and SDK Suites**: End-to-end Python pytest suites (`test/testcases`) and `sdk/python` tests validate REST contracts and client bindings against live servers.
*   **CLI Benchmarking**: The CLI infrastructure supports command iteration benchmarking [internal/cli/cli_http.go:58-59]() to measure throughput and latency under load.

For details, see [Testing Infrastructure](#11.3).

Sources:
- `internal/cli/cli_http.go` [58-59]()

---

## Migration and Utility Tools

Operational maintenance, schema migrations, and external data connectors are supported by dedicated utility packages under `tools/` and system scripts.

*   **Database and Engine Migrations**: Scripts manage data transitions between versions, such as Elasticsearch-to-OceanBase storage migrations and canvas schema upgrades.
*   **Install and Dependency Assets**: Install scripts, `ragflow_deps` packaging models, and CI workflows ensure reproducible builds and environment setups.

For details, see [Migration and Utility Tools](#11.4).

Sources:
- `internal/admin/router.go` [125-127]()

---

## System Interaction Diagrams

### Administrative Control Flow
This diagram illustrates how SQL-like admin CLI commands are tokenized, parsed, and dispatched to the Go backend services.

```mermaid
graph TD
    subgraph "CLI Layer"
        CLIExec["CLI.ExecuteCommand internal/cli/cli_http.go:25-36"]
        Parser["Parser.Parse internal/cli/parser.go:50-61"]
        Lexer["Lexer.NextToken internal/cli/lexer.go"]
        CmdAdmin["ExecuteAdminCommand internal/cli/cli_http.go:38-165"]
        AdminParser["Parser.parseAdminCommand internal/cli/parser.go:80-146"]
        AdminLoginCmd["parseAdminLoginUser internal/cli/admin_parser.go:26-60"]
        AdminLoginExec["LoginUserByCommand internal/cli/common_command.go:36-57"]
    end

    subgraph "Admin Backend"
        AdminRouter["admin.Router.Setup internal/admin/router.go:36-131"]
        AdminHandler["admin.Handler internal/admin/handler.go:41-52"]
        AdminService["admin.Service internal/admin/service.go:53-81"]
    end

    subgraph "Persistence"
        UserDAO["dao.UserDAO internal/admin/service.go:54"]
        DB[("MySQL/PostgreSQL")]
    end

    CLIExec --> Parser
    Parser --> Lexer
    Parser --> AdminParser
    AdminParser -- "e.g., LOGIN ADMIN 'email' PASSWORD 'pass'" --> AdminLoginCmd
    CLIExec --> CmdAdmin
    CmdAdmin -- "admin_login_user" --> AdminLoginExec
    AdminLoginExec -- "POST /admin/login" --> AdminRouter
    AdminRouter -- "Dispatches to /admin/login" --> AdminHandler
    AdminHandler -- "Calls Login" --> AdminService
    AdminService -- "Interacts with" --> UserDAO
    UserDAO -- "Persists/Retrieves" --> DB
```
Sources:
- `internal/cli/cli_http.go` [25-36](), [38-165]()
- `internal/cli/parser.go` [50-61](), [80-146]()
- `internal/cli/lexer.go`
- `internal/cli/admin_parser.go` [26-60]()
- `internal/cli/common_command.go` [36-57]()
- `internal/admin/router.go` [36-131]()
- `internal/admin/handler.go` [41-52]()
- `internal/admin/service.go` [53-81](), [54]()

### System Health and Monitoring Probes
This diagram maps administrative health and diagnostic probes to underlying infrastructure components.

```mermaid
graph LR
    subgraph "Admin Probes"
        Healthz["GET /healthz internal/admin/router.go:40"]
        AdminPing["GET /api/v1/admin/ping internal/admin/router.go:48"]
        PingStore["GET /admin/store internal/admin/router.go:108"]
        PingEngine["GET /admin/engine internal/admin/router.go:110"]
        PingQueue["GET /admin/queue/ internal/admin/router.go:102"]
        PingCache["GET /admin/cache internal/admin/router.go:109"]
    end

    subgraph "Infrastructure Entities"
        AdminHandler["admin.Handler internal/admin/handler.go:41-52"]
        HealthzSvc["service.GetComponentsHealthz internal/admin/handler.go:62"]
        Kvrocks["kvrocks.Get internal/admin/handler.go:28"]
        DocEngine["engine.DocEngine internal/admin/handler.go:27"]
        Storage["storage.Storage internal/admin/handler.go:31"]
    end

    Healthz --> AdminHandler
    AdminPing --> AdminHandler
    PingStore --> AdminHandler
    PingEngine --> AdminHandler
    PingQueue --> AdminHandler
    PingCache --> AdminHandler

    AdminHandler -- "Calls" --> HealthzSvc
    HealthzSvc --> Kvrocks
    HealthzSvc --> DocEngine
    HealthzSvc --> Storage
```
Sources:
- `internal/admin/router.go` [40](), [48](), [102](), [108](), [109](), [110]()
- `internal/admin/handler.go` [27](), [28](), [31](), [41-52](), [62]()

---

