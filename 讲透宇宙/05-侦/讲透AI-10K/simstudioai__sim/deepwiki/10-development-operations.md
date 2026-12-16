<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 10 Development & Operations · fetched 2026-11-19 -->

# Development & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/constitution.md](.claude/rules/constitution.md)
- [.claude/rules/emcn-components.md](.claude/rules/emcn-components.md)
- [.claude/rules/sim-components.md](.claude/rules/sim-components.md)
- [.claude/rules/sim-integrations.md](.claude/rules/sim-integrations.md)
- [.claude/rules/sim-queries.md](.claude/rules/sim-queries.md)
- [.claude/rules/sim-react-performance.md](.claude/rules/sim-react-performance.md)
- [.claude/rules/sim-settings-pages.md](.claude/rules/sim-settings-pages.md)
- [.claude/rules/sim-styling.md](.claude/rules/sim-styling.md)
- [.claude/rules/sim-url-state.md](.claude/rules/sim-url-state.md)
- [.cursor/rules/constitution.mdc](.cursor/rules/constitution.mdc)
- [.cursor/rules/emcn-components.mdc](.cursor/rules/emcn-components.mdc)
- [.cursor/rules/sim-components.mdc](.cursor/rules/sim-components.mdc)
- [.cursor/rules/sim-integrations.mdc](.cursor/rules/sim-integrations.mdc)
- [.cursor/rules/sim-queries.mdc](.cursor/rules/sim-queries.mdc)
- [.cursor/rules/sim-react-performance.mdc](.cursor/rules/sim-react-performance.mdc)
- [.cursor/rules/sim-settings-pages.mdc](.cursor/rules/sim-settings-pages.mdc)
- [.cursor/rules/sim-styling.mdc](.cursor/rules/sim-styling.mdc)
- [.cursor/rules/sim-url-state.mdc](.cursor/rules/sim-url-state.mdc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/companion-pr-check.yml](.github/workflows/companion-pr-check.yml)
- [.github/workflows/docs-embeddings.yml](.github/workflows/docs-embeddings.yml)
- [.github/workflows/migrations.yml](.github/workflows/migrations.yml)
- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/publish-python-sdk.yml](.github/workflows/publish-python-sdk.yml)
- [.github/workflows/publish-ts-sdk.yml](.github/workflows/publish-ts-sdk.yml)
- [.github/workflows/test-build.yml](.github/workflows/test-build.yml)
- [CLAUDE.md](CLAUDE.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/sim/next.config.ts](apps/sim/next.config.ts)
- [apps/sim/package.json](apps/sim/package.json)
- [bun.lock](bun.lock)
- [bunfig.toml](bunfig.toml)
- [docker/app.Dockerfile](docker/app.Dockerfile)
- [docker/db.Dockerfile](docker/db.Dockerfile)
- [docker/realtime.Dockerfile](docker/realtime.Dockerfile)
- [package.json](package.json)
- [packages/emcn/package.json](packages/emcn/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/sim-setup/package.json](packages/sim-setup/package.json)
- [packages/testing/package.json](packages/testing/package.json)
- [scripts/check-native-typecheck.ts](scripts/check-native-typecheck.ts)
- [scripts/check-utils-enforcement.test.ts](scripts/check-utils-enforcement.test.ts)
- [scripts/check-utils-enforcement.ts](scripts/check-utils-enforcement.ts)

</details>



