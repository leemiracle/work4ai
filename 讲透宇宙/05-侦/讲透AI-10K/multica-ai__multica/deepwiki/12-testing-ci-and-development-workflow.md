<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 12 Testing, CI and Development Workflow · fetched 2026-11-19 -->

# Testing, CI and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/RELEASING.md](.github/RELEASING.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-smoke.yml](.github/workflows/desktop-smoke.yml)
- [.github/workflows/openclaw-config-smoke.yml](.github/workflows/openclaw-config-smoke.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/docs/content/docs/developers/contributing.ja.mdx](apps/docs/content/docs/developers/contributing.ja.mdx)
- [apps/docs/content/docs/developers/contributing.ko.mdx](apps/docs/content/docs/developers/contributing.ko.mdx)
- [apps/docs/content/docs/developers/contributing.mdx](apps/docs/content/docs/developers/contributing.mdx)
- [apps/docs/content/docs/developers/contributing.zh.mdx](apps/docs/content/docs/developers/contributing.zh.mdx)
- [apps/docs/content/docs/developers/conventions.ja.mdx](apps/docs/content/docs/developers/conventions.ja.mdx)
- [apps/docs/content/docs/developers/conventions.ko.mdx](apps/docs/content/docs/developers/conventions.ko.mdx)
- [apps/docs/content/docs/developers/conventions.mdx](apps/docs/content/docs/developers/conventions.mdx)
- [apps/docs/content/docs/developers/conventions.zh.mdx](apps/docs/content/docs/developers/conventions.zh.mdx)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [apps/mobile/CLAUDE.md](apps/mobile/CLAUDE.md)
- [apps/mobile/docs/markdown-rendering-adr.md](apps/mobile/docs/markdown-rendering-adr.md)
- [apps/mobile/lib/markdown/code-block.tsx](apps/mobile/lib/markdown/code-block.tsx)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/scripts/ios-run.sh](apps/mobile/scripts/ios-run.sh)
- [apps/mobile/scripts/ios-run.test.sh](apps/mobile/scripts/ios-run.test.sh)
- [apps/mobile/vitest.config.ts](apps/mobile/vitest.config.ts)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev.sh](scripts/dev.sh)

</details>





