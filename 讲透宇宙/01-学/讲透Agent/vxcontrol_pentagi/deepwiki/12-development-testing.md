<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 12 Development & Testing · fetched 2026-11-13 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)
- [docker-compose.e2e.yml](docker-compose.e2e.yml)
- [frontend/docs/e2e.md](frontend/docs/e2e.md)
- [licenses/README.md](licenses/README.md)
- [scripts/generate-licenses.sh](scripts/generate-licenses.sh)

</details>



This page provides a high-level guide for developers working on PentAGI, covering the dual-stack development architecture, integrated debugging workflows, backend/frontend testing tools, CI/CD pipelines, and contribution workflows.

## Development Environment Setup

Local development requires Go 1.24, Node.js 23, and a running PostgreSQL instance [backend/cmd/pentagi/main.go:120-123](). VS Code is the recommended IDE, utilizing provided launch configurations to manage service lifecycles and debugging sessions. The backend is managed via Go modules, while the frontend uses `pnpm` [frontend/docs/e2e.md:14-17]().

For VSCode launch configurations, running local development without Docker, hot reloading, and live debugging, see **[Development Environment Setup (#12.1)]()**.

### Integrated Development Stack

```mermaid
graph TB
    subgraph "VS Code Workspace"
        Launch["launch.json"]
        Env[".env"]
    end
    
    subgraph "Frontend Stack (Node.js 23)"
        Vite["Vite Dev Server"]
        TS["TypeScript"]
        Apollo["Apollo Client"]
    end
    
    subgraph "Backend Stack (Go 1.24)"
        Gin["Gin Gonic Router"]
        GQLGen["gqlgen Schema Gen"]
        GORM["GORM + lib/pq"]
        OTEL["NewTelemetryClient"]
    end
    
    Launch --> Vite
    Launch --> Gin
    
    Vite -.-> Apollo
    Apollo -- "GraphQL" --> Gin
    Gin -.-> GQLGen
    Gin --> GORM
    Gin -.-> OTEL

    style Launch stroke-dasharray: 5 5
    style OTEL stroke-width:2px
```
Sources: [backend/cmd/pentagi/main.go:28-37](), [backend/pkg/observability/otelclient.go:98-114]()

---

## Backend Testing Tools & Framework

PentAGI includes specialized CLI test utilities located in `backend/cmd/` (`ftester`, `etester`, `ctester`) to validate AI agent behavior, database schemas, and embedding stores [backend/cmd/etester/main.go:30-156](), [backend/cmd/ftester/main.go:30-169](). Go unit tests are organized alongside packages to verify service logic.

For details on `ftester` (function testing), `etester` (embedding testing), `ctester` (provider testing), and benchmark reports, see **[Backend Testing Tools & Framework (#12.2)]()**.

### Backend Testing Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCmd["'Run embedding test'"]
        AgentExec["'Execute tool call'"]
    end

    subgraph "Code Entity Space (Backend Tools)"
        ETesterMain["backend/cmd/etester/main.go"]
        FTesterMain["backend/cmd/ftester/main.go"]
        DBSetup["backend/pkg/database/tenant.go"]
        Embedder["backend/pkg/providers/embeddings/"]
    end

    UserCmd --> ETesterMain
    ETesterMain --> DBSetup
    ETesterMain --> Embedder

    AgentExec --> FTesterMain
    FTesterMain --> DBSetup

    style ETesterMain stroke-width:2px
    style FTesterMain stroke-width:2px
    style DBSetup stroke-width:2px
```
Sources: [backend/cmd/etester/main.go:30-116](), [backend/cmd/ftester/main.go:30-150]()

---

## Frontend E2E Testing (Playwright)

The frontend test suite uses Playwright to run end-to-end scenarios across different tiers (mock, local stack, and live stand) [frontend/docs/e2e.md:28-56](). The default tier runs fully offline against network mocks, enabling rapid validation without external keys.

For configuration tiers, route manifests, GraphQL/WS mock cassettes, mock-LLM servers, and visual snapshots, see **[Frontend E2E Testing (Playwright) (#12.3)]()**.

### Frontend Testing Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        UIRender["'Render settings page'"]
        A11yCheck["'Verify accessibility'"]
    end

    subgraph "Code Entity Space (Frontend E2E)"
        PlaywrightConfig["frontend/e2e/playwright.config.ts"]
        LocalScript["frontend/e2e/tools/run-local-tier.sh"]
        ComposeE2E["docker-compose.e2e.yml"]
    end

    UIRender --> PlaywrightConfig
    PlaywrightConfig --> LocalScript
    LocalScript --> ComposeE2E

    style PlaywrightConfig stroke-width:2px
    style LocalScript stroke-width:2px
    style ComposeE2E stroke-width:2px
```
Sources: [frontend/docs/e2e.md:28-63](), [docker-compose.e2e.yml:1-89]()

---

## CI/CD Pipeline

Automated workflows in GitHub Actions handle continuous integration, testing, cross-platform builds, and Docker image publishing (`vxcontrol/pentagi`) [CONTRIBUTING.md:55-64](). The pipeline enforces strict license checks and vulnerability scans using `osv-scanner` [CONTRIBUTING.md:41-45]().

For detailed workflows (`ci`, `e2e`, `e2e-report`, `e2e-stand`), release automation, and license generation scripts, see **[CI/CD Pipeline (#12.4)]()**.

---

## Contributing Guide

Contributions follow strict coding and license compliance guidelines [CONTRIBUTING.md:1-25](). All new dependencies must use MIT-compatible licenses, and contributors are required to update dependency manifests and run license generation scripts prior to pull request submission [CONTRIBUTING.md:26-39]().

For code style rules, pull request workflows, and the `proposals/` directory guidelines, see **[Contributing Guide (#12.5)]()**.

---
**Sources:**
- [frontend/docs/e2e.md:1-111]()
- [backend/cmd/pentagi/main.go:1-197]()
- [backend/pkg/observability/otelclient_test.go:1-108]()
- [CLAUDE.md:1-63]()
- [backend/pkg/observability/otelclient.go:1-210]()
- [.gitignore:1-46]()
- [backend/cmd/etester/main.go:1-156]()
- [docker-compose.e2e.yml:1-89]()
- [backend/docs/database.md:1-129]()
- [backend/cmd/ftester/main.go:1-169]()
- [CONTRIBUTING.md:1-74]()
- [backend/cmd/installer/processor/pg.go:1-184]()

---