This page provides a high-level overview guiding developers through the development lifecycle of Sim Studio, including setup, testing, CI/CD workflows, containerization, database migrations, and operational procedures. It serves as a parent page linking out to detailed child topics that cover these areas extensively. For runtime and environment configuration, see [Environment Variables](#9.1), and for deployment strategies, see [Deployment Options](#1.2).

---

## 1. Monorepo Architecture & Build System

Sim Studio is organized as a monorepo managed with `turbo` and `bun` workspaces. The root `package.json` defines the workspace packages and apps, splitting the codebase into deployable applications and reusable packages.

- **Applications** (in `apps/`) include:
  - `apps/sim` — The primary Next.js web application
  - `apps/realtime` — Socket.io server for real-time collaboration
  - `apps/docs` — Documentation site powered by Fumadocs and MDX
  - `apps/pii` — Python PII detection service
  - `apps/desktop` — Electron desktop application

- **Packages** (in `packages/`) provide shared utilities and libraries such as database access, logging, security, workflow persistence, etc.

The monorepo enables simultaneous development and code sharing, orchestrated using Turbo tasks and Bun workspaces.

```mermaid
graph TB
    Root["package.json"]

    subgraph "Apps"
        SimApp["apps/sim"]
        RealtimeApp["apps/realtime"]
        DocsApp["apps/docs"]
        PIIApp["apps/pii"]
        DesktopApp["apps/desktop"]
    end

    subgraph "Packages"
        DB["packages/db"]
        Logger["packages/logger"]
        Utils["packages/utils"]
        Audit["packages/audit"]
        Security["packages/security"]
    end

    Root -->|"turbo run dev"| SimApp
    Root -->|"turbo run dev"| RealtimeApp
    Root -->|"turbo run dev"| DocsApp

    SimApp -.->|"workspace:*"| DB
    SimApp -.->|"workspace:*"| Logger
    SimApp -.->|"workspace:*"| Utils
    RealtimeApp -.->|"workspace:*"| DB
    RealtimeApp -.->|"workspace:*"| Audit
    
    DB -.->|"workspace:*"| Logger
    DB -.->|"workspace:*"| Utils
```

**Sources:**  
[package.json:7-10](), [apps/sim/package.json:10-36](), [bun.lock:4-136](), [apps/realtime/package.json:52]()

---

## 2. Development & Operational Commands

Development workflows use `turbo` and `bun` scripts for consistency across packages and apps.

| Command                      | Purpose                              | Notes                                   |
|-----------------------------|------------------------------------|-----------------------------------------|
| `bun run dev`               | Starts all apps in development mode | Runs `turbo run dev`                     |
| `bun run dev:full`          | Concurrent run of main & realtime   | Uses `concurrently` for parallelism     |
| `bun run build`             | Builds production artifacts         | Runs `turbo run build`                   |
| `bun run test`              | Runs tests suite (unit & integration) | Includes vitest tests                    |
| `bun run lint:check`        | Checks code style and linting       | Using Biome linter                       |
| `bun run check:boundaries`  | Verifies module import boundaries   | Enforces monorepo architectural rules   |

These commands run locally as well as in CI environments, promoting consistency.

For detailed development setup and environment configuration, see [Development Setup](#10.1).

**Sources:**  
[package.json:11-98](), [apps/sim/package.json:11-36]()

---

## 3. Build System & Containerization

The core web app (`apps/sim`) uses Next.js 16 with Turbopack for fast builds and better caching. It builds a standalone server output suitable for container deployment [apps/sim/next.config.ts:92-94]().

The Docker build for the app image is a multi-stage process:

- Installs Node.js 24 (required for native module `isolated-vm`) and other runtime dependencies.
- Separates native toolchain into a build stage to minimize final image size.
- Uses Turbo prune to only install dependencies needed by the app.
- Builds the app with Next.js and bundles a bootstrap for pre-start secret loading.
- Creates a non-root user for security and copies built artifacts into the runtime image.

There are separate Dockerfiles for:

- **App** (`docker/app.Dockerfile`) — for the Next.js app and runtime dependencies.
- **Database tooling** (`docker/db.Dockerfile`) — setting up migration environments.
- **Realtime server** (`docker/realtime.Dockerfile`) — for Socket.io collaboration server on Alpine base.

```mermaid
graph TD
    CIWorkflow["GitHub Actions CI (.github/workflows/ci.yml)"] --> TestBuild["Test and Build (.github/workflows/test-build.yml)"]
    TestBuild --> Migrations["Database Migrations (.github/workflows/migrations.yml)"]
    Migrations --> AppDocker["App Dockerfile (docker/app.Dockerfile)"]
    Migrations --> RealtimeDocker["Realtime Dockerfile (docker/realtime.Dockerfile)"]
    Migrations --> DbDocker["DB Dockerfile (docker/db.Dockerfile)"]
```

**Sources:**  
[apps/sim/next.config.ts:1-175](), [docker/app.Dockerfile:1-149](), [docker/db.Dockerfile:1-61](), [docker/realtime.Dockerfile:1-51]()

---

## 4. CI/CD Pipeline & Database Migrations

Sim Studio uses GitHub Actions to automate builds, testing, database migrations, and deployment promotion.

- The **Test and Build** workflow provisions PostgreSQL with `pgvector` and Redis containers to run integration tests for both database and app [`.github/workflows/test-build.yml:1-175`]().

- Migrations are applied via Drizzle ORM migration scripts with strict environment-based secret injection to isolate staging, production, and development environments. The migrations workflow supports schema push for dev and versioned migrations for staging/production [`.github/workflows/migrations.yml:1-82`]().

- Additional CI jobs detect version releases by commit tag prefixes and conditionally build desktop Electron releases on changed paths.

For Husky git hooks, boundary checks, API validation, and full deployment automation details, see [CI/CD Pipeline](#10.2).

For full migration workflow details, see [Database Migrations](#10.5).

**Sources:**  
[.github/workflows/ci.yml:1-161](), [.github/workflows/test-build.yml:1-175](), [.github/workflows/migrations.yml:1-82]()

---

## 5. Testing Strategy & Documentation System

Testing is integral to the development workflow:

- **Vitest** is the test framework configured for unit, integration, and end-to-end tests [apps/sim/package.json:23-26]().
- Mocks and test factories for database and Redis allow isolated and reliable tests.
- Linting, type-checking, and coverage runs are enforced pre-commit and in CI.
- The documentation site in `apps/docs` uses Fumadocs with MDX integration to generate content and API docs [apps/docs/package.json:1-53]().

For detailed guidance on tests, mocks, and best practices, see [Testing Strategy](#10.4).

For the documentation system architecture and generation, see [Documentation System](#10.7).

**Sources:**  
[apps/sim/package.json:23-26](), [apps/docs/package.json:1-53](), [package.json:17]()

---

## 6. SDKs, AI Assistant Rules, CLI, and Desktop Application

- **SDKs and CLI**: TypeScript and Python SDKs, along with CLI tooling (`sim-cli`, `sim-setup` packages), enable scripting and programmatic workflow execution with streaming support [package.json:32-35]().

- **AI Coding Assistant Rules & Scripts**: Directories `.agents/`, `.claude/`, and `.cursor/` contain declarative rules and skill definitions for code generation automation including block, connector, integration, and trigger additions. Scripts enforce coding standards and synchronize contracts [bun.lock:43-81]().

- **Desktop Application**: The Electron desktop app (`apps/desktop`) wraps the hosted web app and utilizes native IPC channels exposed via the `desktop-bridge` package. It provides auto-update mechanisms and login handoff to the hosted service, enhancing user experience [bun.lock:46-84]().

For in-depth information, see [SDKs & CLI](#10.8), [AI Coding Assistant Rules & Scripts](#10.9), and [Desktop Application](#10.10).

**Sources:**  
[package.json:32-35](), [bun.lock:46-84]()

---

## Development & Operations Child Pages

For detailed, technical instructions and in-depth explanations, consult the following child pages:

- [Development Setup](#10.1) — Local development with Bun, environment configuration, and running services.
- [CI/CD Pipeline](#10.2) — GitHub Actions workflows, Husky hooks, boundary check scripts, deployment automation.
- [Docker & Containerization](#10.3) — Docker Compose features, multi-stage builds, resource requirements, pii service image.
- [Testing Strategy](#10.4) — Vitest configuration, @sim/testing mocks, database/redis mocks, and testing best practices.
- [Database Migrations](#10.5) — Migration scripts, Drizzle ORM migration handling, and schema evolution.
- [Email & Notifications](#10.6) — React Email templates, rendering helpers, branding, lifecycle and billing notification jobs.
- [Documentation System](#10.7) — Docs application structure, Fumadocs integration, content organization.
- [SDKs & CLI](#10.8) — TypeScript/Python SDKs, sim-cli and sim-setup packages: installation and usage.
- [AI Coding Assistant Rules & Scripts](#10.9) — Agent/Claude/Cursor skills, architecture rules, quality enforcement scripts.
- [Desktop Application](#10.10) — Electron app modules, IPC, auto-updater, login handoff mechanisms.
- [Realtime Server & Observability](#10.11) — Socket.io server, DB operations, file document storage, OpenTelemetry, PostHog analytics.

---

## Diagram: Mapping Natural Language Components to Code Entities

```mermaid
graph LR
    NL_SimStudio["Sim Studio Platform"]
    NL_Development["Development Setup & Commands"]
    NL_CICD["CI/CD Pipeline & Automation"]
    NL_Container["Docker & Containerization"]
    NL_Testing["Testing & Quality Assurance"]
    NL_Migrations["Database Migrations"]
    NL_SDKandCLI["SDKs & CLI Tools"]
    NL_AI_Assistant["AI Assistant Rules & Scripts"]
    NL_Desktop_App["Desktop Application"]
    NL_RealtimeObs["Realtime Server & Observability"]

    CE_PackageJson["package.json"]
    CE_BunLock["bun.lock"]
    CE_NextConfig["apps/sim/next.config.ts"]
    CE_AppDocker["docker/app.Dockerfile"]
    CE_RealtimeDocker["docker/realtime.Dockerfile"]
    CE_TestBuildWorkflow[".github/workflows/test-build.yml"]
    CE_CIWorkflow[".github/workflows/ci.yml"]
    CE_MigrationsWorkflow[".github/workflows/migrations.yml"]
    CE_SimPackageJson["apps/sim/package.json"]
    CE_DocsPackageJson["apps/docs/package.json"]
    CE_AgentsDir[".agents/, .claude/, .cursor/"]
    CE_DesktopApp["apps/desktop/"]
    CE_DesktopBridge["packages/desktop-bridge/"]

    NL_Development --> CE_PackageJson
    NL_Development --> CE_BunLock
    NL_Development --> CE_SimPackageJson

    NL_CICD --> CE_CIWorkflow
    NL_CICD --> CE_TestBuildWorkflow
    NL_CICD --> CE_MigrationsWorkflow

    NL_Container --> CE_AppDocker
    NL_Container --> CE_RealtimeDocker
    NL_Container --> CE_NextConfig

    NL_Testing --> CE_SimPackageJson
    NL_Testing --> CE_DocsPackageJson

    NL_Migrations --> CE_MigrationsWorkflow

    NL_SDKandCLI --> CE_PackageJson

    NL_AI_Assistant --> CE_AgentsDir

    NL_Desktop_App --> CE_DesktopApp
    NL_Desktop_App --> CE_DesktopBridge

    NL_RealtimeObs --> CE_RealtimeDocker
```

---

## Diagram: CI/CD Flow Integration with Code Entities

```mermaid
flowchart TD
    PR["Pull Request / Push"]
    CI["GitHub Actions CI (.github/workflows/ci.yml)"]
    TestBuild["Test and Build Workflow (.github/workflows/test-build.yml)"]
    Migrate["DB Migration Workflow (.github/workflows/migrations.yml)"]
    ImageBuild["Docker Image Builds (docker/*.Dockerfile)"]
    Deploy["Deployment / Promotion"]

    PR --> CI
    CI --> TestBuild
    TestBuild --> Migrate
    Migrate --> ImageBuild
    ImageBuild --> Deploy
```

---

**Sources:**  
[package.json:7-98](), [apps/sim/package.json:10-36](), [apps/sim/next.config.ts:1-175](), [docker/app.Dockerfile:1-149](), [docker/realtime.Dockerfile:1-51](), [.github/workflows/ci.yml:1-161](), [.github/workflows/test-build.yml:1-175](), [.github/workflows/migrations.yml:1-82](), [apps/docs/package.json:1-53](), [bun.lock:4-136](), [bun.lock:46-84]()

---