Multica employs a multi-layered testing strategy, automated CI verification via GitHub Actions, and a structured release pipeline that spans the Go backend, TypeScript monorepo packages and apps, the Next.js web frontend, and the agent daemon. This page provides a high-level overview of testing and continuous integration, plus an outline of the local development workflow. For detailed technical guidance, see the child pages:
- Backend Testing: [Backend Testing (Go)](#12.1)
- Frontend Testing: [Frontend Testing (Vitest and Playwright E2E)](#12.2)
- CI/CD and Release Pipeline: [CI/CD and Release Pipeline](#12.3)

---

## Testing Strategy Overview

Multica’s verification pipeline validates the system through three integrated layers:

1. **Backend Logic Testing:**  
   Written in Go, this layer includes unit tests and integration tests of HTTP handlers, database query correctness (via `sqlc`), real-time event broadcasting through `events.Bus` and the `realtime.Hub`, and middleware behaviors like rate limiting.

2. **Frontend Unit and Integration Testing:**  
   Using Vitest with `jsdom`, tests cover TypeScript packages spanning API clients (`@multica/core`), UI components (`@multica/views`, `@multica/ui`), and client stores with state management and synchronization.

3. **End-to-End (E2E) and Performance Testing:**  
   Playwright tests simulate user flows against the full stack by driving the Next.js frontend with the Go backend API. Performance benchmarking on UI interactions is conducted in dedicated Playwright test suites under `e2e/perf`.

This layered approach ensures robustness and helps catch regressions at various system boundaries.

Sources: [.github/workflows/ci.yml:1-163](), [Makefile:72-75](), [README.md:1-100]()

---

## Backend Testing (Go)

The Go backend is verified using integration and unit tests that run against dedicated test databases. Tests cover the HTTP handler layer, SQL query correctness, real-time WebSocket hub functionalities, and critical middleware components such as rate limiters and authentication guards.

Test fixtures prepare isolated PostgreSQL schemas per test run, inserting seed data as needed for users, workspaces, agents, and runtimes. The `integration_test.go` and `handler_test.go` files contain the core test harnesses orchestrating this lifecycle.

The lifecycle of backend test fixtures can be summarized as follows:

```mermaid
graph TD
    subgraph "Test_Setup_and_Teardown"
        TM["integration_test.go:TestMain"]
        Setup["setupHandlerTestFixture"]
        Cleanup["cleanupHandlerTestFixture"]
    end

    subgraph "Database_Entities"
        Pool["pgxpool.Pool"]
        U["Table: user"]
        W["Table: workspace"]
        R["Table: agent_runtime"]
        A["Table: agent"]
    end
    
    subgraph "Core_System_Components"
        H["handler.Handler"]
        Hub["realtime.Hub"]
        Bus["events.Bus"]
        RL["NewMemoryWebhookRateLimiter"]
    end

    TM -->|"1. Initializes DB Pool"| Pool
    TM -->|"2. Creates realtime Hub"| Hub
    TM -->|"3. Creates events Bus"| Bus
    TM -->|"4. Configures RateLimiter"| RL
    RL -->|"5. Injects into"| H
    TM -->|"6. Calls Setup Fixture"| Setup
    Setup -->|"7-10. Inserts seed data"| U & W & R & A
    TM -->|"11. Runs tests with Go `testing.T`"| Assertions["Assertions/Checks"]
    TM -->|"12. Performs Cleanup"| Cleanup
```

The test suite supports race detector builds and includes script wrappers like `check.sh` and `test-go.sh` to enforce consistent test runs and environment setup. A CLI guard protects against accidental execution on production data.

For a full technical deep dive into backend testing, test utilities, race-enabled suites and CLI guards, see [Backend Testing (Go)](#12.1).

Sources: [server/internal/handler/handler_test.go:44-168](), [server/cmd/server/integration_test.go:43-155](), [.github/workflows/ci.yml:66-88]()

---

## Frontend Testing (Vitest and Playwright E2E)

Frontend tests are structured into two main categories:

- **Vitest Unit and Integration Tests:**  
  Running in headless mode with a `jsdom` DOM environment, Vitest tests cover API client logic, UI primitives, shared React components, and Zustand stores. Tests span the monorepo's packages like `@multica/core`, `@multica/views`, and UI-related packages.

- **Playwright E2E Tests:**  
  These test suites simulate real user interactions on the Next.js web application interfacing with the live backend API, verifying flows such as authentication, issue management, and agent interactions. The Playwright suite also houses specialized performance tests under `e2e/perf`, using scripts to measure UI responsiveness and benchmark against baselines.

```mermaid
graph LR
  Vitest["Vitest (jsdom) Unit + Integration Tests"]
  E2E["Playwright E2E & Perf Tests"]
  CorePackages["@multica/core + @multica/views + @multica/ui"]
  WebApp["Next.js Web App"]
  Backend["Go Backend API"]
  
  Vitest --> CorePackages
  E2E --> WebApp --> Backend
  E2E --> PerfSuite["Perf Suite (e2e/perf)"]
```

For comprehensive details on the Vitest configurations, Playwright fixtures, helpers, specs, and the performance measurement workflow, see [Frontend Testing (Vitest and Playwright E2E)](#12.2).

Sources: [.github/workflows/ci.yml:100-147](), [CONTRIBUTING.md:40-49](), [AGENTS.md:40-47]()

---

## CI/CD and Release Pipeline

Continuous integration is orchestrated through GitHub Actions workflows (`.github/workflows/ci.yml`) that implement file path-based filtering to optimize job execution and resource usage. The workflow dynamically decides which jobs to run based on code changes in backend, frontend, runtime, SQL generation, and scripts. This approach minimizes CI run times and resource consumption.

Key jobs include:
- `sqlc-check` verifying SQL generation consistency.
- `frontend-build` performing builds, type checks, and linting.
- `frontend-test` running frontend unit tests.
- `verify` running Go tests with race detector.
- Release pipeline triggered on version tags, invoking GoReleaser, Docker image multi-arch builds, and publishing artifacts.

```mermaid
graph TD
    subgraph "GitHub_Actions_CI_Workflow"
        Push["Trigger: push / pull_request"]
        FileFilter["dorny/paths-filter in changes job"]
        Decision["scripts/ci-scope.mjs 'decide' step"]
    end

    subgraph "Conditional_CI_Jobs"
        SQLC["sqlc-check (SQL gen validation)"]
        FBuild["frontend-build (build, lint)"]
        FTest["frontend-test (Vitest)"]
        GoTest["verify (Go test --race)"]
    end

    Push --> FileFilter
    FileFilter --> Decision
    Decision -->|sqlc=true| SQLC
    Decision -->|frontend=true| FBuild
    Decision -->|frontend=true| FTest
    Decision -->|backend=true| GoTest
```

For full CI/CD details including workflows, quality checks, openclaw smoke tests, GoReleaser config, multi-arch Dockerfile builds, Vercel deployment config, and asset publishing for CLI and Desktop, see [CI/CD and Release Pipeline](#12.3).

Sources: [.github/workflows/ci.yml:1-182](), [.github/workflows/release.yml:1-198](), [.goreleaser.yml:1-91]()

---

## Development Workflow

Multica standardizes local development using a comprehensive Makefile [Makefile:1-78]() combined with environment file conventions to isolate environments effectively.

- **Environment Files:**  
  The main Git checkout uses `.env`, while accompanying Git worktrees use `.env.worktree`. Each environment points to a unique PostgreSQL schema and ports to avoid collisions.

- **Makefile Targets:**  
  - `make dev` orchestrates a one-step setup for first-time contributors: it checks prerequisites, installs dependencies via `pnpm`, ensures the shared PostgreSQL container is running, runs database migrations, and starts backend + frontend processes.  
  - `make up`, `make status`, `make down`, and `make destroy` manage lifecycle operations for different dev environments while preserving or resetting state.  
  - Worktrees maintain isolated database instances via unique `POSTGRES_DB` names computed from the worktree path to ensure parallel development without interference.

This workflow balances simplicity and isolation without requiring multiple Docker Compose instances, relying instead on database-level schema isolation.

```mermaid
graph TD
    subgraph "Development_Workflow"
      Main["Main Checkout (.env)"]
      Worktree["Git Worktree (.env.worktree)"]
      PostgreSQL["Local PostgreSQL Container"]
      DB_Main["DB schema: multica"]
      DB_Worktree["DB schema: multica_<feature_branch>"]
      Ports_Main["Ports 8080, 3000, ..."]
      Ports_Worktree["Dynamic ports per worktree"]
      Make["Makefile Targets"]
      Setup["make dev / make setup-*"]
      Start["make up / start-*"]
      Stop["make down / stop-*"]
      Inspect["make status / make list / make gc"]
    end

    Main --> DB_Main
    Worktree --> DB_Worktree
    DB_Main & DB_Worktree --> PostgreSQL
    Main --> Ports_Main
    Worktree --> Ports_Worktree

    Make --> Setup --> DB_Main & DB_Worktree
    Make --> Start --> Ports_Main & Ports_Worktree
    Make --> Stop
    Make --> Inspect
```

For detailed contribution guidelines, environment setup commands, and sandboxing policies, see the [Contributing Guide](CONTRIBUTING.md) and child pages listed above.

Sources: [Makefile:1-141](), [CONTRIBUTING.md:1-213]()

---

This high-level view outlines how Multica integrates testing, CI, and dev workflows to maintain quality and developer productivity. The child pages will provide the in-depth technical details for each area.

---

