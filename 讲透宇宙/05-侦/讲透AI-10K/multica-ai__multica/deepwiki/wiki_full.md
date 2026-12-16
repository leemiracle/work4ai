# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/RELEASING.md](.github/RELEASING.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-smoke.yml](.github/workflows/desktop-smoke.yml)
- [.github/workflows/openclaw-config-smoke.yml](.github/workflows/openclaw-config-smoke.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/desktop/.env.staging](apps/desktop/.env.staging)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [apps/mobile/.env.staging](apps/mobile/.env.staging)
- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [package.json](package.json)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/markdown/Markdown.tsx](packages/ui/markdown/Markdown.tsx)
- [packages/ui/markdown/index.ts](packages/ui/markdown/index.ts)
- [packages/ui/markdown/linkify.ts](packages/ui/markdown/linkify.ts)
- [packages/ui/markdown/markdown.css](packages/ui/markdown/markdown.css)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [packages/views/editor/bubble-menu.tsx](packages/views/editor/bubble-menu.tsx)
- [packages/views/editor/extensions/index.ts](packages/views/editor/extensions/index.ts)
- [packages/views/editor/readonly-content.test.tsx](packages/views/editor/readonly-content.test.tsx)
- [packages/views/editor/readonly-content.tsx](packages/views/editor/readonly-content.tsx)
- [packages/views/editor/styles/prose.css](packages/views/editor/styles/prose.css)
- [packages/views/editor/utils/preprocess-links.test.ts](packages/views/editor/utils/preprocess-links.test.ts)
- [packages/views/editor/utils/preprocess.ts](packages/views/editor/utils/preprocess.ts)
- [packages/views/package.json](packages/views/package.json)
- [packages/views/rich-content/rich-table.tsx](packages/views/rich-content/rich-table.tsx)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev.sh](scripts/dev.sh)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



Multica is an open-source, AI-native project management platform designed to treat AI coding agents as first-class team members, much like human collaborators on platforms such as Linear. It allows users to assign issues to AI agents who autonomously pick up work, report progress, raise blockers, and collaborate within a shared workspace. The platform integrates multiple agent CLIs running locally on user machines, orchestrated by a dedicated agent daemon, ensuring code and sensitive data remain secure and local [README.md:13-16](), [README.md:51-74]().

For installation prerequisites, environment configuration, and containerized deployment, see [Quick Start and Self-Hosting](#1.1).

---

## High-Level Architecture

Multica adopts a multi-tier, multi-tenant architecture designed around a Go backend service, a pnpm/Turbo monorepo of TypeScript applications and shared packages, a PostgreSQL persistence tier, and a local agent daemon.

- **Go Backend**  
  The backend is a single Go binary that serves REST APIs and WebSocket connections. It uses the Chi router for HTTP routing, handles authentication, workspace management, task orchestration, and real-time event broadcasting. The backend also encapsulates workspace-scoped multi-tenancy and enforces security and permission checks [SELF_HOSTING.md:7-13](), [server/cmd/server/router.go:13-17]().

- **TypeScript Monorepo**  
  The frontend clients and shared libraries live in a pnpm monorepo structured with Turbo. The `apps/` directory contains the Next.js web app, Electron-based desktop app, Expo mobile app, documentation app, and an experimental UI playground app. The `packages/` directory holds shared TypeScript packages such as `@multica/core` (data layer, API client), `@multica/views` (React UI components and pages), `@multica/ui` (design primitives), and plugin SDKs [package.json:1-36](), [packages/views/package.json:1-66]().

- **PostgreSQL Database**  
  Multica leverages PostgreSQL as the primary persistence layer, including the `pgvector` extension to support vector search used for intelligent issue matching and recommendations. The schema is accessed via `sqlc`-generated queries for type-safe SQL interaction [SELF_HOSTING.md:11](), [server/pkg/db/queries]().

- **Local Agent Daemon**  
  Each human user who runs AI agents locally installs the `multica` CLI and runs a persistent agent daemon on their machine. This daemon detects installed AI CLIs (e.g., Claude Code, Codex, Cursor, Kimi), manages leases on tasks from the backend, executes tasks with isolation and logs progress, and streams updates back to the server. This design enforces that code never leaves the local machine and supports distributed AI workloads [README.md:59-74](), [SELF_HOSTING.md:13]().

### Natural Language Components and Their Code Entities

```mermaid
graph TD
  subgraph "ClientSpace [apps/web/, packages/core/]"
    UI["Next.js App & React Views\n(@multica/views)"]
    ApiClient["REST API Client\n(packages/core/api/client.ts)"]
    WSClient["WebSocket Client\n(packages/core/api/ws-client.ts)"]
  end

  subgraph "ServerSpace [server/]"
    Router["Chi Router\n(server/cmd/server/router.go)"]
    Handler["API Handlers\n(server/internal/handler/handler.go)"]
    Queries["SQLC Queries\n(server/pkg/db/generated/)"]
    Hub["Real-time WebSocket Hub\n(server/internal/realtime/)"]
  end

  subgraph "DaemonSpace [local machine]"
    Daemon["Agent Daemon CLI\n(server/internal/daemon/)"]
    ExecEnv["Agent Executor\n(server/pkg/agent/)"]
  end

  UI --> ApiClient
  ApiClient -- "HTTP REST" --> Router
  Router --> Handler
  Handler --> Queries
  Handler --> Hub
  Hub -- "WSEventType Protocol" --> WSClient
  WSClient -- "Sync TanStack Query Cache" --> UI

  Daemon -- "Polls Tasks" --> Router
  Router --> Handler
  Daemon --> ExecEnv
```

Sources: [README.md:51-91](), [server/cmd/server/router.go:13-188](), [package.json:1-36](), [SELF_HOSTING.md:5-14](), [packages/core/api/client.ts:1-233]()

---

## System Tier Details

The Multica platform decomposes into logical tiers that serve different roles:

### 1. Backend & Data Layer
- Written in Go.
- Uses Chi for routing HTTP and WebSocket routes [server/cmd/server/router.go:15-16]().
- Implements middleware for authentication, authorization, and workspace isolation.
- Uses `sqlc` to generate type-safe database queries and migration history is maintained comprehensively.
- Supports real-time synchronization through a WebSocket hub managing workspace-scoped rooms.
  
### 2. Client Applications
- Built in TypeScript with shared React components (`@multica/views`) [pnpm-lock.yaml:185-193]().
- Main client is a Next.js web app serving rich UI and internationalized content.
- Desktop clients built with Electron using the same React views and share the data layer [pnpm-lock.yaml:185-193]().
- Mobile app implemented in Expo/React Native with its own data layer but shares types and APIs with web/desktop.

### 3. Agent & Daemon Infrastructure
- Integrates AI agent CLIs (Claude Code, Codex, Cursor, Kimi, etc.) [README.md:68-74]().
- A local daemon process manages task claiming, execution, and runtime isolation on developer workstations or cloud VMs.
- Daemon reports progress, logs, and outcomes back to the backend via the WebSocket events.
- Supports skills, triggers, task lifecycle management, and autoscaling workflows via autopilots.

For comprehensive coverage of the tiers, multi-tenant models, and communication flows, see [System Architecture](#1.2). For the monorepo layout patterns and shared package usage, see [Monorepo Layout and Shared Packages](#1.3).

---

## Child Pages

- **[Quick Start and Self-Hosting](#1.1)**  
  Covers installation prerequisites, `.env.example`, Makefile targets, Docker Compose self-host YAML, worktree development workflows, Helm deployment, and install scripts (shell and PowerShell).

- **[System Architecture](#1.2)**  
  Provides a deep dive into the server and client tiers, Go backend routing, sqlc query handling, the real-time Hub and WebSocket protocol, multi-tenant workspace isolation and validation, and agent daemon integration.

- **[Monorepo Layout and Shared Packages](#1.3)**  
  Documents the pnpm and Turbo monorepo structure, the composition and layering of `apps/` and `packages/` directories, shared TypeScript package exports, dependency pinning, importing rules, and the universal views/core/ui layering pattern applied to all client apps.

---

Sources:  
[README.md:13-74,51-91](),  
[SELF_HOSTING.md:5-14](),  
[package.json:1-36](),  
[server/cmd/server/router.go:13-188](),  
[pnpm-lock.yaml:185-193](),  
[packages/core/api/client.ts:1-233](),  
[Makefile:1-76]()

---

# Page: Quick Start and Self-Hosting

# Quick Start and Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitattributes](.gitattributes)
- [.github/RELEASING.md](.github/RELEASING.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-smoke.yml](.github/workflows/desktop-smoke.yml)
- [.github/workflows/openclaw-config-smoke.yml](.github/workflows/openclaw-config-smoke.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [SELF_HOSTING_ADVANCED.md](SELF_HOSTING_ADVANCED.md)
- [SELF_HOSTING_AI.md](SELF_HOSTING_AI.md)
- [apps/docs/content/docs/auth-setup.ja.mdx](apps/docs/content/docs/auth-setup.ja.mdx)
- [apps/docs/content/docs/auth-setup.ko.mdx](apps/docs/content/docs/auth-setup.ko.mdx)
- [apps/docs/content/docs/auth-setup.mdx](apps/docs/content/docs/auth-setup.mdx)
- [apps/docs/content/docs/auth-setup.zh.mdx](apps/docs/content/docs/auth-setup.zh.mdx)
- [apps/docs/content/docs/environment-variables.fr.mdx](apps/docs/content/docs/environment-variables.fr.mdx)
- [apps/docs/content/docs/environment-variables.ja.mdx](apps/docs/content/docs/environment-variables.ja.mdx)
- [apps/docs/content/docs/environment-variables.ko.mdx](apps/docs/content/docs/environment-variables.ko.mdx)
- [apps/docs/content/docs/environment-variables.mdx](apps/docs/content/docs/environment-variables.mdx)
- [apps/docs/content/docs/environment-variables.zh.mdx](apps/docs/content/docs/environment-variables.zh.mdx)
- [apps/docs/content/docs/self-host-quickstart.fr.mdx](apps/docs/content/docs/self-host-quickstart.fr.mdx)
- [apps/docs/content/docs/self-host-quickstart.ja.mdx](apps/docs/content/docs/self-host-quickstart.ja.mdx)
- [apps/docs/content/docs/self-host-quickstart.ko.mdx](apps/docs/content/docs/self-host-quickstart.ko.mdx)
- [apps/docs/content/docs/self-host-quickstart.mdx](apps/docs/content/docs/self-host-quickstart.mdx)
- [apps/docs/content/docs/self-host-quickstart.zh.mdx](apps/docs/content/docs/self-host-quickstart.zh.mdx)
- [apps/docs/content/docs/troubleshooting.fr.mdx](apps/docs/content/docs/troubleshooting.fr.mdx)
- [apps/docs/content/docs/troubleshooting.ja.mdx](apps/docs/content/docs/troubleshooting.ja.mdx)
- [apps/docs/content/docs/troubleshooting.ko.mdx](apps/docs/content/docs/troubleshooting.ko.mdx)
- [apps/docs/content/docs/troubleshooting.mdx](apps/docs/content/docs/troubleshooting.mdx)
- [apps/docs/content/docs/troubleshooting.zh.mdx](apps/docs/content/docs/troubleshooting.zh.mdx)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [apps/web/app/manifest.test.ts](apps/web/app/manifest.test.ts)
- [apps/web/app/manifest.ts](apps/web/app/manifest.ts)
- [apps/web/config/runtime-urls.test.ts](apps/web/config/runtime-urls.test.ts)
- [apps/web/config/runtime-urls.ts](apps/web/config/runtime-urls.ts)
- [apps/web/features/auth/auth-cookie.ts](apps/web/features/auth/auth-cookie.ts)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/proxy.test.ts](apps/web/proxy.test.ts)
- [apps/web/proxy.ts](apps/web/proxy.ts)
- [apps/web/public/icons/apple-touch-icon.png](apps/web/public/icons/apple-touch-icon.png)
- [apps/web/public/icons/icon-192.png](apps/web/public/icons/icon-192.png)
- [apps/web/public/icons/icon-512.png](apps/web/public/icons/icon-512.png)
- [apps/web/public/icons/icon-maskable-512.png](apps/web/public/icons/icon-maskable-512.png)
- [apps/web/public/icons/icon.svg](apps/web/public/icons/icon.svg)
- [deploy/helm/multica/Chart.yaml](deploy/helm/multica/Chart.yaml)
- [deploy/helm/multica/templates/_helpers.tpl](deploy/helm/multica/templates/_helpers.tpl)
- [deploy/helm/multica/templates/backend.yaml](deploy/helm/multica/templates/backend.yaml)
- [deploy/helm/multica/templates/configmap.yaml](deploy/helm/multica/templates/configmap.yaml)
- [deploy/helm/multica/templates/ingress.yaml](deploy/helm/multica/templates/ingress.yaml)
- [deploy/helm/multica/templates/postgres.yaml](deploy/helm/multica/templates/postgres.yaml)
- [deploy/helm/multica/values.yaml](deploy/helm/multica/values.yaml)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [docker-compose.selfhost.yml](docker-compose.selfhost.yml)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [packages/views/layout/dashboard-guard.tsx](packages/views/layout/dashboard-guard.tsx)
- [packages/views/layout/dashboard-layout.tsx](packages/views/layout/dashboard-layout.tsx)
- [packages/views/layout/index.ts](packages/views/layout/index.ts)
- [packages/views/layout/navigation-progress.test.tsx](packages/views/layout/navigation-progress.test.tsx)
- [packages/views/layout/use-dashboard-guard.ts](packages/views/layout/use-dashboard-guard.ts)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev.sh](scripts/dev.sh)
- [scripts/helm-config.test.sh](scripts/helm-config.test.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.ps1.test.ps1](scripts/install.ps1.test.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.sh](scripts/install.test.sh)
- [scripts/selfhost-config.test.sh](scripts/selfhost-config.test.sh)
- [server/cmd/migrate/migrate_agent_runtime_last_seen_at_index_retirement_test.go](server/cmd/migrate/migrate_agent_runtime_last_seen_at_index_retirement_test.go)
- [server/cmd/server/main.go](server/cmd/server/main.go)
- [server/cmd/server/main_test.go](server/cmd/server/main_test.go)
- [server/cmd/server/runtime_sweeper.go](server/cmd/server/runtime_sweeper.go)
- [server/cmd/server/runtime_sweeper_test.go](server/cmd/server/runtime_sweeper_test.go)
- [server/internal/service/email.go](server/internal/service/email.go)
- [server/internal/service/email_test.go](server/internal/service/email_test.go)
- [server/internal/service/task_cancel_finalize_test.go](server/internal/service/task_cancel_finalize_test.go)
- [server/migrations/438_agent_runtime_online_last_seen_index.down.sql](server/migrations/438_agent_runtime_online_last_seen_index.down.sql)
- [server/pkg/agent/hermes_depsync.go](server/pkg/agent/hermes_depsync.go)
- [server/pkg/agent/hermes_depsync_execute_unix_test.go](server/pkg/agent/hermes_depsync_execute_unix_test.go)
- [server/pkg/agent/hermes_depsync_test.go](server/pkg/agent/hermes_depsync_test.go)

</details>



This leaf page provides comprehensive technical guidance to install, configure, develop, and run a self-hosted Multica environment. It details installation prerequisites, environment setup via `.env.example`, important Makefile targets for automation, Worktree-based multi-branch development workflows, Docker Compose self-hosting configuration, Helm chart Kubernetes deployment, and automated install scripts.

---

## Installation Prerequisites

Multica requires a specific toolchain and runtime environment to build or run locally or on self-hosted infrastructure:

| Component     | Version / Requirement          | Role in Codebase / Execution                                                       |
|--------------|-------------------------------|-----------------------------------------------------------------------------------|
| **Go**       | 1.27.x                        | Backend API compilation (`server/cmd/server/main.go`), CLI tools, migrations [server/cmd/server/main.go:1-44](), [.github/workflows/ci.yml:72-76]() |
| **Node.js**  | 22                            | Next.js frontend runtime, Turbo monorepo tooling [.github/workflows/ci.yml:38-42]() |
| **pnpm**     | v9+                           | Workspace package dependency management [.github/workflows/ci.yml:108-110]() |
| **Docker**   | Latest stable (Compose v2)     | Runs PostgreSQL container with pgvector extension and hosts self-hosted services [docker-compose.selfhost.yml:36-53]() |
| **Agent CLIs** | Local install (e.g., `claude`, `codex`) | Local daemon runs assigned issue tasks through these [README.md:1-113]() |

Sources: `server/cmd/server/main.go:1-44()`, [.github/workflows/ci.yml:38-76](), `docker-compose.selfhost.yml:36-53()`, `README.md:1-113()`

---

## Environment Configuration (`.env.example`)

Multica loads all configuration from environment variables at process start. A template is provided in `.env.example`. You should copy it to `.env` for local use [.env.example:1-80](), [Makefile:84-102]():

```bash
cp .env.example .env
```

Important variables include:

- `DATABASE_URL` — PostgreSQL connection string, e.g.:
  ```env
  postgres://multica:multica@localhost:5432/multica?sslmode=disable
  ```
- `JWT_SECRET` — Security-critical secret for signing user input, daemon authentication, and URL capabilities. Must be a securely generated 32-byte hex string (use `openssl rand -hex 32`). Blank or default placeholders are rejected in production [._env.example:72-80](), [SELF_HOSTING_ADVANCED.md:14()]().
- `PORT` / `BACKEND_PORT` — Backend server listen port (default `8080`) [Makefile:15-15](), [docker-compose.selfhost.yml:61-61]().
- `FRONTEND_PORT` — Frontend Next.js listen port (default `3000`) [.env.example:60-60]().
- `APP_ENV` — Environment mode; `production` activates strong security checks [.env.example:37-40](), [docker-compose.selfhost.yml:103-103]().

### Configuration Flow Diagram

```mermaid
graph TD
    File[[".env.example"]]
    Copy["Copy to .env"]
    Env[[".env"]]
    MainGo["server/cmd/server/main.go"]
    Handler["server/internal/handler"]
    Postgres["PostgreSQL (pgvector extension)"]

    File --> Copy --> Env --> MainGo
    MainGo --> Handler
    Handler --> Postgres

    subgraph "Configuration Space"
      File
      Env
    end

    subgraph "Code Entity Space"
      MainGo
      Handler
      Postgres
    end
```

Sources: `.env.example:1-118()`, `server/cmd/server/main.go:1-100()`, `docker-compose.selfhost.yml:36-65()`

---

## Makefile Targets and Local Lifecycle

The root `Makefile` orchestrates common workflows: setup, development server startup, database migration, and code generation [Makefile:1-180()].

Key targets:

| Target           | Description                              |
|------------------|----------------------------------------|
| `make dev`       | Installs dependencies, runs migrations, launches backend/frontend concurrently |
| `make setup`     | Installs Node dependencies and runs DB migrations |
| `make start`     | Starts backend and frontend processes without install steps |
| `make stop`      | Stops local running services            |
| `make sqlc`      | Regenerates Go database queries code (`server/pkg/db/generated`) |

This automation ensures consistent environment setup and efficient iterative development.

Sources: `Makefile:1-180()`

---

## Worktree Development Workflow

Multica supports Git worktrees enabling isolated multi-branch development with independent database and ports for API and frontend [Makefile:3-9()].

### Isolation details:

- Each worktree uses `.env.worktree` environment file defining unique database names (typically `multica_worktree`) and service ports [Makefile:3-9()].
- Backend (`server/cmd/server/main.go`) and frontend processes connect to these isolated resources dynamically based on env files [server/cmd/server/main.go:1-44()].
- PostgreSQL runs as a shared container housing multiple databases per worktree [docker-compose.selfhost.yml:36-53()].

### Worktree Architecture Diagram

```mermaid
graph TD
    subgraph "Main Checkout"
        MEnv[".env"]
        MServer["server/cmd/server/main.go"]
        MDB["PostgreSQL database 'multica'"]
    end

    subgraph "Worktree Checkout"
        WEnv[".env.worktree"]
        WServer["server/cmd/server/main.go"]
        WDB["PostgreSQL database 'multica_worktree'"]
    end

    MEnv --> MServer --> MDB
    WEnv --> WServer --> WDB

    MDB -. "Runs inside container" .-> Docker["pgvector/pgvector:pg17"]
    WDB -. "Runs inside container" .-> Docker
```

Sources: `Makefile:1-250()`, `docker-compose.selfhost.yml:33-53()`, `server/cmd/server/main.go:1-44()`

---

## Docker Compose Self-Hosting and Install Scripts

### `docker-compose.selfhost.yml`

Defines a self-contained stack with:

- `postgres`: PostgreSQL 17 container with `pgvector` extension for embedding vectors [docker-compose.selfhost.yml:36-53()].
- `backend`: Multica backend server, listens internally on port 8080, exposed on host at configurable port bound to `127.0.0.1` for security [docker-compose.selfhost.yml:55-75()].
- `frontend`: Next.js web frontend similarly exposed on configurable `127.0.0.1` port [docker-compose.selfhost.yml:3-10()].

**Note:** Services bind to localhost only (`127.0.0.1`) for security. Public or multi-host access requires a reverse proxy (e.g., Caddy or nginx) to terminate TLS and route external requests [docker-compose.selfhost.yml:3-10()].

### Automated installation scripts

- `scripts/install.sh` (Bash) automates:
  - Copy `.env.example` to `.env` if missing
  - Generates cryptographically secure secrets for `JWT_SECRET`, `POSTGRES_PASSWORD`, `MULTICA_VCS_SECRET_KEY` [Makefile:87-100()]
  - Pulls official Docker images [Makefile:103-110()]
  - Starts Docker Compose stack in detached mode [Makefile:111-113()]

- `scripts/install.ps1` is the Windows PowerShell equivalent for Windows users.

Sources: `docker-compose.selfhost.yml:1-138()`, `Makefile:80-140()`, `scripts/install.sh`, `scripts/install.ps1`

---

## Kubernetes Helm Chart Deployment

For cluster-scale production deployment, Multica provides a Helm chart under `deploy/helm/multica` [deploy/helm/multica/values.yaml].

Key templates included:

- `postgres.yaml`: Deploys PostgreSQL statefulset with `pgvector` [deploy/helm/multica/templates/configmap.yaml].
- `backend.yaml`: Deployment and service for the Go backend server [deploy/helm/multica/templates/backend.yaml].
- `frontend.yaml`: Deployment and service for frontend Next.js app [deploy/helm/multica/templates/backend.yaml].
- `values.yaml`: Default parameters defining resource requests, environment variables, replica counts, storage, and other settings [deploy/helm/multica/values.yaml].

This Helm chart package abstracts configuration for cloud and on-prem Kubernetes environments.

Sources: `deploy/helm/multica/values.yaml`, `deploy/helm/multica/templates/backend.yaml`, `deploy/helm/multica/templates/configmap.yaml`

---

## Authentication and Email Setup

Multica authenticates users via email-based magic-links with verification codes managed in the backend service layer [server/internal/service/email.go:1-50()].

To send verification emails, production must configure an email provider [SELF_HOSTING_ADVANCED.md:31-57()]:

- **Option 1:** Resend API service [SELF_HOSTING_ADVANCED.md:35-41()]
  - Set `RESEND_API_KEY`
  - Set sender with `RESEND_FROM_EMAIL`
- **Option 2:** SMTP relay (for self-hosted/on-premise) [SELF_HOSTING_ADVANCED.md:42-56()]
  - Configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_TLS`, etc.

If neither is present, verification codes are printed to backend logs only (useful for local dev/testing) [.env.example:41-45()], [SELF_HOSTING_ADVANCED.md:33-34()].

Sources: `server/internal/service/email.go:1-50()`, `SELF_HOSTING_ADVANCED.md:31-77()`, `.env.example:41-45()`

---

# Summary Mermaid Diagrams Bridging Natural Language Concepts and Code

### Diagram 1: Natural Language Space → Core Backend Code

```mermaid
graph TD
  NL["Natural Language Space"]
  NL -->|Setup & Authentication| Auth["Auth Flow (Magic Link)"]
  NL -->|Workspaces & Issues| WS["Workspace & Issue Tracking"]
  NL -->|Agents & Tasks| Agent["Agent System & Daemon"]
  NL -->|Real-time Sync| RT["Real-time Hub & WebSocket"]
  NL -->|Storage| DB["PostgreSQL + pgvector DB"]

  Auth -->|Implemented in| MainServer["server/cmd/server/main.go"]
  WS -->|Models & Queries| DBGenerated["server/pkg/db/generated"]
  Agent -->|Task Lifecycle| DaemonWS["server/internal/daemonws"]
  RT -->|Broadcast, Event Bus| RealtimeHub["server/internal/realtime"]
  DB -->|Configured in| ConfigEnv[".env.example"]

  subgraph "Code Entity Space"
    MainServer
    DBGenerated
    DaemonWS
    RealtimeHub
    ConfigEnv
  end
```

Sources: `server/cmd/server/main.go:1-44()`, `.env.example:1-118()`, `server/internal/daemonws/`, `server/internal/realtime/`

### Diagram 2: User Environment Setup → Development Workflows (Makefile + Docker Compose)

```mermaid
graph TD
  User["Developer / Operator"]
  User -->|Copies .env.example| EnvFile[".env"]
  User -->|Runs make targets| Makefile["Makefile orchestration"]
  User -->|Uses Docker Compose| ComposeFile["docker-compose.selfhost.yml"]
  User -->|Uses scripts| InstallScripts["scripts/install.sh / scripts/install.ps1"]

  Makefile -->|Starts| Backend["Go Backend (server/cmd/server/main.go)"]
  Makefile -->|Starts| Frontend["Next.js Frontend"]
  Makefile -->|Runs migrations| Migrations["DB Migrations (sqlc)"]
  ComposeFile -->|Provides| Postgres["PostgreSQL + pgvector"]
  ComposeFile -->|Runs containers| Backend
  ComposeFile -->|Runs containers| Frontend

  subgraph "Code Entity Space"
    Makefile
    ComposeFile
    InstallScripts
    Backend
    Frontend
    Migrations
    Postgres
  end
```

Sources: `Makefile:1-180()`, `docker-compose.selfhost.yml:1-138()`, `server/cmd/server/main.go:1-44()`

---

# References

- `README.md:1-113()`
- `.env.example:1-118()`
- `Makefile:1-180()`
- `docker-compose.selfhost.yml:1-138()`
- `server/cmd/server/main.go:1-44()`
- `SELF_HOSTING_ADVANCED.md:1-89()`
- `deploy/helm/multica/values.yaml`
- `deploy/helm/multica/templates/backend.yaml`
- `deploy/helm/multica/templates/configmap.yaml`
- `scripts/install.sh`
- `scripts/install.ps1`
- `server/internal/service/email.go:1-50()`

---

# Page: System Architecture

# System Architecture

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
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev.sh](scripts/dev.sh)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



The purpose and scope of this page is to detail the multi-tiered technical architecture of the Multica platform [README.md:13-15](). It explains the interactions between the Go backend server (`Chi` router, `sqlc` database layer, WebSocket real-time hubs) [server/cmd/server/router.go:14-50](), shared TypeScript packages (`packages/`), frontend client applications (Next.js web [package.json:7-12](), Electron desktop [apps/desktop/package.json:1-80](), and Expo mobile), PostgreSQL with `pgvector` for semantic search, and the local agent daemon (`multica` CLI process).

Sources: `[README.md:13-15]()`, `[server/cmd/server/router.go:14-50]`, `[package.json:7-12]`, `[apps/desktop/package.json:1-80]()`

---

## Architecture Overview & Tiers

The Multica system is structured into a modular monorepo and a distributed client-server architecture composed of these main tiers:

1. **Go Backend (Orchestration and API Tier)**
   - Implements HTTP REST API and WebSocket real-time hubs.
   - Uses the `Chi` router (`chi.Router`) for routing and middleware [server/cmd/server/router.go:14-16]().
   - Uses `sqlc`-generated `db.Queries` structs for type-safe and efficient SQL queries against PostgreSQL [server/pkg/db/generated/models.go:1-5]().
   - Provides workspace-scoped real-time synchronization with `realtime.Hub`.
   - Manages agent communication via `daemonws.Hub` for daemon WebSocket connections [server/cmd/server/router.go:24-39]().

2. **Shared TypeScript Packages (`packages/`)**
   - `@multica/core`: Contains business logic, API REST client (`ApiClient`), Zod schemas for data validation, and state management stores [packages/core/api/client.ts:1-200]().
   - `@multica/ui`: UI primitives and design system components used across all frontend apps [package.json:30-32]().
   - `@multica/views`: Higher-level page components and view-layer abstractions shared by all clients [apps/desktop/package.json:80]().

3. **Frontend Client Applications (`apps/`)**
   - **Next.js Web (`apps/web`)**: The primary browser SPA implemented with React, fetching data via REST and subscribing to WebSocket for live updates [package.json:7-12]().
   - **Electron Desktop (`apps/desktop`)**: Desktop wrapper embedding the web app, also manages local agent daemon lifecycle with IPC and preload scripts [apps/desktop/package.json:1-34]().
   - **Expo Mobile (`apps/mobile`)**: React Native app for iOS and Android, sharing core types and API client library with other clients for consistent data layer.

4. **Data Tier - PostgreSQL + pgvector**
   - Structured relational storage for workspaces, members, issues, agents, and more.
   - Includes `pgvector` extension to index and search embedding vectors for semantic retrieval and AI augmentation [README.md:100-103]().

5. **Agent Daemon** 
   - Local CLI process running on user machines executing autonomous AI agent tasks (`daemon.Run`) [server/internal/daemon/daemon.go:1-40]().
   - Communicates securely with the backend via authenticated WebSocket connections managed by `daemonws.Hub` [server/cmd/server/router.go:24-25]().

Sources: `[server/cmd/server/router.go:14-50]`, `[packages/core/api/client.ts:1-200]`, `[apps/desktop/package.json:1-34]`, `[server/internal/daemon/daemon.go:1-40]()`

---

### System Architecture Diagram

Title: Multica System Tiers and Architecture

```mermaid
graph TD
  subgraph "Client_Tier"
    FE["Next.js Web (apps/web)"]
    Desktop["Electron Desktop (apps/desktop)"]
    Mobile["Expo Mobile (apps/mobile)"]
    Daemon["Agent Daemon (multica CLI)"]
  end

  subgraph "Application_Tier"
    Router["chi.Router (server/cmd/server/router.go)"]
    WS["realtime.Hub (server/internal/realtime)"]
    DaemonHub["daemonws.Hub (server/internal/daemonws)"]
  end

  subgraph "Data_Tier"
    DB["PostgreSQL + pgvector\ndb.Queries (sqlc)"]
  end

  FE -- "REST + WS" --> Router
  Desktop -- "REST + WS" --> Router
  Mobile -- "REST API" --> Router
  Daemon -- "WebSocket (daemonws.Hub)" --> DaemonHub

  Router -- "Type-safe DB Queries" --> DB
  Router -- "Broadcast Domain Events" --> WS
  WS -- "WebSocket Push Events" --> FE
  DaemonHub -- "Task Dispatch / Control" --> Daemon
```

Sources: `[server/cmd/server/router.go:14-50]`, `[packages/core/api/client.ts:1-200]`, `[apps/desktop/package.json:1-34]()`

---

## Communication Paths and Protocol Layers

Communication between the tiers adheres to well-defined protocol layers that ensure secure, reactive, and consistent data flow:

- **HTTP REST API:**  
  All frontend clients communicate with the Go backend over JSON-encoded HTTP REST endpoints. Clients carry workspace context via `X-Workspace-ID` and `X-Workspace-Slug` headers for tenancy isolation [server/cmd/server/router.go:66-84](). Authentication is handled via JWTs and tokens passed in the `Authorization` header.

- **Real-time Workspace Synchronization (`realtime.Hub`):**  
  The backend maintains a `realtime.Hub` supporting workspace-scoped WebSocket rooms. Domain events like `issue:updated`, `comment:created`, or `task:message` are broadcasted to all connected clients subscribed to that workspace. On the client, these trigger cache patching or invalidation of TanStack Query caches via hooks like `useRealtimeSync` [packages/core/realtime/use-realtime-sync.ts:4-47]().

- **Agent Daemon WebSocket (`daemonws.Hub`):**  
  The local agent daemon maintains persistent WebSocket connections to the backend's `daemonws.Hub`. This connection is responsible for claiming tasks, managing lease heartbeats, delivering real-time task updates, and receiving agent instructions [server/cmd/server/router.go:24]().

Sources: `[server/cmd/server/router.go:66-84]`, `[packages/core/realtime/use-realtime-sync.ts:4-47]`

---

### Communication & Data Flow Diagram

Title: Request and Event Data Flow

```mermaid
sequenceDiagram
  participant Client as "Frontend Client (ApiClient)"
  participant Router as "chi.Router (router.go)"
  participant Handler as "handler.Handler"
  participant DB as "db.Queries (sqlc)"
  participant WS as "realtime.Hub"

  Client->>Router: HTTP Request (with X-Workspace headers, JWT)
  Router->>Handler: Invoke Route Handler
  Handler->>DB: Execute SQL Queries (sqlc generated)
  DB-->>Handler: Return Domain Models
  Handler->>WS: Publish Domain Event (e.g. issue:update)
  WS-->>Client: Broadcast Event (via WebSocket)
  Handler-->>Client: HTTP JSON Response
```

Sources: `[server/cmd/server/router.go:66-84]`, `[packages/core/api/client.ts:1-200]`, `[server/pkg/db/generated/models.go:1-50]`, `[packages/core/realtime/use-realtime-sync.ts:4-47]`

---

## Multi-Tenant Workspace Model

Multica enforces multi-tenancy at all architectural layers via a workspace-scoped isolation model:

- **Workspace Context in API Requests:**  
  All client requests include the workspace identity through `X-Workspace-ID` and/or `X-Workspace-Slug` headers to scope data access and operations [server/cmd/server/router.go:70-74](). This guards against data leakage across tenants.

- **Workspace Membership and Authorization Middleware:**  
  Before reaching business logic handlers, middleware validates that the authenticated user is a member of the requested workspace and enforces role-based access control (RBAC) [server/cmd/server/router.go:38]().

- **Database-Level Isolation:**  
  Core domain tables include a mandatory `workspace_id` UUID column that segregates data: issues, agents, projects, comments, and others are strictly partitioned by workspace [server/pkg/db/generated/models.go:14-56]().

- **Real-Time Rooms Scoped per Workspace:**  
  Real-time event hubs organize WebSocket connections with workspace IDs, ensuring clients only receive updates related to their active workspace [server/cmd/server/router.go:39]().

Sources: `[server/cmd/server/router.go:38-74]`, `[server/pkg/db/generated/models.go:14-56]`

---

## Summary of Core Tier Components

| Tier / Package           | Key Symbol / Location                                    | Primary Role                                                         |
|-------------------------|---------------------------------------------------------|----------------------------------------------------------------------|
| **Go Backend**           | `handler.Handler` [server/internal/handler/handler.go:50-80]() | Central request handler managing query execution, service orchestration, and real-time publishing |
| **HTTP Router**          | `chi.Router` [server/cmd/server/router.go:14-80]()      | Defines API routes, middleware stack (CORS, auth, workspace scoping), and WebSocket endpoints     |
| **Database Layer**       | `db.Queries` [server/pkg/db/generated/models.go:1-133]() | Type-safe database access generated by `sqlc` for PostgreSQL queries                          |
| **Shared TypeScript Core** | `ApiClient` [packages/core/api/client.ts:1-200]()         | Provides strongly typed REST API client with Zod validation for web/desktop/mobile clients         |
| **State Synchronization**  | `useRealtimeSync` hook [packages/core/realtime/use-realtime-sync.ts:10-90]() | WebSocket listener and cache patching integration supporting reactive client data updates            |
| **Desktop Application**   | `apps/desktop` [apps/desktop/package.json:1-60]()        | Electron-based desktop client with local daemon spawning and IPC bridge                             |

Sources: `[server/internal/handler/handler.go:50-80]`, `[server/cmd/server/router.go:14-80]`, `[server/pkg/db/generated/models.go:1-133]`, `[packages/core/api/client.ts:1-200]`, `[packages/core/realtime/use-realtime-sync.ts:10-90]`, `[apps/desktop/package.json:1-60]`

---

### Bridging Natural Language System Elements to Key Code Entities

#### Diagram 1: Client and Backend Interaction

Title: Code Entity Mapping for Client-Backend Requests

```mermaid
graph TD
  FE["Next.js Web (apps/web)"]
  Desktop["Electron Desktop (apps/desktop)"]
  Mobile["Expo Mobile (apps/mobile)"]
  Daemon["Agent Daemon (daemon.Run)"]

  Router["chi.Router\n(server/cmd/server/router.go)"]
  Handler["handler.Handler\n(server/internal/handler/handler.go)"]
  DB["db.Queries (sqlc)\n(server/pkg/db/generated/models.go)"]

  WS["realtime.Hub\n(server/internal/realtime)"]
  DaemonHub["daemonws.Hub\n(server/internal/daemonws)"]

  FE -->|REST + WebSocket| Router
  Desktop -->|REST + WebSocket| Router
  Mobile -->|REST API| Router
  Daemon -->|WebSocket| DaemonHub

  Router -->|API Handling| Handler
  Handler -->|Queries| DB
  Handler -->|Domain Events| WS
  WS -->|Real-time Events| FE
  
  DaemonHub -->|Task Messages| Daemon
```

Sources: `[server/cmd/server/router.go:14-50]`, `[server/internal/handler/handler.go:50-80]`, `[server/pkg/db/generated/models.go:1-133]`

#### Diagram 2: Shared TypeScript Packages and Client Data Flow

Title: Shared TypeScript Layering (`@multica/core`, `@multica/views`, `@multica/ui`)

```mermaid
graph LR
  Core["@multica/core\n(packages/core)"]
  Views["@multica/views\n(packages/views)"]
  UI["@multica/ui\n(packages/ui)"]

  NextJS["Next.js Web\n(apps/web)"]
  Electron["Electron Desktop\n(apps/desktop)"]
  Mobile["Expo Mobile\n(apps/mobile)"]

  Core --> Views
  UI --> Views

  Views --> NextJS
  Views --> Electron
  Views --> Mobile

  Note["Note: ApiClient + Zod schemas\nand state stores live in @multica/core,\nallowing uniform data access\nacross all clients"]
```

Sources: `[packages/core/api/client.ts:1-200]`, `[apps/desktop/package.json:1-81]`, `[package.json:7-32]`

---

---

# Page: Monorepo Layout and Shared Packages

# Monorepo Layout and Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [apps/desktop/.env.staging](apps/desktop/.env.staging)
- [apps/desktop/build/icon.icns](apps/desktop/build/icon.icns)
- [apps/desktop/resources/icon.png](apps/desktop/resources/icon.png)
- [apps/desktop/scripts/brand-dev-electron.mjs](apps/desktop/scripts/brand-dev-electron.mjs)
- [apps/desktop/scripts/dev.mjs](apps/desktop/scripts/dev.mjs)
- [apps/desktop/scripts/worktree-dev-env.mjs](apps/desktop/scripts/worktree-dev-env.mjs)
- [apps/desktop/scripts/worktree-dev-env.test.mjs](apps/desktop/scripts/worktree-dev-env.test.mjs)
- [apps/desktop/test/setup.ts](apps/desktop/test/setup.ts)
- [apps/desktop/tsconfig.web.json](apps/desktop/tsconfig.web.json)
- [apps/docs/content/docs/developers/contributing.ja.mdx](apps/docs/content/docs/developers/contributing.ja.mdx)
- [apps/docs/content/docs/developers/contributing.ko.mdx](apps/docs/content/docs/developers/contributing.ko.mdx)
- [apps/docs/content/docs/developers/contributing.mdx](apps/docs/content/docs/developers/contributing.mdx)
- [apps/docs/content/docs/developers/contributing.zh.mdx](apps/docs/content/docs/developers/contributing.zh.mdx)
- [apps/docs/content/docs/developers/conventions.ja.mdx](apps/docs/content/docs/developers/conventions.ja.mdx)
- [apps/docs/content/docs/developers/conventions.ko.mdx](apps/docs/content/docs/developers/conventions.ko.mdx)
- [apps/docs/content/docs/developers/conventions.mdx](apps/docs/content/docs/developers/conventions.mdx)
- [apps/docs/content/docs/developers/conventions.zh.mdx](apps/docs/content/docs/developers/conventions.zh.mdx)
- [apps/mobile/.env.staging](apps/mobile/.env.staging)
- [apps/mobile/CLAUDE.md](apps/mobile/CLAUDE.md)
- [apps/mobile/docs/markdown-rendering-adr.md](apps/mobile/docs/markdown-rendering-adr.md)
- [apps/mobile/lib/markdown/code-block.tsx](apps/mobile/lib/markdown/code-block.tsx)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/scripts/ios-run.sh](apps/mobile/scripts/ios-run.sh)
- [apps/mobile/scripts/ios-run.test.sh](apps/mobile/scripts/ios-run.test.sh)
- [apps/mobile/vitest.config.ts](apps/mobile/vitest.config.ts)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/runtimes/models.test.ts](packages/core/runtimes/models.test.ts)
- [packages/core/runtimes/models.ts](packages/core/runtimes/models.ts)
- [packages/ui/markdown/Markdown.tsx](packages/ui/markdown/Markdown.tsx)
- [packages/ui/markdown/index.ts](packages/ui/markdown/index.ts)
- [packages/ui/markdown/linkify.ts](packages/ui/markdown/linkify.ts)
- [packages/ui/markdown/markdown.css](packages/ui/markdown/markdown.css)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/views/agents/components/inspector/model-picker.test.tsx](packages/views/agents/components/inspector/model-picker.test.tsx)
- [packages/views/agents/components/inspector/model-picker.tsx](packages/views/agents/components/inspector/model-picker.tsx)
- [packages/views/agents/components/model-dropdown.test.tsx](packages/views/agents/components/model-dropdown.test.tsx)
- [packages/views/agents/components/model-dropdown.tsx](packages/views/agents/components/model-dropdown.tsx)
- [packages/views/editor/bubble-menu.tsx](packages/views/editor/bubble-menu.tsx)
- [packages/views/editor/extensions/index.ts](packages/views/editor/extensions/index.ts)
- [packages/views/editor/readonly-content.test.tsx](packages/views/editor/readonly-content.test.tsx)
- [packages/views/editor/readonly-content.tsx](packages/views/editor/readonly-content.tsx)
- [packages/views/editor/styles/prose.css](packages/views/editor/styles/prose.css)
- [packages/views/editor/utils/preprocess-links.test.ts](packages/views/editor/utils/preprocess-links.test.ts)
- [packages/views/editor/utils/preprocess.ts](packages/views/editor/utils/preprocess.ts)
- [packages/views/layout/page-header.test.tsx](packages/views/layout/page-header.test.tsx)
- [packages/views/layout/page-header.tsx](packages/views/layout/page-header.tsx)
- [packages/views/package.json](packages/views/package.json)
- [packages/views/rich-content/rich-table.tsx](packages/views/rich-content/rich-table.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [server/internal/handler/runtime_model_catalog.go](server/internal/handler/runtime_model_catalog.go)
- [server/internal/handler/runtime_model_catalog_fallback_test.go](server/internal/handler/runtime_model_catalog_fallback_test.go)
- [server/internal/handler/runtime_model_catalog_redis_cache.go](server/internal/handler/runtime_model_catalog_redis_cache.go)
- [server/internal/handler/runtime_model_catalog_test.go](server/internal/handler/runtime_model_catalog_test.go)
- [server/pkg/agent/codebuddy_discovery_fallback_test.go](server/pkg/agent/codebuddy_discovery_fallback_test.go)
- [turbo.json](turbo.json)

</details>



## Overview and Scope

This section documents the architectural layout, package boundaries, export mechanisms, and dependency management policies of the Multica project. Multica is structured as a pnpm workspace orchestrated by Turbo [package.json:37](), [pnpm-workspace.yaml:1-3](), [turbo.json:1-83](). The repository isolates client applications (`apps/`) from shared domain logic, UI primitives, and views (`packages/`).

---

## Monorepo Directory Layout

The workspace is organized into two primary top-level directories: `apps/` containing standalone client runtimes and deployment targets, and `packages/` containing modular, framework-agnostic shared libraries.

```
multica/
├── apps/
│   ├── web/          # Next.js web client [apps/web/app/layout.tsx]()
│   ├── desktop/      # Electron desktop wrapper [apps/desktop/package.json]()
│   ├── mobile/       # Expo/React Native mobile app [apps/mobile/package.json]()
│   ├── docs/         # Fumadocs documentation portal [apps/docs/package.json]()
│   └── ui-lab/       # Component and theme playground [package.json:32-33]()
└── packages/
    ├── core/         # Headless business logic, API client, queries, stores [packages/core/package.json:1-142]()
    ├── views/        # Shared web/desktop page components and features [packages/views/package.json:1-151]()
    ├── ui/           # Design system primitives, tokens, and tailwind setup [packages/ui/package.json:1-77]()
    ├── plugin-sdk/   # Plugin manifest definitions and client bridge (exported from packages/plugin-sdk)
    ├── eslint-config/# Shared ESLint configurations [packages/eslint-config/package.json]()
    └── tsconfig/     # Base TypeScript compiler options [packages/tsconfig/package.json]()
```

### Application Targets (`apps/`)

- **`apps/web`**: Next.js App Router application providing the primary browser interface and server-rendered entrypoints. Uses `@multica/views` for UI composition and injects configuration at runtime [apps/web/app/layout.tsx]().
  
- **`apps/desktop`**: Electron shell wrapping the shared view layer with native OS bindings, auto-update machinery, and local daemon manager. It configures its Vite build with aliasing and dep deduplication for consistent React versions [apps/desktop/package.json:1-80]().
  
- **`apps/mobile`**: Expo-driven React Native client. It uses a custom data layer and type boundaries to share core types but has its own store coordination limiting imports to `@multica/core` (no direct `@multica/views` or `@multica/ui`) [apps/mobile/package.json]().
  
- **`apps/docs`**: Fumadocs-based documentation site for user guides, API references, and developer documentation.
  
- **`apps/ui-lab`**: Isolated playground app to test UI components and design tokens, used for visual sanity checks and component development [package.json:32-33]().

### Shared Packages (`packages/`)

- **`packages/core`**: The headless "business logic" package encapsulating API clients, schema definitions, TanStack Query hooks, Zustand stores, and domain utilities. Explicitly avoids UI and direct DOM usage so it can run in all client environments [packages/core/package.json:1-142]().
  
- **`packages/views`**: Stateful page components and feature UI built atop `@multica/core` and incorporating `@multica/ui` primitives. Contains React components for issue views, agents UI, modals, onboarding, and routing abstractions [packages/views/package.json:1-151]().
  
- **`packages/ui`**: Design system primitives, atomic UI components, shared CSS tokens, Tailwind CSS v4 integration, and markdown rendering utilities with syntax highlighting and advanced markdown extensions [packages/ui/package.json:1-77]().
  
- **`packages/plugin-sdk`**: Plugin manifest and SDK types supporting the custom Multica plugin system. Shared between server and frontend for plugin contract definitions.
  
- **`packages/eslint-config`** and **`packages/tsconfig`**: Shared ESLint and TypeScript base configs applied across all packages and apps to enforce consistent coding style and compiler options.

Sources: [AGENTS.md:1-28](), [package.json:7-33](), [pnpm-workspace.yaml:1-3]()

---

## Client Layering and Import Rules

Multica enforces strict acyclic dependency rules across its shared packages for portability across web, desktop, and embedded clients. The dependency graph flows strictly as `views -> core + ui`, while `@multica/core` and `@multica/ui` remain independent of each other [AGENTS.md:11-28]().

```mermaid
graph TD
    subgraph "Apps"
        Web[""apps/web""]
        Desktop[""apps/desktop""]
        Mobile[""apps/mobile (limited import)""]
    end

    subgraph "Views"
        ViewsPkg[""packages/views""]
    end

    subgraph "CoreUI"
        Core[""packages/core""]
        UI[""packages/ui""]
    end

    Web --> ViewsPkg
    Desktop --> ViewsPkg
    Mobile -.-> Core

    ViewsPkg --> Core
    ViewsPkg --> UI

    style Core fill:none,stroke:#000,stroke-width:2px
    style UI fill:none,stroke:#000,stroke-width:2px
    style ViewsPkg fill:none,stroke:#000,stroke-width:2px
```

*Figure 1: Monorepo Architecture and Dependency Layering.*

### Boundaries and Restrictions

- **`packages/core`**
  - *No UI code*, no `react-dom`, no browser globals like `localStorage` or direct React hooks.
  - Implements API clients, stores (Zustand), queries (TanStack Query), domain models, and utilities as plain TypeScript.
  - All side effects and persistence abstractions are injected through adapters.
  
- **`packages/ui`**
  - Purely design primitives: buttons, modals, typography, colors, animations, CSS tokens, and Tailwind utility extensions [packages/ui/package.json:12-35]().
  - No business logic or `@multica/core` dependencies.
  - Provides markdown components and rendering helpers used by `views`.
  
- **`packages/views`**
  - Aggregates UI features built with `@multica/core` data and `@multica/ui` primitives [packages/views/package.json:70-78]().
  - Implements page layouts, reusable modals, issue surfaces, agent UIs, and navigation abstractions [packages/views/package.json:11-68]().
  - Does not contain Zustand store implementations (those reside in `core`), nor framework-specific hooks like direct Next.js router usage. Instead, it uses navigation adapter interfaces for loose coupling with apps.
  
- **Apps Layer (`apps/web`, `apps/desktop`)**
  - Responsible for environment wiring, dependency injection, authentication context, and client-specific configurations.
  - Compose and render `@multica/views` components.
  
- **`apps/mobile`**
  - Has a more strict boundary restricting imports to `@multica/core` to avoid web-only dependencies.

Sources: [AGENTS.md:11-28](), [packages/core/package.json:1-142](), [packages/views/package.json:1-151](), [packages/ui/package.json:1-77]()

---

## Fine-Grained Package Exports and Subpaths

Each shared package utilizes explicit `"exports"` mappings in its `package.json` to define fine-grained public API subpaths. This supports optimized tree-shaking, clear domain boundaries, and selective import of features [packages/core/package.json:11-142](), [packages/views/package.json:11-68]().

```mermaid
graph LR
    Client[""apps/web or apps/desktop""]

    subgraph "CoreExports"
        Root["".""]
        Markdown[""./markdown""]
        API[""./api/*""]
        Workspace[""./workspace/*""]
        Issues[""./issues/*""]
        Chat[""./chat/*""]
        Agents[""./agents/*""]
        Projects[""./projects/*""]
        Others["(...) others"]
    end

    subgraph "ViewsExports"
        Navigation[""./navigation""]
        Editor[""./editor""]
        AgentsUI[""./agents""]
        ProjectsUI[""./projects/components""]
        Inbox[""./inbox""]
        Squads[""./squads/components""]
        Settings[""./settings""]
        OthersViews["(...) others"]
    end

    Client --> CoreExports
    Client --> ViewsExports
```

*Figure 2: Logical Export Subpaths for Core and Views packages.*

### `@multica/core` Exports Examples

- Root and core entry: `"."` → `./index.ts` [packages/core/package.json:11-12]()
- API client and schemas: `"./api"`, `"./api/client"`, `"./api/schema"`, `"./api/ws-client"` [packages/core/package.json:19-23]()
- Workspace domain: `"./workspace"`, `"./workspace/queries"`, `"./workspace/mutations"` [packages/core/package.json:26-28]()
- Issues domain: `"./issues"`, `"./issues/queries"`, `"./issues/mutations"`, `"./issues/surface/*"` [packages/core/package.json:41-53]()
- Inbox and notifications: `"./inbox"`, `"./notification-preferences"` [packages/core/package.json:60-68]()
- Agents, squads, runtimes, dashboard: `"./agents"`, `"./squads"`, `"./runtimes"`, `"./dashboard"` [packages/core/package.json:76-89]()
- Billing, plugins, properties, quick-actions, GitHub integration: multiple subpaths defined [packages/core/package.json:97-142]()

### `@multica/views` Exports Examples

- Navigation abstractions: `"./navigation"` [packages/views/package.json:12-12]()
- Editor features: `"./editor"` [packages/views/package.json:16-16]()
- Agents UI: `"./agents"` [packages/views/package.json:28-28]()
- Project components: `"./projects/components"` [packages/views/package.json:22-22]()
- Inbox, squad components, and modals: `"./inbox"`, `"./squads/components"`, `"./modals/create-issue"` [packages/views/package.json:24-42]()
- Common UI elements: `"./common/actor-avatar"`, `"./common/cli-install-command"` [packages/views/package.json:13-15]()
- Settings and integrations: `"./settings"`, `"./lark"`, `"./slack"`, `"./dingtalk"`, `"./wecom"`, `"./telegram"` [packages/views/package.json:52-58]()
- Localization and i18n: `"./locales"`, `"./i18n"` [packages/views/package.json:63-66]()
  
Consumers explicitly import subpaths to reduce bundle size and increase clarity.

Sources: [packages/core/package.json:11-142](), [packages/views/package.json:11-68](), [packages/ui/package.json:10-35]()

---

## Dependency Pinning via pnpm Catalogs

The project uses the `pnpm` workspace [pnpm-workspace.yaml]() and lockfile [pnpm-lock.yaml:1-111]() to maintain strict version consistency through the *catalog* feature, avoiding version drift in dependencies across the monorepo.

```mermaid
graph TD
    WS[""pnpm-workspace.yaml catalog definitions""] -->|Pins versions| Apps[""apps/*""]
    WS -->|Pins versions| Core[""packages/core""]
    WS -->|Pins versions| Views[""packages/views""]
    WS -->|Pins versions| UI[""packages/ui""]

    subgraph "Shared Dependency Versions"
        RQ["""@tanstack/react-query: ^5.96.2""]
        React[""react@19.2.3""]
        Zod[""zod@^4.1.5""]
        Zustand[""zustand@5.0.12""]
    end

    WS -.-> RQ
    WS -.-> React
    WS -.-> Zod
    WS -.-> Zustand

    style WS fill:none,stroke:#000,stroke-width:2px
    style React fill:none,stroke:#000,stroke-width:2px
    style RQ fill:none,stroke:#000,stroke-width:2px
    style Zod fill:none,stroke:#000,stroke-width:2px
    style Zustand fill:none,stroke:#000,stroke-width:2px
```

*Figure 3: pnpm Catalog Version Pinning Across the Workspace.*

### Mechanism Details

- Shared third-party dependencies like React, TanStack libraries, Zod, and Zustand are declared once in the pnpm catalog in the lockfile [pnpm-lock.yaml:7-111]().
- Each package refers to these fixed versions via the catalog specifier (`catalog:`), preventing accidental version divergence.
- Internal dependencies between workspace packages use `workspace:*` specifiers, enabling symlinked local development installs for fast iteration [pnpm-lock.yaml:183-193]().
- Turbo task graph and caching behavior in `turbo.json` define environment variables and task rules ensuring consistent incremental builds [turbo.json:1-83]().
- This setup drastically reduces build errors and package version mismatches in CI or local workflows.

Sources: [pnpm-workspace.yaml:1-3](), [pnpm-lock.yaml:7-111](), [turbo.json:1-83]()

---

# Summary

This monorepo layout creates an efficient, modular, and maintainable codebase for the Multica platform with:

- Clear separation of concerns: apps (platform targets) vs. shared packages (core logic, views, UI).
- Strict import rules enforcing dependency layering and portability across runtime environments.
- Fine-grained exports supporting selective and tree-shake-friendly client consumption.
- Robust dependency version pinning with a centralized catalog and Turbo orchestration ensuring CI integrity.

Together, these practices enable scalable development of Multica’s complex AI-native project management client ecosystems.

---

# Appendix: Entity Mapping Diagrams

### Mapping Natural Language System Names to Code Entities

```mermaid
flowchart LR
  subgraph "NaturalLanguageSpace"
    ML1[""Web Client""]
    ML2[""Desktop Client""]
    ML3[""Mobile Client""]
    ML4[""Core Logic""]
    ML5[""UI Primitives""]
    ML6[""Shared Views""]
  end

  subgraph "CodeEntitySpace"
    CE1[""apps/web""]
    CE2[""apps/desktop""]
    CE3[""apps/mobile""]
    CE4[""@multica/core""]
    CE5[""@multica/ui""]
    CE6[""@multica/views""]
  end

  ML1 --> CE1
  ML2 --> CE2
  ML3 --> CE3
  ML4 --> CE4
  ML5 --> CE5
  ML6 --> CE6

  subgraph "Impls"
    CE1 --> CE6
    CE2 --> CE6
    CE3 -.-> CE4
    CE6 --> CE4
    CE6 --> CE5
  end
```
*Figure 4: Natural Language to Code Entity Mapping and Dependency Flow.*

### Code Import Boundaries and Package Roles

```mermaid
stateDiagram-v2
  [*] --> AppsLayer: "apps/web, apps/desktop, apps/mobile"

  AppsLayer --> ViewsPkg: "@multica/views"
  ViewsPkg --> CorePkg: "@multica/core"
  ViewsPkg --> UIPkg: "@multica/ui"

  note right of CorePkg
    Headless business logic,
    TanStack Query + Zustand stores,
    API clients, queries, mutations
  end note

  note right of UIPkg
    UI primitives,
    Design tokens,
    Tailwind integration,
    Markdown components
  end note

  note right of ViewsPkg
    Stateful feature UI,
    Page layouts,
    Modals, navigation,
    Feature components
  end note
```
*Figure 5: Package Roles and Import Boundaries.*

---

Sources:  
[package.json:2-68](), [pnpm-lock.yaml:1-111](), [pnpm-workspace.yaml:1-3](), [turbo.json:1-83](),  
[packages/core/package.json:1-142](), [packages/views/package.json:1-151](), [packages/ui/package.json:1-77](),  
[apps/web/app/layout.tsx]()

---

# Page: Go Backend

# Go Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [SELF_HOSTING_ADVANCED.md](SELF_HOSTING_ADVANCED.md)
- [apps/docs/content/docs/environment-variables.fr.mdx](apps/docs/content/docs/environment-variables.fr.mdx)
- [apps/docs/content/docs/environment-variables.ja.mdx](apps/docs/content/docs/environment-variables.ja.mdx)
- [apps/docs/content/docs/environment-variables.ko.mdx](apps/docs/content/docs/environment-variables.ko.mdx)
- [apps/docs/content/docs/environment-variables.mdx](apps/docs/content/docs/environment-variables.mdx)
- [apps/docs/content/docs/environment-variables.zh.mdx](apps/docs/content/docs/environment-variables.zh.mdx)
- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [deploy/helm/multica/Chart.yaml](deploy/helm/multica/Chart.yaml)
- [deploy/helm/multica/templates/_helpers.tpl](deploy/helm/multica/templates/_helpers.tpl)
- [deploy/helm/multica/templates/backend.yaml](deploy/helm/multica/templates/backend.yaml)
- [deploy/helm/multica/templates/configmap.yaml](deploy/helm/multica/templates/configmap.yaml)
- [deploy/helm/multica/templates/ingress.yaml](deploy/helm/multica/templates/ingress.yaml)
- [deploy/helm/multica/templates/postgres.yaml](deploy/helm/multica/templates/postgres.yaml)
- [deploy/helm/multica/values.yaml](deploy/helm/multica/values.yaml)
- [docker-compose.selfhost.yml](docker-compose.selfhost.yml)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [scripts/helm-config.test.sh](scripts/helm-config.test.sh)
- [scripts/selfhost-config.test.sh](scripts/selfhost-config.test.sh)
- [server/cmd/migrate/migrate_agent_runtime_last_seen_at_index_retirement_test.go](server/cmd/migrate/migrate_agent_runtime_last_seen_at_index_retirement_test.go)
- [server/cmd/server/main.go](server/cmd/server/main.go)
- [server/cmd/server/main_test.go](server/cmd/server/main_test.go)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/cmd/server/runtime_sweeper.go](server/cmd/server/runtime_sweeper.go)
- [server/cmd/server/runtime_sweeper_test.go](server/cmd/server/runtime_sweeper_test.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/internal/service/task_cancel_finalize_test.go](server/internal/service/task_cancel_finalize_test.go)
- [server/migrations/438_agent_runtime_online_last_seen_index.down.sql](server/migrations/438_agent_runtime_online_last_seen_index.down.sql)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



The Multica Go backend is the core server responsible for API delivery, AI agent task orchestration, and real-time synchronization with clients. It employs a modular architecture that cleanly separates HTTP routing and middleware, handler logic, business services, real-time event dispatch, and the database persistence layer.

---

## Server Entrypoint and Router

Server startup begins in `server/cmd/server/main.go`, which initializes the PostgreSQL connection pool (`pgxpool`) and sets up core runtime components including the real-time `Hub` and internal event `Bus` [server/cmd/server/main.go:20-38](). The HTTP router is constructed using `NewRouterWithOptions` from `server/cmd/server/router.go` [server/cmd/server/router.go:1-62]().

A background goroutine runs the runtime sweeper loop that monitors registered agent runtimes for staleness, marks offline runtimes, and fails stuck tasks to maintain system health [server/cmd/server/runtime_sweeper.go:1-50]().

### Router Configuration and Middleware Stack

The backend’s HTTP API uses the `chi/v5` router with a layered middleware stack and well-defined route groups:

- **Public Auth Routes**: Endpoints such as code requests and verification provide passwordless magic-link authentication. These routes are open to unauthenticated users [server/cmd/server/router.go:106-116]().
- **Daemon API Routes**: Used by local AI agent runtimes, secured via daemon token authentication middleware (`daemon_auth`). Support task claiming and runtime status updates [server/cmd/server/router.go:106-116]().
- **Protected Workspace API Routes**: Require JWT-based authentication and workspace membership validation middleware. Encompass workspace-scoped app features including issues, projects, agents, etc. [server/cmd/server/router.go:106-116]().

Key middlewares include:

1. **Request ID and Logging**: Standard `chi` middleware with enhanced structured logging.
2. **CORS Policy Enforcement**: Allowed origins configured by `CORS_ALLOWED_ORIGINS` or fallback to `FRONTEND_ORIGIN` [server/cmd/server/router.go:118-139]().
3. **Authentication Validation**: JWT and Personal Access Token (PAT) verification [server/cmd/server/router.go:69-87]().
4. **Workspace Membership Enforcement**: Ensures user is a member of the workspace targeted by the request.

For full route and middleware details, see the child page [API Handlers and Routing](#2.1).

Sources: [server/cmd/server/main.go:15-38](), [server/cmd/server/router.go:69-139](), [server/cmd/server/runtime_sweeper.go:1-50]().

---

## Architecture Overview

The backend follows a layered architecture separating concerns clearly:

| Layer | Description | Relevant Packages / Files |
|---|---|---|
| **HTTP Entry Points** | Parse HTTP requests, validate input and auth, invoke business services, respond | `internal/handler` <br> e.g. `handler.go` [server/internal/handler/handler.go:1-48]() |
| **Business Logic Services** | Business workflows spanning database and external calls (e.g. TaskService) | `internal/service` <br> e.g. `server/internal/service/` |
| **Real-time Hub and Event Bus** | Handle WebSocket clients and broadcast internal events to connected users | `internal/realtime` <br> e.g. `server/internal/realtime/` |
| **Database Layer** | Type-safe Go bindings generated by `sqlc` for PostgreSQL queries | `pkg/db/generated` <br> SQL queries in `pkg/db/queries/` |

---

### Request Flow: Natural Language to Code Entities

This diagram shows the flow of an incoming HTTP API request through router, handlers, services, and database:

```mermaid
graph TD
    subgraph "HTTP Router and Middleware"
        A["main\n(server/cmd/server/router.go)"] --> B["Handler struct\n(internal/handler.Handler)"]
    end

    subgraph "Handler Layer"
        B --> C["TaskService, IssueService, etc.\n(internal/service)"]
    end

    subgraph "Database Layer (sqlc)"
        C --> D["db.Queries (generated by sqlc)"]
        D --> E[("PostgreSQL Database")]
    end
```

Sources: [server/cmd/server/router.go:1-62](), [server/internal/handler/handler.go:1-48](), [server/cmd/server/main.go:15-38]().

---

## Core Subsystems

### Authentication and Authorization

Multica backend supports passwordless authentication with magic-link codes sent by email. Clients request codes and exchange them for JWT tokens. Personal Access Tokens (PATs) enable CLI and API automation, while local agent runtimes authenticate with special daemon tokens (`mdt_` prefix) [server/cmd/server/router.go:69-87]().

Role-based access control and workspace membership validations enforce multi-tenant isolation. Workspace scope is identified via custom headers and protected by middleware [server/internal/handler/handler.go:68-135](), [server/cmd/server/router.go:69-87]().

For comprehensive implementation details, see [Authentication and Authorization](#2.2).

Sources: [server/cmd/server/router.go:69-87](), [server/internal/handler/handler.go:68-135]().

---

### Real-time Synchronization and WebSocket Hub

Real-time updates are handled by the `realtime.Hub` which manages WebSocket clients grouped by workspace and user. The hub listens to the internal event `Bus` and broadcasts messages to subscribed clients, enabling instant sync of issues, comments, tasks, and more [server/cmd/server/main.go:15-38]().

Agent runtimes use a dedicated `daemonws.Hub` to obtain tasks and deliver task execution status and events over WebSockets, supporting a responsive agent runtime lifecycle [server/cmd/server/main.go:15-38](), [server/internal/handler/handler.go:1-48]().

See [Real-time Hub and WebSocket](#2.3) for full details on rooms, client lifecycle, broadcast, and event protocol.

Sources: [server/cmd/server/main.go:15-38](), [server/internal/handler/handler.go:1-48]().

---

### Agent Task Orchestration and Runtime Management

AI agent task execution is orchestrated through:

- The task queue tracking task lifecycle states (queued, dispatched, running, completed, failed) [server/cmd/server/runtime_sweeper.go:1-50]().
- The runtime management monitoring heartbeat and statuses [server/cmd/server/runtime_sweeper.go:1-50]().

The task service manages enqueueing, claiming, updating, and cancellation workflows. Agent daemons poll task endpoints and update task state via API calls or WebSocket [server/cmd/server/router.go:1-62]().

```mermaid
graph LR
    subgraph "API Server"
        TS["internal/service.TaskService"] --> DB[("PostgreSQL Database")]
        TS --> DH["daemonws.Hub"]
    end

    subgraph "Agent Runtime (Daemon)"
        D["Agent Daemon Process"] --> TS
        D --> DH
    end
```

Sources: [server/internal/handler/handler.go:1-48](), [server/cmd/server/runtime_sweeper.go:1-50](), [server/cmd/server/router.go:1-62]().

---

### Database Layer

PostgreSQL serves as the persistent store with a schema covering:

- Workspaces and memberships for multi-tenant isolation
- Issues, comments, properties, and labels
- AI agents, runtimes, and tasks
- Projects, notifications, and more

The database layer uses `sqlc` to auto-generate type-safe Go code from SQL queries, located in `server/pkg/db/queries/`. This approach ensures robust, performant database interaction [server/internal/handler/handler.go:40-50]().

For migration history, query organization, and sqlc workflows, see [Database Layer (sqlc and Migrations)](#2.4).

Sources: [server/internal/handler/handler.go:40-50]().

---

## Associations: Natural Language to Code Entities

### System Concepts to Code Structure

```mermaid
graph TD
  User["User Request (HTTP API)"]
  Router["Chi Router\n(server/cmd/server/router.go)"]
  Middleware["Middleware Stack\n(RequestID, Logging, CORS, Auth, Membership)"]
  Handler["Handler Struct\n(internal/handler/handler.go)"]
  Services["Business Logic Services\n(internal/service/)"]
  RealTime["Real-time Hub\n(internal/realtime)"]
  DaemonWS["Daemon WebSocket Hub\n(internal/daemonws)"]
  DB["SQLC Queries\n(server/pkg/db/generated)"]
  PGDB["PostgreSQL Database"]

  User --> Router
  Router --> Middleware
  Middleware --> Handler
  Handler --> Services
  Services --> DB
  DB --> PGDB
  Services -->|Broadcast Events| RealTime
  Services -->|Task Notifications| DaemonWS
```

This diagram maps the external user request traversing router and middlewares into backend handlers that utilize services. Services read/write to the database via generated SQLC queries and emit events consumed by real-time and daemon websockets.

Sources: [server/cmd/server/router.go:1-139](), [server/internal/handler/handler.go:1-48](), [server/cmd/server/main.go:15-38]().

---

## Related Child Pages

This overview links to child pages with detailed documentation for Go backend subsystems:

- [API Handlers and Routing](#2.1)
- [Authentication and Authorization](#2.2)
- [Real-time Hub and WebSocket](#2.3)
- [Database Layer (sqlc and Migrations)](#2.4)

---

Sources:  
[server/cmd/server/main.go:15-38](),  
[server/cmd/server/router.go:1-139](),  
[server/internal/handler/handler.go:1-48](),  
[server/cmd/server/runtime_sweeper.go:1-50]()

---

# Page: API Handlers and Routing

# API Handlers and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/cmd/server/runtime_gc_test.go](server/cmd/server/runtime_gc_test.go)
- [server/internal/handler/daemon_runtime_access_test.go](server/internal/handler/daemon_runtime_access_test.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/internal/handler/runtime_unbind_preserves_data_test.go](server/internal/handler/runtime_unbind_preserves_data_test.go)
- [server/internal/metrics/business.go](server/internal/metrics/business.go)
- [server/internal/metrics/business_test.go](server/internal/metrics/business_test.go)
- [server/internal/metrics/labels.go](server/internal/metrics/labels.go)
- [server/internal/metrics/labels_test.go](server/internal/metrics/labels_test.go)
- [server/internal/service/runtime_claim_access_test.go](server/internal/service/runtime_claim_access_test.go)
- [server/internal/service/task_claim_decision.go](server/internal/service/task_claim_decision.go)
- [server/internal/service/task_claim_decision_db_test.go](server/internal/service/task_claim_decision_db_test.go)
- [server/internal/service/task_claim_decision_test.go](server/internal/service/task_claim_decision_test.go)
- [server/pkg/agent/zeroclaw_test.go](server/pkg/agent/zeroclaw_test.go)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



This page documents the API handlers and routing architecture of the Multica Go backend. The system uses the `go-chi/chi` router [server/cmd/server/router.go:14-15]() to serve an AI-native project management platform where resources are multi-tenant and workspace-scoped.

---

## Router Configuration and API Route Groups

All router setup, middleware wiring, and HTTP route declarations are located in `server/cmd/server/router.go`. The router organizes endpoints into distinct security domains using Chi route groups.

### API Route Groups Overview

| Route Group              | Path Prefix                         | Authentication                 | Purpose / Responsibilities                                                                                         |
|-------------------------|-----------------------------------|-------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **Public Authentication** | `/auth/*`                        | None                          | Magic-link authentication flows (`/send-code`, `/verify-code`) and session teardown.                               |
| **Daemon API**            | `/api/daemon/*`                  | Daemon token (prefixed `mdt_`) | Local agent daemon registration, heartbeats, long-polling task queue acquisition.                                  |
| **Public Config API**     | `/api/config`                   | None                          | Server version metadata, feature flag reporting, and public config info for clients [server/cmd/server/router.go:187-220](). |
| **Protected API (Global)**| `/api/*` (non-workspace routes) | JWT or Personal Access Token  | User profile management, global settings, and workspace creation.                                                  |
| **Workspace-Scoped API**  | `/api/workspaces/{workspaceId}/*`| JWT + Workspace membership   | Core domain APIs scoped to tenant workspaces: issues, agents, skills, projects, autopilots, squads, etc.           |
| **Plugin Bridge API**     | `/api/plugin-bridge/v1/*`       | Plugin Installation Token      | Action API endpoints for UI extensions and third-party plugin interaction with workspace resources                 |

The plugin bridge base path is defined as `pluginBridgePrefix = "/api/plugin-bridge/v1"` [server/cmd/server/router.go:61]().

Sources: [server/cmd/server/router.go:56-113](), [server/cmd/server/router.go:180-320]()

---

## Middleware Chain and Request Lifecycle

Requests traverse a layered middleware stack in the order configured in the router setup (`NewRouterWithOptions()`) [server/cmd/server/router.go:187-320]().

### Key Middleware Components

- **CORS Middleware**: Uses `corsAllowedHeaders` and `corsExposedHeaders` arrays to allow all headers sent by browser clients and expose specific response headers to JavaScript clients, preventing CORS preflight and header visibility issues. Important headers include custom `X-Workspace-ID`, `X-Agent-ID`, `Idempotency-Key`, and `X-Multica-Plugin-Installation` [server/cmd/server/router.go:66-101]().

- **Prometheus HTTP Metrics**: `obsmetrics.HTTPMetrics` instruments HTTP requests, capturing latency histograms, active requests, and HTTP status codes to the `/metrics` endpoint [server/cmd/server/router.go:330-345]().

- **Authentication Middleware (`middleware.Auth`)**: Validates JWT bearer tokens or Personal Access Tokens (PATs). Daemon API tokens (`mdt_` prefix) are handled separately. Upon validation, user claims are injected into request context [server/cmd/server/router.go:215-260]().

- **Workspace Membership Enforcement (`middleware.RequireWorkspaceMember`)**: Guards workspace-scoped routes ensuring the authenticated user is a member of the workspace referenced by the route (via `{workspaceId}` path param) [server/cmd/server/router.go:290-310]().

- **CloudFront Cookie Refresh (`middleware.RefreshCloudfrontCookie`)**: Sets signed cookies on responses for secure client-side retrieval of protected file attachments. It validates the CSRF token and user session, ensuring cookie freshness for fine-grained access control over attachment downloads [server/cmd/server/router.go:230-260]().

### Request Flow Diagram

```mermaid
sequenceDiagram
  participant Client as "ApiClient"
  participant Router as "ChiRouter"
  participant CORSMW as "CORS"
  participant MetricsMW as "HTTPMetrics"
  participant AuthMW as "Auth"
  participant MemberMW as "RequireWorkspaceMember"
  participant Handler as "Handler"

  Client->>Router: "GET /api/workspaces/{workspaceId}/issues"
  Router->>CORSMW: "Validate CORS Policy"
  CORSMW->>MetricsMW: "Start telemetry timing & counters"
  MetricsMW->>AuthMW: "Validate JWT/PAT or Daemon token"
  AuthMW->>MemberMW: "Verify User & Inject Context Claims"
  MemberMW->>Handler: "Authorize on Workspace Membership, Execute Handler"
  Handler-->>Client: "JSON Response (ListIssuesResponse)"
```

Sources: [server/cmd/server/router.go:66-101](), [server/cmd/server/router.go:187-345](), [packages/core/api/client.ts:1-50]()

---

## The `Handler` Struct Pattern

The backend consolidates endpoint logic within a central `handler.Handler` struct defined in `server/internal/handler/handler.go`. This struct encapsulates dependencies and service contexts necessary to process API requests cleanly.

### Key Dependencies Bundled in `Handler`

- **SQL Queries (`*db.Queries`)**: Generated strongly-typed queries from PostgreSQL schema via `sqlc` [server/pkg/db/generated/models.go:1-12]().
- **WebSocket Hubs**:
  - `realtime.Hub`: Manages realtime client workspace WebSocket connections and broadcasts.
  - `daemonws.Hub`: Handles WebSocket connections to local daemons for task execution.
- **Service Layer Components**:
  - `TaskService`: Provides task lifecycle operations.
  - `AutopilotService`: Manages autopilot AI agents and scheduled runs.
  - `EmailService`: Dispatches emails (e.g., magic link verification).
- **Analytics and Metrics Collector**:
  - `BusinessMetrics`: Captures domain-related metrics for observability and usage tracking.

### Handler Struct Dependency Graph

```mermaid
graph TD
  H[Handler]
  DbQ[Queries]
  RT[RealtimeHub]
  DH[DaemonHub]
  TS[TaskService]
  AS[AutopilotService]
  ES[EmailService]
  BM[BusinessMetrics]

  H --> DbQ
  H --> RT
  H --> DH
  H --> TS
  H --> AS
  H --> ES
  H --> BM
```

Each HTTP handler method is a member of `handler.Handler`, supporting clean dependency injection and encapsulated business logic.

Sources: [server/internal/handler/handler.go:40-181](), [server/pkg/db/generated/models.go:1-133]()

---

## Plugin-Bridge Base Paths and Actions

Multica supports a dedicated plugin bridge API tier exposed at the base path `/api/plugin-bridge/v1` (`pluginBridgePrefix`) for third-party plugins and UI extension integrations [server/cmd/server/router.go:58]().

### Registered Plugin Bridge Routes

The function `registerPluginActionRoutes()` wires the following key REST endpoints [server/cmd/server/router.go:106-116]():

| HTTP Method | Endpoint Path                            | Handler Method               | Description                                       |
|-------------|----------------------------------------|------------------------------|-------------------------------------------------|
| GET         | `/context`                             | `GetPluginContext`           | Retrieves context info for the plugin [server/cmd/server/router.go:107]().          |
| GET         | `/issues/{issueId}`                    | `GetPluginIssue`             | Fetch an issue with plugin-specific data [server/cmd/server/router.go:108]().       |
| PATCH       | `/issues/{issueId}`                    | `PatchPluginIssue`           | Modify an issue via plugins [server/cmd/server/router.go:109]().                      |
| GET         | `/issues/{issueId}/comments`           | `ListPluginComments`         | List comments on an issue for plugins [server/cmd/server/router.go:110]().         |
| POST        | `/issues/{issueId}/comments`           | `CreatePluginComment`        | Create a comment via plugin action [server/cmd/server/router.go:111]().              |
| GET         | `/storage/{scope}`                     | `ListPluginStorage`          | List storage keys scoped by plugin [server/cmd/server/router.go:112]().              |
| GET         | `/storage/{scope}/{key}`               | `GetPluginStorage`           | Get a stored value for a plugin [server/cmd/server/router.go:113]().                  |
| PUT         | `/storage/{scope}/{key}`               | `PutPluginStorage`           | Set a stored value for a plugin [server/cmd/server/router.go:114]().                  |
| DELETE      | `/storage/{scope}/{key}`               | `DeletePluginStorage`        | Remove a stored value for a plugin [server/cmd/server/router.go:115]().               |

This route group ensures plugin installations can perform authorized workspace operations within their granted scopes.

### Plugin Action Base URL Resolution

The base URL for plugin action callbacks can be controlled from environment variables for deployment flexibility [server/cmd/server/router.go:156-165]():

- `MULTICA_PLUGIN_API_URL`: When set, this dedicated host is used as the plugin API base URL.
- Fallback to `MULTICA_PUBLIC_URL` + public API base path if not set.
- If neither is set, the plugin bridge base URL is empty, primarily for local or self-hosted setups [server/cmd/server/router.go:152-162]().

Sources: [server/cmd/server/router.go:56-113](), [server/cmd/server/router.go:152-165]()

---

## Prometheus Metrics and Observability

Multica exposes an observability endpoint at `/metrics` that aggregates HTTP and business process metrics for monitoring and alerting [server/cmd/server/router.go:330-345]().

### Metric Subsystems

1. **HTTP Request Metrics (`obsmetrics.HTTPMetrics`)**:
    - Captures request latencies, concurrency (active requests), counts by status code, method, and endpoint.
    - Provides histograms for latency and request durations.
  
2. **Business Metrics (`server/internal/metrics/business.go`)**:
    - Tracks domain-specific events such as task queue wait times, token usage counts, LLM call totals, autopilot run stats, etc.
    - Uses strict label name validation (`businessMetricLabels`) to limit cardinality and prevent cardinality explosions.
    - Explicitly forbids sensitive identifiers (workspace_id, user_id, issue_id, and others) as metric labels [server/internal/metrics/labels.go:40-127]().

### Metric Labeling

The allowed metric labels are tightly controlled to preserve observability without sensitive information leaking or cardinality issues. This enforcement ensures Prometheus metrics remain performant and useful.

The `/metrics` HTTP handler is integrated into the main router and exposes Prometheus scrape endpoint [server/cmd/server/router.go:330-345]().

Sources: [server/cmd/server/router.go:330-345](), [server/internal/metrics/labels.go:40-127]()

---

# Mapping Natural Language Concepts to Code Entities

### Diagram 1: API Route Groups to Code Entities

```mermaid
graph LR
  PublicAuth["PublicAuthGroup"]
  DaemonAPI["DaemonAPIGroup"]
  PublicConfig["PublicConfigAPI"]
  GlobalAPI["GlobalProtectedAPI"]
  WorkspaceAPI["WorkspaceScopedAPI"]
  PluginBridgeAPI["PluginBridgeAPI"]

  Router["chi.Mux"]

  AuthMW["middleware.Auth"]
  MemberGuardMW["middleware.RequireWorkspaceMember"]
  RefreshCookieMW["middleware.RefreshCloudfrontCookie"]

  Handler["handler.Handler"]

  PluginRoutes["registerPluginActionRoutes"]

  Router -->|Group| PublicAuth
  Router -->|Group| DaemonAPI
  Router -->|Group| PublicConfig
  Router -->|Group| GlobalAPI
  Router -->|Group| WorkspaceAPI
  Router -->|Group| PluginBridgeAPI

  GlobalAPI --> AuthMW
  WorkspaceAPI --> AuthMW --> MemberGuardMW --> Handler
  PluginBridgeAPI -->|Plugin Token Auth| Handler
  PluginBridgeAPI --> PluginRoutes

  RefreshCookieMW --> WorkspaceAPI
```

Sources: [server/cmd/server/router.go:56-113](), [server/cmd/server/router.go:180-320](), [server/internal/handler/handler.go:40-181]()

---

### Diagram 2: Middleware Chain and Handler Flow

```mermaid
graph TD
  Client["ApiClient"] --> Router
  Router --> CORSMiddleware["cors.Handler"]

  CORSMiddleware --> PrometheusMetrics["obsmetrics.HTTPMetrics"]
  PrometheusMetrics --> Authentication["middleware.Auth"]
  Authentication --> WorkspaceMembership["middleware.RequireWorkspaceMember"]
  WorkspaceMembership --> CloudFrontCookie["middleware.RefreshCloudfrontCookie"]
  CloudFrontCookie --> Handler["handler.Handler"]

  Handler --> DbQueries["db.Queries"]
  Handler --> RealtimeHub["realtime.Hub"]
  Handler --> DaemonHub["daemonws.Hub"]
```

Sources: [server/cmd/server/router.go:66-101](), [server/cmd/server/router.go:187-320](), [server/internal/handler/handler.go:40-181]()

---

# Summary

- The backend API routes are organized into clear route groups for public auth, daemon API, global authenticated API, workspace-scoped APIs, and plugin bridge APIs [server/cmd/server/router.go:56-113]().
- The middleware chain enforces CORS, captures Prometheus metrics, authenticates via JWT/PAT or daemon tokens, and restricts workspace-scoped endpoints to members [server/cmd/server/router.go:66-101](), [server/cmd/server/router.go:187-345]().
- The centralized `handler.Handler` struct pattern bundles all dependencies for individual route handlers, facilitating modular and testable business logic [server/internal/handler/handler.go:40-181]().
- A dedicated plugin bridge path (`/api/plugin-bridge/v1`) exposes plugin integration capability with secure token authentication and scoped workspace access [server/cmd/server/router.go:61](), [server/cmd/server/router.go:106-116]().
- Observability is handled comprehensively via HTTP request metrics and application-specific business metrics exposed in Prometheus format with strict label control to avoid cardinality issues [server/cmd/server/router.go:330-345](), [server/internal/metrics/labels.go:40-127]().

Sources:  
- [server/cmd/server/router.go:1-179](), [server/cmd/server/router.go:180-345](),  
- [server/internal/handler/handler.go:1-181](),  
- [server/pkg/db/generated/models.go:1-133](),  
- [server/internal/metrics/labels.go:40-127]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/cmd/server/source_context_actor_integration_test.go](server/cmd/server/source_context_actor_integration_test.go)
- [server/internal/auth/cloud_pat.go](server/internal/auth/cloud_pat.go)
- [server/internal/auth/cloud_pat_test.go](server/internal/auth/cloud_pat_test.go)
- [server/internal/auth/cookie.go](server/internal/auth/cookie.go)
- [server/internal/auth/cookie_test.go](server/internal/auth/cookie_test.go)
- [server/internal/auth/jwt.go](server/internal/auth/jwt.go)
- [server/internal/cloudruntime/client.go](server/internal/cloudruntime/client.go)
- [server/internal/cloudruntime/client_test.go](server/internal/cloudruntime/client_test.go)
- [server/internal/handler/actor_guards.go](server/internal/handler/actor_guards.go)
- [server/internal/handler/actor_guards_test.go](server/internal/handler/actor_guards_test.go)
- [server/internal/handler/auth.go](server/internal/handler/auth.go)
- [server/internal/handler/cloud_runtime.go](server/internal/handler/cloud_runtime.go)
- [server/internal/handler/cloud_runtime_test.go](server/internal/handler/cloud_runtime_test.go)
- [server/internal/handler/daemon_token_legacy_owner_test.go](server/internal/handler/daemon_token_legacy_owner_test.go)
- [server/internal/middleware/auth.go](server/internal/middleware/auth.go)
- [server/internal/middleware/auth_test.go](server/internal/middleware/auth_test.go)
- [server/internal/middleware/cloudfront.go](server/internal/middleware/cloudfront.go)
- [server/internal/middleware/cloudfront_test.go](server/internal/middleware/cloudfront_test.go)
- [server/internal/middleware/daemon_auth.go](server/internal/middleware/daemon_auth.go)
- [server/internal/middleware/daemon_auth_test.go](server/internal/middleware/daemon_auth_test.go)
- [server/internal/middleware/task_token_workspace.go](server/internal/middleware/task_token_workspace.go)
- [server/internal/middleware/task_token_workspace_test.go](server/internal/middleware/task_token_workspace_test.go)
- [server/internal/middleware/workspace.go](server/internal/middleware/workspace.go)
- [server/pkg/db/generated/daemon_token.sql.go](server/pkg/db/generated/daemon_token.sql.go)
- [server/pkg/db/queries/daemon_token.sql](server/pkg/db/queries/daemon_token.sql)

</details>



Multica implements a multi-tiered authentication and authorization system designed to support human users across web, desktop, and CLI environments, alongside autonomous agents operating via local daemons or cloud runtimes. The system utilizes a passwordless magic-link flow for primary user authentication, JWT tokens for session persistence, CloudFront signed cookies for static asset isolation, and specialized token types (`mul_`, `mdt_`, `mat_`, `mcn_`) for long-lived CLI, daemon, task execution, and fleet access. Authorization is strictly enforced via workspace membership middleware, role-based access control (RBAC), and invitation admission gates.

Sources:  
[server/internal/handler/auth.go:1-184]()  
[server/internal/middleware/auth.go:1-110]()  

---

## Magic-Link Authentication and JWT Issuance

### Passwordless Flow (Email Code)

Multica uses a passwordless verification mechanism where human users authenticate via a 6-digit numeric code sent to their email address.

- **Send Code (`POST /api/auth/send-code`):** This endpoint, implemented in `Handler.SendCode`, generates a cryptographically secure 6-digit numeric verification code by reading 4 random bytes, converting to a number modulo 1,000,000, and zero-padding to 6 digits [server/internal/handler/auth.go:124-131](). In development environments, a static dev verification code can be set via the environment variable `MULTICA_DEV_VERIFICATION_CODE` for easier testing [server/internal/handler/auth.go:133-144]().
  
- **Verify Code (`POST /api/auth/verify-code`):** The `Handler.VerifyCode` method receives the email and code, checks validity, and then calls `findOrCreateUser` which either resolves the existing user or creates a new one if signup is allowed and not disabled [server/internal/handler/auth.go:190-203](). It handles signup restrictions and temp-disabled users carefully.

- **JWT Issuance:** Upon successful verification, a JWT is issued containing:
  - `sub`: user ID (UUID string)
  - `email`: user email
  - `name`: user name
  - `sid`: session ID generated by `auth.NewSessionID()` to allow session renewal without invalidating CSRF tokens in other tabs.
  - `exp` and `iat`: JWT expiry and issued-at times.

The JWT is signed with an HS256 secret obtained from the environment (with production safeguards on weak secrets). JWT TTL is configured in `auth.AuthTokenTTL()` [server/internal/handler/auth.go:162-184](). The login response returns the JWT token string and user metadata.

### Verification Workflow Diagram

```mermaid
sequenceDiagram
    participant U as "User"
    participant F as "LoginPage"
    participant H as "Handler"
    participant D as "PostgreSQL"

    U->>F: "Submit Email"
    F->>H: "POST /api/auth/send-code"
    H->>H: "generateCode()"
    H-->>U: "Email Verification Code"
    U->>F: "Submit 6-digit Code"
    F->>H: "POST /api/auth/verify-code"
    H->>D: "findOrCreateUser()"
    H->>H: "issueJWT()"
    H-->>F: "LoginResponse (Token + User)"
```

Sources:  
[server/internal/handler/auth.go:124-144]()  
[server/internal/handler/auth.go:162-184]()  
[server/internal/handler/auth.go:190-203]()

---

## Token Taxonomy and Authentication Middlewares

### Token Prefix Routing

Multica uses distinct token prefixes to determine verification logic:

| Token Type             | Prefix  | Middleware           | Scope / Use Case                                    |
|------------------------|---------|----------------------|----------------------------------------------------|
| Session JWT            | `ey...` | `middleware.Auth`    | Web & Desktop browser/app sessions                  |
| Personal Access Token   | `mul_`  | `middleware.Auth`    | CLI and long-lived user automation                   |
| Daemon Token           | `mdt_`  | `middleware.DaemonAuth` | Local agent daemon runtime communication           |
| Task Token             | `mat_`  | `middleware.Auth`    | Single-purpose token injected into agent task runs  |
| Cloud Fleet PAT        | `mcn_`  | `middleware.Auth` / `DaemonAuth` | Multica Cloud Node runtimes                    |

Tokens are hashed with SHA-256 for database lookups to avoid storing raw tokens, using `auth.HashToken()` [server/internal/auth/jwt.go:91-95]().

### Middleware Enforcement

- **`middleware.Auth`**: Handles user authentication via the `Authorization: Bearer <token>` header or a `multica_auth` HttpOnly cookie containing a JWT. Cookie-based auth enforces CSRF validation on unsafe HTTP methods. The middleware strips untrusted client headers such as `X-Actor-Source`, `X-Agent-ID`, and `X-Task-ID` to prevent spoofing. The token is verified either as a JWT, a personal access token (PAT), or an agent task token (`mat_`). Cloud Fleet PATs (`mcn_`) are validated by contacting the external Cloud Fleet service [server/internal/middleware/auth.go:34-98]().

- **`middleware.DaemonAuth`**: Specifically authenticates daemon tokens with the prefix `mdt_`. It validates tokens against the daemon_token database table or cache (`auth.DaemonTokenCache`). If not matched, it falls back to PAT or JWT validation for backward compatibility. It injects daemon workspace and daemon IDs into the request context for downstream use [server/internal/middleware/daemon_auth.go:101-136]().

### Authentication Token Handling Diagram

```mermaid
graph TD
  subgraph Tokens
    JWT["Session JWT (ey...)"]
    PAT["Personal Access Token (mul_)"]
    MDT["Daemon Token (mdt_)"]
    MAT["Task Token (mat_)"]
    MCN["Cloud Fleet PAT (mcn_)"]
  end

  subgraph Middleware
    AuthM["middleware.Auth"]
    DaemonAuthM["middleware.DaemonAuth"]
  end

  JWT --> AuthM
  PAT --> AuthM
  MAT --> AuthM
  MDT --> DaemonAuthM
  MCN --> AuthM
  MCN --> DaemonAuthM
```

Sources:  
[server/internal/auth/jwt.go:60-95]()  
[server/internal/middleware/auth.go:34-110]()  
[server/internal/middleware/daemon_auth.go:101-136]()

---

## CloudFront Signed Cookies and CDN Integration

To secure static attachments and assets hosted behind a Content Delivery Network, Multica issues and refreshes CloudFront signed cookies.

- **`middleware.RefreshCloudFrontCookies`**: Automatically inspects requests for `CloudFront-Policy` cookies. If missing on authenticated browser requests (and session renewal has not already issued new ones), it generates signed cookies using an RSA private key configuration [server/internal/middleware/cloudfront.go:27-46]().
- **Cookieless Exemption**: First-party clients such as the CLI (`cli`) and local daemon (`daemon`) send `X-Client-Platform` headers that bypass cookie generation entirely, avoiding expensive cryptographic signing operations on background API worker threads [server/internal/middleware/cloudfront.go:49-64]().

Sources:  
[server/internal/middleware/cloudfront.go:27-64]()  

---

## Workspace Membership, Roles, and Invitations

### Workspace Membership Middleware and Role Enforcement

Endpoints scoped to a workspace require verification that the user is a member of that workspace. Middleware reads workspace identifiers via `ResolveWorkspaceIDFromRequest` or `resolveWorkspaceUUID`, supporting slug headers (`X-Workspace-Slug`), slug query parameters, and fallback UUIDs [server/internal/middleware/workspace.go:68-97](), [server/internal/middleware/workspace.go:115-152]().

Roles implemented are:

| Role   | Capabilities                                        |
|--------|----------------------------------------------------|
| Owner  | Full admin: workspace settings, billing, members   |
| Admin  | Manage metadata, send/revoke invitations           |
| Member | Standard access to workspace features               |

### Invitation System and Share Links

Membership onboarding uses invitation workflows rather than instant additions:

- **Invitation Creation:** Endpoints handle invite lifecycle, checking existing membership, seat capacities, and expiration policies.
- **Invitation States:** Statuses include `pending`, `accepted`, `declined`, and `expired`.

Sources:  
[server/internal/middleware/workspace.go:68-152]()  

---

## Code Entity Space Mapping

### Authentication and Token Flow Architecture

```mermaid
graph TD
  subgraph Handlers["server/internal/handler"]
    SC["SendCode"]
    VC["VerifyCode"]
    IJ["issueJWT"]
  end

  subgraph Middlewares["server/internal/middleware"]
    AM["Auth"]
    DAM["DaemonAuth"]
  end

  subgraph AuthInternals["server/internal/auth"]
    HT["HashToken"]
    GAT["GenerateAgentTaskToken"]
    GDT["GenerateDaemonToken"]
  end

  subgraph Database["server/pkg/db/generated"]
    GDB["GetDaemonTokenByHash"]
    GUE["GetUserByEmail"]
  end

  SC --> VC
  VC --> IJ
  AM --> HT
  DAM --> GDB
  GDB --> GUE
  GAT --> AM
  GDT --> DAM
```

Sources:  
[server/internal/handler/auth.go:114-184]()  
[server/internal/middleware/auth.go:34-138]()  
[server/internal/middleware/daemon_auth.go:101-136]()  
[server/internal/auth/jwt.go:60-95]()  

### Session and Security Boundary Mapping

```mermaid
graph TD
  subgraph Client["Client Requests"]
    WEB["Next.js Web / Desktop Apps"]
    CLI["Multica CLI / Daemon"]
  end

  subgraph SecurityLayer["Security Enforcement"]
    CSRF["auth.ValidateCSRF"]
    COOKIE["multica_auth Cookie"]
    BEARER["Authorization Bearer Header"]
  end

  subgraph ServerMiddlewares["Middleware Routing"]
    MA["middleware.Auth"]
    MDA["middleware.DaemonAuth"]
  end

  WEB --> COOKIE
  WEB --> BEARER
  CLI --> BEARER
  COOKIE --> CSRF
  CSRF --> MA
  BEARER --> MA
  BEARER --> MDA
```

Sources:  
[server/internal/middleware/auth.go:34-98]()  
[server/internal/middleware/daemon_auth.go:101-136]()  
[server/internal/middleware/cloudfront.go:27-46]()

---

# Page: Real-time Hub and WebSocket

# Real-time Hub and WebSocket

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/analytics/benign-exceptions.test.ts](packages/core/analytics/benign-exceptions.test.ts)
- [packages/core/analytics/benign-exceptions.ts](packages/core/analytics/benign-exceptions.ts)
- [packages/core/api/ws-client.test.ts](packages/core/api/ws-client.test.ts)
- [packages/core/api/ws-client.ts](packages/core/api/ws-client.ts)
- [server/cmd/server/integration_test.go](server/cmd/server/integration_test.go)
- [server/cmd/server/notification_listeners.go](server/cmd/server/notification_listeners.go)
- [server/cmd/server/notification_listeners_test.go](server/cmd/server/notification_listeners_test.go)
- [server/cmd/server/scope_authorizer.go](server/cmd/server/scope_authorizer.go)
- [server/cmd/server/scope_authorizer_test.go](server/cmd/server/scope_authorizer_test.go)
- [server/internal/daemon/coauthor_enabled_test.go](server/internal/daemon/coauthor_enabled_test.go)
- [server/internal/daemon/profile_path_executable_test.go](server/internal/daemon/profile_path_executable_test.go)
- [server/internal/daemon/runtime_isolation_test.go](server/internal/daemon/runtime_isolation_test.go)
- [server/internal/daemon/runtime_profile_drift_test.go](server/internal/daemon/runtime_profile_drift_test.go)
- [server/internal/daemon/runtime_profile_test.go](server/internal/daemon/runtime_profile_test.go)
- [server/internal/daemon/wakeup.go](server/internal/daemon/wakeup.go)
- [server/internal/daemon/wakeup_test.go](server/internal/daemon/wakeup_test.go)
- [server/internal/daemonws/hub.go](server/internal/daemonws/hub.go)
- [server/internal/daemonws/hub_test.go](server/internal/daemonws/hub_test.go)
- [server/internal/daemonws/rpc_completion.go](server/internal/daemonws/rpc_completion.go)
- [server/internal/daemonws/rpc_dispatch_test.go](server/internal/daemonws/rpc_dispatch_test.go)
- [server/internal/handler/daemon_batch_claim_deadline_test.go](server/internal/handler/daemon_batch_claim_deadline_test.go)
- [server/internal/handler/daemon_batch_claim_notifications_test.go](server/internal/handler/daemon_batch_claim_notifications_test.go)
- [server/internal/handler/daemon_batch_claim_recovery_test.go](server/internal/handler/daemon_batch_claim_recovery_test.go)
- [server/internal/handler/daemon_batch_claim_test.go](server/internal/handler/daemon_batch_claim_test.go)
- [server/internal/handler/handler_test.go](server/internal/handler/handler_test.go)
- [server/internal/handler/inbox.go](server/internal/handler/inbox.go)
- [server/internal/handler/inbox_test.go](server/internal/handler/inbox_test.go)
- [server/internal/handler/project_issue_stats_test.go](server/internal/handler/project_issue_stats_test.go)
- [server/internal/handler/task_terminal_wakeup_test.go](server/internal/handler/task_terminal_wakeup_test.go)
- [server/internal/issueguard/duplicate_test.go](server/internal/issueguard/duplicate_test.go)
- [server/internal/realtime/hub.go](server/internal/realtime/hub.go)
- [server/internal/realtime/hub_send_teardown_test.go](server/internal/realtime/hub_send_teardown_test.go)
- [server/internal/realtime/hub_test.go](server/internal/realtime/hub_test.go)
- [server/internal/service/task_notify_test.go](server/internal/service/task_notify_test.go)
- [server/pkg/db/generated/inbox.sql.go](server/pkg/db/generated/inbox.sql.go)
- [server/pkg/db/queries/inbox.sql](server/pkg/db/queries/inbox.sql)

</details>



This page details the real-time communication architecture and implementation within Multica's Go backend and TypeScript client packages. It covers `realtime.Hub`, workspace-scoped and resource-scoped rooms, client lifecycle management, event broadcasting via `events.Bus`, the daemon wakeup and control WebSocket connections (`server/internal/daemon/wakeup.go`), server-side notification listeners (`server/cmd/server/notification_listeners.go`), and the client-side `WSClient` implementation (`packages/core/api/ws-client.ts`).

---

## Architecture and Data Flow

Multica uses an event-driven real-time infrastructure to propagate state changes across web, desktop, and mobile clients, as well as local agent daemons. The `realtime.Hub` manages WebSocket connections grouped by workspace and resource scopes.

```mermaid
graph TD
    API["API Handlers\n(server/internal/handler/handler.go)"] -->|"publishes event"| Bus["events.Bus\n(server/internal/events/bus.go)"]
    Bus -->|"fans out"| Hub["realtime.Hub\n(server/internal/realtime/hub.go)"]
    Bus -->|"triggers"| NL["notification_listeners.go"]
    NL -->|"persists items"| DB[("PostgreSQL Inbox\ninbox_item table")]
    Hub -->|"broadcasts frames"| WS["gorilla/websocket\nConnections"]
    WS -->|"received by"| Client["WSClient\n(packages/core/api/ws-client.ts)"]
    DaemonWS["Daemon Wakeup Loop\n(server/internal/daemon/wakeup.go)"] -->|"connects to server"| DaemonAuth["Daemon Auth Middleware\n(server/internal/handler/daemon_ws.go)"]
```
Sources: `[server/cmd/server/integration_test.go:70-78]`, `[server/cmd/server/notification_listeners.go:1-174]`, `[server/internal/realtime/hub.go:1-205]`, `[server/internal/daemon/wakeup.go:46-178]`

---

## Backend Real-time Hub Implementation

### `realtime.Hub` and Workspace-Scoped Rooms

The `realtime.Hub` structure manages concurrent client connections, workspace memberships, and resource-scoped room subscriptions (`[server/internal/realtime/hub.go:1-205]()`).

- **Client Registration & Lifecycle**: Clients connect through an upgrade route and send an initial authentication frame or cookie. The hub manages registration and unregistration asynchronously via channels (`[server/internal/realtime/hub_test.go:193-206]()`).
- **Scopes and Rooms**: Subscriptions are managed via composite scope keys (`workspaceID:scopeType:scopeID`). Supported scopes include tasks, chat sessions, and project boards.
- **Scope Authorizer**: Pluggable implementations of the `ScopeAuthorizer` interface verify whether a given user or client has permission to listen to a specific resource scope before registering them (`[server/internal/realtime/hub.go:47-49]`, `[server/internal/realtime/hub_test.go:143-184]()`).
- **Origin Security**: Cross-origin checks validate against allowed origins (`ALLOWED_ORIGINS`) and trusted proxies (`MULTICA_TRUSTED_PROXIES`), while native clients with matching host headers bypass CORS constraints (`[server/internal/realtime/hub.go:51-198]()`).

```mermaid
graph TD
    ClientConn["Client WebSocket Connection"] -->|"1. sends auth frame"| HubVerify["realtime.Hub authentication"]
    HubVerify -->|"2. checks workspace membership"| MembershipCheck["MembershipChecker"]
    HubVerify -->|"3. authorizes resource scope"| ScopeAuth["ScopeAuthorizer.AuthorizeScope"]
    ScopeAuth -->|"approved"| RoomSub["Add to Subscription Map"]
    ScopeAuth -->|"denied"| ErrFrame["Send subscribe_error frame"]
```
Sources: `[server/internal/realtime/hub.go:23-50]`, `[server/internal/realtime/hub.go:165-198]`, `[server/internal/realtime/hub_test.go:143-184]`

---

### Internal Event Bus (`events.Bus`)

The `events.Bus` package decouples domain event producers (such as issue CRUD handlers, comment mutations, and task runners) from consumers like `realtime.Hub` and notification listeners (`[server/cmd/server/integration_test.go:70-78]()`). 

- Producers publish events containing metadata (`WorkspaceID`, `ActorType`, `ActorID`) and a typed payload.
- `realtime.Hub` subscribes to broadcast channels, converting domain events into WebSocket frames sent to active workspace connections.

Sources: `[server/cmd/server/integration_test.go:70-78]`, `[server/cmd/server/notification_listeners.go:9-15]`

---

### Notification Listeners and Inbox Integration

Notification listeners hook into `events.Bus` to evaluate whether domain events should generate persistent items in the PostgreSQL `inbox_item` table (`[server/cmd/server/notification_listeners.go:1-174]()`, `[server/pkg/db/generated/inbox.sql.go:92-98]()`).

- **Mention Parsing**: Markdown contents are parsed for `@mention` tags to notify specific users, members, or agents (`[server/cmd/server/notification_listeners.go:61-70]()`).
- **Subscriber Filtering**: Evaluates subscription reasons (e.g. `delegated`, assignee, creator) and filters out routine progress updates unless an explicit handoff status (such as review or blocked) is reached (`[server/cmd/server/notification_listeners.go:122-171]()`).
- **Parent Bubbling**: Certain critical events bubble up from sub-issues to parent issue subscribers (`[server/cmd/server/notification_listeners.go:72-78]()`).

Sources: `[server/cmd/server/notification_listeners.go:1-174]`, `[server/pkg/db/generated/inbox.sql.go:92-98]`, `[server/pkg/db/queries/inbox.sql:92-106]`

---

### Daemon Wakeup Hub

Local AI agent daemons maintain a specialized control WebSocket connection to receive task dispatch hints and runtime synchronization events (`[server/internal/daemon/wakeup.go:46-178]()`).

- **Payload Capacities**: Uses an expanded read limit (`taskWakeupReadLimit` set to 64 MiB) to accommodate large JSON batches containing agent instructions, file attachments, and skill configurations (`[server/internal/daemon/wakeup.go:25-34]()`).
- **Reconnection & Backoff**: Implements exponential backoff with jitter and automatic fallback to HTTP polling if WebSocket connectivity is interrupted (`[server/internal/daemon/wakeup.go:46-77]`, `[server/internal/daemon/wakeup.go:99-137]()`).

Sources: `[server/internal/daemon/wakeup.go:20-178]`

---

## Frontend WebSocket Client (`WSClient`)

Client-side real-time synchronization is handled by `WSClient` in `[packages/core/api/ws-client.ts:35-167]()`.

- **Upgrade Identity**: Attaches platform, version, and OS headers/query parameters during WebSocket handshake (`[packages/core/api/ws-client.ts:29-52]`, `[packages/core/api/ws-client.test.ts:39-65]()`).
- **Resilient Message Parsing**: JSON payloads are safely parsed and validated against expected frame structures, dropping malformed frames defensively to prevent client-side exception loops (`[packages/core/api/ws-client.ts:113-142]`, `[packages/core/api/ws-client.test.ts:135-185]()`).
- **Automatic Reconnection**: Implements backoff retry loops for unexpected disconnects.

Sources: `[packages/core/api/ws-client.ts:35-167]`, `[packages/core/api/ws-client.test.ts:39-185]`

---

## Protocol and Data Flow Entity Map

```mermaid
graph TD
    WSEvent["WSEventType Protocol\n(server/pkg/protocol/messages.go)"] -->|"transmitted via"| WSClient["WSClient\n(packages/core/api/ws-client.ts)"]
    WSClient -->|"dispatches to"| StoreHandlers["TanStack Query / Zustand stores\n(packages/core/api/ws-client.ts:148-157)"]
    DaemonWakeup["taskWakeupLoop\n(server/internal/daemon/wakeup.go:46)"] -->|"receives dispatch"| DaemonExec["Daemon Execution Engine"]
    NotificationListener["registerNotificationListeners\n(server/cmd/server/notification_listeners.go:84)"] -->|"inserts into"| InboxQuery["CreateInboxItem\n(server/pkg/db/queries/inbox.sql:92)"]
```
Sources: `[packages/core/api/ws-client.ts:143-157]`, `[server/cmd/server/notification_listeners.go:80-86]`, `[server/internal/daemon/wakeup.go:46-78]`, `[server/pkg/db/queries/inbox.sql:92-106]`

---

## References

- `server/internal/realtime/hub.go` (`[server/internal/realtime/hub.go:1-205]()`)
- `server/internal/realtime/hub_test.go` (`[server/internal/realtime/hub_test.go:94-235]()`)
- `server/cmd/server/integration_test.go` (`[server/cmd/server/integration_test.go:70-78]()`)
- `server/cmd/server/notification_listeners.go` (`[server/cmd/server/notification_listeners.go:1-174]()`)
- `server/internal/daemon/wakeup.go` (`[server/internal/daemon/wakeup.go:46-178]()`)
- `packages/core/api/ws-client.ts` (`[packages/core/api/ws-client.ts:35-167]()`)
- `packages/core/api/ws-client.test.ts` (`[packages/core/api/ws-client.test.ts:39-185]()`)
- `server/pkg/db/queries/inbox.sql` (`[server/pkg/db/queries/inbox.sql:92-106]()`)

---

# Page: Database Layer (sqlc and Migrations)

# Database Layer (sqlc and Migrations)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/issues/cache-coordinator.test.ts](packages/core/issues/cache-coordinator.test.ts)
- [packages/core/issues/cache-coordinator.ts](packages/core/issues/cache-coordinator.ts)
- [packages/core/issues/delete-cache.ts](packages/core/issues/delete-cache.ts)
- [packages/core/issues/mutations.test.tsx](packages/core/issues/mutations.test.tsx)
- [packages/core/issues/mutations.ts](packages/core/issues/mutations.ts)
- [packages/core/issues/queries.test.ts](packages/core/issues/queries.test.ts)
- [packages/core/issues/queries.ts](packages/core/issues/queries.ts)
- [packages/core/issues/revision-realtime.test.ts](packages/core/issues/revision-realtime.test.ts)
- [packages/core/issues/ws-updaters.test.ts](packages/core/issues/ws-updaters.test.ts)
- [packages/core/issues/ws-updaters.ts](packages/core/issues/ws-updaters.ts)
- [packages/core/realtime/use-realtime-sync-comment.test.tsx](packages/core/realtime/use-realtime-sync-comment.test.tsx)
- [packages/core/types/api.ts](packages/core/types/api.ts)
- [packages/views/issues/hooks/use-issue-timeline.test.tsx](packages/views/issues/hooks/use-issue-timeline.test.tsx)
- [packages/views/issues/hooks/use-issue-timeline.ts](packages/views/issues/hooks/use-issue-timeline.ts)
- [server/cmd/migrate/README.md](server/cmd/migrate/README.md)
- [server/cmd/migrate/main.go](server/cmd/migrate/main.go)
- [server/cmd/migrate/migrate_chat_session_delete_indexes_test.go](server/cmd/migrate/migrate_chat_session_delete_indexes_test.go)
- [server/internal/handler/issue.go](server/internal/handler/issue.go)
- [server/internal/handler/workspace_delete_manifest_test.go](server/internal/handler/workspace_delete_manifest_test.go)
- [server/migrations/472_agent_task_queue_chat_session_index.down.sql](server/migrations/472_agent_task_queue_chat_session_index.down.sql)
- [server/migrations/472_agent_task_queue_chat_session_index.up.sql](server/migrations/472_agent_task_queue_chat_session_index.up.sql)
- [server/migrations/473_drop_agent_task_queue_chat_with_session_index.down.sql](server/migrations/473_drop_agent_task_queue_chat_with_session_index.down.sql)
- [server/migrations/473_drop_agent_task_queue_chat_with_session_index.up.sql](server/migrations/473_drop_agent_task_queue_chat_with_session_index.up.sql)
- [server/migrations/474_dingtalk_bot_identity_workspace_index.down.sql](server/migrations/474_dingtalk_bot_identity_workspace_index.down.sql)
- [server/migrations/474_dingtalk_bot_identity_workspace_index.up.sql](server/migrations/474_dingtalk_bot_identity_workspace_index.up.sql)
- [server/pkg/db/generated/issue.sql.go](server/pkg/db/generated/issue.sql.go)
- [server/pkg/db/generated/workspace_delete.sql.go](server/pkg/db/generated/workspace_delete.sql.go)
- [server/pkg/db/queries/issue.sql](server/pkg/db/queries/issue.sql)
- [server/pkg/db/queries/workspace_delete.sql](server/pkg/db/queries/workspace_delete.sql)

</details>



Multica uses **PostgreSQL** as its primary data store, leveraging **sqlc** for generating type-safe database query code and a robust migration-based system for managing schema evolution. This design tightly integrates the Go backend logic with the database schema, minimizing runtime query errors and streamlining development.

Sources: [server/pkg/db/generated/models.go:1-132](), [server/cmd/migrate/main.go:1-142]()

---

## sqlc Code-Generation Workflow

Multica follows a "SQL-first" development pattern. SQL queries and schema are authored explicitly, then compiled into Go code to enforce type safety and reduce manual boilerplate.

### Workflow Steps

1. **Schema via Migrations**  
   The database schema is defined and evolved exclusively through migration files located in `server/migrations/`. These SQL-based migration scripts are versioned and applied incrementally to the PostgreSQL database. For example, indexing the `agent_task_queue.issue_id` for query speed improvements is handled in migration files such as `279_agent_task_queue_issue_id_keyset_index.up.sql` [server/migrations/279_agent_task_queue_issue_id_keyset_index.up.sql:1-4](). Obsolete or redundant indices are dropped similarly [server/migrations/300_drop_redundant_issue_workspace_number_index.up.sql:1]().

2. **Domain-specific SQL Queries**  
   Queries are organized by feature/domain areas in `.sql` files inside the `server/pkg/db/queries/` directory. Each SQL statement is annotated with a `-- name:` comment, which sqlc uses to generate Go callable functions.

   Key query files include:  
   - `issue.sql`: Manages issue CRUD, filtering, and involved-user queries [server/pkg/db/queries/issue.sql:1-160]().  
   - `agent.sql`: Covers AI agent definitions, permissions, runtime bindings, and archival [server/pkg/db/queries/agent.sql:1-148]().  
   - `chat.sql`: Provides queries for chat session lifecycle and unread message tracking [server/pkg/db/queries/chat.sql:1-134]().  
   - `workspace_delete.sql`: Handles cascading deletes and cleanup when deleting workspaces [server/pkg/db/queries/workspace_delete.sql:1-20]().

3. **Generating Go Code**  
   Running `sqlc generate` produces:  
   - **Types** (`models.go`): Go structs that correspond 1:1 with database tables. For example, `Agent`, `Issue`, and `AgentTaskQueue` structs directly map to tables [server/pkg/db/generated/models.go:24-132]().  
   - **Query Methods** (`*.sql.go`): Typed Go methods implementing the SQL queries. For instance, `CancelAgentTasksByRuntimeOrAgent` and `CountActiveAgentsByRuntime` are generated against the `agent_task_queue` and `agent` tables [server/pkg/db/generated/runtime.sql.go:14-128]().  
   - **Querier Interface**: A consolidated interface listing all query methods for easy mocking and consistent usage.

### Query Organization Table

| Query File             | Purpose                                                                                                                           |
|------------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| `issue.sql`            | Issue management, filtering by status, priority, assignee, properties, and complex user-involvement queries [server/pkg/db/queries/issue.sql:1-160]() |
| `agent.sql`            | AI agent management, builder sessions, archival, and concurrency-safe runtime rebinding [server/pkg/db/queries/agent.sql:1-148]() |
| `chat.sql`             | Chat session CRUD, unread counts, message management, and session resume pointer [server/pkg/db/queries/chat.sql:1-134]() |
| `workspace_delete.sql` | Handles cascading deletes of workspace-related entities [server/pkg/db/queries/workspace_delete.sql:1-20]() |
| `runtime.sql`          | Queries around agent runtime lifecycle, visibility, and task cancellation [server/pkg/db/generated/runtime.sql.go:14-128]() |
| `workspace.sql`        | Workspace creation, listing, updating, and deletion queries [server/pkg/db/queries/workspace.sql:1-100]() |

Sources:  
[server/pkg/db/queries/issue.sql:1-160](), [server/pkg/db/queries/agent.sql:1-148](), [server/pkg/db/queries/chat.sql:1-134](), [server/pkg/db/queries/workspace_delete.sql:1-20](), [server/pkg/db/generated/runtime.sql.go:14-128]()

---

## Database Schema and Key Tables

Multica’s PostgreSQL schema supports multi-tenancy with strict workspace scoping. Every main entity references `workspace_id` to isolate data per workspace.

### Core Entity Mapping Diagram

This diagram bridges Natural Language product concepts to generated Go code entities (`db.Workspace`, `db.Issue`, etc.):

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Workspace["Workspace"]
        AIAgent["AIAgent"]
        Issue["IssueTicket"]
        AgentTask["AgentTask"]
        ChatSession["ChatSession"]
        Member["Member"]
        Runtime["AgentRuntime"]
    end

    subgraph "CodeEntitySpace"
        WorkspaceModel["db.Workspace"]
        AgentModel["db.Agent"]
        IssueModel["db.Issue"]
        TaskModel["db.AgentTaskQueue"]
        ChatSessionModel["db.ChatSession"]
        MemberModel["db.Member"]
        RuntimeModel["db.AgentRuntime"]
    end

    Workspace --> WorkspaceModel
    AIAgent --> AgentModel
    Issue --> IssueModel
    AgentTask --> TaskModel
    ChatSession --> ChatSessionModel
    Member --> MemberModel
    Runtime --> RuntimeModel

    WorkspaceModel -->|1:N| AgentModel
    WorkspaceModel -->|1:N| IssueModel
    WorkspaceModel -->|1:N| RuntimeModel
    IssueModel -->|1:N| TaskModel
    ChatSessionModel -->|1:N| TaskModel
    WorkspaceModel -->|1:N| MemberModel
```

Sources: [server/pkg/db/generated/models.go:13-132](), [server/pkg/db/queries/issue.sql:8-11](), [server/pkg/db/queries/runtime.sql:1-97]()

### Key Tables Summary

| Table Name          | Role                              | Notable Fields and Notes                                                                                                   |
|---------------------|----------------------------------|----------------------------------------------------------------------------------------------------------------------------|
| `workspace`          | Multi-tenant workspace container | Columns: `id`, `slug`, `issue_prefix`, `issue_counter`, `settings`, `repos` [server/pkg/db/generated/models.go:1-50]()      |
| `issue`              | Core unit of work (ticket)        | Columns: `id`, `number`, `status`, `priority`, `assignee_id`, `metadata`, `properties` [server/pkg/db/queries/issue.sql:8-11]() |
| `agent`              | AI Team member                   | Columns: `id`, `instructions`, `runtime_id`, `permission_mode`, `composio_toolkit_allowlist` [server/pkg/db/generated/models.go:24-56]() |
| `agent_task_queue`   | Agent execution queue            | Columns: `id`, `agent_id`, `status`, `runtime_id`, `work_dir`, cancellation support [server/pkg/db/generated/runtime.sql.go:14-128]() |
| `chat_session`       | Context for chat conversations  | Columns: `id`, `agent_id`, `creator_id`, `status` [server/pkg/db/generated/models.go:58-64]()                                |
| `member`             | Workspace members                | Columns: `id`, `workspace_id`, `user_id`, `role`, `status` [server/pkg/db/generated/models.go:13-75]()                       |
| `agent_runtime`      | Agent runtime metadata and state | Includes visibility settings, association with daemon, status, and owner [server/pkg/db/queries/runtime.sql:1-97]()          |

Sources: [server/pkg/db/generated/models.go:13-132](), [server/pkg/db/queries/issue.sql:8-11](), [server/pkg/db/generated/runtime.sql.go:14-128]()

---

## Migration History and Migrate Command

Multica manages schema evolution via versioned SQL scripts located in `server/migrations/`, executed via the `cmd/migrate` utility implemented in `server/cmd/migrate/main.go`. This migration runner handles the full lifecycle of schema upgrades and rollbacks with additional hooks and precautions.

### Migration Mechanics

- **Versioned SQL Files**: Each migration contains `.up.sql` and `.down.sql` files to perform upgrades and rollbacks respectively. The runner applies these in version order against the database.

- **Pre-migration Hooks**: Certain migrations require data migrations or fixups before the schema change is applied. These hooks run outside the main migration transaction and are idempotent to prevent partial application. Examples include backfilling task usage hourly aggregates before rollups or reconciling attribution constraints to prevent fail-closed blocking [server/cmd/migrate/main.go:24-112]().

- **Concurrent Index Build Safety**: Many migrations build indexes using `CREATE INDEX CONCURRENTLY` to avoid locking large tables for writes. However, interrupted concurrent builds can leave invalid indexes behind. The migration runner maps such migrations to specific hooks that clean up left-over invalid index relations before retrying to ensure successful and repeatable upgrades [server/cmd/migrate/main.go:113-142]().

- **Extensive Migration History**: The project contains over 1100 migration scripts reflecting years of iterative schema design and performance tuning.

### Migration Workflow Diagram

```mermaid
flowchart TD
    Start["StartMigrationRun"]
    GetPending["GetPendingMigrations"]
    ForEachMigration["IterateOverPendingMigrations"]
    PreHook["RunPreMigrationHook"]
    ConditionCheck["EvaluateMigrationCondition"]
    ExecuteSQL["ExecuteMigrationSQL"]
    Cleanup["ConcurrentIndexCleanup"]
    MarkApplied["MarkMigrationApplied"]
    End["CompleteMigrationRun"]

    Start --> GetPending
    GetPending --> ForEachMigration
    ForEachMigration --> PreHook
    PreHook --> ConditionCheck
    ConditionCheck -->|Apply| ExecuteSQL
    ConditionCheck -->|Skip| MarkApplied
    ExecuteSQL --> Cleanup
    Cleanup --> MarkApplied
    MarkApplied --> ForEachMigration
    ForEachMigration --> End
```

Sources: [server/cmd/migrate/main.go:1-142]()

---

## Queries Organization in `pkg/db/queries/`

Multica organizes its SQL queries semantically by feature domains for modular development and maintenance.

- **Agent Queries (`agent.sql`)**: Contains queries managing AI agents, their state transitions, archival, and concurrency-safe runtime rebinding operations [server/pkg/db/queries/agent.sql:1-148]().

- **Issue Queries (`issue.sql`)**: Implements the core issue lifecycle, filters for statuses, priorities, assignees, involved users, and complex property filtering. Enforces workspace scoping and row-level concurrency controls [server/pkg/db/queries/issue.sql:1-147]().

- **Chat Queries (`chat.sql`)**: Manages chat session CRUD, unread message calculations, pointers to resume unread messages, and cleanup [server/pkg/db/queries/chat.sql:1-134]().

- **Workspace Delete Queries (`workspace_delete.sql`)**: Contains bottom-up deletion logic clearing all workspace-related data ensuring no orphaned rows remain after workspace removal [server/pkg/db/queries/workspace_delete.sql:1-20]().

- **Runtime Queries (`runtime.sql`)**: Deals with registration, visibility, heartbeat leasing, and task cancellation tied to agent runtimes and their daemons [server/pkg/db/queries/runtime.sql:1-97]().

Sources: [server/pkg/db/queries/issue.sql:1-147](), [server/pkg/db/queries/runtime.sql:1-97](), [server/pkg/db/queries/workspace_delete.sql:1-20]()

---

## Data Flow Example: Issue Lifecycle

The following sequence diagram bridges Frontend mutation hooks (`packages/core/issues/mutations.ts`), Backend API handlers (`server/internal/handler/issue.go`), sqlc generated query structs (`db.Queries`), PostgreSQL, and TanStack Query caches:

```mermaid
sequenceDiagram
    participant Frontend as "packages/core/issues/mutations.ts"
    participant Handler as "server/internal/handler/issue.go"
    participant DB as "db.Queries"
    participant Postgres as "PostgreSQL"
    participant Cache as "TanStack Query Cache"

    Frontend->>Handler: POST /api/issues (CreateIssueRequest)
    Handler->>DB: CreateIssue(ctx, req)
    DB->>Postgres: INSERT INTO issue RETURNING *
    Postgres-->>DB: New issue row
    DB-->>Handler: db.Issue struct
    Handler-->>Frontend: JSON IssueResponse
    Frontend->>Cache: Update issues cache optimistically
```

Sources: [server/internal/handler/issue.go:1-100](), [server/pkg/db/queries/issue.sql:1-147](), [packages/core/issues/mutations.ts:1-172]()

---

## Multi-Tenant Isolation and Data Safety

Multica enforces strict tenant boundaries in all database queries to protect workspace data privacy and integrity:

- All critical queries include `workspace_id` in `WHERE` clauses, preventing cross-tenant data leaks by limiting results to the caller’s current workspace [server/pkg/db/queries/issue.sql:1-13]().

- Concurrency control is handled via PostgreSQL row-level locks (`FOR UPDATE`, `FOR NO KEY UPDATE`, `FOR KEY SHARE`) within key transactions to serialize updates on shared entities such as issues and the agent task queues [server/pkg/db/queries/issue.sql:104-136]().

- Soft deletion patterns using timestamps are employed where applicable to retain historical records and avoid dangling references.

- Migration pre-hooks and concurrency-aware cleanup ensure that schema changes won't cause service disruptions even in the presence of partial migrations or interrupted index builds [server/cmd/migrate/main.go:24-142]().

Sources: [server/pkg/db/queries/issue.sql:1-13](), [server/pkg/db/queries/issue.sql:104-136](), [server/cmd/migrate/main.go:24-142]()

---

# References

- SQL query definitions: `server/pkg/db/queries/`  
- Generated Go query bindings and models: `server/pkg/db/generated/`  
- Migration scripts and hooks: `server/migrations/`, `server/cmd/migrate/main.go`  
- Frontend cache sync implementation: `packages/core/realtime/use-realtime-sync.ts`

Sources: [server/pkg/db/queries/issue.sql:1-147](), [server/pkg/db/generated/models.go:1-132](), [server/cmd/migrate/main.go:1-142](), [packages/core/realtime/use-realtime-sync.ts:1-180]()

---

# Page: Frontend Clients and Shared Views

# Frontend Clients and Shared Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/desktop/.env.staging](apps/desktop/.env.staging)
- [apps/desktop/.gitignore](apps/desktop/.gitignore)
- [apps/desktop/electron.vite.config.ts](apps/desktop/electron.vite.config.ts)
- [apps/desktop/src/renderer/index.html](apps/desktop/src/renderer/index.html)
- [apps/desktop/src/renderer/src/globals.css](apps/desktop/src/renderer/src/globals.css)
- [apps/desktop/src/renderer/src/main.tsx](apps/desktop/src/renderer/src/main.tsx)
- [apps/desktop/tsconfig.json](apps/desktop/tsconfig.json)
- [apps/desktop/tsconfig.node.json](apps/desktop/tsconfig.node.json)
- [apps/mobile/.env.staging](apps/mobile/.env.staging)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/components/google-analytics.test.tsx](apps/web/components/google-analytics.test.tsx)
- [apps/web/components/google-analytics.tsx](apps/web/components/google-analytics.tsx)
- [apps/web/config/google-analytics.test.ts](apps/web/config/google-analytics.test.ts)
- [apps/web/config/google-analytics.ts](apps/web/config/google-analytics.ts)
- [apps/web/lib/google-analytics.ts](apps/web/lib/google-analytics.ts)
- [deploy/helm/multica/templates/frontend.yaml](deploy/helm/multica/templates/frontend.yaml)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/ui/markdown/Markdown.tsx](packages/ui/markdown/Markdown.tsx)
- [packages/ui/markdown/index.ts](packages/ui/markdown/index.ts)
- [packages/ui/markdown/linkify.ts](packages/ui/markdown/linkify.ts)
- [packages/ui/markdown/markdown.css](packages/ui/markdown/markdown.css)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/views/editor/bubble-menu.tsx](packages/views/editor/bubble-menu.tsx)
- [packages/views/editor/extensions/index.ts](packages/views/editor/extensions/index.ts)
- [packages/views/editor/readonly-content.test.tsx](packages/views/editor/readonly-content.test.tsx)
- [packages/views/editor/readonly-content.tsx](packages/views/editor/readonly-content.tsx)
- [packages/views/editor/styles/prose.css](packages/views/editor/styles/prose.css)
- [packages/views/editor/utils/preprocess-links.test.ts](packages/views/editor/utils/preprocess-links.test.ts)
- [packages/views/editor/utils/preprocess.ts](packages/views/editor/utils/preprocess.ts)
- [packages/views/package.json](packages/views/package.json)
- [packages/views/rich-content/rich-table.tsx](packages/views/rich-content/rich-table.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



The Multica client tier is designed as a modular, high-performance frontend architecture spanning multiple surfaces, primarily the Next.js web application (`apps/web`) and the Electron desktop client (`apps/desktop`). It employs a layered monorepo structure managed by `pnpm` to maximize code reuse and consistency across platforms, while isolating concerns for maintainability and extensibility [pnpm-lock.yaml:1-14](), [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-146](), [packages/ui/package.json:1-77](). 

The overall frontend is composed of four key tiers:

| Tier                      | Description                                                    | Code Location                      |
|---------------------------|----------------------------------------------------------------|----------------------------------|
| **`apps/web`**            | Next.js App Router application handling SSR, routing, and global layout (`RootLayout`) | `apps/web/app/layout.tsx`         |
| **`packages/views`**      | Platform-agnostic React page components, shared UI patterns, rich text editor modules, i18n dictionaries | `packages/views`                  |
| **`packages/core`**       | Headless application logic: API clients (`ApiClient`), data stores (`Zustand`), TanStack Query hooks, business logic and validation | `packages/core`                   |
| **`packages/ui`**         | Design system primitives (`@multica/ui`), Tailwind CSS tokens (`tokens.css`), utility components | `packages/ui`                    |

Sources: [pnpm-lock.yaml:1-14](), [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-146](), [packages/ui/package.json:1-77]()

---

## 3.1. Authentication and Layout

Frontend authentication starts in the Next.js `RootLayout` [apps/web/app/layout.tsx:130-147](), which sets up key providers including theme, localization, and the core context wrappers responsible for API base URLs and WebSocket URLs configuration.

JWT-based authentication tokens are managed securely at this level and hydrated into global auth and workspace contexts, initializing user session state. Route protection guards prevent unauthorized access to workspace-scoped pages, redirecting users seamlessly to login or no-access views when necessary.

The application layout is composed of a dashboard shell featuring navigational elements like the collapsible and fully interactive `AppSidebar` [packages/views/layout/app-sidebar.tsx](), which dynamically computes workspace paths, renders active navigation states, and manages workspace and issue status data. Sidebar items also integrate with global state slices for chat, pins, and notifications.

For detailed implementation, see [Authentication and Layout](#3.1).

Sources: [apps/web/app/layout.tsx:130-147](), [packages/views/package.json:46-48]()

---

## 3.2. State Management and Stores

Multica's frontend state management combines the power of **TanStack Query** for server state with **Zustand** for local, client-only reactive state stores, ensuring smooth separation of concerns and consistency.

- **TanStack Query** manages caching, invalidation, and re-fetching for backend data entities: workspaces, issues, chat sessions, and more, via typed query keys and shared options [pnpm-lock.yaml:18-20]().
- **Zustand stores** encapsulate client state like authentication, active workspace, view preferences, quick-create UI state, recent issues cache, and chat control [pnpm-lock.yaml:108-110]().

Stores follow a naming and domain isolation pattern, with cross-store coordination for workflows such as workspace switching or cache patching to avoid infinite re-renders and stale data bugs.

For in-depth coverage, see [State Management and Stores](#3.2).

Sources: [pnpm-lock.yaml:18-110](), [packages/core/package.json:1-146]()

---

## 3.3. API Client and Real-time Sync

Communication with the backend employs a hybrid model combining a classic REST `ApiClient` and a bidirectional WebSocket `WSClient` residing in `packages/core/api` [packages/core/package.json:19-23](). 

The REST client enriches outgoing requests with the required authentication headers and validates responses at runtime with Zod schemas to enforce API contract integrity and guard against backend schema drift [pnpm-lock.yaml:105-107]().

For real-time updates, the WebSocket client listens for event streams and dispatches updates to cache patchers or invalidators which immediately update the TanStack Query cache, yielding real-time synchronization for issues, chats, notifications, and workspace events. The `useRealtimeSync` hook centralizes this logic.

See [API Client and Real-time Sync](#3.3) for technical details.

Sources: [pnpm-lock.yaml:105-107](), [packages/core/package.json:19-23]()

---

## 3.4. Rich Text Editor and Attachments UI

Editing of issues, comments, and autopilot instructions is powered by the **Tiptap** rich-text editor wrapped inside `packages/views/editor` [packages/views/package.json:16,79-99](). The primary editor component `ContentEditor` supports a wide range of rich Markdown features including:

- Mention suggestions and slash command extensions [packages/views/editor/extensions/index.ts:40-47]().
- Markdown paste processing and math rendering (LaTeX with KaTeX) [packages/views/editor/extensions/index.ts:54](), [packages/views/editor/readonly-content.test.tsx:101-121]().
- Mermaid diagram generation and syntax-highlighted code blocks [packages/views/editor/extensions/index.ts:24,63](), [packages/views/editor/readonly-content.test.tsx:72-79]().
- Specialized nodes for attachments with preview modals and download hooks [packages/views/editor/extensions/index.ts:58-59]().
- Consistent prose styling aligned with the overall design system [packages/views/editor/extensions/index.ts:19]().

Legacy callers for readonly rendering use the compatibility wrapper `ReadonlyContent` which forwards to a canonical shared `RichContent` module [packages/views/editor/readonly-content.tsx:32-46]().

For detailed editing features, see [Rich Text Editor and Attachments UI](#3.4).

Sources: [packages/views/package.json:16,79-99](), [packages/views/editor/readonly-content.tsx:32-46](), [packages/views/editor/extensions/index.ts:19-63](), [packages/views/editor/readonly-content.test.tsx:72-121]()

---

## 3.5. Design System, i18n and UI Lab

The visual and interaction design is encapsulated in `packages/ui`, which offers:

- **UI primitives**: accessible React components for common UI patterns including buttons, dialogs, tooltips, sidebar controls, etc. [packages/ui/package.json:12-14]().
- **Design tokens**: Tailwind CSS tokens defined under `tokens.css` to ensure consistent theming and spacing [packages/ui/package.json:29]().
- **Internationalization**: multiple language JSON dictionaries (`en`, `zh-Hans`, `ko`, `ja`, `fr`) are maintained in `packages/views/locales` with automatic parity tests to ensure UI text consistency [packages/views/package.json:65]().

Developers also have access to `apps/ui-lab`, a playground app for experimenting and visual testing UI components in isolation.

For further details, see [Design System, i18n and UI Lab](#3.5).

Sources: [packages/ui/package.json:12-29](), [packages/views/package.json:65]()

---

### Client Tier Architecture Diagram

```mermaid
graph TD
    subgraph "Next.js App [apps/web]"
        RootLayout["RootLayout (apps/web/app/layout.tsx)"]
        WebProviders["WebProviders (apps/web/components)"]
    end

    subgraph "Shared Views [packages/views]"
        AppSidebar["AppSidebar (packages/views/layout/app-sidebar.tsx)"]
        Editor["ContentEditor (packages/views/editor)"]
        ReadonlyContent["ReadonlyContent (packages/views/editor/readonly-content.tsx)"]
        ActorAvatar["ActorAvatar (packages/views/common/actor-avatar.tsx)"]
    end

    subgraph "Core Data Layer [packages/core]"
        ApiClient["ApiClient (packages/core/api/client.ts)"]
        WSClient["WSClient (packages/core/api/ws-client.ts)"]
        AuthStore["useAuthStore (packages/core/auth)"]
        WorkspaceStore["useWorkspaceStore (packages/core/workspace)"]
    end

    subgraph "Design System [packages/ui]"
        UIPrimitives["UI Primitives (packages/ui/components/ui)"]
        Tokens["Tailwind Tokens CSS (packages/ui/styles/tokens.css)"]
    end

    RootLayout --> WebProviders
    WebProviders --> AuthStore
    WebProviders --> WorkspaceStore
    AppSidebar --> AuthStore
    AppSidebar --> WorkspaceStore
    AppSidebar --> ApiClient
    Editor --> ApiClient
    ReadonlyContent --> ApiClient
    ActorAvatar --> UIPrimitives
    AppSidebar --> UIPrimitives
    UIPrimitives --> Tokens
```

Sources: [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-142](), [packages/ui/package.json:1-35](), [packages/views/editor/readonly-content.tsx:1-46]()

---

### Entity and State Mapping Diagram

```mermaid
classDiagram
    class NextWebEntry {
        +RootLayout()
        +WebProviders()
    }
    class SharedViewComponents {
        +AppSidebar()
        +ContentEditor()
        +ReadonlyContent()
        +ActorAvatar()
    }
    class CoreDataLayer {
        +ApiClient
        +WSClient
        +useAuthStore
        +useWorkspaceStore
    }
    class DesignSystemUI {
        +TailwindTokens
        +UIPrimitives
    }

    NextWebEntry --> SharedViewComponents : "Renders and orchestrates"
    SharedViewComponents --> CoreDataLayer : "Data queries and mutations"
    SharedViewComponents --> DesignSystemUI : "UI styling and primitives"
    CoreDataLayer --> DesignSystemUI : "Styling independent"
```

Sources: [apps/web/app/layout.tsx:1-171](), [packages/views/package.json:1-151](), [packages/core/package.json:1-142](), [packages/ui/package.json:1-35]()

---

This page serves as a parent overview for the frontend client codebase. For detailed technical descriptions and examples, please refer to the following child pages:
- [Authentication and Layout](#3.1) — Frontend auth flow: login page, JWT storage, AuthInitializer/CoreProvider, dashboard layout and guard, app sidebar, workspace hydration, no-access page.
- [State Management and Stores](#3.2) — TanStack Query keys/options plus Zustand stores (auth, workspace, view-store, quick-create, recent-issues, chat). Store conventions, cache coordinator, workspace-switch synchronization.
- [API Client and Real-time Sync](#3.3) — ApiClient (REST) and WSClient in packages/core/api, Zod schemas with defensive parsing, WS updaters, useRealtimeSync cache patching and invalidation.
- [Rich Text Editor and Attachments UI](#3.4) — Document packages/views/editor: Tiptap ContentEditor, readonly-content, extensions (mention suggestion, slash commands, markdown paste, math, mermaid, code blocks), attachment nodes, preview modals, download hooks, and prose styling.
- [Design System, i18n and UI Lab](#3.5) — packages/ui primitives and tokens.css, Tailwind v4 setup, packages/views/locales JSON dictionaries (en/zh-Hans/ko/ja/fr) and i18n parity tests, common components (actor avatar, pickers), and the apps/ui-lab component playground.

---

# Page: Authentication and Layout

# Authentication and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/data/inbox-schema.test.ts](apps/mobile/data/inbox-schema.test.ts)
- [apps/mobile/data/mutations/inbox.ts](apps/mobile/data/mutations/inbox.ts)
- [apps/mobile/data/queries/inbox.ts](apps/mobile/data/queries/inbox.ts)
- [apps/mobile/data/realtime/inbox-ws-updaters.test.ts](apps/mobile/data/realtime/inbox-ws-updaters.test.ts)
- [apps/mobile/data/realtime/inbox-ws-updaters.ts](apps/mobile/data/realtime/inbox-ws-updaters.ts)
- [apps/mobile/data/realtime/use-inbox-realtime.ts](apps/mobile/data/realtime/use-inbox-realtime.ts)
- [apps/web/app/(auth)/login/page.test.tsx](apps/web/app/(auth)/login/page.test.tsx)
- [apps/web/app/(auth)/login/page.tsx](apps/web/app/(auth)/login/page.tsx)
- [apps/web/app/(auth)/onboarding/page.tsx](apps/web/app/(auth)/onboarding/page.tsx)
- [apps/web/app/auth/callback/callback-error.test.ts](apps/web/app/auth/callback/callback-error.test.ts)
- [apps/web/app/auth/callback/callback-error.ts](apps/web/app/auth/callback/callback-error.ts)
- [apps/web/app/auth/callback/page.test.tsx](apps/web/app/auth/callback/page.test.tsx)
- [apps/web/app/auth/callback/page.tsx](apps/web/app/auth/callback/page.tsx)
- [apps/web/app/emergency-locale.ts](apps/web/app/emergency-locale.ts)
- [apps/web/app/not-found.test.tsx](apps/web/app/not-found.test.tsx)
- [apps/web/app/not-found.tsx](apps/web/app/not-found.tsx)
- [apps/web/test/setup.ts](apps/web/test/setup.ts)
- [packages/core/drafts/cleanup-registry.ts](packages/core/drafts/cleanup-registry.ts)
- [packages/core/inbox/badge-convergence.test.tsx](packages/core/inbox/badge-convergence.test.tsx)
- [packages/core/inbox/mutations.test.tsx](packages/core/inbox/mutations.test.tsx)
- [packages/core/inbox/mutations.ts](packages/core/inbox/mutations.ts)
- [packages/core/inbox/queries.test.ts](packages/core/inbox/queries.test.ts)
- [packages/core/inbox/queries.ts](packages/core/inbox/queries.ts)
- [packages/core/inbox/unread-summary-visibility.test.tsx](packages/core/inbox/unread-summary-visibility.test.tsx)
- [packages/core/inbox/ws-updaters.test.ts](packages/core/inbox/ws-updaters.test.ts)
- [packages/core/inbox/ws-updaters.ts](packages/core/inbox/ws-updaters.ts)
- [packages/core/paths/resolve.test.ts](packages/core/paths/resolve.test.ts)
- [packages/core/paths/resolve.ts](packages/core/paths/resolve.ts)
- [packages/core/realtime/use-realtime-sync-inbox.test.tsx](packages/core/realtime/use-realtime-sync-inbox.test.tsx)
- [packages/ui/components/ui/skeleton.tsx](packages/ui/components/ui/skeleton.tsx)
- [packages/views/auth/index.ts](packages/views/auth/index.ts)
- [packages/views/auth/login-page.test.tsx](packages/views/auth/login-page.test.tsx)
- [packages/views/auth/login-page.tsx](packages/views/auth/login-page.tsx)
- [packages/views/auth/use-logout.test.ts](packages/views/auth/use-logout.test.ts)
- [packages/views/auth/use-logout.ts](packages/views/auth/use-logout.ts)
- [packages/views/autopilots/components/schedule-editor/schedule-editor.test.tsx](packages/views/autopilots/components/schedule-editor/schedule-editor.test.tsx)
- [packages/views/layout/app-sidebar.test.tsx](packages/views/layout/app-sidebar.test.tsx)
- [packages/views/layout/app-sidebar.tsx](packages/views/layout/app-sidebar.tsx)
- [packages/views/layout/discord.tsx](packages/views/layout/discord.tsx)
- [packages/views/layout/help-launcher.test.tsx](packages/views/layout/help-launcher.test.tsx)
- [packages/views/layout/help-launcher.tsx](packages/views/layout/help-launcher.tsx)
- [packages/views/layout/join-discord-card.test.tsx](packages/views/layout/join-discord-card.test.tsx)
- [packages/views/layout/join-discord-card.tsx](packages/views/layout/join-discord-card.tsx)
- [packages/views/layout/route-data-prefetch.test.tsx](packages/views/layout/route-data-prefetch.test.tsx)
- [packages/views/layout/use-discord-card-dismissed.ts](packages/views/layout/use-discord-card-dismissed.ts)
- [packages/views/locales/en/layout.json](packages/views/locales/en/layout.json)
- [packages/views/locales/ja/layout.json](packages/views/locales/ja/layout.json)
- [packages/views/locales/ko/layout.json](packages/views/locales/ko/layout.json)
- [packages/views/locales/zh-Hans/layout.json](packages/views/locales/zh-Hans/layout.json)
- [packages/views/platform/use-desktop-unread-badge.ts](packages/views/platform/use-desktop-unread-badge.ts)
- [packages/views/search/search-command.visibility.test.tsx](packages/views/search/search-command.visibility.test.tsx)
- [packages/views/workspace/no-access-page.test.tsx](packages/views/workspace/no-access-page.test.tsx)
- [packages/views/workspace/no-access-page.tsx](packages/views/workspace/no-access-page.tsx)

</details>



This page details the frontend authentication flow, initialization lifecycle, dashboard layout, workspace hydration, and navigation structure in the Multica codebase. It covers the magic-link and Google OAuth login pages, token/cookie handling, CLI and desktop client handoffs, application startup via `CoreProvider` and `AuthInitializer`, workspace-scoped routing, the `AppSidebar` component, and layout guards.

---

## 1. Authentication Flow and Login Pages

Multica uses a passwordless magic-link login system combined with Google OAuth. The web dashboard, CLI tools, and desktop applications share a common authentication core with platform-specific entry points.

### Login View Implementation

The shared login form is implemented in `packages/views/auth/login-page.tsx` [[packages/views/auth/login-page.tsx:95-494]](), managing email entry, OTP verification steps, and CLI/desktop handoff logic. The web wrapper at `apps/web/app/(auth)/login/page.tsx` [[apps/web/app/(auth)/login/page.tsx:59-258]]() handles arrival redirects, session checks, and `multica://` deep-link handoffs for the desktop app.

Key steps in the login and verification flow:

1. **Email Entry & Code Request**: The user submits an email address. `LoginPage` calls `useAuthStore.getState().sendCode(email)`, which triggers a backend request to send a one-time passcode [packages/views/auth/login-page.tsx:170-195]().
2. **OTP Code Verification**: The user inputs the received code, invoking verification which trades the code for a JWT token via `useAuthStore` [packages/views/auth/login-page.tsx:202-237]().
3. **CLI Callback Validation**: When `cli_callback` query parameters are present, `validateCliCallback` ensures the callback URL points to a safe localhost or RFC 1918 private IP address before returning the token [packages/views/auth/login-page.tsx:77-91]().
4. **Google OAuth & Callback Route**: Google authentication routes through `apps/web/app/auth/callback/page.tsx` [apps/web/app/auth/callback/page.tsx:26-158](), which handles code exchanges, state parsing (including `platform:desktop`, `next:` URL retention, and CLI callback redirection), and workspace seeding into the TanStack Query cache [apps/web/app/auth/callback/page.tsx:53-152]().

#### Authentication Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant User as "UserBrowser"
    participant LoginPage as "LoginPage"
    participant AuthStore as "useAuthStore"
    participant ApiClient as "api"
    participant CallbackPage as "CallbackPage"

    User->>LoginPage: "Submit email"
    LoginPage->>AuthStore: "sendCode(email)"
    AuthStore->>ApiClient: "POST /api/auth/send-code"
    User->>LoginPage: "Submit OTP code"
    LoginPage->>AuthStore: "verifyCode(email, code)"
    AuthStore->>ApiClient: "POST /api/auth/verify-code"
    
    alt Google OAuth Flow
        User->>CallbackPage: "Redirect with code & state"
        CallbackPage->>ApiClient: "googleLogin(code, redirectUri)"
        ApiClient-->>CallbackPage: "JWT Token"
    end
```

Sources:
- `packages/views/auth/login-page.tsx` [[packages/views/auth/login-page.tsx:77-237]]()
- `apps/web/app/(auth)/login/page.tsx` [[apps/web/app/(auth)/login/page.tsx:59-151]]()
- `apps/web/app/auth/callback/page.tsx` [[apps/web/app/auth/callback/page.tsx:53-158]]()

---

## 2. Core Initialization (`CoreProvider` and `AuthInitializer`)

Frontend core infrastructure and runtime context are initialized through two key components:

- **`CoreProvider`**: Sets up API clients, authentication stores, localization dictionaries, and WebSocket client connections.
- **`AuthInitializer`**: Loads server configuration, feature flags, analytics initialization, and handles resilient configuration loading.

### CoreProvider and Singleton Lifecycle

Defined in `packages/core/platform/core-provider.tsx` [packages/core/platform/core-provider.tsx:54-138](), the `CoreProvider` initializes singletons for `ApiClient`, `AuthStore`, and `ChatStore`, binding an `onUnauthorized` callback to force logout on HTTP `401` responses.

### AuthInitializer

Living inside `packages/core/platform/auth-initializer.tsx` [packages/core/platform/auth-initializer.tsx:32-198](), `AuthInitializer` fetches runtime configuration from `/api/config`, hydrates the `configStore` with feature flags and server version details, and initializes analytics clients (such as PostHog) with retry handling.

#### Initialization Data Flow Diagram

```mermaid
graph TD
    CP["CoreProvider"] --> AI["AuthInitializer"]
    AI -->|Fetch config| CFG["configStore"]
    AI -->|Init analytics| PH["PostHogClient"]
    CP --> API["ApiClient"]
    CP --> AS["AuthStore"]
    API -->|401 Response| AS
    AS -->|Force Logout| SE["SessionExpiryState"]
```

Sources:
- `packages/core/platform/core-provider.tsx` [[packages/core/platform/core-provider.tsx:54-138]]()
- `packages/core/platform/auth-initializer.tsx` [[packages/core/platform/auth-initializer.tsx:32-198]]()

---

## 3. Dashboard Layout, Navigation, and App Sidebar

The authenticated dashboard uses a combination of layout components to enforce workspace scope, user access, and hierarchical sidebar navigation.

### AppSidebar Component

Located in `packages/views/layout/app-sidebar.tsx` [[packages/views/layout/app-sidebar.tsx:1-176]](), the sidebar organizes navigation into discrete groups:

- **`personalNav`**: Inbox, My Issues, and Chat [[packages/views/layout/app-sidebar.tsx:148-152]]().
- **`workNav`**: Issues, Projects, and Autopilots [[packages/views/layout/app-sidebar.tsx:154-158]]().
- **`aiTeamNav`**: Agents, Squads, Skills, and Runtimes [[packages/views/layout/app-sidebar.tsx:160-165]]().
- **`utilityNav`**: Analytics (Usage) and Settings [[packages/views/layout/app-sidebar.tsx:167-170]]().

The sidebar features drag-and-drop pinning (powered by `@dnd-kit/core` and `@dnd-kit/sortable`), draft issue dot indicators (`DraftDot`), workspace switching dropdowns, and the `HelpLauncher` dropdown component [packages/views/layout/app-sidebar.tsx:12-20, 36-60]().

### HelpLauncher Integration

The `HelpLauncher` component in `packages/views/layout/help-launcher.tsx` [[packages/views/layout/help-launcher.tsx:36-141]]() provides quick access to documentation links, changelogs, Discord invites, desktop app download triggers (omitted when running inside the desktop shell via `isDesktopShell()`), and displays the active server version.

#### Sidebar Layout Architecture Diagram

```mermaid
graph TD
    AS["AppSidebar"] --> PN["personalNav: inbox, myIssues, chat"]
    AS --> WN["workNav: issues, projects, autopilots"]
    AS --> ATN["aiTeamNav: agents, squads, skills, runtimes"]
    AS --> UN["utilityNav: usage, settings"]
    AS --> HL["HelpLauncher"]
    HL -->|Desktop gate| IS["isDesktopShell()"]
    AS --> DND["DndContext & SortableContext"]
```

Sources:
- `packages/views/layout/app-sidebar.tsx` [[packages/views/layout/app-sidebar.tsx:1-176]]()
- `packages/views/layout/help-launcher.tsx` [[packages/views/layout/help-launcher.tsx:36-141]]()

---

## 4. Workspace Hydration and Access Control

Multica enforces workspace multi-tenancy with URL-driven context hydration:

- **URL Parameters**: The workspace slug is captured from the top-level route segment (e.g., `[workspaceSlug]`) and made accessible via `useCurrentWorkspace` and `useWorkspacePaths` [packages/views/layout/app-sidebar.tsx:67]().
- **Header Injection**: The `ApiClient` injects the active workspace slug into outgoing requests using the `X-Workspace-Slug` header.
- **Guard and No-Access Handlers**: `DashboardGuard` intercepts navigation to verify workspace membership. Unauthenticated or unauthorized users are redirected to login or the workspace-level no-access page.

Sources:
- `packages/views/layout/app-sidebar.tsx` [[packages/views/layout/app-sidebar.tsx:67]]()

---

# Page: State Management and Stores

# State Management and Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/issues/cache-coordinator.test.ts](packages/core/issues/cache-coordinator.test.ts)
- [packages/core/issues/cache-coordinator.ts](packages/core/issues/cache-coordinator.ts)
- [packages/core/issues/delete-cache.ts](packages/core/issues/delete-cache.ts)
- [packages/core/issues/mutations.test.tsx](packages/core/issues/mutations.test.tsx)
- [packages/core/issues/mutations.ts](packages/core/issues/mutations.ts)
- [packages/core/issues/queries.test.ts](packages/core/issues/queries.test.ts)
- [packages/core/issues/queries.ts](packages/core/issues/queries.ts)
- [packages/core/issues/revision-realtime.test.ts](packages/core/issues/revision-realtime.test.ts)
- [packages/core/issues/stores/comment-collapse-store.test.ts](packages/core/issues/stores/comment-collapse-store.test.ts)
- [packages/core/issues/stores/comment-collapse-store.ts](packages/core/issues/stores/comment-collapse-store.ts)
- [packages/core/issues/stores/index.ts](packages/core/issues/stores/index.ts)
- [packages/core/issues/stores/resolved-expand-store.test.ts](packages/core/issues/stores/resolved-expand-store.test.ts)
- [packages/core/issues/stores/resolved-expand-store.ts](packages/core/issues/stores/resolved-expand-store.ts)
- [packages/core/issues/ws-updaters.test.ts](packages/core/issues/ws-updaters.test.ts)
- [packages/core/issues/ws-updaters.ts](packages/core/issues/ws-updaters.ts)
- [packages/core/realtime/use-realtime-sync-comment.test.tsx](packages/core/realtime/use-realtime-sync-comment.test.tsx)
- [packages/core/types/api.ts](packages/core/types/api.ts)
- [packages/views/issues/hooks/use-issue-timeline.test.tsx](packages/views/issues/hooks/use-issue-timeline.test.tsx)
- [packages/views/issues/hooks/use-issue-timeline.ts](packages/views/issues/hooks/use-issue-timeline.ts)
- [packages/views/locales/en/search.json](packages/views/locales/en/search.json)
- [packages/views/locales/fr/search.json](packages/views/locales/fr/search.json)
- [packages/views/locales/ja/search.json](packages/views/locales/ja/search.json)
- [packages/views/locales/ko/search.json](packages/views/locales/ko/search.json)
- [packages/views/locales/zh-Hans/search.json](packages/views/locales/zh-Hans/search.json)
- [packages/views/search/search-command.test.tsx](packages/views/search/search-command.test.tsx)
- [packages/views/search/search-command.tsx](packages/views/search/search-command.tsx)
- [server/internal/handler/issue.go](server/internal/handler/issue.go)
- [server/pkg/db/generated/issue.sql.go](server/pkg/db/generated/issue.sql.go)
- [server/pkg/db/queries/issue.sql](server/pkg/db/queries/issue.sql)

</details>



Multica uses a hybrid data management architecture combining **TanStack Query** for server state caching, pagination, and data synchronization with **Zustand** for localized client UI state, navigation preferences, and ephemeral drafts. This chapter covers the principal Zustand stores (`auth`, workspace, `view-store`, `quick-create`, `recent-issues`, `chat`), TanStack Query key factories and options, the **cache coordinator**, and workspace-switch synchronization.

---

## 3.2.1 TanStack Query Keys and Options Architecture

Server state in Multica is managed primarily through TanStack Query (`@tanstack/react-query`). The architecture revolves around hierarchical, composable query key factories and configurable options to support caching, invalidation, pagination, sorting, and real-time synchronization.

The queries are domain-organized and strongly prefixed to enable efficient selective cache invalidation and rehydration.

### Issue Query Keys Example

Defined in `packages/core/issues/queries.ts`, the `issueKeys` object organizes issue-related keys:

- **Base key:**
  ```ts
  issueKeys.all(wsId: string): readonly ["issues", string]
  ```
  Covers all issue-related queries scoped to a workspace [packages/core/issues/queries.ts:46-47]().

- **List queries:**
  ```ts
  issueKeys.list(wsId: string): readonly ["issues", string, "list"]
  issueKeys.listSorted(wsId: string, sort?: IssueSortParam): readonly ["issues", string, "list", IssueSortParam]
  ```
  The prefix `list` keys allow invalidation of all list queries within a workspace regardless of sorting/filtering [packages/core/issues/queries.ts:48-52]().

- **Detail queries:**
  ```ts
  issueKeys.detail(wsId: string, id: string): readonly ["issues", string, "detail", string]
  ```
  Query to fetch detailed data for a specific issue [packages/core/issues/queries.ts:129-130]().

- **Timeline queries:**
  ```ts
  issueKeys.timeline(issueId: string): readonly ["issues", "timeline", string]
  ```
  For fetching and syncing issue timelines [packages/core/issues/queries.ts:157-160]().

Other keys include `flatAll`, `tableAll` for flat lists and table views, children queries, duplicates, and grouped issue queries [packages/core/issues/queries.ts:53-156]().

### Query Options

Each key has corresponding query options builders (e.g., `issueTasksOptions`) that set parameters like `staleTime`, `enabled`, and control re-fetching behavior [packages/core/issues/queries.ts:24-32]().

This modular strategy enables:

- Bulk invalidation by prefix
- Efficient cache updates on real-time events
- Separate query entries for complex views with sorting, grouping, and filtering

```mermaid
graph TD
    subgraph "Query Key Architecture"
        Base["issueKeys.all(wsId)"] --> List["issueKeys.list(wsId)"]
        Base --> Detail["issueKeys.detail(wsId, id)"]
        Base --> Table["issueKeys.tableAll(wsId)"]
        Base --> Timeline["issueKeys.timelineAll()"]
        
        List --> ListSorted["issueKeys.listSorted(wsId, sort)"]
        Table --> TableRows["issueKeys.tableRows(...)"]
        Timeline --> TimelineDetail["issueKeys.timeline(issueId)"]
    end
```

Sources: [packages/core/issues/queries.ts:24-167]()

---

## 3.2.2 Zustand Stores Overview

Multica leverages **Zustand** for client-side transient and UI-related state management. This includes user sessions, workspace selection, UI view preferences, recent history, quick create modals, and chat conversations.

All tenant-scoped stores are integrated with workspace storage so they clear or reload state on workspace switches to avoid cross-tenant leaks.

| Store / Hook             | Domain                   | Key Responsibilities                                                             | Source Location                                         |
|-------------------------|--------------------------|----------------------------------------------------------------------------------|---------------------------------------------------------|
| `useAuthStore`          | Authentication           | Store active user session, JWT, login status                                    | [packages/core/auth/store.ts:15-30]()                   |
| `useConfigStore`        | Configuration            | App flags, CDN URLs, backend version                                           | [packages/core/config/index.ts:1-20]()                  |
| `useViewStore` / `viewStore` | Issue Views             | Active view mode (board/list/table/swimlane), filters, grouping, card props     | [packages/core/issues/stores/view-store.ts:25-90]()     |
| `useRecentIssuesStore`  | Navigation               | Tracks recently visited issues for quick navigation palette (Cmd+K)             | [packages/core/issues/stores/recent-issues-store.ts:10-40]() |
| `useChatStore`          | AI Interaction           | Manages active chat sessions, message lists, streaming states, drafts          | [packages/core/chat/store.ts:1-170]()                    |
| `quickCreateStore`      | Issue Quick Create       | Ephemeral modal data, draft issue creation attributes and templates             | [packages/core/issues/stores/draft-store.ts:10-25]()    |

### Domain-to-Code Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAuth["User Auth & Session"]
        ViewPref["Issue Table & Board Filters"]
        RecentItems["Recently Visited Issues"]
        AIChat["Agent Chat Sessions & Drafts"]
    end

    subgraph "Code Entity Space (Zustand Stores)"
        AuthStore["useAuthStore (packages/core/auth/store.ts)"]
        ViewStore["viewStore (packages/core/issues/stores/view-store.ts)"]
        RecentStore["useRecentIssuesStore (packages/core/issues/stores/recent-issues-store.ts)"]
        ChatStore["useChatStore (packages/core/chat/store.ts)"]
    end

    UserAuth --> AuthStore
    ViewPref --> ViewStore
    RecentItems --> RecentStore
    AIChat --> ChatStore
```

This layering clearly delineates the separation of concerns between persistent server state cached by TanStack queries and local UI/interaction state maintained by Zustand.

Sources: [packages/core/auth/store.ts:15-30](), [packages/core/issues/stores/view-store.ts:25-90](), [packages/core/issues/stores/recent-issues-store.ts:10-40](), [packages/core/chat/store.ts:1-170]()

---

## 3.2.3 Cache Coordinator and Mutation Lifecycle

For issue mutations, Multica implements a **cache coordination layer** within `packages/core/issues/cache-coordinator.ts` fully integrated with TanStack Query and the mutation handlers in `packages/core/issues/mutations.ts` [packages/core/issues/mutations.ts:1-58](). This layer ensures:

- Optimistic cache updates on mutation start
- Granular cache patching across multiple query caches (lists, tables, timelines)
- Rollback on error
- Triggering downstream invalidations for dependent caches (parents, children, inbox) [packages/core/issues/mutations.ts:145-166]()

### Mutation Flow Example (Updating an Issue)

1. **Cancellation**: Cancel any in-flight issue list queries to avoid race conditions during mutation.

2. **Snapshot**: Save current cache entries to support rollback if needed.

3. **Optimistic Patch**: Locally update the cached issue and all relevant lists via `applyIssueChange` [packages/core/issues/mutations.ts:19-26]().

4. **Network Request**: Perform the server update through REST API [packages/core/issues/mutations.ts:170-172]().

5. **Settlement**: On success, reconcile revision and invalidate dependent queries; on failure, restore cache from snapshot using `rollbackIssueChange` [packages/core/issues/mutations.ts:23-26]().

### Mutation Pipeline Diagram

```mermaid
graph TD
    subgraph "Mutation Pipeline"
        Mutate["User triggers useUpdateIssue"] --> Cancel["Cancel in-flight queries"]
        Cancel --> Snapshot["Capture cache snapshot"]
        Snapshot --> Optimistic["Apply applyIssueChange() optimistically"]
        Optimistic --> Network["Execute REST API call"]
        Network -->|Success| Reconcile["Reconcile full snapshot revision"]
        Network -->|Failure| Rollback["Execute rollbackIssueChange()"]
    end
```

Sources: [packages/core/issues/mutations.ts:75-169](), [packages/core/issues/cache-coordinator.ts:1-110]()

---

## 3.2.4 Workspace-Switch Synchronization

Multica isolates state per workspace/tenant to avoid data bleed and to reset UI state appropriately on user switching tenants.

### Workspace Storage and Rehydration

- Workspace info and selected workspace slug is stored and managed by `workspace-storage.ts`.

- Tenant-scoped Zustand stores (`useChatStore`, `viewStore`, etc.) listen to workspace changes and rehydrate or clear their state accordingly [packages/core/chat/store.ts:89-100]().

### Workspace Switch Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Next.js Router / Layout"
    participant WSStorage as "workspace-storage.ts"
    participant ChatStore as "useChatStore"
    participant ViewStore as "viewStore"
    participant Sync as "useRealtimeSync"

    App->>WSStorage: setCurrentWorkspace(newSlug, newId)
    WSStorage->>WSStorage: Update internal active workspace slug
    WSStorage->>WSStorage: Trigger registered rehydration callbacks
    WSStorage->>ChatStore: Rehydrate chat drafts for new workspace
    WSStorage->>ViewStore: Reset or load view preferences for new workspace
    App->>Sync: Detect WebSocket instance change
    Sync->>Sync: Bulk invalidate workspace-scoped TanStack Query keys
```

### Bulk Invalidation of TanStack Queries

On workspace switches or WebSocket reconnections, `useRealtimeSync` triggers bulk invalidations of relevant query keys scoped to the new workspace, ensuring stale data is refreshed [packages/core/realtime/use-realtime-sync.ts:139-166]().

This coordination guarantees that workspace-bound client caches and UI state remain consistent and tenant-isolated.

Sources: [packages/core/platform/workspace-storage.ts:1-50](), [packages/core/chat/store.ts:89-100](), [packages/core/realtime/use-realtime-sync.ts:130-170]()

---

# Summary

Multica orchestrates state management across:

- **Server state**: Managed with TanStack Query through well-structured query keys, option builders, and cache coordination, ensuring event-driven synchronization and efficient incremental cache refreshes.

- **Client UI and ephemeral state**: Managed with domain-specific Zustand stores scoped to the current workspace, which rehydrate or reset on workspace changes and coordinate with the server state caching layer.

- **Mutation workflows**: Use optimistic updates patched into multiple caches, with rollback and revision reconciliation to maintain UI consistency and backend correctness.

This architecture enables a scalable, multi-tenant, and reactive frontend experience for project management enriched by AI-driven agents and real-time collaboration.

---

**Complete Source Files Cited:**

- [packages/core/issues/queries.ts:1-167]()
- [packages/core/auth/store.ts:1-40]()
- [packages/core/issues/stores/view-store.ts:1-90]()
- [packages/core/issues/stores/recent-issues-store.ts:1-40]()
- [packages/core/chat/store.ts:1-170]()
- [packages/core/issues/mutations.ts:1-169]()
- [packages/core/issues/cache-coordinator.ts:1-110]()
- [packages/core/platform/workspace-storage.ts:1-50]()
- [packages/core/realtime/use-realtime-sync.ts:130-170]()

---

# Page: API Client and Real-time Sync

# API Client and Real-time Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schema.test.ts](packages/core/api/schema.test.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/billing.ts](packages/core/types/billing.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/views/locales/en/billing.json](packages/views/locales/en/billing.json)
- [packages/views/locales/ja/billing.json](packages/views/locales/ja/billing.json)
- [packages/views/locales/ko/billing.json](packages/views/locales/ko/billing.json)
- [packages/views/locales/zh-Hans/billing.json](packages/views/locales/zh-Hans/billing.json)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [packages/views/settings/components/billing-state.test.ts](packages/views/settings/components/billing-state.test.ts)
- [packages/views/settings/components/billing-state.ts](packages/views/settings/components/billing-state.ts)
- [packages/views/settings/components/billing-tab.test.tsx](packages/views/settings/components/billing-tab.test.tsx)
- [packages/views/settings/components/billing-tab.tsx](packages/views/settings/components/billing-tab.tsx)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/handler/cloud_billing.go](server/internal/handler/cloud_billing.go)
- [server/internal/handler/cloud_billing_test.go](server/internal/handler/cloud_billing_test.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



This page details the communication layer between the frontend clients and the Go backend in Multica. It focuses on the implementations of the RESTful `ApiClient` and the WebSocket-based `WSClient` located in `packages/core/api`, the usage of Zod schemas with defensive parsing for response validation, as well as WebSocket event updaters and the `useRealtimeSync` hook that coordinate client cache patching and invalidation for real-time data synchronization.

---

## API Client and REST Communication

The `ApiClient` class serves as the central interface for RESTful communication between frontend clients and the backend server. It wraps native `fetch` requests, injecting authorization headers, workspace context, and client platform capabilities.

### Implementation and Defensive Parsing

- **File:** `packages/core/api/client.ts` defines the `ApiClient` class and its methods [packages/core/api/client.ts:1-240]().
- **Workspace & Auth Headers:** All requests attach JWT bearer tokens via the `Authorization` header alongside `X-Workspace-ID` or `X-Workspace-Slug` to ensure operations target the correct workspace scope [packages/core/api/client.ts:1140-1160]().
- **Client Identity & Capabilities:** Global headers such as `X-Client-Platform`, `X-Client-Version`, `X-Client-OS`, and `X-Client-Capabilities` are transmitted to signal client features (e.g., `chat-draft-restore-v1`) to the backend [server/cmd/server/router.go:66-84]().
- **Defensive Zod Parsing:** Response bodies are validated using schemas defined in `packages/core/api/schemas.ts`. If fields are missing or malformed, graceful degradation or fallbacks prevent UI crashes [packages/core/api/schemas.ts:1-223](), [packages/core/api/schema.test.ts:1-120]().
- **Feature Compatibility Guards:** Guard checks inspect `configStore` flags (such as `conversation_starters`) before dispatching payloads to prevent protocol errors against older backend versions [packages/core/api/client.test.ts:28-91]().

### REST API Communication Flow

```mermaid
graph "REST Communication Flow"
  subgraph Frontend ["@multica/core"]
    Component["Component"] -->|calls| api["api singleton"]
    api -->|calls| ApiClient["ApiClient.fetch()"]
    ApiClient -->|inject headers + HTTP request| FetchAPI["Native fetch()"]
  end

  subgraph Backend ["Go Server"]
    FetchAPI -->|HTTP Request| Router["chi.Router"]
    Router -->|auth middleware| Auth["middleware.JWTAuth"]
    Auth -->|verify workspace membership| WorkspaceMiddleware["middleware.RequireWorkspaceMember"]
    WorkspaceMiddleware --> Handler["handler.Handler"]
  end
```

**Sources:**
- [packages/core/api/client.ts:1-240]()
- [server/cmd/server/router.go:66-84]()
- [packages/core/api/schemas.ts:1-223]()
- [packages/core/api/client.test.ts:28-91]()

---

## WebSocket Client and Real-time Infrastructure

Multica uses a WebSocket client (`WSClient`) to sustain persistent communication with the backend event bus, enabling low-latency state updates across connected clients.

### WSClient Architecture

- **File:** `packages/core/api/ws-client.ts` implements `WSClient` for connection management, heartbeats, and message routing [packages/core/api/ws-client.ts:1-50]().
- **Reconnection Logic:** Implements exponential backoff reconnect strategies upon connection drops.
- **Protocol Events:** Incoming messages conform to `WSMessage` types (`WSEventType`), matching the server-side `events.Bus` broadcasting mechanism [server/pkg/protocol/events.go:4-101]().
- **Capabilities:** Clients advertise protocol capabilities via connection headers and parameters.

### Server-to-Client Event Propagation

```mermaid
graph "Event Propagation Flow"
  Bus["events.Bus"] -- "1. Publish event" --> Listeners["registerListeners()"]
  Listeners -- "2. Personal recipient filter" --> Personal["sendToRecipient(userID)"]
  Listeners -- "3. Workspace fanout" --> Broadcaster["Hub.BroadcastToWorkspace(workspaceID)"]
  Broadcaster -- "4. Send message" --> WSConn["gorilla/websocket.Conn"]
  WSConn -- "JSON WSMessage" --> WSClient["WSClient (frontend)"]
```

**Sources:**
- [packages/core/api/ws-client.ts:1-50]()
- [server/pkg/protocol/events.go:4-101]()
- [packages/core/types/events.ts:1-101]()

---

## Real-time Synchronization and Cache Patching

Frontend query caches managed by TanStack Query and Zustand stores are synchronized in real time using the `useRealtimeSync` hook.

### Mechanisms and Updaters

- **File:** `packages/core/realtime/use-realtime-sync.ts` houses `useRealtimeSync` and associated realtime subscription handlers [packages/core/realtime/use-realtime-sync.ts:1-181]().
- **In-place Cache Updates:** Functions like `onIssueCreated`, `onIssueUpdated`, and `onIssueDeleted` perform targeted mutations directly on query caches, reducing refetch overhead [packages/core/realtime/use-realtime-sync.ts:34-45]().
- **Cache Invalidation:** Structural changes or context switches trigger cache invalidation to refetch authoritative data [packages/core/realtime/use-realtime-sync.ts:11-13]().
- **Chat Event Batching:** Incoming `task:message` frames are batched (e.g., over a 100ms window) before merging into the message timeline cache [packages/core/realtime/use-realtime-sync.ts:62-73]().

### Real-time Issue Cache Update Strategy

```mermaid
graph "Issue Cache Strategy"
  Server["Go Backend"] -- "IssueUpdatedPayload" --> WSClient["WSClient"]
  WSClient -- "onIssueUpdated" --> Coordinator["applyIssueChange"]
  Coordinator -- "Update item in place" --> ListCache["ListIssuesCache"]
  Coordinator -- "If bucket changed" --> Invalidate["invalidateStaleListKeys"]
```

**Sources:**
- [packages/core/realtime/use-realtime-sync.ts:1-181]()
- [packages/core/types/events.ts:103-155]()

---

## Component and System Entity Mapping

The following diagrams bridge natural language concepts to their exact code implementations in the codebase.

### REST and Zod Schema Mapping

```mermaid
flowchart TB
  direction LR

  subgraph NaturalLanguageSpace ["Natural Language Space"]
    APIClientConcept["REST API Client"]
    ValidationConcept["Defensive Response Parsing"]
  end
  
  subgraph CodeEntitySpace ["Code Entity Space"]
    ApiClientEntity["ApiClient<br/>(packages/core/api/client.ts)"]
    SchemasEntity["Zod Schemas<br/>(packages/core/api/schemas.ts)"]
    SchemaFallbackEntity["parseWithFallback<br/>(packages/core/api/schema.ts)"]
  end
  
  APIClientConcept --- ApiClientEntity
  ValidationConcept --- SchemasEntity
  ValidationConcept --- SchemaFallbackEntity
```

**Sources:**
- [packages/core/api/client.ts]()
- [packages/core/api/schemas.ts]()
- [packages/core/api/schema.test.ts]()

### Real-time Sync and WebSocket Mapping

```mermaid
flowchart TB
  direction LR

  subgraph NaturalLanguageSpace ["Natural Language Space"]
    RealtimeSyncConcept["Real-time Synchronization"]
    WebSocketClientConcept["WebSocket Connection & Events"]
  end
  
  subgraph CodeEntitySpace ["Code Entity Space"]
    SyncHookEntity["useRealtimeSync<br/>(packages/core/realtime/use-realtime-sync.ts)"]
    WSClientEntity["WSClient<br/>(packages/core/api/ws-client.ts)"]
    EventsTypeEntity["WSEventType<br/>(packages/core/types/events.ts)"]
  end
  
  RealtimeSyncConcept --- SyncHookEntity
  WebSocketClientConcept --- WSClientEntity
  WebSocketClientConcept --- EventsTypeEntity
```

**Sources:**
- [packages/core/realtime/use-realtime-sync.ts]()
- [packages/core/api/ws-client.ts]()
- [packages/core/types/events.ts]()

---

# Summary

- The `ApiClient` manages all REST API calls with workspace-scoped headers, leveraging Zod schemas for defensive parsing.
- The `WSClient` handles persistent WebSocket connections and event dispatching.
- The `useRealtimeSync` hook orchestrates in-place cache patching and query invalidation in response to WebSocket events.
- Backend services broadcast state changes via `events.Bus` and `realtime.Hub`.

---

# References

- `packages/core/api/client.ts` [packages/core/api/client.ts:1-240]()
- `packages/core/api/ws-client.ts` [packages/core/api/ws-client.ts:1-50]()
- `packages/core/api/schemas.ts` [packages/core/api/schemas.ts:1-223]()
- `packages/core/realtime/use-realtime-sync.ts` [packages/core/realtime/use-realtime-sync.ts:1-181]()
- `packages/core/types/events.ts` [packages/core/types/events.ts:1-101]()
- `server/pkg/protocol/messages.go` [server/pkg/protocol/messages.go:1-124]()

---

# Page: Rich Text Editor and Attachments UI

# Rich Text Editor and Attachments UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/html-preview-fullscreen.spec.ts](e2e/html-preview-fullscreen.spec.ts)
- [packages/core/agents/use-workspace-presence-prefetch.ts](packages/core/agents/use-workspace-presence-prefetch.ts)
- [packages/core/drafts/draft-upload.test.ts](packages/core/drafts/draft-upload.test.ts)
- [packages/core/drafts/draft-upload.ts](packages/core/drafts/draft-upload.ts)
- [packages/core/drafts/upload-coordinator.ts](packages/core/drafts/upload-coordinator.ts)
- [packages/core/hooks/use-file-upload.test.ts](packages/core/hooks/use-file-upload.test.ts)
- [packages/core/hooks/use-file-upload.ts](packages/core/hooks/use-file-upload.ts)
- [packages/core/issues/stores/comment-draft-store.ts](packages/core/issues/stores/comment-draft-store.ts)
- [packages/ui/docs/dialog.md](packages/ui/docs/dialog.md)
- [packages/views/common/use-debounced-value.ts](packages/views/common/use-debounced-value.ts)
- [packages/views/editor/attachment-preview-modal.test.tsx](packages/views/editor/attachment-preview-modal.test.tsx)
- [packages/views/editor/attachment-preview-modal.tsx](packages/views/editor/attachment-preview-modal.tsx)
- [packages/views/editor/attachment.test.tsx](packages/views/editor/attachment.test.tsx)
- [packages/views/editor/attachment.tsx](packages/views/editor/attachment.tsx)
- [packages/views/editor/content-editor-quick-actions.test.tsx](packages/views/editor/content-editor-quick-actions.test.tsx)
- [packages/views/editor/content-editor.test.tsx](packages/views/editor/content-editor.test.tsx)
- [packages/views/editor/content-editor.tsx](packages/views/editor/content-editor.tsx)
- [packages/views/editor/dynamic-block.test.tsx](packages/views/editor/dynamic-block.test.tsx)
- [packages/views/editor/dynamic-block.tsx](packages/views/editor/dynamic-block.tsx)
- [packages/views/editor/extensions/code-block-view.test.tsx](packages/views/editor/extensions/code-block-view.test.tsx)
- [packages/views/editor/extensions/code-block-view.tsx](packages/views/editor/extensions/code-block-view.tsx)
- [packages/views/editor/extensions/code.test.ts](packages/views/editor/extensions/code.test.ts)
- [packages/views/editor/extensions/file-upload.test.ts](packages/views/editor/extensions/file-upload.test.ts)
- [packages/views/editor/extensions/file-upload.ts](packages/views/editor/extensions/file-upload.ts)
- [packages/views/editor/extensions/highlight.test.ts](packages/views/editor/extensions/highlight.test.ts)
- [packages/views/editor/extensions/image-view.tsx](packages/views/editor/extensions/image-view.tsx)
- [packages/views/editor/extensions/issue-identifier-autolink.test.ts](packages/views/editor/extensions/issue-identifier-autolink.test.ts)
- [packages/views/editor/extensions/markdown-paste.test.ts](packages/views/editor/extensions/markdown-paste.test.ts)
- [packages/views/editor/extensions/markdown-paste.ts](packages/views/editor/extensions/markdown-paste.ts)
- [packages/views/editor/extensions/math.test.ts](packages/views/editor/extensions/math.test.ts)
- [packages/views/editor/extensions/math.tsx](packages/views/editor/extensions/math.tsx)
- [packages/views/editor/extensions/mention-recency.ts](packages/views/editor/extensions/mention-recency.ts)
- [packages/views/editor/extensions/mention-suggestion.test.tsx](packages/views/editor/extensions/mention-suggestion.test.tsx)
- [packages/views/editor/extensions/mention-suggestion.tsx](packages/views/editor/extensions/mention-suggestion.tsx)
- [packages/views/editor/extensions/select-all-delete.test.ts](packages/views/editor/extensions/select-all-delete.test.ts)
- [packages/views/editor/extensions/slash-command-suggestion.test.tsx](packages/views/editor/extensions/slash-command-suggestion.test.tsx)
- [packages/views/editor/extensions/slash-command-suggestion.tsx](packages/views/editor/extensions/slash-command-suggestion.tsx)
- [packages/views/editor/extensions/suggestion-popup.test.tsx](packages/views/editor/extensions/suggestion-popup.test.tsx)
- [packages/views/editor/extensions/suggestion-popup.tsx](packages/views/editor/extensions/suggestion-popup.tsx)
- [packages/views/editor/extensions/suggestion-trigger-arming.test.ts](packages/views/editor/extensions/suggestion-trigger-arming.test.ts)
- [packages/views/editor/extensions/suggestion-trigger-arming.ts](packages/views/editor/extensions/suggestion-trigger-arming.ts)
- [packages/views/editor/hooks/use-inline-media-url.ts](packages/views/editor/hooks/use-inline-media-url.ts)
- [packages/views/editor/hooks/use-zoom-canvas.ts](packages/views/editor/hooks/use-zoom-canvas.ts)
- [packages/views/editor/html-block-preview.test.tsx](packages/views/editor/html-block-preview.test.tsx)
- [packages/views/editor/html-block-preview.tsx](packages/views/editor/html-block-preview.tsx)
- [packages/views/editor/html-preview-surface.tsx](packages/views/editor/html-preview-surface.tsx)
- [packages/views/editor/test-utils/native-dialog.ts](packages/views/editor/test-utils/native-dialog.ts)
- [packages/views/editor/use-coordinated-uploads.ts](packages/views/editor/use-coordinated-uploads.ts)
- [packages/views/editor/utils/html-block-document.test.ts](packages/views/editor/utils/html-block-document.test.ts)
- [packages/views/editor/utils/html-block-document.ts](packages/views/editor/utils/html-block-document.ts)
- [packages/views/editor/utils/repair-list-items.test.ts](packages/views/editor/utils/repair-list-items.test.ts)
- [packages/views/editor/utils/repair-list-items.ts](packages/views/editor/utils/repair-list-items.ts)
- [packages/views/editor/utils/zoom-transform.test.ts](packages/views/editor/utils/zoom-transform.test.ts)
- [packages/views/editor/utils/zoom-transform.ts](packages/views/editor/utils/zoom-transform.ts)
- [packages/views/issues/components/comment-composers.test.tsx](packages/views/issues/components/comment-composers.test.tsx)
- [packages/views/issues/components/comment-input.tsx](packages/views/issues/components/comment-input.tsx)
- [packages/views/issues/components/reply-input.tsx](packages/views/issues/components/reply-input.tsx)
- [packages/views/issues/hooks/use-quick-action-menu.ts](packages/views/issues/hooks/use-quick-action-menu.ts)
- [packages/views/locales/en/editor.json](packages/views/locales/en/editor.json)
- [packages/views/locales/fr/editor.json](packages/views/locales/fr/editor.json)
- [packages/views/locales/ja/editor.json](packages/views/locales/ja/editor.json)
- [packages/views/locales/ko/editor.json](packages/views/locales/ko/editor.json)
- [packages/views/locales/zh-Hans/editor.json](packages/views/locales/zh-Hans/editor.json)
- [packages/views/rich-content/lazy-rich-block.tsx](packages/views/rich-content/lazy-rich-block.tsx)

</details>



## Purpose and Scope
This document details the architecture, implementation, and data flow of the rich text editor and attachment user interface components in the Multica codebase, located primarily in the `packages/views/editor` package [packages/views/editor/content-editor.tsx:1-31](). The editor uses Tiptap v3, a ProseMirror-based framework, augmented with a set of custom and shared extensions supporting Markdown serialization, mention suggestions, slash commands, math typesetting, Mermaid diagrams, code blocks with syntax highlighting, attachment nodes and previews, attachment downloads, and consistent prose styling [packages/views/editor/content-editor.tsx:18-31](). It also includes read-only content rendering in parallel [packages/views/editor/content-editor.tsx:8-16]().

---

## 1. Core Editors: `ContentEditor` vs `ReadonlyContent`

Multica separates editable and read-only workflows strictly:

- **ContentEditor**  
  The core editable rich text editor component is `ContentEditor` (`packages/views/editor/content-editor.tsx`) [packages/views/editor/content-editor.tsx:1-4](). It wraps Tiptap's editor, configured for **editing only** [packages/views/editor/content-editor.tsx:6-8](). It loads content using Tiptap's `@tiptap/markdown` extension for Markdown↔ProseMirror JSON conversion, and saves content as Markdown with `editor.getMarkdown()` [packages/views/editor/content-editor.tsx:18-24](). This ensures a symmetric Markdown round-trip avoiding legacy uneven HTML parsing [packages/views/editor/content-editor.tsx:18-24](). Editing supports features like mentions, slash commands, file uploads, and extensions described below [packages/views/editor/content-editor.tsx:52-66]().

  Importantly, `ContentEditor` dropped the once-supported `editable` toggle prop due to Tiptap's editor lifecycle constraints (deciding editable at mount) [packages/views/editor/content-editor.tsx:8-16](). Instead, editors are either mounted as editable or read-only distinctly, and UI-level disabling (e.g. `pointer-events-none`) is recommended to disable editing temporarily without remounting [packages/views/editor/content-editor.tsx:12-16]().

- **ReadonlyContent**  
  The read-only renderer is `ReadonlyContent` (`packages/views/editor/readonly-content.tsx`), which delegates to the canonical read-only renderer `RichContent` from the package `@multica/views/rich-content` [packages/views/editor/content-editor.tsx:8-11](). This separation prevents mixing editing internals with display concerns, improving reliability and render consistency.

```mermaid
graph TD
    sub_NL["Natural Language Space: User Types or Views Content"] -->|Types content| code_CE[/"ContentEditor\n(packages/views/editor/content-editor.tsx)"/]
    sub_NL -->|Views content read-only| code_RC[/"ReadonlyContent\n(packages/views/editor/readonly-content.tsx)"/]

    code_CE --> ext[/"Editor Extensions\n(packages/views/editor/extensions/index.ts)"/]
    ext --> mdSer[/"Markdown Serialization\n(via @tiptap/markdown)"/]
    code_RC --> richContent[/"RichContent Renderer\n(packages/views/rich-content/index.tsx)"/]

    classDef natural language fill:none,stroke:#000,stroke-dasharray: 5 5;
    classDef codeblock fill:none,stroke:#000;
    
    class sub_NL natural language;
    class code_CE,code_RC,ext,mdSer,richContent codeblock;
```

*Sources: [packages/views/editor/content-editor.tsx:1-31](), [packages/views/editor/readonly-content.tsx:1-46]()*

---

## 2. Tiptap Extensions and Custom Node Views

`ContentEditor` creates its set of Tiptap editor extensions using the factory function `createEditorExtensions` located in `packages/views/editor/extensions/index.ts` [packages/views/editor/content-editor.tsx:60-60](). This function builds a shared extension array used consistently in both editable and readonly modes to ensure identical parsing and rendering semantics.

### Extension Categories

- **Common (for edit + readonly):**  
  Includes core building blocks such as `StarterKit` for common marks and nodes, `CodeBlockLowlight` for syntax-highlighted code blocks, `Link`, `Image`, `Table`, `Markdown`, and base mention handling [packages/views/editor/content-editor.tsx:18-24]().

- **Edit-Only Extensions:**  
  Add UI and interaction capabilities such as `Placeholder` (dynamic placeholder text), markdown paste handler, submit shortcut extension for keyboard submit handling, file upload nodes with upload/settling mechanics, and mention/slash command suggestion popups [packages/views/editor/content-editor.tsx:53-65]().

### Mention Suggestions

The mention system (`mention-suggestion.tsx`) implements mention autocompletion inside the editor [packages/views/editor/extensions/mention-suggestion.tsx:1-68]():

- Presents a popup listing relevant workspace members, agents, squads, issues, and projects based on the user's input [packages/views/editor/extensions/mention-suggestion.tsx:71-94]().
- Uses in-memory and server search (`searchIssues`, `searchProjects`) with debouncing and result ranking [packages/views/editor/extensions/mention-suggestion.tsx:22-26]().
- Supports grouping items into "Current", "Recent", "Search", "Users", "Issues", and "Cancelled" sections [packages/views/editor/extensions/mention-suggestion.tsx:114-147]().
- Integrates Pinyin matching for Chinese-language input flexibility [packages/views/editor/extensions/pinyin-match.ts:1-50]().
- Respects user permissions such as `canAssignAgentToIssue` and excludes disabled items [packages/views/editor/extensions/mention-suggestion.tsx:20-21]().

### Slash Commands

Implemented via `SlashCommandExtension` and suggestion factories (`slash-command-suggestion.tsx`), enabling the user to invoke workspace skills or built-in commands by typing `/`:

- Provides an interactive command palette with suggestions.
- Commands can insert template text or trigger actions.
- Supports quick insertion without immediately executing (insert-don't-run) behavior for composing.

### Markdown Paste

The `createMarkdownPasteExtension` intercepts clipboard paste events in the editor to parse pasted Markdown directly to ProseMirror JSON nodes, avoiding intermediate HTML conversion and improving paste fidelity.

### Math, Mermaid, and Code Blocks

- **Math Extensions** (`math.tsx`): Block and inline math rendered via KaTeX, allowing LaTeX math input and preview.
- **Mermaid Diagrams** (`mermaid-diagram.tsx`): Special code blocks with language tag `mermaid` render interactive SVG diagrams using the Mermaid.js library.
- **Code Blocks**: Use `CodeBlockLowlight` with the `CodeBlockView` node view to render with syntax highlighting and interactive controls (copy, fullscreen) supported by code lowlight highlighters [packages/views/editor/extensions/code-block-view.tsx:1-80]().

```mermaid
graph TD
    NL_user["User types in editor: mentions, commands, or pastes"] -->|Mentions| ext_mention[/"Mention Suggestion\n(packages/views/editor/extensions/mention-suggestion.tsx)"/]
    NL_user -->|Slash commands| ext_slash[/"Slash Command Suggestion\n(packages/views/editor/extensions/slash-command-suggestion.tsx)"/]
    NL_user -->|Pastes Markdown| ext_mdpaste[/"Markdown Paste Extension\n(packages/views/editor/extensions/markdown-paste.ts)"/]

    ce_extensions["createEditorExtensions\n(packages/views/editor/extensions/index.ts)"] --> ext_mention
    ce_extensions --> ext_slash
    ce_extensions --> ext_mdpaste
    ce_extensions --> ext_math["Math Extensions (Block & Inline)\n(packages/views/editor/extensions/math.tsx)"]
    ce_extensions --> ext_mermaid["Mermaid Diagram Renderer\n(packages/views/editor/mermaid-diagram.tsx)"]
    ce_extensions --> ext_codeblock["Code Block View\n(packages/views/editor/extensions/code-block-view.tsx)"]

    CE["ContentEditor\n(packages/views/editor/content-editor.tsx)"] --> ce_extensions

    classDef natural_language fill:none,stroke:#000,stroke-dasharray: 5 5;
    classDef code_entity fill:none,stroke:#000;

    class NL_user natural_language;
    class ext_mention,ext_slash,ext_mdpaste,ce_extensions,ext_math,ext_mermaid,ext_codeblock,CE code_entity;
```

*Sources: [packages/views/editor/extensions/index.ts:1-157](), [packages/views/editor/extensions/mention-suggestion.tsx:1-68](), [packages/views/editor/extensions/slash-command-suggestion.tsx:1-80](), [packages/views/editor/extensions/markdown-paste.ts:1-60](), [packages/views/editor/extensions/math.tsx:1-100](), [packages/views/editor/mermaid-diagram.tsx:1-80](), [packages/views/editor/extensions/code-block-view.tsx:1-80]()*

---

## 3. Attachments UI, Preview Modals, and Download Pipeline

### Unified Attachment Rendering

Attachments are rendered uniformly through the `Attachment` component (`packages/views/editor/attachment.tsx`) [packages/views/editor/attachment.tsx:1-30]():

- Accepts input of three kinds:
  - Full `Attachment` record from server [packages/views/editor/attachment.tsx:60-62]()
  - URL-only lightweight references (e.g. Markdown image links) [packages/views/editor/attachment.tsx:67-91]()
  - In-flight uploads with placeholder state [packages/views/editor/attachment.tsx:72-73]()
- Uses `getPreviewKind` to classify each attachment into one of several preview types [packages/views/editor/attachment.tsx:54-54]():
  - **Image** (e.g. PNG, JPG)
  - **File Card** (generic files with icons and filename)
  - Others specialized by content type.

### AttachmentPreviewModal

The modal `AttachmentPreviewModal` (`attachment-preview-modal.tsx`) provides a consistent fullscreen preview overlay handling nine distinct preview kinds [packages/views/editor/attachment-preview-modal.tsx:3-12]():

1. **Image** – uses a `ZoomCanvas` with panning, pinch, zoom, and double-click zoom toggle [packages/views/editor/attachment-preview-modal.tsx:90-92]().
2. **PDF** – `<iframe>` leveraging Chromium PDFium plugin.
3. **Video/Audio** – native HTML5 `<video>` or `<audio>` controls.
4. **Markdown** – fetched as raw text, rendered with `ReadonlyContent` for full mentions, math, Mermaid, etc [packages/views/editor/attachment-preview-modal.tsx:73-73]().
5. **HTML** – rendered within a sandboxed `<iframe>` limiting script and storage access for safe viewing [packages/views/editor/attachment-preview-modal.tsx:3-11]().
6. **Text** – syntax-highlighted or plain text with line numbers and wrap toggles [packages/views/editor/attachment-preview-modal.tsx:99-99]().
7. **Table** – CSV/TSV parsed into sortable, virtualized tables [packages/views/editor/attachment-preview-modal.tsx:100-100]().
8. **Structured Data** – JSON, YAML parsed into collapsible tree views with source toggling [packages/views/editor/attachment-preview-modal.tsx:101-101]().
9. **Others** – fallback show as file cards or download prompts.

The modal supports navigation via previous/next, copy source buttons, mode switching (view/source/tree), and downloads [packages/views/editor/attachment-preview-modal.tsx:30-56]().

```mermaid
graph TD
    NL_user["User clicks attachment preview"] --> attachment_component[/"Attachment\n(packages/views/editor/attachment.tsx)"/]
    attachment_component -->|Determine PreviewKind| preview_kind[/"getPreviewKind\n(packages/views/editor/utils/preview.ts)"/]
    preview_kind --> preview_modal[/"AttachmentPreviewModal\n(packages/views/editor/attachment-preview-modal.tsx)"/]

    preview_modal -->|Image preview| zoom_canvas["ZoomCanvas + Controls\n(packages/views/editor/hooks/use-zoom-canvas.ts)"]
    preview_modal -->|Markdown preview| readonly_content["ReadonlyContent\n(packages/views/editor/readonly-content.tsx)"]
    preview_modal -->|PDF preview| iframe_pdf["<iframe> (PDF rendering)"]
    preview_modal -->|Video / Audio preview| html5_media["<video>/<audio>"]
    preview_modal -->|HTML preview| iframe_sandbox["Sandboxed <iframe>"]
    preview_modal -->|Text preview| code_block_static["CodeBlockStatic"]
    preview_modal -->|Table preview| table_preview["TablePreview"]
    preview_modal -->|Structured preview| structured_tree["StructuredTree"]

    classDef NL fill:none,stroke:#000,stroke-dasharray: 5 5;
    classDef CE fill:none,stroke:#000;

    class NL_user NL;
    class attachment_component,preview_kind,preview_modal,zoom_canvas,readonly_content,iframe_pdf,html5_media,iframe_sandbox,code_block_static,table_preview,structured_tree CE;
```

### Download Hooks

The editor system provides hooks such as `useDownloadAttachment` and contexts like `AttachmentDownloadProvider` to resolve attachment URLs (e.g. with signed CloudFront URLs) and manage downloads seamlessly for both in-editor and outside use [packages/views/editor/attachment.tsx:45-52]().

*Sources: [packages/views/editor/attachment.tsx:1-163](), [packages/views/editor/attachment-preview-modal.tsx:1-110](), [packages/views/editor/use-download-attachment.ts:1-60](), [packages/views/editor/attachment-download-context.tsx:1-60]()*

---

## 4. Floating UI, Toolbar, and Prose Styling

### EditorBubbleMenu (Floating Formatting Toolbar)

- The floating toolbar that appears over text selections is implemented in `EditorBubbleMenu` (`packages/views/editor/bubble-menu.tsx`) [packages/views/editor/content-editor.tsx:71-71]().
- Positioning uses `@floating-ui/dom` (`computePosition`, `autoUpdate`) ensuring the menu is anchored to the selection and remains visible despite scroll or overflow clipping.
- The toolbar includes toggle buttons for common inline formatting marks: Bold, Italic, Strikethrough, Code, Highlight.
- Also supports link editing with normalized URLs and heading style dropdown.
- The toolbar prevents focus-stealing from the text editor by canceling mouse down events on its container.

### Prose Styling

- Prose styles (typography, lists, links) are centrally defined in `packages/views/editor/styles/prose.css`.
- Styling uses CSS variables (e.g., `var(--brand)`) for color coherence with the Multica theme.
- Styles apply consistently to both `ContentEditor` and `ReadonlyContent`, ensuring visual fidelity between editing and rendering.

```mermaid
graph TD
    NL_user["User selects text in editor"] -->|Triggers| bubble_menu_calc["shouldShowBubbleMenu\n(packages/views/editor/bubble-menu.tsx)"]
    bubble_menu_calc -->|Compute position| floating_ui["@floating-ui/dom: computePosition"]
    floating_ui --> bubble_menu_render["EditorBubbleMenu UI\n(packages/views/editor/bubble-menu.tsx)"]
    bubble_menu_render --> prose_css["Prose Styling\n(packages/views/editor/styles/prose.css)"]
    prose_css --> CE["ContentEditor\n(packages/views/editor/content-editor.tsx)"]
    prose_css --> RC["ReadonlyContent\n(packages/views/editor/readonly-content.tsx)"]

    classDef naturalLanguage fill:none,stroke:#000,stroke-dasharray:5 5;
    classDef codeEntity fill:none,stroke:#000;

    class NL_user naturalLanguage;
    class bubble_menu_calc,floating_ui,bubble_menu_render,prose_css,CE,RC codeEntity;
```

*Sources: [packages/views/editor/bubble-menu.tsx:1-93](), [packages/views/editor/styles/prose.css:1-50](), [packages/views/editor/content-editor.tsx:1-151](), [packages/views/editor/readonly-content.tsx:1-46]()*

---

# Summary Diagram: Bridging Natural Language Interaction to Code Entities

```mermaid
graph LR
  subgraph NaturalLanguage ["Natural Language User Interactions"]
    NL_type["Typing content (Issues, Comments, Chat)"]
    NL_paste["Pasting Markdown content"]
    NL_mention["Typing '@' for Mentions"]
    NL_slash["Typing '/' for Slash Commands"]
    NL_attach["Attaching files / Images"]
    NL_preview["Clicking Attachment Preview"]
    NL_select["Selecting text for formatting"]
  end

  subgraph CodeEntities ["Code Entity Space"]
    CE_editor["ContentEditor\n(packages/views/editor/content-editor.tsx)"]
    CE_extensions["Editor Extensions\n(packages/views/editor/extensions/index.ts)"]
    CE_mention["Mention Suggestion\n(packages/views/editor/extensions/mention-suggestion.tsx)"]
    CE_slash["Slash Commands\n(packages/views/editor/extensions/slash-command-suggestion.tsx)"]
    CE_md_paste["Markdown Paste\n(packages/views/editor/extensions/markdown-paste.ts)"]
    CE_attachment["Attachment Renderer\n(packages/views/editor/attachment.tsx)"]
    CE_preview_modal["AttachmentPreviewModal\n(packages/views/editor/attachment-preview-modal.tsx)"]
    CE_bubble_menu["EditorBubbleMenu\n(packages/views/editor/bubble-menu.tsx)"]
    CE_prose_css["Prose Styling\n(packages/views/editor/styles/prose.css)"]
    CE_readonly["ReadonlyContent\n(packages/views/editor/readonly-content.tsx)"]
  end

  NL_type --> CE_editor
  NL_paste --> CE_md_paste
  NL_mention --> CE_mention
  NL_slash --> CE_slash
  NL_attach --> CE_attachment
  NL_preview --> CE_preview_modal
  NL_select --> CE_bubble_menu

  CE_editor --> CE_extensions
  CE_extensions --> CE_mention
  CE_extensions --> CE_slash
  CE_extensions --> CE_md_paste
  CE_editor --> CE_attachment
  CE_preview_modal --> CE_attachment
  CE_bubble_menu --> CE_prose_css
  CE_editor --> CE_prose_css
  CE_readonly --> CE_prose_css

  CE_editor --> CE_readonly
```

*Sources: Entire page content aggregated from:*  
* [packages/views/editor/content-editor.tsx:1-151]()  
* [packages/views/editor/readonly-content.tsx:1-46]()  
* [packages/views/editor/extensions/index.ts:1-157]()  
* [packages/views/editor/extensions/mention-suggestion.tsx:1-68]()  
* [packages/views/editor/extensions/slash-command-suggestion.tsx:1-80]()  
* [packages/views/editor/extensions/markdown-paste.ts:1-60]()  
* [packages/views/editor/attachment.tsx:1-163]()  
* [packages/views/editor/attachment-preview-modal.tsx:1-110]()  
* [packages/views/editor/bubble-menu.tsx:1-93]()  
* [packages/views/editor/styles/prose.css:1-50]()

---

# References

- `packages/views/editor/content-editor.tsx` — Main editable rich text editor component [lines 1-151]()
- `packages/views/editor/readonly-content.tsx` — Read-only Markdown-to-HTML renderer [lines 1-46]()
- `packages/views/editor/extensions/index.ts` — Extension factory aggregating all Tiptap extensions [lines 1-157]()
- `packages/views/editor/extensions/mention-suggestion.tsx` — Mention suggestion implementation [lines 1-68]()
- `packages/views/editor/extensions/slash-command-suggestion.tsx` — Slash command suggestions [lines 1-80]()
- `packages/views/editor/extensions/markdown-paste.ts` — Markdown paste handler [lines 1-60]()
- `packages/views/editor/attachment.tsx` — Attachment renderer handling multiple input types [lines 1-163]()
- `packages/views/editor/attachment-preview-modal.tsx` — Fullscreen modal for attachment preview [lines 1-110]()
- `packages/views/editor/bubble-menu.tsx` — Floating formatting toolbar [lines 1-93]()
- `packages/views/editor/styles/prose.css` — Prose styling and theme CSS [lines 1-50]()

---

# Page: Design System, i18n and UI Lab

# Design System, i18n and UI Lab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/multica-icons/SKILL.md](.agents/skills/multica-icons/SKILL.md)
- [apps/mobile/components/issue/activity-row.tsx](apps/mobile/components/issue/activity-row.tsx)
- [apps/mobile/components/ui/priority-icon.tsx](apps/mobile/components/ui/priority-icon.tsx)
- [apps/mobile/components/ui/project-priority-icon.tsx](apps/mobile/components/ui/project-priority-icon.tsx)
- [apps/web/app/custom.css](apps/web/app/custom.css)
- [packages/core/agents/index.ts](packages/core/agents/index.ts)
- [packages/core/issues/config/index.ts](packages/core/issues/config/index.ts)
- [packages/core/issues/config/priority.ts](packages/core/issues/config/priority.ts)
- [packages/core/issues/config/status.ts](packages/core/issues/config/status.ts)
- [packages/core/projects/config.ts](packages/core/projects/config.ts)
- [packages/core/types/dingtalk.ts](packages/core/types/dingtalk.ts)
- [packages/core/workspace/hooks.test.tsx](packages/core/workspace/hooks.test.tsx)
- [packages/core/workspace/hooks.ts](packages/core/workspace/hooks.ts)
- [packages/core/workspace/queries.ts](packages/core/workspace/queries.ts)
- [packages/ui/components/common/actor-avatar.tsx](packages/ui/components/common/actor-avatar.tsx)
- [packages/ui/components/common/file-upload-button.tsx](packages/ui/components/common/file-upload-button.tsx)
- [packages/ui/components/ui/command.tsx](packages/ui/components/ui/command.tsx)
- [packages/ui/components/ui/context-menu.tsx](packages/ui/components/ui/context-menu.tsx)
- [packages/ui/components/ui/data-table.tsx](packages/ui/components/ui/data-table.tsx)
- [packages/ui/components/ui/dropdown-menu.tsx](packages/ui/components/ui/dropdown-menu.tsx)
- [packages/ui/components/ui/kbd.tsx](packages/ui/components/ui/kbd.tsx)
- [packages/ui/components/ui/popover.tsx](packages/ui/components/ui/popover.tsx)
- [packages/ui/components/ui/resizable.tsx](packages/ui/components/ui/resizable.tsx)
- [packages/ui/components/ui/select.tsx](packages/ui/components/ui/select.tsx)
- [packages/ui/components/ui/sidebar.tsx](packages/ui/components/ui/sidebar.tsx)
- [packages/ui/hooks/use-mobile.ts](packages/ui/hooks/use-mobile.ts)
- [packages/ui/icons/drawings/construction.mjs](packages/ui/icons/drawings/construction.mjs)
- [packages/ui/icons/drawings/drawings.mjs](packages/ui/icons/drawings/drawings.mjs)
- [packages/ui/icons/drawings/generate.mjs](packages/ui/icons/drawings/generate.mjs)
- [packages/ui/icons/glyphs.ts](packages/ui/icons/glyphs.ts)
- [packages/ui/lib/data-table.ts](packages/ui/lib/data-table.ts)
- [packages/ui/styles/base.css](packages/ui/styles/base.css)
- [packages/ui/styles/tokens.css](packages/ui/styles/tokens.css)
- [packages/views/agents/components/agent-activity-hover-content.test.tsx](packages/views/agents/components/agent-activity-hover-content.test.tsx)
- [packages/views/agents/components/agent-activity-hover-content.tsx](packages/views/agents/components/agent-activity-hover-content.tsx)
- [packages/views/agents/components/agent-live-peek-card.test.tsx](packages/views/agents/components/agent-live-peek-card.test.tsx)
- [packages/views/agents/components/agent-live-peek-card.tsx](packages/views/agents/components/agent-live-peek-card.tsx)
- [packages/views/agents/components/agent-profile-card.test.tsx](packages/views/agents/components/agent-profile-card.test.tsx)
- [packages/views/agents/components/agent-profile-card.tsx](packages/views/agents/components/agent-profile-card.tsx)
- [packages/views/chat/chat-page.test.tsx](packages/views/chat/chat-page.test.tsx)
- [packages/views/chat/components/chat-resize-handles.tsx](packages/views/chat/components/chat-resize-handles.tsx)
- [packages/views/chat/components/chat-session-header.tsx](packages/views/chat/components/chat-session-header.tsx)
- [packages/views/chat/components/use-chat-controller.workspace.test.tsx](packages/views/chat/components/use-chat-controller.workspace.test.tsx)
- [packages/views/chat/components/use-chat-resize.ts](packages/views/chat/components/use-chat-resize.ts)
- [packages/views/common/actor-avatar.tsx](packages/views/common/actor-avatar.tsx)
- [packages/views/common/pill-button.tsx](packages/views/common/pill-button.tsx)
- [packages/views/common/select.test.tsx](packages/views/common/select.test.tsx)
- [packages/views/common/timezone-select.tsx](packages/views/common/timezone-select.tsx)
- [packages/views/issues/components/data-table-resize.test.tsx](packages/views/issues/components/data-table-resize.test.tsx)
- [packages/views/issues/components/data-table-sticky.test.tsx](packages/views/issues/components/data-table-sticky.test.tsx)
- [packages/views/issues/components/issues-cold-load-loop.test.tsx](packages/views/issues/components/issues-cold-load-loop.test.tsx)
- [packages/views/issues/components/status-heading.tsx](packages/views/issues/components/status-heading.tsx)
- [packages/views/issues/components/use-drag-settle.test.tsx](packages/views/issues/components/use-drag-settle.test.tsx)
- [packages/views/issues/components/use-drag-settle.ts](packages/views/issues/components/use-drag-settle.ts)
- [packages/views/labels/label-chip.tsx](packages/views/labels/label-chip.tsx)
- [packages/views/layout/route-icon-components.test.tsx](packages/views/layout/route-icon-components.test.tsx)
- [packages/views/layout/sidebar-auto-collapse.test.tsx](packages/views/layout/sidebar-auto-collapse.test.tsx)
- [packages/views/layout/sidebar-resize.test.tsx](packages/views/layout/sidebar-resize.test.tsx)
- [packages/views/projects/components/project-picker.test.tsx](packages/views/projects/components/project-picker.test.tsx)
- [packages/views/search/command-input.test.tsx](packages/views/search/command-input.test.tsx)
- [packages/views/settings/components/dingtalk-tab.test.tsx](packages/views/settings/components/dingtalk-tab.test.tsx)
- [packages/views/settings/components/dingtalk-tab.tsx](packages/views/settings/components/dingtalk-tab.tsx)
- [packages/views/settings/components/members-tab.tsx](packages/views/settings/components/members-tab.tsx)
- [packages/views/settings/components/settings-page.test.tsx](packages/views/settings/components/settings-page.test.tsx)
- [packages/views/settings/components/settings-page.tsx](packages/views/settings/components/settings-page.tsx)
- [server/internal/handler/dingtalk.go](server/internal/handler/dingtalk.go)
- [server/migrations/233_agent_task_queue_agent_terminal_latest_index.down.sql](server/migrations/233_agent_task_queue_agent_terminal_latest_index.down.sql)
- [server/migrations/233_agent_task_queue_agent_terminal_latest_index.up.sql](server/migrations/233_agent_task_queue_agent_terminal_latest_index.up.sql)
- [server/pkg/db/generated/dingtalk.sql.go](server/pkg/db/generated/dingtalk.sql.go)

</details>



This page details the design system primitives, CSS token architecture, Tailwind v4 setup, actor presentation components, generic and specialized pickers, internationalization dictionaries (`en`, `zh-Hans`, `ko`, `ja`, `fr`) with parity tests, and the `apps/ui-lab` component playground.

---

## 1. Design System Tokens, Base Styles and Tailwind v4 Architecture

Multica manages visual styling and design tokens centrally inside `packages/ui` and applies them across Next.js web (`apps/web`), Electron desktop (`apps/desktop`), and shared page views (`packages/views`).

The core design tokens are authored in `packages/ui/styles/tokens.css` using a Tailwind v4 `@theme inline { ... }` block [packages/ui/styles/tokens.css:1-66](). This pattern declares CSS custom properties for colors (`--color-*`), radii (`--radius-*`), typography scales (`--text-*`), button dimensions, and shadowing, which become the foundation for Tailwind utility classes during build-time.

### Semantic Typography Scale and Base Utilities
The token definitions establish a strict, role-based font size scale to avoid arbitrary sizes and maintain visual hierarchy consistency across the product UI [packages/ui/styles/tokens.css:68-126](). In addition, `packages/ui/styles/base.css` defines shared base rules, Shiki dual-theme support, and keyframe animations like `.animate-entrance-spin`, `.animate-chat-impulse`, and custom layout utilities (`@utility pe-chat-launcher`, `@utility pb-chat-launcher`) [packages/ui/styles/base.css:1-189](). Web-specific tokens and landing typography overrides are maintained in `apps/web/app/custom.css` [apps/web/app/custom.css:1-136]().

```mermaid
flowchart TD
  NL_DesignTokens[""NaturalLanguageSpace:DesignTokens""]
  CE_Tokens[""CodeEntitySpace:packages/ui/styles/tokens.css""]
  CE_BaseCSS[""CodeEntitySpace:packages/ui/styles/base.css""]
  CE_ThemeInline[""CSS custom properties and @theme inline block""]
  CE_CustomCSS[""CodeEntitySpace:apps/web/app/custom.css""]
  CE_TailwindCompile[""TailwindCSSv4 build output across apps""]

  NL_DesignTokens --> CE_Tokens --> CE_ThemeInline --> CE_TailwindCompile
  NL_DesignTokens --> CE_BaseCSS --> CE_TailwindCompile
  NL_DesignTokens --> CE_CustomCSS --> CE_TailwindCompile
```
Sources: `packages/ui/styles/tokens.css:1-126`(), `packages/ui/styles/base.css:1-189`(), `apps/web/app/custom.css:1-136`()

---

## 2. Common Components: Actor Avatars and UI Primitives

User and agent identities in the Multica UI are unified into an avatar system that displays images, initials, emojis, presence status, hover previews, and links.

### Base Primitive: `ActorAvatar` (UI Primitive)
Defined in `packages/ui/components/common/actor-avatar.tsx`, `ActorAvatar` renders a circular entity avatar:
- Supports `name`, `initials`, and avatar image URL with fallback for emoji or type-specific icons (`Bot` for agents, `Users` for squads, `MulticaIcon` for system) [packages/ui/components/common/actor-avatar.tsx:1-93]().
- Uses size constants from `AVATAR_SIZE_PX` and enforces a strict circular shape via `rounded-full` [packages/ui/components/common/actor-avatar.tsx:35-90]().

### Rich Wrapper: `ActorAvatar` (Views Layer)
The `ActorAvatar` in `packages/views/common/actor-avatar.tsx` wraps the UI primitive with logic to:
- Resolve actor names, initials, and avatar URLs via the `useActorName` hook querying workspace directory caches [packages/views/common/actor-avatar.tsx:100-113]().
- Render presence overlays and rich hover cards (`AgentProfileCard`, `MemberProfileCard`, `SquadProfileCard`) [packages/views/common/actor-avatar.tsx:131-179]().
- Handle navigation links to detailed profile pages [packages/views/common/actor-avatar.tsx:142-161]().

Other foundational UI primitives in `packages/ui` include `SidebarProvider` (`packages/ui/components/ui/sidebar.tsx:118-182`()), `DropdownMenu` (`packages/ui/components/ui/dropdown-menu.tsx:9-62`()), and `FileUploadButton` (`packages/ui/components/common/file-upload-button.tsx:18-63`()).

```mermaid
flowchart TD
  NL_ActorIdentity[""NaturalLanguageSpace:ActorIdentityResolution""]
  CE_ViewAvatar[""CodeEntitySpace:packages/views/common/actor-avatar.tsx""]
  CE_ActorNameHook[""useActorName() workspace directories hook""]
  CE_PrimitiveAvatar[""CodeEntitySpace:packages/ui/components/common/actor-avatar.tsx""]
  CE_UIPrims[""CodeEntitySpace:packages/ui/components/ui/ (sidebar, dropdown, etc.)""]

  NL_ActorIdentity --> CE_ViewAvatar
  CE_ViewAvatar --> CE_ActorNameHook
  CE_ViewAvatar --> CE_PrimitiveAvatar
  CE_PrimitiveAvatar --> CE_UIPrims
```
Sources: `packages/ui/components/common/actor-avatar.tsx:1-93`(), `packages/views/common/actor-avatar.tsx:1-180`(), `packages/ui/components/ui/sidebar.tsx:118-182`(), `packages/ui/components/ui/dropdown-menu.tsx:9-62`(), `packages/ui/components/common/file-upload-button.tsx:18-63`()

---

## 3. Property Pickers and Interactive Selection Patterns

User selections for issue properties like assignees, projects, and priorities are handled through accessible, keyboard-friendly pickers.

### Generic Popover Shell: `PropertyPicker`
Located in `packages/views/issues/components/pickers/property-picker.tsx`, `PropertyPicker` provides keyboard navigation, IME awareness, search input filtering, highlighted item management, and sticky headers.

### Specialized Pickers
- **`AssigneePicker`**: Combines members, runnable agents, and squads; sorts options by interaction frequency; supports deferred mounting and permission checks via `canAssignAgentToIssue`.
- **`ProjectPicker`**: Lists workspace projects via `projectListOptions`, provides a clear option, and supports substring/Pinyin search filtering (`packages/views/projects/components/project-picker.tsx`).

Sources: `packages/views/issues/components/pickers/property-picker.tsx:1-172`(), `packages/views/projects/components/project-picker.tsx:1-134`()

---

## 4. Internationalization (i18n) and Parity Testing

Multica supports a multilingual interface with JSON dictionaries for English (`en`), Simplified Chinese (`zh-Hans`), Korean (`ko`), Japanese (`ja`), and French (`fr`) stored under `packages/views/locales/`.

### Translation Hook and Namespace Usage
Components import and invoke the `useT` hook from `packages/views/i18n` to select namespaces and access typed localized strings (e.g., in `SettingsPage` [packages/views/settings/components/settings-page.tsx:106-144]()). Automated test suites verify the structural parity of all locale dictionaries against English to prevent missing translation keys.

Sources: `packages/views/settings/components/settings-page.tsx:106-144`()

---

## 5. UI Lab Component Playground (`apps/ui-lab`)

`apps/ui-lab` is an internal application sandbox within the monorepo designed for interactive development, testing of UI primitives (`packages/ui`) and page components (`packages/views`), integration with core hooks, and visual state verification without requiring full Next.js server builds.

Sources: Monorepo app structure at `apps/ui-lab/`

---

# Summary Mermaid Diagram: Bridging Terms to Code Entities

```mermaid
graph LR
  DLL[""NaturalLanguageSpace:DesignTokens and Layout""]
  DLL --> TOK[""packages/ui/styles/tokens.css""]
  DLL --> BASE[""packages/ui/styles/base.css""]
  TOK --> GLOB[""apps/web/app/globals.css""]
  GLOB --> TW[""Tailwind v4 Compilation Output""]

  ACT[""NaturalLanguageSpace:Actor Identity & Avatar""]
  ACT --> AVW[""packages/views/common/actor-avatar.tsx""]
  AVW --> AH[""useActorName() hook""]
  AVW --> AVP[""packages/ui/components/common/actor-avatar.tsx""]

  PKR[""NaturalLanguageSpace:Property Pickers""]
  PKR --> PP[""PropertyPicker base component""]
  PKR --> AP[""AssigneePicker component""]
  PKR --> PRJ[""ProjectPicker component""]

  I18N[""NaturalLanguageSpace:Internationalization""]
  I18N --> USE_T[""useT() translation hook""]
  I18N --> PAR_TEST[""Locale Parity Tests""]

  UILAB[""NaturalLanguageSpace:UI Lab Playground""]
  UILAB --> UI_PACK[""packages/ui components""]
  UILAB --> VIEWS[""packages/views components""]

  subgraph DesignSystem
    DLL
    TOK
    BASE
    GLOB
    TW
  end

  subgraph ActorAvatar
    ACT
    AVW
    AH
    AVP
  end

  subgraph Pickers
    PKR
    PP
    AP
    PRJ
  end

  subgraph I18n
    I18N
    USE_T
    PAR_TEST
  end

  subgraph Playground
    UILAB
    UI_PACK
    VIEWS
  end
```
Sources: `packages/ui/styles/tokens.css:1-66`(), `packages/ui/styles/base.css:1-189`(), `packages/ui/components/common/actor-avatar.tsx:1-93`(), `packages/views/common/actor-avatar.tsx:1-180`()

---

# Page: Issue Tracking System

# Issue Tracking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/issues/cache-coordinator.test.ts](packages/core/issues/cache-coordinator.test.ts)
- [packages/core/issues/cache-coordinator.ts](packages/core/issues/cache-coordinator.ts)
- [packages/core/issues/delete-cache.ts](packages/core/issues/delete-cache.ts)
- [packages/core/issues/mutations.test.tsx](packages/core/issues/mutations.test.tsx)
- [packages/core/issues/mutations.ts](packages/core/issues/mutations.ts)
- [packages/core/issues/queries.test.ts](packages/core/issues/queries.test.ts)
- [packages/core/issues/queries.ts](packages/core/issues/queries.ts)
- [packages/core/issues/revision-realtime.test.ts](packages/core/issues/revision-realtime.test.ts)
- [packages/core/issues/ws-updaters.test.ts](packages/core/issues/ws-updaters.test.ts)
- [packages/core/issues/ws-updaters.ts](packages/core/issues/ws-updaters.ts)
- [packages/core/realtime/use-realtime-sync-comment.test.tsx](packages/core/realtime/use-realtime-sync-comment.test.tsx)
- [packages/core/types/api.ts](packages/core/types/api.ts)
- [packages/views/issues/hooks/use-issue-timeline.test.tsx](packages/views/issues/hooks/use-issue-timeline.test.tsx)
- [packages/views/issues/hooks/use-issue-timeline.ts](packages/views/issues/hooks/use-issue-timeline.ts)
- [server/internal/handler/issue.go](server/internal/handler/issue.go)
- [server/pkg/db/generated/issue.sql.go](server/pkg/db/generated/issue.sql.go)
- [server/pkg/db/queries/issue.sql](server/pkg/db/queries/issue.sql)

</details>



The Issue Tracking System is the core functional module of Multica, providing a robust workflow for managing tasks across human members and AI agents. It delivers a rich experience with performant issue list views, a detailed issue editor, and real-time synchronization between the Go backend and the Next.js frontend.

Sources: [server/internal/handler/issue.go:37-112](), [packages/core/issues/queries.ts:46-108]()

## Core Issue Entity

The `Issue` is the primary unit of work within a `Workspace`. Each issue is uniquely identified by a workspace-scoped number combined with a prefix forming a user-friendly identifier such as `MUL-123` [server/internal/handler/issue.go:37-44]().

### Key Properties

- **Status**: Represents the workflow state. Multica supports both built-in canonical statuses (e.g., `todo`, `in_progress`, `done`) and custom workspace-specific statuses [server/internal/handler/issue.go:47-65]().
- **Priority**: Indicates urgency level: `urgent`, `high`, `medium`, `low`, or `none` [server/internal/handler/issue.go:66-66]().
- **Assignee**: Polymorphic field specifying the assigned entity, which can be a human `member`, an AI `agent`, or a `squad` [server/internal/handler/issue.go:67-68]().
- **Identifier**: A composite string combining the workspace prefix and issue number [server/internal/handler/issue.go:43-44]().
- **Position**: A floating-point value supporting arbitrary insertion order for drag-and-drop reordering [server/internal/handler/issue.go:78-78]().
- **Stage**: Groups sub-issues under the same parent into ordered barrier groups to gate parent wake-up logic [server/internal/handler/issue.go:79-82]().
- **Metadata**: JSONB key-value storage for extensible per-issue state [server/internal/handler/issue.go:91-94]().
- **Properties**: Custom property value bag keyed by property definition UUIDs [server/internal/handler/issue.go:95-97]().
- **DuplicateOf**: Reference to the original issue when the issue is marked as a duplicate, tied with business logic to cancel the duplicate issue [server/internal/handler/issue.go:72-76]().

### Issue Creation Flow Overview

The following diagram visualizes the lifecycle of issue creation, bridging from natural language system components to exact code entities managing the flow:

```mermaid
graph TD
    subgraph "Frontend(Next.jsSpace)"
        IssuesPage["IssuesPage Component"]
        useCreateIssue["useCreateIssue Hook"]
        apiCreateIssue["api.createIssue()"]
        IssuesPage --> useCreateIssue
        useCreateIssue --> apiCreateIssue
    end

    subgraph "Backend(GoSpace)"
        ChiRouter["Chi Router (/api/issues)"]
        CreateHandler["handler.CreateIssue"]
        QueriesCreate["db.Queries.CreateIssue()"]
        apiCreateIssue -->|HTTP POST /api/issues| ChiRouter
        ChiRouter --> CreateHandler
        CreateHandler --> QueriesCreate
    end

    subgraph "Persistence(PostgreSQL)"
        IssueTable["Table: issue"]
        QueriesCreate -->|INSERT INTO issue| IssueTable
    end
```

Sources: [server/internal/handler/issue.go:37-112](), [server/pkg/db/queries/issue.sql:1-64](), [packages/core/issues/mutations.ts:138-172]()

## Status and Priority Workflow

Issues progress through a defined lifecycle managed by the `status` field.

- **Status Validation and Custom Statuses**: The backend validates issue statuses against a workspace-specific catalog that includes built-in canonical statuses and custom statuses created by users. All status keys resolve to categories (`unstarted`, `in_progress`, `done`, etc.) for compatibility with views and lifecycle logic [server/internal/handler/issue.go:126-132]().
- **Priority Enforcement**: Priorities are validated early in write operations against the allowed set `urgent`, `high`, `medium`, `low`, and `none` [server/internal/handler/issue.go:126-126]().
- **Involvement Logic**: SQL queries incorporate an `involves_user_id` filter that extends an assignee filter to surface issues for users indirectly responsible through owned agents or squad memberships [server/pkg/db/queries/issue.sql:2-61]().
- **Sub-issue Progress Calculation**: Parent issues track progress by aggregating the status of their children using queries like `ChildIssueProgress`, which counts total and done children according to terminal statuses [server/pkg/db/generated/issue.sql.go:14-33]().
- **Duplicate Issue Handling**: The system supports marking issues as duplicates of originals, applying business rules that automatically cancel duplicates and adjust display accordingly [server/pkg/db/generated/issue.sql.go:55-125]().

Sources: [server/internal/handler/issue.go:126-132](), [server/pkg/db/queries/issue.sql:2-61](), [server/pkg/db/generated/issue.sql.go:14-33]()

## Frontend and Backend Collaboration

The communication and synchronization between the Go backend and the Next.js frontend are central to the issue system's responsiveness.

### Client-Side Data Layer

The frontend uses TanStack Query for caching and fetching issue data. Key query keys are defined by `issueKeys` functions organizing queries for lists, details, tables, timelines, duplicates, children, and other groupings [packages/core/issues/queries.ts:46-167](). Optimistic updates are implemented in mutations for a smooth user experience during writes [packages/core/issues/mutations.ts:73-80]().

### Real-time Synchronization and Event Handling

The backend's WebSocket events communicate issue changes live:
- The Go backend emits `issue:updated`, `issue:created`, `issue:deleted`, and related events through `realtime.Hub`.
- The frontend's `WSClient` listens for these events and dispatches them to updater helpers in `ws-updaters.ts`.
- These updaters reconcile incoming patches against cached issue snapshots, respecting revisions to prevent out-of-order overwrites [packages/core/issues/ws-updaters.ts:80-126]().

The interaction is summarized here:

```mermaid
graph LR
    subgraph "Backend(GoHub)"
        UpdateHandler["UpdateIssue Handler"]
        EventBus["events.Bus"]
        RealtimeHub["realtime.Hub"]
        UpdateHandler --> EventBus --> RealtimeHub
    end

    subgraph "Frontend(CacheReconciler)"
        WSClient["WSClient"]
        Updater["ws-updaters.ts"]
        CacheCoord["cache-coordinator.ts"]
        TanStackCache["TanStack Query Cache"]
        RealtimeHub -->|"issue:updated"--> WSClient
        WSClient --> Updater --> CacheCoord --> TanStackCache
    end
```

Sources: [packages/core/issues/ws-updaters.ts:80-230](), [packages/core/issues/queries.ts:46-167](), [packages/core/issues/mutations.ts:73-80]()

## Child Pages Overview

For more detailed technical documentation on specific sub-systems, refer to the following child pages:

### <a name="4.1"></a>4.1 Issue Views (Board, List, Swimlane, Table)  
Covers `IssuesPage`, `BoardView`, `ListView`, `SwimlaneView`, `TableView`, and the issue-surface controller. Explains filters, grouping, issue table query endpoints, view-store persistence, `MyIssuesPage`, search commands, and quick create modals.  
For details, see [Issue Views (Board, List, Swimlane, Table)](#4.1).

### <a name="4.2"></a>4.2 Issue Detail and Property Pickers  
Explores the `IssueDetail` two-pane layout, virtualized timelines, title/description editors, property sidebars, the Picker pattern, optimistic updates, the batch action toolbar, issue action menus, and mention/hover cards.  
For details, see [Issue Detail and Property Pickers](#4.2).

### <a name="4.3"></a>4.3 Comments, Timeline and Triggers  
Details comment creation/editing, threads and resolution, comment-runs projection of agent tasks, trigger chips and preview logic, `on_comment`/`on_mention` trigger execution, mention expansion, loop suppression, issue timeline hooks, and activity feeds.  
For details, see [Comments, Timeline and Triggers](#4.3).

### <a name="4.4"></a>4.4 Projects and Sub-issues  
Describes the Projects feature (entity, `ProjectsPage`, `ProjectDetail`, local directory resources, project pickers), project-issue linking, sub-issue hierarchies, child-done stage propagation, and the backend project handler/search endpoints.  
For details, see [Projects and Sub-issues](#4.4).

Sources:
- [server/internal/handler/issue.go:37-112]()
- [server/pkg/db/queries/issue.sql:2-61]()
- [packages/core/issues/queries.ts:46-167]()
- [packages/core/issues/mutations.ts:73-80]()
- [packages/core/issues/ws-updaters.ts:80-230]()

---

# Page: Issue Views (Board, List, Swimlane, Table)

# Issue Views (Board, List, Swimlane, Table)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/issues/stores/comment-collapse-store.test.ts](packages/core/issues/stores/comment-collapse-store.test.ts)
- [packages/core/issues/stores/comment-collapse-store.ts](packages/core/issues/stores/comment-collapse-store.ts)
- [packages/core/issues/stores/draft-store.test.ts](packages/core/issues/stores/draft-store.test.ts)
- [packages/core/issues/stores/draft-store.ts](packages/core/issues/stores/draft-store.ts)
- [packages/core/issues/stores/index.ts](packages/core/issues/stores/index.ts)
- [packages/core/issues/stores/quick-create-store.test.ts](packages/core/issues/stores/quick-create-store.test.ts)
- [packages/core/issues/stores/quick-create-store.ts](packages/core/issues/stores/quick-create-store.ts)
- [packages/core/issues/stores/resolved-expand-store.test.ts](packages/core/issues/stores/resolved-expand-store.test.ts)
- [packages/core/issues/stores/resolved-expand-store.ts](packages/core/issues/stores/resolved-expand-store.ts)
- [packages/core/issues/stores/view-store.ts](packages/core/issues/stores/view-store.ts)
- [packages/core/runtimes/cli-version.test.ts](packages/core/runtimes/cli-version.test.ts)
- [packages/core/runtimes/cli-version.ts](packages/core/runtimes/cli-version.ts)
- [packages/views/issues/components/batch-action-toolbar.confirm.test.tsx](packages/views/issues/components/batch-action-toolbar.confirm.test.tsx)
- [packages/views/issues/components/batch-action-toolbar.tsx](packages/views/issues/components/batch-action-toolbar.tsx)
- [packages/views/issues/components/board-card.tsx](packages/views/issues/components/board-card.tsx)
- [packages/views/issues/components/board-column.tsx](packages/views/issues/components/board-column.tsx)
- [packages/views/issues/components/board-view.tsx](packages/views/issues/components/board-view.tsx)
- [packages/views/issues/components/issues-header.tsx](packages/views/issues/components/issues-header.tsx)
- [packages/views/issues/components/issues-page.test.tsx](packages/views/issues/components/issues-page.test.tsx)
- [packages/views/issues/components/issues-page.tsx](packages/views/issues/components/issues-page.tsx)
- [packages/views/issues/components/list-row.tsx](packages/views/issues/components/list-row.tsx)
- [packages/views/issues/components/list-view.tsx](packages/views/issues/components/list-view.tsx)
- [packages/views/issues/components/pickers/custom-property-picker.tsx](packages/views/issues/components/pickers/custom-property-picker.tsx)
- [packages/views/issues/components/swimlane-view.test.tsx](packages/views/issues/components/swimlane-view.test.tsx)
- [packages/views/issues/components/swimlane-view.tsx](packages/views/issues/components/swimlane-view.tsx)
- [packages/views/issues/components/table-inline-title.test.tsx](packages/views/issues/components/table-inline-title.test.tsx)
- [packages/views/issues/components/table-view-editing.test.tsx](packages/views/issues/components/table-view-editing.test.tsx)
- [packages/views/issues/components/table-view-model.test.ts](packages/views/issues/components/table-view-model.test.ts)
- [packages/views/issues/components/table-view-model.ts](packages/views/issues/components/table-view-model.ts)
- [packages/views/issues/components/table-view.tsx](packages/views/issues/components/table-view.tsx)
- [packages/views/issues/components/workspace-agent-working-chip.test.tsx](packages/views/issues/components/workspace-agent-working-chip.test.tsx)
- [packages/views/issues/components/workspace-agent-working-chip.tsx](packages/views/issues/components/workspace-agent-working-chip.tsx)
- [packages/views/issues/surface/issue-surface.test.tsx](packages/views/issues/surface/issue-surface.test.tsx)
- [packages/views/issues/surface/issue-surface.tsx](packages/views/issues/surface/issue-surface.tsx)
- [packages/views/issues/surface/types.ts](packages/views/issues/surface/types.ts)
- [packages/views/issues/surface/use-issue-surface-controller.test.tsx](packages/views/issues/surface/use-issue-surface-controller.test.tsx)
- [packages/views/issues/surface/use-issue-surface-controller.ts](packages/views/issues/surface/use-issue-surface-controller.ts)
- [packages/views/issues/surface/use-issue-surface-data.ts](packages/views/issues/surface/use-issue-surface-data.ts)
- [packages/views/issues/utils/filter.test.ts](packages/views/issues/utils/filter.test.ts)
- [packages/views/issues/utils/filter.ts](packages/views/issues/utils/filter.ts)
- [packages/views/locales/en/modals.json](packages/views/locales/en/modals.json)
- [packages/views/locales/en/search.json](packages/views/locales/en/search.json)
- [packages/views/locales/fr/search.json](packages/views/locales/fr/search.json)
- [packages/views/locales/ja/modals.json](packages/views/locales/ja/modals.json)
- [packages/views/locales/ja/search.json](packages/views/locales/ja/search.json)
- [packages/views/locales/ko/modals.json](packages/views/locales/ko/modals.json)
- [packages/views/locales/ko/search.json](packages/views/locales/ko/search.json)
- [packages/views/locales/zh-Hans/modals.json](packages/views/locales/zh-Hans/modals.json)
- [packages/views/locales/zh-Hans/search.json](packages/views/locales/zh-Hans/search.json)
- [packages/views/modals/create-issue-batch-continuation.test.tsx](packages/views/modals/create-issue-batch-continuation.test.tsx)
- [packages/views/modals/create-issue.test.tsx](packages/views/modals/create-issue.test.tsx)
- [packages/views/modals/create-issue.tsx](packages/views/modals/create-issue.tsx)
- [packages/views/modals/create-project-local-mode.test.tsx](packages/views/modals/create-project-local-mode.test.tsx)
- [packages/views/modals/quick-create-issue.test.tsx](packages/views/modals/quick-create-issue.test.tsx)
- [packages/views/modals/quick-create-issue.tsx](packages/views/modals/quick-create-issue.tsx)
- [packages/views/modals/run-confirm.test.tsx](packages/views/modals/run-confirm.test.tsx)
- [packages/views/modals/run-confirm.tsx](packages/views/modals/run-confirm.tsx)
- [packages/views/my-issues/components/my-issues-header.tsx](packages/views/my-issues/components/my-issues-header.tsx)
- [packages/views/my-issues/components/my-issues-page.tsx](packages/views/my-issues/components/my-issues-page.tsx)
- [packages/views/projects/components/project-detail.tsx](packages/views/projects/components/project-detail.tsx)
- [packages/views/search/search-command.test.tsx](packages/views/search/search-command.test.tsx)
- [packages/views/search/search-command.tsx](packages/views/search/search-command.tsx)
- [server/internal/handler/issue_batch_test.go](server/internal/handler/issue_batch_test.go)

</details>



The Issue Tracking system in Multica provides multiple visualization modes—Kanban `BoardView`, grouped `ListView`, two-dimensional `SwimlaneView`, and data-dense `TableView`. These views are orchestrated by the `IssueSurface` component and its accompanying surface controller (`useIssueSurfaceController`), powered by a persistent `ViewStore` managing filters, grouping, and display preferences, and backed by robust query and creation infrastructure.

---

## IssuesPage, IssueSurface, and Surface Controller

The `IssuesPage` is the primary entry point for issue management within a workspace. It sets the issue scope and passes control to the `IssueSurface` component, which handles data loading, state management, and rendering of different issue view modes [packages/views/issues/components/issues-page.tsx:58-87]().

- **`IssuesPage`**: Sets the workspace-wide issues scope and render configuration, including available view modes (`board`, `list`, `table`, `swimlane`) [packages/views/issues/components/issues-page.tsx:58-87]().
- **`IssueSurface`**: Manages data fetching lifecycle for issues and related entities, selection state, batching, optimistic updates, and view mode switching. It uses `useIssueSurfaceController` internally to coordinate query logic, filter/group settings, and the active view component instance [packages/views/issues/surface/issue-surface.tsx]().
- **Scope Filtering**: Issues are scoped through `useIssuesScope`, which provides actor-kind aware scoping for workspace-wide, user-specific, or related-agent issues filtering [packages/views/issues/components/issues-page.tsx:60]().
- **Dynamic Header**: Rendered by the `IssuesHeader` component, exposing multi-faceted filters for status, priority, assignees, projects, custom properties, and date filtering [packages/views/issues/components/issues-header.tsx:36-53]().

### Diagram: Issues UI to Code Mapping

```mermaid
graph TD
  User["User"]
  IssuesHeader["IssuesHeader (issues-header.tsx)"]
  ViewStore["useViewStore (view-store-context.tsx)"]
  IssuesPage["IssuesPage (issues-page.tsx)"]
  IssueSurface["IssueSurface (issue-surface.tsx)"]
  BoardView["BoardView (board-view.tsx)"]
  ListView["ListView (list-view.tsx)"]
  SwimlaneView["SwimlaneView (swimlane-view.tsx)"]
  TableView["TableView (table-view.tsx)"]

  User --> IssuesHeader
  IssuesHeader --> ViewStore
  ViewStore --> IssuesPage
  IssuesPage --> IssueSurface
  IssueSurface --> BoardView
  IssueSurface --> ListView
  IssueSurface --> SwimlaneView
  IssueSurface --> TableView
```

Sources:  
[packages/views/issues/components/issues-page.tsx:58-87](), [packages/views/issues/surface/issue-surface.tsx](), [packages/core/issues/stores/view-store.ts](), [packages/views/issues/components/issues-header.tsx:36-53]()

---

## Visualization Modes (Board, List, Swimlane, Table)

Multica supports four main issue visualization modes, each optimized for a distinct workflow or data inspection style. Active views are persisted via the shared `ViewStore`.

### 1. Kanban Board (`BoardView`)
- Implements a column-based Kanban layout with drag-and-drop support using `@dnd-kit/core` and `sortable` strategies [packages/views/issues/components/board-view.tsx](), [packages/views/issues/components/board-card.tsx:5-176]().
- Columns correspond to the active grouping field (e.g., `status`, `assignee`, `project`, or custom properties).
- Cards (`BoardCardContent`) render issue properties inline with in-place editable pickers for priority, assignee, start/due dates, and custom attributes [packages/views/issues/components/board-card.tsx:57-176]().

### 2. Grouped List (`ListView`)
- Displays issues in vertical collapsible sections grouped by status or alternative criteria [packages/views/issues/components/list-view.tsx]().
- Leverages virtualization via `react-virtuoso` to maintain rendering performance over large datasets.
- Renders issues as `ListRow` components containing identity markers, assignees, priorities, and child progress indicators.

### 3. Swimlane View (`SwimlaneView`)
- A two-dimensional grid where rows correspond to one grouping dimension (e.g., assignee or project) and columns map to another (typically status) [packages/views/issues/components/swimlane-view.tsx]().
- Enables cross-axis drag-and-drop interactions to update status and grouping assignments simultaneously.

### 4. Table View (`TableView`)
- Provides a data-grid spreadsheet interface featuring columns for standard issue fields, custom properties, and labels [packages/views/issues/components/table-view.tsx]().
- Supports inline cell editing, hierarchical sub-issue tree expansion, and integration with `table-view-model.ts` for column state, sorting, and faceting.

Sources:  
[packages/views/issues/components/board-view.tsx](), [packages/views/issues/components/board-card.tsx:5-176](), [packages/views/issues/components/list-view.tsx](), [packages/views/issues/components/swimlane-view.tsx](), [packages/views/issues/components/table-view.tsx]()

---

## View State Management and Persistence (`ViewStore`)

Persistent view configuration is managed through `ViewStore`, a Zustand store provided via React context [packages/core/issues/stores/view-store.ts]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `viewMode` | `ViewMode` | Active view type: `"board"`, `"list"`, `"table"`, or `"swimlane"`. |
| `grouping` | `IssueGrouping` | Main grouping criterion: `status`, `assignee`, `project`, or `property:<id>`. |
| `sortBy` | `SortField` | Sorting field within groups (e.g., `position`, `created_at`, `due_date`). |
| `cardProperties` | `CardProperties` | Toggles for visible card attributes (`description`, `dueDate`, `childProgress`). |
| `listCollapsedStatuses` | `IssueStatus[]` | Identifies collapsed status groups within the list view. |
| `activeTableFacet` | `IssueTableFacetSpec \| null` | Active facet filter in `TableView`. |
| `swimlaneGrouping` | `SwimlaneGrouping` | Secondary grouping dimension for swimlane rows/columns. |

Sources:  
[packages/core/issues/stores/view-store.ts:181-220]()

---

## Backend Issue Table Query Endpoints

To support high-performance server-side faceting, filtering, and grouping for Table and Swimlane views, the Go backend exposes dedicated query handlers.

- Located in `server/internal/handler/issue_table_query.go`, these handlers abstract complex SQL queries.
- Uses window functions and aggregation to handle pagination, grouping totals, and facet counts efficiently.
- Computes exact counts for filtered facets and joined entities (projects, labels, agents) without loading entire datasets into client memory.

Sources:  
[server/internal/handler/issue_table_query.go]()

---

## Specialized Pages, Search Command, and Quick Create Modals

### MyIssuesPage
- Scoped specifically to the authenticated user, filtering issues assigned to, created by, or involving them [packages/views/my-issues/components/my-issues-page.tsx:16-67]().
- Uses `myIssuesViewStore` to track active relations (`assigned`, `created`, `involved`).
- Renders via `MyIssuesHeader` and `IssueSurface` [packages/views/my-issues/components/my-issues-page.tsx:34-55]().

### Search Command (`SearchCommand`)
- Implements a global command palette utilizing the `cmdk` primitive [packages/views/search/search-command.tsx:4-35]().
- Aggregates search targets across issues, projects, workspace pages, and member directories with localized pinyin matching.

### Quick Create Modals
- Supports manual creation via `ManualCreatePanel` or agent-driven quick creation via `AgentCreatePanel` [packages/views/modals/create-issue.tsx](), [packages/views/modals/quick-create-issue.tsx:105-120]().
- Draft states persist through `useIssueDraftStore`, handling attachment gating and upload lifecycles.
- Run pre-trigger visibility is calculated via `CreateRunHint` based on agent assignment and issue trigger preview states.

### Diagram: Natural Language Space to Code Entity Space (Search & Creation)

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    NL_Search["'Command Palette / Search'"]
    NL_ManualCreate["'Manual Issue Creation'"]
    NL_AgentCreate["'Quick Create with Agent'"]
    NL_MyIssues["'My Assigned Issues'"]
  end

  subgraph CodeEntitySpace
    CE_Search["SearchCommand (search-command.tsx)"]
    CE_Manual["ManualCreatePanel (create-issue.tsx)"]
    CE_Agent["AgentCreatePanel (quick-create-issue.tsx)"]
    CE_MyPage["MyIssuesPage (my-issues-page.tsx)"]
    CE_Draft["useIssueDraftStore (draft-store.ts)"]
  end

  NL_Search --> CE_Search
  NL_ManualCreate --> CE_Manual
  NL_ManualCreate --> CE_Draft
  NL_AgentCreate --> CE_Agent
  NL_AgentCreate --> CE_Draft
  NL_MyIssues --> CE_MyPage
```

Sources:  
[packages/views/my-issues/components/my-issues-page.tsx:16-67](), [packages/views/search/search-command.tsx:4-22](), [packages/views/modals/create-issue.tsx:61-144](), [packages/views/modals/quick-create-issue.tsx:105-120]()

# End of Section 4.1: Issue Views (Board, List, Swimlane, Table)

---

# Page: Issue Detail and Property Pickers

# Issue Detail and Property Pickers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/src/pages/issue-detail-page.tsx](apps/desktop/src/renderer/src/pages/issue-detail-page.tsx)
- [apps/web/app/[workspaceSlug]/(dashboard)/issues/[id]/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/issues/[id]/page.tsx)
- [e2e/issue-sidebar-containment.spec.ts](e2e/issue-sidebar-containment.spec.ts)
- [packages/core/issue-workflows/hooks.ts](packages/core/issue-workflows/hooks.ts)
- [packages/core/issues/canonical-id.test.tsx](packages/core/issues/canonical-id.test.tsx)
- [packages/core/issues/canonical-id.ts](packages/core/issues/canonical-id.ts)
- [packages/core/modals/store.ts](packages/core/modals/store.ts)
- [packages/ui/components/common/__tests__/icon-button.test.tsx](packages/ui/components/common/__tests__/icon-button.test.tsx)
- [packages/ui/components/common/__tests__/truncated-tooltip.test.tsx](packages/ui/components/common/__tests__/truncated-tooltip.test.tsx)
- [packages/ui/components/common/deferred-tooltip.tsx](packages/ui/components/common/deferred-tooltip.tsx)
- [packages/ui/components/common/theme-provider.tsx](packages/ui/components/common/theme-provider.tsx)
- [packages/ui/components/common/truncated-tooltip.tsx](packages/ui/components/common/truncated-tooltip.tsx)
- [packages/ui/components/ui/tooltip.tsx](packages/ui/components/ui/tooltip.tsx)
- [packages/views/editor/extensions/mention-view.tsx](packages/views/editor/extensions/mention-view.tsx)
- [packages/views/issues/actions/__tests__/issue-actions-menu.test.tsx](packages/views/issues/actions/__tests__/issue-actions-menu.test.tsx)
- [packages/views/issues/actions/__tests__/use-issue-actions.test.tsx](packages/views/issues/actions/__tests__/use-issue-actions.test.tsx)
- [packages/views/issues/actions/issue-actions-menu-items.tsx](packages/views/issues/actions/issue-actions-menu-items.tsx)
- [packages/views/issues/actions/use-issue-actions.ts](packages/views/issues/actions/use-issue-actions.ts)
- [packages/views/issues/components/comment-card.tsx](packages/views/issues/components/comment-card.tsx)
- [packages/views/issues/components/execution-log-section.test.tsx](packages/views/issues/components/execution-log-section.test.tsx)
- [packages/views/issues/components/execution-log-section.tsx](packages/views/issues/components/execution-log-section.tsx)
- [packages/views/issues/components/issue-agent-header-chip.test.tsx](packages/views/issues/components/issue-agent-header-chip.test.tsx)
- [packages/views/issues/components/issue-agent-header-chip.tsx](packages/views/issues/components/issue-agent-header-chip.tsx)
- [packages/views/issues/components/issue-chip.test.tsx](packages/views/issues/components/issue-chip.test.tsx)
- [packages/views/issues/components/issue-chip.tsx](packages/views/issues/components/issue-chip.tsx)
- [packages/views/issues/components/issue-detail-route-comment-links.test.tsx](packages/views/issues/components/issue-detail-route-comment-links.test.tsx)
- [packages/views/issues/components/issue-detail-route.test.tsx](packages/views/issues/components/issue-detail-route.test.tsx)
- [packages/views/issues/components/issue-detail-route.tsx](packages/views/issues/components/issue-detail-route.tsx)
- [packages/views/issues/components/issue-detail.test.tsx](packages/views/issues/components/issue-detail.test.tsx)
- [packages/views/issues/components/issue-detail.tsx](packages/views/issues/components/issue-detail.tsx)
- [packages/views/issues/components/issue-hover-card.test.tsx](packages/views/issues/components/issue-hover-card.test.tsx)
- [packages/views/issues/components/issue-hover-card.tsx](packages/views/issues/components/issue-hover-card.tsx)
- [packages/views/issues/components/issue-mention-card.test.tsx](packages/views/issues/components/issue-mention-card.test.tsx)
- [packages/views/issues/components/issue-mention-card.tsx](packages/views/issues/components/issue-mention-card.tsx)
- [packages/views/issues/components/issue-property-pills.tsx](packages/views/issues/components/issue-property-pills.tsx)
- [packages/views/issues/components/issue-run-timeline.test.ts](packages/views/issues/components/issue-run-timeline.test.ts)
- [packages/views/issues/components/issue-run-timeline.ts](packages/views/issues/components/issue-run-timeline.ts)
- [packages/views/issues/components/issue-runs-dialog.test.tsx](packages/views/issues/components/issue-runs-dialog.test.tsx)
- [packages/views/issues/components/issue-runs-dialog.tsx](packages/views/issues/components/issue-runs-dialog.tsx)
- [packages/views/issues/components/pickers/assignee-picker.tsx](packages/views/issues/components/pickers/assignee-picker.tsx)
- [packages/views/issues/components/pickers/deferred-trigger.test.tsx](packages/views/issues/components/pickers/deferred-trigger.test.tsx)
- [packages/views/issues/components/pickers/due-date-picker.tsx](packages/views/issues/components/pickers/due-date-picker.tsx)
- [packages/views/issues/components/pickers/priority-picker.tsx](packages/views/issues/components/pickers/priority-picker.tsx)
- [packages/views/issues/components/pickers/property-picker.tsx](packages/views/issues/components/pickers/property-picker.tsx)
- [packages/views/issues/components/pickers/status-picker.test.tsx](packages/views/issues/components/pickers/status-picker.test.tsx)
- [packages/views/issues/components/pickers/status-picker.tsx](packages/views/issues/components/pickers/status-picker.tsx)
- [packages/views/issues/utils/status-options.ts](packages/views/issues/utils/status-options.ts)
- [packages/views/layout/animated-right-sidebar.tsx](packages/views/layout/animated-right-sidebar.tsx)
- [packages/views/locales/en/issues.json](packages/views/locales/en/issues.json)
- [packages/views/locales/fr/issues.json](packages/views/locales/fr/issues.json)
- [packages/views/locales/ja/issues.json](packages/views/locales/ja/issues.json)
- [packages/views/locales/ko/issues.json](packages/views/locales/ko/issues.json)
- [packages/views/locales/zh-Hans/issues.json](packages/views/locales/zh-Hans/issues.json)
- [packages/views/locales/zh-Hant/issues.json](packages/views/locales/zh-Hant/issues.json)
- [packages/views/modals/registry.tsx](packages/views/modals/registry.tsx)
- [packages/views/projects/components/project-chip.tsx](packages/views/projects/components/project-chip.tsx)
- [packages/views/projects/components/project-icon.tsx](packages/views/projects/components/project-icon.tsx)
- [packages/views/projects/components/project-picker.tsx](packages/views/projects/components/project-picker.tsx)

</details>



This page provides an in-end technical explanation of the `IssueDetail` view in Multica’s issue tracking system, focusing on the two-pane UI layout, virtualized timeline, title and description editors, property sidebar with picker pattern, optimistic updates, batch action toolbar, issue action menus, and mention/hover cards. It details the implementation architecture, data flow, key React components, hooks, and usage of third-party libraries like `react-virtuoso` for virtualization.

---

## Layout and Core Components

The `IssueDetail` component (`[packages/views/issues/components/issue-detail.tsx:1-135]()`) implements a resizable two-pane layout via the `ResizablePanelGroup` primitive (`[packages/views/issues/components/issue-detail.tsx:38-104]()`). This splits the UI into:

- **Main Content Area (Left Pane):** 
  - Houses the issue's title and description editors using `TitleEditor` and `ContentEditor` (`[packages/views/issues/components/issue-detail.tsx:41]()`).
  - Displays timeline entries (comments, activity logs, agent run projections) using the `Virtuoso` virtualized list component (`[packages/views/issues/components/issue-detail.tsx:12]()`).
  - Includes sub-issues, duplicates, execution logs (`[packages/views/issues/components/execution-log-section.tsx:89-158]()`), and quick action sections.
- **Property Sidebar (Right Pane):**
  - Displays issue metadata, managed through specialized pickers such as `StatusPicker`, `PriorityPicker`, `AssigneePicker`, `StagePicker`, and date pickers (`StartDatePicker`, `DueDatePicker`) (`[packages/views/issues/components/issue-detail.tsx:81-90]()`).
  - Additional sections like execution logs, wakeups, and plugin panels enrich context-specific information (`[packages/views/issues/components/issue-detail.tsx:111-120]()`).

The layout supports resizable panels with handles and persists their dimensions across sessions via `useDefaultLayout` and `usePanelRef` hooks (`[packages/views/issues/components/issue-detail.tsx:13-14]()`).

### Two-Pane Layout Architecture Diagram

```mermaid
graph TD
    subgraph "IssueDetail_Layout [issue-detail.tsx]"
        RPGroup["ResizablePanelGroup"]
        MainPanel["Main Content Panel (Left)"]
        SidePanel["Property Sidebar (Right)"]
        
        RPGroup --> MainPanel
        RPGroup --> SidePanel
        
        MainPanel --> TitleEditor["TitleEditor"]
        MainPanel --> ContentEditor["ContentEditor (Rich Text)"]
        MainPanel --> Timeline["Virtuoso Timeline Feed"]
        
        SidePanel --> StatusPicker["StatusPicker"]
        SidePanel --> PriorityPicker["PriorityPicker"]
        SidePanel --> AssigneePicker["AssigneePicker"]
        SidePanel --> StagePicker["StagePicker"]
        SidePanel --> StartDatePicker["StartDatePicker"]
        SidePanel --> DueDatePicker["DueDatePicker"]
        SidePanel --> LabelPicker["LabelPicker"]
        SidePanel --> ProjectPicker["ProjectPicker"]
        SidePanel --> ExecutionLog["ExecutionLogSection"]
        SidePanel --> WakeupsSection["WakeupsSection"]
        SidePanel --> PluginPanelSection["PluginPanelSection"]
    end
```

Sources:
- `[packages/views/issues/components/issue-detail.tsx:1-135]()`
- `[packages/views/issues/components/issue-detail.tsx:38-114]()`
- `[packages/views/issues/components/execution-log-section.tsx:89-158]()`

---

## Rich Text and Title Editing

- **`TitleEditor`** provides inline editable input that supports controlled update flow including focus management and blur-based saving (`[packages/views/issues/components/issue-detail.tsx:41]()`).
- **`ContentEditor`** is a Tiptap-powered rich text editor that supports markdown, mentions, slash commands, file drag-and-drop, and rich content embedding (`[packages/views/issues/components/issue-detail.tsx:41]()`).
- Draft content for issue descriptions and comments is managed through the `useCommentDraftStore` hook to prevent data loss across navigations or tab switches (`[packages/views/issues/components/comment-card.tsx:53]()`).
- File uploads are coordinated with an upload gate that blocks submissions while any file is still uploading (`[packages/views/issues/components/comment-input.tsx:31-39]()`).

The editors are lazily loaded and support optimistic local updates for fast UI feedback.

Sources:
- `[packages/views/issues/components/issue-detail.tsx:41]()`
- `[packages/views/issues/components/comment-card.tsx:53]()`
- `[packages/views/issues/components/comment-input.tsx:31-39]()`

---

## The Picker Pattern

Multica uses a consistent **Picker pattern** for issue property editing. Each picker encapsulates:

- A button or chip that shows current property value.
- A popover or dropdown with searchable command lists.
- Optimistic state updates when the user changes selections.
- Integration with the workspace property catalogs (`useIssueStatuses`, label lists, member/agent lists).

| Picker Component | Purpose | Implementation Highlights |
| :---------------- | :------ | :----------------------- |
| `StatusPicker` | Change workflow state of the issue | Uses `useIssueStatuses` to fetch status catalog and display status icon with labels (`[packages/views/issues/components/issue-detail.tsx:81-85]()`) |
| `PriorityPicker` | Set urgency/priority | Displays priority icons and labels (`[packages/views/issues/components/issue-detail.tsx:84-86]()`) |
| `AssigneePicker` | Assign team member or AI agent | Queries workspace member and agent lists; supports pinyin search filtering (`[packages/views/issues/components/pickers/assignee-picker.tsx:1-50]()`) |
| `StagePicker` | Assign task progression stage | Manages sibling sub-issue stages (`maxSiblingStage`) (`[packages/views/issues/components/issue-detail.tsx:87]()`) |
| `StartDatePicker` / `DueDatePicker` | Set dates with calendar UI | Custom date validation and calendar popovers (`[packages/views/issues/components/issue-detail.tsx:88-89]()`) |
| `LabelPicker` | Add or remove issue tags | Multi-select chips with autocomplete (`[packages/views/issues/components/issue-detail.tsx:91]()`) |
| `ProjectPicker` | Link the issue to a project | Queries project directory structure for workspace (`[packages/views/issues/components/issue-detail.tsx:98]()`) |
| `CustomPropertyValueEditor` | Edit custom property values | Supports dynamic property types with value editors (`[packages/views/issues/components/issue-detail.tsx:92]()`) |

These pickers are composed in the sidebar, enabling a consistent user experience for metadata editing.

Sources:
- `[packages/views/issues/components/issue-detail.tsx:81-98]()`
- `[packages/views/issues/components/pickers/assignee-picker.tsx:1-50]()`

---

## Data Flow, Optimistic Updates, and Revision Conflicts

### Update Flow

- Users can update issue fields via picker selections. Updates are routed through the `useIssueActions` hook (`[packages/views/issues/actions/use-issue-actions.ts:1-122]()`).
- This hook uses `useUpdateIssue` mutation to send partial updates as PATCH requests to the backend REST API at `/api/workspaces/{ws_id}/issues/{issue_id}` (`[packages/views/issues/actions/use-issue-actions.ts:64-120]()`).
- The API applies optimistic updates to the React Query cache for immediate UI reflection before the server confirms.

### Confirmation Gate for AI-related Actions

- Updates that might assign an issue to an AI agent or move it from parking require user confirmation.
- This is done using intent validation checks which trigger modal dialogs if needed (`[packages/views/issues/actions/use-issue-actions.ts:90-94]()`).
- Confirms intent before mutating the issue to avoid accidental agent runs.

### Revision Conflict Handling

- If a concurrent update occurs (e.g., another user modifies the issue), the backend returns a `revision_conflict` error.
- The UI responds by showing the `RevisionConflictCompare` component (`[packages/views/issues/components/issue-detail.tsx:106]()`) which lets users compare local vs. server versions and decide what to keep.
- This ensures data integrity and prevents silent overwrites on conflicting edits.

### Update Data Flow Diagram

```mermaid
sequenceDiagram
    participant UI as "IssueDetail / Property Pickers"
    participant UseActions as "useIssueActions (useUpdateIssue)"
    participant API as "Go Backend API /issues/{id}"
    participant WebSocket as "realtime.Hub"

    UI->>UseActions: updateField(partial issue data)
    UseActions->>API: PATCH /issues/{id} with optimistic cache update
    API-->>WebSocket: Broadcast "issue:updated" event to workspace room
    API-->>UseActions: 200 OK with updated issue data
    UseActions-->>UI: Cache update confirmation

    alt Revision Conflict
        API-->>UseActions: 409 Conflict (revision_conflict)
        UseActions-->>UI: Show RevisionConflictCompare dialog
    end
```

Sources:
- `[packages/views/issues/actions/use-issue-actions.ts:1-122]()`
- `[packages/views/issues/components/issue-detail.tsx:106]()`

---

## Batch Action Toolbar and Issue Actions Menus

### Batch Action Toolbar

- A batch action toolbar appears when multiple issues are selected across board, list, or table views.
- It is powered by selection state stores which track currently selected issue identifiers.
- Users can bulk update statuses, assign priorities, labels, and delete selected issues with batch operations.

### Single Issue Action Menus

- For single issues, the UI offers dropdown menus and context menus via `IssueActionsDropdown`, `IssueActionsContextMenu`, and `IssueActionsMenuItems` (`[packages/views/issues/actions/issue-actions-menu-items.tsx:106-112]()`).
- These menus provide quick actions such as:
  - Pin/unpin the issue for quick access (`[packages/views/issues/actions/issue-actions-menu-items.tsx:128-132]()`).
  - Copying the issue link or local workdir path (`[packages/views/issues/actions/issue-actions-menu-items.tsx:132,165]()`).
  - Opening the issue in a new tab or the same tab (`[packages/views/issues/actions/issue-actions-menu-items.tsx:130]()`).
  - Creating sub-issues or setting/removing parents (`[packages/views/issues/actions/issue-actions-menu-items.tsx:133-137]()`).
  - Marking duplicates or deleting the issue with confirmation modals (`[packages/views/issues/actions/issue-actions-menu-items.tsx:138-139]()`).

Sources:
- `[packages/views/issues/actions/issue-actions-menu-items.tsx:1-180]()`

---

## Comments, Timeline, and Agent Run Projections

### Virtualized Timeline

- The issue timeline is handled using **`Virtuoso`** (`[packages/views/issues/components/issue-detail.tsx:13]()`) for efficient virtualization of large comment and activity lists.
- Timeline entries include:
  - Regular **comments** rendered via the `CommentCard` component supporting markdown, reactions, edit/delete, moderation, and replies (`[packages/views/issues/components/comment-card.tsx:1-147]()`).
  - **Agent run projections** which are live visualizations of agent task executions tied to comments or issue events (`[packages/views/issues/components/comment-runs.ts:1-50]()`).
  - Resolved thread management using `ResolvedThreadBar` and thread minimap navigation (`[packages/views/issues/components/issue-detail.tsx:110-112]()`).

### Agent Run Projections and Comment Runs

- Background AI tasks spawned by triggers emit timeline-friendly representations ('runs').
- Runs are projected inline next to their activating comments, with real-time status, and inline controls for stopping or continuing them via `ExecutionLogSection` (`[packages/views/issues/components/execution-log-section.tsx:89-158]()`).

Sources:
- `[packages/views/issues/components/issue-detail.tsx:13-112]()`
- `[packages/views/issues/components/comment-card.tsx:1-147]()`
- `[packages/views/issues/components/execution-log-section.tsx:89-158]()`

---

## Mention and Hover Cards

To facilitate rich references across issues and entities:

- **`IssueHoverCard`** shows detailed information about an issue on hover over a link/chip, using workspace data and fallback labels (`[packages/views/issues/components/issue-hover-card.tsx:1]()`).
- **`IssueMentionCard`** wraps issue mentions with navigable links as well as hover previews (`[packages/views/issues/components/issue-mention-card.tsx:1-68]()`).
- **`IssueAgentHeaderChip`** tracks active AI agent tasks in the header and surfaces quick popovers (`[packages/views/issues/components/issue-agent-header-chip.tsx:51-96]()`).

Sources:
- `[packages/views/issues/components/issue-hover-card.tsx:1]()`
- `[packages/views/issues/components/issue-mention-card.tsx:1-68]()`
- `[packages/views/issues/components/issue-agent-header-chip.tsx:51-96]()`

---

## Code Entity Mapping Diagram

This diagram bridges conceptual UI elements with key React components and hooks in the codebase:

```mermaid
graph TD
    UI["IssueDetail [issue-detail.tsx]"] -->|"Manages layout & timeline"| Virtuoso["Virtuoso [react-virtuoso]"]
    UI -->|"Renders title editor"| TitleEditor["TitleEditor [issue-detail.tsx:41]"]
    UI -->|"Renders description editor"| ContentEditor["ContentEditor [issue-detail.tsx:41]"]
    UI -->|"Hosts property pickers"| Pickers["StatusPicker, PriorityPicker, AssigneePicker [pickers/*]"]
    UI -->|"Initiates actions"| IssueActions["useIssueActions [use-issue-actions.ts]"]

    IssueActions -->|"Triggers update mutation"| useUpdateIssue["useUpdateIssue Hook"]
    useUpdateIssue -->|"Uses REST API"| BackendAPI["Go backend API /workspaces/{id}/issues/{id}"]
    BackendAPI -->|Broadcasts| WebSocketHub["realtime.Hub"]

    UI -->|"Renders comments"| CommentCard["CommentCard [comment-card.tsx]"]
    UI -->|"Projects agent tasks"| ExecutionLog["ExecutionLogSection [execution-log-section.tsx]"]

    UI -->|"Shows mention previews"| IssueMentionCard["IssueMentionCard [issue-mention-card.tsx]"]
    UI -->|"Shows hover cards"| IssueHoverCard["IssueHoverCard [issue-hover-card.tsx]"]
```

Sources:
- `[packages/views/issues/components/issue-detail.tsx:1-135]()`
- `[packages/views/issues/actions/use-issue-actions.ts:1-122]()`
- `[packages/views/issues/components/comment-card.tsx:1-147]()`
- `[packages/views/issues/components/execution-log-section.tsx:89-158]()`
- `[packages/views/issues/components/issue-mention-card.tsx:1-68]()`
- `[packages/views/issues/components/issue-hover-card.tsx:1]()`

---

# Page: Comments, Timeline and Triggers

# Comments, Timeline and Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/issues/cache-coordinator.test.ts](packages/core/issues/cache-coordinator.test.ts)
- [packages/core/issues/cache-coordinator.ts](packages/core/issues/cache-coordinator.ts)
- [packages/core/issues/delete-cache.ts](packages/core/issues/delete-cache.ts)
- [packages/core/issues/mutations.test.tsx](packages/core/issues/mutations.test.tsx)
- [packages/core/issues/mutations.ts](packages/core/issues/mutations.ts)
- [packages/core/issues/queries.test.ts](packages/core/issues/queries.test.ts)
- [packages/core/issues/queries.ts](packages/core/issues/queries.ts)
- [packages/core/issues/revision-realtime.test.ts](packages/core/issues/revision-realtime.test.ts)
- [packages/core/issues/ws-updaters.test.ts](packages/core/issues/ws-updaters.test.ts)
- [packages/core/issues/ws-updaters.ts](packages/core/issues/ws-updaters.ts)
- [packages/core/realtime/use-realtime-sync-comment.test.tsx](packages/core/realtime/use-realtime-sync-comment.test.tsx)
- [packages/core/types/api.ts](packages/core/types/api.ts)
- [packages/core/types/squad.ts](packages/core/types/squad.ts)
- [packages/views/agents/components/tabs/task-failure.test.ts](packages/views/agents/components/tabs/task-failure.test.ts)
- [packages/views/agents/components/tabs/task-failure.ts](packages/views/agents/components/tabs/task-failure.ts)
- [packages/views/issues/components/comment-runs.test.ts](packages/views/issues/components/comment-runs.test.ts)
- [packages/views/issues/components/comment-runs.ts](packages/views/issues/components/comment-runs.ts)
- [packages/views/issues/components/inline-comment-run.test.tsx](packages/views/issues/components/inline-comment-run.test.tsx)
- [packages/views/issues/components/inline-comment-run.tsx](packages/views/issues/components/inline-comment-run.tsx)
- [packages/views/issues/hooks/use-issue-timeline.test.tsx](packages/views/issues/hooks/use-issue-timeline.test.tsx)
- [packages/views/issues/hooks/use-issue-timeline.ts](packages/views/issues/hooks/use-issue-timeline.ts)
- [packages/views/locales/en/squads.json](packages/views/locales/en/squads.json)
- [packages/views/locales/zh-Hans/squads.json](packages/views/locales/zh-Hans/squads.json)
- [packages/views/squads/components/squad-detail-page.tsx](packages/views/squads/components/squad-detail-page.tsx)
- [server/cmd/server/comment_trigger_integration_test.go](server/cmd/server/comment_trigger_integration_test.go)
- [server/internal/handler/agent_access_test.go](server/internal/handler/agent_access_test.go)
- [server/internal/handler/comment.go](server/internal/handler/comment.go)
- [server/internal/handler/comment_list_test.go](server/internal/handler/comment_list_test.go)
- [server/internal/handler/comment_reconcile_test.go](server/internal/handler/comment_reconcile_test.go)
- [server/internal/handler/comment_trigger_preview_test.go](server/internal/handler/comment_trigger_preview_test.go)
- [server/internal/handler/issue.go](server/internal/handler/issue.go)
- [server/internal/handler/mention_self_trigger_test.go](server/internal/handler/mention_self_trigger_test.go)
- [server/internal/handler/squad.go](server/internal/handler/squad.go)
- [server/internal/handler/squad_comment_trigger_test.go](server/internal/handler/squad_comment_trigger_test.go)
- [server/internal/handler/squad_member_status_test.go](server/internal/handler/squad_member_status_test.go)
- [server/internal/handler/task_supplement.go](server/internal/handler/task_supplement.go)
- [server/internal/handler/trigger_test.go](server/internal/handler/trigger_test.go)
- [server/pkg/db/generated/comment.sql.go](server/pkg/db/generated/comment.sql.go)
- [server/pkg/db/generated/issue.sql.go](server/pkg/db/generated/issue.sql.go)
- [server/pkg/db/generated/squad.sql.go](server/pkg/db/generated/squad.sql.go)
- [server/pkg/db/queries/comment.sql](server/pkg/db/queries/comment.sql)
- [server/pkg/db/queries/issue.sql](server/pkg/db/queries/issue.sql)
- [server/pkg/db/queries/squad.sql](server/pkg/db/queries/squad.sql)

</details>



Multica features a comprehensive rich-text comment system, unified issue timeline, and an automated agent trigger engine that collectively enable seamless collaboration between human team members and AI agents. This page delves into the technical details for comment creation/editing, threading and resolution, comment-runs projection of agent tasks, trigger chips and preview, `on_comment`/`on_mention` trigger logic, mention expansion, loop suppression, the issue timeline hook, and the activity feed.

---

## Comment Creation, Editing and Data Persistence

Comments in Multica are stored persistently in the PostgreSQL `comments` table and exposed by the backend as part of a unified timeline. Comments can be authored by both human members and AI agents, supporting features like threading, revisions, reactions, and attachments.

### Backend Architecture

- **Data Model**: Comments include fields such as `author_type` (`"member"` or `"agent"`), `author_id`, and `parent_id` for nested threading. They have revision control to handle concurrency, and support reactions and attachments as embedded associations [server/internal/handler/comment.go:28-94]().
- **Timeline Integration**: Comments are merged with activity log entries to form a single, chronologically ordered issue timeline [server/internal/handler/activity.go:17-58]().
- **Comment Summarization**: To efficiently provide context to AI agents within token limits, large comment content is clipped via summary helpers such as `summaryContentRunes` [server/internal/handler/comment.go:138-144]().

### Frontend Editors and Draft Store

- **Editors**: The rich-text `CommentInput` and `ReplyInput` components wrap a Tiptap content editor. They handle complex text editing, file attachments via upload hooks, and support markdown, mentions, and rich content [packages/views/issues/components/comment-input.tsx:31-103](), [packages/views/issues/components/reply-input.tsx:49-124]().
- **Draft Persistence**: User input drafts and attached files in comment and reply editors are persisted in global Zustand stores that survive component unmounts and re-mounts, preserving in-progress edits and uploads across UI navigation [packages/views/issues/components/comment-input.tsx:90-103](), [packages/views/issues/components/reply-input.tsx:83-124]().

```mermaid
graph TD
    User["User types in CommentInput / ReplyInput"]
    Store["useCommentDraftStore"]
    Handler["server/internal/handler/comment.go"]
    DB["PostgreSQL comments Table"]
    WS["realtime.Hub Broadcast"]
    Hook["useIssueTimeline hook"]
    UI["CommentCard & TimelineView"]

    User -->|Updates draft| Store
    User -->|Submits content| Handler
    Handler --> DB
    DB --> WS
    WS --> Hook
    Hook --> UI

    subgraph Code_Space
        Handler -->|calls| CreateComment["db.Queries.CreateComment"]
        Hook -->|listens| WSEvent["comment:created / comment:updated"]
    end
```

Sources: [server/internal/handler/comment.go:28-94](), [packages/views/issues/components/comment-input.tsx:31-103](), [packages/views/issues/components/reply-input.tsx:49-124](), [packages/views/issues/hooks/use-issue-timeline.ts:142-205]()

---

## Threading, Resolution and Folding

Multica models discussions as thread trees of comments that can be nested and resolved.

- **Thread Resolution**: Comments threads can be marked resolved or unresolved using mutations exposed by the frontend. Single-resolution invariants are enforced via database queries like `ClearOtherThreadResolutions` which ensures a thread has at most one resolved comment [server/pkg/db/generated/comment.sql.go:56-110]().
- **UI Folding**: Resolved threads can be visually folded into a compact summary bar to reduce timeline clutter while preserving context [packages/views/issues/components/comment-card.tsx:45-52]().
- **Virtualized Timeline**: The issue timeline uses efficient rendering techniques for long comment/activity feeds in `IssueDetail` [packages/views/issues/components/issue-detail.tsx:12-13](). Draft state for replies is kept safe across unmounts due to virtualization.

Sources: [server/pkg/db/generated/comment.sql.go:56-110](), [packages/views/issues/components/comment-card.tsx:45-52]()

---

## Issue Timeline Hook and Activity Feed

The frontend timeline view is encapsulated in hooks such as `useIssueTimeline`, which provides a paginated and real-time updatable timeline consisting of both comments and activity logs.

### Real-Time Event Handling and Cache Patching

- `useIssueTimeline` listens to WebSocket events such as `comment:created`, `comment:updated`, `comment:resolved`, and `comment:deleted`.
- Rather than refetching the full timeline on updates, it performs cache patches directly on the TanStack Query cache keyed by `issueKeys.timeline(issueId)` ensuring reactive UI updates [packages/views/issues/queries.ts:157-160]().

### Backend Timeline Endpoint and Data Merging

- The backend activity handler returns a merged, chronologically sorted list combining activity logs and comments. Each timeline entry carries rich metadata [server/internal/handler/activity.go:17-58]().
- To prevent overly large responses, timeline hard caps are enforced, signalling truncation via HTTP headers [server/internal/handler/activity.go:57-92]().

Sources: [packages/core/issues/queries.ts:157-160](), [server/internal/handler/activity.go:17-92]()

---

## Comment-Runs Projection of Agent Tasks

When comments trigger AI agent tasks, their asynchronous execution is visualized inline within the comment thread via “comment runs.” This projects the run state and logs of agent tasks triggered by user comments.

### View Model Construction

- The utility `buildCommentRunView` associates queued or completed agent tasks with their triggering comments based on `trigger_comment_id` and other task comment delivery IDs [packages/views/issues/components/comment-runs.ts:1-60]().
- It filters out obsolete runs (cancelled due to comment changes) to keep the timeline clean.

### Inline Rendering

- The `InlineCommentRun` React component renders each active or completed agent run inside the comment thread, showing real-time streamed messages, tool invocations, status icons, and controls for cancellation or retry [packages/views/issues/components/inline-comment-run.tsx:1-50]().
- This allows seamless context switching and debugging of agent runs directly within discussion threads without needing to navigate away.

```mermaid
graph TD
    Comment["Comment with Mention / Trigger"]
    Enqueue["TaskService.EnqueueTaskForIssue"]
    TaskQueue["agent_task_queue DB Table"]
    Daemon["Daemon Execution Run"]
    WS["WebSocket Event Stream"]
    Hook["useIssueTimeline / useNewRunIds"]
    Projection["comment-runs.ts: buildCommentRunView"]
    UI["InlineCommentRun in CommentCard"]

    Comment --> Enqueue
    Enqueue --> TaskQueue
    TaskQueue --> Daemon
    Daemon --> WS
    WS --> Hook
    Hook --> Projection
    Projection --> UI

    subgraph Natural_Language_and_Code
        Comment -->|User comment| TaskQueue
        Projection -->|React state| UI
    end
```

Sources: [packages/views/issues/components/comment-runs.ts:1-60](), [server/cmd/server/comment_trigger_integration_test.go:74-112]()

---

## Agent Triggers, Mention Expansion, and Loop Suppression

Agent execution is driven by comment-trigger logic implemented in the backend with careful loop and cascade controls.

### Core Trigger Logic

1. **Self-trigger Prevention**  
   To avoid infinite recursive loops, agents do not trigger tasks on comments they authored themselves [server/pkg/db/generated/comment.sql.go:187-210]().

2. **Mention-Based Triggering (`on_mention`)**  
   When an agent, member, or squad is explicitly mentioned in a comment (via Tiptap mention syntax), that specific agent or the squad leader is enqueued for execution [server/cmd/server/comment_trigger_integration_test.go:19-41]().  
   Mention expansion resolves squad mentions into their leader agents.

3. **Default Assignee Trigger (`on_comment`)**  
   If a human comments without any explicit agent mention, then the issue’s assigned agent or squad leader is triggered to respond.

### Loop Suppression and Cascade Guardrails

- The system uses task tokens (`mat_` tokens) that tightly bind agent requests to a specific agent-task-session for secure identity and loop detection.  
- Multiple rapid triggers for the same inputs are suppressed to avoid duplicate tasks.  
- Integration tests verify that explicit mentions suppress the implicit squad leader trigger, helping avoid duplicate or unwanted wake-ups [server/cmd/server/comment_trigger_integration_test.go:134-170]().

Sources: [server/pkg/db/generated/comment.sql.go:187-210](), [server/cmd/server/comment_trigger_integration_test.go:17-189]()

---

## Trigger Chips, Preview and Suppression UI

To improve user control over agent invocation, Multica’s frontend provides live preview and toggling of which agents will be triggered upon comment submission.

- **Preview Computation (`useCommentTriggerPreview`)**  
  This hook analyzes current draft content to identify which agents the comment will trigger if submitted. It computes triggers live based on detected mentions and issue assignment [packages/core/issues/queries.ts:164-167]().

- **Trigger Chips UI**  
  Rendered below the comment or reply editor, these chips list the agents that will react and allow toggling suppression fields (`suppress_agent_ids`) to prevent implicit triggers selectively before submission [server/pkg/db/generated/comment.sql.go:20-52]().

These controls give transparency and fine-grained control over AI agent automation within teams.

Sources: [packages/core/issues/queries.ts:164-167](), [server/pkg/db/generated/comment.sql.go:20-52]()

---

## Mapping Natural Language Features to Code Entities

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Comment["User comment text with mentions"]
        NL_TriggerPreview["Live Trigger Preview UI"]
        NL_RunsProjection["Agent task run projection in timeline"]
        NL_TimelineFeed["Issue timeline with comments + activity"]
    end

    subgraph Code_Entity_Space
        BE_CommentHandler["server/internal/handler/comment.go"]
        FE_CommentEditor["CommentInput & ReplyInput"]
        BE_TimelineHandler["server/internal/handler/activity.go"]
        FE_TimelineHook["useIssueTimeline"]
        BE_TaskQueue["agent_task_queue & TaskService"]
        FE_CommentRunView["comment-runs.ts: buildCommentRunView"]
        FE_InlineRunComp["InlineCommentRun"]
        FE_TriggerPreviewHook["commentTriggerPreview"]
        FE_TriggerChipsComp["CommentTriggerChips"]
    end

    NL_Comment -->|Submit| FE_CommentEditor
    FE_CommentEditor --> BE_CommentHandler
    BE_CommentHandler --> BE_TimelineHandler
    BE_TimelineHandler --> FE_TimelineHook
    FE_TimelineHook --> NL_TimelineFeed

    NL_Comment --> FE_TriggerPreviewHook
    FE_TriggerPreviewHook --> FE_TriggerChipsComp

    NL_TimelineFeed --> FE_CommentRunView
    FE_CommentRunView --> FE_InlineRunComp
    NL_Comment --> BE_TaskQueue
    BE_TaskQueue --> FE_CommentRunView
```

Sources: [server/internal/handler/comment.go:1-100](), [server/internal/handler/activity.go:1-100](), [packages/core/issues/queries.ts:150-167]()

---

## Data Flow for Comment Runs and Triggering

```mermaid
sequenceDiagram
    participant Client as Frontend Client (React)
    participant API as Backend API (Go Handler)
    participant DB as PostgreSQL DB
    participant Daemon as Agent Daemon

    Client->>API: Submit Comment with Mentions
    API->>DB: Persist Comment in comments table
    API->>DB: Enqueue Agent Tasks if triggered
    DB->>Daemon: Daemon polls task queue
    Daemon->>Daemon: Execute agent run
    Daemon->>API: Emit WebSocket events for task status/logs
    API->>Client: Push WS events comment:created / task:*
    Client->>Client: Patch timeline cache and project runs inline
```

Sources: [server/internal/handler/comment.go:1-100](), [server/cmd/server/comment_trigger_integration_test.go:74-112]()

---

Sources:
- [server/internal/handler/activity.go:17-92]()
- [server/internal/handler/comment.go:28-144]()
- [server/pkg/db/generated/comment.sql.go:20-110]()
- [server/cmd/server/comment_trigger_integration_test.go:17-189]()
- [packages/core/issues/queries.ts:150-167]()
- [packages/views/issues/components/comment-runs.ts:1-60]()

---

# Page: Projects and Sub-issues

# Projects and Sub-issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/app/(app)/[workspace]/project/[id]/add-resource.tsx](apps/mobile/app/(app)/[workspace]/project/[id]/add-resource.tsx)
- [apps/mobile/components/project/project-resources-section.tsx](apps/mobile/components/project/project-resources-section.tsx)
- [apps/mobile/data/mutations/projects.test.ts](apps/mobile/data/mutations/projects.test.ts)
- [apps/mobile/data/mutations/projects.ts](apps/mobile/data/mutations/projects.ts)
- [apps/mobile/data/realtime/project-ws-updaters.test.ts](apps/mobile/data/realtime/project-ws-updaters.test.ts)
- [apps/mobile/data/realtime/project-ws-updaters.ts](apps/mobile/data/realtime/project-ws-updaters.ts)
- [e2e/project-resource-ref.spec.ts](e2e/project-resource-ref.spec.ts)
- [packages/core/github/repo-ref.test.ts](packages/core/github/repo-ref.test.ts)
- [packages/core/github/repo-ref.ts](packages/core/github/repo-ref.ts)
- [packages/core/projects/resource-queries.test.tsx](packages/core/projects/resource-queries.test.tsx)
- [packages/core/projects/resource-queries.ts](packages/core/projects/resource-queries.ts)
- [packages/core/types/project.ts](packages/core/types/project.ts)
- [packages/views/locales/en/projects.json](packages/views/locales/en/projects.json)
- [packages/views/locales/ja/projects.json](packages/views/locales/ja/projects.json)
- [packages/views/locales/ko/projects.json](packages/views/locales/ko/projects.json)
- [packages/views/locales/zh-Hans/projects.json](packages/views/locales/zh-Hans/projects.json)
- [packages/views/modals/create-project.test.tsx](packages/views/modals/create-project.test.tsx)
- [packages/views/modals/create-project.tsx](packages/views/modals/create-project.tsx)
- [packages/views/projects/components/local-directory-mode-dialog.test.tsx](packages/views/projects/components/local-directory-mode-dialog.test.tsx)
- [packages/views/projects/components/local-directory-mode-dialog.tsx](packages/views/projects/components/local-directory-mode-dialog.tsx)
- [packages/views/projects/components/project-picker.open-state.test.tsx](packages/views/projects/components/project-picker.open-state.test.tsx)
- [packages/views/projects/components/project-resources-github-ref.test.tsx](packages/views/projects/components/project-resources-github-ref.test.tsx)
- [packages/views/projects/components/project-resources-section.tsx](packages/views/projects/components/project-resources-section.tsx)
- [server/cmd/multica/cmd_project.go](server/cmd/multica/cmd_project.go)
- [server/cmd/multica/cmd_project_test.go](server/cmd/multica/cmd_project_test.go)
- [server/cmd/server/autopilot_failure_monitor.go](server/cmd/server/autopilot_failure_monitor.go)
- [server/cmd/server/inbox_recipient_test.go](server/cmd/server/inbox_recipient_test.go)
- [server/cmd/server/notification_membership_test.go](server/cmd/server/notification_membership_test.go)
- [server/internal/daemon/local_directory.go](server/internal/daemon/local_directory.go)
- [server/internal/daemon/local_directory_test.go](server/internal/daemon/local_directory_test.go)
- [server/internal/handler/issue_child_done_test.go](server/internal/handler/issue_child_done_test.go)
- [server/internal/handler/project.go](server/internal/handler/project.go)
- [server/internal/handler/project_partial_update_test.go](server/internal/handler/project_partial_update_test.go)
- [server/internal/handler/project_resource.go](server/internal/handler/project_resource.go)
- [server/internal/handler/project_resource_partial_update_test.go](server/internal/handler/project_resource_partial_update_test.go)
- [server/internal/handler/project_resource_test.go](server/internal/handler/project_resource_test.go)
- [server/internal/handler/project_validation_test.go](server/internal/handler/project_validation_test.go)
- [server/internal/inbox/create.go](server/internal/inbox/create.go)
- [server/internal/service/autopilot_quota_notifications.go](server/internal/service/autopilot_quota_notifications.go)
- [server/internal/service/issue_wakeup_capacity_test.go](server/internal/service/issue_wakeup_capacity_test.go)
- [server/internal/service/issue_wakeup_condition.go](server/internal/service/issue_wakeup_condition.go)
- [server/internal/service/issue_wakeup_condition_pr_test.go](server/internal/service/issue_wakeup_condition_pr_test.go)
- [server/internal/service/issue_wakeup_condition_test.go](server/internal/service/issue_wakeup_condition_test.go)
- [server/internal/service/issue_wakeup_system.go](server/internal/service/issue_wakeup_system.go)
- [server/pkg/db/generated/project.sql.go](server/pkg/db/generated/project.sql.go)
- [server/pkg/db/generated/project_resource.sql.go](server/pkg/db/generated/project_resource.sql.go)
- [server/pkg/db/queries/project.sql](server/pkg/db/queries/project.sql)
- [server/pkg/db/queries/project_resource.sql](server/pkg/db/queries/project_resource.sql)

</details>



This page covers the implementation and architecture of Multica's Projects feature and Sub-issue hierarchy management. It details project entities, resource attachments (GitHub repositories and local directories with execution modes), backend REST handlers, advanced search indexing, project-issue linking, and the sub-issue stage-barrier propagation engine that coordinates multi-step agent tasks.

---

## 1. Project Entity and Resource Architecture

Projects serve as high-level organizational containers for issues and provide durable context for AI agents' task executions. The core project metadata is persisted in the PostgreSQL `project` table. Associated external resources, such as code repositories or local folder paths, are linked through the `project_resource` table [server/internal/handler/project.go:24-50]().

| Property      | Type             | Description                                                                                 |
|---------------|------------------|---------------------------------------------------------------------------------------------|
| `title`       | `string`         | The name/title of the project [server/internal/handler/project.go:27]().                    |
| `status`      | `string`         | Lifecycle state enum with values: `planned`, `in_progress`, `paused`, `completed`, `cancelled` [server/cmd/multica/cmd_project.go:94-96]().|
| `priority`    | `string`         | Importance level: `none`, `low`, `medium`, `high`, `urgent` [server/internal/handler/project.go:31]().|
| `lead_type`   | `*string`        | Discriminator for lead type: either `"member"` or `"agent"` [server/internal/handler/project.go:32]().|
| `lead_id`     | `*string`        | The ID of the assigned user or AI agent as the project lead [server/internal/handler/project.go:33]().|
| `icon`        | `*string`        | An emoji or icon string representing the project [server/internal/handler/project.go:29]().|
| `description` | `*string`        | Rich text description shared as context for AI agents on runs within this project [server/internal/handler/project.go:28]().|
| `workflow_id` | `*string`        | Workflow assigned to the project; null uses the workspace default workflow [server/internal/handler/project.go:47-49]().|

Resources are attached to projects and come in two main types [server/internal/handler/project_resource.go:78-86]():

1. **`github_repo`**: Refers to a remote GitHub repository via a URL string stored in `resource_ref`. This allows linking external source code context to the project [server/internal/handler/project_resource.go:88-92]().  
2. **`local_directory`**: Refers to a local filesystem directory on a machine running the Multica desktop app's daemon. The resource reference encodes [server/internal/handler/project_resource.go:134-149]():
   - `local_path`: Absolute directory path on disk [server/internal/handler/project_resource.go:145]().
   - `daemon_id`: Identifier of the local daemon machine [server/internal/handler/project_resource.go:146]().
   - `execution_mode`: Two modes control how AI tasks execute on this folder [server/internal/handler/project_resource.go:118-132]():
     - `in_place` (default): Tasks modify files directly in the directory, runs are serialized to avoid conflicts [server/internal/handler/project_resource.go:121-125].
     - `worktree`: Tasks run in parallel on isolated git worktrees, producing results as branches (e.g., `agent/...`) in the repository, leaving the working copy untouched [server/internal/handler/project_resource.go:126-132].

```mermaid
classDiagram
  class dbProject {
    +UUID id
    +UUID workspace_id
    +string title
    +string status
    +string priority
    +string lead_type
    +UUID lead_id
    +UUID workflow_id
  }
  class ProjectResponse {
    +string id
    +string workspace_id
    +string title
    +string status
    +string priority
    +int64 issue_count
    +int64 done_count
    +int64 resource_count
  }
  class ProjectResourceResponse {
    +string id
    +string project_id
    +string resource_type
    +json resource_ref
  }
  class LocalDirectoryResourceRef {
    +string local_path
    +string daemon_id
    +string? label
    +string execution_mode
  }

  ProjectResponse --> dbProject : maps_from
  ProjectResourceResponse --> LocalDirectoryResourceRef : embeds_ref
```
Sources: [server/internal/handler/project.go:24-50](), [server/internal/handler/project_resource.go:23-51](), [server/internal/handler/project_resource.go:134-149]()

---

## 2. Backend Project Handler and Search

`server/internal/handler/project.go` implements the backend HTTP API handlers for managing projects and their associated resources. The handlers are mounted under workspace-scoped routes, enforcing multi-tenancy.

### Key Handler Functions

- **`ListProjects`**: Fetches all projects in a workspace with optional filtering by status and priority [server/internal/handler/project.go:144-162](). It performs batch retrievals of related aggregate statistics using efficient SQL joins [server/internal/handler/project.go:168-180]():
  - Uses `Queries.GetProjectIssueStats` to fetch total issue counts and number done per project [server/pkg/db/generated/project.sql.go:130-150]().
  - Uses `Queries.GetProjectResourceCounts` to fetch resource counts per project [server/internal/handler/project.go:97-103]().

- **`CreateProject` / `UpdateProject`**: Accept project metadata and an optional array of initial resource attachments [server/internal/handler/project.go:105-120](). They validate each resource's payload including type and references, then persist the project and associated resource rows in a transactional manner [server/internal/handler/project_resource.go:74-86]().

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant ChiRouter as "ChiRouter"
    participant Handler as "handler.ProjectHandler"
    participant Queries as "db.Queries"
    participant DB as "PostgreSQL"

    Client->>ChiRouter: GET /api/projects?workspace_id=...
    ChiRouter->>Handler: ListProjects(w, r)
    Handler->>Queries: ListProjects(ctx, ListProjectsParams)
    Queries->>DB: SELECT ... FROM project WHERE ...
    DB-->>Queries: []db.Project
    Queries-->>Handler: []db.Project
    Handler->>Queries: GetProjectIssueStats(...)
    Handler->>Queries: GetProjectResourceCounts(...)
    Queries->>DB: Aggregate counts query
    DB-->>Queries: Stats rows
    Queries-->>Handler: Issue & Resource counts
    Handler-->>Client: 200 OK (ProjectResponse[])
```
Sources: [server/internal/handler/project.go:144-180](), [server/pkg/db/generated/project.sql.go:130-170]()

---

## 3. Sub-Issue Hierarchy and Stage-Barrier Propagation

Multica supports hierarchical issue decomposition through parent and child issue relationships [server/internal/handler/issue_child_done_test.go:18-24](). Sub-issues allow complex tasks to be broken into stages and further subdivided. Coordinating stage completions and notifications is critical to avoid infinite task loops and excessive noise.

### Stage-Barrier Propagation Engine

Implemented in the server packages, the system enforces **stage-barrier rules** when a child issue's status changes to a terminal state (e.g., `done` or `cancelled`) [server/internal/handler/issue_child_done_test.go:78-89]() [server/internal/service/issue_wakeup_condition.go:34-57]():

1. **Terminal Transition Trigger**: Only triggers when transitioning from a non-terminal status to a terminal one [server/internal/handler/issue_child_done_test.go:78-89]().
2. **Parent Issue State Guard**: If the parent is already in a terminal or parked backlog state, notification and wake-up logic are skipped.
3. **Assignee Type Filter**: If the parent assignee is a human member rather than an AI agent, automated comments or wakeups can be adapted or skipped.
4. **Stage Barrier Evaluation (`stageBarrierClosed`)**: Sub-issues can be grouped by their `stage` integer property. Parent notification and wake-up proceed only when all siblings in the lowest unfinished stage reach a terminal state [server/internal/service/issue_wakeup_condition.go:44-49]().

```mermaid
sequenceDiagram
    participant Child as "db.Issue (Child)"
    participant Service as "IssueWakeupService"
    participant DB as "PostgreSQL"
    participant Parent as "db.Issue (Parent)"

    Child->>Service: Status update to terminal
    Service->>DB: Check parent stage barrier
    DB-->>Service: Stage evaluation results
    alt Stage Barrier Met & Parent Active
        Service->>Parent: Insert system notification / comment
        Service->>Parent: Wake assigned agent task
    end
```
Sources: [server/internal/handler/issue_child_done_test.go:18-61](), [server/internal/service/issue_wakeup_condition.go:34-57]()

---

## 4. Frontend Views, Pickers, and Navigation

The frontend React client implements rich UI components to create, list, detail, and manage projects and their sub-issues. These components leverage shared stores and API hooks from `@multica/core` packages [packages/views/modals/create-project.tsx:24-37]().

### Key Frontend Components

- **`ProjectsPage`**: Displays a collection of projects in various views (compact card grid, table). Supports sorting by priority or status using maps like `PROJECT_STATUS_ORDER` and `PROJECT_PRIORITY_ORDER` [packages/views/modals/create-project.tsx:28-31]().
- **`ProjectDetail`**: Shows project properties, progress summaries, linked issues, and related resources. Contains embedded components for editing metadata [packages/views/projects/components/project-resources-section.tsx:113-134]().
- **Project Pickers**: Controlled UI dropdowns and command palettes allowing users to assign or filter issues by projects.
- **Resource Management UIs**: The `ProjectResourcesSection` component lists attached resources, supports adding/removing GitHub repositories or local directories, and offers mode selection dialogues (`worktree` vs `in_place`) [packages/views/projects/components/project-resources-section.tsx:113-152]().

```mermaid
classDiagram
  class ProjectsPage {
    +useProjectDraftStore()
    +render project list/cards
  }
  class ProjectDetail {
    +render metadata
    +render ProjectResourcesSection
  }
  class ProjectResourcesSection {
    +useQuery(projectResourcesOptions)
    +useCreateProjectResource()
    +useUpdateProjectResource()
  }
  class CreateProjectModal {
    +buildLocalDirectoryResourceRef()
    +useCreateProject()
  }

  ProjectsPage --> ProjectDetail : navigates_to
  ProjectDetail --> ProjectResourcesSection : embeds
  CreateProjectModal --> ProjectsPage : creates_projects
```
Sources: [packages/views/modals/create-project.tsx:24-111](), [packages/views/projects/components/project-resources-section.tsx:113-152]()

---

## 5. CLI and Resource Commands

The Multica CLI (`multica` binary) provides a full command suite to manage projects and their resources programmatically [server/cmd/multica/cmd_project.go:16-64]():

- `multica project list` / `create` / `update` / `delete`: Core CRUD operations on projects [server/cmd/multica/cmd_project.go:21-52]().
- `multica project resource add` / `remove` / `update`: Manage linked GitHub repositories and local directories [server/cmd/multica/cmd_project.go:66-92]().

```mermaid
graph TD
  CLI[MulticaCLIBinary] -->|project list/create/update| Handler[HandlerProjectsAPI]
  CLI -->|project resource add/remove| ResourceHandler[HandlerProjectResourceAPI]
  Handler --> DB[(PostgreSQL)]
  ResourceHandler --> DB
```
Sources: [server/cmd/multica/cmd_project.go:16-92]()

---

# Localization

Project UI strings and tooltips for internationalization live under `packages/views/locales/` with per-language JSON files (e.g., `en/projects.json`, `zh-Hans/projects.json`), enabling translation of project statuses, priorities, picker prompts, and resource attachment dialogues [packages/views/locales/en/projects.json:1-45](), [packages/views/locales/zh-Hans/projects.json:1-43]().

Sources: [packages/views/locales/en/projects.json:1-50](), [packages/views/locales/zh-Hans/projects.json:1-50]()

---

# Appendix: Resource Ref Construction for Local Directory

The utility function that builds the JSON payload describing a local directory resource for server consumption ensures correct encoding of execution modes and daemon references [packages/views/modals/create-project.tsx:94-111]():

```typescript
export function buildLocalDirectoryResourceRef({
  localPath,
  daemonId,
  label,
  mode,
}: {
  localPath: string;
  daemonId: string;
  label: string | null;
  mode: LocalDirectoryExecutionMode;
}): Record<string, unknown> {
  return {
    local_path: localPath,
    daemon_id: daemonId,
    ...(label ? { label } : {}),
    execution_mode: mode,
  };
}
```

Sources: [packages/views/modals/create-project.tsx:94-111]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/platform/navigation.tsx](apps/web/platform/navigation.tsx)
- [packages/core/agents/stores/view-store.test.ts](packages/core/agents/stores/view-store.test.ts)
- [packages/core/agents/stores/view-store.ts](packages/core/agents/stores/view-store.ts)
- [packages/core/squads/index.ts](packages/core/squads/index.ts)
- [packages/core/squads/stores/index.ts](packages/core/squads/stores/index.ts)
- [packages/core/squads/stores/view-store.test.ts](packages/core/squads/stores/view-store.test.ts)
- [packages/core/squads/stores/view-store.ts](packages/core/squads/stores/view-store.ts)
- [packages/views/agents/components/agents-page.test.tsx](packages/views/agents/components/agents-page.test.tsx)
- [packages/views/agents/components/agents-page.tsx](packages/views/agents/components/agents-page.tsx)
- [packages/views/autopilots/components/autopilots-page.tsx](packages/views/autopilots/components/autopilots-page.tsx)
- [packages/views/layout/global-shortcuts.history.test.tsx](packages/views/layout/global-shortcuts.history.test.tsx)
- [packages/views/navigation/app-link.test.tsx](packages/views/navigation/app-link.test.tsx)
- [packages/views/navigation/app-link.tsx](packages/views/navigation/app-link.tsx)
- [packages/views/navigation/context.tsx](packages/views/navigation/context.tsx)
- [packages/views/navigation/index.ts](packages/views/navigation/index.ts)
- [packages/views/navigation/types.ts](packages/views/navigation/types.ts)
- [packages/views/skills/components/skills-page.tsx](packages/views/skills/components/skills-page.tsx)
- [packages/views/squads/components/squads-page.tsx](packages/views/squads/components/squads-page.tsx)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)

</details>



The Agent System is a core component of Multica, enabling AI agents to function as first-class team members within a workspace. Agents are configured with specific instructions and skills, assigned to issues, and execute tasks via a local or remote daemon.

The system bridges the **Natural Language Space** (instructions, issue descriptions, comments) and the **Code Entity Space** (git repositories, file systems, execution environments) by providing agents with the tools and context necessary to perform technical work.

## System Overview

The lifecycle of an agent task involves the web frontend for configuration, the Go backend for orchestration and queue management via `service.TaskService` [server/internal/service/task.go:40-99](), and the `multica` daemon for secure execution, runtime registration, and task claim [server/internal/daemon/daemon.go:1-38]().

### High-Level Task Flow

1. **Trigger**: An event occurs such as issue assignment, a new comment, or an explicit agent/squad @mention.
2. **Enqueue**: The `service.TaskService` creates or enqueues a task to represent the assigned work [server/internal/service/task.go:40-99]().
3. **Poll and Claim**: The registered daemon runtime continuously polls for tasks using `handler.Handler.ClaimAgentTask` that match its capabilities and workspace [server/internal/handler/daemon.go:1-114]().
4. **Prepare Execution Environment**: The daemon prepares an isolated worktree directory, resolves the root, injects runtime configuration files and skill bundles for the agent [server/internal/daemon/execenv/execenv.go:1-127]() and [server/internal/daemon/execenv/runtime_config.go:1-167]().
5. **Execute**: The daemon invokes the agent process using the prepared environment and manages lifecycle and output streaming [server/internal/daemon/daemon.go:1-38]().
6. **Report and Update**: Task progress and results are streamed back to the server and published via the realtime hub for frontend display [server/internal/service/task.go:40-99]().

### Core Entities

| Entity       | Code Identifier           | Description                                                                                               |
|--------------|--------------------------|-----------------------------------------------------------------------------------------------------------|
| **Agent**    | `db.Agent`               | Represents configured AI agents with instructions, model settings, runtime assignments, and skills [server/pkg/db/generated/agent.sql.go:116-162]()            |
| **Runtime**  | `db.AgentRuntime`        | Represents daemon runtimes registered as execution hosts for agents within a workspace [server/internal/handler/daemon.go:1-166]()                             |
| **Task**     | `db.AgentTaskQueue`      | Database queue rows representing tasks assigned to agents, tracking status from queued to completion [server/pkg/db/generated/agent.sql.go:14-114]()              |
| **Skill**    | `db.AgentSkill`          | Reusable instruction sets bound to agents as skills or capabilities [server/pkg/db/queries/agent.sql:1-5]()                                                  |

Sources: [server/internal/service/task.go:40-99](), [server/internal/handler/daemon.go:1-166](), [server/pkg/db/generated/agent.sql.go:14-162](), [server/internal/daemon/daemon.go:1-38]()

---

## Agent Configuration and Management

Agents are created and managed via the web dashboard Agents Page. Configuration includes setting persona instructions, defining tools and modeling parameters, selecting runtime bindings, and specifying triggers and permissions.

- Instructions define the agent's persona and behavior for the workspace [server/internal/handler/agent.go:1-136]().
- Agents are linked to runtime hosts by runtime IDs and managed for availability [server/internal/handler/agent.go:1-136]().
- Triggers such as mention or squad events cause task enqueues [server/internal/service/task.go:40-99]().
- Visibility and permission modes control who can invoke each agent.

For full details on UI and management, see [Agent Configuration and Management UI](#5.1).

Sources: [server/internal/handler/agent.go:1-136](), [server/internal/service/task.go:40-99]()

---

## Task Lifecycle and Agent Triggers

Task lifecycle is managed through `service.TaskService`, handling state transitions of tasks from `queued` to `dispatched`, `running`, and finally `completed` or `failed`. Tasks may be canceled or retried based on trigger conditions and failure diagnostics.

- Tasks are enqueued by triggers (comments, mentions, autopilot schedules) and managed in the DB [server/internal/service/task.go:40-99]().
- Transition and retry logic support coalescing multiple similar triggers and failure reason classification [server/pkg/db/generated/agent.sql.go:14-114]().
- Task messages and transcripts are stored and available for streaming UI updates.
- Delegated failure recovery is supported with acknowledgment semantics [server/pkg/db/generated/agent.sql.go:14-114]().

For comprehensive task management details, see [Task Lifecycle and Agent Triggers](#5.3).

Sources: [server/internal/service/task.go:40-99](), [server/pkg/db/generated/agent.sql.go:14-114]()

---

## Daemon and Task Execution

The `daemon.Daemon` is the local or cloud-resident agent host process responsible for task execution.

- It periodically polls the backend for queued tasks matching its registered runtime profile, using the claim API [server/internal/daemon/daemon.go:1-38]() and [server/internal/handler/daemon.go:1-166]().
- Once claimed, the daemon prepares the agent's execution environment including repository worktree checkout, local filesystem layout, and injected runtime config files [server/internal/daemon/execenv/execenv.go:1-127]() and [server/internal/daemon/execenv/runtime_config.go:1-167]().
- The runtime config injection populates files such as `CLAUDE.md` or `AGENTS.md` with meta skills and contextual instructions, enabling native skill discovery by the runtime provider [server/internal/daemon/execenv/runtime_config.go:1-167]().
- Daemon handles heartbeat, idle task cleanup, and poisoned task recovery to ensure robust execution [server/internal/daemon/daemon.go:1-38]().

For full daemon and execution environment implementation, see:

- [Daemon and Task Execution](#5.2)
- [Execution Environment (execenv)](#5.2.1)

Sources: [server/internal/daemon/daemon.go:1-38](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/execenv/runtime_config.go:1-167]()

---

## Skills System

Skills are modular, reusable instruction sets and files that agents load at runtime to extend their capabilities.

- Skills are managed at workspace level and attached to agents [server/pkg/db/queries/agent.sql:1-25]().
- They support built-in platform skill bundles and user-imported local skill sets.
- Skills are injected by the daemon execution environment for native runtime discovery [server/internal/daemon/execenv/runtime_config.go:1-167]().

For the full skills workflow and UI, see [Skills System](#5.4).

Sources: [server/pkg/db/queries/agent.sql:1-25](), [server/internal/daemon/execenv/runtime_config.go:1-167]()

---

## Chat Sessions with Agents

Multica supports interactive chat sessions with agents, enabling real-time conversational workflows.

- Chat sessions are created and managed by the backend chat handler, linking chat inputs to agent task execution [server/internal/handler/chat.go:1-50]().
- Frontend components provide session lifecycle, message list, and message autoscroll functionality.
- Chat task enqueue and execution are integrated into the main task lifecycle [server/internal/service/task.go:40-99]().

Details can be found in [Chat Sessions with Agents](#5.5).

Sources: [server/internal/handler/chat.go:1-50](), [server/internal/service/task.go:40-99]()

---

## Autopilots

Autopilots are scheduled or webhook-triggered automated agent runs that perform recurring or event-based workflows.

- Managed via `service.TaskService` enqueueing with autopilot context [server/internal/service/task.go:40-99]().
- Designed for automation use cases like issue triage or periodic reporting.
- Supports run history, CLI commands, and webhook rate limits.

See [Autopilots](#5.6) for details.

Sources: [server/internal/service/task.go:40-99]()

---

## Squads

Squads are collaborative team entities grouping agents and humans to coordinate on issues.

- Incorporate a Leader Agent role that manages squad briefings and member status.
- Squad comments trigger routing to member agents.
- Detailed user interfaces exist for squad management and evaluation outcomes.

For a full description, see [Squads](#5.7).

Sources: [server/internal/service/task.go:40-99]()

---

## Bridging Natural Language Space and Code Entity Space

The Agent System maps high-level natural language workflows and triggers to concrete code entities and process execution. The following diagrams illustrate these mappings between system names and precise code symbols.

### Diagram 1: Agent Task Flow and Backend Orchestration

```mermaid
graph LR
  NL["Natural Language Space"]
  NL -->|Trigger| TS["service.TaskService.EnqueueTaskForIssue"]
  TS -->|Insert task row| DB["db.AgentTaskQueue"]
  DB -->|Claim task| H["handler.Handler.ClaimAgentTask"]
  H -->|Task payload| D["daemon.Daemon"]
  D -->|Prepare environment| EE["execenv.Prepare"]

  subgraph BackendSpace ["Backend / Database Space"]
    TS
    DB
    H
  end
  subgraph DaemonSpace ["Daemon / Execution Space"]
    D
    EE
  end
```

This diagram shows the flow from user or system-triggered events in natural language space to agent task creation in the backend and subsequent claim and execution by the daemon in the agent runtime environment.

Sources: [server/internal/service/task.go:40-99](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/daemon.go:1-38]()

---

### Diagram 2: Agent, Runtime, and Skill Configuration Architecture

```mermaid
graph TD
  Agent["db.Agent"]
  Runtime["db.AgentRuntime"]
  Skill["db.AgentSkill"]

  Agent -->|assigned to| Runtime
  Agent -->|binds| Skill
  Daemon["daemon.Daemon"] -->|injects skills via| ExecEnv["execenv.InjectRuntimeConfig"]
  ExecEnv -->|writes config files to| AgentProcess["Agent CLI Process"]

  subgraph DatabaseEntities ["Database Entities"]
    Agent
    Runtime
    Skill
  end
  subgraph DaemonEngine ["Daemon and Execution Engine"]
    Daemon
    ExecEnv
    AgentProcess
  end
```

This diagram illustrates how agents in the database associate with runtime hosts and skills, and how the daemon injects this configuration into the execution environment for agent processes to run with.

Sources: [server/pkg/db/generated/agent.sql.go:116-162](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/daemon.go:1-38]()

---

## Summary

The Agent System integrates agent configuration, backend task orchestration, and runtime execution through a secure local or cloud daemon. It transforms natural language operational triggers into executable agent tasks with rich environments and skill injections, enabling AI-powered collaboration on software projects.

For implementation details, see the child pages:

- [Agent Configuration and Management UI](#5.1)
- [Daemon and Task Execution](#5.2)
- [Task Lifecycle and Agent Triggers](#5.3)
- [Skills System](#5.4)
- [Chat Sessions with Agents](#5.5)
- [Autopilots](#5.6)
- [Squads](#5.7)

Sources: [server/internal/service/task.go:40-99](), [server/internal/handler/daemon.go:1-166](), [server/internal/daemon/daemon.go:1-38]()

---

# Page: Agent Configuration and Management UI

# Agent Configuration and Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/providers.fr.mdx](apps/docs/content/docs/providers.fr.mdx)
- [packages/core/agents/mcp-support.test.ts](packages/core/agents/mcp-support.test.ts)
- [packages/core/agents/mcp-support.ts](packages/core/agents/mcp-support.ts)
- [packages/core/agents/stores/index.ts](packages/core/agents/stores/index.ts)
- [packages/core/agents/stores/transcript-view-store.test.ts](packages/core/agents/stores/transcript-view-store.test.ts)
- [packages/core/agents/stores/transcript-view-store.ts](packages/core/agents/stores/transcript-view-store.ts)
- [packages/core/feature-flags/index.ts](packages/core/feature-flags/index.ts)
- [packages/core/feature-flags/keys.ts](packages/core/feature-flags/keys.ts)
- [packages/views/agents/components/agent-detail-inspector.tsx](packages/views/agents/components/agent-detail-inspector.tsx)
- [packages/views/agents/components/agent-detail-page.test.tsx](packages/views/agents/components/agent-detail-page.test.tsx)
- [packages/views/agents/components/agent-detail-page.tsx](packages/views/agents/components/agent-detail-page.tsx)
- [packages/views/agents/components/agent-overview-pane.test.tsx](packages/views/agents/components/agent-overview-pane.test.tsx)
- [packages/views/agents/components/agent-overview-pane.tsx](packages/views/agents/components/agent-overview-pane.tsx)
- [packages/views/agents/components/create-agent-dialog.test.tsx](packages/views/agents/components/create-agent-dialog.test.tsx)
- [packages/views/agents/components/create-agent-dialog.tsx](packages/views/agents/components/create-agent-dialog.tsx)
- [packages/views/agents/components/tabs/skills-tab.test.tsx](packages/views/agents/components/tabs/skills-tab.test.tsx)
- [packages/views/agents/components/tabs/skills-tab.tsx](packages/views/agents/components/tabs/skills-tab.tsx)
- [packages/views/agents/create/create-agent-ui.test.ts](packages/views/agents/create/create-agent-ui.test.ts)
- [packages/views/agents/create/use-create-agent-submit.test.tsx](packages/views/agents/create/use-create-agent-submit.test.tsx)
- [packages/views/agents/create/use-create-agent-submit.ts](packages/views/agents/create/use-create-agent-submit.ts)
- [packages/views/common/avatar-crop-dialog.tsx](packages/views/common/avatar-crop-dialog.tsx)
- [packages/views/common/avatar-crop.test.ts](packages/views/common/avatar-crop.test.ts)
- [packages/views/common/avatar-crop.ts](packages/views/common/avatar-crop.ts)
- [packages/views/common/task-transcript/agent-transcript-dialog.test.tsx](packages/views/common/task-transcript/agent-transcript-dialog.test.tsx)
- [packages/views/common/task-transcript/agent-transcript-dialog.tsx](packages/views/common/task-transcript/agent-transcript-dialog.tsx)
- [packages/views/common/task-transcript/trace-event-presenter.test.ts](packages/views/common/task-transcript/trace-event-presenter.test.ts)
- [packages/views/common/task-transcript/trace-event-presenter.ts](packages/views/common/task-transcript/trace-event-presenter.ts)
- [packages/views/labels/index.ts](packages/views/labels/index.ts)
- [packages/views/labels/resource-label-picker.tsx](packages/views/labels/resource-label-picker.tsx)
- [packages/views/locales/en/agents.json](packages/views/locales/en/agents.json)
- [packages/views/locales/fr/agents.json](packages/views/locales/fr/agents.json)
- [packages/views/locales/ja/agents.json](packages/views/locales/ja/agents.json)
- [packages/views/locales/ko/agents.json](packages/views/locales/ko/agents.json)
- [packages/views/locales/zh-Hans/agents.json](packages/views/locales/zh-Hans/agents.json)
- [packages/views/modals/create-squad.test.tsx](packages/views/modals/create-squad.test.tsx)
- [packages/views/modals/create-squad.tsx](packages/views/modals/create-squad.tsx)
- [packages/views/settings/components/labels-tab.tsx](packages/views/settings/components/labels-tab.tsx)
- [server/internal/daemon/execenv/pi_mcp_real_integration_test.go](server/internal/daemon/execenv/pi_mcp_real_integration_test.go)
- [server/internal/daemon/execenv/pi_mcp_test.go](server/internal/daemon/execenv/pi_mcp_test.go)
- [server/internal/daemon/runtime_mcp.go](server/internal/daemon/runtime_mcp.go)
- [server/internal/daemon/runtime_mcp_test.go](server/internal/daemon/runtime_mcp_test.go)
- [server/internal/featureflags/keys.go](server/internal/featureflags/keys.go)
- [server/internal/handler/featureflag_test.go](server/internal/handler/featureflag_test.go)
- [server/internal/handler/label.go](server/internal/handler/label.go)
- [server/internal/handler/label_test.go](server/internal/handler/label_test.go)

</details>



The Agent Configuration and Management UI provides a comprehensive interface for workspace members to create, configure, and monitor AI agents. Agents act as first-class team members capable of claiming issues, leaving comments, and executing complex workflows via local or cloud runtimes. This UI is implemented in React within a pnpm monorepo structure, tightly integrated with backend REST and WebSocket APIs [packages/views/agents/components/agents-page.tsx:1-192]().

---

## Agents Page Overview

The primary entrypoint for agent management is the `AgentsPage` component, which presents a virtualized list of all agents visible in the current workspace. It supports rich filtering, sorting, and scoping to efficiently manage large agent teams [packages/views/agents/components/agents-page.tsx:1-192]().

### Key Features
- **Scope Filtering:** Three primary scopes—`"Mine"`, `"All"`, and `"Archived"`—filter agents by ownership and lifecycle state [packages/views/agents/locales/en/agents.json:13-17]().
- **Availability Filtering:** Agents can be filtered by their real-time presence: `"Online"`, `"Unstable"`, `"Offline"`, and `"Archived"` [packages/views/locales/en/agents.json:24-30]().
- **Runtime Filtering:** Agents can be filtered by their bound `AgentRuntime`, organized into local, remote, and cloud device categories [packages/views/agents/locales/en/agents.json:59-64]().

### Layout and Rendering
The agent list utilizes fixed-row-height components to render dual-line rows featuring avatars, names, descriptions, workloads, and activity metrics [packages/views/agents/locales/en/agents.json:68-80]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_PAGE["Agents List UI"]
        NL_CREATE["Create Agent Dialog"]
        NL_INSPECTOR["Agent Detail Inspector"]
        NL_RUNTIME["Runtime Binding Picker"]
    end

    subgraph "Code Entity Space [packages/views/agents/components/]"
        CODE_PAGE["AgentsPage() [agents-page.tsx]"]
        CODE_CREATE["CreateAgentDialog() [create-agent-dialog.tsx]"]
        CODE_INSPECTOR["AgentDetailInspector() [agent-detail-inspector.tsx]"]
        CODE_RUNTIME["RuntimePicker() [inspector/runtime-picker.tsx]"]
    end

    NL_PAGE --> CODE_PAGE
    NL_CREATE --> CODE_CREATE
    NL_INSPECTOR --> CODE_INSPECTOR
    NL_RUNTIME --> CODE_RUNTIME
```

Sources: [packages/views/agents/components/agents-page.tsx:1-192](), [packages/views/agents/components/create-agent-dialog.tsx:48-82](), [packages/views/agents/components/agent-detail-inspector.tsx:1-100]()

---

## Agent Entity Models and Access Control

Agent entities are strictly typed in core TypeScript packages, supporting advanced access control and resource sharing models [packages/core/types/agent.ts:1-100]().

### Permissions and Visibility
- **Permission Mode:** The `AgentPermissionMode` type determines whether an agent is `"private"` or `"public_to"` specific invocation targets.
- **Invocation Targets:** Agents maintain an array of `AgentInvocationTarget` entries (`"workspace"`, `"member"`, or `"team"`), allowing fine-grained execution permissions [packages/core/types/agent.ts:1-100]().

### Concurrency Controls
Agents support configuration of concurrent task execution capacity, bounded by `AGENT_MAX_CONCURRENT_TASKS_MIN` (minimum 1) and `AGENT_MAX_CONCURRENT_TASKS_MAX` (maximum 50) [packages/core/agents/index.ts:1-23]().

Sources: [packages/core/types/agent.ts:1-100](), [packages/core/agents/index.ts:1-23]()

---

## Creation, Duplication, and Templates

New agents are provisioned using the `CreateAgentDialog` component, which supports fresh creation and template cloning [packages/views/agents/components/create-agent-dialog.tsx:48-163]().

### Features and Workflow
- **Duplicate Mode:** When a `template` agent is provided, fields including name (appended with localized copy suffixes), description, runtime ID, and visibility are pre-populated [packages/views/agents/components/create-agent-dialog.tsx:62-98]().
- **Avatar Management:** Avatars can be uploaded or chosen via emoji selectors using `AvatarUploadControl`.
- **Skill and Squad Binding:** Selected skills and squad memberships are synchronized following successful agent creation.

```mermaid
sequenceDiagram
    participant User as "Workspace User"
    participant Dialog as "CreateAgentDialog [create-agent-dialog.tsx]"
    participant Inspector as "AgentDetailInspector [agent-detail-inspector.tsx]"
    participant API as "Backend API [/api/agents]"

    User->>Dialog: Fill Name, Description, and Select Runtime
    Dialog->>API: POST /api/agents (CreateAgentRequest)
    API-->>Dialog: Created Agent Object
    Note over Dialog: Sync selected Skills post creation (setAgentSkills)
    User->>Inspector: Update Profile / Instructions / Model
    Inspector->>Inspector: useAutoSave debounced flush
    Inspector->>API: PATCH /api/agents/{id}
    API-->>Inspector: Persisted State Update
```

Sources: [packages/views/agents/components/create-agent-dialog.tsx:48-163](), [packages/views/agents/components/agent-detail-inspector.tsx:88-145]()

---

## Agent Detail Inspector and Configuration Tabs

The detailed agent workbench is organized around user intent inside `AgentDetailPage` and `AgentOverviewPane`, breaking configuration into high-level tabs [packages/views/agents/components/agent-detail-page.tsx:75-166](), [packages/views/agents/components/agent-overview-pane.tsx:139-197]().

### Primary Sections and Tabs
1. **Overview & Presence:** Displays real-time status and operational warnings for queued runs [packages/views/locales/en/agents.json:196-200]().
2. **Work Tab:** Manages assigned issues and task cancellations [packages/views/agents/components/agent-overview-pane.tsx:46-58]().
3. **Capabilities:**
   - **Instructions Tab:** Edits system prompts and instruction files [packages/views/agents/components/agent-overview-pane.tsx:46-58]().
   - **Skills Tab:** Manages workspace skills and runtime local skills via `SkillsTab` [packages/views/agents/components/tabs/skills-tab.tsx:52-125]().
   - **MCP Support:** Configures Model Context Protocol servers where supported by the underlying runtime (`providerSupportsMcpConfig`) [packages/core/agents/mcp-support.ts:34-37]().
4. **Settings:**
   - **Profile Management:** Auto-saves modifications using `useAutoSave` [packages/views/agents/components/agent-detail-inspector.tsx:136-145]().
   - **Execution Configuration:** Configures model, thinking levels, service tiers, and runtime bindings [packages/views/agents/components/agent-detail-inspector.tsx:170-197]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Detail["Agent Detail Page"]
        NL_Overview["Overview & Presence"]
        NL_Skills["Skills Management"]
        NL_Inspector["General Inspector"]
    end

    subgraph "Code Entity Space [packages/views/agents/components/]"
        CODE_Detail["AgentDetailPage() [agent-detail-page.tsx]"]
        CODE_Overview["AgentOverviewPane() [agent-overview-pane.tsx]"]
        CODE_Skills["SkillsTab() [tabs/skills-tab.tsx]"]
        CODE_Inspector["AgentDetailInspector() [agent-detail-inspector.tsx]"]
    end

    NL_Detail --> CODE_Detail
    NL_Overview --> CODE_Overview
    NL_Skills --> CODE_Skills
    NL_Inspector --> CODE_Inspector
```

Sources: [packages/views/agents/components/agent-detail-page.tsx:75-166](), [packages/views/agents/components/agent-overview-pane.tsx:139-197](), [packages/views/agents/components/tabs/skills-tab.tsx:52-125](), [packages/core/agents/mcp-support.ts:34-37]()

---

## Task Monitoring and Activity Logs

Agent activity and historical execution transcripts provide deep operational visibility.

### Activity and Transcripts
- **Activity Tab:** Summarizes metrics and run counts [packages/views/agents/components/tabs/activity-tab.tsx:1-50]().
- **Agent Transcript Dialog:** The `AgentTranscriptDialog` renders step-by-step traces (thinking, tool usage, outputs) using `react-virtuoso` and `RichContent` [packages/views/common/task-transcript/agent-transcript-dialog.tsx:116-140]().

Sources: [packages/views/common/task-transcript/agent-transcript-dialog.tsx:116-140]()

---

# Page: Daemon and Task Execution

# Daemon and Task Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/cmd/multica/cmd_config_test.go](server/cmd/multica/cmd_config_test.go)
- [server/cmd/multica/cmd_daemon.go](server/cmd/multica/cmd_daemon.go)
- [server/cmd/multica/cmd_daemon_diskusage_status_test.go](server/cmd/multica/cmd_daemon_diskusage_status_test.go)
- [server/cmd/multica/cmd_daemon_precedence_test.go](server/cmd/multica/cmd_daemon_precedence_test.go)
- [server/cmd/multica/cmd_daemon_test.go](server/cmd/multica/cmd_daemon_test.go)
- [server/cmd/multica/cmd_repo.go](server/cmd/multica/cmd_repo.go)
- [server/cmd/multica/cmd_repo_test.go](server/cmd/multica/cmd_repo_test.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/coauthor_enabled_test.go](server/internal/daemon/coauthor_enabled_test.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/diskusage.go](server/internal/daemon/diskusage.go)
- [server/internal/daemon/diskusage_test.go](server/internal/daemon/diskusage_test.go)
- [server/internal/daemon/execenv/codex_user_skills.go](server/internal/daemon/execenv/codex_user_skills.go)
- [server/internal/daemon/execenv/codex_user_skills_test.go](server/internal/daemon/execenv/codex_user_skills_test.go)
- [server/internal/daemon/execenv/codex_user_skills_windows_test.go](server/internal/daemon/execenv/codex_user_skills_windows_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/root_identity.go](server/internal/daemon/execenv/root_identity.go)
- [server/internal/daemon/execenv/root_identity_rename_other.go](server/internal/daemon/execenv/root_identity_rename_other.go)
- [server/internal/daemon/execenv/root_identity_rename_windows.go](server/internal/daemon/execenv/root_identity_rename_windows.go)
- [server/internal/daemon/execenv/root_identity_rename_windows_test.go](server/internal/daemon/execenv/root_identity_rename_windows_test.go)
- [server/internal/daemon/execenv/root_identity_test.go](server/internal/daemon/execenv/root_identity_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/gc.go](server/internal/daemon/gc.go)
- [server/internal/daemon/gc_artifact_tracking_test.go](server/internal/daemon/gc_artifact_tracking_test.go)
- [server/internal/daemon/gc_junction_windows_test.go](server/internal/daemon/gc_junction_windows_test.go)
- [server/internal/daemon/gc_managed_artifact_test.go](server/internal/daemon/gc_managed_artifact_test.go)
- [server/internal/daemon/gc_test.go](server/internal/daemon/gc_test.go)
- [server/internal/daemon/health.go](server/internal/daemon/health.go)
- [server/internal/daemon/health_test.go](server/internal/daemon/health_test.go)
- [server/internal/daemon/profile_path_executable_test.go](server/internal/daemon/profile_path_executable_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/repocache/cache.go](server/internal/daemon/repocache/cache.go)
- [server/internal/daemon/repocache/cache_test.go](server/internal/daemon/repocache/cache_test.go)
- [server/internal/daemon/runtime_isolation_test.go](server/internal/daemon/runtime_isolation_test.go)
- [server/internal/daemon/runtime_profile_drift_test.go](server/internal/daemon/runtime_profile_drift_test.go)
- [server/internal/daemon/runtime_profile_test.go](server/internal/daemon/runtime_profile_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/daemon/wakeup.go](server/internal/daemon/wakeup.go)
- [server/internal/daemon/wakeup_test.go](server/internal/daemon/wakeup_test.go)
- [server/internal/daemonws/hub.go](server/internal/daemonws/hub.go)
- [server/internal/daemonws/hub_test.go](server/internal/daemonws/hub_test.go)
- [server/internal/daemonws/rpc_completion.go](server/internal/daemonws/rpc_completion.go)
- [server/internal/daemonws/rpc_dispatch_test.go](server/internal/daemonws/rpc_dispatch_test.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_batch_claim_deadline_test.go](server/internal/handler/daemon_batch_claim_deadline_test.go)
- [server/internal/handler/daemon_batch_claim_notifications_test.go](server/internal/handler/daemon_batch_claim_notifications_test.go)
- [server/internal/handler/daemon_batch_claim_recovery_test.go](server/internal/handler/daemon_batch_claim_recovery_test.go)
- [server/internal/handler/daemon_batch_claim_test.go](server/internal/handler/daemon_batch_claim_test.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/handler/task_terminal_wakeup_test.go](server/internal/handler/task_terminal_wakeup_test.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/internal/service/task_notify_test.go](server/internal/service/task_notify_test.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)

</details>



## Purpose and Scope

This page documents the Multica local agent runtime daemon and its execution architecture. It covers the main daemon lifecycle loop (`Daemon.Run()`), runtime registration, pull-based task claiming with atomic database locks and prepare leases, repository caching and worktree management, garbage collection, poisoned task handling, terminal report outboxing, and auto-update mechanisms.

For in-depth technical detail on environment isolation, root identity, sandbox configurations, and prompt injection, see the child page [Execution Environment (execenv)](#5.2.1).

---

## 1. Daemon Main Loop, Runtimes, and Heartbeats

The Multica daemon runs locally as a companion process managing registered agent runtimes per workspace. The primary execution begins with `Daemon.Run()` where the daemon initializes internal state, synchronizes workspaces and runtime registrations with the server, and starts background workers for polling tasks and sending periodic heartbeats to keep runtimes marked active [server/internal/daemon/daemon.go:203-274]().

Internal state is tracked with constructs like `workspaceState` and `Runtime` mappings holding runtime configurations and task queues [server/internal/daemon/daemon.go:153-178](). These background routines also monitor runtime profile drift, refresh configuration, and maintain persistent connection heartbeats to prevent runtime timeouts [server/internal/daemon/daemon.go:630-669]().

### Runtime Registration

During startup and periodic refreshes, the daemon reports its active runtimes through the `/api/daemon/register` HTTP endpoint by sending a `DaemonRegisterRequest` payload containing stable device IDs, daemon history IDs, and the runtime profiles it hosts (including `Name`, `Type`, `Version`, and `ProfileID`) [server/internal/daemon/client.go:239-246](). The backend handler `handler.DaemonRegister` processes this by upserting `agent_runtime` entries in the database and returning associated repository configurations for each workspace [server/internal/handler/daemon.go:168-250]().

### Diagram: Daemon Runtime Registration and Heartbeat Flow

```mermaid
graph TD
  subgraph LocalDaemon ["Local Daemon Process"]
    DR["Daemon.Run() (daemon.go)"]
    DC["Client.RegisterRuntimes() (client.go)"]
  end
  subgraph BackendServer ["Server Backend"]
    REG["POST /api/daemon/register"]
    HD["handler.DaemonRegister() (handler/daemon.go)"]
    DB["db.AgentRuntime Table (agent.sql.go)"]
  end
  
  DR --> DC
  DC --> REG
  REG --> HD
  HD --> DB
```

**Sources:** [server/internal/daemon/daemon.go:153-274](), [server/internal/handler/daemon.go:168-250](), [server/internal/daemon/client.go:239-246](), [server/pkg/db/generated/agent.sql.go]()

---

## 2. Pull-Based Task Claiming, Prepare Leases, and Poisoned Tasks

The daemon continuously pulls work by calling `Client.ClaimTask()` against the API endpoint `/api/daemon/runtimes/{runtime_id}/tasks/claim`. This call atomically claims the highest-priority queued task for the runtime with a database-level lock using `FOR UPDATE SKIP LOCKED`, preventing multiple daemons from working on the same task [server/internal/handler/daemon.go:343-418]().

### Atomic Claiming with Prepare Leases

Once claimed, the task status moves to `dispatched`. A "prepare lease" mechanism (`prepare_lease_expires_at`) then applies, protecting the task for a limited time interval while the daemon sets up the execution environment (repository checkout, skill bundles, sandbox config). The lease is refreshed periodically (`taskPrepareLeaseRefresh`) and can timeout (`taskPrepareLeaseTimeout`) if preparation takes too long (default is 5 minutes) [server/internal/daemon/daemon.go:145-150]().

This lease prevents multiple daemons from duplicating labor or prematurely abandoning preparation. If the daemon fails or crashes before marking the task as `running`, the lease expiry allows the server to make the task reclaimable again safely [server/internal/daemon/daemon.go:73-80]().

### Poisoned Tasks and Failure Handling

Tasks that repeatedly fail preparation or execution with non-recoverable errors (e.g., missing skill bundles identified by sentinel errors like `errSkillBundleUnavailable`) are classified as "poisoned." The server applies bounded automatic retry policies, performing delegated failure recovery for special failure kinds and acknowledging exhaustion of retry attempts using DB stored procedures like `AcknowledgeExhaustedDelegatedFailureRecovery` [server/pkg/db/generated/agent.sql.go:14-48]().

This mechanism prevents infinite retry loops and surfaces terminal failures to users gracefully.

**Sources:** [server/internal/handler/daemon.go:343-418](), [server/internal/daemon/daemon.go:73-150](), [server/pkg/db/generated/agent.sql.go:14-48]()

---

## 3. Repository Cache, Worktrees, and Garbage Collection

The daemon locally manages Git repositories through the `repocache` subsystem. It maintains bare clones and provisions isolated Git worktrees for tasks to operate on without interfering with each other or the user's working directory [server/internal/daemon/repocache/cache.go]().

### Checkout Modes and Platform-Specific Layouts

For certain runtimes such as `codex` on Linux and Windows, the daemon applies an isolated checkout mode (`repoCheckoutModeIsolated`) to avoid workspace sandbox issues and enable full Git commit operations inside task directories [server/internal/daemon/daemon.go:133-143](). Other runtimes default to shared or direct checkout layouts depending on the provider and OS platform.

### Garbage Collection

To conserve disk space, the daemon runs periodic garbage collection sweeps to clean up stale or orphaned task worktrees, skill bundles, and runtime state directories. This prevents buildup of unused data and ensures responsive local environment operation.

**Sources:** [server/internal/daemon/daemon.go:133-143](), [server/internal/daemon/repocache/cache.go]()

---

## 4. Task Execution and Terminal Report Outbox

After claiming and preparing the task environment, the daemon executes the agent process corresponding to the claimed task with the proper runtime and sandbox setup.

### Terminal Report Outbox

The daemon reliably reports task progress and completion back to the server through HTTP APIs:

- `StartTask` marks transition to `running`.
- `ReportProgress` sends periodic status updates.
- `ReportTaskMessages` streams intermediate thoughts or tool calls.
- `CompleteTask` or `FailTask` submits final results or failure status.

An outbox mechanism batches these terminal reports to tolerate network failures and retry until acknowledged [server/internal/daemon/client.go:155-237](). 

### Auto-Update and Restart

The daemon can self-update its binary using the internal auto-update series. When a binary upgrade is required, it executes `triggerRestart()` to resolve the executable path and coordinate a graceful shutdown and re-launch [server/internal/daemon/auto_update.go](), [server/internal/daemon/daemon.go:62-143]().

### Diagram: Task Claiming and Execution Reporting Flow

```mermaid
sequenceDiagram
    participant Daemon as "Daemon (daemon.go)"
    participant Client as "Client (client.go)"
    participant Server as "Server (handler/daemon.go)"
    participant DB as "PostgreSQL (db.Queries)"

    Daemon->>Client: "ClaimTask()"
    Client->>Server: "POST /runtimes/{id}/tasks/claim"
    Server->>DB: "ClaimNextTaskForRuntime (FOR UPDATE SKIP LOCKED)"
    DB-->>Server: "AgentTaskQueue result"
    Server-->>Client: "Task JSON"
    Client-->>Daemon: "Task struct"

    Daemon->>Client: "StartTask / ReportProgress"
    Client->>Server: "POST /tasks/{id}/start or /progress"

    Daemon->>Client: "CompleteTask / FailTask"
    Client->>Server: "POST /tasks/{id}/complete or /fail"
```

**Sources:** [server/internal/daemon/client.go:155-237](), [server/internal/daemon/daemon.go:62-143](), [server/internal/daemon/auto_update.go]()

---

## 5. Execution Environment (Isolation, Root Identity, and Prompt Injection)

Preparing the execution environment for each agent task is handled by the `execenv` package. This includes resolving isolated root directories, setting up sandboxes, injecting configuration markers into files like `CLAUDE.md` or `AGENTS.md`, and assembling prompt context blocks.

For a comprehensive understanding of Execution Environment internals, root identity freezes, sandbox policies, and prompt building, see the child page:
- [Execution Environment (execenv)](#5.2.1)

**Sources:** [server/internal/daemon/execenv/execenv.go]()

---

## Related Child Page

- [Execution Environment (execenv)](#5.2.1) — covers details around Prepare/ResolveRootDir logic, root identity freeze semantics, isolation, runtime config injection including `CLAUDE.md` and `AGENTS.md` markers, meta skill and reply instructions injection, codex sandbox policies, prompt building, and related runtime config nuances.

---

# Summary Diagram: Daemon Core Components and Code Entities

```mermaid
graph LR
  subgraph DaemonCore ["Daemon Core (server/internal/daemon)"]
    DR["Daemon.Run() (daemon.go:203-274)"]
    CL["Client HTTP API (client.go:155-237)"]
    RC["repocache Cache / Worktrees (repocache/cache.go)"]
    EX["execenv Environment (execenv/execenv.go)"]
    AU["Auto-update & restart (auto_update.go)"]
  end

  subgraph ServerBackend ["Server Backend Handlers"]
    DH["handler.DaemonRegister (handler/daemon.go:168-250)"]
    CH["handler.TaskClaim (handler/daemon.go:343-418)"]
    DB["Database (db.AgentRuntime, db.AgentTaskQueue)"]
  end

  DR --> CL
  CL -->|register| DH
  DH --> DB
  CL -->|claimTask| CH
  CH --> DB
  DR --> EX
  DR --> RC
  DR --> AU
```

**Sources:** [server/internal/daemon/daemon.go:203-274](), [server/internal/daemon/client.go:155-237](), [server/internal/handler/daemon.go:168-418](), [server/internal/daemon/repocache/cache.go]()

---

# References Summary

| Concept                     | Code Location and Summary                                    |
|-----------------------------|--------------------------------------------------------------|
| Daemon Main Loop            | `Daemon.Run()` initializes daemon and starts workers [`daemon.go:203-274`]() |
| Runtime Registration        | Client calls `/register`, backend handler upserts runtimes [`handler/daemon.go:168-250`]() |
| Atomic Task Claiming & Leases | DB locking with `FOR UPDATE SKIP LOCKED` + prepare lease [`handler/daemon.go:343-418`]() [`daemon.go:73-150`]() |
| Poisoned Task Retry Policy | DB query `AcknowledgeExhaustedDelegatedFailureRecovery` [`agent.sql.go:14-48`]() |
| Repository Cache & Worktrees | `repocache` package manages git clones and worktrees [`repocache/cache.go`]() |
| Execution Environment       | Root dir resolve, sandbox config, prompt injection [`execenv/execenv.go`]() [`execenv/runtime_config.go`]() |
| Terminal Report Outbox      | Client HTTP calls `StartTask` / `ReportProgress` / `FailTask` [`client.go:155-237`]() |
| Auto-update & Restart       | Binary resolve, shutdown, restart orchestration [`auto_update.go`]() [`daemon.go:62-143`]() |

**Sources:**
- [server/internal/daemon/daemon.go:153-274]()
- [server/internal/handler/daemon.go:168-250]()
- [server/internal/daemon/client.go:155-246]()
- [server/pkg/db/generated/agent.sql.go:14-48]()
- [server/internal/daemon/repocache/cache.go]()
- [server/internal/daemon/auto_update.go]()
- [server/internal/daemon/execenv/execenv.go]()
- [server/internal/daemon/execenv/runtime_config.go]()
- [server/internal/daemon/execenv/runtime_config_sections.go]()
- [server/internal/daemon/prompt.go]()

---

# Page: Execution Environment (execenv)

# Execution Environment (execenv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/project-resources.ja.mdx](apps/docs/content/docs/project-resources.ja.mdx)
- [apps/docs/content/docs/project-resources.ko.mdx](apps/docs/content/docs/project-resources.ko.mdx)
- [apps/docs/content/docs/project-resources.mdx](apps/docs/content/docs/project-resources.mdx)
- [apps/docs/content/docs/project-resources.zh.mdx](apps/docs/content/docs/project-resources.zh.mdx)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/codex_home.go](server/internal/daemon/execenv/codex_home.go)
- [server/internal/daemon/execenv/codex_home_link.go](server/internal/daemon/execenv/codex_home_link.go)
- [server/internal/daemon/execenv/codex_home_link_test.go](server/internal/daemon/execenv/codex_home_link_test.go)
- [server/internal/daemon/execenv/codex_home_link_windows.go](server/internal/daemon/execenv/codex_home_link_windows.go)
- [server/internal/daemon/execenv/codex_home_sessions_test.go](server/internal/daemon/execenv/codex_home_sessions_test.go)
- [server/internal/daemon/execenv/codex_real_home_test.go](server/internal/daemon/execenv/codex_real_home_test.go)
- [server/internal/daemon/execenv/codex_sandbox.go](server/internal/daemon/execenv/codex_sandbox.go)
- [server/internal/daemon/execenv/codex_windows_sandbox_integration_test.go](server/internal/daemon/execenv/codex_windows_sandbox_integration_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/gitroot_lock.go](server/internal/daemon/execenv/gitroot_lock.go)
- [server/internal/daemon/execenv/gitroot_lock_test.go](server/internal/daemon/execenv/gitroot_lock_test.go)
- [server/internal/daemon/execenv/isolation.go](server/internal/daemon/execenv/isolation.go)
- [server/internal/daemon/execenv/isolation_test.go](server/internal/daemon/execenv/isolation_test.go)
- [server/internal/daemon/execenv/isolation_unix.go](server/internal/daemon/execenv/isolation_unix.go)
- [server/internal/daemon/execenv/isolation_unix_test.go](server/internal/daemon/execenv/isolation_unix_test.go)
- [server/internal/daemon/execenv/isolation_windows.go](server/internal/daemon/execenv/isolation_windows.go)
- [server/internal/daemon/execenv/isolation_windows_test.go](server/internal/daemon/execenv/isolation_windows_test.go)
- [server/internal/daemon/execenv/local_worktree.go](server/internal/daemon/execenv/local_worktree.go)
- [server/internal/daemon/execenv/local_worktree_delivery_repair_test.go](server/internal/daemon/execenv/local_worktree_delivery_repair_test.go)
- [server/internal/daemon/execenv/local_worktree_test.go](server/internal/daemon/execenv/local_worktree_test.go)
- [server/internal/daemon/execenv/openclaw_config.go](server/internal/daemon/execenv/openclaw_config.go)
- [server/internal/daemon/execenv/openclaw_config_cache.go](server/internal/daemon/execenv/openclaw_config_cache.go)
- [server/internal/daemon/execenv/openclaw_config_cache_test.go](server/internal/daemon/execenv/openclaw_config_cache_test.go)
- [server/internal/daemon/execenv/openclaw_config_test.go](server/internal/daemon/execenv/openclaw_config_test.go)
- [server/internal/daemon/execenv/openclaw_config_timeout_test.go](server/internal/daemon/execenv/openclaw_config_timeout_test.go)
- [server/internal/daemon/execenv/openclaw_mcp_real_integration_test.go](server/internal/daemon/execenv/openclaw_mcp_real_integration_test.go)
- [server/internal/daemon/execenv/openclaw_process_tree_test.go](server/internal/daemon/execenv/openclaw_process_tree_test.go)
- [server/internal/daemon/execenv/openclaw_real_integration_test.go](server/internal/daemon/execenv/openclaw_real_integration_test.go)
- [server/internal/daemon/execenv/openclaw_shim.go](server/internal/daemon/execenv/openclaw_shim.go)
- [server/internal/daemon/execenv/openclaw_shim_test.go](server/internal/daemon/execenv/openclaw_shim_test.go)
- [server/internal/daemon/execenv/openclaw_shim_windows_test.go](server/internal/daemon/execenv/openclaw_shim_windows_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/daemon/worktree_delivery_repair_supplement_test.go](server/internal/daemon/worktree_delivery_repair_supplement_test.go)
- [server/internal/daemon/worktree_delivery_repair_test.go](server/internal/daemon/worktree_delivery_repair_test.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)

</details>



## Purpose and Scope
The `execenv` package, located at `server/internal/daemon/execenv/`, manages the preparation and resolution of isolated execution environments for individual agent tasks run by the Multica daemon. Each agent task is assigned a unique root directory containing its working copy, contextual runtime configuration files, injected meta skills and reply instructions, and sandbox configurations. This infrastructure ensures task identity stability, isolates concurrent runs, and supplies provider-specific runtime integration files such as `CLAUDE.md` and `AGENTS.md` [server/internal/daemon/execenv/execenv.go:1-127](), [server/internal/daemon/execenv/context.go:1-87]().

---

## 1. Root Directory Resolution and Task Identity (`ResolveRootDir` and `PredictRootDir`)
Agent execution environments are provisioned as physical directories under a configured `WorkspacesRoot` on the host filesystem. Critical to correct operation is stable directory identity for a task root, which must not change even if task metadata like workspace slug or issue key is later renamed or adjusted.

- **`PredictRootDir`** computes the canonical directory path based on workspace and task identifiers. It concatenates slugified workspace names and issue identifiers with short IDs derived from UUIDs to produce a readable yet stable physical path [server/internal/daemon/execenv/execenv_test.go:43-65]().
- **`ResolveRootDir`** finalizes the task root directory identity, adopting any existing owned root or cleaning up partial state if interrupted. Once a root directory is frozen for a task, further metadata changes like renaming the workspace slug or issue key do not cause the root dir to move [server/internal/daemon/execenv/execenv_test.go:67-213]().

Additionally, at the root of `WorkspacesRoot`, a marker file `.multica/daemon_task_context.json` is created to bind the directory to the daemon's ownership, preventing sandbox escape scenarios [server/internal/daemon/execenv/context.go:33-87]().

```mermaid
flowchart TD
    TaskClaim["Task Claim"] --> ResolveRootDir["execenv.ResolveRootDir"]
    ResolveRootDir --> RootExists{"Root Exists?"}
    RootExists -->|Yes| VerifyOwnership["Verify Ownership via writeEnvRootOwner"]
    RootExists -->|No| EstimateRoot["Estimate Root via PredictRootDir"]
    VerifyOwnership --> CreateRoot["Create or Link Root Directory"]
    EstimateRoot --> CreateRoot
    CreateRoot --> WorkspaceMarker["EnsureWorkspacesRootMarker (.multica/daemon_task_context.json)"]

    subgraph CodeEntitySpace
        ResolveRootDirFunc["ResolveRootDir()"]
        PredictRootDirFunc["PredictRootDir()"]
        PrepareFunc["Prepare()"]
        ContextMarker["EnsureWorkspacesRootMarker()"]
    end
    
    click ResolveRootDirFunc href "server/internal/daemon/execenv/execenv.go"
    click PredictRootDirFunc href "server/internal/daemon/execenv/execenv.go"
    click PrepareFunc href "server/internal/daemon/execenv/execenv.go"
    click ContextMarker href "server/internal/daemon/execenv/context.go"
```

Sources: `server/internal/daemon/execenv/execenv.go`, `server/internal/daemon/execenv/execenv_test.go`, `server/internal/daemon/execenv/context.go`

---

## 2. Environment Isolation and Sidecar Files
The core orchestration happens in `Prepare`, which sets up the full execution environment for a task:

- **Working Directory Configuration**: Supports multiple modes:
  - **In-place local directories** (`LocalWorkDir`): The agent runs directly in a user-supplied directory without copying [server/internal/daemon/execenv/execenv.go:76-83]().
  - **Local worktrees** (`LocalWorktree`): For isolated, concurrent agent runs on the same repo, the daemon creates per-task git worktrees nested inside the environment root [server/internal/daemon/execenv/execenv.go:84-90]().
- **Sidecar Files and Context Markers**: Writes injected context markers such as `.multica/execution_context.json` with task metadata and provider-native skill directories under the working directory [server/internal/daemon/execenv/context.go:121-142]().

Sources: `server/internal/daemon/execenv/execenv.go`, `server/internal/daemon/execenv/context.go`

---

## 3. Runtime Config Injection and Meta Skill Files (`CLAUDE.md`, `AGENTS.md`)
Multica injects runtime metadata and instructions into agent directories through runtime config files native to each provider via `InjectRuntimeConfig` [server/internal/daemon/execenv/runtime_config.go:1-167]().

- **Provider-to-Filename Mapping**:
  - *Claude*: `{workDir}/CLAUDE.md`
  - *CodeBuddy*: `{workDir}/CODEBUDDY.md`
  - *Codex, Copilot, OpenCode, CodeArts*: `{workDir}/AGENTS.md`
- **Idempotent Managed Markers**: Enclosed within HTML comment markers (`<!-- BEGIN MULTICA-RUNTIME (auto-managed; do not edit) -->` and `<!-- END MULTICA-RUNTIME -->`) to preserve user-editable content [server/internal/daemon/execenv/runtime_config.go:16-52]().
- **Brief Generation**: Assembled via `buildMetaSkillContentSlim` in `runtime_config_sections.go`, classifying task kinds and writing modular sections (Background Task Safety, Available Commands, Issue Formatting, etc.) [server/internal/daemon/execenv/runtime_config_sections.go:1-104]().
- **Sanitization Utilities**: `sanitizeNameForBriefMarkdown` and `sanitizeEmailForBrief` protect against prompt injection and markdown structure corruption [server/internal/daemon/execenv/runtime_config.go:60-117]().

```mermaid
flowchart TD
    PrepareCall["execenv.Prepare()"] --> InjectConfig["InjectRuntimeConfig()"]
    InjectConfig --> ClassifyTask["classifyTask()"]
    ClassifyTask --> BuildBrief["buildMetaSkillContentSlim()"]
    BuildBrief --> WriteHeader["writeHeader()"]
    BuildBrief --> WriteSafety["writeBackgroundTaskSafetySlim()"]
    WriteSafety --> TargetFile["Write to target file CLAUDE.md or AGENTS.md"]
    
    subgraph CodeEntitySpace
        PrepareSymbol["Prepare()"]
        InjectConfigSymbol["InjectRuntimeConfig()"]
        ClassifyTaskSymbol["classifyTask()"]
        BuildBriefSymbol["buildMetaSkillContentSlim()"]
        TargetFileSymbol["runtime config target files"]
    end

    click PrepareSymbol href "server/internal/daemon/execenv/execenv.go"
    click InjectConfigSymbol href "server/internal/daemon/execenv/runtime_config.go"
    click ClassifyTaskSymbol href "server/internal/daemon/execenv/runtime_config_kind.go"
    click BuildBriefSymbol href "server/internal/daemon/execenv/runtime_config_sections.go"
```

Sources: `server/internal/daemon/execenv/runtime_config.go`, `server/internal/daemon/execenv/runtime_config_sections.go`, `server/internal/daemon/execenv/runtime_config_kind.go`

---

## 4. Prompt Building and Run-Scoped Context (`perTurnContextBlocks`)
Multica separates stable runtime briefs from frequently changing run-scoped context blocks appended per turn to maximize prompt caching efficiency [server/internal/daemon/prompt.go:50-75]().

- **`perTurnContextBlocks(task, opts)`** dynamically compiles shared local directory warnings, worktree replay conflicts, session continuity notices, initiator user identity blocks, connected apps overlays, and joined wakeup notes [server/internal/daemon/prompt.go:63-76]().
- **Prompt Option Flags**: `WithSharedLocalDirectory()`, `WithWorktreeReplayConflicts()`, and `WithWorktreeBranch()` tune per-turn prompt copy [server/internal/daemon/prompt.go:116-150]().

Sources: `server/internal/daemon/prompt.go`

---

## 5. Reply Instructions and Comment Hints
The daemon supplies agents with clear reply instructions and command-line snippets to safely produce comments and output in issues.

- **Reply Instructions**: Agents write reply content to `./reply.md` and invoke:
  ```bash
  multica issue comment add --content-file ./reply.md
  ```
  This prevents shell injection and Windows PowerShell ASCII truncation issues [server/internal/daemon/execenv/reply_instructions.go:1-85](), [server/internal/daemon/execenv/reply_instructions_test.go:20-165]().
- **Comment Delta Hints**: `BuildNewCommentsHint` and `BuildResumedCommentsHint` produce CLI snippets scanning only for comments missing since the last turn [server/internal/daemon/execenv/reply_instructions.go:57-121]().

Sources: `server/internal/daemon/execenv/reply_instructions.go`, `server/internal/daemon/execenv/reply_instructions_test.go`

---

## 6. Codex Home, Sandbox, and OpenClaw Configuration
Specialized home directories and injected JSON configurations support isolated task environments:

- **Codex Home**: Managed via `codex_home.go`, establishing a persistent `CODEX_HOME` directory symlink for credentials (`auth.json`), while overlaying per-task config files (`config.toml`, `instructions.md`) and isolating session histories [server/internal/daemon/execenv/codex_home.go:15-94]().
- **OpenClaw Config**: Synthesizes JSON configuration files pinned to workspace IDs and gateway endpoints for the OpenClaw provider [server/internal/daemon/execenv/openclaw_config.go:1-100]().

Sources: `server/internal/daemon/execenv/codex_home.go`, `server/internal/daemon/execenv/openclaw_config.go`

---

# Page: Task Lifecycle and Agent Triggers

# Task Lifecycle and Agent Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/views/common/task-transcript/redact.ts](packages/views/common/task-transcript/redact.ts)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/cursor_network_resume_test.go](server/internal/daemon/cursor_network_resume_test.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/comment_steer_test.go](server/internal/handler/comment_steer_test.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/handler/task_supplement_test.go](server/internal/handler/task_supplement_test.go)
- [server/internal/service/cursor_network_retry_test.go](server/internal/service/cursor_network_retry_test.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/internal/service/task_complete_race_test.go](server/internal/service/task_complete_race_test.go)
- [server/pkg/agent/claude_cancel_unix_test.go](server/pkg/agent/claude_cancel_unix_test.go)
- [server/pkg/agent/cursor_execute_unix_test.go](server/pkg/agent/cursor_execute_unix_test.go)
- [server/pkg/agent/stderr_tail.go](server/pkg/agent/stderr_tail.go)
- [server/pkg/agent/version.go](server/pkg/agent/version.go)
- [server/pkg/agent/version_test.go](server/pkg/agent/version_test.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/generated/supplement.sql.go](server/pkg/db/generated/supplement.sql.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)
- [server/pkg/db/queries/supplement.sql](server/pkg/db/queries/supplement.sql)
- [server/pkg/redact/redact.go](server/pkg/redact/redact.go)
- [server/pkg/redact/redact_test.go](server/pkg/redact/redact_test.go)
- [server/pkg/taskfailure/classify.go](server/pkg/taskfailure/classify.go)
- [server/pkg/taskfailure/classify_test.go](server/pkg/taskfailure/classify_test.go)
- [server/pkg/taskfailure/cursor_network_test.go](server/pkg/taskfailure/cursor_network_test.go)
- [server/pkg/taskfailure/kiro_dispatch_failure_test.go](server/pkg/taskfailure/kiro_dispatch_failure_test.go)

</details>



This page documents the comprehensive lifecycle of autonomous AI agent tasks within Multica. It covers task state transitions from queuing through execution to completion or failure, server-side orchestration via `service.TaskService` [server/internal/service/task.go:39-91](), trigger types and comment coalescing, failure classification with delegated recovery, execution environment setup [server/internal/daemon/execenv/execenv.go:1-4](), and task message streaming powering the live run UI [packages/views/issues/components/inline-comment-run.tsx:1-40]().

---

## 1. Task Lifecycle States and Transitions

Multica models agent tasks as a finite state machine persisted in the `agent_task_queue` table. Orchestration is managed primarily by `service.TaskService` [server/internal/service/task.go:39-91]().

### State Machine Overview

- **`queued`**: The initial state when a task is created and awaiting daemon claim. Tasks enter this state via triggers such as assignment (`on_assign`), comments (`on_comment`), explicit mentions (`on_mention`), interactive chat sessions, or autopilot scheduling [server/internal/service/task.go:175-180]().
- **`dispatched`**: Transitioned when a daemon claims the task using `FOR UPDATE SKIP LOCKED` database locking semantics via `db.ClaimAgentTask()` [server/pkg/db/generated/agent.sql.go:610-615](). This guarantees exclusive lease acquisition.
- **`waiting_local_directory`**: Parked state when a task requires exclusive access to a local worktree or directory locked by an active run.
- **`running`**: State entered once the daemon invokes the agent backend execution environment and marks `started_at` [server/internal/handler/daemon.go:114-117]().
- **Terminal States (`completed`, `failed`, `cancelled`)**: Final outcomes indicating successful execution, runtime error classification, or manual cancellation.

### Diagram: Task Lifecycle & Code Entities

```mermaid
graph TD
    UserAction["Natural Language: User Action / Mention / Chat"] -->|Enqueue| TaskService["Code: service.TaskService.EnqueueTask()"]
    TaskService -->|INSERT INTO| QueueTable["PostgreSQL: agent_task_queue (status = 'queued')"]
    
    subgraph DaemonPollLoop ["Daemon Poll Loop"]
        QueueTable -->|Claim Task| ClaimHandler["Code: handler.ClaimTaskByRuntime()"]
        ClaimHandler -->|FOR UPDATE SKIP LOCKED| ClaimQuery["Code: db.ClaimAgentTask()"]
    end
    
    ClaimQuery -->|SET status='dispatched'| StartTask["Code: service.TaskService.StartTask()"]
    StartTask -->|Set status='running'| Subprocess["Code: agent.Backend.Execute()"]
    
    Subprocess -->|Complete / Fail| Terminal["Code: service.TaskService.CompleteTask() / FailTask()"]
    Terminal -->|Write Final State| DBFinal["PostgreSQL: agent_task_queue"]
```

**Sources:**  
[server/internal/service/task.go:39-91](), [server/pkg/db/generated/agent.sql.go:610-615](), [server/internal/handler/daemon.go:114-117](), [server/pkg/db/generated/agent.sql.go:203-207]()

---

## 2. Agent Triggers, Coalescing, and Deduplication

Tasks are spawned from multiple natural language and platform event sources. `service.TaskService` normalizes these events and deduplicates rapid-fire interactions.

### Trigger Types and Entry Points

| Trigger Type | Description | Code Reference |
| :--- | :--- | :--- |
| `on_assign` | Triggered when an issue is assigned to an agent | `TaskService.EnqueueTaskForIssue` [server/internal/service/task.go:175-180]() |
| `on_comment` | Human comments added on agent-assigned issues | `TaskService.EnqueueTaskForIssue` [server/internal/service/task.go:175-180]() |
| `on_mention` | Explicit `@agent` or `@squad` mentions in comments | `TaskService.EnqueueTaskForMention` [server/internal/handler/comment.go:93-98]() |
| `chat` | Interactive chat messages from users | `Queries.CreateChatSession` [server/pkg/db/queries/chat.sql:1-4]() |
| `autopilot` | Scheduled or webhook-driven automated runs | (See child page 5.6) |

### Coalescing Comments and Summaries

- Comments arriving while a task remains `queued` are coalesced into `coalesced_comment_ids` to prevent duplicate agent runs [server/pkg/db/generated/agent.sql.go:35-106]().
- Incoming trigger text is processed and truncated via `truncateForSummary()` to a maximum length (200 runes), normalizing whitespace into `trigger_summary` fields for UI preview cards [server/internal/service/task.go:128-152]().

**Sources:**  
[server/internal/service/task.go:128-152](), [server/pkg/db/generated/agent.sql.go:35-106](), [server/internal/handler/comment.go:93-98]()

---

## 3. Backend Implementation and TaskService Orchestration

`service.TaskService` coordinates persistence, transactional safety, event dispatching, and error handling.

### Key Service Struct and Dependencies

- The `TaskService` struct encapsulates `Queries`, `TxStarter`, `Hub` (`*realtime.Hub`), `Bus` (`*events.Bus`), and `Analytics` [server/internal/service/task.go:39-91]().
- Methods such as `CompleteTaskWithTransition()` and `FailTaskWithTransition()` guarantee idempotent finalization and invoke `taskfailure.Classify()` for error parsing [server/pkg/taskfailure/classify.go:1-150]().

### Failure Classification and Delegated Recovery

- AI provider errors are classified into categories like `agent_error.context_overflow`, `agent_error.provider_auth_or_access`, and `agent_error.provider_quota_limit` via pattern matching in `taskfailure.Classify()` [server/pkg/taskfailure/classify.go:1-150]().
- Transient network errors trigger automatic delegated recovery, whereas auth or quota limits require user intervention.

### Diagram: Natural Language Space to Code Entity Space (Task Orchestration)

```mermaid
graph TD
    NLTrigger["Natural Language Space: User Comment / Assignment / Mention"] -->|API Request| HTTPRoute["Code: handler.PostComment()"]
    HTTPRoute -->|Enqueue| TaskSvc["Code: service.TaskService.EnqueueTaskForIssue()"]
    TaskSvc -->|Insert Row| DBQueue["PostgreSQL: agent_task_queue"]
    
    subgraph Execution Pipeline
        DBQueue -->|Claim Task| DaemonPoll["Code: daemon.Daemon.Run()"]
        DaemonPoll -->|Prepare Workspace| ExecEnv["Code: execenv.Prepare()"]
        ExecEnv -->|Execute Agent| Provider["Code: agent.Backend.Execute()"]
    end
    
    Provider -->|Terminal Result| CompleteSvc["Code: service.TaskService.CompleteTaskWithTransition()"]
    CompleteSvc -->|Broadcast Status| RTRealtime["Code: realtime.Hub"]
    RTRealtime -->|WebSocket Protocol| FrontendUI["Frontend Space: @multica/views InlineCommentRun"]
```

**Sources:**  
[server/internal/service/task.go:39-91](), [server/pkg/taskfailure/classify.go:1-150](), [server/internal/handler/comment.go:93-98]()

---

## 4. Execution Environment Setup and Isolation (`execenv`)

Before running a task, the daemon prepares a secure, isolated workspace environment using `execenv` [server/internal/daemon/execenv/execenv.go:1-4]().

### Core Preparation Steps (`execenv.Prepare`)

- `execenv.Prepare()` creates task-specific directories under the workspaces root containing `workdir/` and `.agent_context/` [server/internal/daemon/execenv/execenv.go:39-127]().
- Issue context files and decompressed skill bundles are injected locally so agents can inspect them without external round-trips [server/internal/daemon/execenv/execenv_test.go:104-146]().
- Runtime configuration files (`CLAUDE.md` or `AGENTS.md`) are written idempotently using boundary markers (`runtimeMarkerBegin` and `runtimeMarkerEnd`) to preserve user edits while injecting platform instructions [server/internal/daemon/execenv/runtime_config.go:17-34]().

### Background Task Safety

- The generated runtime brief incorporates strict boundaries via `writeBackgroundTaskSafetySlim()` regarding turn exit, subprocess lifecycle management, and external CI polling [server/internal/daemon/execenv/runtime_config_sections.go:56-62]().

**Sources:**  
[server/internal/daemon/execenv/execenv.go:39-127](), [server/internal/daemon/execenv/execenv_test.go:104-146](), [server/internal/daemon/execenv/runtime_config.go:17-34](), [server/internal/daemon/execenv/runtime_config_sections.go:56-62]()

---

## 5. Task Messages, Transcripts, and Live Run UI

During task execution, daemons emit progress and streaming outputs back to the server.

### Real-Time Ingestion Pipeline

- Daemons post progress updates to `POST /api/daemon/tasks/{id}/progress` [server/internal/handler/daemon.go:1-40]().
- The backend stores events in the `task_message` table and broadcasts `protocol.EventTaskProgress` via `realtime.Hub` [server/pkg/db/generated/task_message.sql.go:14-166]().
- Frontend clients consume these events through `WSClient` to update React components such as `inline-comment-run.tsx` [packages/views/issues/components/inline-comment-run.tsx:1-40]().

**Sources:**  
[server/internal/handler/daemon.go:1-40](), [server/pkg/db/generated/task_message.sql.go:14-166](), [packages/views/issues/components/inline-comment-run.tsx:1-40]()

# End of Page

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/runtimes/local-skills.ts](packages/core/runtimes/local-skills.ts)
- [packages/views/locales/en/skills.json](packages/views/locales/en/skills.json)
- [packages/views/locales/ja/skills.json](packages/views/locales/ja/skills.json)
- [packages/views/locales/ko/skills.json](packages/views/locales/ko/skills.json)
- [packages/views/locales/zh-Hans/skills.json](packages/views/locales/zh-Hans/skills.json)
- [packages/views/runtimes/components/provider-logo.tsx](packages/views/runtimes/components/provider-logo.tsx)
- [packages/views/skills/components/create-skill-dialog.test.tsx](packages/views/skills/components/create-skill-dialog.test.tsx)
- [packages/views/skills/components/create-skill-dialog.tsx](packages/views/skills/components/create-skill-dialog.tsx)
- [packages/views/skills/components/file-tree.test.tsx](packages/views/skills/components/file-tree.test.tsx)
- [packages/views/skills/components/file-tree.tsx](packages/views/skills/components/file-tree.tsx)
- [packages/views/skills/components/file-viewer.tsx](packages/views/skills/components/file-viewer.tsx)
- [packages/views/skills/components/runtime-local-skill-import-panel.test.tsx](packages/views/skills/components/runtime-local-skill-import-panel.test.tsx)
- [packages/views/skills/components/runtime-local-skill-import-panel.tsx](packages/views/skills/components/runtime-local-skill-import-panel.tsx)
- [packages/views/skills/components/skill-detail-page.test.tsx](packages/views/skills/components/skill-detail-page.test.tsx)
- [packages/views/skills/components/skill-detail-page.tsx](packages/views/skills/components/skill-detail-page.tsx)
- [packages/views/skills/components/skill-list-actions.tsx](packages/views/skills/components/skill-list-actions.tsx)
- [server/internal/daemon/execenv/reserved_skill_path_test.go](server/internal/daemon/execenv/reserved_skill_path_test.go)
- [server/internal/daemon/local_skill_report_test.go](server/internal/daemon/local_skill_report_test.go)
- [server/internal/daemon/local_skills.go](server/internal/daemon/local_skills.go)
- [server/internal/daemon/local_skills_test.go](server/internal/daemon/local_skills_test.go)
- [server/internal/daemon/model_list_report_test.go](server/internal/daemon/model_list_report_test.go)
- [server/internal/handler/daemon_legacy_skill_redirect_test.go](server/internal/handler/daemon_legacy_skill_redirect_test.go)
- [server/internal/handler/daemon_skill_resolve_scope_test.go](server/internal/handler/daemon_skill_resolve_scope_test.go)
- [server/internal/handler/runtime_local_skills.go](server/internal/handler/runtime_local_skills.go)
- [server/internal/handler/runtime_local_skills_redis_store.go](server/internal/handler/runtime_local_skills_redis_store.go)
- [server/internal/handler/runtime_local_skills_redis_store_test.go](server/internal/handler/runtime_local_skills_redis_store_test.go)
- [server/internal/handler/runtime_local_skills_test.go](server/internal/handler/runtime_local_skills_test.go)
- [server/internal/handler/runtime_models.go](server/internal/handler/runtime_models.go)
- [server/internal/handler/runtime_models_redis_store.go](server/internal/handler/runtime_models_redis_store.go)
- [server/internal/handler/runtime_models_redis_store_test.go](server/internal/handler/runtime_models_redis_store_test.go)
- [server/internal/handler/runtime_models_test.go](server/internal/handler/runtime_models_test.go)
- [server/internal/handler/runtime_redis_keys_test.go](server/internal/handler/runtime_redis_keys_test.go)
- [server/internal/handler/runtime_update.go](server/internal/handler/runtime_update.go)
- [server/internal/handler/runtime_update_redis_store.go](server/internal/handler/runtime_update_redis_store.go)
- [server/internal/handler/runtime_update_redis_store_test.go](server/internal/handler/runtime_update_redis_store_test.go)
- [server/internal/handler/runtime_update_test.go](server/internal/handler/runtime_update_test.go)
- [server/internal/handler/skill.go](server/internal/handler/skill.go)
- [server/internal/handler/skill_create.go](server/internal/handler/skill_create.go)
- [server/internal/handler/skill_list_test.go](server/internal/handler/skill_list_test.go)
- [server/internal/handler/skill_refresh_atomic_test.go](server/internal/handler/skill_refresh_atomic_test.go)
- [server/internal/handler/skill_test.go](server/internal/handler/skill_test.go)
- [server/internal/handler/squad_briefing.go](server/internal/handler/squad_briefing.go)
- [server/internal/handler/squad_briefing_test.go](server/internal/handler/squad_briefing_test.go)
- [server/internal/handler/squad_parent_status_contract_test.go](server/internal/handler/squad_parent_status_contract_test.go)
- [server/internal/service/builtin_skills.go](server/internal/service/builtin_skills.go)
- [server/internal/service/builtin_skills/multica-platform/references/mentions.md](server/internal/service/builtin_skills/multica-platform/references/mentions.md)
- [server/internal/service/builtin_skills/multica-platform/references/skill-import.md](server/internal/service/builtin_skills/multica-platform/references/skill-import.md)
- [server/internal/service/builtin_skills/multica-platform/references/squads.md](server/internal/service/builtin_skills/multica-platform/references/squads.md)
- [server/internal/service/builtin_skills_legacy/multica-working-on-issues/SKILL.md](server/internal/service/builtin_skills_legacy/multica-working-on-issues/SKILL.md)
- [server/internal/service/builtin_skills_test.go](server/internal/service/builtin_skills_test.go)
- [server/internal/service/task_agent_skills_test.go](server/internal/service/task_agent_skills_test.go)
- [server/internal/skill/reserved.go](server/internal/skill/reserved.go)
- [server/internal/skill/reserved_test.go](server/internal/skill/reserved_test.go)
- [server/internal/util/mention.go](server/internal/util/mention.go)
- [server/internal/util/mention_test.go](server/internal/util/mention_test.go)
- [server/pkg/agent/agent_test.go](server/pkg/agent/agent_test.go)
- [server/pkg/db/generated/skill.sql.go](server/pkg/db/generated/skill.sql.go)
- [server/pkg/db/queries/skill.sql](server/pkg/db/queries/skill.sql)

</details>



The Skills System in Multica defines reusable instruction sets and supporting file bundles that AI agents can consume and execute. Skills encapsulate core agent instructions alongside supporting files, enabling flexible and modular agent behavior configurations. This system includes workspace skill management (CRUD UI and detail viewer), assignment to agents, built-in platform skills (`multica-platform`), import from local agent runtimes, skill bundles, and reserved paths techniques to ensure security and consistency.

---

## 1. Overview and Data Structures

A **Skill** is a structured entity designed around the Anthropic Agent Skills open standard. Its key components are:

- **Metadata:** Name, description, and a polymorphic JSON configuration object (`Config`) defining identity and customization surfaces [server/internal/handler/skill.go:47-57]().
- **Primary Content:** The `Content` field hosts the core `SKILL.md` body, typically written in Markdown instructions for agents [server/internal/handler/skill.go:52]().
- **Skill Files:** Auxiliary supporting files such as scripts, templates, or configuration files that complement the main instructions, stored separately but linked by Skill ID [server/internal/handler/skill.go:95-102]().

### Key Structs

- `SkillResponse`: Complete skill data including `SKILL.md` content [server/internal/handler/skill.go:47-57]().
- `SkillSummaryResponse`: List-endpoint shape omitting large `content` blobs to prevent CLI and network timeouts [server/internal/handler/skill.go:59-81]().
- `SkillFileMetadataResponse`: File listing shape carrying byte length `Size` and SHA-256 `ContentHash` without downloading full file bodies [server/internal/handler/skill.go:111-122]().

All text persisted to PostgreSQL is sanitized via `sanitizeNullBytes` (an alias for `util.SanitizeTextForPostgres`), which strips NUL bytes and replaces invalid UTF-8 sequences with `U+FFFD` [server/internal/handler/skill.go:31-43]().

### Skill Propagation Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["SkillsPage / Create/Edit Dialog"]
        APIHandler["handler.CreateSkillWithFiles"]
        DB[("db.Skill & db.SkillFile Tables")]
        UI -->|api.createSkill| APIHandler
        APIHandler -->|qtx.CreateSkill| DB
    end
    subgraph "CodeEntitySpace"
        DB -->|ClaimTask| TaskClaim["protocol.AgentTaskClaimResponse"]
        TaskClaim -->|AgentData.Skills| DaemonPollLoop["daemon.Daemon.pollLoop"]
        DaemonPollLoop --> ExecEnvPrepare["execenv.Prepare"]
        ExecEnvPrepare --> WriteSkillFiles["execenv.writeSkillFiles"]
        WriteSkillFiles --> LocalFs["Local File System"]
    end
```

Sources: [server/internal/handler/skill.go:30-122](), [server/internal/handler/skill.go:172-181]().

---

## 2. Workspace Skill CRUD UI and Detail Viewer

Workspace skills are managed by the Next.js React component `SkillsPage` in `@multica/views`, providing virtualized lists, filtering, sorting, scope selectors (all, used, unused, mine), and bulk actions.

Editing occurs in `SkillDetailPage`:
- `toDraft(s: Skill)` normalizes trimmed text fields (`name`, `description`) while keeping `content` and file bodies pristine [packages/views/skills/components/skill-detail-page.tsx:117-128]().
- `hasLocalEdits(draft, baseline)` tracks draft modification state against loaded baselines using order-insensitive `fileSignature` calculations [packages/views/skills/components/skill-detail-page.tsx:135-159]().
- `useValidateNewFilePath` enforces path constraints, rejecting absolute paths, directory traversal (`..`), attempts to overwrite `SKILL.md`, or collisions with existing files or inferred directories [packages/views/skills/components/skill-detail-page.tsx:177-190]().

```mermaid
graph TD
    UIList["SkillsPage"]
    DetailView["SkillDetailPage"]
    ListAPI["skillListOptions"]
    DetailAPI["skillDetailOptions"]

    UIList -->|fetch skills| ListAPI
    DetailView -->|fetch skill| DetailAPI
    DetailView -->|validate paths| useValidateNewFilePath
```

Sources: [packages/views/skills/components/skill-detail-page.tsx:90-190]().

---

## 3. Agent Skill Assignment

Skills are assigned to agents via the `SkillsTab` UI component, supporting enable/disable toggles and adding workspace or runtime-local skills.

### Assignment Flow

```mermaid
graph TD
    AgentUI["SkillsTab"]
    AgentAPIs["handler.SetAgentSkillEnabled / handler.RemoveAgentSkill"]
    AgentSkillsDB[("agent_skills table")]
    
    AgentUI -->|toggle/assign| AgentAPIs
    AgentAPIs --> AgentSkillsDB
    AgentSkillsDB -->|broadcast| AgentTaskClaim["protocol.AgentTaskClaimResponse"]
    AgentTaskClaim --> DaemonExec["daemon.execenv"]
```

Sources: [packages/views/agents/components/tabs/skills-tab.tsx:85-145](), [server/internal/handler/skill.go:87-93]().

---

## 4. Built-in Skills (`multica-platform`)

Built-in skills serve as platform-standard template instruction sets. They are governed by strict test evaluations (`TestBuiltinSkillsConformToTemplate`) enforcing structural invariants:
- **Line Budgets:** `maxSkillBodyLines` (500 lines) for base bodies, or `maxRoutingBodyLines` (150 lines) for router bodies equipped with supporting files [server/internal/service/builtin_skills_test.go:29-39]().
- **Description Caps:** `maxDescriptionChars` (300 characters) limit frontmatter descriptions [server/internal/service/builtin_skills_test.go:41-51]().
- **Strict YAML Parsing:** Frontmatter blocks must parse successfully under strict YAML 1.2 rules to prevent parser rejections by runtimes like Codex [server/internal/service/builtin_skills_test.go:135-144]().

Sources: [server/internal/service/builtin_skills_test.go:29-144]().

---

## 5. Local Skill Import from Runtimes

Multica imports skills from local runtime directories maintained by agent CLIs.

### Discovery Roots
`localSkillRootsForProvider` scans locations in prioritized order [server/internal/daemon/local_skills.go:129-150]():
1. **Provider Root (`localSkillRootProvider`):** Runtime-specific directories (e.g., `~/.claude/skills`, `~/.codebuddy/skills`) [server/internal/daemon/local_skills.go:78]().
2. **Universal Root (`localSkillRootUniversal`):** Shared cross-tool home (`~/.agents/skills`) [server/internal/daemon/local_skills.go:83]().
3. **Plugin Root (`localSkillRootPlugin`):** Namespace-prefixed paths contributed by enabled runtime plugins [server/internal/daemon/local_skills.go:88]().

### Import Coordination
The server uses stateless backing stores (`LocalSkillListStore` and `LocalSkillImportStore`) to manage asynchronous imports across multi-node instances [server/internal/handler/runtime_local_skills.go:84-131](). When name conflicts occur, requests terminate in `RuntimeLocalSkillConflict`, returning structured metadata (`LocalSkillImportConflict`) indicating whether overwriting is permitted (restricted to skill creators) [server/internal/handler/runtime_local_skills.go:36-60]().

```mermaid
graph TD
    DaemonLocal["daemon.localSkillRootsForProvider"]
    ServerStore["LocalSkillListStore / LocalSkillImportStore"]
    ImportReqs["RuntimeLocalSkillImportRequest"]
    ConflictReq["RuntimeLocalSkillConflict"]
    
    DaemonLocal --> ServerStore
    ImportReqs -->|conflict| ConflictReq
```

Sources: [server/internal/daemon/local_skills.go:128-150](), [server/internal/handler/runtime_local_skills.go:23-131]().

---

## 6. Skill Bundles and Reserved Paths

### Bundle Constraints
To prevent resource abuse, imported skill bundles are strictly bounded:
- `maxLocalSkillFileSize`: 1 MiB max per file [server/internal/daemon/local_skills.go:21]().
- `maxLocalSkillBundleSize`: 8 MiB max combined size [server/internal/daemon/local_skills.go:22]().
- `maxLocalSkillFileCount`: 256 files max [server/internal/daemon/local_skills.go:26]().
- `maxLocalSkillDirDepth`: 4 levels directory nesting cap [server/internal/daemon/local_skills.go:31]().

### Reserved Paths
- `SKILL.md` is reserved exclusively as the primary instruction specification file [packages/views/skills/components/skill-detail-page.tsx:184](). Custom file uploads cannot override or name files `SKILL.md`.

Sources: [server/internal/daemon/local_skills.go:19-31](), [packages/views/skills/components/skill-detail-page.tsx:179-190]().

---

## 7. Summary: Bridging Natural Language Space and Code Entity Space for Skills

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI_SkillsPage["SkillsPage"]
        UI_SkillDetail["SkillDetailPage"]
        UI_SkillsTab["SkillsTab"]
        UI_ImportDialog["RuntimeLocalSkillImportPanel"]
    end

    subgraph "BackendAPIHandlers"
        Handler_SkillCRUD["handler.CreateSkillWithFiles / handler.GetSkillDetail"]
        Handler_AgentSkill["handler.SetAgentSkillEnabled"]
        Handler_RuntimeLocalSkills["handler.RuntimeLocalSkillImportRequest"]
    end

    subgraph "DatabaseStorage"
        DB_Skills["db.Skill Table"]
        DB_SkillFiles["db.SkillFile Table"]
        DB_AgentSkills["db.AgentSkill Assignment Table"]
        DB_RuntimeImportStore["LocalSkillImportStore Redis/Memory"]
    end

    subgraph "DaemonAndExecEnv"
        Daemon_PollLoop["daemon.Daemon.pollLoop"]
        ExecEnv_Prepare["execenv.Prepare"]
    end

    UI_SkillsPage --> Handler_SkillCRUD
    UI_SkillDetail --> Handler_SkillCRUD
    UI_SkillsTab --> Handler_AgentSkill
    UI_ImportDialog --> Handler_RuntimeLocalSkills

    Handler_SkillCRUD --> DB_Skills
    Handler_SkillCRUD -.-> DB_SkillFiles
    Handler_AgentSkill --> DB_AgentSkills
    Handler_RuntimeLocalSkills --> DB_RuntimeImportStore

    DB_Skills --> Daemon_PollLoop
    DB_AgentSkills --> Daemon_PollLoop
    Daemon_PollLoop --> ExecEnv_Prepare
    ExecEnv_Prepare --> DB_SkillFiles
```

Sources: [server/internal/handler/skill.go:30-181](), [packages/views/skills/components/skills-page.tsx:1-120](), [server/internal/daemon/local_skills.go:1-150]().

---

## 8. References to Key Files and Code Areas

| Area | Code File Path and Lines |
| :--- | :--- |
| Skill REST API types and handlers | `server/internal/handler/skill.go:1-181` |
| Workspace Skill List and Detail UIs | `packages/views/skills/components/skills-page.tsx:1-120` |
| Workspace Skill Detail, File Viewer | `packages/views/skills/components/skill-detail-page.tsx:90-200` |
| Agent Skills Tab for skill assignment | `packages/views/agents/components/tabs/skills-tab.tsx:51-145` |
| Built-in skill template invariants | `server/internal/service/builtin_skills_test.go:29-144` |
| Local skill discovery & bundles (daemon) | `server/internal/daemon/local_skills.go:1-151` |
| Local skill import request management | `server/internal/handler/runtime_local_skills.go:23-130` |
| Skill bundles size and path restrictions | `server/internal/daemon/local_skills.go:19-31` |
| Skill path validation | `packages/views/skills/components/skill-detail-page.tsx:179-190` |

---

# Page: Chat Sessions with Agents

# Chat Sessions with Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/data/realtime/chat-ws-updaters.ts](apps/mobile/data/realtime/chat-ws-updaters.ts)
- [apps/mobile/data/schemas.ts](apps/mobile/data/schemas.ts)
- [e2e/perf/README.md](e2e/perf/README.md)
- [e2e/perf/floating-chat-lifetime.spec.ts](e2e/perf/floating-chat-lifetime.spec.ts)
- [packages/core/chat/index.ts](packages/core/chat/index.ts)
- [packages/core/chat/mutations.test.tsx](packages/core/chat/mutations.test.tsx)
- [packages/core/chat/mutations.ts](packages/core/chat/mutations.ts)
- [packages/core/chat/queries.test.ts](packages/core/chat/queries.test.ts)
- [packages/core/chat/queries.ts](packages/core/chat/queries.ts)
- [packages/core/chat/store.test.ts](packages/core/chat/store.test.ts)
- [packages/core/chat/store.ts](packages/core/chat/store.ts)
- [packages/core/realtime/use-realtime-sync-task-messages.test.tsx](packages/core/realtime/use-realtime-sync-task-messages.test.tsx)
- [packages/core/types/chat.ts](packages/core/types/chat.ts)
- [packages/ui/components/common/submit-button.tsx](packages/ui/components/common/submit-button.tsx)
- [packages/views/chat/chat-page.tsx](packages/views/chat/chat-page.tsx)
- [packages/views/chat/components/chat-fab.tsx](packages/views/chat/components/chat-fab.tsx)
- [packages/views/chat/components/chat-input.test.tsx](packages/views/chat/components/chat-input.test.tsx)
- [packages/views/chat/components/chat-input.tsx](packages/views/chat/components/chat-input.tsx)
- [packages/views/chat/components/chat-message-list.autoscroll.test.tsx](packages/views/chat/components/chat-message-list.autoscroll.test.tsx)
- [packages/views/chat/components/chat-message-list.test.tsx](packages/views/chat/components/chat-message-list.test.tsx)
- [packages/views/chat/components/chat-message-list.tsx](packages/views/chat/components/chat-message-list.tsx)
- [packages/views/chat/components/chat-window-messages.test.tsx](packages/views/chat/components/chat-window-messages.test.tsx)
- [packages/views/chat/components/chat-window-messages.tsx](packages/views/chat/components/chat-window-messages.tsx)
- [packages/views/chat/components/chat-window.tsx](packages/views/chat/components/chat-window.tsx)
- [packages/views/chat/components/stick-to-bottom.test.ts](packages/views/chat/components/stick-to-bottom.test.ts)
- [packages/views/chat/components/stick-to-bottom.ts](packages/views/chat/components/stick-to-bottom.ts)
- [packages/views/chat/components/use-chat-controller.test.ts](packages/views/chat/components/use-chat-controller.test.ts)
- [packages/views/chat/components/use-chat-controller.test.tsx](packages/views/chat/components/use-chat-controller.test.tsx)
- [packages/views/chat/components/use-chat-controller.ts](packages/views/chat/components/use-chat-controller.ts)
- [packages/views/common/task-transcript/transcript-button.test.tsx](packages/views/common/task-transcript/transcript-button.test.tsx)
- [packages/views/common/task-transcript/transcript-button.tsx](packages/views/common/task-transcript/transcript-button.tsx)
- [packages/views/common/task-transcript/transcript-follow.test.ts](packages/views/common/task-transcript/transcript-follow.test.ts)
- [packages/views/common/task-transcript/transcript-follow.ts](packages/views/common/task-transcript/transcript-follow.ts)
- [packages/views/issues/components/inline-comment-run.focus.test.tsx](packages/views/issues/components/inline-comment-run.focus.test.tsx)
- [packages/views/issues/components/issue-agent-header-chip.focus.test.tsx](packages/views/issues/components/issue-agent-header-chip.focus.test.tsx)
- [packages/views/locales/en/chat.json](packages/views/locales/en/chat.json)
- [packages/views/locales/ja/chat.json](packages/views/locales/ja/chat.json)
- [packages/views/locales/ko/chat.json](packages/views/locales/ko/chat.json)
- [packages/views/locales/zh-Hans/chat.json](packages/views/locales/zh-Hans/chat.json)
- [server/internal/handler/chat_test.go](server/internal/handler/chat_test.go)

</details>



Chat sessions enable users to interactively chat with AI agents in a real-time, unstructured manner outside the context of specific issues. This supports ad-hoc tasks, exploratory queries, and dynamic collaboration leveraging the same agent runtimes and skills that power the core issue tracking system.

This page covers the frontend UI architecture (`ChatWindow`, `ChatInput`, `ChatFab`, `ChatMessageList`, `ChatQueue`, `ChatThreadList`), client state management (`useChatStore`, `useChatController`), backend handlers and database schemas, and task enqueueing and execution flows.

---

## 1. UI Components and Layout Architecture

The chat interface integrates into the global workspace via multiple entrypoints:
- **`ChatFab`**: A floating action button toggling chat visibility, showing unread badges and an animated working state (`[packages/views/chat/components/chat-window.tsx:97-160]()`).
- **`ChatWindow`**: A dockable overlay displaying active session messages, headers, session renaming inputs, and the composer (`[packages/views/chat/components/chat-window.tsx:97-160]()`).
- **`ChatPage`**: A two-pane view (thread list on the left, conversation on the right) mirroring the Inbox layout (`[packages/views/chat/chat-page.tsx:60-129]()`).

### Core Components
* **`ChatInput`**: Built on top of `ContentEditor`, supporting scoped drafts per session, file attachments, project contexts, and command hints (`[packages/views/chat/components/chat-input.tsx:151-200]()`).
* **`ChatMessageList`**: Uses `react-virtuoso` virtualization to render long conversation histories, streaming task transcripts, and tool execution progress (`[packages/views/chat/components/chat-message-list.tsx:64-118]()`).
* **`ChatQueue`**: Manages queued user messages and steering requests while an agent task is active (`[packages/views/chat/components/use-chat-controller.ts:1-100]()`).
* **`ChatThreadList`**: Renders sidebar conversation histories grouped by recency or agent ownership (`[packages/views/chat/chat-page.tsx:29-32]()`).

Sources:
- `[packages/views/chat/components/chat-window.tsx:97-160]()`
- `[packages/views/chat/components/chat-input.tsx:151-200]()`
- `[packages/views/chat/components/chat-message-list.tsx:64-118]()`
- `[packages/views/chat/chat-page.tsx:60-129]()`

---

## 2. State Management and Chat Controller

Client-side chat state is partitioned between a global Zustand store (`useChatStore`) and React Query caching layers, synchronized by `useChatController`.

### Zustand Store (`useChatStore`)
Persists preferences and offline draft data locally per workspace:
* `activeSessionId`: UUID of the currently selected conversation (`[packages/core/chat/store.ts:18-20]()`).
* `DRAFTS_KEY`: Map of unsent message drafts keyed by session ID or `DRAFT_NEW_SESSION` (`[packages/core/chat/store.ts:20-53]()`).
* `DRAFT_ATTACHMENTS_KEY`: File uploads associated with drafts prior to submission (`[packages/core/chat/store.ts:22-25]()`).
* UI Dimensions (`CHAT_WIDTH_KEY`, `CHAT_HEIGHT_KEY`, `OPEN_KEY`) (`[packages/core/chat/store.ts:57-76]()`).

### Chat Controller (`useChatController`)
Encapsulates session navigation, URL query synchronization (`?session=` and `?agent=`), draft restoration state machines, and task submission logic (`[packages/views/chat/components/use-chat-controller.ts:60-141]()`).

```mermaid
graph TD
    User["User Interaction"] --> Controller["useChatController"]
    Controller --> Store["useChatStore"]
    Controller --> Query["TanStack Query Cache"]
    Store --> LocalStorage["Workspace Storage"]
    Query --> WSSync["WebSocket Hub"]
    WSSync --> Query
```
*Figure 1: Client state and real-time synchronization architecture.*

Sources:
- `[packages/core/chat/store.ts:1-76]()`
- `[packages/views/chat/components/use-chat-controller.ts:60-141]()`

---

## 3. Backend Chat Handler and Schema

### Database Schema
Chat sessions and messages are backed by PostgreSQL tables:
* `chat_session`: Stores session metadata including `id`, `workspace_id`, `agent_id`, `title`, and `status` (`[server/pkg/db/queries/chat.sql:1-15]()`).
* `chat_message`: Stores messages linked via `chat_session_id`, tracking `role` (`user` or `assistant`), `content`, and execution `task_id` (`[server/pkg/db/queries/chat.sql:30-45]()`).

### API Handlers
Defined in `server/internal/handler/chat.go`, handlers validate workspace roles and agent invocation permissions before interacting with the database:
* `CreateChatSession`: Provisions new chat contexts (`[server/internal/handler/chat.go:40-153]`).
* `ListChatSessions`: Fetches authorized sessions, supporting archive filters (`[server/internal/handler/chat.go:155-208]`).

Sources:
- `[server/pkg/db/queries/chat.sql:1-45]()`
- `[server/internal/handler/chat.go:40-208]()`

---

## 4. Chat Task Enqueueing and Execution

When a user submits a prompt, the message is persisted and dispatched as an asynchronous agent task.

```mermaid
sequenceDiagram
    participant User as "ChatInput"
    participant Handler as "handler.Handler (Chat API)"
    participant DB as "PostgreSQL (chat_message / agent_task_queue)"
    participant Daemon as "daemon.Daemon"

    User->>Handler: POST /api/chat/sessions/{id}/messages
    Handler->>DB: Insert chat_message (role='user')
    Handler->>DB: Enqueue AgentTaskQueue item
    Daemon->>Handler: POST /api/daemon/tasks/claim
    Handler->>DB: ClaimAgentTask (FOR UPDATE SKIP LOCKED)
    DB-->>Daemon: Return task payload & chat context
    Daemon->>Daemon: Execute run environment (execenv)
```
*Figure 2: Execution flow for chat prompt submission and daemon task claiming.*

Sources:
- `[server/internal/handler/chat.go:40-153]()`
- `[server/internal/service/task.go:38-83]()`
- `[server/internal/daemon/daemon.go:1-155]()`

---

## 5. Real-Time Sync and Quick Actions

* **Task Progress Streaming**: Real-time events (`task:message`) stream agent reasoning steps and tool execution to the client (`[packages/core/realtime/use-realtime-sync.ts:135-180]()`).
* **Message List Autoscroll**: `ChatMessageList` manages dynamic autoscrolling and follow-edge detection via `useStickToBottom` (`[packages/views/chat/components/chat-message-list.tsx:50-55]`, `[packages/views/chat/components/stick-to-bottom.ts:1-30]()`).
* **Quick Actions**: Upon completion, the assistant generates follow-up suggestion chips (`ChatQuickAction`) processed via `chatQuickActionsPendingOptions` (`[packages/core/chat/queries.ts:1-55]()`, `[packages/views/chat/components/chat-window.tsx:102-110]()`).

Sources:
- `[packages/core/realtime/use-realtime-sync.ts:135-180]()`
- `[packages/views/chat/components/chat-message-list.tsx:50-55]()`
- `[packages/core/chat/queries.ts:1-55]()`

---

## 6. Data Entity Relationship

The following entity map connects natural language chat concepts to their underlying Go backend types and database models.

```mermaid
classDiagram
    class "db.ChatSession" as ChatSession {
        +UUID id
        +UUID agent_id
        +UUID workspace_id
        +String status
        +String title
    }
    class "db.ChatMessage" as ChatMessage {
        +UUID id
        +UUID chat_session_id
        +UUID task_id
        +String role
        +String content
    }
    class "db.AgentTaskQueue" as AgentTaskQueue {
        +UUID id
        +UUID chat_session_id
        +String status
    }
    class "useChatStore" as ChatStore {
        +String activeSessionId
        +Map drafts
        +Boolean isOpen
    }

    ChatSession "1" -- "*" ChatMessage : contains
    ChatMessage "*" -- "1" AgentTaskQueue : generates
    ChatSession "1" -- "*" AgentTaskQueue : triggers
    ChatStore ..> ChatSession : references
```
*Figure 3: Relationship between chat sessions, messages, task queues, and client stores.*

Sources:
- `[server/pkg/db/queries/chat.sql:1-45]()`
- `[packages/core/chat/store.ts:1-76]()`

---

## Sources
- Frontend components: `[packages/views/chat/components/chat-window.tsx:97-160]()`, `[packages/views/chat/components/chat-input.tsx:151-200]()`, `[packages/views/chat/components/chat-message-list.tsx:64-118]()`, `[packages/views/chat/chat-page.tsx:60-129]()`
- State management: `[packages/core/chat/store.ts:1-76]()`, `[packages/views/chat/components/use-chat-controller.ts:60-141]()`
- Backend persistence & API: `[server/pkg/db/queries/chat.sql:1-45]()`, `[server/internal/handler/chat.go:40-208]()`
- Task execution & Realtime: `[server/internal/service/task.go:38-83]()`, `[server/internal/daemon/daemon.go:1-155]()`, `[packages/core/realtime/use-realtime-sync.ts:135-180]()`, `[packages/core/chat/queries.ts:1-55]()`

---

# Page: Autopilots

# Autopilots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/autopilots.ja.mdx](apps/docs/content/docs/autopilots.ja.mdx)
- [apps/docs/content/docs/autopilots.ko.mdx](apps/docs/content/docs/autopilots.ko.mdx)
- [apps/docs/content/docs/autopilots.mdx](apps/docs/content/docs/autopilots.mdx)
- [apps/docs/content/docs/autopilots.zh.mdx](apps/docs/content/docs/autopilots.zh.mdx)
- [packages/core/types/autopilot.ts](packages/core/types/autopilot.ts)
- [packages/views/autopilots/components/autopilot-access-manager.tsx](packages/views/autopilots/components/autopilot-access-manager.tsx)
- [packages/views/autopilots/components/autopilot-detail-page.tsx](packages/views/autopilots/components/autopilot-detail-page.tsx)
- [packages/views/autopilots/components/autopilot-dialog.schedule.test.tsx](packages/views/autopilots/components/autopilot-dialog.schedule.test.tsx)
- [packages/views/autopilots/components/autopilot-dialog.tsx](packages/views/autopilots/components/autopilot-dialog.tsx)
- [packages/views/autopilots/components/edit-schedule-trigger-dialog.test.tsx](packages/views/autopilots/components/edit-schedule-trigger-dialog.test.tsx)
- [packages/views/autopilots/components/edit-schedule-trigger-dialog.tsx](packages/views/autopilots/components/edit-schedule-trigger-dialog.tsx)
- [packages/views/autopilots/components/schedule-editor/schedule-editor.tsx](packages/views/autopilots/components/schedule-editor/schedule-editor.tsx)
- [packages/views/autopilots/components/trigger-row.test.tsx](packages/views/autopilots/components/trigger-row.test.tsx)
- [packages/views/locales/en/autopilots.json](packages/views/locales/en/autopilots.json)
- [packages/views/locales/fr/autopilots.json](packages/views/locales/fr/autopilots.json)
- [packages/views/locales/ja/autopilots.json](packages/views/locales/ja/autopilots.json)
- [packages/views/locales/ko/autopilots.json](packages/views/locales/ko/autopilots.json)
- [packages/views/locales/zh-Hans/autopilots.json](packages/views/locales/zh-Hans/autopilots.json)
- [server/cmd/multica/cmd_autopilot.go](server/cmd/multica/cmd_autopilot.go)
- [server/cmd/multica/cmd_autopilot_test.go](server/cmd/multica/cmd_autopilot_test.go)
- [server/cmd/server/autopilot_listeners.go](server/cmd/server/autopilot_listeners.go)
- [server/cmd/server/autopilot_listeners_test.go](server/cmd/server/autopilot_listeners_test.go)
- [server/internal/handler/autopilot.go](server/internal/handler/autopilot.go)
- [server/internal/handler/autopilot_manual_trigger_invoker_test.go](server/internal/handler/autopilot_manual_trigger_invoker_test.go)
- [server/internal/handler/autopilot_webhook.go](server/internal/handler/autopilot_webhook.go)
- [server/internal/handler/autopilot_webhook_handler_test.go](server/internal/handler/autopilot_webhook_handler_test.go)
- [server/internal/handler/webhook_delivery.go](server/internal/handler/webhook_delivery.go)
- [server/internal/handler/webhook_delivery_test.go](server/internal/handler/webhook_delivery_test.go)
- [server/internal/handler/webhook_delivery_worker.go](server/internal/handler/webhook_delivery_worker.go)
- [server/internal/service/autopilot.go](server/internal/service/autopilot.go)
- [server/internal/service/autopilot_test.go](server/internal/service/autopilot_test.go)
- [server/internal/service/builtin_skills/multica-platform/references/autopilots.md](server/internal/service/builtin_skills/multica-platform/references/autopilots.md)
- [server/pkg/db/generated/autopilot.sql.go](server/pkg/db/generated/autopilot.sql.go)
- [server/pkg/db/generated/webhook_delivery.sql.go](server/pkg/db/generated/webhook_delivery.sql.go)
- [server/pkg/db/queries/autopilot.sql](server/pkg/db/queries/autopilot.sql)
- [server/pkg/db/queries/webhook_delivery.sql](server/pkg/db/queries/webhook_delivery.sql)

</details>



### Purpose and Scope
This page documents the **Autopilots** system in Multica, which enables scheduled and webhook-triggered agent runs functioning as "AI Cron jobs." Autopilots allow teams to automate recurring tasks, synchronize webhook triggers from external systems (e.g., GitHub), and execute agent operations either by creating traced issues or running silent background tasks.

---

### Overview of Execution Modes

Autopilots support two primary execution modes defined by the `AutopilotExecutionMode` type in the client [packages/core/types/autopilot.ts:1-25]():
1. **`create_issue`**: Each trigger activation creates a new issue assigned to the designated agent or squad leader, and enqueues a task for that issue. This mode ensures auditability by recording work visibly in the issue tracker.
2. **`run_only`**: The autopilot runs an agent task directly without creating an issue. The task logs and results attach to the `AutopilotRun` record instead, optimizing for silent or faster execution modes [server/internal/service/autopilot.go:102-103](), [packages/views/autopilots/components/autopilot-detail-page.tsx:118-137]().

This dual-mode design allows teams to choose between visible, traceable automation and ephemeral agent-only operations.

Sources: [server/pkg/db/generated/autopilot.sql.go:95-153](), [packages/core/types/autopilot.ts:1-25](), [packages/views/locales/en/autopilots.json:33-36]()

---

### Data Flow and Implementation

The `AutopilotService` Go service manages the lifecycle and dispatch of autopilot runs [server/internal/service/autopilot.go:37-44](). Various triggers (cron scheduler, webhook delivery, manual user trigger) call into `DispatchAutopilot` to execute autopilot logic.

#### Autopilot Dispatch Flow

The central dispatch function `DispatchAutopilot` [server/internal/service/autopilot.go:120-138]() performs the following:

| Step | Component / Function | Description |
| :--- | :--- | :--- |
| 1 | Admission Check (Runtime online?) | For `run_only` executions, checks if the agent runtime is online. If offline, the run is recorded with `skipped` status and failure reason `runtime_offline` to avoid queuing futile tasks [server/internal/service/autopilot.go:105-109](). |
| 2 | Create AutopilotRun Record | Inserts an `autopilot_run` record via `Queries.CreateAutopilotRun` as the atomic execution marker [server/internal/service/autopilot.go:206-214](). |
| 3 | Record Rule Version | Calls `RecordAutopilotRuleVersion` to snapshot the configuration of the autopilot rule for audit purposes [server/internal/service/autopilot.go:80-100](). |
| 4 | Execution Mode Branch | In `create_issue` mode, creates an issue and enqueues an agent task. In `run_only` mode, enqueues a direct agent task. |
| 5 | Run Attribution | For manual triggers, attribution is to the human actor (`direct_human`) invoking the run, not the system's rule owner [server/internal/service/autopilot.go:140-150](). |
| 6 | Status Tracking | Listener subsystems update the run status when the underlying agent task transitions through lifecycle states [server/cmd/server/autopilot_listeners.go:38-45](). |

The `DispatchAutopilot` function guarantees that admission checks prevent overload due to offline runtimes, enforces accountability by rule version tracking, and creates runs consistently for all triggering sources.

Sources: [server/internal/service/autopilot.go:37-150](), [server/pkg/db/generated/autopilot.sql.go:206-214](), [server/cmd/server/autopilot_listeners.go:38-45]()

---

#### Dispatch Flow Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    Trigger["Trigger (Cron / Webhook / Manual)"] -->|Calls| Dispatch["service.AutopilotService.DispatchAutopilot()"]
    Dispatch --> RecordVersion["service.RecordAutopilotRuleVersion()"]
    RecordVersion --> AdmissionCheck{"Is agent runtime online?"}
    AdmissionCheck -- Offline & run_only --> SkipRun["Create 'skipped' AutopilotRun with failure_reason"]
    AdmissionCheck -- Online or create_issue --> CreateRun["db.Queries.CreateAutopilotRun()"]
    CreateRun --> ModeBranch{"Autopilot.ExecutionMode"}
    ModeBranch -- "create_issue" --> CreateIssue["dispatchCreateIssue()"]
    CreateIssue --> CreateIssueWithOrigin["db.Queries.CreateIssueWithOrigin()"]
    ModeBranch -- "run_only" --> RunOnly["dispatchRunOnly()"]
    RunOnly --> CreateTask["db.Queries.CreateAutopilotTask()"]
    CreateTask --> AgentQueue["agent_task_queue table"]
```
Sources: [server/internal/service/autopilot.go:120-150](), [server/pkg/db/generated/autopilot.sql.go:206-214](), [server/cmd/server/autopilot_listeners.go:38-45]()

---

### Triggers, Webhooks, and Scheduling

Autopilot triggers are configured in the `autopilot_trigger` table [server/pkg/db/queries/autopilot.sql:162-165](). Triggers define how and when autopilots run:

- **Schedule triggers** use cron expressions and IANA timezones.
- **Webhook triggers** expose secure URLs that external systems can POST to.
- **API / Manual triggers** are triggered by API calls or user action.

#### Cron Scheduling

- The next scheduled run time is computed using cron expressions and timezones.
- The default fallback timezone is `UTC` if none is specified or invalid, defined by `DefaultAutopilotTriggerTimezone` [server/internal/service/autopilot.go:46-50]().
- After a trigger fires, `AdvanceTriggerNextRun` updates the `next_run_at` timestamp [server/pkg/db/generated/autopilot.sql.go:66-82]().
- A 60-second deduplication window prevents firing closely spaced duplicate triggers [server/internal/service/autopilot.go:52]():

```go
const autopilotRecentDuplicateWindow = 60 * time.Second
```

#### Webhook Delivery and Rate Limits

Webhook triggers generate ephemeral tokens (`webhook_token`) for secure calls. Key aspects include:

- **Admission**  
  Webhook deliveries call `AdmitAutopilotWebhookDelivery` which logs a durable `autopilot_run` immediately, returning a run ID to clients to ensure idempotency and reliability.

- **Token Rotation**  
  Administrators can rotate webhook tokens securely to invalidate old URLs and generate new ones [server/pkg/db/queries/autopilot.sql:202-211]().

- **Event Filters**  
  Webhook triggers may optionally define `event_filters` restricting which events trigger the autopilot run (e.g., specific event names and action subsets).

- **Delivery Tracking**  
  Webhook delivery attempts, status, HTTP response codes, and signatures are recorded to monitor stability and debugging.

Sources: [server/internal/service/autopilot.go:46-180](), [server/pkg/db/queries/autopilot.sql:66-211](), [packages/views/locales/en/autopilots.json:150-215]()

---

### User Interface: Detail Page and Dialog

#### AutopilotDetailPage

The detailed view of an autopilot is implemented in React in `packages/views/autopilots/components/autopilot-detail-page.tsx`. Features include:

- **Run History**  
  A tabular display of past runs with status icons and textual state descriptions. Runs labeled as `skipped` (due to offline runtime) appear muted to avoid inflating failure metrics [packages/views/autopilots/components/autopilot-detail-page.tsx:82-91]().

- **Transcript View**  
  For runs in `run_only` mode, a synthetic `AgentTask` is synthesized to link and lazily load the detailed execution transcript on demand [packages/views/autopilots/components/autopilot-detail-page.tsx:111-139]().

- **Webhook Payload Preview**  
  Deferred fetching of webhook payload JSON for inspection. Large payloads omitted by default for performance, loaded on demand in the UI [packages/views/autopilots/components/autopilot-detail-page.tsx:97-109]().

Visual representation of run status:

| Status         | Icon           | Description          | Note                                  |
|----------------|----------------|----------------------|-------------------------------------|
| `issue_created`| Clock          | Issue Created        | Run resulted in a new issue          |
| `running`      | Loader (spinning) | Running            | Task currently executing             |
| `skipped`      | Ban sign       | Skipped              | Task was skipped (runtime offline)  |
| `completed`    | Check circle   | Completed            | Task finished successfully           |
| `failed`       | Cross circle   | Failed               | Task failed with error               |

#### AutopilotDialog

For creating and editing autopilots and their triggers, the `AutopilotDialog` React component in `packages/views/autopilots/components/autopilot-dialog.tsx` offers:

- **Mode Selection**  
  Toggle between `create_issue` and `run_only` output modes [packages/views/autopilots/components/autopilot-dialog.tsx:109-114]().

- **Schedule Editor**  
  Configure cron expressions and timezone via an integrated `ScheduleEditor` component [packages/views/autopilots/components/autopilot-dialog.tsx:65-69]().

- **Collaborator and Access Management**  
  Manage explicit write access via collaborators, controlling who can edit, run, and manage the autopilot [packages/views/autopilots/components/autopilot-dialog.tsx:64-64]().

- **Webhook Management**  
  Features to display, rotate, and manage webhook URLs and signing secrets within triggers.

Sources: [packages/views/autopilots/components/autopilot-detail-page.tsx:9-139](), [packages/views/autopilots/components/autopilot-dialog.tsx:64-114]()

---

### CLI Autopilot Commands

The `multica` CLI exposes a suite of commands for autopilot management through `server/cmd/multica/cmd_autopilot.go`. These commands allow users and administrators to:

- List autopilots in a workspace.
- Get detailed autopilot information (webhook secrets redacted by default).
- Create, update, or delete autopilots.
- Add, list, update, delete, or rotate webhook/schedule triggers.
- Manually trigger an autopilot immediately.
- Fetch execution run history.

The CLI commands use the backend via REST API internally and support flags to customize output (JSON, tables) and filtering by status [server/cmd/multica/cmd_autopilot.go:19-177]().

Example commands:
```bash
multica autopilot list --status=active
multica autopilot create --title="Daily News" --agent="news-agent" --mode=create_issue
multica autopilot trigger-add <autopilot-id> --kind=schedule --cron="0 8 * * *" --timezone="UTC"
multica autopilot trigger-rotate-url <autopilot-id> <trigger-id>
multica autopilot runs <autopilot-id> --limit=50
```

Sources: [server/cmd/multica/cmd_autopilot.go:19-177]()

---

### Database Schema Reference

The autopilot system uses these core tables:

| Table                        | Purpose                                                   | Key Columns / Notes                                               |
|------------------------------|-----------------------------------------------------------|------------------------------------------------------------------|
| **`autopilot`**               | Stores core autopilot configuration.                      | `execution_mode`, `assignee_type`, `assignee_id`, `status` [server/pkg/db/queries/autopilot.sql:55-64]() |
| **`autopilot_trigger`**       | Defines triggers (schedule/webhook/api) for autopilots.  | `cron_expression`, `timezone`, `webhook_token`, `event_filters` [server/pkg/db/queries/autopilot.sql:162-182]() |
| **`autopilot_run`**           | Logs each run attempt for audit and diagnostics.          | `status`, `issue_id`, `task_id`, `trigger_payload` [server/pkg/db/queries/autopilot.sql:206-215]() |
| **`autopilot_rule_version`**  | Immutable snapshots of rule config for accountability.   | `config_summary`, `published_by_id` [server/pkg/db/queries/autopilot.sql:134-147]() |
| **`autopilot_collaborator`**  | ACL for who can manage a given autopilot.                 | `user_id`, `user_type`, `granted_by` [server/pkg/db/generated/autopilot.sql.go:14-47]() |

These tables support durable scheduling, access control, observability, and versioning of automation rules.

Sources: [server/pkg/db/queries/autopilot.sql:55-215](), [server/pkg/db/generated/autopilot.sql.go:14-47]()

---

### Bridging Diagram: UI & CLI to Backend Services

```mermaid
graph TD
  UI["packages/views/autopilots/components/autopilot-detail-page.tsx"] -->|React Query / API Client| RestHandler["server/internal/handler/autopilot.go"]
  CLI["server/cmd/multica/cmd_autopilot.go"] -->|REST API Requests| RestHandler
  RestHandler --> Service["server/internal/service/AutopilotService"]
  Service --> Queries["server/pkg/db/generated/db.Queries"]
  Queries --> DB[(PostgreSQL Database)]
```
Sources: [server/internal/handler/autopilot.go:1-50](), [server/cmd/multica/cmd_autopilot.go:19-177](), [packages/views/autopilots/components/autopilot-detail-page.tsx:9-25]()

---

### Summary

- Autopilots automate AI agent runs based on cron schedules, webhook receipts, or manual user triggers.
- Two output modes exist: `create_issue` for visible tracked runs, and `run_only` for silent background tasks.
- The backend manages durable logging, admission checks, rule versioning, and run status tracking via `AutopilotService`.
- Autopilot triggers include schedule, webhook, and api kinds with support for cron expressions, timezone, and event filters.
- UI components provide a rich interface for editing, triggering, and inspecting autopilots and their run histories.
- CLI commands enable full autopilot lifecycle management from terminals, scripts, or runtimes.
- The system supports secure webhook delivery and token rotation with delivery status monitoring and rate limiting.

---

# Appendix: Key Code References

| Description                                  | File and Lines                                |
|----------------------------------------------|-----------------------------------------------|
| `AutopilotService` struct and main logic     | `server/internal/service/autopilot.go:37-140` |
| Rule version recording helper                  | `server/internal/service/autopilot.go:80-100`  |
| Dispatch entry points (`DispatchAutopilot`) | `server/internal/service/autopilot.go:120-138`  |
| SQL CRUD and query definitions for autopilots | `server/pkg/db/queries/autopilot.sql:1-215`       |
| CLI commands definitions and flags            | `server/cmd/multica/cmd_autopilot.go:19-177`  |
| Autopilot detail React page component         | `packages/views/autopilots/components/autopilot-detail-page.tsx:9-139` |
| Autopilot create/edit dialog                   | `packages/views/autopilots/components/autopilot-dialog.tsx:64-114`       |

Sources: All cited throughout the page.

---

# Page: Squads

# Squads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/types/squad.ts](packages/core/types/squad.ts)
- [packages/views/locales/en/squads.json](packages/views/locales/en/squads.json)
- [packages/views/locales/zh-Hans/squads.json](packages/views/locales/zh-Hans/squads.json)
- [packages/views/squads/components/squad-detail-page.tsx](packages/views/squads/components/squad-detail-page.tsx)
- [server/cmd/server/comment_trigger_integration_test.go](server/cmd/server/comment_trigger_integration_test.go)
- [server/internal/handler/agent_access_test.go](server/internal/handler/agent_access_test.go)
- [server/internal/handler/comment.go](server/internal/handler/comment.go)
- [server/internal/handler/comment_list_test.go](server/internal/handler/comment_list_test.go)
- [server/internal/handler/comment_reconcile_test.go](server/internal/handler/comment_reconcile_test.go)
- [server/internal/handler/comment_trigger_preview_test.go](server/internal/handler/comment_trigger_preview_test.go)
- [server/internal/handler/daemon_legacy_skill_redirect_test.go](server/internal/handler/daemon_legacy_skill_redirect_test.go)
- [server/internal/handler/daemon_skill_resolve_scope_test.go](server/internal/handler/daemon_skill_resolve_scope_test.go)
- [server/internal/handler/mention_self_trigger_test.go](server/internal/handler/mention_self_trigger_test.go)
- [server/internal/handler/squad.go](server/internal/handler/squad.go)
- [server/internal/handler/squad_briefing.go](server/internal/handler/squad_briefing.go)
- [server/internal/handler/squad_briefing_test.go](server/internal/handler/squad_briefing_test.go)
- [server/internal/handler/squad_comment_trigger_test.go](server/internal/handler/squad_comment_trigger_test.go)
- [server/internal/handler/squad_member_status_test.go](server/internal/handler/squad_member_status_test.go)
- [server/internal/handler/squad_parent_status_contract_test.go](server/internal/handler/squad_parent_status_contract_test.go)
- [server/internal/handler/task_supplement.go](server/internal/handler/task_supplement.go)
- [server/internal/handler/trigger_test.go](server/internal/handler/trigger_test.go)
- [server/internal/service/builtin_skills.go](server/internal/service/builtin_skills.go)
- [server/internal/service/builtin_skills/multica-platform/references/mentions.md](server/internal/service/builtin_skills/multica-platform/references/mentions.md)
- [server/internal/service/builtin_skills/multica-platform/references/squads.md](server/internal/service/builtin_skills/multica-platform/references/squads.md)
- [server/internal/service/builtin_skills_legacy/multica-working-on-issues/SKILL.md](server/internal/service/builtin_skills_legacy/multica-working-on-issues/SKILL.md)
- [server/internal/service/builtin_skills_test.go](server/internal/service/builtin_skills_test.go)
- [server/internal/service/task_agent_skills_test.go](server/internal/service/task_agent_skills_test.go)
- [server/internal/util/mention.go](server/internal/util/mention.go)
- [server/internal/util/mention_test.go](server/internal/util/mention_test.go)
- [server/pkg/db/generated/comment.sql.go](server/pkg/db/generated/comment.sql.go)
- [server/pkg/db/generated/squad.sql.go](server/pkg/db/generated/squad.sql.go)
- [server/pkg/db/queries/comment.sql](server/pkg/db/queries/comment.sql)
- [server/pkg/db/queries/squad.sql](server/pkg/db/queries/squad.sql)

</details>



Squads are a project management abstraction in Multica that group AI agents and human members together to collaborate on issues [packages/core/types/squad.ts:11-26](). Every squad is anchored by a **Leader Agent**, a specialized agent role responsible for evaluating incoming work and coordinating the squad's response [server/internal/handler/squad.go:29]().

## Overview and Operating Protocol

A Squad functions as a high-level assignee for issues. When an issue is assigned to a squad, the **Leader Agent** is triggered to perform a "squad briefing." The leader evaluates the issue against the squad's `instructions` (the operating protocol) and decides on an outcome [server/internal/handler/squad_briefing.go:33-78]():

1. **Action**: The leader dispatches tasks to other agents in the squad or updates the issue.
2. **No Action**: The leader determines no intervention is needed.
3. **Failed**: The evaluation process encountered an error [packages/core/types/squad.ts:3-4]().

### Squad Leader Briefing

The leader agent's behavior is guided by `instructions` specific to the squad [packages/core/types/squad.ts:16](). These instructions are prepended by a hard-coded, system-level `squadOperatingProtocolHeader` which is injected into the leader's prompt whenever it processes an issue assigned to its squad [server/internal/handler/squad_briefing.go:33-94](). 

This protocol text enforces the Leader's coordination role, demanding delegation via precise `@mention` syntax (not just plain "@name"), forbidding the leader from doing work directly, and requiring mandated recording of evaluation outcomes via the CLI command:

```
multica squad activity <issue-id> <outcome> --reason "<short reason>"
```

where outcome must be one of `action`, `no_action`, or `failed` [server/internal/handler/squad_briefing.go:62-67](). The leader must always record their evaluation, ensuring transparency and auditability of squad leadership decisions.

### Trigger Logic and Suppression

Squad leader triggers in the system follow strict logic to avoid infinite re-trigger loops and to faithfully respond to user cues:

- **On Assignment**: When an issue is assigned with `assignee_type="squad"`, the system routes the task to the squad's leader agent (via `squad.leader_id`) [server/internal/handler/squad.go:945]().
- **Mention Suppression**: If a squad member comment explicitly @mentions any agent, member, squad, or @all, the Squad Leader is *not* triggered for evaluation, as this is considered manual routing by a user [server/internal/handler/squad_comment_trigger_test.go:18-43]().
- **Exemptions**: Issue cross-references (e.g., `mention://issue/<id>`) do *not* suppress triggering. They provide context but do not constitute routing [server/internal/handler/squad_comment_trigger_test.go:157-163]().
- **Child-Done Trigger**: When a child issue advances to close a stage barrier, the parent squad leader is triggered for evaluating next actions [server/internal/service/builtin_skills/multica-working-on-issues/references/working-on-issues-source-map.md:130]().

### Squad Instruction and Execution Flow

The diagram below illustrates how squad configuration and instructions from natural language form translate through system components into execution by the Leader Agent:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["SquadInstructions (text)"] -- "User Input" --> B["squad.instructions (DB)"]
        P["squadOperatingProtocolHeader (hardcoded)"] -- "Prepended to prompt" --> C["LeaderAgentPrompt"]
    end

    subgraph "Code_Entity_Space"
        B -- "buildSquadLeaderBriefing()" --> C
        D["IssueAssignedToSquad"] -- "EnqueueTaskForIssue()" --> E["SquadLeaderEvaluateIssue()"]
        C -- "InjectedViaHandler" --> E
        E -- "multica squad activity CLI" --> F["SquadActivityLog"]
    end

    subgraph "Implementation"
        G["Handler.CreateSquad()"] -- "Initializes squad config" --> B
        H["SquadActivityOutcome Enum"] -- "action / no_action / failed" --> F
        I["commentMentionsAnyone()"] -- "Suppresses Leader Trigger" --> E
    end
```

Sources:  
[packages/core/types/squad.ts:3-46](),  
[server/internal/handler/squad.go:63-79](),  
[server/internal/handler/squad_briefing.go:33-94](),  
[server/internal/handler/squad_comment_trigger_test.go:18-43]()

## Member Status and Real-time Monitoring

Squads comprise both AI agents and humans. The system tracks real-time status — mainly for AI agents — derived from agent activity snapshots, task statuses, and daemon runtime connectivity. The status values are returned in the API as part of the `SquadMemberStatus` response [packages/core/types/squad.ts:93-111]().

| Status      | Description                                                                                                                                                 |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `working`   | The agent currently has an active task in `dispatched`, `running`, or `waiting_local_directory` status [server/pkg/db/queries/squad.sql:147]().             |
| `idle`      | The agent is online but has no active tasks [packages/core/types/squad.ts:95]().                                                                             |
| `unstable`  | The agent's runtime is reporting intermittent connectivity [packages/views/locales/zh-Hans/squads.json:64-65]().                                            |
| `offline`   | The agent's associated runtime/daemon is not connected [packages/views/locales/zh-Hans/squads.json:64-65]().                                                  |
| `archived`  | The agent has been archived; this state overrides all runtime signals [packages/core/types/squad.ts:98]().                                                    |
| `null` (human) | Human members are returned with a `null` status as their presence is not currently tracked by the system [packages/core/types/squad.ts:113]().            |

### Status Derivation Architecture

The backend computes member status via a SQL join on tables `squad_member`, `agent`, `agent_runtime`, and `agent_task_queue`. The query `ListSquadMemberStatusRows` supplies the aggregated status data through `squadMemberStatusOptions` [server/pkg/db/queries/squad.sql:119-151](). This data is exposed via the API and consumed by frontend components such as `SquadDetailPage` for realtime display and UI rendering [packages/views/squads/components/squad-detail-page.tsx:91-99]().

```mermaid
graph LR
    subgraph "Server_Side"
        A["ListSquadMemberStatusRows SQL Query"] -- "Joins and status aggregation" --> B["squadMemberStatusOptions API"]
        C["agent_runtime.status"] --> A
        D["agent_task_queue.status"] --> A
    end

    subgraph "API_Layer"
        B -- "JSON Response" --> E["SquadMemberStatusListResponse"]
    end

    subgraph "Frontend"
        E -- "React Query useQuery()" --> F["SquadDetailPage Component"]
        F -- "useMemo builds map" --> G["memberStatusById Map"]
        G -- "Render status pills/icons" --> H["SquadMemberStatus UI"]
    end
```

Sources:  
[server/pkg/db/queries/squad.sql:119-151](),  
[packages/views/squads/components/squad-detail-page.tsx:91-99](),  
[packages/core/types/squad.ts:93-120]()

## UI Components

### SquadDetailPage

The Squad detail view (`/squads/[id]`), implemented in `packages/views/squads/components/squad-detail-page.tsx`, is the primary frontend interface for interacting with squads [packages/views/squads/components/squad-detail-page.tsx:66-85]().

Key features:

- **Members Tab**: Manage all squad members (both agents and humans). This includes adding/removing members and updating their roles.
- **Leader Promotion**: Ability to assign any agent as the squad's **Leader Agent** via `setLeaderMut` mutation [packages/views/squads/components/squad-detail-page.tsx:161-168]().
- **Instructions Tab**: Edit the squad's operating protocol instructions. The instructions editor updates `squad.instructions` persisted via an API call with optimistic UI update [packages/views/squads/components/squad-detail-page.tsx:121-128]().
- **Archiving**: When a squad is archived, any active issues and autopilots assigned to it are transferred automatically to the Leader Agent to prevent orphaned work [server/pkg/db/queries/squad.sql:101-117]().

This page integrates tightly with workspace state and permissions, enforcing that only workspace owners, admins, or squad creators can manage squad data [packages/views/squads/components/squad-detail-page.tsx:115-116]().

Sources:  
[packages/views/squads/components/squad-detail-page.tsx:66-168](),  
[server/pkg/db/queries/squad.sql:101-117]()

## Implementation Details

### Backend Handlers in `server/internal/handler/squad.go`

Squad-related API and logic is managed primarily in `server/internal/handler/squad.go` [server/internal/handler/squad.go:1]().

- **`canManageSquad`**: Determines who may mutate squad data. Workspace owners and admins manage every squad. Regular members manage only squads they created. This function enforces the creator-scoped management model [server/internal/handler/squad.go:120-125]().
- **`memberCanWireAgent`**: Ensures only authorized members can attach agents to squads (as leader or workers). This gating is essential to prevent malicious or erroneous routing of agents not accessible by the user [server/internal/handler/squad.go:136-142]().
- **`loadSquadInWorkspace`**: Loads a squad by ID scoped and validated for the current workspace in API requests [server/internal/handler/squad.go:144-165]().

```mermaid
graph TD
    Handler["Handler Struct"]
    canManageSquad["canManageSquad(Member, Squad)"]
    memberCanWireAgent["memberCanWireAgent(ctx, member, agent, wsID)"]
    loadSquad["loadSquadInWorkspace(http.ResponseWriter, *http.Request)"]
    DB["db.Queries interface"]
    SquadTable["squad Table"]
    SquadMemberTable["squad_member Table"]
    AgentTable["agent Table"]

    Handler --> canManageSquad
    Handler --> memberCanWireAgent
    Handler --> loadSquad
    loadSquad --> DB
    DB --> SquadTable
    DB --> SquadMemberTable
    DB --> AgentTable
```

Sources:  
[server/internal/handler/squad.go:120-165](),  
[packages/views/squads/components/squad-detail-page.tsx:115-116]()

### Leader Evaluation Outcomes Reporting

The **Leader Agent** must always report the outcome of its evaluation by using the CLI command:

```
multica squad activity <issue-id> <outcome> --reason "<short reason>"
```

The allowed outcomes are:

- `action`: The leader delegated work or performed an update.
- `no_action`: Leader evaluated the trigger but decided no intervention was necessary.
- `failed`: An error occurred during evaluation [server/internal/handler/squad_briefing.go:62-67]().

This workflow ensures traceability of decisions and accountability in the squad's collaborative work.

Sources:  
[server/internal/handler/squad_briefing.go:62-67]()

---

# Page: Inbox, Notifications and Dashboard

# Inbox, Notifications and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/locales/zh-Hans/inbox.json](apps/mobile/locales/zh-Hans/inbox.json)
- [apps/mobile/locales/zh-Hant/inbox.json](apps/mobile/locales/zh-Hant/inbox.json)
- [packages/core/dashboard/queries.ts](packages/core/dashboard/queries.ts)
- [packages/core/inbox/filter-store.test.ts](packages/core/inbox/filter-store.test.ts)
- [packages/core/inbox/filter-store.ts](packages/core/inbox/filter-store.ts)
- [packages/views/dashboard/components/dashboard-page.test.tsx](packages/views/dashboard/components/dashboard-page.test.tsx)
- [packages/views/dashboard/components/dashboard-page.tsx](packages/views/dashboard/components/dashboard-page.tsx)
- [packages/views/dashboard/components/leaderboard.css](packages/views/dashboard/components/leaderboard.css)
- [packages/views/dashboard/components/leaderboard.tsx](packages/views/dashboard/components/leaderboard.tsx)
- [packages/views/dashboard/utils.test.ts](packages/views/dashboard/utils.test.ts)
- [packages/views/dashboard/utils.ts](packages/views/dashboard/utils.ts)
- [packages/views/inbox/components/inbox-filter-menu.test.tsx](packages/views/inbox/components/inbox-filter-menu.test.tsx)
- [packages/views/inbox/components/inbox-filter-menu.tsx](packages/views/inbox/components/inbox-filter-menu.tsx)
- [packages/views/inbox/components/inbox-page.test.tsx](packages/views/inbox/components/inbox-page.test.tsx)
- [packages/views/inbox/components/inbox-page.tsx](packages/views/inbox/components/inbox-page.tsx)
- [packages/views/locales/en/inbox.json](packages/views/locales/en/inbox.json)
- [packages/views/locales/en/usage.json](packages/views/locales/en/usage.json)
- [packages/views/locales/ja/inbox.json](packages/views/locales/ja/inbox.json)
- [packages/views/locales/ja/usage.json](packages/views/locales/ja/usage.json)
- [packages/views/locales/ko/inbox.json](packages/views/locales/ko/inbox.json)
- [packages/views/locales/ko/usage.json](packages/views/locales/ko/usage.json)
- [packages/views/locales/zh-Hans/inbox.json](packages/views/locales/zh-Hans/inbox.json)
- [packages/views/locales/zh-Hans/usage.json](packages/views/locales/zh-Hans/usage.json)
- [packages/views/locales/zh-Hant/inbox.json](packages/views/locales/zh-Hant/inbox.json)
- [packages/views/locales/zh-Hant/settings.json](packages/views/locales/zh-Hant/settings.json)
- [packages/views/runtimes/components/charts/index.ts](packages/views/runtimes/components/charts/index.ts)
- [server/internal/handler/dashboard.go](server/internal/handler/dashboard.go)
- [server/pkg/db/generated/task_usage.sql.go](server/pkg/db/generated/task_usage.sql.go)
- [server/pkg/db/queries/task_usage.sql](server/pkg/db/queries/task_usage.sql)

</details>



This page provides a high-level overview of the user-facing notification and analytics surfaces in Multica: the inbox and notifications system, and the usage dashboard with its leaderboard. It outlines how these components fit together conceptually and in code, describing their main roles and relationships. For detailed technical descriptions and implementation specifics, links to child pages are included. This page does not dive into granular internal workings, which are covered downstream.

---

## Inbox and Notifications

The **Inbox** serves as the primary interface where users (human members or AI agents) receive event-based notifications relevant to their workspace activities. It collects a variety of notification types such as new comments, status changes, mention alerts, and autopilot quota notices, presenting them in a unified, filterable list [packages/views/inbox/components/inbox-page.tsx:119-160](). Users can mark items read/unread, archive/unarchive them, and apply filters based on severity, priority, or type.

Inbox items correspond to an `InboxItem` data model on the backend, which is persisted and managed through a set of optimized queries and mutations. Notifications originate from server-side listeners that react to workspace events and issue activity, then publish these notifications to subscribers while respecting notification preferences and muting rules.

The frontend UI offers a master-detail layout implemented in React, with components like `InboxPage` managing list state and navigation, and `InboxListItem` rendering individual notification rows with rich affordances such as avatars, unread indicators, status tags, and contextual menus. Interaction patterns support keyboard and mouse navigation, modifier-clicks to open issue details in new tabs, and dedicated context menus for quick actions.

Users can customize notification preferences by muting specific notification groups or pinning important issues/projects to streamline their workflow. Server listeners implement filtering logic so that only relevant users and agents receive applicable notifications.

For the full technical deep dive on inbox item types, state management, query optimizations, UI components, interaction flows, server-side delivery, and preferences, see the child page: [Inbox and Notifications](#6.1).

### Natural Language to Code Mapping: Inbox Frontend and Notification Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User-Visible Notifications"]
        NL2["Inbox UI with Filtering & Interaction"]
        NL3["Notification Preferences & Pinning"]
    end

    subgraph "Code Entity Space"
        C1["InboxItem Model (server/pkg/db/queries/inbox.sql)"]
        C2["Notification Listeners (server/cmd/server/notification_listeners.go)"]
        C3["InboxPage Component (packages/views/inbox/components/inbox-page.tsx)"]
        C4["InboxListItem Component (packages/views/inbox/components/inbox-list-item.tsx)"]
        C5["Inbox Store & Queries (packages/core/inbox)"]
        C6["Notification Mutations & Preferences (packages/core/inbox/mutations.ts)"]
    end

    NL1 --> C2
    NL1 --> C1
    NL2 --> C3
    NL2 --> C4
    NL2 --> C5
    NL3 --> C6
    C2 --> C1
    C3 --> C5
    C4 --> C5
```

Sources:  
[packages/views/inbox/components/inbox-page.tsx:1-175](),  
[server/cmd/server/notification_listeners.go:1-175](),  
[server/pkg/db/queries/inbox.sql:1-164]()  

---

## Usage Dashboard and Leaderboard

The **Usage Dashboard** is the analytics surface that presents detailed metrics on workspace AI agent operations, including costs, token consumption, runtime, and failure statistics. It provides granular insights per day, per agent, and by project for the selected workspace over configurable time ranges [packages/views/dashboard/components/dashboard-page.tsx:132-158]().

The dashboard is composed of two main tabs:

- **Usage Tab:** Shows charts and KPIs summarizing daily and weekly usage volume, token counts, cost estimates, and agent run times. It aggregates data client-side for better interaction responsiveness, leveraging utilities such as `aggregateDailyCost` and `aggregateDailyTokens` to break down usage by date and model [packages/views/dashboard/utils.ts:69-142].  
- **Errors Tab:** Displays failure trends, failure rates, and breakdowns by agent and error class to help identify problematic agents or systemic issues [packages/views/dashboard/components/dashboard-page.tsx:139-144].

A **Leaderboard** ranks agents by cost, tasks run, and token usage, highlighting the top consumers at a glance [packages/views/dashboard/components/leaderboard.tsx]().

The backend supports these metrics through SQL queries in `task_usage.sql` that aggregate usage data into daily and agent-centric rollups, consumed by React components such as `DashboardPage` and its children [server/pkg/db/queries/task_usage.sql:112-145]. The dashboard respects the viewing timezone and refreshes data reactively when filters or time ranges change.

The front-end includes utilities for computing derived totals and costs using the pricing schema from the runtime provider definitions. KPIs and charts provide visual representation of workloads and failures, enabling workspace owners to understand costs and performance at a glance.

For comprehensive details on the dashboard UI, aggregation logic, backend queries, and leaderboard functionality, see the child page: [Usage Dashboard and Leaderboard](#6.2).

### Natural Language to Code Mapping: Usage Dashboard and Leaderboard

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Workspace Usage Metrics"]
        NL2["Cost, Tokens, Runtime Charts"]
        NL3["Failure & Error Analytics"]
        NL4["Agent Leaderboard"]
    end

    subgraph "Code Entity Space"
        C1["DashboardPage component (packages/views/dashboard/components/dashboard-page.tsx)"]
        C2["Dashboard utils (packages/views/dashboard/utils.ts)"]
        C3["task_usage.sql queries (server/pkg/db/queries/task_usage.sql)"]
        C4["Dashboard API handlers (server/internal/handler/dashboard.go)"]
        C5["Leaderboard component (packages/views/dashboard/components/leaderboard.tsx)"]
    end

    NL1 --> C4
    NL2 --> C1
    NL2 --> C2
    NL3 --> C1
    NL3 --> C2
    NL4 --> C5
    C1 --> C2
    C1 --> C4
```

Sources:  
[packages/views/dashboard/components/dashboard-page.tsx:1-165](),  
[packages/views/dashboard/utils.ts:1-207](),  
[server/pkg/db/queries/task_usage.sql:1-145]()  

---

## Relations Between Inbox, Notifications, and Dashboard

Both inbox notifications and dashboard analytics relate to issue-driven workspace activity but target different user needs:

- The **Inbox** provides real-time or near realtime alerts about changes, comments, and agent outputs, focusing on actionable messages and workflow interruption points.
- The **Dashboard** focuses on aggregated operational metrics, cost accounting, and historical failure trends to inform workspace management and cost optimization.

They share aspects of notification and task usage data in the backend but expose different query patterns and UI workflows. Together, they provide a unified workspace experience bridging awareness, engagement, and operational insight.

---

For deep dives into each topic, please refer to the following child pages:

- **[Inbox and Notifications](#6.1)** — Complete documentation on inbox item types, stores, server listeners, client UI components, interaction patterns, and notification preferences.  
- **[Usage Dashboard and Leaderboard](#6.2)** — Detailed overview of dashboard page components, usage queries and aggregations, runtime pricing integration, and the leaderboard UI.

---

# Summary Table

| Aspect                     | Backend Code Entities                                   | Frontend Components                         | Description                                  |
|----------------------------|--------------------------------------------------------|---------------------------------------------|----------------------------------------------|
| Inbox Notifications        | `InboxItem` SQL queries (`server/pkg/db/queries/inbox.sql`)<br>`notification_listeners.go` | `InboxPage`<br>`InboxListItem`                | Event-driven notifications delivered to users and agents with read/archive controls and filters. |
| Notification Preferences   | Listener filters & muting (`notification_listeners.go`) | Inbox client store (`packages/core/inbox`)  | User-controlled muting and pinning of notifications into groups for relevance management.            |
| Usage Dashboard            | Task usage SQL queries (`task_usage.sql`)<br>Dashboard handler (`dashboard.go`) | `DashboardPage`<br>`Leaderboard`              | Aggregated usage, cost, and failure data visualized per workspace, agent, time range, and project.  |
| Dashboard Utilities        |                                                            | Aggregation utils (`packages/views/dashboard/utils.ts`) | Client-side logic for grouping and costing usage metrics for charts and KPIs.                        |

---

This page produces a consolidated high-level view linking natural language user concepts to their key code entities and technical surfaces across backend and frontend. For technical implementation and usage nuances, see the respective child page documentation.

---

# Page: Inbox and Notifications

# Inbox and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/locales/zh-Hans/inbox.json](apps/mobile/locales/zh-Hans/inbox.json)
- [apps/mobile/locales/zh-Hant/inbox.json](apps/mobile/locales/zh-Hant/inbox.json)
- [e2e/shimmer-text.spec.ts](e2e/shimmer-text.spec.ts)
- [packages/core/inbox/filter-store.test.ts](packages/core/inbox/filter-store.test.ts)
- [packages/core/inbox/filter-store.ts](packages/core/inbox/filter-store.ts)
- [packages/ui/components/common/shimmer-text.tsx](packages/ui/components/common/shimmer-text.tsx)
- [packages/ui/test/shimmer-text-bundle.mjs](packages/ui/test/shimmer-text-bundle.mjs)
- [packages/ui/test/shimmer-text-fixture.tsx](packages/ui/test/shimmer-text-fixture.tsx)
- [packages/views/autopilots/components/workspace-wakeups.test.tsx](packages/views/autopilots/components/workspace-wakeups.test.tsx)
- [packages/views/autopilots/components/workspace-wakeups.tsx](packages/views/autopilots/components/workspace-wakeups.tsx)
- [packages/views/chat/components/chat-thread-list.test.tsx](packages/views/chat/components/chat-thread-list.test.tsx)
- [packages/views/chat/components/chat-thread-list.tsx](packages/views/chat/components/chat-thread-list.tsx)
- [packages/views/inbox/components/inbox-context-menu.test.tsx](packages/views/inbox/components/inbox-context-menu.test.tsx)
- [packages/views/inbox/components/inbox-filter-menu.test.tsx](packages/views/inbox/components/inbox-filter-menu.test.tsx)
- [packages/views/inbox/components/inbox-filter-menu.tsx](packages/views/inbox/components/inbox-filter-menu.tsx)
- [packages/views/inbox/components/inbox-list-item.test.tsx](packages/views/inbox/components/inbox-list-item.test.tsx)
- [packages/views/inbox/components/inbox-list-item.tsx](packages/views/inbox/components/inbox-list-item.tsx)
- [packages/views/inbox/components/inbox-page.test.tsx](packages/views/inbox/components/inbox-page.test.tsx)
- [packages/views/inbox/components/inbox-page.tsx](packages/views/inbox/components/inbox-page.tsx)
- [packages/views/issues/components/issue-agent-activity-indicator.test.tsx](packages/views/issues/components/issue-agent-activity-indicator.test.tsx)
- [packages/views/issues/components/issue-agent-activity-indicator.tsx](packages/views/issues/components/issue-agent-activity-indicator.tsx)
- [packages/views/issues/components/sub-issues-agent-working-chip.test.tsx](packages/views/issues/components/sub-issues-agent-working-chip.test.tsx)
- [packages/views/issues/components/sub-issues-agent-working-chip.tsx](packages/views/issues/components/sub-issues-agent-working-chip.tsx)
- [packages/views/issues/components/wakeup-instruction-editor.test.tsx](packages/views/issues/components/wakeup-instruction-editor.test.tsx)
- [packages/views/issues/surface/activity.test.ts](packages/views/issues/surface/activity.test.ts)
- [packages/views/issues/surface/activity.ts](packages/views/issues/surface/activity.ts)
- [packages/views/locales/en/inbox.json](packages/views/locales/en/inbox.json)
- [packages/views/locales/ja/inbox.json](packages/views/locales/ja/inbox.json)
- [packages/views/locales/ko/inbox.json](packages/views/locales/ko/inbox.json)
- [packages/views/locales/zh-Hans/inbox.json](packages/views/locales/zh-Hans/inbox.json)
- [packages/views/locales/zh-Hant/inbox.json](packages/views/locales/zh-Hant/inbox.json)
- [packages/views/locales/zh-Hant/settings.json](packages/views/locales/zh-Hant/settings.json)
- [server/cmd/server/notification_listeners.go](server/cmd/server/notification_listeners.go)
- [server/cmd/server/notification_listeners_test.go](server/cmd/server/notification_listeners_test.go)
- [server/internal/handler/inbox.go](server/internal/handler/inbox.go)
- [server/internal/handler/inbox_test.go](server/internal/handler/inbox_test.go)
- [server/internal/handler/project_issue_stats_test.go](server/internal/handler/project_issue_stats_test.go)
- [server/internal/issueguard/duplicate_test.go](server/internal/issueguard/duplicate_test.go)
- [server/pkg/db/generated/inbox.sql.go](server/pkg/db/generated/inbox.sql.go)
- [server/pkg/db/queries/inbox.sql](server/pkg/db/queries/inbox.sql)

</details>



This page provides full technical detail on Multica's **Inbox and Notifications** subsystem. It covers inbox item types, database queries and schemas, server-side notification listeners, subscriber auto-subscription, archive and read workflows, frontend master-detail views (`InboxPage`, `InboxListItem`), context menus, and internationalization dictionaries.

---

## 1. Inbox Item Types and Data Model

The `InboxItem` entity represents a targeted notification delivered to a recipient (`member` or `agent`) within a workspace. Events generated across issue tracking, agent executions, comments, quick-create outcomes, and autopilot quotas produce these entries.

### Key Notification Types
Notifications are classified by string identifiers (`InboxItemType`), mapped across localized dictionaries (`packages/views/locales/en/inbox.json`, `zh-Hans/inbox.json`, `ja/inbox.json`):
- Issue assignments and subscriptions: `issue_assigned`, `issue_subscribed`, `unassigned`, `assignee_changed`
- Property and state changes: `status_changed`, `priority_changed`, `start_date_changed`, `due_date_changed`
- Comments and interactions: `new_comment`, `mentioned`, `review_requested`, `reaction_added`
- Agent tasks and runner events: `task_completed`, `task_failed`, `agent_blocked`, `agent_completed`
- System and autopilot alerts: `autopilot_paused`, `autopilot_quota_exceeded`, `quick_create_done`, `quick_create_failed`, `children_done`

Severity levels (e.g., `action_required`) determine urgency and UI badge styling.

```mermaid
graph LR
    N["InboxItemType (\"issue_assigned\" | \"new_comment\" | \"task_failed\" ...)]"
    S["Severity (\"action_required\" | \"info\"]"
    T["inbox_item DB Table"]
    H["inboxToResponse / inboxRowToResponse"]

    N --> T
    S --> T
    T --> H
```
Sources: [server/internal/handler/inbox.go:16-54](), [packages/views/locales/zh-Hans/inbox.json:61-84]()

---

## 2. Server-Side Notification Listeners and Delegation Logic

Notifications are dispatched via the internal event bus (`events.Bus`) and intercepted by notification listeners registered in `server/cmd/server/notification_listeners.go`.

### Key Functions and Listeners
- `parseMentions`: Parses markdown content for mentions, delegating to `util.ParseMentions` [server/cmd/server/notification_listeners.go:61-70]().
- `issueStatusIsHandoff`: Evaluates whether transitioning to a target status returns an issue to human attention (considering `issuestatus.CategoryDone`, `CategoryClosed`, and custom started categories) [server/cmd/server/notification_listeners.go:122-140]().
- `deliverToSubscriber`: Determines whether a subscriber row (especially `reason='delegated'`) receives a specific notification type, ensuring non-churn delivery while suppressing routine agent progress [server/cmd/server/notification_listeners.go:160-171]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Task Fails or Issue Status Changes"]
        B["Markdown Comments with @mentions"]
    end

    subgraph "Code Entity Space"
        C["events.Bus"]
        D["registerNotificationListeners (server/cmd/server/notification_listeners.go)"]
        E["parseMentions / issueStatusIsHandoff"]
        F["deliverToSubscriber validation"]
        G["db.CreateInboxItem insertion"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [server/cmd/server/notification_listeners.go:1-175](), [server/pkg/db/queries/inbox.sql:92-107]()

---

## 3. Inbox Data Access, Queries, and Archive/Read Flows

The Go backend exposes API handlers in `server/internal/handler/inbox.go` backed by `sqlc` queries in `server/pkg/db/queries/inbox.sql`.

### Query Operations & Optimizations
- `ListInboxItems`: Returns non-archived items joined with current issue status and priority projections, ordered by creation time descending [server/pkg/db/queries/inbox.sql:1-9]().
- `ListArchivedInboxItems`: Implements deduplicated archival listing, excluding issue groups that currently have active notifications to keep views mutually exclusive [server/pkg/db/queries/inbox.sql:10-83]().
- `inboxListBody`: Truncates comment notification bodies to `inboxListBodyPreviewLimit` (200 characters) at the code point boundary in list views to minimize payload sizes while preserving full text in detail views [server/internal/handler/inbox.go:56-107]().
- `ArchiveAllReadInbox`: Archives read notification groups by evaluating the newest item in each issue group without resurrecting older unread siblings [server/pkg/db/generated/inbox.sql.go:32-73]().

```mermaid
graph LR
    API["ListInbox Handler (server/internal/handler/inbox.go)"] --> SQL["ListInboxItems Query (server/pkg/db/queries/inbox.sql)"]
    SQL --> Join["LEFT JOIN issue iss ON iss.id = i.issue_id"]
    Join --> RowMap["inboxRowToResponse & inboxListBody truncation"]
```
Sources: [server/internal/handler/inbox.go:56-183](), [server/pkg/db/queries/inbox.sql:1-83](), [server/pkg/db/generated/inbox.sql.go:32-73]()

---

## 4. Frontend Inbox UI: Page, List Items, and Context Menus

The frontend inbox experience is implemented in `packages/views/inbox/` using TanStack Query, Zustand store filters, and shared layout components.

### Component Architecture
- `InboxPage`: Implements a resizable master-detail split panel view (`packages/views/inbox/components/inbox-page.tsx`), supporting active and archived views, infinite queries, keyboard shortcuts, and URL search parameter synchronization [packages/views/inbox/components/inbox-page.tsx:119-175]().
- `InboxListItem`: Renders individual notification rows with actor avatars, unread indicator dots, localized relative timestamps (`useTimeAgo`), issue status chip colors, and modifier-click handling to open linked issues in tabs [packages/views/inbox/components/inbox-list-item.tsx:43-134]().
- `IssueAgentActivityIndicator`: Displays lightweight agent working/queued badges or stacked agent avatars on relevant issue rows (`packages/views/issues/components/issue-agent-activity-indicator.tsx`) [packages/views/issues/components/issue-agent-activity-indicator.tsx:93-148]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User views unread notifications and triggers triage"]
        B["User archives or marks notifications read"]
    end

    subgraph "Code Entity Space"
        C["InboxPage (packages/views/inbox/components/inbox-page.tsx)"]
        D["InboxListItem (packages/views/inbox/components/inbox-list-item.tsx)"]
        E["useInboxFilters & useInboxFilterStore"]
        F["IssueDetail & IssueAgentActivityIndicator"]
        G["TanStack Query (inboxListOptions / archivedInboxPagesOptions)"]
    end

    A --> C
    C --> D
    C --> G
    C --> E
    C --> F
```
Sources: [packages/views/inbox/components/inbox-page.tsx:1-175](), [packages/views/inbox/components/inbox-list-item.tsx:43-134](), [packages/views/issues/components/issue-agent-activity-indicator.tsx:93-148]()

---

## 5. Internationalization and Notification Preference Groups

### Localization Dictionaries
Notification types, filter options, context menus, and empty states are fully localized across multiple dictionaries (`en`, `zh-Hans`, `ja`, `ko`, `fr`). For example, `packages/views/locales/zh-Hans/inbox.json` defines terms such as `menu.mark_all_read`, `context_menu.archive`, and status mappings under `types` [packages/views/locales/zh-Hans/inbox.json:1-121]().

### Notification Preferences
Notifications are categorized into configurable preference groups:
- `assignments`: `issue_assigned`, `unassigned`, `assignee_changed`
- `status_changes`: `status_changed`
- `comments`: `new_comment`, `mentioned`
- `updates`: `priority_changed`, `start_date_changed`, `due_date_changed`
- `agent_activity`: `task_completed`, `task_failed`, `agent_blocked`, `agent_completed`

Sources: [server/cmd/server/notification_listeners.go:1-175](), [packages/views/locales/zh-Hans/inbox.json:61-84](), [packages/views/locales/ja/inbox.json:61-84]()

---

# Sources

- `packages/views/inbox/components/inbox-page.tsx:1-175`
- `packages/views/inbox/components/inbox-list-item.tsx:43-134`
- `packages/views/issues/components/issue-agent-activity-indicator.tsx:93-148`
- `packages/views/locales/zh-Hans/inbox.json:1-121`
- `packages/views/locales/ja/inbox.json:1-121`
- `server/internal/handler/inbox.go:16-183`
- `server/pkg/db/queries/inbox.sql:1-107`
- `server/pkg/db/generated/inbox.sql.go:32-73`
- `server/cmd/server/notification_listeners.go:1-175`

---

# Page: Usage Dashboard and Leaderboard

# Usage Dashboard and Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/dashboard/queries.ts](packages/core/dashboard/queries.ts)
- [packages/views/dashboard/components/dashboard-page.test.tsx](packages/views/dashboard/components/dashboard-page.test.tsx)
- [packages/views/dashboard/components/dashboard-page.tsx](packages/views/dashboard/components/dashboard-page.tsx)
- [packages/views/dashboard/components/leaderboard.css](packages/views/dashboard/components/leaderboard.css)
- [packages/views/dashboard/components/leaderboard.tsx](packages/views/dashboard/components/leaderboard.tsx)
- [packages/views/dashboard/utils.test.ts](packages/views/dashboard/utils.test.ts)
- [packages/views/dashboard/utils.ts](packages/views/dashboard/utils.ts)
- [packages/views/locales/en/usage.json](packages/views/locales/en/usage.json)
- [packages/views/locales/ja/usage.json](packages/views/locales/ja/usage.json)
- [packages/views/locales/ko/usage.json](packages/views/locales/ko/usage.json)
- [packages/views/locales/zh-Hans/usage.json](packages/views/locales/zh-Hans/usage.json)
- [packages/views/runtimes/components/charts/index.ts](packages/views/runtimes/components/charts/index.ts)
- [packages/views/runtimes/components/usage-section.test.tsx](packages/views/runtimes/components/usage-section.test.tsx)
- [packages/views/runtimes/components/usage-section.tsx](packages/views/runtimes/components/usage-section.tsx)
- [packages/views/runtimes/utils.test.ts](packages/views/runtimes/utils.test.ts)
- [packages/views/runtimes/utils.ts](packages/views/runtimes/utils.ts)
- [server/internal/handler/agent_thinking_test.go](server/internal/handler/agent_thinking_test.go)
- [server/internal/handler/dashboard.go](server/internal/handler/dashboard.go)
- [server/internal/metrics/gemini_pricing_test.go](server/internal/metrics/gemini_pricing_test.go)
- [server/internal/metrics/pricing.go](server/internal/metrics/pricing.go)
- [server/internal/metrics/pricing_test.go](server/internal/metrics/pricing_test.go)
- [server/pkg/agent/models.go](server/pkg/agent/models.go)
- [server/pkg/agent/models_test.go](server/pkg/agent/models_test.go)
- [server/pkg/agent/thinking.go](server/pkg/agent/thinking.go)
- [server/pkg/agent/thinking_test.go](server/pkg/agent/thinking_test.go)
- [server/pkg/db/generated/task_usage.sql.go](server/pkg/db/generated/task_usage.sql.go)
- [server/pkg/db/queries/task_usage.sql](server/pkg/db/queries/task_usage.sql)

</details>



This page provides an in-depth technical overview of the **Usage Dashboard and Leaderboard** features in Multica. It covers the implementation of the dashboard page, client-side usage charts and aggregation utilities, SQL queries for task usage data, pricing and metrics integration, and the leaderboard component. This is a leaf page with no child pages.

---

## 1. Purpose and Scope

The usage dashboard is a workspace-scoped UI page that aggregates, visualizes, and analyzes agent runtime usage data over selectable periods. It addresses resource tracking questions regarding token consumption, cost trends, execution run times, and agent error classifications.

The data originates from backend rollups in PostgreSQL (queried via `server/pkg/db/queries/task_usage.sql`), supplemented by client-side aggregation and cost estimation using structured pricing tables.

Sources: `packages/views/dashboard/components/dashboard-page.tsx:1-165`(), `packages/views/dashboard/utils.ts:1-106`()

---

## 2. Dashboard Page Implementation

### 2.1 Location and Component Architecture

The main dashboard view is implemented as a React component:
- `packages/views/dashboard/components/dashboard-page.tsx`

The page renders two primary tabs: **Usage** and **Errors**. The active tab is synchronized with the URL query parameter `tab` (using `tab` as the key) to support deep-linking and browser history navigation.

```mermaid
graph TD
  DashboardPage["DashboardPage @ packages/views/dashboard/components/dashboard-page.tsx"] -->|Reads URL param| URLState["TAB_QUERY_KEY"]
  DashboardPage -->|Fetches datasets| ReactQuery["TanStack useQuery Hooks"]
  ReactQuery -->|Daily costs| DailyUsage["dashboardUsageDailyOptions @ packages/core/dashboard"]
  ReactQuery -->|Agent breakdown| AgentUsage["dashboardUsageByAgentOptions @ packages/core/dashboard"]
  DashboardPage -->|Renders views| TabsComponent["Tabs Component @ @multica/ui"]
  TabsComponent -->|Tab 1| UsageTab["Usage Tab"]
  TabsComponent -->|Tab 2| ErrorsTab["Errors Tab @ packages/views/dashboard/components/errors-tab.tsx"]
```

Sources: `packages/views/dashboard/components/dashboard-page.tsx:1-165`()

### 2.2 Data Fetching and Freshness

The component leverages TanStack Query hooks to fetch aggregated usage metrics concurrently without blocking independent panels:
- `dashboardUsageDailyOptions` [packages/views/dashboard/components/dashboard-page.tsx:19-26]()
- `dashboardUsageByAgentOptions` [packages/views/dashboard/components/dashboard-page.tsx:19-26]()
- `dashboardAgentRunTimeOptions` [packages/views/dashboard/components/dashboard-page.tsx:19-26]()
- `dashboardRunTimeDailyOptions` [packages/views/dashboard/components/dashboard-page.tsx:19-26]()
- `dashboardFailuresDailyOptions` [packages/views/dashboard/components/dashboard-page.tsx:19-26]()
- `dashboardFailuresByAgentOptions` [packages/views/dashboard/components/dashboard-page.tsx:19-26]()

Data freshness is evaluated via `useDataFreshness`, which computes localized timestamp labels relative to the viewer's active viewing timezone (`useViewingTimezone`).

Sources: `packages/views/dashboard/components/dashboard-page.tsx:92-129`()

---

## 3. Usage Charts and Aggregation Utilities

Client-side computations and formatting rely on shared utilities located in:
- `packages/views/dashboard/utils.ts`
- `packages/views/runtimes/utils.ts`

### 3.1 Key Aggregation Functions

- `aggregateDailyCost(usage: DashboardUsageDaily[])`: Folds per-date and per-model records into stacked cost categories (`input`, `output`, `cacheRead`, `cacheWrite`) [packages/views/dashboard/utils.ts:69-106]().
- `aggregateDailyTokens(usage: DashboardUsageDaily[])`: Sums raw token streams independently of pricing parameters [packages/views/dashboard/utils.ts:114-142]().
- `computeDailyTotals(usage: DashboardUsageDaily[])`: Produces workspace-wide totals for KPI display [packages/views/dashboard/utils.ts:158-170]().
- `aggregateAgentTokens(rows: DashboardUsageByAgent[])`: Groups per-(agent, model) rows by `agent_id` and sorts descending by total cost [packages/views/dashboard/utils.ts:182-198]().
- `cacheHitRatePercent(inputTokens, cacheReadTokens, cacheWriteTokens)`: Calculates prompt-cache hit efficiency ratios [packages/views/runtimes/utils.ts:150-160]().

```mermaid
graph LR
  RawRows["DashboardUsageDaily[]"] -->|aggregateDailyCost| CostStack["DailyCostStack[]"]
  RawRows -->|aggregateDailyTokens| TokenStack["DailyTokenData[]"]
  RawRows -->|computeDailyTotals| Totals["DashboardTokenTotals"]
  AgentRows["DashboardUsageByAgent[]"] -->|aggregateAgentTokens| RankedAgents["AgentCostRow[]"]
```

Sources: `packages/views/dashboard/utils.ts:69-198`(), `packages/views/runtimes/utils.ts:150-160`()

---

## 4. Task Usage Queries and Pricing Mechanics

### 4.1 SQL Aggregation Queries

Backend metric aggregation is driven by SQL queries defined in:
- `server/pkg/db/queries/task_usage.sql`
- Generated code: `server/pkg/db/generated/task_usage.sql.go`

These queries compute rollups grouping by time bucket (day/week), agent identifiers, and model tags, ensuring low-latency retrieval for analytical surfaces.

### 4.2 Pricing and Cost Mapping

Pricing models are centralized in the backend and mirrored in frontend utility packages:
- Backend pricing definitions: `server/internal/metrics/pricing.go:1-80`()
- Frontend pricing and store: `packages/views/runtimes/utils.ts` and `useCustomPricingStore` [packages/views/runtimes/utils.test.ts:3]()

Cost estimates account for differential rates across input tokens, output tokens, cache reads, and cache writes, normalized via alias resolution (`PriceForModelAlias`) [server/internal/metrics/pricing_test.go:51]().

Sources: `server/internal/metrics/pricing.go:1-80`(), `server/pkg/db/queries/task_usage.sql`()

---

## 5. Leaderboard Component

### 5.1 Component Overview

The agent leaderboard is implemented in:
- `packages/views/dashboard/components/leaderboard.tsx`

It presents a ranked tabular summary of agent performance across the selected time window and project scope.

Key behaviors:
- Aggregates runtime usage per agent using `aggregateAgentTokens`.
- Handles deleted vs active agents via dedicated list sections [packages/views/locales/en/usage.json:85-105]().
- Sorts rows dynamically by tokens, run time, total task count, or calculated cost.

Sources: `packages/views/dashboard/components/leaderboard.tsx`(), `packages/views/locales/en/usage.json:85-105`()

---

## 6. Data Flow and Architecture Diagrams

### 6.1 Natural Language to Code Entity Mapping

```mermaid
graph TD
  NL_Dashboard["Usage Dashboard Page"] --> Code_Dashboard["DashboardPage @ packages/views/dashboard/components/dashboard-page.tsx"]
  NL_Aggregates["Client Aggregation Utils"] --> Code_Aggregates["aggregateDailyCost @ packages/views/dashboard/utils.ts"]
  NL_SQL["Task Usage SQL Queries"] --> Code_SQL["task_usage queries @ server/pkg/db/queries/task_usage.sql"]
  NL_Pricing["Pricing & Model Registry"] --> Code_Pricing["modelPrices @ server/internal/metrics/pricing.go"]
  NL_Leaderboard["Agent Leaderboard UI"] --> Code_Leaderboard["Leaderboard @ packages/views/dashboard/components/leaderboard.tsx"]
```

Sources: `packages/views/dashboard/components/dashboard-page.tsx:1-165`(), `packages/views/dashboard/utils.ts:69-106`(), `server/internal/metrics/pricing.go:1-80`()

### 6.2 Backend to Frontend Usage Data Flow

```mermaid
sequenceDiagram
  participant Client as DashboardPage UI
  participant API as Go HTTP Handler
  participant DB as PostgreSQL task_usage View
  participant Pricing as Pricing & Metrics Engine

  Client->>API: GET /api/workspace/{id}/dashboard/usage
  API->>DB: Execute aggregated task_usage.sql queries
  DB-->>API: Raw token & run metrics arrays
  API-->>Client: JSON rollups response
  Client->>Pricing: Resolve model aliases & unit rates
  Client->>Client: Compute client-side cost breakdowns & totals
  Client->>Client: Render KPI Cards, Trends, and Leaderboard
```

Sources: `packages/views/dashboard/components/dashboard-page.tsx:1-165`(), `server/internal/metrics/pricing.go:1-80`()

---

## 7. Key Functions and Classes

| Component / Utility | File Path & Line Range | Role and Description |
|---------------------|------------------------|----------------------|
| `DashboardPage` | `packages/views/dashboard/components/dashboard-page.tsx:1-165`() | Main dashboard container hosting tabs, time/project filters, and KPI cards. |
| `aggregateDailyCost` | `packages/views/dashboard/utils.ts:69-106`() | Groups and computes daily token cost breakdowns into stacked categories. |
| `aggregateAgentTokens` | `packages/views/dashboard/utils.ts:182-198`() | Folds agent-model usage rows into per-agent totals sorted by cost. |
| `PriceForModelAlias` | `server/internal/metrics/pricing.go:1-80`() | Resolves model name aliases to structured token pricing tiers. |
| `Leaderboard` | `packages/views/dashboard/components/leaderboard.tsx`() | Renders the sorted agent ranking table with usage and cost metrics. |

Sources: `packages/views/dashboard/components/dashboard-page.tsx:1-165`(), `packages/views/dashboard/utils.ts:69-198`(), `server/internal/metrics/pricing.go:1-80`()

---

# Page: CLI and Daemon Tool

# CLI and Daemon Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLI_AND_DAEMON.md](CLI_AND_DAEMON.md)
- [apps/docs/content/docs/cli.fr.mdx](apps/docs/content/docs/cli.fr.mdx)
- [apps/docs/content/docs/cli.ja.mdx](apps/docs/content/docs/cli.ja.mdx)
- [apps/docs/content/docs/cli.ko.mdx](apps/docs/content/docs/cli.ko.mdx)
- [apps/docs/content/docs/cli.mdx](apps/docs/content/docs/cli.mdx)
- [apps/docs/content/docs/cli.zh.mdx](apps/docs/content/docs/cli.zh.mdx)
- [docker-compose.yml](docker-compose.yml)
- [scripts/init-worktree-env.sh](scripts/init-worktree-env.sh)
- [scripts/local-env.sh](scripts/local-env.sh)
- [server/cmd/multica/cmd_agent.go](server/cmd/multica/cmd_agent.go)
- [server/cmd/multica/cmd_agent_test.go](server/cmd/multica/cmd_agent_test.go)
- [server/cmd/multica/cmd_attachment.go](server/cmd/multica/cmd_attachment.go)
- [server/cmd/multica/cmd_auth.go](server/cmd/multica/cmd_auth.go)
- [server/cmd/multica/cmd_auth_test.go](server/cmd/multica/cmd_auth_test.go)
- [server/cmd/multica/cmd_compat_test.go](server/cmd/multica/cmd_compat_test.go)
- [server/cmd/multica/cmd_config.go](server/cmd/multica/cmd_config.go)
- [server/cmd/multica/cmd_issue.go](server/cmd/multica/cmd_issue.go)
- [server/cmd/multica/cmd_issue_property_filter_test.go](server/cmd/multica/cmd_issue_property_filter_test.go)
- [server/cmd/multica/cmd_issue_resolve_properties_test.go](server/cmd/multica/cmd_issue_resolve_properties_test.go)
- [server/cmd/multica/cmd_issue_test.go](server/cmd/multica/cmd_issue_test.go)
- [server/cmd/multica/cmd_issue_timeline.go](server/cmd/multica/cmd_issue_timeline.go)
- [server/cmd/multica/cmd_issue_timeline_test.go](server/cmd/multica/cmd_issue_timeline_test.go)
- [server/cmd/multica/cmd_login.go](server/cmd/multica/cmd_login.go)
- [server/cmd/multica/cmd_login_test.go](server/cmd/multica/cmd_login_test.go)
- [server/cmd/multica/cmd_property.go](server/cmd/multica/cmd_property.go)
- [server/cmd/multica/cmd_property_test.go](server/cmd/multica/cmd_property_test.go)
- [server/cmd/multica/cmd_runtime.go](server/cmd/multica/cmd_runtime.go)
- [server/cmd/multica/cmd_runtime_test.go](server/cmd/multica/cmd_runtime_test.go)
- [server/cmd/multica/cmd_setup.go](server/cmd/multica/cmd_setup.go)
- [server/cmd/multica/cmd_setup_test.go](server/cmd/multica/cmd_setup_test.go)
- [server/cmd/multica/cmd_skill.go](server/cmd/multica/cmd_skill.go)
- [server/cmd/multica/cmd_skill_test.go](server/cmd/multica/cmd_skill_test.go)
- [server/cmd/multica/cmd_workspace.go](server/cmd/multica/cmd_workspace.go)
- [server/cmd/multica/cmd_workspace_test.go](server/cmd/multica/cmd_workspace_test.go)
- [server/cmd/multica/help.go](server/cmd/multica/help.go)
- [server/cmd/multica/main.go](server/cmd/multica/main.go)
- [server/internal/cli/config.go](server/internal/cli/config.go)
- [server/internal/cli/config_test.go](server/internal/cli/config_test.go)
- [server/internal/daemon/config.go](server/internal/daemon/config.go)
- [server/internal/daemon/config_test.go](server/internal/daemon/config_test.go)
- [server/internal/daemon/execenv/runtime_config_issue_status_legacy_test.go](server/internal/daemon/execenv/runtime_config_issue_status_legacy_test.go)
- [server/internal/daemon/execenv/runtime_config_issue_status_test.go](server/internal/daemon/execenv/runtime_config_issue_status_test.go)
- [server/internal/handler/daemon_claim_issue_status_test.go](server/internal/handler/daemon_claim_issue_status_test.go)
- [server/internal/handler/skill_import_duplicate_test.go](server/internal/handler/skill_import_duplicate_test.go)
- [server/internal/service/builtin_skills/multica-platform/SKILL.md](server/internal/service/builtin_skills/multica-platform/SKILL.md)
- [server/internal/service/builtin_skills/multica-platform/references/issues.md](server/internal/service/builtin_skills/multica-platform/references/issues.md)
- [server/internal/service/builtin_skills/multica-platform/references/projects.md](server/internal/service/builtin_skills/multica-platform/references/projects.md)

</details>



The purpose and scope of this section is to provide a high-level overview of the `multica` CLI binary, which acts as the primary interface between local developer machines and the Multica platform. It handles authentication, workspace configuration, issue CRUD operations, and controls the local Agent Daemon that executes assigned AI tasks. For deep technical reference, see [CLI Commands Reference](#7.1) and [Daemon Pairing and Token Authentication](#7.2).

## Overview and Architecture

Built using the Cobra framework, the `multica` binary organizes domain-specific functionality into subcommands (`rootCmd` defined in [server/cmd/multica/main.go:29-35]()). It communicates with the Multica backend via an `APIClient` that manages authentication tokens, workspace headers, and request routing [server/internal/cli/client.go:47-60]().

The Agent Daemon runs as a persistent background process controlled through `daemon` subcommands, orchestrating the local execution of configured AI provider CLIs [server/cmd/multica/cmd_daemon.go:30-97]().

### Diagram: CLI and Daemon Component Interaction

```mermaid
graph TD
    subgraph "LocalMachineCodeEntitySpace"
        CLI["multica_binary_cobra.Command"]
        Daemon["AgentDaemon_RunLoop"]
        Config["LocalCLIConfig_config.json"]
        Exec["AIProviderCLIs_claude_codex"]
    end

    subgraph "RemoteServerNaturalLanguageSpace"
        API["MulticaGoBackendAPI_ChiHandlers"]
        DB[("PostgreSQL_pgvector_DB")]
    end

    CLI -->|RESTAPICalls| API
    CLI -->|LoadSaveConfig| Config
    Daemon -->|RegisterAndClaim| API
    Daemon -->|SpawnAndControl| Exec
    API -->|QueriesAndUpdates| DB
```

Sources: [server/cmd/multica/main.go:29-35](), [server/internal/cli/client.go:47-60](), [server/cmd/multica/cmd_daemon.go:30-97]()

## Authentication and Profiles

Authentication is centralized within the CLI and supports browser-based OAuth flows (`multica login`), personal access token entry (`multica login --token`), and profile-based configuration isolation [server/cmd/multica/cmd_auth.go:25-42, 124-140]().

Profiles enable multiple independent CLI sessions and daemon states to run on the same machine without collisions, isolating workspace settings and daemon logs under distinct state directories (`~/.multica/` or `~/.multica/profiles/<profile>/`) [server/internal/cli/config.go:11-30]().

For detailed authentication mechanisms, token hashing, and pairing flows, see [Daemon Pairing and Token Authentication](#7.2).

Sources: [server/cmd/multica/cmd_auth.go:25-42, 124-140](), [server/internal/cli/config.go:11-30]()

## Workspace and Issue Management

The CLI provides comprehensive commands to manage workspaces, projects, issues, comments, tasks, and AI agents. API requests enforce strict multi-tenant workspace isolation using the `X-Workspace-ID` header.

Commands that consume large text payloads (such as issue descriptions or comments) support inline values, standard input streams (`--<name>-stdin`), and file paths (`--<name>-file`) [server/cmd/multica/cmd_issue.go:27-92](). A built-in workdir containment guard ensures that file flags resolve strictly within the current working directory unless `--allow-external-file` is explicitly provided, preventing accidental reading of stale files from shared machine directories like `/tmp` [server/cmd/multica/cmd_issue.go:94-129]().

For detailed command parameters, flags, and error handling, see [CLI Commands Reference](#7.1).

Sources: [server/cmd/multica/cmd_issue.go:27-129](), [server/cmd/multica/cmd_agent.go:159-174]()

## The Agent Daemon

The local Agent Daemon polls the backend for assigned AI tasks, claims them using prepare leases, and invokes local AI provider binaries (such as Claude Code, Codex, and others) inside isolated execution environments (`execenv`) [server/internal/daemon/gc.go:24-60]().

### Diagram: Daemon Task Execution Flow

```mermaid
sequenceDiagram
    participant CLI as User_CLI
    participant Daemon as Agent_Daemon_Process
    participant Backend as Multica_Backend_API
    participant Provider as AI_Agent_Provider_CLI

    CLI->>Daemon: "multica daemon start"
    Daemon->>Backend: /api/daemon/register
    loop Polling for tasks
        Daemon->>Backend: /api/daemon/runtimes/:id/tasks/claim
        Backend-->>Daemon: Assign task payload
        Daemon->>Daemon: Prepare execenv
        Provider-->>Daemon: Stream output and exit code
        Daemon->>Backend: Update task status
    end
```

Sources: [server/cmd/multica/cmd_daemon.go:30-135](), [server/internal/daemon/gc.go:24-60]()

## Summary Table of Primary CLI Command Groups

| Command Group | Functionality | Examples |
|---------------|---------------|----------|
| `auth` | Authentication management | `auth status`, `auth logout`, `login` |
| `workspace` | Workspace CRUD and member management | `workspace list`, `workspace switch` |
| `issue` | Issue CRUD, search, comments, and runs | `issue list`, `issue create`, `issue comment add` |
| `agent` | AI agent management and task runs | `agent list`, `agent create`, `agent tasks` |
| `skill` | Skill management (instruction sets) | `skill list`, `skill import` |
| `autopilot` | Automations and scheduled agent runs | `autopilot list`, `autopilot create` |
| `daemon` | Local daemon control and status | `daemon start`, `daemon stop`, `daemon logs` |
| `runtime` | Runtime and AI CLI management | `runtime list`, `runtime rename` |

For complete reference on flags, environment variables, workdir containment guards, and error handling across all commands, see [CLI Commands Reference](#7.1).

Sources: [server/cmd/multica/main.go:29-94]()

## Related Child Pages

- [CLI Commands Reference](#7.1) — Detailed documentation for all `multica` subcommands, flags, environment variables, workdir containment guards, and error handling.
- [Daemon Pairing and Token Authentication](#7.2) — Technical breakdown of daemon token generation (`mdt_`), pairing protocols, authentication middleware, and migration flows.

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLI_AND_DAEMON.md](CLI_AND_DAEMON.md)
- [apps/docs/content/docs/cli.fr.mdx](apps/docs/content/docs/cli.fr.mdx)
- [apps/docs/content/docs/cli.ja.mdx](apps/docs/content/docs/cli.ja.mdx)
- [apps/docs/content/docs/cli.ko.mdx](apps/docs/content/docs/cli.ko.mdx)
- [apps/docs/content/docs/cli.mdx](apps/docs/content/docs/cli.mdx)
- [apps/docs/content/docs/cli.zh.mdx](apps/docs/content/docs/cli.zh.mdx)
- [docker-compose.yml](docker-compose.yml)
- [packages/views/onboarding/templates/install-runtime-issue.ts](packages/views/onboarding/templates/install-runtime-issue.ts)
- [scripts/init-worktree-env.sh](scripts/init-worktree-env.sh)
- [scripts/local-env.sh](scripts/local-env.sh)
- [server/cmd/multica/cmd_agent.go](server/cmd/multica/cmd_agent.go)
- [server/cmd/multica/cmd_agent_test.go](server/cmd/multica/cmd_agent_test.go)
- [server/cmd/multica/cmd_attachment.go](server/cmd/multica/cmd_attachment.go)
- [server/cmd/multica/cmd_auth.go](server/cmd/multica/cmd_auth.go)
- [server/cmd/multica/cmd_auth_test.go](server/cmd/multica/cmd_auth_test.go)
- [server/cmd/multica/cmd_compat_test.go](server/cmd/multica/cmd_compat_test.go)
- [server/cmd/multica/cmd_config.go](server/cmd/multica/cmd_config.go)
- [server/cmd/multica/cmd_issue.go](server/cmd/multica/cmd_issue.go)
- [server/cmd/multica/cmd_issue_property_filter_test.go](server/cmd/multica/cmd_issue_property_filter_test.go)
- [server/cmd/multica/cmd_issue_resolve_properties_test.go](server/cmd/multica/cmd_issue_resolve_properties_test.go)
- [server/cmd/multica/cmd_issue_test.go](server/cmd/multica/cmd_issue_test.go)
- [server/cmd/multica/cmd_issue_timeline.go](server/cmd/multica/cmd_issue_timeline.go)
- [server/cmd/multica/cmd_issue_timeline_test.go](server/cmd/multica/cmd_issue_timeline_test.go)
- [server/cmd/multica/cmd_login.go](server/cmd/multica/cmd_login.go)
- [server/cmd/multica/cmd_login_test.go](server/cmd/multica/cmd_login_test.go)
- [server/cmd/multica/cmd_property.go](server/cmd/multica/cmd_property.go)
- [server/cmd/multica/cmd_property_test.go](server/cmd/multica/cmd_property_test.go)
- [server/cmd/multica/cmd_runtime.go](server/cmd/multica/cmd_runtime.go)
- [server/cmd/multica/cmd_runtime_test.go](server/cmd/multica/cmd_runtime_test.go)
- [server/cmd/multica/cmd_setup.go](server/cmd/multica/cmd_setup.go)
- [server/cmd/multica/cmd_setup_test.go](server/cmd/multica/cmd_setup_test.go)
- [server/cmd/multica/cmd_skill.go](server/cmd/multica/cmd_skill.go)
- [server/cmd/multica/cmd_skill_test.go](server/cmd/multica/cmd_skill_test.go)
- [server/cmd/multica/cmd_update.go](server/cmd/multica/cmd_update.go)
- [server/cmd/multica/cmd_workspace.go](server/cmd/multica/cmd_workspace.go)
- [server/cmd/multica/cmd_workspace_test.go](server/cmd/multica/cmd_workspace_test.go)
- [server/cmd/multica/help.go](server/cmd/multica/help.go)
- [server/cmd/multica/main.go](server/cmd/multica/main.go)
- [server/internal/cli/client.go](server/internal/cli/client.go)
- [server/internal/cli/client_test.go](server/internal/cli/client_test.go)
- [server/internal/cli/config.go](server/internal/cli/config.go)
- [server/internal/cli/config_test.go](server/internal/cli/config_test.go)
- [server/internal/cli/errors.go](server/internal/cli/errors.go)
- [server/internal/cli/errors_integration_test.go](server/internal/cli/errors_integration_test.go)
- [server/internal/cli/errors_test.go](server/internal/cli/errors_test.go)
- [server/internal/cli/update.go](server/internal/cli/update.go)
- [server/internal/cli/update_source_test.go](server/internal/cli/update_source_test.go)
- [server/internal/cli/update_test.go](server/internal/cli/update_test.go)
- [server/internal/daemon/agent_path_selfheal_test.go](server/internal/daemon/agent_path_selfheal_test.go)
- [server/internal/daemon/agent_version_refresh_test.go](server/internal/daemon/agent_version_refresh_test.go)
- [server/internal/daemon/agents_refresh.go](server/internal/daemon/agents_refresh.go)
- [server/internal/daemon/agents_refresh_test.go](server/internal/daemon/agents_refresh_test.go)
- [server/internal/daemon/auto_update.go](server/internal/daemon/auto_update.go)
- [server/internal/daemon/auto_update_test.go](server/internal/daemon/auto_update_test.go)
- [server/internal/daemon/canonical_path.go](server/internal/daemon/canonical_path.go)
- [server/internal/daemon/canonical_path_test.go](server/internal/daemon/canonical_path_test.go)
- [server/internal/daemon/canonical_path_windows.go](server/internal/daemon/canonical_path_windows.go)
- [server/internal/daemon/config.go](server/internal/daemon/config.go)
- [server/internal/daemon/config_test.go](server/internal/daemon/config_test.go)
- [server/internal/daemon/config_windows_test.go](server/internal/daemon/config_windows_test.go)
- [server/internal/daemon/execenv/runtime_config_issue_status_legacy_test.go](server/internal/daemon/execenv/runtime_config_issue_status_legacy_test.go)
- [server/internal/daemon/execenv/runtime_config_issue_status_test.go](server/internal/daemon/execenv/runtime_config_issue_status_test.go)
- [server/internal/daemon/runtime_launch_windows_test.go](server/internal/daemon/runtime_launch_windows_test.go)
- [server/internal/daemon/runtime_probe_batch_test.go](server/internal/daemon/runtime_probe_batch_test.go)
- [server/internal/daemon/runtime_probe_concurrency_test.go](server/internal/daemon/runtime_probe_concurrency_test.go)
- [server/internal/handler/attachment_url_mode_test.go](server/internal/handler/attachment_url_mode_test.go)
- [server/internal/handler/daemon_claim_issue_status_test.go](server/internal/handler/daemon_claim_issue_status_test.go)
- [server/internal/handler/skill_import_duplicate_test.go](server/internal/handler/skill_import_duplicate_test.go)
- [server/internal/service/builtin_skills/multica-platform/SKILL.md](server/internal/service/builtin_skills/multica-platform/SKILL.md)
- [server/internal/service/builtin_skills/multica-platform/references/issues.md](server/internal/service/builtin_skills/multica-platform/references/issues.md)
- [server/internal/service/builtin_skills/multica-platform/references/projects.md](server/internal/service/builtin_skills/multica-platform/references/projects.md)

</details>



## Purpose and Scope

The `multica` CLI binary (`server/cmd/multica/main.go:26-32`()) serves as the primary terminal interface for developers and AI agent runtimes interacting with the Multica platform. It manages local authentication profiles, daemonizes agent runtimes, executes workspace and issue operations, and interfaces with the server REST API via a dedicated client layer (`server/internal/cli/client.go:49-68`()). This reference details all supported commands, flag options, environment variables, security guardrails (such as workdir containment), and error handling mechanics.

---

## 1. CLI Architecture, Global Flags, and Client Transport

The CLI is constructed using `spf13/cobra` [server/cmd/multica/main.go:26-32](). Persistent flags bound at the root command level [server/cmd/multica/main.go:42-45]() apply globally to all subcommands.

### Global Flags and Environment Variables

| Flag/Env                   | Description                                                                                                       | References                          |
|----------------------------|-------------------------------------------------------------------------------------------------------------------|-----------------------------------|
| `--server-url`             | Multica backend URL override (env: `MULTICA_SERVER_URL`)                                                          | [server/cmd/multica/main.go:42]() |
| `--workspace-id`           | Limits operations to a specific workspace (env: `MULTICA_WORKSPACE_ID`)                                           | [server/cmd/multica/main.go:43]() |
| `--profile`                | Configuration profile isolating config, daemon state, and workspace directories (`~/.multica/profiles/<name>/`)   | [server/cmd/multica/main.go:44]()<br>[CLI_AND_DAEMON.md:123-126]() |
| `--debug`                  | Print full error details instead of brief messages (env: `MULTICA_DEBUG`)                                         | [server/cmd/multica/main.go:45]() |
| `MULTICA_TOKEN`            | Personal Access Token or agent-scoped task token prefixed `mat_`                                                 | [server/cmd/multica/cmd_auth.go:74-76]() |
| `MULTICA_HTTP_TIMEOUT`     | HTTP client timeout per request; accepts Go duration or integer seconds; defaults to 30s                           | [server/internal/cli/client.go:128-152]() |

### API Client & HTTP Error Handling

The `APIClient` struct in `server/internal/cli/client.go` implements a REST API client. It enriches requests with Multica identification via headers (`X-Client-Version`, `X-Client-Platform`, `X-Client-OS`) to facilitate server-side logging and metrics. Error responses (HTTP status ≥400) are wrapped as `HTTPError` types with context for task-scoped tokens (`server/internal/cli/client.go:49-109`()).

### Diagram: CLI Request Flow to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User runs multica issue create"]
    end
    subgraph "CodeEntitySpace"
        B["runIssueCreate() in server/cmd/multica/cmd_issue.go"]
        C["APIClient in server/internal/cli/client.go"]
        D["http.Client.Do()"]
        E["server/internal/handler API routes"]
        A --> B --> C --> D --> E
    end
```
Sources: [server/cmd/multica/main.go:26-45](), [server/internal/cli/client.go:49-109]()

---

## 2. Authentication and Authorization Commands

### Authentication

- `multica login`: Initiates OAuth login with browser or supports direct token login via `--token` flag. Supports token prefixes `mul_` and cloud PATs `mcn_` [server/cmd/multica/cmd_auth.go:124-140]().
- `multica auth status`: Reports the current user, token validity, and associated workspace [server/cmd/multica/cmd_auth.go:49-53]().
- `multica auth logout`: Removes stored token configuration [server/cmd/multica/cmd_auth.go:55-59]().

### Workspace Commands

- `multica workspace list`: Lists user's accessible workspaces.
- `multica workspace create`: Creates new workspaces requiring `--name` and `--slug` parameters.
- `multica workspace switch`: Changes the active workspace in the CLI profile.

Sources: [server/cmd/multica/cmd_auth.go:25-59](), [server/cmd/multica/cmd_workspace.go:21-99](), [server/cmd/multica/cmd_login.go:43-140]()

---

## 3. Issue, Project, Property, Label, and Attachment Commands

### Issue Commands (`issue`)

The issue commands allow complete management of issue lifecycle:

- `issue list`: Retrieve filtered issue lists with arguments such as `--status`, `--priority`, and pagination [server/cmd/multica/cmd_issue.go:170-174]().
- `issue get <id>`: Fetch detailed issue information by UUID or short key [server/cmd/multica/cmd_issue.go:176-181]().
- `issue create`: Create a new issue with title, description, and optional property flags [server/cmd/multica/cmd_issue.go:199-203]().
- `issue update <id>`: Modify issue attributes including properties or assignees [server/cmd/multica/cmd_issue.go:205-210]().
- `issue assign <id>`: Manage assignee changes and clear assignments [server/cmd/multica/cmd_issue.go:212-217]().
- `issue comment add <id>`: Attach comments; accepts content from stdin or files with special flag handling [server/cmd/multica/cmd_issue.go:230-235]().

### Project, Property, Label, and Attachment Commands

- `project`: Manage project folders and nested organization [server/cmd/multica/main.go:75]().
- `property`: Define typed custom properties (fields) on issues [server/cmd/multica/main.go:51]().
- `label`: Manage categorized labels for issues and projects [server/cmd/multica/main.go:50]().
- `attachment`: Upload and manage file attachments associated with issues [server/cmd/multica/main.go:72]().

Sources: [server/cmd/multica/cmd_issue.go:170-235](), [server/cmd/multica/main.go:48-75]()

---

## 4. Agent, Skill, and Autopilot Commands

### Agent Management (`agent`)

The agent command group enables CRUD operations and management of AI agents:

- `agent list`: Lists all active or archived agents in the workspace [server/cmd/multica/cmd_agent.go:26-30]().
- `agent create`: Registers an agent with flags including `--custom-env` and `--mcp-config`, supporting JSON input from stdin or files to keep secrets out of shell history [server/cmd/multica/cmd_agent.go:160-175]().
- `agent env get/set`: Audited access to agent environment variable maps via JSON [server/cmd/multica/cmd_agent.go:93-110]().
- `agent skills list/set/add`: Manage assigned skills of agents [server/cmd/multica/cmd_agent.go:112-131]().

### Skill Commands (`skill`)

Manages skill bundles as markdown-driven instructions possibly imported from git repositories. Supports creating, importing, listing, viewing, and file operations on skill bundles (`server/cmd/multica/cmd_skill.go:22-92`()).

### Autopilot and Squad Commands (`autopilot`, `squad`)

- `autopilot`: Configure scheduled or webhook-triggered autonomous agent runs, including create-only or full run modes [server/cmd/multica/main.go:53]().
- `squad`: Group agents and humans with leader agent roles and squad briefing protocols [server/cmd/multica/main.go:60]().

Sources: [server/cmd/multica/cmd_agent.go:21-175](), [server/cmd/multica/cmd_skill.go:22-92](), [server/cmd/multica/main.go:53-60]()

---

## 5. Runtime and Daemon Control

### Daemon Commands (`daemon`)

The local agent runtime daemon manages polling, claiming, and running AI tasks on the user's machine.

- `multica daemon start`: Starts the daemon, by default as a background process. Flags provide fine control over the runtime, concurrency, and intervals:
  - `--foreground` runs in the current terminal.
  - `--max-concurrent-tasks` limits simultaneous runs.
  - `--poll-interval` adjusts server polling frequency.
  - `--agent-timeout` caps task wall-clock time.
- `multica daemon stop`: Stops the background daemon process safely.
- `multica daemon status`: Outputs uptime, detected AI CLIs, and watched workspaces.
- `multica daemon logs`: Shows latest daemon logs, supporting tailing and line count configuration; resolves the current profile directory.
- `multica daemon disk-usage`: Reports workspace disk usage, splitting total and reclaimable artifacts (e.g., `node_modules`, `.next`, `.turbo`) [server/internal/daemon/config.go:101]().

### Runtime Commands (`runtime`)

- `runtime list`: Lists discovered AI runtimes on local machines.
- `runtime rename`: Updates runtime human-readable titles.
- `runtime usage` / `runtime activity`: Inspect telemetry, resource consumption, and task history.

Sources: [server/cmd/multica/cmd_daemon.go:30-111](), [CLI_AND_DAEMON.md:114-194](), [server/internal/daemon/config.go:101]()

---

## 6. Config, Version, Update, and Setup Commands

- `config`: Manipulate CLI config entries persistently (`server/cmd/multica/cmd_config.go:16-20`()).
- `version`: Prints build details including git commit hashes and Go runtime version [server/cmd/multica/main.go:35-37]().
- `update`: Checks GitHub Releases (or configured mirrors) for CLI binary updates; supports self-hosted deployment update URLs [CLI_AND_DAEMON.md:31-50]().
- `setup`: Interactive setup wizard for cloud or self-hosted topology initial configuration (`server/cmd/multica/cmd_setup.go:18-22`()).

Sources: [server/cmd/multica/main.go:35-37](), [server/cmd/multica/cmd_setup.go](), [server/cmd/multica/cmd_config.go](), [CLI_AND_DAEMON.md:31-50]()

---

## 7. Technical Enforcement: Workdir Containment Guard & Text Resolution

To prevent cross-task context leaks and multi-tenant security issues, large input bodies (e.g. issue descriptions or comments) are resolved with explicit guardrails ensuring file paths used for inputs always reside in the current working directory unless explicitly overridden. This mitigates silent stale file reads from machine-shared temporary paths (known issue MUL-4252) [server/cmd/multica/cmd_issue.go:41-91]().

### Text Resolution and Workdir Containment

The helper `resolveTextFlag(cmd, flagName)` determines if the content for a given flag is provided inline, from standard input, or from a file:

- Inline values undergo unescaping of escape sequences (`\n` → newline).
- `--<flag>-stdin` reads from OS stdin verbatim.
- `--<flag>-file` reads UTF-8 directly from a file, bypassing shell encoding issues on Windows PowerShell.

When reading from a file, `ensureFileFlagWithinWorkdir()` verifies the path resolves within the process's current working directory unless the `--allow-external-file` flag is set.

Files outside of the working directory cause an error to prevent silent contamination with stale or unrelated content.

### Diagram: Text Flag Resolution and Containment Guard

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User specifies --description-file path"]
    end
    subgraph "CodeEntitySpace"
        A --> B["resolveTextFlag() in server/cmd/multica/cmd_issue.go"]
        B --> C["ensureFileFlagWithinWorkdir()"]
        C --> D{"fileWithinWorkingDir()"}
        D -- "Outside CWD" --> E["Return Containment Error (MUL-4252)"]
        D -- "Inside CWD" --> F["os.ReadFile() & Verbatim Return"]
    end
```
Sources: [server/cmd/multica/cmd_issue.go:41-140](), [server/cmd/multica/cmd_issue_test.go:105-227]()

---

## Summary Table of Key Commands and Groups

| Command Group  | Example Commands                 | Description                                                        | Source Files                    |
|----------------|--------------------------------|--------------------------------------------------------------------|--------------------------------|
| `auth`         | `login`, `status`, `logout`    | Authentication management, OAuth flow, token handling             | `cmd_auth.go`                  |
| `daemon`       | `start`, `stop`, `status`      | Manages the local agent runtime daemon process                     | `cmd_daemon.go`                |
| `issue`        | `list`, `create`, `update`, `comment add` | Issue lifecycle: CRUD, comments, assignment                       | `cmd_issue.go`                 |
| `workspace`    | `list`, `create`, `switch`     | Workspace multi-tenancy operations                                | `cmd_workspace.go`             |
| `agent`        | `list`, `create`, `env get/set`, `skills` | AI agent management and configuration                            | `cmd_agent.go`                 |
| `skill`        | `create`, `import`, `files upsert` | Skill bundle management                                          | `cmd_skill.go`                 |
| `autopilot`    | Various                       | Scheduled and webhook-triggered autonomous runs                    | `main.go`                      |
| `project`      | CRUD                         | Project folders and issue grouping                                 | `main.go`                      |
| `property`     | Manage custom issue properties | Typed issue properties field definitions                          | `main.go`                      |
| `label`        | Label taxonomy               | Categorical labels                                                | `main.go`                      |
| `runtime`      | `list`, `rename`, `usage`    | Machine runtimes discovery and metrics                             | `cmd_runtime.go`               |
| `repo`         | Repository operations        | Repository attachments and VCS settings                            | `main.go`                      |
| `config`       | `set`, `get`                 | CLI configuration persistence                                     | `cmd_config.go`                |
| `version`      | `version`                    | Binary version and build details                                  | `main.go`                      |
| `update`       | `update`                     | Binary update via GitHub Releases or mirrors                      | `CLI_AND_DAEMON.md`            |
| `setup`        | `setup`                      | Interactive setup wizard                                          | `cmd_setup.go`                 |

Sources: [server/cmd/multica/main.go:26-45](), [server/internal/cli/client.go:49-109](), [server/cmd/multica/cmd_auth.go:25-59](), [server/cmd/multica/cmd_workspace.go:21-99](), [server/cmd/multica/cmd_issue.go:41-235](), [server/cmd/multica/cmd_agent.go:21-175](), [server/cmd/multica/cmd_skill.go:22-92](), [server/cmd/multica/cmd_daemon.go:30-111](), [CLI_AND_DAEMON.md:1-223](), [server/cmd/multica/cmd_config.go:16-20](), [server/cmd/multica/cmd_setup.go:18-22](), [server/cmd/multica/cmd_issue_test.go:100-220]()

---

# Page: Daemon Pairing and Token Authentication

# Daemon Pairing and Token Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/cmd/multica/cmd_config_test.go](server/cmd/multica/cmd_config_test.go)
- [server/cmd/multica/cmd_daemon.go](server/cmd/multica/cmd_daemon.go)
- [server/cmd/multica/cmd_daemon_diskusage_status_test.go](server/cmd/multica/cmd_daemon_diskusage_status_test.go)
- [server/cmd/multica/cmd_daemon_precedence_test.go](server/cmd/multica/cmd_daemon_precedence_test.go)
- [server/cmd/multica/cmd_daemon_test.go](server/cmd/multica/cmd_daemon_test.go)
- [server/cmd/multica/cmd_repo.go](server/cmd/multica/cmd_repo.go)
- [server/cmd/multica/cmd_repo_test.go](server/cmd/multica/cmd_repo_test.go)
- [server/cmd/server/source_context_actor_integration_test.go](server/cmd/server/source_context_actor_integration_test.go)
- [server/internal/auth/cloud_pat.go](server/internal/auth/cloud_pat.go)
- [server/internal/auth/cloud_pat_test.go](server/internal/auth/cloud_pat_test.go)
- [server/internal/auth/jwt.go](server/internal/auth/jwt.go)
- [server/internal/cloudruntime/client.go](server/internal/cloudruntime/client.go)
- [server/internal/cloudruntime/client_test.go](server/internal/cloudruntime/client_test.go)
- [server/internal/daemon/diskusage.go](server/internal/daemon/diskusage.go)
- [server/internal/daemon/diskusage_test.go](server/internal/daemon/diskusage_test.go)
- [server/internal/daemon/health.go](server/internal/daemon/health.go)
- [server/internal/daemon/health_test.go](server/internal/daemon/health_test.go)
- [server/internal/daemon/repocache/cache.go](server/internal/daemon/repocache/cache.go)
- [server/internal/daemon/repocache/cache_test.go](server/internal/daemon/repocache/cache_test.go)
- [server/internal/handler/actor_guards.go](server/internal/handler/actor_guards.go)
- [server/internal/handler/actor_guards_test.go](server/internal/handler/actor_guards_test.go)
- [server/internal/handler/cloud_runtime.go](server/internal/handler/cloud_runtime.go)
- [server/internal/handler/cloud_runtime_test.go](server/internal/handler/cloud_runtime_test.go)
- [server/internal/handler/daemon_token_legacy_owner_test.go](server/internal/handler/daemon_token_legacy_owner_test.go)
- [server/internal/middleware/auth.go](server/internal/middleware/auth.go)
- [server/internal/middleware/auth_test.go](server/internal/middleware/auth_test.go)
- [server/internal/middleware/daemon_auth.go](server/internal/middleware/daemon_auth.go)
- [server/internal/middleware/daemon_auth_test.go](server/internal/middleware/daemon_auth_test.go)
- [server/internal/middleware/task_token_workspace.go](server/internal/middleware/task_token_workspace.go)
- [server/internal/middleware/task_token_workspace_test.go](server/internal/middleware/task_token_workspace_test.go)
- [server/internal/middleware/workspace.go](server/internal/middleware/workspace.go)
- [server/pkg/db/generated/daemon_token.sql.go](server/pkg/db/generated/daemon_token.sql.go)
- [server/pkg/db/queries/daemon_token.sql](server/pkg/db/queries/daemon_token.sql)

</details>



The Multica daemon must authenticate with the central server to poll for tasks, report execution progress, and maintain its heartbeat. This authentication is primarily handled via **Daemon Tokens**, characterized by an `mdt_` prefix, which provide workspace-scoped access for a specific local runtime instance. This mechanism ensures that local agent execution environments are securely tied to the appropriate workspace and member identity.

## Authentication Overview

The daemon employs a dedicated token-based authentication flow designed for long-running background processes. Although legacy authentication via user JWTs or Personal Access Tokens (PATs) is supported for initial setup, operational daemon interactions rely on specialized Daemon Tokens.

### Token Types and Structure

- **Daemon Token (`mdt_`)**: The core credential used for the daemon’s communication. Each token is scoped to a specific `workspace_id` and uniquely identifies a `daemon_id` for a local runtime. These are bearer tokens presented in HTTP headers [server/internal/middleware/daemon_auth.go:140-151]().

- **Task Scoped Token (`mat_`)**: These short-lived tokens start with `mat_` (Multica Agent Token) and are generated by the server on task claim. They are injected into the daemon’s execution environment to authenticate sub-processes such as Remote MCP brokers during task execution [server/internal/middleware/auth.go:110-147]().

- **Hashing**: For security, the raw Daemon Tokens (`mdt_`) are never stored in plaintext. Instead, the server stores a SHA-256 hash (hex-encoded) of the token in the `daemon_token` table using `auth.HashToken`. This protects sensitive tokens from leakage in the database [server/internal/middleware/daemon_auth.go:154-156](), [server/pkg/db/queries/daemon_token.sql:1-6]().

### Data Model: `daemon_token`

The `daemon_token` table binds tokens to workspaces and daemon runtimes with an expiration timestamp.

| Field        | Type           | Description                                  |
| ------------ | -------------- | -------------------------------------------- |
| `id`         | UUID           | Primary key                                  |
| `token_hash` | TEXT           | SHA-256 hex-encoded hash of the token string |
| `workspace_id` | UUID         | Workspace the daemon is authorized to access |
| `daemon_id`  | TEXT           | The daemon’s persistent local runtime identifier |
| `expires_at` | TIMESTAMPTZ    | Token expiration timestamp                   |
| `owner_id`   | UUID           | Bound runtime owner (NULL for Qoder-managed) |

This persistent record allows the server to validate daemon tokens efficiently and associate daemon requests with the correct workspace.

Sources: [server/internal/middleware/daemon_auth.go:16-33](), [server/pkg/db/queries/daemon_token.sql:1-10](), [server/pkg/db/generated/daemon_token.sql.go:14-18]()

### Token Validation and Request Context Association

```mermaid
graph TD
    TokenInput["Authorization Header: Bearer mdt_..."] --> HashFunc["auth.HashToken()"]
    HashFunc --> CacheLookup["auth.DaemonTokenCache.Get()"]
    CacheLookup -->|Miss| DBLookup["db.Queries.GetDaemonTokenByHash()"]
    DBLookup --> ContextSet["middleware.WithDaemonContext()"]
    ContextSet --> WorkspaceAccessCheck["RequireDaemonWorkspaceAccess"]
```
Sources: [server/internal/middleware/daemon_auth.go:118-172](), [server/pkg/db/queries/daemon_token.sql:8-10]()

---

## Pairing and Registration Flow

Pairing authorizes a local CLI installation to act as a daemon on behalf of a workspace. The flow has matured from legacy hostname-based pairing to persistent UUID-based daemon registration, allowing seamless migration and robust authentication.

### Step 1: Initial Authentication

Prior to daemon start, the user must authenticate using `multica login` which stores a JWT or PAT with the `mul_` prefix in local configuration. This token enables access to daemon registration [server/cmd/multica/cmd_daemon.go:31-44]().

### Step 2: Daemon Registration (`/api/daemon/register`)

The daemon registers itself using a persistent, randomly generated **daemon ID** (UUID). The registration payload also includes:

- `LegacyDaemonIDs`: A list of legacy identifiers (typically old hostname-based IDs) to enable the server to find and reconcile prior runtime rows.
- `device_name`, `cli_version`, and host operating system information.

The server handler attempts to locate existing runtime rows matching any legacy IDs to merge state for smooth continuous operation.

### Step 3: Task Claim and Token Generation

When the daemon claims a task from the server (`POST /api/daemon/claim`), the server validates the request using the daemon token and can generate a short-lived **task token** (`mat_` prefix) for sub-processes launched within the task execution environment, such as Remote MCP brokers.

**Daemon Identity and Registration Sequence**
```mermaid
sequenceDiagram
    participant CLI as "main.runDaemonStart"
    participant DMN as "daemon.New"
    participant HND as "handler.RegisterDaemon"
    participant DB as "db.Queries"

    CLI->>CLI: runDaemonStart()
    CLI->>DMN: New(cfg)
    DMN->>HND: POST /api/daemon/register
    HND->>HND: Check LegacyDaemonIDs, daemon_id
    HND->>DB: Upsert agent_runtime row
    DMN->>DMN: pollLoop()
    DMN->>HND: POST /api/daemon/claim (Authorization: mdt_ token)
    HND->>DB: GetDaemonTokenByHash(token_hash)
    HND-->>DMN: Return Task + task token (mat_)
```
Sources: [server/cmd/multica/cmd_daemon.go:36-44](), [server/pkg/db/queries/daemon_token.sql:8-10]()

---

## Daemon Authentication Middleware

The `DaemonAuth` middleware defined in `server/internal/middleware/daemon_auth.go` intercepts all `/api/daemon/*` HTTP routes, validating tokens and enriching the request context for downstream handlers [server/internal/middleware/daemon_auth.go:118-120]().

### Middleware Workflow

1. **Token Extraction**: Reads the Authorization bearer token from the HTTP header and validates its prefix [server/internal/middleware/daemon_auth.go:139-151]().

2. **Daemon Token Path**:  
   - For tokens with the `mdt_` prefix, the middleware computes the SHA-256 hash of the token using `auth.HashToken` [server/internal/middleware/daemon_auth.go:154-155]().  
   - It then checks `daemonCache` or queries the `daemon_token` table via `queries.GetDaemonTokenByHash` [server/internal/middleware/daemon_auth.go:157-172]().

3. **Fallback User Token Path**: For PAT or JWT tokens (`mul_` or standard user JWTs), it falls back to user authentication.

4. **Context Enrichment**: If authentication succeeds, the middleware injects the daemon’s workspace ID and daemon ID into the request’s context using `WithDaemonContext` [server/internal/middleware/daemon_auth.go:94-99]().

Sources: [server/internal/middleware/daemon_auth.go:118-172]()

---

## Task Execution Environment Security

The daemon sets up a controlled execution environment for each claimed task to securely isolate agent processes and credentials.

- **Token Injection**: The daemon injects environment variables including a short-lived `mat_` token as `MULTICA_TOKEN` for agent subprocesses, and `MULTICA_WORKSPACE_ID` to scope API calls.

- **Isolated Multica Config Path**: The environment includes `MULTICA_CONFIG_ROOT`, a task-local override preventing the agent from reading or modifying the user's global Multica config files [server/cmd/multica/cmd_daemon_test.go:56]().

- **Blocked Environment Variables**: Certain environment keys like `HOME`, `PATH`, or sensitive daemon credentials (`mdt_` tokens) are explicitly blocked from being forwarded to subprocesses to prevent credential leakage.

Sources: [server/cmd/multica/cmd_daemon_test.go:53-57]()

---

## Migration from Legacy Pairing

The system has evolved from identifying daemons by hostname (legacy pairing) to a more reliable persistent identifier model based on a UUID daemon ID.

- During registration, daemons report legacy IDs (`LegacyDaemonIDs`), typically hostname-based.  
- The server attempts to locate existing `agent_runtime` rows matching those legacy IDs and merges them under the new UUID daemon ID, avoiding orphaned runtimes or lost tasks.
- For legacy Remote MCP daemon tokens minted before migration (where `owner_id` was NULL), `ListLegacyDaemonTokenOwners` provides compatibility lookup via task token associations [server/pkg/db/queries/daemon_token.sql:29-47]().

Sources: [server/pkg/db/queries/daemon_token.sql:29-47]()

---

# Summary Table of Key Code Entities and Their Roles

| Name                                  | Location                                 | Role                                           |
|-------------------------------------|----------------------------------------|------------------------------------------------|
| `DaemonAuth()`                      | `server/internal/middleware/daemon_auth.go` | Middleware that authenticates daemon tokens `mdt_` and injects daemon context |
| `GetDaemonTokenByHash()`            | `server/pkg/db/generated/daemon_token.sql.go` | SQLC-generated query to fetch valid active daemon tokens by hash |
| `daemon_token` table                | `server/pkg/db/queries/daemon_token.sql` | Persistent token storage with hashed `mdt_` tokens |
| `runDaemonStart`                    | `server/cmd/multica/cmd_daemon.go`     | CLI entrypoint for initializing and starting the background daemon |
| `WithDaemonContext()`               | `server/internal/middleware/daemon_auth.go` | Attaches workspace and daemon identity to request context |

Sources: [server/internal/middleware/daemon_auth.go:1-172](), [server/pkg/db/queries/daemon_token.sql:1-47](), [server/cmd/multica/cmd_daemon.go:36-44]()

---

# Page: Workspace and Member Management

# Workspace and Member Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/cmd/migrate/migrate_task_supplement_test.go](server/cmd/migrate/migrate_task_supplement_test.go)
- [server/cmd/multica/cmd_runtime_profile.go](server/cmd/multica/cmd_runtime_profile.go)
- [server/internal/handler/runtime_profile.go](server/internal/handler/runtime_profile.go)
- [server/internal/handler/runtime_profile_handler_test.go](server/internal/handler/runtime_profile_handler_test.go)
- [server/internal/handler/workspace.go](server/internal/handler/workspace.go)
- [server/internal/handler/workspace_test.go](server/internal/handler/workspace_test.go)
- [server/internal/service/runtime_teardown.go](server/internal/service/runtime_teardown.go)
- [server/migrations/544_task_supplement_application_settlement.down.sql](server/migrations/544_task_supplement_application_settlement.down.sql)
- [server/migrations/544_task_supplement_application_settlement.up.sql](server/migrations/544_task_supplement_application_settlement.up.sql)
- [server/pkg/db/generated/runtime_profile.sql.go](server/pkg/db/generated/runtime_profile.sql.go)
- [server/pkg/db/generated/workspace.sql.go](server/pkg/db/generated/workspace.sql.go)
- [server/pkg/db/queries/runtime_profile.sql](server/pkg/db/queries/runtime_profile.sql)
- [server/pkg/db/queries/workspace.sql](server/pkg/db/queries/workspace.sql)

</details>



Multica operates on a multi-tenant workspace architecture where workspaces serve as the primary security, configuration, and data isolation boundary. Every entity—from issues and agents to task queues and integrations—belongs to a workspace. This page covers tenant provisioning, multi-tenant isolation, workspace settings, member roles and invitations, and workspace switcher.

For detailed technical information on user interfaces and configurations, see the child pages:
- [Workspace Settings UI](#8.1) — User interface for managing account profiles, workspace configurations, API tokens, notification preferences, members, integrations, billing, and labs.
- [File Attachments and Storage](#8.2) — Backend file upload handling, S3 and local storage backends, signed URL generation with CloudFront, and attachment embedding within issues and comments.

---

## Workspace Architecture and Isolation

Multica enforces multi-tenancy by scoping requests and database queries explicitly to a workspace context. Workspaces isolate access control, configurations, and data, ensuring users only operate within their authorized tenant.

### Multi-Tenant Request Handling

- The frontend API client includes the active workspace ID in the `X-Workspace-ID` HTTP header for every request.
- Middleware on the backend validates the user’s membership for the requested workspace, rejecting unauthorized access.
- All core data tables — such as `workspace`, `member`, `issue`, `agent`, `skill`, etc. — include a `workspace_id` column to scope data queries.
- SQL queries generated by `sqlc` in `server/pkg/db/queries/workspace.sql` leverage this workspace ID for proper tenant partitioning.

These combined mechanisms enforce data isolation and consistent security boundaries.

### Workspace Slug and Issue Prefix

Each workspace has a unique slug used in URLs and an issue prefix applied to identifier generation.

- The slug must match the regex pattern `workspaceSlugPattern` (`^[a-z0-9]+(?:-[a-z0-9]+)*$`) [server/internal/handler/workspace.go:29](), ensuring URL-safe characters and canonical formatting.
- The default issue prefix is derived via `defaultIssuePrefixFromSlug(slug)` [server/internal/handler/workspace.go:45-56]() by removing non-alphanumeric characters, taking the first 4 characters, and uppercasing them.
- Legacy workspaces created before the slug-based prefix derive their prefix via `legacyIssuePrefixFromName(name)` [server/internal/handler/workspace.go:68-78]().
- The issue prefix is validated using `normalizeIssuePrefix` [server/internal/handler/workspace.go:85-94]() to ensure 1 to 10 uppercase alphanumeric characters.

Title: Slug and Prefix Derivation Flow
```mermaid
graph TD
    Client["Client POST /api/workspaces"] -->|Submits request body| CreateWS["handler.CreateWorkspace"]
    CreateWS -->|Validates slug regex| RegexMatch["workspaceSlugPattern"]
    RegexMatch -->|Derives prefix| DefaultPrefix["defaultIssuePrefixFromSlug"]
    DefaultPrefix -->|Queries database| DBCreate["db.CreateWorkspace"]
```
Sources: [server/internal/handler/workspace.go:26-94](), [server/pkg/db/queries/workspace.sql:42-45]()

---

### Workspace Lifecycle: Creation and Deletion

- **Creation**: The `CreateWorkspace` handler validates slug uniqueness against a reserved list and computes the default issue prefix for new workspaces [server/internal/handler/workspace.go:203-207](). The user who creates the workspace is automatically assigned the `owner` role.
- **Deletion**: The `DeleteWorkspace` process is a transactional teardown defined in `server/pkg/db/queries/workspace.sql` [server/pkg/db/queries/workspace.sql:93-171]() that removes all workspace-related data, including associated agents, skills, chat sessions, repositories, channel bindings, and GitHub integrations.

The deletion sequence employs explicit row locking via `LockWorkspaceForDelete` [server/pkg/db/queries/workspace.sql:65-80]() and `LockWorkspaceForChatSessionCreate` [server/pkg/db/queries/workspace.sql:82-91]() to safely coordinate concurrent modifications and guarantee atomic cleanup.

Title: Workspace Deletion and Locking Flow
```mermaid
graph TD
    API["handler.DeleteWorkspace"] -->|Takes exclusive lock| LockWS["db.LockWorkspaceForDelete"]
    LockWS -->|Clears non-FK junctions & sweep| Cleanup["Clear channel installations, chat sessions, agents"]
    Cleanup -->|Executes delete statement| DBDelete["db.DeleteWorkspace"]
```
Sources: [server/pkg/db/queries/workspace.sql:65-171](), [server/internal/handler/workspace.go:202-268]()

---

## Workspace Settings and Context

Workspaces have configurable settings to control their operational behavior:

- **General Settings**: Fields include the workspace name, slug, description, and a customizable issue prefix.
- **Context**: An arbitrary textual context attached to a workspace can be injected as part of AI agent prompts or workflows.
- **Repositories**: Workspace-specific repository configurations for integrations.
- **Avatar and Appearance**: Supports a URL to an avatar image representing the workspace.
- **Self-Hosting Controls**: Server configuration flags such as `DisableWorkspaceCreation` may disable workspace creation globally [server/internal/handler/workspace_test.go:86-114]().

Workspace settings and configurations are hydrated from the database and exposed through the API (`workspaceToResponse`) [server/internal/handler/workspace.go:112-140](). The frontend UI allows editing these options within a dedicated settings page (detailed in [Workspace Settings UI](#8.1)).

Sources: [server/internal/handler/workspace.go:111-140, 194-268](), [server/internal/handler/workspace_test.go:86-114]()

---

## Member Roles and Invitations

Access control in Multica workspaces is managed with explicit member roles, invitation processes, and membership APIs.

### Member Roles

- **Owner**: Full administrative privileges, including deleting the workspace and managing other members’ roles.
- **Admin**: Can invite new members and configure workspace-level settings and integrations.
- **Member**: Standard contributor access to workspace data such as issues and comments.

Owners and admins have access to management APIs for member invitations and removals. The workspace creator automatically becomes the owner on creation.

### Invitation Workflow

- Invitations are managed via invitation endpoints and `db.CreateInvitation` queries.
- It verifies seat capacity quota limits, validates role assignment, checks for duplicate membership or active invitations, and expires stale invites.
- Invitations expire automatically after 7 days.
- On acceptance, users are added to the member list with the assigned role.
- Invitation status updates (created, accepted, declined, revoked) trigger real-time notifications scoped to invitees and workspace members.

Sources: [server/internal/handler/invitation.go:1-186](), [server/pkg/db/queries/invitation.sql:1-72](), [server/internal/handler/workspace.go:141-157]()

---

## Workspace Switcher

Multica supports the ability for users to switch between multiple workspaces in their account context. The frontend maintains the active workspace state which is used in API calls and real-time sync channels.

- The backend API lists all workspaces belonging to a user (`ListWorkspaces`) [server/internal/handler/workspace.go:160-178](), [server/pkg/db/queries/workspace.sql:1-8]().
- Switching internally updates workspace-scoped local state and API header usage (`X-Workspace-ID`).
- Membership verification guarantees the user has appropriate permissions in the target workspace.

Sources: [server/internal/handler/workspace.go:160-178](), [server/pkg/db/queries/workspace.sql:1-8]()

---

## Real-Time Event Fanout for Membership and Invitations

The system routes real-time events through a centralized event bus and broadcaster module.

- Events related to personal messages, invites, and notifications are selectively sent to the target user only.
- Workspace-wide broadcasts go to workspace rooms scoped by workspace ID.
- Invitation creation and status change events are transmitted both to administrative workspace members and to the invited user to ensure UI reactivity.

Sources: [server/cmd/server/listeners.go:70-175](), [server/cmd/server/listeners_scope_test.go:20-193]()

---

## Sub-pages

- [Workspace Settings UI](#8.1) — User interface for managing account profiles, workspace configurations, API tokens, notification preferences, members, integrations, billing, and labs.
- [File Attachments and Storage](#8.2) — Backend file upload handling, S3 and local storage backends, signed URL generation with CloudFront, and attachment embedding within issues and comments.

---

## Sources

- [server/internal/handler/workspace.go:1-268]()
- [server/internal/handler/workspace_test.go:19-115]()
- [server/internal/handler/invitation.go:1-186]()
- [server/pkg/db/queries/workspace.sql:1-171]()
- [server/pkg/db/queries/invitation.sql:1-72]()
- [server/cmd/server/listeners.go:70-175]()
- [server/cmd/server/listeners_scope_test.go:20-193]()

---

# Page: Workspace Settings UI

# Workspace Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/multica-icons/SKILL.md](.agents/skills/multica-icons/SKILL.md)
- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/keyboard-shortcuts.test.ts](apps/desktop/src/main/keyboard-shortcuts.test.ts)
- [apps/desktop/src/main/keyboard-shortcuts.ts](apps/desktop/src/main/keyboard-shortcuts.ts)
- [apps/desktop/src/preload/index.d.ts](apps/desktop/src/preload/index.d.ts)
- [apps/desktop/src/preload/index.ts](apps/desktop/src/preload/index.ts)
- [apps/desktop/src/renderer/src/App.tsx](apps/desktop/src/renderer/src/App.tsx)
- [apps/desktop/src/shared/main-renderer-messages.ts](apps/desktop/src/shared/main-renderer-messages.ts)
- [packages/core/api/schema.test.ts](packages/core/api/schema.test.ts)
- [packages/core/shortcuts/definitions.test.ts](packages/core/shortcuts/definitions.test.ts)
- [packages/core/shortcuts/definitions.ts](packages/core/shortcuts/definitions.ts)
- [packages/core/types/billing.ts](packages/core/types/billing.ts)
- [packages/ui/components/common/file-upload-button.tsx](packages/ui/components/common/file-upload-button.tsx)
- [packages/ui/components/ui/command.tsx](packages/ui/components/ui/command.tsx)
- [packages/ui/components/ui/context-menu.tsx](packages/ui/components/ui/context-menu.tsx)
- [packages/ui/components/ui/dropdown-menu.tsx](packages/ui/components/ui/dropdown-menu.tsx)
- [packages/ui/components/ui/popover.tsx](packages/ui/components/ui/popover.tsx)
- [packages/ui/components/ui/select.tsx](packages/ui/components/ui/select.tsx)
- [packages/ui/components/ui/sidebar.tsx](packages/ui/components/ui/sidebar.tsx)
- [packages/ui/hooks/use-mobile.ts](packages/ui/hooks/use-mobile.ts)
- [packages/ui/icons/drawings/construction.mjs](packages/ui/icons/drawings/construction.mjs)
- [packages/ui/icons/drawings/drawings.mjs](packages/ui/icons/drawings/drawings.mjs)
- [packages/ui/icons/drawings/generate.mjs](packages/ui/icons/drawings/generate.mjs)
- [packages/ui/icons/glyphs.ts](packages/ui/icons/glyphs.ts)
- [packages/views/agents/components/agent-activity-hover-content.test.tsx](packages/views/agents/components/agent-activity-hover-content.test.tsx)
- [packages/views/agents/components/agent-activity-hover-content.tsx](packages/views/agents/components/agent-activity-hover-content.tsx)
- [packages/views/chat/chat-page.test.tsx](packages/views/chat/chat-page.test.tsx)
- [packages/views/chat/components/use-chat-controller.workspace.test.tsx](packages/views/chat/components/use-chat-controller.workspace.test.tsx)
- [packages/views/common/select.test.tsx](packages/views/common/select.test.tsx)
- [packages/views/common/timezone-select.tsx](packages/views/common/timezone-select.tsx)
- [packages/views/layout/route-icon-components.test.tsx](packages/views/layout/route-icon-components.test.tsx)
- [packages/views/layout/sidebar-auto-collapse.test.tsx](packages/views/layout/sidebar-auto-collapse.test.tsx)
- [packages/views/locales/en/billing.json](packages/views/locales/en/billing.json)
- [packages/views/locales/en/settings.json](packages/views/locales/en/settings.json)
- [packages/views/locales/fr/settings.json](packages/views/locales/fr/settings.json)
- [packages/views/locales/ja/billing.json](packages/views/locales/ja/billing.json)
- [packages/views/locales/ja/settings.json](packages/views/locales/ja/settings.json)
- [packages/views/locales/ko/billing.json](packages/views/locales/ko/billing.json)
- [packages/views/locales/ko/settings.json](packages/views/locales/ko/settings.json)
- [packages/views/locales/zh-Hans/billing.json](packages/views/locales/zh-Hans/billing.json)
- [packages/views/locales/zh-Hans/settings.json](packages/views/locales/zh-Hans/settings.json)
- [packages/views/search/command-input.test.tsx](packages/views/search/command-input.test.tsx)
- [packages/views/settings/components/billing-state.test.ts](packages/views/settings/components/billing-state.test.ts)
- [packages/views/settings/components/billing-state.ts](packages/views/settings/components/billing-state.ts)
- [packages/views/settings/components/billing-tab.test.tsx](packages/views/settings/components/billing-tab.test.tsx)
- [packages/views/settings/components/billing-tab.tsx](packages/views/settings/components/billing-tab.tsx)
- [packages/views/settings/components/keyboard-shortcuts-tab.tsx](packages/views/settings/components/keyboard-shortcuts-tab.tsx)
- [packages/views/settings/components/members-tab.tsx](packages/views/settings/components/members-tab.tsx)
- [packages/views/settings/components/settings-page.test.tsx](packages/views/settings/components/settings-page.test.tsx)
- [packages/views/settings/components/settings-page.tsx](packages/views/settings/components/settings-page.tsx)
- [server/internal/handler/cloud_billing.go](server/internal/handler/cloud_billing.go)
- [server/internal/handler/cloud_billing_test.go](server/internal/handler/cloud_billing_test.go)
- [server/internal/handler/quick_action.go](server/internal/handler/quick_action.go)

</details>



The purpose and scope of this page is to detail the technical architecture, component composition, data flows, and backend integration of the **Workspace Settings UI** (`packages/views/settings`) in Multica. This system manages personal account preferences, workspace-level administration, issue tracking configurations (statuses, properties, quick actions, wakeups), membership control, external ecosystem integrations (MCP, Plugins, Repositories, Channels), and billing operations.

---

## Settings Layout and Navigation

The settings subsystem is orchestrated by the `SettingsPage` component (`packages/views/settings/components/settings-page.tsx`), which renders a vertical tabbed navigation split into logical scoping groups: personal settings, workspace-level administration, and issue/tracking behavior. Feature flags (`PLUGINS_V1_FLAG`, `BILLING_WORKSPACE_SUBSCRIPTIONS_FLAG`) conditionally expose tabs dynamically [packages/views/settings/components/settings-page.tsx:113-117]().

### Diagram: Workspace Settings UI Component Architecture

```mermaid
graph TD
    subgraph "Frontend_UI"
        SettingsPage["SettingsPage() [packages/views/settings/components/settings-page.tsx:105]"]
        AccountTab["AccountTab() [packages/views/settings/components/account-tab.tsx]"]
        PreferencesTab["PreferencesTab() [packages/views/settings/components/preferences-tab.tsx]"]
        TokensTab["TokensTab() [packages/views/settings/components/tokens-tab.tsx]"]
        NotificationsTab["NotificationsTab() [packages/views/settings/components/notifications-tab.tsx]"]
        KeyboardShortcutsTab["KeyboardShortcutsTab() [packages/views/settings/components/keyboard-shortcuts-tab.tsx]"]

        WorkspaceTab["WorkspaceTab() [packages/views/settings/components/workspace-tab.tsx]"]
        IssueStatusesTab["IssueStatusesTab() [packages/views/settings/components/issue-statuses-tab.tsx]"]
        MembersTab["MembersTab() [packages/views/settings/components/members-tab.tsx]"]
        BillingTab["BillingTab() [packages/views/settings/components/billing-tab.tsx]"]

        LabelsTab["LabelsTab() [packages/views/settings/components/labels-tab.tsx]"]
        PropertiesTab["PropertiesTab() [packages/views/settings/components/properties-tab.tsx]"]
        QuickActionsTab["QuickActionsTab() [packages/views/settings/components/quick-actions-tab.tsx]"]
        WakeupsTab["WakeupsTab() [packages/views/settings/components/wakeups-tab.tsx]"]

        McpTab["McpTab() [packages/views/settings/components/mcp-tab.tsx]"]
        PluginsTab["PluginsTab() [packages/views/settings/components/plugins-tab.tsx]"]

        SettingsPage --> AccountTab
        SettingsPage --> PreferencesTab
        SettingsPage --> TokensTab
        SettingsPage --> NotificationsTab
        SettingsPage --> KeyboardShortcutsTab
        SettingsPage --> WorkspaceTab
        SettingsPage --> IssueStatusesTab
        SettingsPage --> MembersTab
        SettingsPage --> BillingTab
        SettingsPage --> LabelsTab
        SettingsPage --> PropertiesTab
        SettingsPage --> QuickActionsTab
        SettingsPage --> WakeupsTab
        SettingsPage --> McpTab
        SettingsPage --> PluginsTab
    end

    subgraph "Backend_API"
        WSHandler["workspaceHandler [server/internal/handler/workspace.go]"]
        StatusHandler["issueStatusHandler [server/internal/handler/issue_status.go]"]
        MemberHandler["memberHandler [server/internal/handler/workspace_revoke.go]"]
        BillingHandler["cloudBillingHandler [server/internal/handler/cloud_billing.go]"]
        QuickActionHandler["quickActionHandler [server/internal/handler/quick_action.go]"]
    end

    WorkspaceTab -.->|api.updateWorkspace()| WSHandler
    IssueStatusesTab -.->|api.updateIssueStatuses()| StatusHandler
    MembersTab -.->|api.removeMember()| MemberHandler
    BillingTab -.->|api.getBillingStatus()| BillingHandler
    QuickActionsTab -.->|api.listQuickActions()| QuickActionHandler
```

Sources: [packages/views/settings/components/settings-page.tsx:105-208](), [packages/views/settings/components/workspace-tab.tsx:78-161](), [server/internal/handler/workspace.go:42-137](), [server/internal/handler/issue_status.go:1-60](), [server/internal/handler/quick_action.go:1-40]()

---

## Personal Settings Tabs

Personal tabs apply across all workspaces and alter user preferences:

- **Account / Profile (`AccountTab`)**: Manages user identity, avatars, and bio text.
- **Appearance & Preferences (`PreferencesTab`)**: Configures themes (light, dark, system), regional language dictionaries (`en`, `zh-Hans`, `ko`, `ja`, `fr`), timezones, and sticky comment bar behavior [packages/views/locales/en/settings.json:159-203]().
- **API Tokens (`TokensTab`)**: Issues and revokes personal access tokens for CLI and script automation.
- **Notification Preferences (`NotificationsTab`)**: Manages alert routing and mute rules.
- **Keyboard Shortcuts (`KeyboardShortcutsTab`)**: Provides device-local shortcut mapping with conflict warnings against browser/OS bindings [packages/views/locales/en/settings.json:204-224]().

Sources: [packages/views/settings/components/settings-page.tsx:127-169](), [packages/views/locales/en/settings.json:159-224]()

---

## Workspace Settings and Administration

Workspace administration controls tenancy-wide defaults, member rosters, and billing.

### Workspace General (`WorkspaceTab`)
Manages workspace branding (name, slug, avatar) and issue prefixes [packages/views/settings/components/workspace-tab.tsx:61-75](). It also includes deletion flows protected by role checks (owners and admins only) [packages/views/settings/components/settings-page.tsx:187-192]().

### Members Management (`MembersTab`)
Renders the workspace member list, pending invitations, and role assignments [packages/views/settings/components/members-tab.tsx](). Removal triggers backend cleanups (`revokeAndRemoveMember`) which purge associated agent tokens and sessions [server/internal/handler/workspace_revoke.go:43-52]().

### Billing (`BillingTab`)
Integrated conditionally via `BILLING_WORKSPACE_SUBSCRIPTIONS_FLAG`, this tab tracks seat allocations, plan entitlements, issue/autopilot quotas, and redirects to Stripe Billing portals [packages/views/settings/components/billing-tab.tsx:1-500]().

Sources: [packages/views/settings/components/workspace-tab.tsx:61-161](), [server/internal/handler/workspace.go:42-137](), [server/internal/handler/workspace_revoke.go:43-52](), [packages/views/settings/components/billing-tab.tsx:1-500](), [server/internal/handler/cloud_billing.go:1-40]()

---

## Issue Tracking Configuration Tabs

Administrators can tune workflows and issue metadata schemas through dedicated tabs:
- **Issue Statuses (`IssueStatusesTab`)**: Custom workflow statuses grouped by category (`unstarted`, `started`, `done`, `closed`).
- **Labels (`LabelsTab`)**: Workspace-level tagging primitives.
- **Properties (`PropertiesTab`)**: Custom fields for issue filtering.
- **Quick Actions (`QuickActionsTab`)**: Presets for agent-driven comments and prompt executions [packages/views/locales/en/settings.json:107-154]().
- **Wakeups (`WakeupsTab`)**: Global platform rules defining how sub-issue completion stages trigger parent agents [packages/views/locales/en/settings.json:88-105]().

### Diagram: Issue Status Update Data Flow

```mermaid
sequenceDiagram
    participant UI as IssueStatusesTab [packages/views/settings/components/issue-statuses-tab.tsx]
    participant API as ApiClient [packages/core/api/client.ts]
    participant Handler as issueStatusHandler [server/internal/handler/issue_status.go]
    participant DB as IssueStatusDB [server/pkg/db/queries/issue_status.sql]

    UI->>API: updateIssueStatus(statusId, payload)
    API->>Handler: PUT /api/workspaces/{slug}/statuses/{id}
    Handler->>DB: Exec UpdateIssueStatusQuery
    DB-->>Handler: Update success
    Handler-->>API: 200 OK with updated status JSON
    API-->>UI: Invalidate "issue-statuses" queries for new cache
```

Sources: [packages/views/settings/components/settings-page.tsx:149-182](), [server/internal/handler/issue_status.go:1-60](), [packages/views/locales/en/settings.json:2-86]()

---

## Connections and Ecosystem Tabs

Integrations link external tools to the platform:
- **Repositories Tab**: Configures working directories for daemon task execution.
- **Integrations / Channels Tab (`ChannelsTab`)**: Manages chat bots (Slack, WeCom, DingTalk, Lark/Feishu).
- **MCP Tab (`McpTab`)**: Configures Model Context Protocol endpoints.
- **Plugins Tab (`PluginsTab`)**: Manages verified third-party extensions when `PLUGINS_V1_FLAG` is active [packages/views/settings/components/settings-page.tsx:113]().

Sources: [packages/views/settings/components/settings-page.tsx:113-208]()

---

# Page: File Attachments and Storage

# File Attachments and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/config/index.ts](packages/core/config/index.ts)
- [packages/core/drafts/draft-upload.test.ts](packages/core/drafts/draft-upload.test.ts)
- [packages/core/drafts/draft-upload.ts](packages/core/drafts/draft-upload.ts)
- [packages/core/drafts/upload-coordinator.ts](packages/core/drafts/upload-coordinator.ts)
- [packages/core/hooks/use-file-upload.test.ts](packages/core/hooks/use-file-upload.test.ts)
- [packages/core/hooks/use-file-upload.ts](packages/core/hooks/use-file-upload.ts)
- [packages/core/issues/stores/comment-draft-store.ts](packages/core/issues/stores/comment-draft-store.ts)
- [packages/core/platform/auth-initializer.test.tsx](packages/core/platform/auth-initializer.test.tsx)
- [packages/core/platform/auth-initializer.tsx](packages/core/platform/auth-initializer.tsx)
- [packages/core/types/attachment.ts](packages/core/types/attachment.ts)
- [packages/views/editor/attachment.test.tsx](packages/views/editor/attachment.test.tsx)
- [packages/views/editor/attachment.tsx](packages/views/editor/attachment.tsx)
- [packages/views/editor/extensions/file-upload.test.ts](packages/views/editor/extensions/file-upload.test.ts)
- [packages/views/editor/extensions/file-upload.ts](packages/views/editor/extensions/file-upload.ts)
- [packages/views/editor/extensions/image-view.tsx](packages/views/editor/extensions/image-view.tsx)
- [packages/views/editor/hooks/use-inline-media-url.ts](packages/views/editor/hooks/use-inline-media-url.ts)
- [packages/views/editor/use-coordinated-uploads.ts](packages/views/editor/use-coordinated-uploads.ts)
- [packages/views/editor/use-download-attachment.test.tsx](packages/views/editor/use-download-attachment.test.tsx)
- [packages/views/editor/use-download-attachment.ts](packages/views/editor/use-download-attachment.ts)
- [packages/views/rich-content/app-url-link-routing.test.tsx](packages/views/rich-content/app-url-link-routing.test.tsx)
- [packages/views/rich-content/rich-content.tsx](packages/views/rich-content/rich-content.tsx)
- [server/go.mod](server/go.mod)
- [server/go.sum](server/go.sum)
- [server/internal/auth/cloudfront.go](server/internal/auth/cloudfront.go)
- [server/internal/auth/cloudfront_test.go](server/internal/auth/cloudfront_test.go)
- [server/internal/handler/attachment_capability.go](server/internal/handler/attachment_capability.go)
- [server/internal/handler/attachment_capability_test.go](server/internal/handler/attachment_capability_test.go)
- [server/internal/handler/config.go](server/internal/handler/config.go)
- [server/internal/handler/config_test.go](server/internal/handler/config_test.go)
- [server/internal/handler/file.go](server/internal/handler/file.go)
- [server/internal/handler/file_test.go](server/internal/handler/file_test.go)
- [server/internal/storage/s3.go](server/internal/storage/s3.go)
- [server/internal/storage/s3_test.go](server/internal/storage/s3_test.go)
- [server/pkg/db/generated/attachment.sql.go](server/pkg/db/generated/attachment.sql.go)
- [server/pkg/db/queries/attachment.sql](server/pkg/db/queries/attachment.sql)

</details>



Multica provides a robust file attachment system designed for secure, scalable storage and delivery. It supports uploading files to Amazon S3 (or S3-compatible backends like MinIO) and local filesystem storage for development. Files are delivered through Amazon CloudFront using signed URLs to ensure that private workspace data remains inaccessible to unauthorized users.

## System Architecture and Data Flow

The file attachment system spans the Go backend (handling uploads and storage abstraction), the PostgreSQL database (tracking metadata and ownership), and the Next.js frontend.

### High-Level Upload Flow

The following diagram illustrates the lifecycle of a file upload, from the client to the final storage and record creation in PostgreSQL.

**Diagram: File Upload Data Flow**
```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "UploadFile" as API
    participant "Storage" as Storage
    participant "Queries" as DB

    Client->>API: "POST /api/upload-file (Multipart Form)"
    Note over API: "Max 100MB check (maxUploadSize)"
    Note over API: "Sniff Content-Type (DetectContentType & extContentTypes)"
    API->>Storage: "Upload(key, data, contentType, filename)"
    Storage-->>API: "Return URL (link)"
    API->>DB: "CreateAttachment(workspace_id, url, metadata)"
    DB-->>API: "Attachment Record"
    API-->>Client: "200 OK (AttachmentResponse JSON)"
```
Sources: [server/internal/handler/file.go:27-40](), [server/internal/storage/storage.go:1-21](), [server/internal/handler/file.go:157-203]()

## Backend Implementation

### UploadFile Handler

The `UploadFile` handler in `server/internal/handler/file.go` is the primary entry point for file uploads. It enforces:

- A maximum upload size of 100MB (`maxUploadSize`) to prevent excessively large file uploads [server/internal/handler/file.go:38-38]().
- Parsing multipart form data with memory limit.
- Detecting the file's content type by sniffing the initial bytes with Go's `http.DetectContentType`, correcting mismatches for certain extensions via the `extContentTypes` map (e.g., `.svg`, `.json`, `.wasm`) [server/internal/handler/file.go:27-36]() [server/internal/handler/file.go:157-183]().

The handler generates a unique identifier for the attachment using UUIDv7 for global uniqueness and temporal ordering. Workspace context is extracted from headers like `X-Workspace-ID` or `X-Workspace-Slug` for proper multi-tenant isolation. After successful storage upload, it creates a DB record linking the attachment to relevant entities (issue, comment, chat session/message) and returns a well-structured JSON response representing the attachment with URLs and metadata [server/internal/handler/file.go:176-203]().

### Storage Interface and Backends

Multica abstracts file storage into a `Storage` interface implemented by backends allowing flexible deployment.

#### S3 Storage Backend

Implemented by `S3Storage` (`server/internal/storage/s3.go`), this backend configures via environment variables:

- `S3_BUCKET` (required),
- `S3_REGION` (default `us-west-2`),
- AWS credentials (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) or default chain,
- Optional `AWS_ENDPOINT_URL` for S3-compatible services like MinIO,
- An optional CloudFront CDN domain (`CLOUDFRONT_DOMAIN`) for signed URL generation using RSA signatures [server/internal/storage/s3.go:33-106]().

Key features:

- Uploads use `Content-Disposition: inline` for media types (images, video, audio, PDF) to enable browser inline rendering and `attachment` disposition otherwise for download.
- Returned URLs can rewrite hostnames to the configured CDN domain when set, to serve files via CloudFront [server/internal/storage/s3.go:108-110]().

#### Local Storage Backend

Designed for self-hosting and development, `LocalStorage` stores files on disk and serves them via HTTP:

- Configured via `LOCAL_UPLOAD_DIR` (default `./data/uploads`).
- Optional base URL for public access using `LOCAL_UPLOAD_BASE_URL`.
- Validates keys to prevent directory traversal attacks.
- Writes are atomic, using staging temp files renamed into place to avoid partial writes.
- Stores file metadata in sidecar `.meta.json` files to preserve original filename and content type for accurate download headers.

Sources: [server/internal/handler/file.go:27-203](), [server/internal/storage/s3.go:33-110]()

## Secure Delivery and URL Persistence

### Attachment URL Types

Multica differentiates several URL forms used in attachment responses for security and UX:

| URL Type | Description | Persistable? |
| --- | --- | --- |
| `URL` | Raw storage URL (e.g., S3 object or local file path). May require authorization or be private. | No |
| `DownloadURL` | Short-lived signed URL for direct downloading or media inline loading (e.g., CloudFront-signed). | No, has TTL and must not persist |
| `AttachmentDownloadURL` | Credential-free URL forcing attachment download behavior (`Content-Disposition: attachment`). | No, ephemeral, only single-item |
| `MarkdownURL` | Durable absolute URL intended for persistence in markdown bodies (issue descriptions, comments). | Yes, stable and long-lived |

The `MarkdownURL` is computed by `buildMarkdownURL` which ensures references in markdown do not expire or break, preferring public URLs or stable in-app proxy endpoints signed on-demand [server/internal/handler/file.go:61-112]() [server/internal/handler/file.go:265-296]().

### CloudFront Signed URLs

When the deployment configures a CloudFront distribution domain (`CLOUDFRONT_DOMAIN`), the system generates signed URLs restricting unauthorized access by embedding expiration timestamps and policies. This signing uses RSA-SHA1 signatures implemented in `server/internal/auth/cloudfront.go`. The signed URLs typically have a TTL of 30 minutes (`defaultAttachmentDownloadURLTTL`) [server/internal/handler/file.go:40-40]().

### Client Capability for Stable URLs

To enhance performance and cacheability on clients (such as agents), Multica uses an HTTP request header `X-Client-Capabilities: stable_attachment_urls` to signal that the client can handle stable, proxy-based `/api/attachments/{id}/download` URLs instead of expensive CloudFront-signed URLs in bulk list responses [server/internal/handler/file.go:130-152]().

Benefits:

- Avoids per-attachment RSA signing on every list response.
- Reduces payload size and CPU usage.
- Ensures URLs are cache-friendly and stable.

In this mode, only the single-attachment endpoint returns signed URLs for download buttons or inline media [server/internal/handler/file.go:130-152]().

Sources: [server/internal/handler/file.go:38-152](), [server/internal/handler/config.go:13-35]()

## Database Model

The `attachment` table tracks each file with rich linkages and metadata:

| Field | Type | Description |
| --- | --- | --- |
| `id` | UUID (UUIDv7) | Primary key, sortable by creation time |
| `workspace_id` | UUID | Workspace for multi-tenant isolation |
| `issue_id` | UUID, nullable | Linked to an issue (optional) |
| `comment_id` | UUID, nullable | Linked to a comment (optional) |
| `chat_session_id` | UUID, nullable | Linked to a chat session (optional) |
| `chat_message_id` | UUID, nullable | Linked to a chat message (optional) |
| `task_id` | UUID, nullable | Linked to agent tasks (optional) |
| `source_context_id` | UUID, nullable | Context of snapshot source attachments |
| `uploader_type` | String | 'member' or 'agent' |
| `uploader_id` | UUID | ID of uploader (user or agent) |
| `filename` | String | Original filename |
| `url` | String | Storage object URL |
| `content_type` | String | MIME content type |
| `size_bytes` | BigInt | File byte size |
| `created_at` | Timestamp | Creation timestamp |

Upon attachment creation, the system updates revision numbers on linked issues or comments to keep frontend cache coherency [server/pkg/db/generated/attachment.sql.go:109-182]().

Sources: [server/pkg/db/generated/attachment.sql.go:109-182]()

## Code Entity Association

This diagram bridges the conceptual file attachment system components to their key Go code entities for easy code navigation and understanding.

```mermaid
classDiagram
    class "UploadFileHandler" {
        +func UploadFile(w http.ResponseWriter, r *http.Request)
        +func attachmentToResponse(a Attachment, mode attachmentURLMode) AttachmentResponse
        +func buildMarkdownURL(a Attachment, id string) string
    }
    class "Storage" {
        <<interface>>
        +Upload(ctx context.Context, key string, data []byte, contentType string, filename string) (string, error)
        +UploadStream(ctx context.Context, key string, reader io.Reader, size int64, contentType string, filename string) (string, error)
        +GetReader(ctx context.Context, key string) (io.ReadCloser, error)
        +Delete(ctx context.Context, key string)
        +KeyFromURL(rawURL string) string
        +CdnDomain() string
    }
    class "S3Storage" {
        +client *s3.Client
        +bucket string
        +cdnDomain string
        +endpointURL string
        +usePathStyle bool
    }
    class "LocalStorage" {
        +uploadDir string
        +baseURL string
    }
    class "AttachmentResponse" {
        +ID string
        +WorkspaceID string
        +IssueID *string
        +CommentID *string
        +ChatSessionID *string
        +Filename string
        +URL string
        +DownloadURL string
        +MarkdownURL string
        +ContentType string
        +SizeBytes int64
        +CreatedAt string
    }
    class "Attachment" {
        +ID pgtype.UUID
        +WorkspaceID pgtype.UUID
        +IssueID pgtype.UUID
        +CommentID pgtype.UUID
        +UploaderType string
        +UploaderID pgtype.UUID
        +Filename string
        +Url string
        +ContentType string
        +SizeBytes int64
        +CreatedAt pgtype.Timestamptz
        +ChatSessionID pgtype.UUID
        +ChatMessageID pgtype.UUID
        +TaskID pgtype.UUID
        +SourceContextID pgtype.UUID
    }

    UploadFileHandler --> Storage : "Uses to upload/delete files"
    Storage <|.. S3Storage : "S3 Storage implementation"
    Storage <|.. LocalStorage : "Local Storage implementation"
    UploadFileHandler ..> AttachmentResponse : "Converts DB model to API response"
    UploadFileHandler ..> Attachment : "Manages DB Attachment entities"
```
Sources: [server/internal/handler/file.go:61-112](), [server/internal/storage/s3.go:24-31](), [server/pkg/db/generated/attachment.sql.go:125-143]()

## Frontend Integration

The Next.js frontend manages file uploads and renders attachments with rich previews and editing features.

### Rendering and Preview Components

The `Attachment` React component (`packages/views/editor/attachment.tsx`) renders attachments uniformly across issues, comments, and chat:

- Accepts inputs either as full `Attachment` records from the backend, partial URL+filename pairs, or in-flight uploads with progress [packages/views/editor/attachment.tsx:59-91]().
- Determines the preview kind (image, video, audio, pdf, markdown, html, text, table, structured data) using `getPreviewKind` [packages/views/editor/attachment.tsx:54-54]().
- Normalizes URLs via helper utilities to ensure stable resource loading in desktop and mobile contexts, accommodating potential differences between API host and frontend host origins [packages/views/editor/attachment.tsx:123-163]().

Sources: [packages/views/editor/attachment.tsx:30-163](), [packages/core/platform/auth-initializer.tsx:61-71]()

## Attachment Linking and Ownership

Attachments link tightly to their owning entities in the database, managed by backend queries:

- `BindChatAttachmentsToMessage` binds task-scoped attachments produced by AI agents to the assistant reply message [server/pkg/db/generated/attachment.sql.go:14-36]().
- `CountUnboundChatAttachmentsForTask` counts how many files are still unbound to verify task output completion [server/pkg/db/generated/attachment.sql.go:56-79]().

This linkage ensures integrity of ownership and lifecycle management of attachments embedded in issues, comments, or chat.

Sources: [server/pkg/db/generated/attachment.sql.go:14-79]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/keyboard-shortcuts.test.ts](apps/desktop/src/main/keyboard-shortcuts.test.ts)
- [apps/desktop/src/main/keyboard-shortcuts.ts](apps/desktop/src/main/keyboard-shortcuts.ts)
- [apps/desktop/src/preload/index.d.ts](apps/desktop/src/preload/index.d.ts)
- [apps/desktop/src/preload/index.ts](apps/desktop/src/preload/index.ts)
- [apps/desktop/src/renderer/src/App.tsx](apps/desktop/src/renderer/src/App.tsx)
- [apps/desktop/src/shared/main-renderer-messages.ts](apps/desktop/src/shared/main-renderer-messages.ts)
- [packages/core/shortcuts/definitions.test.ts](packages/core/shortcuts/definitions.test.ts)
- [packages/core/shortcuts/definitions.ts](packages/core/shortcuts/definitions.ts)
- [packages/views/locales/en/settings.json](packages/views/locales/en/settings.json)
- [packages/views/locales/fr/settings.json](packages/views/locales/fr/settings.json)
- [packages/views/locales/ja/settings.json](packages/views/locales/ja/settings.json)
- [packages/views/locales/ko/settings.json](packages/views/locales/ko/settings.json)
- [packages/views/locales/zh-Hans/settings.json](packages/views/locales/zh-Hans/settings.json)
- [packages/views/settings/components/keyboard-shortcuts-tab.tsx](packages/views/settings/components/keyboard-shortcuts-tab.tsx)
- [server/internal/handler/quick_action.go](server/internal/handler/quick_action.go)

</details>



The Multica Desktop application is an Electron-based client that wraps the core Next.js frontend and integrates with a local Go-based agent daemon. It provides a native desktop experience featuring multi-tab navigation, deep-link support for authentication and invites, and an automated lifecycle manager for the `multica` CLI daemon process.

## High-Level Architecture

The desktop app embraces the canonical Electron three-process model, augmented with a daemon manager for the local CLI runtime:

1. **Main Process**  
   Runs the application lifecycle management, native window creation, auto-update checks, and daemon manager responsible for spawning and monitoring the `multica` CLI. This is primarily implemented in `apps/desktop/src/main/index.ts` [apps/desktop/src/main/index.ts:1-122]().

2. **Preload Script**  
   Acts as a secure, strongly-typed IPC bridge exposing APIs (`desktopAPI`, `daemonAPI`, `updaterAPI`) from the main process to the renderer. The preload script handles synchronous fetching of metadata such as app version and runtime config, listens for deep links, native events, and requests from the renderer. Implemented in `apps/desktop/src/preload/index.ts` [apps/desktop/src/preload/index.ts:1-154]() and typed in `apps/desktop/src/preload/index.d.ts` [apps/desktop/src/preload/index.d.ts:1-123]().

3. **Renderer Process**  
   Runs the Next.js React frontend adapted for desktop via custom navigation, tab systems, and OS integrations like notifications and accelerators. The UI is rendered with enhanced desktop layouts, tab lifecycle management, and native overlays. The entry is the `App.tsx` React component in `apps/desktop/src/renderer/src/App.tsx` [apps/desktop/src/renderer/src/App.tsx:1-155]().

4. **Daemon Manager**  
   A subsystem inside the main process to manage the `multica` CLI: bootstrap installation, runtime config sync, child process spawning, and authentication. It ensures that the local agent daemon is running and coordinates its lifecycle with the Electron app. See `daemon-manager.ts` (referenced in main/index.ts) [apps/desktop/src/main/index.ts:8]().

### Architecture Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Electron Main Process [apps/desktop/src/main]"
        Main["index.ts"]
        DaemonMgr["daemon-manager.ts"]
        Updater["updater.ts"]
        KeyboardShortcuts["keyboard-shortcuts.ts: handleAppShortcut"]
    end

    subgraph "Preload IPC Bridge [apps/desktop/src/preload]"
        Preload["index.ts (desktopAPI, daemonAPI interface)"]
    end

    subgraph "Electron Renderer [apps/desktop/src/renderer]"
        RendererApp["AppContent (App.tsx)"]
        DesktopShell["DesktopShell (desktop-layout.tsx)"]
        TabStore["useTabStore (tab state management)"]
    end

    subgraph "Local System"
        CLI["multica CLI (Go daemon running locally)"]
        FileSystem["~/.multica directory (runtime config, cache)"]
    end

    Main -- "ipcMain/ipcRenderer IPC" --> Preload
    Preload -- "contextBridge safe API" --> RendererApp
    RendererApp -- "renders UI with tab and window management" --> DesktopShell
    Main -- "manages lifecycle of daemon" --> DaemonMgr
    DaemonMgr -- "child_process.spawn" --> CLI
    DaemonMgr -- "writes config files" --> FileSystem
    Main -- "registers" --> KeyboardShortcuts
    KeyboardShortcuts -- "keyboard accelerators (Cmd/Ctrl+W, etc)" --> Main
```
Sources:
- `apps/desktop/src/main/index.ts:1-122`
- `apps/desktop/src/preload/index.ts:1-154`
- `apps/desktop/src/renderer/src/App.tsx:1-155`
- `apps/desktop/src/main/keyboard-shortcuts.ts:1-123`

---

## Main Subsystems Overview

### 9.1 Electron Shell and IPC

The Electron shell (main process) manages native OS integration concerns, providing a secure environment for the renderer to interact with system APIs. Its responsibilities include:

- App lifecycle and window creation, including persistent window state and immersive fullscreen mode.  
- PATH normalization on macOS/Linux for CLI execution via the user shell environment (`fixPath()`), circumventing minimal inherited environments [apps/desktop/src/main/index.ts:110-129]().  
- Handling deep links for application-specific protocols (e.g., `multica://auth/callback`, `multica://invite/`) [apps/desktop/src/renderer/src/App.tsx:138-155]().  
- Single-instance lock to avoid multiple app instances, normalizing window creation and focus behavior.  
- Keyboard shortcut registration and global window commands (`Cmd/Ctrl+W`, open settings) managed in `apps/desktop/src/main/keyboard-shortcuts.ts` [apps/desktop/src/main/keyboard-shortcuts.ts:40-123]().  
- Context isolation and exposure of minimal, typed APIs via a preload script bridge [apps/desktop/src/preload/index.ts:103-163]().  
- Management of freeze/crash breadcrumbs for telemetry integration [apps/desktop/src/main/index.ts:36-41]().  

For full details, see [Electron Shell and IPC](#9.1).

Sources:
- `apps/desktop/src/main/index.ts:1-129`
- `apps/desktop/src/preload/index.ts:103-163`
- `apps/desktop/src/main/keyboard-shortcuts.ts:40-123`

### 9.2 Desktop Navigation and Tab System

The renderer process adapts and extends the core web UI stack (`@multica/views` and `@multica/core`) to fit desktop app patterns:

- Implements a multi-tab model via a Zustand-based `useTabStore`, persisting tab state separately by workspace scope [apps/desktop/src/renderer/src/App.tsx:69-84]().  
- Provides a `TabBar` component that integrates with keyboard-driven tab switching and shortcuts [apps/desktop/src/renderer/src/App.tsx:22]().  
- Routes and navigation are adapted via `NavigationAdapter` to mediate desktop views and window overlays.  
- Supports dedicated native windows for issues apart from the main tabbed interface, with session-awareness and auth recovery handling [apps/desktop/src/renderer/src/App.tsx:88-105]().  
- Responsive and state-driven sidebar/sidebar-toggle with animated transitions.  
- OS notifications bridge that syncs unread inbox counts to dock/taskbar badges and routes notification clicks to the corresponding inbox item focused in the correct workspace.  

For full details, see [Desktop Navigation and Tab System](#9.2).

Sources:
- `apps/desktop/src/renderer/src/App.tsx:18-105`

### 9.3 Desktop Daemon Manager and Auto-Update

A vital integration point of the desktop app is automatic management of the local `multica` CLI:

- The daemon manager component (in the main process) bootstraps the CLI binary if missing or outdated, downloads updates as needed, and spawns the process as a child [apps/desktop/src/main/index.ts:7-12]().  
- Synchronizes configuration, API URLs, and authentication tokens with the renderer to ensure smooth agent runs [apps/desktop/src/renderer/src/App.tsx:128-132]().  
- Uses the `electron-updater` package for auto-update checking, notification, and installation prompts [apps/desktop/src/main/index.ts:7]().  
- Supports CLI logging, diagnostic streams, and retries on failure.  
- Packaging and release workflows are handled with `electron-builder`, with explicit pipeline scripts for bundling the CLI (`bundle-cli.mjs`) and installer assets.  

For full details, see [Desktop Daemon Manager and Auto-Update](#9.3).

Sources:
- `apps/desktop/src/main/index.ts:7-12`
- `apps/desktop/src/renderer/src/App.tsx:128-132`

---

## Desktop Build and Packaging

The desktop app is built using an Electron + Vite configuration optimized for multi-platform targets. Packaging is performed with `electron-builder`:

| Feature                | Entity / File                                  |
|------------------------|-----------------------------------------------|
| Vite Build Config      | `apps/desktop/electron.vite.config.ts`         |
| Preload IPC Bridge     | `apps/desktop/src/preload/index.ts`            |
| Auto-Updater Logic     | `apps/desktop/src/main/updater.ts`             |
| Main Process Entrypoint| `apps/desktop/src/main/index.ts`                |
| CLI Bundling Pipeline  | `apps/desktop/scripts/bundle-cli.mjs`           |

### Packaging & Update Flow Diagram

```mermaid
graph LR
    BuildElectron["electron-vite build"]
    PackElectron["electron-builder packaging"]
    Artifact["Setup Artifacts (.exe, .dmg, AppImage)"]
    UpdateChecker["setupAutoUpdater (updater.ts)"]
    GitHubReleases["GitHub Releases API"]
    UpdateNotification["UpdateNotification UI (App.tsx)"]

    BuildElectron --> PackElectron
    PackElectron --> Artifact
    UpdateChecker -- "check updates" --> GitHubReleases
    GitHubReleases -- "send update metadata" --> UpdateChecker
    UpdateChecker -- "on update available" --> UpdateNotification
```
Sources:
- `apps/desktop/src/main/index.ts:7`
- `apps/desktop/src/renderer/src/App.tsx:17`

---

## Summary

The Multica Desktop application tightly integrates the Electron main process (managing the native environment, local CLI daemon, and native features), preload IPC bridges (ensuring secure and efficient communication), and an adapted React renderer (providing a full-featured multi-tab UI closely aligned with the web app). The local daemon manager and auto-update services allow seamless local agent management and smooth update experiences.

For full details about each core area, see the respective child pages:

- [Electron Shell and IPC](#9.1)  
- [Desktop Navigation and Tab System](#9.2)  
- [Desktop Daemon Manager and Auto-Update](#9.3)  

---

**Sources:**  
- [apps/desktop/src/main/index.ts:1-129]()  
- [apps/desktop/src/preload/index.ts:1-163]()  
- [apps/desktop/src/preload/index.d.ts:1-123]()  
- [apps/desktop/src/renderer/src/App.tsx:1-155]()  
- [apps/desktop/src/main/keyboard-shortcuts.ts:40-123]()

---

# Page: Electron Shell and IPC

# Electron Shell and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/.gitignore](apps/desktop/.gitignore)
- [apps/desktop/electron.vite.config.ts](apps/desktop/electron.vite.config.ts)
- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/keyboard-shortcuts.test.ts](apps/desktop/src/main/keyboard-shortcuts.test.ts)
- [apps/desktop/src/main/keyboard-shortcuts.ts](apps/desktop/src/main/keyboard-shortcuts.ts)
- [apps/desktop/src/preload/index.d.ts](apps/desktop/src/preload/index.d.ts)
- [apps/desktop/src/preload/index.ts](apps/desktop/src/preload/index.ts)
- [apps/desktop/src/renderer/index.html](apps/desktop/src/renderer/index.html)
- [apps/desktop/src/renderer/src/App.tsx](apps/desktop/src/renderer/src/App.tsx)
- [apps/desktop/src/renderer/src/globals.css](apps/desktop/src/renderer/src/globals.css)
- [apps/desktop/src/renderer/src/main.tsx](apps/desktop/src/renderer/src/main.tsx)
- [apps/desktop/src/shared/main-renderer-messages.ts](apps/desktop/src/shared/main-renderer-messages.ts)
- [apps/desktop/tsconfig.json](apps/desktop/tsconfig.json)
- [apps/desktop/tsconfig.node.json](apps/desktop/tsconfig.node.json)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/components/google-analytics.test.tsx](apps/web/components/google-analytics.test.tsx)
- [apps/web/components/google-analytics.tsx](apps/web/components/google-analytics.tsx)
- [apps/web/config/google-analytics.test.ts](apps/web/config/google-analytics.test.ts)
- [apps/web/config/google-analytics.ts](apps/web/config/google-analytics.ts)
- [apps/web/lib/google-analytics.ts](apps/web/lib/google-analytics.ts)
- [deploy/helm/multica/templates/frontend.yaml](deploy/helm/multica/templates/frontend.yaml)
- [packages/core/shortcuts/definitions.test.ts](packages/core/shortcuts/definitions.test.ts)
- [packages/core/shortcuts/definitions.ts](packages/core/shortcuts/definitions.ts)
- [packages/views/locales/en/settings.json](packages/views/locales/en/settings.json)
- [packages/views/locales/fr/settings.json](packages/views/locales/fr/settings.json)
- [packages/views/locales/ja/settings.json](packages/views/locales/ja/settings.json)
- [packages/views/locales/ko/settings.json](packages/views/locales/ko/settings.json)
- [packages/views/locales/zh-Hans/settings.json](packages/views/locales/zh-Hans/settings.json)
- [packages/views/settings/components/keyboard-shortcuts-tab.tsx](packages/views/settings/components/keyboard-shortcuts-tab.tsx)
- [server/internal/handler/quick_action.go](server/internal/handler/quick_action.go)

</details>



The Multica desktop application is built on Electron, providing a native wrapper for the web frontend while managing a local agent daemon. It employs a multi-process architecture consisting of a **Main Process** (Node.js) for system-level operations and a **Renderer Process** (Chromium) for the user interface. Communication between these layers is governed by a secure Inter-Process Communication (IPC) bridge defined in the preload scripts.

## Main Process and Shell Environment

The entry point for the desktop application is `apps/desktop/src/main/index.ts`. This process manages the application lifecycle, window creation, and native system integrations.

### PATH Normalization

On macOS and Linux, GUI applications often inherit a minimal `PATH` from `launchd` that lacks user-defined shell configurations (e.g., Homebrew, nvm, `~/.local/bin`). To ensure the bundled Multica CLI can locate agent binaries like `claude`, `codex`, or `opencode`, the main process recovers the user's login shell `PATH` using `fixPath()` [apps/desktop/src/main/index.ts:116-117](). It also appends common installation locations such as `/opt/homebrew/bin`, `/usr/local/bin`, and the user's local bin directory to `process.env.PATH` via `appendMissingPathDirs` [apps/desktop/src/main/index.ts:124-128](). This normalization occurs before any `child_process.spawn` calls to ensure the environment is correctly configured for the daemon and other utilities [apps/desktop/src/main/index.ts:116-129]().

### Single Instance Lock and Multi-Worktree Isolation

The application employs `app.requestSingleInstanceLock()` to enforce a single instance running at a time, preventing simultaneous instances that could corrupt shared data or cause user confusion.

For development and advanced users, **worktree isolation** is implemented using the environment variable `DESKTOP_APP_SUFFIX`. This suffix is appended to the app's internal name and modifies the `userData` directory path, enabling parallel instances of Multica with isolated data stores—useful for canaries or multiple feature branches.

On a second instance launch, the main process detects the existing lock and:
- Focuses the existing main window,
- Passes any deep link or window requests to the original instance,
- Prevents multiple app windows from conflicting.

### Deep Links (multica://) Handling

A custom protocol `multica://` is registered to intercept links related to:
- Authentication callbacks (`multica://auth/callback?token=...`)
- Invitations (`multica://invite/[id]`)

The main process parses these deep links on launch or resume and dispatches them to the renderer process via the IPC bridge.

### Download and External URL Handling

The main process also manages native OS dialogs for downloading files and opening external URLs securely. The `installDownloadSaveDialogHandler` registers handlers on the session to present a save dialog defaulting to the user's Downloads folder [apps/desktop/src/main/index.ts:78-87](). External URLs are validated before being opened via the OS shell to prevent unsafe usage [apps/desktop/src/main/index.ts:15-15]().

### Summary: Main Process Responsibilities

| Responsibility              | Details                                                  |
|-----------------------------|----------------------------------------------------------|
| App lifecycle               | Initialize, create and manage windows                    |
| Single instance enforcement | Prevents multiple runs, focuses existing window          |
| PATH normalization          | Fixes $PATH to include shell paths for CLI tools         |
| Deep link routing           | Parse and forward multica:// URLs                         |
| Secure external URL open    | Validates URLs before opening in system browser          |
| Download handling           | Shows save dialogs for downloads                          |
| Worktree isolation          | Allows environment-suffix isolated userData directories  |

Sources:  
[apps/desktop/src/main/index.ts:1-129]()  

---

## Preload IPC Bridge and Security

The preload script (`apps/desktop/src/preload/index.ts`) acts as a secure, curated bridge exposing Electron IPC APIs to the renderer. It uses `contextBridge.exposeInMainWorld` to attach a controlled API surface (`desktopAPI`, `daemonAPI`, `updaterAPI`) to the window object without allowing direct Node.js access.

### Synchronous Metadata Exposure

To bootstrap the renderer with minimal latency, the preload fetches static app metadata synchronously before the renderer loads:

- Application version and normalized OS platform are sent via `ipcRenderer.sendSync("app:get-info")` [apps/desktop/src/preload/index.ts:39-53]().
- System locale is passed via a command-line argument (`--multica-locale=`) into `process.argv` to avoid async IPC calls for locale detection [apps/desktop/src/preload/index.ts:76-79]().
- Runtime configuration (backend URLs, etc.) is fetched synchronously but may be pending on startup [apps/desktop/src/preload/index.ts:55-68]().

### Exposed API Namespaces and Methods

| Namespace     | Purpose                                 | Select Key Methods                             |
|---------------|-----------------------------------------|-----------------------------------------------|
| `desktopAPI`  | App info, deep link events, window context | `appInfo`, `windowContext`, `onAuthToken`, `onInviteOpen`, `openExternal`, `showNotification`, `downloadURL`, `setRendererRouteContext` |
| `daemonAPI`   | Local agent daemon management            | `start`, `stop`, `getStatus`, `syncToken`, `reauthenticate`, `onStatusChange`                      |
| `updaterAPI`  | Auto-update lifecycle control             | `onUpdateAvailable`, `checkForUpdates`, `downloadUpdate`, `installUpdate`                          |

The IPC bridge also exposes utilities for the renderer to:
- Read and acknowledge freeze/crash breadcrumbs emitted by the main process to support analytics flushing,
- Report authenticated user sessions to coordinate lifecycle events like closing stale issue windows,
- Listen for native window navigation gestures on macOS,
- Provide APIs for opening folder pickers and filesystem validations.

Sources:  
[apps/desktop/src/preload/index.ts:1-163]()  
[apps/desktop/src/preload/index.d.ts:21-123]()  

---

## Deep-Link Handling

Multica supports custom protocol deep linking with the scheme `multica://`. This enables external links to:

- Trigger authentication completions,
- Open workspace invitations,
- Initiate specific window contexts or actions.

### Workflow

1. **OS receives deep link** (e.g., from browser redirect or external app).
2. **Main process captures URL** on startup or secondary invocation via Electron’s `second-instance` event.
3. **URL parsing** extracts the command (e.g., `auth/callback`, `invite/<id>`).
4. **Main process dispatches parsed message** to the main renderer window via IPC channels:
   - `auth:token` for login tokens,
   - `invite:open` for invitation UIs.
5. **Renderer listens** via the preload API and triggers UI or store updates.
6. **Auth store triggers backend synchronization and UI state update** on login.

### Deep-Link Dataflow Diagram: Deep Link Processing Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant OS as "OperatingSystem"
    participant Main as "index.ts:handleDeepLink()"
    participant Preload as "preload/index.ts:onAuthToken()"
    participant App as "App.tsx:onAuthToken Effect"
    participant Store as "useAuthStore:loginWithToken()"

    OS->>Main: "multica://auth/callback?token=JWT"
    Main->>Main: "parseDeepLinkRequest(url)"
    Main->>Preload: "sendMainRendererMessage('auth:token', JWT)"
    Preload->>App: "callback(token)"
    App->>Store: "loginWithToken(token)"
    Store->>App: "State Hydrated & Authenticated"
```

Sources:  
[apps/desktop/src/main/index.ts:131-206]()  
[apps/desktop/src/preload/index.ts:145-146]()  
[apps/desktop/src/renderer/src/App.tsx:147-158]()

---

## Keyboard Shortcuts and IPC Integration

Keyboard shortcut definitions used throughout Multica are centralized in `packages/core/shortcuts/definitions.ts`. These define logical actions and default key chords with platform-aware modifier handling.

### Desktop Specific Shortcut Integration

While most shortcuts are handled in the renderer, the Electron main process listens for global keyboard events (e.g., Cmd/Ctrl+W, Cmd/Ctrl+number tabs, Cmd/Ctrl+, for settings). These native accelerators are forwarded via IPC to preload listeners and then dispatched into React state management stores like `useTabStore`.

### Shortcut Definitions Key Details

- Actions are uniquely identified (e.g., `toggleChat`, `goSettings`, `createIssue`) with metadata including:
  - `defaultShortcut` (e.g., Mod+K),
  - `category` (general, navigation),
  - `allowInEditable` (whether the shortcut should fire inside input fields).
- `primary` modifier corresponds to Command on macOS, Control on Windows/Linux.
- Strict equality and platform distinctions are enforced [packages/core/shortcuts/definitions.ts:79-123]().

### Diagram: IPC Entity Mapping (Code Entity Space)

```mermaid
graph TD
    subgraph "MainProcessSpace"
        M_IDX["apps/desktop/src/main/index.ts"]
        M_DM["apps/desktop/src/main/daemon-manager.ts"]
        M_UPD["apps/desktop/src/main/updater.ts"]
    end

    subgraph "PreloadBridgeSpace"
        P_DAPI["desktopAPI (preload/index.ts)"]
        P_DAEM["daemonAPI (preload/index.ts)"]
    end

    subgraph "RendererSpace"
        R_APP["apps/desktop/src/renderer/src/App.tsx"]
        R_AUTH["useAuthStore"]
        R_TAB["useTabStore"]
    end

    M_IDX -- "ipcMain.sendSync('app:get-info')" --> P_DAPI
    M_DM -- "ipcMain.handle('daemon:start')" --> P_DAEM
    P_DAPI -- "window.desktopAPI" --> R_APP
    P_DAEM -- "window.daemonAPI" --> R_APP
    R_APP -- "loginWithToken()" --> R_AUTH
    R_APP -- "closeActiveTab()" --> R_TAB
```

Sources:  
[packages/core/shortcuts/definitions.ts:1-181]()  
[apps/desktop/src/renderer/src/App.tsx:1-186]()  
[apps/desktop/src/preload/index.ts:103-163]()  
[apps/desktop/src/main/index.ts:1-173]()  

---

## Renderer Bootstrap and Sync

The renderer React application (`apps/desktop/src/renderer/src/App.tsx`) is bootstrapped with synchronized state from the main process and local daemon.

### Key Initialization Steps

1. **Prepare API client** by passing the backend API URL to the local daemon manager (`window.daemonAPI.setTargetApiUrl`) to select the correct CLI profile [apps/desktop/src/renderer/src/App.tsx:128-131]().

2. **Deep link token syncing**:
   - Listens for `auth:token` events via the preload bridge,
   - Invokes `useAuthStore.loginWithToken()` to hydrate user state from backend,
   - Seeds React Query with workspace data to avoid extra refetching [apps/desktop/src/renderer/src/App.tsx:147-158]().

3. **Daemon token sync and connection management** to allow seamless agent task orchestration [apps/desktop/src/renderer/src/App.tsx:24-25]().

4. **Tab close shortcut (Cmd/Ctrl+W)** is wired via `window.desktopAPI.onCloseActiveTab()`, mapped to tab store logic that closes active tabs or the window if no more tabs exist [apps/desktop/src/renderer/src/App.tsx:62-86]().

### Dedicated Issue Windows

The app distinguishes between the main window (tabs) and dedicated issue windows by parsing runtime launch arguments (`windowContext`), enabling native modal experiences optimized for issue detail views [apps/desktop/src/renderer/src/App.tsx:88-105]().

Sources:  
[apps/desktop/src/renderer/src/App.tsx:1-186]()  

---

# Summary

The Electron shell orchestrates the native desktop experience for Multica by:

- Normalizing runtime environment variables for CLI daemon operability,
- Enforcing single instance and per-worktree isolation to avoid conflicts,
- Handling custom deep links securely to support seamless authentication and invitations,
- Providing a tightly scoped, synchronous IPC bridge for secure main-renderer communication,
- Managing keyboard shortcuts bridging native OS events to the renderer's React stores,
- Coordinating renderer startup state syncing with daemon and backend via IPC channels.

---

# Page: Desktop Navigation and Tab System

# Desktop Navigation and Tab System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/src/App.auth-recovery.test.tsx](apps/desktop/src/renderer/src/App.auth-recovery.test.tsx)
- [apps/desktop/src/renderer/src/components/desktop-layout.test.tsx](apps/desktop/src/renderer/src/components/desktop-layout.test.tsx)
- [apps/desktop/src/renderer/src/components/desktop-layout.tsx](apps/desktop/src/renderer/src/components/desktop-layout.tsx)
- [apps/desktop/src/renderer/src/components/desktop-layout.workspace-gate.test.tsx](apps/desktop/src/renderer/src/components/desktop-layout.workspace-gate.test.tsx)
- [apps/desktop/src/renderer/src/components/tab-bar.test.tsx](apps/desktop/src/renderer/src/components/tab-bar.test.tsx)
- [apps/desktop/src/renderer/src/components/tab-bar.tsx](apps/desktop/src/renderer/src/components/tab-bar.tsx)
- [apps/desktop/src/renderer/src/components/tab-content.tsx](apps/desktop/src/renderer/src/components/tab-content.tsx)
- [apps/desktop/src/renderer/src/components/window-toolbar.test.tsx](apps/desktop/src/renderer/src/components/window-toolbar.test.tsx)
- [apps/desktop/src/renderer/src/components/window-toolbar.tsx](apps/desktop/src/renderer/src/components/window-toolbar.tsx)
- [apps/desktop/src/renderer/src/hooks/use-navigation-input-bindings.test.tsx](apps/desktop/src/renderer/src/hooks/use-navigation-input-bindings.test.tsx)
- [apps/desktop/src/renderer/src/hooks/use-tab-history.ts](apps/desktop/src/renderer/src/hooks/use-tab-history.ts)
- [apps/desktop/src/renderer/src/hooks/use-tab-selection-shortcut.test.tsx](apps/desktop/src/renderer/src/hooks/use-tab-selection-shortcut.test.tsx)
- [apps/desktop/src/renderer/src/platform/navigation.test.tsx](apps/desktop/src/renderer/src/platform/navigation.test.tsx)
- [apps/desktop/src/renderer/src/platform/navigation.tsx](apps/desktop/src/renderer/src/platform/navigation.tsx)
- [apps/desktop/src/renderer/src/platform/session-teardown.test.ts](apps/desktop/src/renderer/src/platform/session-teardown.test.ts)
- [apps/desktop/src/renderer/src/platform/session-teardown.ts](apps/desktop/src/renderer/src/platform/session-teardown.ts)
- [apps/desktop/src/renderer/src/stores/tab-store.test.ts](apps/desktop/src/renderer/src/stores/tab-store.test.ts)
- [apps/desktop/src/renderer/src/stores/tab-store.ts](apps/desktop/src/renderer/src/stores/tab-store.ts)
- [packages/core/paths/index.ts](packages/core/paths/index.ts)
- [packages/core/paths/workspace-slugs.test.ts](packages/core/paths/workspace-slugs.test.ts)
- [packages/core/paths/workspace-slugs.ts](packages/core/paths/workspace-slugs.ts)
- [packages/core/provider.tsx](packages/core/provider.tsx)
- [packages/core/query-client.ts](packages/core/query-client.ts)
- [packages/core/workspace/navigation-cache.test.tsx](packages/core/workspace/navigation-cache.test.tsx)
- [packages/views/editor/utils/link-handler.test.ts](packages/views/editor/utils/link-handler.test.ts)
- [packages/views/editor/utils/link-handler.ts](packages/views/editor/utils/link-handler.ts)

</details>



The Multica desktop application extends the core project management experience with a robust multi-tab navigation system tailored for Electron. Unlike the web client, which utilizes browser tabs and one workspace at a time, the desktop app introduces an independent tab management and navigation history framework that supports multiple workspaces and overlays in a single window.

---

## 1. Overview and Tab-in-Workspace Architecture

The desktop navigation organizes tabs as *sessions* grouped by workspace. Each tab session maintains its own URL, virtual history (independent of the React Router), and UI state snapshots called mementos. The single React memory router in the desktop app is driven solely by the active tab's session URL, allowing seamless multi-tab and multi-workspace experiences without interference.

### Key Components and Responsibilities

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **Tab Management Store** | `useTabStore` | Manages tab sessions grouped by workspace slug, including their URLs, history stacks, and view mementos [apps/desktop/src/renderer/src/stores/tab-store.ts:1-1778]() |
| **Tab Coordinator** | `tab-coordinator.ts` | Synchronizes the active tab's URL state with the single router, projecting session changes as navigation actions [apps/desktop/src/renderer/src/platform/tab-coordinator.ts]() |
| **Navigation Adapter** | `DesktopNavigationProvider` | Intercepts navigation pushes, routes cross-workspace URLs as workspace switches, and routes pre-workspace paths as overlays [apps/desktop/src/renderer/src/platform/navigation.tsx:163-248]() |
| **Route Definitions** | `appRoutes` | The centralized workspace-scoped route tree used by all tabs [apps/desktop/src/renderer/src/routes.tsx:1-255]() |

### Architecture Diagram: Natural Language Concepts to Code Entities

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    A["Tab Management Store"]
    B["Navigation Adapter"]
    C["Workspace-Scoped Route Layout"]
    D["Window Overlays"]
  end

  subgraph CodeEntitySpace
    A --> E["useTabStore (apps/desktop/src/renderer/src/stores/tab-store.ts)"]
    B --> F["DesktopNavigationProvider (apps/desktop/src/renderer/src/platform/navigation.tsx)"]
    C --> G["appRoutes (apps/desktop/src/renderer/src/routes.tsx)"]
    D --> H["useWindowOverlayStore (apps/desktop/src/renderer/src/stores/window-overlay-store.ts)"]
  end
```

Sources: [apps/desktop/src/renderer/src/stores/tab-store.ts:1-1778](), [apps/desktop/src/renderer/src/platform/navigation.tsx:163-248](), [apps/desktop/src/renderer/src/routes.tsx:1-255]()

---

## 2. State Management and Serialization with `TabStore`

The `TabStore` (built with Zustand) provides full lifecycle and state storage for tabs within the desktop app [apps/desktop/src/renderer/src/stores/tab-store.ts:1-1778](). Tabs are grouped by workspace slug, preventing leakage and ensuring isolated multi-workspace experiences. Each workspace tab group has independent tabs, an active tab ID, browsing history, and recent tab MRU ordering.

### Key Data Structures

- **TabSession**  
  Represents a single tab with:  
  - `id`: globally unique identifier  
  - `url`: full URL (pathname + search + hash) scoped to workspace  
  - `resourceKey`: deduplication key based on pathname, ignoring search/hash  
  - `title`: display title derived externally  
  - `pinned`: boolean indicating icon-only pins at left of tab bar  
  - `history`: virtual navigation stack with `stack: string[]` and `index`  
  - `memento`: UI state snapshot including scroll and generic view state  
  [apps/desktop/src/renderer/src/stores/tab-store.ts:69-100]()

- **TabMemento**  
  Stores:  
  - `scroll`: Record keyed by `${routePathname}::${containerKey}` preserving scroll positions with optional content fingerprinting via `ScrollMementoEntry`  
  - `view`: Arbitrary serialized view state keyed similarly  
  [apps/desktop/src/renderer/src/stores/tab-store.ts:28-49]()

- **WorkspaceTabGroup**  
  Encapsulates state per workspace:  
  - `tabs`: array of `TabSession`  
  - `activeTabId`: ID of currently active tab in this workspace  
  - `browsingHistory`: deduplicated chronological list of visited resources  
  - `browsingHistoryTitles`: title mapping cache for browsing history entries  
  - `recentTabIds`: MRU ordering of tabs used when closing active tabs  
  [apps/desktop/src/renderer/src/stores/tab-store.ts:105-135]()

### Core Store Actions

- **`switchWorkspace(slug: string, openPath?: string)`**  
  Activates the workspace by slug; if none exists, initializes it with a default tab at `/{slug}/issues`. If `openPath` is supplied, tries to open or focus that tab [apps/desktop/src/renderer/src/stores/tab-store.test.ts:139-174]().  

- **`openTab(path: string, title?: string, opts?: { activate?: boolean })`**  
  Opens a tab for a given path, or activates existing tab with the same `resourceKey`. New tabs start with a single-entry history stack [apps/desktop/src/renderer/src/stores/tab-store.ts:1-1778]().  

- **`navigateActiveSession(url: string)`**  
  Updates the active tab's URL by pushing the new URL onto its virtual history and updating the tab's URL state [apps/desktop/src/renderer/src/stores/tab-store.ts:1-1778]().  

Sources: [apps/desktop/src/renderer/src/stores/tab-store.ts:28-135](), [apps/desktop/src/renderer/src/stores/tab-store.test.ts:139-174]()

---

## 3. Navigation Adapter and Workspace / Overlay Routing

The `DesktopNavigationProvider` is a navigation adapter that implements desktop-specific navigation semantics atop `@multica/views/navigation`'s generic interface [apps/desktop/src/renderer/src/platform/navigation.tsx:163-248]().

### Navigation Flow Interception

When a navigation push is attempted (`useNavigation().push(path)`), the adapter first intercepts certain paths to decide the proper routing strategy:

1. **Overlay Routing (`tryRouteToOverlay(path: string)`)**  
   Paths such as `/workspaces/new`, `/onboarding`, `/invitations`, and `/invite/{id}` are *pre-workspace* or transition flows that do not open as tabs but as window-level overlays [apps/desktop/src/renderer/src/platform/navigation.tsx:38-67]().  
   It calls `WindowOverlayStore.open()` with the matching overlay type and returns `true` to halt further navigation.  

2. **Workspace Switching (`tryRouteToOtherWorkspace(path: string)`)**  
   If the URL's leading slug differs from the current `activeWorkspaceSlug`, this triggers a workspace switch by calling `TabStore.switchWorkspace(targetSlug, path)` instead of opening a tab in the current group [apps/desktop/src/renderer/src/platform/navigation.tsx:83-91]().  

3. **Pinned Tab Navigation Protection (`tryRouteToPinnedNewTab(path: string)`)**  
   If the active tab is pinned, pushing a URL with a different pathname triggers `openTab` to open a new tab instead, protecting pinned tabs from being replaced by sub-navigation [apps/desktop/src/renderer/src/platform/navigation.tsx:140-151]().  

### Navigation Routing Logic Diagram

```mermaid
graph TD
  NavigationIntent["useNavigation().push(path)"] --> OverlayIntercept{"tryRouteToOverlay(path)"}
  OverlayIntercept -- "Overlay match" --> OverlayOpen["WindowOverlayStore.open()"]
  OverlayIntercept -- "No match" --> WorkspaceSwitchIntercept{"tryRouteToOtherWorkspace(path)"}
  WorkspaceSwitchIntercept -- "Different slug" --> SwitchWorkspace["TabStore.switchWorkspace()"]
  WorkspaceSwitchIntercept -- "Same slug" --> PinnedTabCheck{"tryRouteToPinnedNewTab(path)"}
  PinnedTabCheck -- "Pinned & new path" --> OpenNewTab["TabStore.open()"]
  PinnedTabCheck -- "No" --> NavigateActive["TabStore.navigateActiveSession()"]
```

Sources: [apps/desktop/src/renderer/src/platform/navigation.tsx:38-151]()

---

## 4. Desktop Shell, Layout, and TabBar UI

The desktop app's primary UI consists of a sidebar, tab bar, content area, and window overlays integrated with Electron's windowing system and native OS gestures [apps/desktop/src/renderer/src/components/desktop-layout.tsx:1-185]().

### Desktop Layout Component (`DesktopShell`)

- Wraps the entire renderer including:
  - Sidebar, managed by `@multica/ui` components and controlling collapsible navigation
  - The `TabBar` component providing horizontal multi-tab management and reorder [apps/desktop/src/renderer/src/components/tab-bar.tsx:1-203]()
  - The tab content area rendering the current tab's React Router subtree
  - Window toolbar controls integrating with Electron chrome
- Sets up internal link handlers, native navigation gestures via `window.desktopAPI.onNavigationGesture`, keyboard shortcuts, and workspace slug providers [apps/desktop/src/renderer/src/components/desktop-layout.tsx:52-161]().

### Main Top Bar and Main Canvas

- `MainTopBar`: Header region doubling as a draggable region (`WebkitAppRegion: "drag"`) containing the `TabBar` with appropriate padding clearances [apps/desktop/src/renderer/src/components/desktop-layout.tsx:72-107]().
- `MainCanvas`: Animates margin shifts on sidebar expansion/collapse and renders loading indicators during workspace transitions [apps/desktop/src/renderer/src/components/desktop-layout.tsx:112-147]().

### Tab Bar (`TabBar` Component)

- Uses `@dnd-kit/sortable` and `@dnd-kit/core` for draggable horizontal tab reordering [apps/desktop/src/renderer/src/components/tab-bar.tsx:1-48]().
- Active tab visually merges with the content panel via concave bottom corner flares implemented using radial gradients and CSS masking [apps/desktop/src/renderer/src/components/tab-bar.tsx:52-77]().
- Pinned tabs are rendered as icon-only and suppress close buttons [apps/desktop/src/renderer/src/components/tab-bar.tsx:170-203]().

Sources: [apps/desktop/src/renderer/src/components/desktop-layout.tsx:1-185](), [apps/desktop/src/renderer/src/components/tab-bar.tsx:1-203]()

---

## 5. History, Title Synchronization, and Native IPC Integration

### Native Navigation Gesture Support

The desktop app listens for OS- or hardware-level navigation gestures sent through Electron’s IPC bridge (via `window.desktopAPI.onNavigationGesture`). These map to `goBack()` and `goForward()` on the tab session’s virtual history state [apps/desktop/src/renderer/src/components/desktop-layout.tsx:52-64]().

### Desktop Inbox Bridge and OS Badge Integration

- Synchronizes the unread inbox count with the OS dock/taskbar badge [apps/desktop/src/renderer/src/components/desktop-layout.tsx:169-185]().  
- Handles clicks on OS notifications routing the user to the correct workspace inbox/tab, bypassing tab-level navigation and enforcing workspace switches to properly scope views [apps/desktop/src/renderer/src/components/desktop-layout.tsx:170-185]().  

Sources: [apps/desktop/src/renderer/src/components/desktop-layout.tsx:52-64](), [apps/desktop/src/renderer/src/components/desktop-layout.tsx:169-185]()

---

# Summary Diagram: System Components and Data Flow

```mermaid
flowchart TD
  subgraph StoreLayer
    TS["TabStore (useTabStore)"]
    WOS["WindowOverlayStore (useWindowOverlayStore)"]
  end

  subgraph NavigationAdapterLayer
    DNP["DesktopNavigationProvider"]
  end

  subgraph UILayer
    DL["DesktopShell (desktop-layout.tsx)"]
    TB["TabBar (tab-bar.tsx)"]
    TC["TabContent"]
    WO["WindowOverlay"]
  end

  subgraph RouterLayer
    MR["MemoryRouter with appRoutes"]
  end

  TS -->|Session URLs, history| MR
  DNP -->|intercepts push/replace| TS
  DNP -->|opens overlays| WOS
  DL --> TB
  DL --> TC
  DL --> WO
  DL --> DNP
  TC --> MR
```

Sources: [apps/desktop/src/renderer/src/stores/tab-store.ts:1-1778](), [apps/desktop/src/renderer/src/platform/navigation.tsx:163-248](), [apps/desktop/src/renderer/src/components/desktop-layout.tsx:1-185](), [apps/desktop/src/renderer/src/components/tab-bar.tsx:1-203]()

---

# References and Further Exploration

- `apps/desktop/src/renderer/src/stores/tab-store.ts` — tab session state management including mementos and per-workspace tab groups  
- `apps/desktop/src/renderer/src/platform/navigation.tsx` — navigation adapter integrating external navigation calls with tab store and overlays  
- `apps/desktop/src/renderer/src/components/desktop-layout.tsx` — root desktop shell, tab bar positioning, native gestures and Electron IPC integration  
- `apps/desktop/src/renderer/src/components/tab-bar.tsx` — drag-drop sortable tab bar UI with active tab flare effects  
- `apps/desktop/src/renderer/src/routes.tsx` — workspace-scoped route tree defining all supported routes for tabs

---

# Page: Desktop Daemon Manager and Auto-Update

# Desktop Daemon Manager and Auto-Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/electron-builder.yml](apps/desktop/electron-builder.yml)
- [apps/desktop/eslint.config.mjs](apps/desktop/eslint.config.mjs)
- [apps/desktop/scripts/bundle-cli.mjs](apps/desktop/scripts/bundle-cli.mjs)
- [apps/desktop/scripts/bundle-cli.node-test.mjs](apps/desktop/scripts/bundle-cli.node-test.mjs)
- [apps/desktop/scripts/mac-update-floor.cjs](apps/desktop/scripts/mac-update-floor.cjs)
- [apps/desktop/scripts/mac-update-floor.test.mjs](apps/desktop/scripts/mac-update-floor.test.mjs)
- [apps/desktop/scripts/package.mjs](apps/desktop/scripts/package.mjs)
- [apps/desktop/scripts/package.test.mjs](apps/desktop/scripts/package.test.mjs)
- [apps/desktop/src/main/app-version.ts](apps/desktop/src/main/app-version.ts)
- [apps/desktop/src/main/context-menu.test.ts](apps/desktop/src/main/context-menu.test.ts)
- [apps/desktop/src/main/context-menu.ts](apps/desktop/src/main/context-menu.ts)
- [apps/desktop/src/main/daemon-manager-quit.test.ts](apps/desktop/src/main/daemon-manager-quit.test.ts)
- [apps/desktop/src/main/daemon-manager.ts](apps/desktop/src/main/daemon-manager.ts)
- [apps/desktop/src/main/daemon-quit-dialogs.test.ts](apps/desktop/src/main/daemon-quit-dialogs.test.ts)
- [apps/desktop/src/main/daemon-quit-dialogs.ts](apps/desktop/src/main/daemon-quit-dialogs.ts)
- [apps/desktop/src/main/daemon-quit.test.ts](apps/desktop/src/main/daemon-quit.test.ts)
- [apps/desktop/src/main/daemon-quit.ts](apps/desktop/src/main/daemon-quit.ts)
- [apps/desktop/src/main/external-url.test.ts](apps/desktop/src/main/external-url.test.ts)
- [apps/desktop/src/main/external-url.ts](apps/desktop/src/main/external-url.ts)
- [apps/desktop/src/main/update-install-lifecycle.test.ts](apps/desktop/src/main/update-install-lifecycle.test.ts)
- [scripts/dev-env.sh](scripts/dev-env.sh)
- [scripts/dev-env.test.sh](scripts/dev-env.test.sh)
- [server/cmd/multica/cmd_daemon_port_test.go](server/cmd/multica/cmd_daemon_port_test.go)
- [server/cmd/multica/cmd_daemon_shutdown_result.go](server/cmd/multica/cmd_daemon_shutdown_result.go)
- [server/cmd/multica/cmd_daemon_stop.go](server/cmd/multica/cmd_daemon_stop.go)

</details>



This page details the implementation of the Multica desktop application's daemon manager and auto-update system. It covers the lifecycle management of the `multica` CLI daemon process spawned by the Electron main process via `apps/desktop/src/main/daemon-manager.ts`, the CLI bootstrap and download mechanism, `electron-updater` integration, update notification/settings, and the packaging pipeline (`apps/desktop/electron-builder.yml`, `apps/desktop/scripts/package.mjs`, `apps/desktop/scripts/bundle-cli.mjs`).

---

## Daemon Manager Architecture

The daemon manager resides in the Electron main process (`apps/desktop/src/main/daemon-manager.ts`) and is responsible for running the local agent daemon implemented by the `multica` CLI binary. It manages lifecycle states, ensures authentication tokens, monitors health, and handles CLI binary bootstrapping and version restarts.

### Daemon State and Lifecycle

The daemon's life cycle is tracked via an internal `currentState` with states such as:
- `running`: Daemon fully running and healthy.
- `starting`: Daemon process is starting.
- `stopped`: Daemon is not running.
- `stopping`: Daemon is in the process of shutting down.
- `installing_cli`: CLI bootstrap or install in progress.
- `cli_not_found`: CLI binary absent, requiring bootstrap/download.
- `auth_expired`: Authentication token expired, user must re-login.

The lifecycle follows:
1. **Daemon Binary Discovery**: Upon app launch, the manager attempts to find a valid CLI binary via bundled resources or triggers a bootstrap download if missing (`[apps/desktop/src/main/daemon-manager.ts:25-26]()`).
2. **Daemon Spawn**: The `multica daemon` subcommand is spawned as a detached child process via Node's `child_process.execFile` (`[apps/desktop/src/main/daemon-manager.ts:2-10]()`). It is assigned a deterministic HTTP port using profile records (`[apps/desktop/src/main/daemon-manager.ts:42-43]`, `[server/cmd/multica/cmd_daemon_port_test.go:24-45]()`).
3. **Health Monitoring and Status Polling**: A polling loop (`POLL_INTERVAL_MS = 5_000`) sends HTTP GET `/health` requests periodically (`[apps/desktop/src/main/daemon-manager.ts:62-81]()`).
4. **Auth Validation**: If token validation fails or expires, `auth_expired` is emitted (`[apps/desktop/src/main/daemon-manager.ts:57-60]()`).

### Coordination Diagram — Daemon Manager and Code Entities

```mermaid
sequenceDiagram
  actor Renderer as "Renderer"
  participant DM as "daemon-manager.ts"
  participant Port as "daemon-port.ts"
  participant CLI as "multica CLI (managedCliPath)"

  Renderer->>DM: "ipcMain handle daemon:start"
  DM->>Port: "probeProfileHealth() / readDaemonPortRecord()"
  Port-->>DM: "Active PID & Port"
  DM->>CLI: "execFile(managedCliPath, ['daemon', 'start'])"
  CLI-->>DM: "Daemon Running"
  DM->>Renderer: "webContents.send('daemon:status')"
```
Sources: [apps/desktop/src/main/daemon-manager.ts:1-129](), [server/cmd/multica/cmd_daemon_port_test.go:24-45]()

---

## CLI Bootstrapping, Packaging, and Versioning

### CLI Binary Bootstrapping and Packaging Pipeline

The CLI binary is expected to reside in the app's `resources/bin/` directory, built from Go source for each platform and architecture. If missing, the app downloads it at runtime.

The packaging pipeline consists of:
- `apps/desktop/scripts/package.mjs`: Drives overall multi-target electron-builder execution, deriving versions via `deriveVersion()` and `normalizeGitVersion()` (`[apps/desktop/scripts/package.mjs:105-158]()`).
- `apps/desktop/scripts/bundle-cli.mjs`: Compiles the Go binary with version/commit/date ldflags (`[apps/desktop/scripts/bundle-cli.mjs:105-136]()`) and copies it into `apps/desktop/resources/bin/`.
- `apps/desktop/electron-builder.yml`: Configures app metadata, `extraResources`, protocol handlers (`multica://`), macOS minimum system version constraints, and executable naming (`executableName: multica-desktop`) to avoid conflicts with the Go CLI binary (`[apps/desktop/electron-builder.yml:1-139]()`).

### Packaging Pipeline and Entity Mapping

```mermaid
graph TD
  subgraph PackagingScripts ["Script Entity Space"]
    PM["package.mjs"]
    BC["bundle-cli.mjs"]
    EB["electron-builder.yml"]
  end

  subgraph Artifacts ["Binary & Config Space"]
    AV["app-version.ts"]
    BIN["resources/bin/multica"]
    DIST["dist/ (platform-arch)"]
  end

  PM --> BC
  BC --> BIN
  PM --> EB
  EB --> DIST
  AV --> PM
```
Sources: [apps/desktop/scripts/package.mjs:1-170](), [apps/desktop/scripts/bundle-cli.mjs:1-171](), [apps/desktop/electron-builder.yml:1-139](), [apps/desktop/src/main/app-version.ts:1-40]()

---

## Auto-Update System & Lifecycle

The desktop app leverages `electron-updater` for background updates, coordinated with daemon shutdown sequences and installation gates (`[apps/desktop/src/main/update-install-lifecycle.test.ts:132-206]()`).

- **Silent Downloads & Gate**: Updates download in the background. On Windows, daemon shutdown and app exit are coordinated so active tasks complete or are safely terminated before `quitAndInstall()` executes (`[apps/desktop/src/main/update-install-lifecycle.test.ts:178-206]()`).
- **User Preferences**: The settings tab and updater module persist automatic update preferences and trigger checks via IPC.

Sources: [apps/desktop/src/main/update-install-lifecycle.test.ts:1-249]()

---

# Page: Runtimes and Agent Providers

# Runtimes and Agent Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/daemon-runtimes.fr.mdx](apps/docs/content/docs/daemon-runtimes.fr.mdx)
- [apps/docs/content/docs/daemon-runtimes.ja.mdx](apps/docs/content/docs/daemon-runtimes.ja.mdx)
- [apps/docs/content/docs/daemon-runtimes.ko.mdx](apps/docs/content/docs/daemon-runtimes.ko.mdx)
- [apps/docs/content/docs/daemon-runtimes.mdx](apps/docs/content/docs/daemon-runtimes.mdx)
- [apps/docs/content/docs/daemon-runtimes.zh.mdx](apps/docs/content/docs/daemon-runtimes.zh.mdx)
- [packages/views/agents/create/choose-runtime-page.tsx](packages/views/agents/create/choose-runtime-page.tsx)
- [packages/views/agents/create/runtime-choice-list.test.tsx](packages/views/agents/create/runtime-choice-list.test.tsx)
- [packages/views/agents/create/runtime-choice-list.tsx](packages/views/agents/create/runtime-choice-list.tsx)
- [packages/views/runtimes/components/qoder-configuration.test.tsx](packages/views/runtimes/components/qoder-configuration.test.tsx)
- [packages/views/runtimes/components/runtimes-page.test.tsx](packages/views/runtimes/components/runtimes-page.test.tsx)
- [server/cmd/qoder-runtime/README.md](server/cmd/qoder-runtime/README.md)
- [server/internal/handler/runtime.go](server/internal/handler/runtime.go)
- [server/internal/handler/runtime_test.go](server/internal/handler/runtime_test.go)
- [server/internal/service/builtin_skills/multica-platform/references/runtimes.md](server/internal/service/builtin_skills/multica-platform/references/runtimes.md)
- [server/pkg/db/generated/runtime.sql.go](server/pkg/db/generated/runtime.sql.go)
- [server/pkg/db/generated/runtime_usage.sql.go](server/pkg/db/generated/runtime_usage.sql.go)
- [server/pkg/db/queries/runtime.sql](server/pkg/db/queries/runtime.sql)
- [server/pkg/db/queries/runtime_usage.sql](server/pkg/db/queries/runtime_usage.sql)

</details>



This section documents the **Runtime** system and provider abstraction layer, which bridges the gap between the Multica server and the local or cloud execution environments where AI agents operate. A Runtime represents a specific agent CLI installation (e.g., Claude Code, Codex, OpenClaw, Qoder, etc.) running on a user's machine via the Multica Daemon or managed via cloud bridges.

For detailed information on frontend UI components, see [Runtime Management UI](#10.1). For implementation details on individual coding agent clients, protocols, and backends, see [Agent Provider Implementations](#10.2).

---

## Overview

The Runtime system is built on a provider abstraction layer that allows Multica to support a wide variety of agent CLIs with a unified interface. Each runtime is registered in the `agent_runtime` table and associated with a workspace and a specific device (daemon) or profile [server/pkg/db/queries/runtime.sql:1-150](). 

### High-Level Architecture & Code Mapping

The following diagram bridges natural language concepts to concrete code entities in the backend and daemon architecture:

**Runtime Architecture to Code Entities**
```mermaid
graph TD
    subgraph "Server_API_Space [server/internal/handler/]"
        H["Handler [server/internal/handler/runtime.go:1-85]"] --> Q["Queries [server/pkg/db/queries/runtime.sql:1-150]"]
        Q --> DB[("PostgreSQL agent_runtime Table [server/pkg/db/generated/runtime.sql.go]")]
    end

    subgraph "Daemon_Execution_Space [server/internal/daemon/]"
        TS["TaskService [server/internal/service/task.go]"] --> B["agent.Backend Interface [server/pkg/agent/agent.go:17-23]"]
        
        subgraph "Concrete_Backends"
            B --- C1["claudeBackend [server/pkg/agent/claude.go]"]
            B --- C2["codexClient [server/pkg/agent/codex.go]"]
            B --- C3["codebuddyBackend [server/pkg/agent/codebuddy.go]"]
        end
    end

    subgraph "External_Process_Space"
        C1 --> P1["claude --output-format stream-json"]
        C2 --> P2["codex app-server --listen stdio://"]
        C3 --> P3["codebuddy run"]
    end
```
**Explanation:**
- API requests for runtimes are processed by `Handler` in `server/internal/handler/runtime.go` [server/internal/handler/runtime.go:1-85]().
- Database operations use sqlc-generated code from queries defined in `server/pkg/db/queries/runtime.sql` [server/pkg/db/queries/runtime.sql:1-150]().
- Task execution is delegated to the `agent.Backend` interface [server/pkg/agent/agent.go:17-23](), implemented by concrete providers like `claudeBackend` and `codexClient`.

Sources: [server/internal/handler/runtime.go:1-85](), [server/pkg/db/queries/runtime.sql:1-150](), [server/pkg/agent/agent.go:17-23]()

---

## The Runtime Entity and Database Model

A Runtime is tracked in the `agent_runtime` table. It maintains metadata about the agent's environment, status, provider type, ownership, and visibility [server/pkg/db/queries/runtime.sql:1-150]().

| Field           | Description                                                                                  |
|-----------------|----------------------------------------------------------------------------------------------|
| `id`            | Unique identifier of the runtime record                                                     |
| `workspace_id`  | Workspace to which the runtime belongs                                                      |
| `daemon_id`     | Identifier of the daemon/machine hosting the runtime                                        |
| `name`          | User-facing runtime name, automatically populated or customized                             |
| `custom_name`   | Optional user override for display name (MUL-4217)                                         |
| `runtime_mode`  | Mode string describing operational mode (`local`, etc.)                                    |
| `provider`      | Identifier of the runtime provider (e.g. `"claude"`, `"codex"`, `"qoder"`)                |
| `status`        | Current runtime health state (`online`, `offline`, etc.)                                  |
| `device_info`   | Technical details about the host device and tool version                                  |
| `owner_id`      | User ID who owns the runtime (for private runtimes)                                        |
| `visibility`    | `"private"` or `"public"` controlling access policy                                        |
| `profile_id`    | ID of a custom runtime profile, if any (MUL-3284)                                          |
| `last_seen_at`  | Timestamp of last runtime heartbeat seen                                                  |

### Usage and Analytics

The server aggregates daily and hourly runtime usage data derived from per-task reports captured by daemons and recorded in `task_usage` and `task_usage_hourly` [server/pkg/db/generated/runtime_usage.sql.go:56-175](). This powers usage dashboards and per-runtime token tracking accessible via `multica runtime usage <runtime-id>` [server/pkg/db/builtin_skills/multica-platform/references/runtimes.md:27-36]().

Sources: [server/internal/handler/runtime.go:88-164](), [server/pkg/db/queries/runtime.sql:1-150](), [server/pkg/db/generated/runtime_usage.sql.go:56-175]()

---

## Provider Abstraction Layer (`server/pkg/agent/`)

The core abstraction for executing AI tasks lives in the `agent` package. It defines the `Backend` interface that encapsulates the interaction with external coding agent CLIs [server/pkg/agent/agent.go:17-23]().

### Execution Flow and Code Mapping

The following diagram maps the execution sequence from task dispatch to backend invocation:

**Runtime Task Execution Flow**
```mermaid
sequenceDiagram
    participant TS as TaskService [server/internal/service/task.go]
    participant BE as agent.Backend [server/pkg/agent/agent.go:17-23]
    participant CB as claudeBackend [server/pkg/agent/claude.go:35-100]
    participant CLI as External CLI Process

    TS->>BE: Execute(ctx, prompt, ExecOptions)
    BE->>CB: invoke concrete backend implementation
    CB->>CLI: os/exec spawn (stream-json / JSON-RPC)
    CLI-->>CB: stdout stream & events
    CB-->>TS: stream Session messages & Result
```

Each backend manages process lifecycle, stream parsing (such as NDJSON or JSON-RPC over stdio), timeout handling, and graceful process termination (`SIGTERM` escalation to `SIGKILL`) [server/pkg/agent/claude.go:35-205](), [server/pkg/agent/codex.go:1-156]().

Sources: [server/pkg/agent/agent.go:17-23](), [server/pkg/agent/claude.go:35-205](), [server/pkg/agent/codex.go:1-156]()

---

## Runtime Management UI and Client Integration

The Multica frontend packages include comprehensive views for managing runtimes across web, desktop, and mobile clients:

- **RuntimesPage:** Renders machine-level grouping of connected daemons alongside cloud provider integrations (e.g., Qoder Cloud Agents, Claude Managed Agents) [packages/views/runtimes/components/runtimes-page.test.tsx:131-183]().
- **RuntimeDetail & Usage Charts:** Provides deep diagnostics, token consumption breakdown by model, cost calculations, and task activity heatmaps.
- **Local Skill Import & Association:** Allows associating specific agents with runtimes and importing local capabilities or custom runtime profiles [apps/docs/content/docs/daemon-runtimes.mdx:1-171]().

Sources: [packages/views/runtimes/components/runtimes-page.test.tsx:1-183](), [apps/docs/content/docs/daemon-runtimes.mdx:1-171]()

---

## Child Pages

- **[Runtime Management UI](#10.1)** — Detailed documentation on `RuntimesPage`, `RuntimeDetail`, usage charts, runtime machines grouping, remote/cloud connection dialogs, and runtime sweepers.
- **[Agent Provider Implementations](#10.2)** — In-depth technical coverage of `server/pkg/agent/`, `Backend` interface design, protocol handlers (`stream-json`, JSON-RPC), individual provider integrations, and redaction.

---

# Summary

The Runtimes and Agent Providers subsystem establishes a robust, decoupled architecture connecting Multica workspaces with heterogeneous local and cloud-based AI coding agents. Through clean database models (`agent_runtime`), rigorous backend abstractions (`agent.Backend`), and intuitive frontend management views, it ensures secure, scalable, and observable agent execution across distributed user hardware.

Sources:
- [server/internal/handler/runtime.go:1-164]()
- [server/pkg/db/queries/runtime.sql:1-150]()
- [server/pkg/agent/agent.go:1-23]()
- [server/pkg/agent/claude.go:1-205]()
- [packages/views/runtimes/components/runtimes-page.test.tsx:1-183]()
- [apps/docs/content/docs/daemon-runtimes.mdx:1-171]()

---

# Page: Runtime Management UI

# Runtime Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/src/components/desktop-runtimes-page.tsx](apps/desktop/src/renderer/src/components/desktop-runtimes-page.tsx)
- [packages/core/runtimes/local-skills.ts](packages/core/runtimes/local-skills.ts)
- [packages/views/agents/components/runtime-picker.tsx](packages/views/agents/components/runtime-picker.tsx)
- [packages/views/locales/en/runtimes.json](packages/views/locales/en/runtimes.json)
- [packages/views/locales/fr/runtimes.json](packages/views/locales/fr/runtimes.json)
- [packages/views/locales/ja/runtimes.json](packages/views/locales/ja/runtimes.json)
- [packages/views/locales/ko/runtimes.json](packages/views/locales/ko/runtimes.json)
- [packages/views/locales/zh-Hans/runtimes.json](packages/views/locales/zh-Hans/runtimes.json)
- [packages/views/runtimes/components/runtime-detail-visibility.test.tsx](packages/views/runtimes/components/runtime-detail-visibility.test.tsx)
- [packages/views/runtimes/components/runtime-detail.tsx](packages/views/runtimes/components/runtime-detail.tsx)
- [packages/views/runtimes/components/runtime-list.tsx](packages/views/runtimes/components/runtime-list.tsx)
- [packages/views/runtimes/components/runtime-machines.test.ts](packages/views/runtimes/components/runtime-machines.test.ts)
- [packages/views/runtimes/components/runtime-machines.ts](packages/views/runtimes/components/runtime-machines.ts)
- [packages/views/runtimes/components/runtime-row-menu.test.tsx](packages/views/runtimes/components/runtime-row-menu.test.tsx)
- [packages/views/runtimes/components/runtimes-page.tsx](packages/views/runtimes/components/runtimes-page.tsx)
- [server/internal/daemon/local_skill_report_test.go](server/internal/daemon/local_skill_report_test.go)
- [server/internal/daemon/model_list_report_test.go](server/internal/daemon/model_list_report_test.go)
- [server/internal/handler/runtime.go](server/internal/handler/runtime.go)
- [server/internal/handler/runtime_local_skills.go](server/internal/handler/runtime_local_skills.go)
- [server/internal/handler/runtime_local_skills_redis_store.go](server/internal/handler/runtime_local_skills_redis_store.go)
- [server/internal/handler/runtime_local_skills_redis_store_test.go](server/internal/handler/runtime_local_skills_redis_store_test.go)
- [server/internal/handler/runtime_local_skills_test.go](server/internal/handler/runtime_local_skills_test.go)
- [server/internal/handler/runtime_models.go](server/internal/handler/runtime_models.go)
- [server/internal/handler/runtime_models_redis_store.go](server/internal/handler/runtime_models_redis_store.go)
- [server/internal/handler/runtime_models_redis_store_test.go](server/internal/handler/runtime_models_redis_store_test.go)
- [server/internal/handler/runtime_models_test.go](server/internal/handler/runtime_models_test.go)
- [server/internal/handler/runtime_redis_keys_test.go](server/internal/handler/runtime_redis_keys_test.go)
- [server/internal/handler/runtime_test.go](server/internal/handler/runtime_test.go)
- [server/internal/handler/runtime_update.go](server/internal/handler/runtime_update.go)
- [server/internal/handler/runtime_update_redis_store.go](server/internal/handler/runtime_update_redis_store.go)
- [server/internal/handler/runtime_update_redis_store_test.go](server/internal/handler/runtime_update_redis_store_test.go)
- [server/internal/handler/runtime_update_test.go](server/internal/handler/runtime_update_test.go)
- [server/pkg/db/generated/runtime.sql.go](server/pkg/db/generated/runtime.sql.go)
- [server/pkg/db/generated/runtime_usage.sql.go](server/pkg/db/generated/runtime_usage.sql.go)
- [server/pkg/db/generated/skill.sql.go](server/pkg/db/generated/skill.sql.go)
- [server/pkg/db/queries/runtime.sql](server/pkg/db/queries/runtime.sql)
- [server/pkg/db/queries/runtime_usage.sql](server/pkg/db/queries/runtime_usage.sql)
- [server/pkg/db/queries/skill.sql](server/pkg/db/queries/skill.sql)

</details>



The Runtime Management UI provides a centralized interface for monitoring and managing execution environments where AI agents operate. In Multica, a **Runtime** (`AgentRuntime` type) represents a specific machine or environment (such as a local user device running the daemon) capable of executing agent tasks. This UI enables inspection of runtime health, workloads, usage analytics, and configuration, while also facilitating actions like connecting remote devices, managing runtime visibility, importing local skills, and associating agents to runtimes [packages/views/runtimes/components/runtime-detail.tsx:14-18](), [server/internal/handler/runtime.go:26-53]().

---

## Overview and Layout

The main entry component `RuntimesPage` presents a searchable, filterable list of all runtimes registered within a workspace, organized by physical or virtual machines. It displays runtime health, workloads, and metadata, supports creation dialogs, and reflects real-time backend updates [packages/views/runtimes/components/runtimes-page.tsx:147-186]().

### Real-Time and Data Synchronization

- **Query Data Loading:** On mount, `RuntimesPage` queries runtime entities via `runtimeListOptions`, runtime profiles, workspace agents, and agent task snapshots concurrently [packages/views/runtimes/components/runtimes-page.tsx:168-184]().

- **WebSocket Events:** It listens for `"daemon:register"` events via `useWSEvent`, invalidating the runtime cache to update the UI immediately when daemon connections or registrations occur [packages/views/runtimes/components/runtimes-page.tsx:185]().

- **Time-based Health Updates:** Using the `useNowTick` custom hook, the UI triggers a 30-second tick to recompute runtime health states (online/offline/etc.) without additional network requests [packages/views/runtimes/components/runtime-detail.tsx:69-76](), [packages/views/runtimes/components/runtime-detail.tsx:101]().

### Runtime Entities and UI Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Runtime Table"]
        B["Runtime Details Page"]
        C["Machine Grouping"]
        D["Cloud Runtime Dialog"]
        E["Remote Connection Dialog"]
    end

    subgraph "Code Entity Space"
        A --> F["RuntimeList"]
        B --> G["RuntimeDetail"]
        C --> H["buildRuntimeMachines"]
        D --> I["CloudRuntimeDialog"]
        E --> J["ConnectRemoteDialog"]
        
        F --> K["packages/views/runtimes/components/runtime-list.tsx"]
        G --> L["packages/views/runtimes/components/runtime-detail.tsx"]
        H --> M["packages/views/runtimes/components/runtime-machines.ts"]
        I --> N["packages/views/runtimes/components/cloud-runtime-dialog.tsx"]
        J --> O["packages/views/runtimes/components/connect-remote-dialog.tsx"]
    end
```
Sources: [packages/views/runtimes/components/runtimes-page.tsx:147-186](), [packages/views/runtimes/components/runtime-list.tsx](), [packages/views/runtimes/components/runtime-detail.tsx:78-102](), [packages/views/runtimes/components/runtime-machines.ts:97-126]()

---

## Runtime List and Runtime Machines Grouping

### Machine Grouping Logic

`buildRuntimeMachines` groups runtimes by their `daemon_id`, creating runtime machine abstractions. It consolidates runtimes running on the same physical or virtual host [packages/views/runtimes/components/runtime-machines.ts:97-126]().

Local desktop runtimes ensure a placeholder local machine is always present if no matching runtime is found, keeping UI lifecycle controls (start, stop, rename) accessible [packages/views/runtimes/components/runtime-machines.ts:128-153]().

### Workload Index

Workload counts per runtime are aggregated by `buildWorkloadIndex`. This function maps agents to their runtime IDs, counts running and queued tasks for agents, and produces a summary map [packages/views/runtimes/components/runtime-list.tsx:159-188]().

Sources: [packages/views/runtimes/components/runtime-machines.ts:97-153](), [packages/views/runtimes/components/runtime-list.tsx:159-188]()

---

## Runtime Detail, Diagnostics, and Usage Analytics

The `RuntimeDetail` component focuses on inspecting a single runtime with a hero card summarizing metadata, diagnostics (CLI version, daemon ID, device info), visibility settings, and an embedded **Usage Section** displaying token consumption and costs [packages/views/runtimes/components/runtime-detail.tsx:78-126](), [server/internal/handler/runtime.go:88-107]().

### Backend Usage Data Flow

```mermaid
sequenceDiagram
    participant UI as RuntimeDetail
    participant Query as React Query (runtimeUsageOptions)
    participant APIHandler as Go Handler (GetRuntimeUsage)
    participant DB as DB Queries (ListRuntimeUsage)

    UI->>Query: Request daily usage metrics
    Query->>APIHandler: GET /api/runtimes/{runtimeId}/usage
    APIHandler->>DB: ListRuntimeUsage(ctx, runtimeID, tz, since)
    DB-->>APIHandler: Aggregated usage rows
    APIHandler-->>Query: RuntimeUsageResponse JSON
    Query-->>UI: Render usage charts and token cost breakdown
```
Sources: [packages/views/runtimes/components/runtime-detail.tsx:39](), [server/internal/handler/runtime.go:113-131](), [server/pkg/db/queries/runtime_usage.sql]()

---

## Runtime Visibility, Agent Association, and Cascade Deletion

### Runtime Visibility

Runtimes carry a `visibility` property (`"private"` or `"public"`). Visibility changes are processed via `UpdateAgentRuntimeVisibility` and gated at the handler layer to ensure only owners or administrators can modify them [server/pkg/db/queries/runtime.sql:151-160]().

### Agent Binding and Task Cancellation on Runtime Deletion

When deleting a runtime with bound agents, the backend invokes `CancelAgentTasksByRuntimeOrAgent` to cancel active tasks and unbind agents [server/pkg/db/generated/runtime.sql.go:14-51]().

Sources: [server/pkg/db/queries/runtime.sql:151-160](), [server/pkg/db/generated/runtime.sql.go:14-51]()

---

## Runtime Profiles and Local Skills Import

Custom runtime profiles are managed via `RuntimeProfilesDialog` and `DeleteRuntimeProfileDialog`. Local skills import uses `LocalSkillListStore` and `LocalSkillImportStore` interfaces to queue, execute, and track skill synchronization from local runtimes [server/internal/handler/runtime_local_skills.go:79-131]().

Sources: [server/internal/handler/runtime_local_skills.go:79-131]()

---

## Remote Connection and Cloud Runtime Dialogs

The `ConnectRemoteDialog` guides users through installing the `multica` CLI on remote machines and starting the daemon process, listening for `"daemon:register"` WebSocket events to confirm connection status. `CloudRuntimeDialog` provisions SaaS-hosted cloud worker nodes.

Sources: [packages/views/runtimes/components/runtimes-page.tsx:163-164](), [packages/views/runtimes/components/connect-remote-dialog.tsx]()

---

## Runtime Sweeper and Housekeeping

The backend runtime sweeper mechanism cleans up stale entries and cancels running tasks tied to inactive or deleted runtimes.

```mermaid
graph TD
    subgraph "Runtime Management Operations"
        A["UpsertAgentRuntime"]
        B["UpdateAgentRuntimeVisibility"]
        C["CancelAgentTasksByRuntimeOrAgent"]
        D["LocalSkillImportStore"]
    end

    subgraph "Go Server Packages"
        A --> E["server/internal/handler/runtime.go"]
        B --> E
        C --> F["server/pkg/db/generated/runtime.sql.go"]
        D --> G["server/internal/handler/runtime_local_skills.go"]
    end

    subgraph "Database Layer"
        E --> H["agent_runtime Table"]
        F --> I["agent_task_queue Table"]
        G --> J["redis / shared store"]
    end
```
Sources: [server/internal/handler/runtime.go](), [server/pkg/db/generated/runtime.sql.go:14-51](), [server/internal/handler/runtime_local_skills.go:79-131]()

---

## Key Classes and Functions

| Entity / Function | Role | File Reference |
|---|---|---|
| `RuntimesPage` | Main page displaying all runtimes grouped by machine | `packages/views/runtimes/components/runtimes-page.tsx:147-186`() |
| `buildRuntimeMachines` | Groups runtimes by `daemon_id` and compiles machine summaries | `packages/views/runtimes/components/runtime-machines.ts:97-126`() |
| `buildWorkloadIndex` | Aggregates agent task statuses to workload stats per runtime | `packages/views/runtimes/components/runtime-list.tsx:159-188`() |
| `RuntimeDetail` | Displays detailed settings and analytics for a selected runtime | `packages/views/runtimes/components/runtime-detail.tsx:78-126`() |
| `GetRuntimeUsage` | Backend handler for aggregated runtime token usage | `server/internal/handler/runtime.go:113-131`() |
| `CancelAgentTasksByRuntimeOrAgent` | Cancels all active tasks on given runtimes or agents | `server/pkg/db/generated/runtime.sql.go:14-51`() |
| `LocalSkillImportStore` | Interface for runtime-local-skill import operations | `server/internal/handler/runtime_local_skills.go:117-131`() |

Sources: [packages/views/runtimes/components/runtimes-page.tsx](), [packages/views/runtimes/components/runtime-machines.ts](), [packages/views/runtimes/components/runtime-list.tsx](), [packages/views/runtimes/components/runtime-detail.tsx](), [server/internal/handler/runtime.go](), [server/pkg/db/generated/runtime.sql.go](), [server/internal/handler/runtime_local_skills.go]()

---

# Page: Agent Provider Implementations

# Agent Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/views/runtimes/components/usage-section.test.tsx](packages/views/runtimes/components/usage-section.test.tsx)
- [packages/views/runtimes/components/usage-section.tsx](packages/views/runtimes/components/usage-section.tsx)
- [packages/views/runtimes/utils.test.ts](packages/views/runtimes/utils.test.ts)
- [packages/views/runtimes/utils.ts](packages/views/runtimes/utils.ts)
- [server/internal/daemon/context_exhausted_test.go](server/internal/daemon/context_exhausted_test.go)
- [server/internal/daemon/opencode_clock_unix_test.go](server/internal/daemon/opencode_clock_unix_test.go)
- [server/internal/daemon/opencode_v2_mcp_wiring_test.go](server/internal/daemon/opencode_v2_mcp_wiring_test.go)
- [server/internal/daemon/pending_work_hint_test.go](server/internal/daemon/pending_work_hint_test.go)
- [server/internal/daemon/workdir_race_test.go](server/internal/daemon/workdir_race_test.go)
- [server/internal/handler/agent_thinking_test.go](server/internal/handler/agent_thinking_test.go)
- [server/internal/handler/daemon_context_exhausted_test.go](server/internal/handler/daemon_context_exhausted_test.go)
- [server/internal/metrics/gemini_pricing_test.go](server/internal/metrics/gemini_pricing_test.go)
- [server/internal/metrics/pricing.go](server/internal/metrics/pricing.go)
- [server/internal/metrics/pricing_test.go](server/internal/metrics/pricing_test.go)
- [server/pkg/agent/agent.go](server/pkg/agent/agent.go)
- [server/pkg/agent/antigravity.go](server/pkg/agent/antigravity.go)
- [server/pkg/agent/antigravity_test.go](server/pkg/agent/antigravity_test.go)
- [server/pkg/agent/argv_limit.go](server/pkg/agent/argv_limit.go)
- [server/pkg/agent/argv_limit_test.go](server/pkg/agent/argv_limit_test.go)
- [server/pkg/agent/claude.go](server/pkg/agent/claude.go)
- [server/pkg/agent/claude_context_exhausted_test.go](server/pkg/agent/claude_context_exhausted_test.go)
- [server/pkg/agent/claude_deadlock_test.go](server/pkg/agent/claude_deadlock_test.go)
- [server/pkg/agent/claude_test.go](server/pkg/agent/claude_test.go)
- [server/pkg/agent/claude_usage_test.go](server/pkg/agent/claude_usage_test.go)
- [server/pkg/agent/codebuddy.go](server/pkg/agent/codebuddy.go)
- [server/pkg/agent/codebuddy_test.go](server/pkg/agent/codebuddy_test.go)
- [server/pkg/agent/codebuddy_usage_test.go](server/pkg/agent/codebuddy_usage_test.go)
- [server/pkg/agent/codex.go](server/pkg/agent/codex.go)
- [server/pkg/agent/codex_test.go](server/pkg/agent/codex_test.go)
- [server/pkg/agent/copilot.go](server/pkg/agent/copilot.go)
- [server/pkg/agent/copilot_invocation.go](server/pkg/agent/copilot_invocation.go)
- [server/pkg/agent/copilot_invocation_other.go](server/pkg/agent/copilot_invocation_other.go)
- [server/pkg/agent/copilot_invocation_test.go](server/pkg/agent/copilot_invocation_test.go)
- [server/pkg/agent/copilot_invocation_windows.go](server/pkg/agent/copilot_invocation_windows.go)
- [server/pkg/agent/copilot_invocation_windows_test.go](server/pkg/agent/copilot_invocation_windows_test.go)
- [server/pkg/agent/copilot_stdin_unix_test.go](server/pkg/agent/copilot_stdin_unix_test.go)
- [server/pkg/agent/copilot_test.go](server/pkg/agent/copilot_test.go)
- [server/pkg/agent/cursor.go](server/pkg/agent/cursor.go)
- [server/pkg/agent/cursor_integration_test.go](server/pkg/agent/cursor_integration_test.go)
- [server/pkg/agent/cursor_invocation.go](server/pkg/agent/cursor_invocation.go)
- [server/pkg/agent/cursor_invocation_other.go](server/pkg/agent/cursor_invocation_other.go)
- [server/pkg/agent/cursor_invocation_test.go](server/pkg/agent/cursor_invocation_test.go)
- [server/pkg/agent/cursor_invocation_windows.go](server/pkg/agent/cursor_invocation_windows.go)
- [server/pkg/agent/cursor_invocation_windows_test.go](server/pkg/agent/cursor_invocation_windows_test.go)
- [server/pkg/agent/cursor_stream_fixture_unix_test.go](server/pkg/agent/cursor_stream_fixture_unix_test.go)
- [server/pkg/agent/cursor_test.go](server/pkg/agent/cursor_test.go)
- [server/pkg/agent/deveco.go](server/pkg/agent/deveco.go)
- [server/pkg/agent/deveco_test.go](server/pkg/agent/deveco_test.go)
- [server/pkg/agent/exec_fixture_windows_test.go](server/pkg/agent/exec_fixture_windows_test.go)
- [server/pkg/agent/grok.go](server/pkg/agent/grok.go)
- [server/pkg/agent/grok_test.go](server/pkg/agent/grok_test.go)
- [server/pkg/agent/hermes.go](server/pkg/agent/hermes.go)
- [server/pkg/agent/hermes_test.go](server/pkg/agent/hermes_test.go)
- [server/pkg/agent/kimi.go](server/pkg/agent/kimi.go)
- [server/pkg/agent/kimi_test.go](server/pkg/agent/kimi_test.go)
- [server/pkg/agent/kiro.go](server/pkg/agent/kiro.go)
- [server/pkg/agent/kiro_test.go](server/pkg/agent/kiro_test.go)
- [server/pkg/agent/models.go](server/pkg/agent/models.go)
- [server/pkg/agent/models_test.go](server/pkg/agent/models_test.go)
- [server/pkg/agent/omp_session.go](server/pkg/agent/omp_session.go)
- [server/pkg/agent/omp_session_integration_test.go](server/pkg/agent/omp_session_integration_test.go)
- [server/pkg/agent/omp_session_test.go](server/pkg/agent/omp_session_test.go)
- [server/pkg/agent/omp_session_unix_test.go](server/pkg/agent/omp_session_unix_test.go)
- [server/pkg/agent/omp_test.go](server/pkg/agent/omp_test.go)
- [server/pkg/agent/openclaw.go](server/pkg/agent/openclaw.go)
- [server/pkg/agent/openclaw_stdout.go](server/pkg/agent/openclaw_stdout.go)
- [server/pkg/agent/openclaw_stdout_test.go](server/pkg/agent/openclaw_stdout_test.go)
- [server/pkg/agent/openclaw_test.go](server/pkg/agent/openclaw_test.go)
- [server/pkg/agent/opencode.go](server/pkg/agent/opencode.go)
- [server/pkg/agent/opencode_acp.go](server/pkg/agent/opencode_acp.go)
- [server/pkg/agent/opencode_acp_test.go](server/pkg/agent/opencode_acp_test.go)
- [server/pkg/agent/opencode_acp_unix_test.go](server/pkg/agent/opencode_acp_unix_test.go)
- [server/pkg/agent/opencode_mcp_test.go](server/pkg/agent/opencode_mcp_test.go)
- [server/pkg/agent/opencode_stdin_helper_test.go](server/pkg/agent/opencode_stdin_helper_test.go)
- [server/pkg/agent/opencode_stdin_unix_test.go](server/pkg/agent/opencode_stdin_unix_test.go)
- [server/pkg/agent/opencode_stdin_windows_test.go](server/pkg/agent/opencode_stdin_windows_test.go)
- [server/pkg/agent/opencode_test.go](server/pkg/agent/opencode_test.go)
- [server/pkg/agent/opencode_usage_test.go](server/pkg/agent/opencode_usage_test.go)
- [server/pkg/agent/opencode_v2.go](server/pkg/agent/opencode_v2.go)
- [server/pkg/agent/opencode_v2_terminal_test.go](server/pkg/agent/opencode_v2_terminal_test.go)
- [server/pkg/agent/opencode_v2_terminal_unix_test.go](server/pkg/agent/opencode_v2_terminal_unix_test.go)
- [server/pkg/agent/opencode_v2_test.go](server/pkg/agent/opencode_v2_test.go)
- [server/pkg/agent/pi.go](server/pkg/agent/pi.go)
- [server/pkg/agent/pi_test.go](server/pkg/agent/pi_test.go)
- [server/pkg/agent/proc_other.go](server/pkg/agent/proc_other.go)
- [server/pkg/agent/proc_windows.go](server/pkg/agent/proc_windows.go)
- [server/pkg/agent/proc_windows_test.go](server/pkg/agent/proc_windows_test.go)
- [server/pkg/agent/qoder.go](server/pkg/agent/qoder.go)
- [server/pkg/agent/qoder_test.go](server/pkg/agent/qoder_test.go)
- [server/pkg/agent/qwenpaw.go](server/pkg/agent/qwenpaw.go)
- [server/pkg/agent/qwenpaw_test.go](server/pkg/agent/qwenpaw_test.go)
- [server/pkg/agent/reasonix.go](server/pkg/agent/reasonix.go)
- [server/pkg/agent/stream_json_final_output_test.go](server/pkg/agent/stream_json_final_output_test.go)
- [server/pkg/agent/stream_json_result.go](server/pkg/agent/stream_json_result.go)
- [server/pkg/agent/stream_scanner.go](server/pkg/agent/stream_scanner.go)
- [server/pkg/agent/stream_scanner_test.go](server/pkg/agent/stream_scanner_test.go)
- [server/pkg/agent/testdata/claude-code-2.1.220-context-exhausted-resume.jsonl](server/pkg/agent/testdata/claude-code-2.1.220-context-exhausted-resume.jsonl)
- [server/pkg/agent/testdata/cursor-agent-2026.07.20-stream-json.jsonl](server/pkg/agent/testdata/cursor-agent-2026.07.20-stream-json.jsonl)
- [server/pkg/agent/testdata/openclaw-2026.5.5-stdout.json](server/pkg/agent/testdata/openclaw-2026.5.5-stdout.json)
- [server/pkg/agent/thinking.go](server/pkg/agent/thinking.go)
- [server/pkg/agent/thinking_test.go](server/pkg/agent/thinking_test.go)
- [server/pkg/agent/traecli.go](server/pkg/agent/traecli.go)
- [server/pkg/agent/traecli_test.go](server/pkg/agent/traecli_test.go)
- [server/pkg/agent/usage_contract_test.go](server/pkg/agent/usage_contract_test.go)
- [server/pkg/taskfailure/context_exhausted.go](server/pkg/taskfailure/context_exhausted.go)

</details>



The `server/pkg/agent/` package implements a comprehensive backend interface for managing AI coding agent providers. It abstracts over various CLI-based agent runtimes, enabling the Multica daemon to execute prompts, stream results, manage sessions, discover models and thinking levels, and handle provider-specific protocols such as stream-json, JSON-RPC, and the Anthropic Concordance Protocol (ACP). The package’s modular design delivers per-provider implementations in separate files, supports redaction of sensitive information, and manages process trees to ensure clean startup and shutdown.

---

## Purpose and Scope

This page details the technical implementation of the agent provider layer in the Multica backend, focusing on:

- The `Backend` interface abstraction and key data structures (`ExecOptions`, `Session`, `Result`).
- Streaming protocols in use: `stream-json` (Claude, Codex), JSON-RPC and ACP (Hermes, Kimi, Kiro, Grok, Trae, Copilot, and others).
- Per-provider implementation files (claude.go, codex.go, opencode.go, openclaw.go, cursor.go, copilot.go, hermes.go, kimi.go, kiro.go, qwen.go, grok.go, qoder.go, trae.go, antigravity.go, codebuddy.go, pi.go, deveco.go).
- Model catalog and thinking levels for reasoning effort controls.
- Management of process trees for clean execution and cancellation.
- Redaction utilities used to sanitize sensitive CLI arguments and logs.
  
This page is a leaf page; it references closely aligned child pages for the frontend UI view of runtimes and agent management.

Sources: [server/pkg/agent/agent.go:1-123](), [server/pkg/agent/claude.go:1-205](), [server/pkg/agent/codex.go:1-156](), [server/pkg/agent/hermes.go:1-169](), [server/pkg/agent/models.go:1-147](), [server/pkg/agent/thinking.go:1-182]()

---

## 1. Core Backend Abstraction

The heart of agent provider implementations is the `Backend` interface, which defines a method to execute prompts with given options and receive streaming results and a final outcome.

```go
type Backend interface {
	Execute(ctx context.Context, prompt string, opts ExecOptions) (*Session, error)
}
```

- The `Execute` method runs a prompt using the provider’s executable and returns a `*Session`.
- The `Session` exposes:
  - A channel of streamed `Message` events (`Messages`) from the running agent.
  - A channel or future-like `Result` (`Result`) containing the final outcome.

### ExecOptions Configuration

`ExecOptions` configures a single execution. It includes:

- `Cwd`: Working directory for the agent process.
- `Model`: The specific model to use (e.g., "openai/gpt-4o").
- `SystemPrompt`: An optional system prompt for providers that don't read it from disk.
- `ThreadName`: Identifier for the conversation thread.
- `MaxTurns`: Maximum number of turns for the agent.
- `Timeout`: Overall execution timeout.
- `SemanticInactivityTimeout`: Timeout for semantic inactivity during a turn.
- `FirstTurnNoProgressTimeout`: Specific timeout for the first turn to show progress.
- `IdleWatchdogTimeout`: Narrows the daemon's generic no-message watchdog.
- `HandshakeTimeout`: Bounds startup RPCs for long-lived protocol transports.
- `TurnInterruptTimeout`: Bounds the wait for a Codex app-server to acknowledge `turn/interrupt`.
- `ThreadHandshakeTimeout`: Budget for Codex's `thread/start` and `thread/resume` RPCs.
- `ResumeSessionID`: If non-empty, attempts to resume a previous agent session.
- `ResumeExpected`: Indicates if a session resume was intended.
- `ResumeContinuityNotice`: Text to prepend if a resume fails and a new thread starts.
- `ExtraArgs`: Daemon-wide default CLI arguments.
- `CustomArgs`: Per-agent CLI arguments.
- `QwenpawWorkspace`: Per-task QwenPaw workspace directory.
- `McpConfig`: JSON raw message for MCP server configuration.
- `ThinkingLevel`: Runtime-native reasoning/effort value (e.g., "high").
- `ServiceTier`: Runtime-native Codex execution tier (e.g., "priority").
- `OpenclawMode`: Chooses between local or gateway routing for OpenClaw.

This struct is extensible and used by all providers to adapt launch behavior.

### Session and Result

- `Session` represents an active agent execution holding live output.
- `Message` structs may represent text output, thinking signals, tool invocations, logs, or completion notices.
- `Result` captures the status (success, failure), error messages, token usage, and diagnostic detail once execution completes.

These abstractions decouple the Multica daemon’s task orchestration from the peculiarities of each CLI-based agent.

Sources: [server/pkg/agent/agent.go:17-123]()

---

## 2. Streaming JSON and JSON-RPC Protocols

Agent providers communicate with their CLIs primarily via:

- **Stream-JSON (NDJSON)**: Typically line-delimited JSON messages streamed via stdout. Used by Claude and Codex with variants.
- **JSON-RPC 2.0**: Bidirectional protocol for request-response with IDs, notifications, and method calls. Used notably for ACP-based agents (Hermes, Kimi, Kiro).
- **ACP (Anthropic Concordance Protocol)**: A JSON-RPC extension used by Anthropic-style agents like Hermes.

### Key Streaming Patterns

- Providers spawn the executable (`os/exec.Cmd`) with piped stdin/stdout.
- Output is read line-by-line asynchronously into message handlers.
- Messages are parsed into typed structs representing user/assistant events, tool calls, and control signals.
- Some providers auto-approve or reject certain requests (e.g., command approvals).
- Cancellation and timeouts propagate cleanly to the subprocess groups.

### JSON-RPC Client State (Codex Example)

The Codex backend manages pending RPC calls using maps keyed by request ID, supporting concurrency-safe request tracking. It automatically responds to certain server requests (e.g., command execution approval, patch approval) to keep the session progressing without user blocker.

The `codexClient` struct [server/pkg/agent/codex.go:157-167]() holds the state for a Codex JSON-RPC session, including:
- `stdin`: The `io.WriteCloser` for sending requests to the Codex process.
- `pending`: A map of `pendingRPC` structs, keyed by RPC ID, to track outstanding requests.
- `processDone`: A channel that closes when the Codex process exits.
- `onMessage`: A callback function for handling incoming `Message` events.
- `onTurnDone`: A callback function for handling turn completion.

The `handleLine` method [server/pkg/agent/codex.go:170-170]() is responsible for parsing incoming JSON-RPC messages from the Codex process's stdout and dispatching them to the appropriate handlers (e.g., `handleResponse`, `handleNotification`, `handleServerRequest`).

Sources: [server/pkg/agent/codex.go:3-156](), [server/pkg/agent/codex_test.go:15-258](), [server/pkg/agent/hermes.go:1-169]()

---

## 3. Per-Provider Implementations

Each agent provider has a dedicated Go source file implementing the `Backend` interface tailored to its executable’s protocol and CLI conventions.

### 3.1 Claude (Claude Code)

- File: `claude.go`
- Protocol: Stream-JSON NDJSON messages with interactive events.
- The `claudeBackend.Execute` method [server/pkg/agent/claude.go:60-160]() starts the Claude CLI in its own process group to ensure group signal cancellation.
- Handles MCP config injection via a temporary config file using `writeMcpConfigToTemp` [server/pkg/agent/claude.go:79-81]().
- Provides graceful process termination with signal handling and timeout grace via `claudeTerminateGrace` [server/pkg/agent/claude.go:29-33]().
- Parses assistant/user/system messages and tool invocation results using `handleAssistant` [server/pkg/agent/claude_test.go:23-50]() and `handleUser` [server/pkg/agent/claude_test.go:95-127]().
- Captures stderr output tails for error diagnosis using `newStderrTail` [server/pkg/agent/claude.go:151-151]().
- Supports task supplements for additional mid-run messages via `claudeSupplementSession` [server/pkg/agent/claude.go:137-139]().

### 3.2 Codex

- File: `codex.go`
- Protocol: JSON-RPC 2.0 to the Codex `app-server` with `--listen stdio://`.
- Implements a JSON-RPC client form: sending requests and receiving responses asynchronously.
- Manages handshake, timeouts, and first-turn silence timeouts using constants like `defaultCodexHandshakeTimeout` [server/pkg/agent/codex.go:62-62]() and `defaultCodexFirstTurnNoProgressTimeout` [server/pkg/agent/codex.go:55-61]().
- Supports service tiers (`priority`, `default`) and reasoning effort levels.
- Supports "steer" requests to supplement active turns via `supplementCodexTurn` [server/pkg/agent/codex_test.go:45-45]().
- Captures exit codes and stderr for diagnostic reporting.

### 3.3 OpenClaw

- File: `openclaw.go`
- Protocol: Streaming JSON events on stdout.
- Supports routing via embedded local or remote gateway.
- Requires a minimum runtime version for correct feature support.
- Emphasizes incremental streaming and tool invocation handling.

### 3.4 Hermes and ACP-Based Providers

- Files: `hermes.go`, `kimi.go`, `kiro.go`, `grok.go`, `trae.go`, `copilot.go`
- Protocol: Anthropic Concordance Protocol (ACP) layered over JSON-RPC.
- Logic includes parsing profile selection flags (`-p`, `--profile`) using `ParseHermesProfileArgs` [server/pkg/agent/hermes.go:81-117](), managing subcommands, and respecting argument parsing semantics.
- Performs model ID equivalence checks using `acpModelIDsEquivalent` [server/pkg/agent/hermes_test.go:87-87]() to avoid redundant model resets.
- Offers discovery of ACP config options and reasoning levels.

### 3.5 Other Providers

- Files like `codebuddy.go`, `pi.go`, `deveco.go`, `qwen.go`, `antigravity.go`, and `qoder.go` follow similar interface contracts with provider-specific nuances.

Sources: [server/pkg/agent/claude.go:1-205](), [server/pkg/agent/codex.go:1-156](), [server/pkg/agent/openclaw.go](), [server/pkg/agent/hermes.go:1-169](), [server/pkg/agent/hermes_test.go:87-87](), [server/pkg/agent/claude_test.go:23-127]()

---

## 4. Model Catalog and Thinking Levels

### 4.1 Model Catalog

The model catalogs represent lists of LLM models an agent provider exposes, including their IDs, labels, and associated metadata.

- `Model` struct [server/pkg/agent/models.go:34-48]() includes:
  - `ID`: Unique model string, often prefixed with the provider (e.g., `openai/gpt-4o`).
  - `Label`: User-facing display name.
  - `Provider`: Optional explicit provider.
  - `Default`: Marks default model for UI pickers.
  - `ServiceTiers`: Optional runtime service tier metadata.
  - `Thinking`: Optional reasoning/effort capability annotations.

- `UnavailableModel` [server/pkg/agent/models.go:65-71](): Models not runnable on this host (e.g., CLI too old); kept separate to avoid UI confusion.

- `Catalog` [server/pkg/agent/models.go:109-138]() aggregates discovered models, unavailable model listings, and flags fallback status (for static fallbacks).

### 4.2 Thinking Levels

- Represent per-model reasoning or effort levels (`low`, `medium`, `high`, `xhigh`, `max`, etc.) as defined by `ModelThinking` [server/pkg/agent/models.go:88-94]() and `ThinkingLevel` [server/pkg/agent/models.go:101-105]().
- Dynamically discovered from CLI capabilities or static catalogs. For example, `claudeEffortRe` [server/pkg/agent/thinking.go:97-97]() parses the `--help` output of the Claude CLI to extract supported effort levels.
- The frontend UI exposes these to users as dropdown controls.
- Cache mechanisms exist to avoid repeated expensive CLI version/discovery lookups, managed by `thinkingCache` [server/pkg/agent/thinking.go:51-54]().

### Model Discovery Flow

Discovery involves executing agent CLIs with debug commands or `--help` to parse supported models and effort levels. The system caches both models and thinking levels keyed by CLI version and path. For example, `ListModels` [server/pkg/agent/models.go:150-150]() orchestrates this discovery, potentially falling back to static catalogs if dynamic discovery fails, as seen in `TestListModelsCopilotFallsBackToStatic` [server/pkg/agent/models_test.go:59-87]().

Sources: [server/pkg/agent/models.go:23-147](), [server/pkg/agent/thinking.go:1-182](), [server/pkg/agent/models_test.go:59-87](), [server/pkg/agent/thinking.go:97-97]()

---

## 5. Process Trees and Graceful Shutdown

Providers spawn subprocesses using platform-native process group management to ensure all subprocesses (MCP servers, tool shells) terminate together.

- `startOwnedProcessTree` [server/pkg/agent/claude.go:155-155]() prepares a process group for the main CLI subprocess.
- Cancellation intercepts default context kill to perform graceful SIGTERM followed by SIGKILL after a timeout.
- Providers implement configurable grace windows for shutdown to let output flush telemetry logs, such as `codexGracefulShutdown` [server/pkg/agent/codex.go:132-137]() and `claudeTerminateGrace` [server/pkg/agent/claude.go:29-33]().
- Handles race conditions with process reaping and command cancellation delays.

Sources: [server/pkg/agent/claude.go:116-140](), [server/pkg/agent/codex.go:125-155](), [server/pkg/agent/codex.go:132-137](), [server/pkg/agent/claude.go:29-33]()

---

## 6. Redaction and Logging

To protect secrets and tokens, the agent package and the daemon apply redaction filters.

- Redaction utility lives in `server/pkg/redact`.
- CLI arguments and prompt text are sanitized before logging. For example, `sanitizeCodexDiagnostic` [server/pkg/agent/codex.go:122-124]() is used for Codex diagnostics.
- Error traces incorporate truncated stderr tails capturing raw CLI error output without leaking sensitive tokens.

Sources: [server/pkg/agent/codex.go:23](), [server/pkg/agent/claude.go:130-140](), [server/pkg/agent/codex.go:122-124]()

---

## Diagrams Bridging Natural Language to Code Entities

### Agent Execution and Streaming Flow

```mermaid
sequenceDiagram
    participant Daemon as "daemon.Worker"
    participant Backend as "agent.Backend"
    participant Session as "agent.Session"
    participant MsgCh as "Session.Messages (chan Message)"
    participant ResultCh as "Session.Result (chan Result)"
    participant Proc as "exec.Cmd (Agent CLI Process)"

    Daemon->>Backend: Execute(ctx, prompt, ExecOptions)
    Backend->>Proc: Start CLI executable, pipe stdin/stdout/stderr
    Proc->>Backend: Stream JSON/NDJSON/JSON-RPC lines
    Backend->>MsgCh: Parse lines to Message structs, send into Messages chan
    Daemon->>MsgCh: Read streaming output as it arrives
    Proc->>Backend: Process exit with status
    Backend->>ResultCh: Send final Result
    Daemon->>ResultCh: Await and consume Result to complete task
```

Sources: [server/pkg/agent/agent.go:17-52](), [server/pkg/agent/claude.go:40-185](), [server/pkg/agent/codex.go:120-150]()

---

### Model Discovery and Thinking Catalog Pipeline

```mermaid
graph TD
    subgraph Backend Code Entities
        LM["agent.ListModels(ctx, provider, cmd)"]
        MC["agent.modelCache map[string]modelCacheEntry"]
        TC["agent.thinkingCache map[thinkingCacheKey]thinkingCacheEntry"]
        AC["agent.annotateClaudeThinking(ctx, models, cmd)"]
        DC["agent.discoverCodexModels(ctx, cmd)"]
        DH["agent.discoverHermesModels(ctx, cmd)"]
        DK["agent.discoverKimiModels(ctx, cmd)"]
        OC["agent.discoverOpencodeModels(ctx, cmd)"]
        PI["agent.discoverPiModels(ctx, cmd)"]
    end

    subgraph Provider CLIs
        Claude["claude --help / debug models"]
        Codex["codex debug models"]
        Hermes["hermes acp (JSON-RPC)"]
        Kimi["kimi-code provider JSON-RPC"]
        Opencode["opencode --help"]
        Pi["pi --help"]
    end

    LM --> MC
    LM --> TC
    MC -->|cache miss| AC
    MC -->|cache miss| DC
    MC -->|cache miss| DH
    MC -->|cache miss| DK
    MC -->|cache miss| OC
    MC -->|cache miss| PI
    AC --> Claude
    DC --> Codex
    DH --> Hermes
    DK --> Kimi
    OC --> Opencode
    PI --> Pi
```

Sources: [server/pkg/agent/models.go:108-147](), [server/pkg/agent/thinking.go:1-182](), [server/pkg/agent/models_test.go:163-196]()

---

# Summary

The agent provider implementations in Multica standardize disparate AI coding agent CLIs under a unified backend interface. Providers handle executable invocation, streaming output parsing, JSON-RPC/ACP protocol handling, model and thinking discovery, and graceful process management. This modular architecture enables Multica to integrate a variety of AI models and runtimes seamlessly while exposing rich options like reasoning effort levels and service tiers to users.

This layer forms the foundation for Multica’s AI-native capabilities, presented via higher-level agent configuration, task lifecycle management, and front-end UI controls.

---

# Sources

- server/pkg/agent/agent.go:1-123
- server/pkg/agent/claude.go:1-205
- server/pkg/agent/claude_test.go:1-248
- server/pkg/agent/codex.go:1-156
- server/pkg/agent/codex_test.go:1-258
- server/pkg/agent/hermes.go:1-169
- server/pkg/agent/hermes_test.go:1-220
- server/pkg/agent/models.go:1-147
- server/pkg/agent/models_test.go:1-196
- server/pkg/agent/thinking.go:1-182
- server/pkg/agent/thinking_test.go:1-146
- server/pkg/agent/openclaw.go
- packages/views/runtimes/utils.ts

---

# Page: Onboarding, Analytics and Feature Flags

# Onboarding, Analytics and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts](apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts)
- [packages/core/onboarding/index.ts](packages/core/onboarding/index.ts)
- [packages/core/onboarding/step-order.ts](packages/core/onboarding/step-order.ts)
- [packages/core/onboarding/store.ts](packages/core/onboarding/store.ts)
- [packages/core/onboarding/types.ts](packages/core/onboarding/types.ts)
- [packages/views/locales/en/onboarding.json](packages/views/locales/en/onboarding.json)
- [packages/views/locales/ja/onboarding.json](packages/views/locales/ja/onboarding.json)
- [packages/views/locales/ko/onboarding.json](packages/views/locales/ko/onboarding.json)
- [packages/views/locales/zh-Hans/onboarding.json](packages/views/locales/zh-Hans/onboarding.json)
- [packages/views/onboarding/onboarding-flow.tsx](packages/views/onboarding/onboarding-flow.tsx)
- [packages/views/onboarding/steps/step-platform-fork.tsx](packages/views/onboarding/steps/step-platform-fork.tsx)
- [packages/views/onboarding/steps/step-runtime-connect.test.tsx](packages/views/onboarding/steps/step-runtime-connect.test.tsx)
- [packages/views/onboarding/steps/step-runtime-connect.tsx](packages/views/onboarding/steps/step-runtime-connect.tsx)
- [server/internal/analytics/events.go](server/internal/analytics/events.go)
- [server/internal/analytics/events_test.go](server/internal/analytics/events_test.go)
- [server/internal/handler/onboarding.go](server/internal/handler/onboarding.go)
- [server/internal/metrics/business_events.go](server/internal/metrics/business_events.go)
- [server/internal/metrics/labels_pr3.go](server/internal/metrics/labels_pr3.go)
- [server/internal/metrics/labels_pr3_test.go](server/internal/metrics/labels_pr3_test.go)
- [server/internal/metrics/record_event_test.go](server/internal/metrics/record_event_test.go)

</details>



This page provides a high-level overview of the new-user onboarding experience, operational telemetry, and feature-flag plumbing in Multica. For detailed step-by-step implementations, runtime connection specifics, event taxonomies, and feature flag rules, see the child pages:
- [Onboarding Steps and Runtime Connect](#11.1)
- [Analytics, Telemetry and Feature Flags](#11.2)

---

## 1. System Architecture and Boot Sequence

The onboarding system, configuration initialization, and telemetry infrastructure are orchestrated across the frontend client packages and the Go backend. When a client boots up, the `CoreProvider` initializes singletons and establishes the API client [packages/core/platform/core-provider.tsx:79-102](). Concurrently, the `AuthInitializer` mounts to capture signup attribution sources, fetch instance configuration from `/api/config`, and initialize analytics clients [packages/core/platform/auth-initializer.tsx:59-111]().

```mermaid
graph TD
    subgraph "Frontend Runtime"
        CP["CoreProvider [packages/core/platform/core-provider.tsx]"]
        AI["AuthInitializer [packages/core/platform/auth-initializer.tsx]"]
        OF["OnboardingFlow [packages/views/onboarding/onboarding-flow.tsx]"]
    end

    subgraph "Backend API"
        GC["Handler.GetConfig [server/internal/handler/config.go]"]
        CO["Handler.CompleteOnboarding [server/internal/handler/onboarding.go]"]
        FF["featureflags.EvaluateFrontendPublicFlags [server/internal/featureflags/keys.go]"]
    end

    CP -- "initCore / ApiClient" --> AI
    AI -- "GET /api/config" --> GC
    GC -- "evaluates" --> FF
    OF -- "PATCH /api/me/onboarding" --> CO
```

The above diagram illustrates the key components involved during initialization. The `CoreProvider` prepares the API client and shared stores. The `AuthInitializer` fetches runtime configuration and initializes analytics telemetry such as PostHog when enabled by server config. The `/api/config` endpoint serves public runtime configuration including feature flags, enabling client behavior adaptation without rebuilds. The onboarding UI (`OnboardingFlow`) interacts with backend handlers to persist onboarding progress and user data.

Sources: [packages/core/platform/core-provider.tsx:79-102](), [packages/core/platform/auth-initializer.tsx:59-111](), [server/internal/handler/config.go:103-127](), [server/internal/featureflags/keys.go:72-81](), [server/internal/handler/onboarding.go:69-128]()

---

## 2. Onboarding Experience Overview

Multica’s onboarding flow guides new users through profile setup, workspace creation, and AI runtime connection. It is orchestrated as a multi-step sequence within the `OnboardingFlow` React component, which manages state across these main phases:

- **Welcome & Introduction** — The initial entry screen offers a friendly intro to Multica’s AI-driven workspace model with an option to skip if already onboarded. This is handled by the `StepWelcome` component [packages/views/locales/en/onboarding.json:15-45]().
- **Questionnaire** — Gathering user background including role, source, and intended use cases. Answers persist in user metadata to prefill on return. The `StepAboutYou` component manages this [packages/views/locales/en/onboarding.json:61-107]().
- **Workspace Setup** — Enables creation of a new workspace or continuation with an existing one, including URL slug and issue prefix configuration. This step is managed by `StepWorkspace` [packages/views/locales/en/onboarding.json:134-163]().
- **Runtime and Agent Setup** — Users install or connect AI agent runtimes (e.g., local CLI agents like Claude or Codex). Desktop clients scan for local runtimes automatically. This involves `StepPlatformFork` for web clients and `StepRuntimeConnect` for desktop clients [packages/views/onboarding/steps/step-platform-fork.tsx:31-49](), [packages/views/onboarding/steps/step-runtime-connect.tsx:40-46]().

Transitions between these steps use the `OnboardingFlow` component [packages/views/onboarding/onboarding-flow.tsx:161-164]() that handles loading states and persistence. On completion, the workflow can take one of several exit paths: launching the real agent chat runtime, skipping runtime connection, or proceeding with an existing workspace [packages/views/onboarding/onboarding-flow.tsx:127-156](). The `completeOnboarding` function is called to mark the user as onboarded [packages/core/onboarding/store.ts]().

For detailed walkthroughs of each onboarding step component, CLI installation instructions, and backend persistence logic, see [Onboarding Steps and Runtime Connect](#11.1).

Sources: [packages/views/onboarding/onboarding-flow.tsx:127-156](), [packages/views/onboarding/steps/step-runtime-connect.tsx:68-158](), [server/internal/handler/onboarding.go:69-128](), [packages/views/locales/en/onboarding.json:15-45](), [packages/views/locales/en/onboarding.json:61-107](), [packages/views/locales/en/onboarding.json:134-163](), [packages/views/onboarding/steps/step-platform-fork.tsx:31-49](), [packages/views/onboarding/steps/step-runtime-connect.tsx:40-46](), [packages/core/onboarding/store.ts]()

---

## 3. Configuration, Telemetry and Feature Flags

The Multica server exposes a public endpoint `/api/config` that delivers build/runtime configuration and feature flag states to the client at startup [server/internal/handler/config.go:103-127](). This setup supports dynamic adaptation of UI elements (e.g., signup enablement, workspace creation availability, Google OAuth setup) without requiring frontend rebuilds for self-hosted deployments.

```mermaid
graph TD
    subgraph "Backend Config Space"
        GC["Handler.GetConfig (config API) [server/internal/handler/config.go]"]
        FFK["featureflags.EvaluateFrontendPublicFlags [server/internal/featureflags/keys.go]"]
        AE["analytics.EnvironmentFromEnv [server/internal/analytics/events.go]"]
    end

    subgraph "Frontend Client Space"
        AI["AuthInitializer [packages/core/platform/auth-initializer.tsx]"]
        CS["configStore [packages/core/config/index.ts]"]
        PH["initAnalytics [packages/core/analytics]"]
    end

    GC -- "returns AppConfig JSON" --> AI
    AI -- "sets configStore" --> CS
    AI -- "initializes PostHog if key present" --> PH
    GC -- "reads feature flags" --> FFK
    GC -- "reads PostHog env" --> AE
```

**Feature Flags**  
Multica uses a structured set of feature flags to gate experimental or rollout features such as `BillingWorkspaceSubscriptions`, `ComposioMCPApps` (agent app management UI), and early plugins infrastructure (`PluginsV1`) [server/internal/featureflags/keys.go:9-54](). Flags are evaluated server-side and their boolean states are safely exposed in the public config JSON.

**Telemetry & Metrics**  
Server-side events are tracked for business metrics primarily via Prometheus counters. A categorized set of events (`metricsOnlyEvents`) are intentionally excluded from PostHog to reduce redundancy and privacy risk. As of MUL-4127, PostHog is no longer used for server-side product analytics; all server-side events are now metrics-only, recorded to Prometheus [server/internal/analytics/events.go:36-83](). PostHog on the frontend mainly captures client-side telemetry such as errors and exceptions.

**Dynamic Runtime Configuration**  
Other config properties include CDN domain/signing flags for secure media URLs, daemon server URLs for local runtime integration, and workspace creation toggles for controlled self-hosted environments. Config changes propagate reactively via `configStore` on the frontend to enable adaptive UI features without redeploys [packages/core/config/index.ts](). 

For a comprehensive breakdown of the PostHog analytics client, event taxonomy, business metrics instrumentation, self-hosted telemetry options, and core feature-flag keys and usage, see the [Analytics, Telemetry and Feature Flags](#11.2) child page.

Sources: [server/internal/handler/config.go:103-127](), [server/internal/featureflags/keys.go:9-54](), [server/internal/analytics/events.go:36-83](), [packages/core/platform/auth-initializer.tsx:59-111](), [packages/core/config/index.ts]()

---

# Additional Diagrams: Bridging Natural Language Space to Code Entities

### Diagram 1: Onboarding User Journey to Code Components

```mermaid
graph LR
    "User" --> "Welcome Screen"
    "Welcome Screen" --> "Questionnaire Form"
    "Questionnaire Form" --> "Workspace Selection / Creation"
    "Workspace Selection / Creation" --> "Runtime Setup Instructions"
    "Runtime Setup Instructions" --> "Runtime Connection & Agent Launch"

    "Welcome Screen" --->|React Component| StepWelcome["StepWelcome (react component) [packages/views/onboarding/steps/step-welcome.tsx]"]
    "Questionnaire Form" --->|React Component| StepAboutYou["StepAboutYou (react component) [packages/views/onboarding/steps/step-about-you.tsx]"]
    "Workspace Selection / Creation" --->|React Component| StepWorkspace["StepWorkspace (react component) [packages/views/onboarding/steps/step-workspace.tsx]"]
    "Runtime Setup Instructions" --->|React Component| StepPlatformFork["StepPlatformFork (react component) [packages/views/onboarding/steps/step-platform-fork.tsx]"]
    "Runtime Connection & Agent Launch" --->|React Component| StepRuntimeConnect["StepRuntimeConnect (react component) [packages/views/onboarding/steps/step-runtime-connect.tsx]"]

    StepWelcome --> OnboardingFlow["OnboardingFlow (state machine controller) [packages/views/onboarding/onboarding-flow.tsx]"]
    OnboardingFlow --> BackendOnboardingHandler["Onboarding backend handler [server/internal/handler/onboarding.go]"]
```

This diagram connects the user's natural mental flow through onboarding to the React components managing each step and backend persistence handlers responsible for saving progress and configuring runtimes.

Sources: [packages/views/onboarding/steps/step-welcome.tsx](), [packages/views/onboarding/steps/step-about-you.tsx](), [packages/views/onboarding/steps/step-workspace.tsx](), [packages/views/onboarding/steps/step-platform-fork.tsx](), [packages/views/onboarding/steps/step-runtime-connect.tsx](), [packages/views/onboarding/onboarding-flow.tsx](), [server/internal/handler/onboarding.go]()

### Diagram 2: Telemetry and Feature Flags Code Mapping

```mermaid
graph TD
    "Frontend Client" --> CoreProvider["CoreProvider (API Client Setup) [packages/core/platform/core-provider.tsx]"]
    CoreProvider --> AuthInitializer["AuthInitializer (Config + Analytics Init) [packages/core/platform/auth-initializer.tsx]"]
    AuthInitializer --> ConfigStore["configStore (runtime config) [packages/core/config/index.ts]"]
    AuthInitializer --> AnalyticsInit["PostHog Init [packages/core/analytics]"]

    "Backend Server" --> ConfigHandler["Handler.GetConfig (config API) [server/internal/handler/config.go]"]
    ConfigHandler --> FeatureFlags["featureflags.EvaluateFrontendPublicFlags (flags eval) [server/internal/featureflags/keys.go]"]
    ConfigHandler --> AnalyticsEnv["analytics.EnvironmentFromEnv (telemetry env) [server/internal/analytics/events.go]"]
```

This illustrates how the frontend initialization logic integrates with backend APIs to retrieve configuration, evaluate feature flags, and initialize telemetry for client sessions.

Sources: [packages/core/platform/core-provider.tsx](), [packages/core/platform/auth-initializer.tsx](), [packages/core/config/index.ts](), [packages/core/analytics](), [server/internal/handler/config.go](), [server/internal/featureflags/keys.go](), [server/internal/analytics/events.go]()

---

This overview sketches the interactions and high-level components for onboarding, runtime connectivity, analytics, and feature flag evaluation in Multica. For detailed usage, implementation, and testing patterns, refer to the dedicated child pages linked at the top.

Sources:  
- [packages/core/platform/core-provider.tsx:79-102]()  
- [packages/core/platform/auth-initializer.tsx:59-111]()  
- [packages/views/onboarding/onboarding-flow.tsx:127-156]()  
- [packages/views/onboarding/steps/step-runtime-connect.tsx:68-158]()  
- [server/internal/handler/onboarding.go:69-128]()  
- [server/internal/handler/config.go:103-127]()  
- [server/internal/featureflags/keys.go:9-54]()  
- [server/internal/analytics/events.go:36-83]()  
- [packages/core/config/index.ts]()

---

# Page: Onboarding Steps and Runtime Connect

# Onboarding Steps and Runtime Connect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts](apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts)
- [apps/docs/content/docs/install-agent-runtime.fr.mdx](apps/docs/content/docs/install-agent-runtime.fr.mdx)
- [apps/docs/content/docs/install-agent-runtime.ja.mdx](apps/docs/content/docs/install-agent-runtime.ja.mdx)
- [apps/docs/content/docs/install-agent-runtime.ko.mdx](apps/docs/content/docs/install-agent-runtime.ko.mdx)
- [apps/docs/content/docs/install-agent-runtime.mdx](apps/docs/content/docs/install-agent-runtime.mdx)
- [apps/docs/content/docs/install-agent-runtime.zh.mdx](apps/docs/content/docs/install-agent-runtime.zh.mdx)
- [apps/docs/content/docs/providers.ja.mdx](apps/docs/content/docs/providers.ja.mdx)
- [apps/docs/content/docs/providers.ko.mdx](apps/docs/content/docs/providers.ko.mdx)
- [apps/docs/content/docs/providers.mdx](apps/docs/content/docs/providers.mdx)
- [apps/docs/content/docs/providers.zh.mdx](apps/docs/content/docs/providers.zh.mdx)
- [packages/core/onboarding/index.ts](packages/core/onboarding/index.ts)
- [packages/core/onboarding/step-order.ts](packages/core/onboarding/step-order.ts)
- [packages/core/onboarding/store.ts](packages/core/onboarding/store.ts)
- [packages/core/onboarding/types.ts](packages/core/onboarding/types.ts)
- [packages/views/locales/en/onboarding.json](packages/views/locales/en/onboarding.json)
- [packages/views/locales/ja/onboarding.json](packages/views/locales/ja/onboarding.json)
- [packages/views/locales/ko/onboarding.json](packages/views/locales/ko/onboarding.json)
- [packages/views/locales/zh-Hans/onboarding.json](packages/views/locales/zh-Hans/onboarding.json)
- [packages/views/onboarding/onboarding-flow.tsx](packages/views/onboarding/onboarding-flow.tsx)
- [packages/views/onboarding/steps/step-platform-fork.tsx](packages/views/onboarding/steps/step-platform-fork.tsx)
- [packages/views/onboarding/steps/step-runtime-connect.test.tsx](packages/views/onboarding/steps/step-runtime-connect.test.tsx)
- [packages/views/onboarding/steps/step-runtime-connect.tsx](packages/views/onboarding/steps/step-runtime-connect.tsx)
- [server/internal/analytics/events.go](server/internal/analytics/events.go)
- [server/internal/analytics/events_test.go](server/internal/analytics/events_test.go)
- [server/internal/daemon/agents_probe.go](server/internal/daemon/agents_probe.go)
- [server/internal/daemon/agents_probe_dsh_test.go](server/internal/daemon/agents_probe_dsh_test.go)
- [server/internal/daemon/dsh_profile.go](server/internal/daemon/dsh_profile.go)
- [server/internal/daemon/dsh_profile_test.go](server/internal/daemon/dsh_profile_test.go)
- [server/internal/handler/onboarding.go](server/internal/handler/onboarding.go)
- [server/internal/metrics/business_events.go](server/internal/metrics/business_events.go)
- [server/internal/metrics/labels_pr3.go](server/internal/metrics/labels_pr3.go)
- [server/internal/metrics/labels_pr3_test.go](server/internal/metrics/labels_pr3_test.go)
- [server/internal/metrics/record_event_test.go](server/internal/metrics/record_event_test.go)
- [server/internal/service/agent_ready.go](server/internal/service/agent_ready.go)
- [server/internal/service/reason_code_test.go](server/internal/service/reason_code_test.go)

</details>



## Purpose and Scope
This page provides a comprehensive technical explanation of the Multica onboarding flow and the runtime connection process. It covers key UI steps such as `StepWelcome`, `StepQuestionnaire`, `StepWorkspace`, `StepPlatformFork`, `StepRuntimeConnect`, and `StepAgent`, alongside CLI installation instructions, onboarding state management, and the backend handler responsible for tracking onboarding completion. The runtime connection involves the registration of local or remote agent runtimes to enable AI agents ("Mika") to function within the workspace.

The explanation includes implementation details, key data flows, class/function roles, and Mermaid diagrams bridging user-facing terminology with specific code entities.

Sources: [packages/views/onboarding/onboarding-flow.tsx:127-130](), [server/internal/handler/onboarding.go:69-128](), [packages/views/onboarding/steps/step-runtime-connect.tsx:40-84](), [packages/views/runtimes/components/connect-remote-dialog.tsx:1-202]()

---

## Overview and State Management

Onboarding in Multica is a multi-step interactive process designed to onboard new users efficiently while connecting necessary back-end runtimes.

### Onboarding Flow Client

- The entrypoint for this flow is the `OnboardingFlow` React component. It manages step progression, selected workspace, questionnaire answers, and handles onboarding completion [packages/views/onboarding/onboarding-flow.tsx:127-130]().
- This flow supports several modes, including `"first_run"` for brand-new users and `"new_workspace"` for creating additional workspaces.

### Questionnaire and Workspace Management

- The questionnaire collects user metadata like role, use case, and acquisition source, stored in JSON with backward compatibility for earlier data formats [packages/views/onboarding/onboarding-flow.tsx:27-80](), [server/internal/handler/onboarding.go:144-170]().
- Workspace selection and creation happens at the `StepWorkspace`. Users specify workspace names, URLs (slug), and issue key prefixes, enabling multi-tenant isolation and personalized issue workflows.

### Step Transition and Onboarding State

- The current step, questionnaire answers, and workspace are stored in React state and are initialized or restored from server-persisted user data.
- Skipping or finishing onboarding sets flags via server API and client stores (`useWelcomeStore`).
- The onboarding process coordinates tightly with runtime detection and registration before final onboarding completion.

Sources: [packages/views/onboarding/onboarding-flow.tsx:127-160](), [server/internal/handler/onboarding.go:69-183](), [packages/core/onboarding/store.ts:1-30]()

---

## Runtime Connection Step and CLI Installation

The onboarding flow’s runtime connection involves detecting, selecting, or installing a runtime for AI agents to execute tasks.

### StepRuntimeConnect (Desktop)

- This step owns the full window UI on desktop and uses `useRuntimePicker`, a custom hook that fetches runtime lists continuously via polling (every 2 seconds) and reacts instantly to WebSocket events like `daemon:register` to update the runtime list [packages/views/onboarding/steps/step-runtime-connect.tsx:40-84]().
- It handles three runtime states:
  - **Scanning:** Searching for available runtimes.
  - **Found:** One or more runtimes detected.
  - **Empty:** No runtimes found after a timeout.
- Two timeouts govern these states:
  - **Soft Timeout (5 seconds):** Transition from scanning to empty if no runtimes and not pending.
  - **Hard Timeout (20 seconds):** Absolute ceiling to avoid indefinite scanning [packages/views/onboarding/steps/step-runtime-connect.tsx:94-99]().

### CLI Installation and Pairing (Web via ConnectRemoteDialog)

- For web users or when no local runtime is detected, the `ConnectRemoteDialog` component provides CLI install and setup instructions, including commands to configure server URLs, login with tokens, and start the daemon [packages/views/runtimes/components/connect-remote-dialog.tsx:40-162]().
- The dialog listens for `daemon:register` WebSocket events and automatically advances to a success step once the runtime is properly registered.
- CLI install commands use a shell script fetched from GitHub, e.g., `curl -fsSL https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.sh | bash`.

### User Interaction and Navigation after Runtime Connect

- After runtime registration, users can jump directly to configuring agents or view detailed runtime info.
- The runtime picker labels runtimes by ownership and status, assisting user decisions.

Sources: [packages/views/onboarding/steps/step-runtime-connect.tsx:40-182](), [packages/views/runtimes/components/connect-remote-dialog.tsx:1-162](), [apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts:1-10]()

---

## Onboarding Store and Backend Handler

### Onboarding Store

- Client-side onboarding state, including answers to onboarding questions and onboarding completion flags, is managed within a Zustand store (`useWelcomeStore`) [packages/core/onboarding/store.ts:1-30]().

### Backend Handler: CompleteOnboarding

- The Go HTTP handler `CompleteOnboarding` marks the user as having completed onboarding by setting a timestamp (`onboarded_at`) in the database [server/internal/handler/onboarding.go:69-128]().
- It accepts optional JSON input specifying `completion_path` and `workspace_id` mainly for analytics segmentation.
- The handler validates inputs, is idempotent (marks onboarding complete once per user), and emits the analytics event `onboarding_completed` exactly once per user to Prometheus [server/internal/analytics/events.go:1-91]() and PostHog telemetry.
- Valid completion paths include scenarios such as full onboarding, runtime skipped, cloud waitlist, and others.
- The former onboarding agent creation and onboarding guide issue creation are now handled in frontend or runtime-connected flows, not within this handler.

Sources: [server/internal/handler/onboarding.go:69-128](), [server/internal/analytics/events.go:7-91]()

---

## Detailed Data Flow Diagram: Client Onboarding to Backend and Daemon

```mermaid
graph TD
  %% Client Tier
  OF["OnboardingFlow (packages/views/onboarding/onboarding-flow.tsx)"]
  SR["StepRuntimeConnect (step-runtime-connect.tsx)"]
  CRD["ConnectRemoteDialog (connect-remote-dialog.tsx)"]

  %% Server Tier
  HC["CompleteOnboarding Handler (server/internal/handler/onboarding.go)"]
  DB["PostgreSQL DB (users, workspaces, runtimes)"]
  RH["realtime.Hub (WS events)"]

  %% Daemon Tier
  CLI["multica CLI Daemon (local or remote runtime)"]

  %% Edges
  OF -->|POST /api/me/onboarding/complete| HC
  HC -->|MarkUserOnboarded / emit onboarding_completed| DB
  CLI -->|POST /api/daemon/register| RH
  RH -->|WS event daemon:register| SR
  SR -->|Invalidate runtimeKeys.all query| OF
  CRD -->|Install CLI + setup commands| CLI
```

This diagram showcases the interaction among client UI components, backend state updates, analytics events, websocket real-time signals, and the local or remote daemon that runs AI agents.

Sources: [packages/views/onboarding/onboarding-flow.tsx](), [packages/views/onboarding/steps/step-runtime-connect.tsx](), [packages/views/runtimes/components/connect-remote-dialog.tsx](), [server/internal/handler/onboarding.go](), [server/internal/analytics/events.go]()

---

## CLI Installation Instructions and Daemon Setup (from ConnectRemoteDialog)

The `ConnectRemoteDialog` component provides detailed instructions for installing the Multica CLI and setting up the daemon. These instructions are crucial for users to connect their local AI coding tools as runtimes.

### Supported AI Coding Tools

Multica supports a wide range of AI coding tools, each with specific detection commands, session resumption capabilities, MCP management, model selection, and skill injection paths. The daemon probes for these tools on the user's machine.

| Tool | Detected command | Session resumption | Multica-managed MCP | Model picked in Multica | Skill injection path | Minimum version |
|---|---|---:|---:|---:|---|---|
| Antigravity | `agy` | ✓ | — | ✓ | `.agents/skills/` | 1.1.10 |
| Claude Code | `claude` | ✓ | ✓ | ✓ | `.claude/skills/` | 2.0.0 |
| CodeBuddy | `codebuddy` | ✓ | ✓ | ✓ | `.codebuddy/skills/` | |
| CodeArts | `codearts` | ✓ | ✓ | ✓ | `.codeartsdoer/skills/` | |
| Codex | `codex` | ✓ | ✓ | ✓ | `$CODEX_HOME/skills/` | 0.100.0 |
| GitHub Copilot CLI | `copilot` | ✓ | — | ✓ | `.github/skills/` | 1.0.0 |
| Cursor Agent | `cursor-agent` | ✓ | ✓ | ✓ | `.cursor/skills/` | |
| DeepSeek Harness | `dsh` | ✓ | ✓ | ✓ | `.dsh/skills/` | |
| DevEco Code | `deveco` | ✓ | — | ✓ | `.deveco/skills/` | |
| Grok | `grok` | ✓ | ✓ | ✓ | `.grok/skills/` | 0.2.89 |
| Hermes | `hermes` | ✓ | ✓ | ✓ | per-run `HERMES_HOME/skills/` | |
| Kimi CLI | `kimi` | ✓ | ✓ | ✓ | `.kimi/skills/` | |
| Kiro CLI | `kiro-cli` | ✓ | ✓ | ✓ | `.kiro/skills/` | |
| MiniMax Code | `mcode` | — | ✓ | — | `.minimax/skills/` | 0.1.2 |
| Muse Code | `muse` | ✓ | — | ✓ | `.agents/skills/` | |
| Devin CLI | `devin` | ✓ | ✓ | ✓ | `.devin/skills/` | 3000.3.22 |
| OpenClaw | `openclaw` | ✓ | ✓ | ✓ | `skills/` | |
| OpenCode | `opencode` | ✓ | ✓ | ✓ | `.opencode/skills/` | 1.1.54 |
| Pi coding agent | `pi` | ✓ | ✓ | ✓ | `.pi/skills/` | |
| Oh-My-Pi | `omp` | ✓ | ✓ | ✓ | `.omp/skills/` | |
| Qoder CLI | `qodercli` | ✓ | ✓ | ✓ | `.qoder/skills/` | |
| Qoder CN CLI | `qoderclicn` | ✓ | ✓ | ✓ | `.qoder/skills/` | |
| Qwen Code | `qwen` | ✓ | ✓ | ✓ | `.qwen/skills/` | 0.20.0 |
| QwenPaw | `qwenpaw` | ✓ | ✓ | — | per-run workspace `skills/` | |
| Reasonix | `reasonix` | ✓ | ✓ | ✓ | `.reasonix/skills/` | |
| TRAE CLI | `traecli` | ✓ | ✓ | ✓ | `.traecli/skills/` | |
| Dim | `dim` | ✓ | ✓ | ✓ | — | 0.3.10 |
| ZeroClaw | `zeroclaw` | ✓ | — | — | — | 0.8.0 |

Sources: [apps/docs/content/docs/providers.mdx:22-51](), [apps/docs/content/docs/install-agent-runtime.mdx:66-78]()

### CLI Installation Steps

The `ConnectRemoteDialog` provides platform-specific instructions for installing the Multica CLI and starting the daemon.

1.  **Install the Multica CLI:**
    - **macOS / Linux:**
        ```bash
        curl -fsSL https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.sh | bash
        ```
    - **Windows (PowerShell):**
        ```powershell
        irm https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.ps1 | iex
        ```
2.  **Start the daemon:**
    - After installation, users are instructed to run `multica daemon start` to launch the daemon. The daemon will then automatically register available AI coding tools as runtimes.

The `probeAgentCLIs` function in the daemon is responsible for discovering these tools. It first uses `exec.LookPath` and then falls back to `cachedShellResolvedAgents` which forks the user's login shell to resolve commands, especially for tools installed via shell-managed environments (e.g., `nvm`, `fnm`) [server/internal/daemon/agents_probe.go:94-117](). This ensures that CLIs not directly on the daemon's `PATH` can still be detected.

Sources: [packages/views/locales/en/onboarding.json:112-119](), [packages/views/locales/zh-Hans/onboarding.json:112-119](), [packages/views/locales/ko/onboarding.json:112-119](), [packages/views/locales/ja/onboarding.json:112-119](), [server/internal/daemon/agents_probe.go:94-117]()

---

## Component Hierarchy and Responsibilities

| Component / Module | Role Description | Key Files / Lines |
|---|---|---|
| `OnboardingFlow` | Main onboarding flow controller; manages step state and triggers completion. | [packages/views/onboarding/onboarding-flow.tsx:127-160]() |
| `StepWelcome` | Initial welcome UI, offers skip for existing users and explains AI teammate concept. | packages/views/onboarding/steps/step-welcome.tsx |
| `StepQuestionnaire` | Collects user role, use case, and source answers. Maintains compatibility with old data formats. | packages/views/onboarding/onboarding-flow.tsx |
| `StepWorkspace` | Workspace creation and selection UI, manages slug uniqueness and UI feedback. | packages/views/onboarding/onboarding-flow.tsx |
| `StepRuntimeConnect` | Detects and selects local runtimes on desktop, handles retry and scanning state. | [packages/views/onboarding/steps/step-runtime-connect.tsx:40-182]() |
| `StepPlatformFork` | For web: offers CLI install and runtime connection instructions. | packages/views/onboarding/steps/step-platform-fork.tsx |
| `ConnectRemoteDialog` | Displays CLI installation commands and watches for runtime registration WebSocket events; advances onboarding on runtime register. | [packages/views/runtimes/components/connect-remote-dialog.tsx:1-162]() |
| `CompleteOnboarding` Handler | Backend HTTP handler to mark onboarding complete and record completion path analytics. | [server/internal/handler/onboarding.go:69-128]() |

---

## Summary

This onboarding system tightly links frontend user flow, backend state mutation, real-time daemon connectivity, and CLI tooling to provide a smooth start for new users enabling AI runtimes.

- The frontend onboarding flow segments onboarding logically into steps with persistent state.
- Runtime connection adapts to desktop and web environments, integrating CLI install flows and runtime registration.
- Runtime registration is signaled through WebSocket events that trigger UI updates without polling delays.
- On completing onboarding, an idempotent backend handler finalizes setup and logs analytics for conversion funnels.
- The CLI tools and daemon interactions unify local and remote agent runtime configurations.

This comprehensive onboarding and runtime connection workflow enables new users to quickly activate AI agents ("Mika") in a secure and multi-tenant workspace environment, maintaining seamless telemetry and user experience tracking.

---

Sources:  
- [packages/views/onboarding/onboarding-flow.tsx:127-160]()  
- [packages/views/onboarding/steps/step-runtime-connect.tsx:40-182]()  
- [packages/views/runtimes/components/connect-remote-dialog.tsx:1-202]()  
- [server/internal/handler/onboarding.go:69-128]()  
- [server/internal/analytics/events.go:1-91]()  
- [packages/core/onboarding/store.ts:1-30]()  
- [apps/desktop/src/renderer/src/platform/use-local-runtimes-pending.ts:1-10]()
- [apps/docs/content/docs/providers.mdx:22-51]()
- [apps/docs/content/docs/install-agent-runtime.mdx:66-78]()
- [packages/views/locales/en/onboarding.json:112-119]()
- [packages/views/locales/zh-Hans/onboarding.json:112-119]()
- [packages/views/locales/ko/onboarding.json:112-119]()
- [packages/views/locales/ja/onboarding.json:112-119]()
- [server/internal/daemon/agents_probe.go:94-117]()

---

# Page: Analytics, Telemetry and Feature Flags

# Analytics, Telemetry and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/feature-flags/index.ts](packages/core/feature-flags/index.ts)
- [packages/core/feature-flags/keys.ts](packages/core/feature-flags/keys.ts)
- [packages/views/agents/components/create-agent-dialog.test.tsx](packages/views/agents/components/create-agent-dialog.test.tsx)
- [packages/views/agents/components/create-agent-dialog.tsx](packages/views/agents/components/create-agent-dialog.tsx)
- [packages/views/common/avatar-crop-dialog.tsx](packages/views/common/avatar-crop-dialog.tsx)
- [packages/views/common/avatar-crop.test.ts](packages/views/common/avatar-crop.test.ts)
- [packages/views/common/avatar-crop.ts](packages/views/common/avatar-crop.ts)
- [packages/views/labels/index.ts](packages/views/labels/index.ts)
- [packages/views/labels/resource-label-picker.tsx](packages/views/labels/resource-label-picker.tsx)
- [packages/views/modals/create-squad.test.tsx](packages/views/modals/create-squad.test.tsx)
- [packages/views/modals/create-squad.tsx](packages/views/modals/create-squad.tsx)
- [packages/views/settings/components/labels-tab.tsx](packages/views/settings/components/labels-tab.tsx)
- [server/cmd/server/runtime_gc_test.go](server/cmd/server/runtime_gc_test.go)
- [server/internal/featureflags/keys.go](server/internal/featureflags/keys.go)
- [server/internal/handler/daemon_runtime_access_test.go](server/internal/handler/daemon_runtime_access_test.go)
- [server/internal/handler/featureflag_test.go](server/internal/handler/featureflag_test.go)
- [server/internal/handler/label.go](server/internal/handler/label.go)
- [server/internal/handler/label_test.go](server/internal/handler/label_test.go)
- [server/internal/handler/runtime_unbind_preserves_data_test.go](server/internal/handler/runtime_unbind_preserves_data_test.go)
- [server/internal/metrics/business.go](server/internal/metrics/business.go)
- [server/internal/metrics/business_test.go](server/internal/metrics/business_test.go)
- [server/internal/metrics/labels.go](server/internal/metrics/labels.go)
- [server/internal/metrics/labels_test.go](server/internal/metrics/labels_test.go)
- [server/internal/service/runtime_claim_access_test.go](server/internal/service/runtime_claim_access_test.go)
- [server/internal/service/task_claim_decision.go](server/internal/service/task_claim_decision.go)
- [server/internal/service/task_claim_decision_db_test.go](server/internal/service/task_claim_decision_db_test.go)
- [server/internal/service/task_claim_decision_test.go](server/internal/service/task_claim_decision_test.go)
- [server/pkg/agent/zeroclaw_test.go](server/pkg/agent/zeroclaw_test.go)

</details>



This page documents the implementation details around Multica's analytics instrumentation using PostHog and Prometheus, the event taxonomy and business metrics collected, self-host telemetry opt-in and configuration, as well as the feature flag keys defined and their delivery surface to the frontend client.

---

## 1. PostHog Analytics Client, NoopClient, and Dual-Routing Telemetry Model

Multica implements a dual-routing telemetry strategy for analytics events to separate concerns of frontend monitoring and backend metrics collection:

- **Server-Side Prometheus Metrics Only**:  
  Server-side events (e.g. `signup`, `workspace_created`, `onboarding_completed`) are recognized as *metrics-only* events and increment Prometheus counters without forwarding the event data to PostHog. This avoids duplicating event storage and simplifies operational telemetry [server/internal/analytics/events.go:41-91]().
  
- **Frontend PostHog Client**:  
  The frontend retains PostHog integration primarily to capture client-side exceptions (`$exception` events) and client liveliness checks (`client_unresponsive` events). It is initialized conditionally on boot via the `initAnalytics` function in the core package [packages/core/analytics/index.ts:129-147]().

- **Analytics Clients**:  
  The server telemetry package supports two client implementations of the `analytics.Client` interface:  
  - `PostHogClient` (batching and forwarding events to PostHog)  
  - `NoopClient` (silently drops events when analytics are disabled or keys are absent) [server/internal/analytics/events.go:41-91]().

### Telemetry Data Flow and Client Selection

```mermaid
graph TD
    subgraph "ServerSpace[GoBackend]"
        S_Env["analytics.NewFromEnv()"]
        S_Noop["NoopClient"]
        S_PH["PostHogClient"]
        A_Events["server/internal/analytics/events.go"]
        M_Rec["metrics.RecordEvent()"]
        Prom["Prometheus Counters"]
    end

    subgraph "FrontendSpace[packages/core/analytics]"
        FE_Init["initAnalytics()"]
        FE_Err["$exception (PostHog autocapture)"]
        FE_Stability["client_unresponsive"]
    end

    subgraph "External"
        PostHogCloud["PostHog Cloud / Self-hosted"]
    end

    S_Env -- "ANALYTICS_DISABLED or missing key" --> S_Noop
    S_Env -- "valid POSTHOG_API_KEY" --> S_PH
    
    M_Rec -- "consults" --> A_Events
    A_Events -- "IsMetricsOnly() == true" --> Prom
    
    FE_Err -- "capture_exceptions" --> PostHogCloud
    FE_Stability -- "sent via captureEvent()" --> PostHogCloud
```

**Sources**:  
[server/internal/analytics/events.go:41-91](),  
[packages/core/analytics/index.ts:129-147]()

---

## 2. Event Taxonomy and Business Metrics

### Prometheus Business Metrics

Business-critical operational data is tracked by typed Prometheus collectors encapsulated in the `metrics.BusinessMetrics` struct, which is instantiated and registered on server startup [server/internal/metrics/business.go:37-92]().

These metrics cover key areas:

- **Agent Task Lifecycle**: Counters track tasks enqueued, dispatched, started, terminal states reached, failed tasks, and active in-progress tasks [server/internal/metrics/business.go:38-48]().  
- **Timing Metrics**: Histograms measure queue wait times, claimable wait times, run duration, and total task duration for agent tasks [server/internal/metrics/business.go:43-46]().  
- **LLM Usage and Cost**: Token counts (priced and unpriced), cost in USD per token type, model, and provider, plus request totals, are collected to analyze language model usage [server/internal/metrics/business.go:56-59]().  
- **Chat Claim Sessions**: Counters and histograms capture fallback events and query latencies for chat session claims [server/internal/metrics/business.go:63-65]().  
- **Runtime Sweeper and Garbage Collection**: Metrics track various sweeper stages durations, candidate rows, changed rows, and GC skips and failures [server/internal/metrics/business.go:66-71]().  
- **Entitlement and Autopilot Decisions**: Lens over entitlement cache hits, refreshes, decisions, and autopilot quota usage [server/internal/metrics/business.go:73-78]().  
- **Issue Metadata Mutations**: Counters and histograms for issue metadata set operations and durations [server/internal/metrics/business.go:89-90]().  

### High Cardinality Label Restrictions

The label taxonomy is carefully controlled to avoid cardinality explosion in Prometheus metrics. A closed set of allowed labels per metric is defined (`businessMetricLabels`), and a strict list of forbidden labels consists mainly of IDs of tenants, users, tasks, sessions, and IP addresses [server/internal/metrics/labels.go:40-127]():

```go
var forbiddenMetricLabels = map[string]struct{}{
	"workspace_id": {},
	"installation_id": {},
	"user_id":         {},
	"agent_id":        {},
	"task_id":         {},
	"issue_id":        {},
	"runtime_id":      {},
	"session_id":      {},
	"ip":              {},
}
```

### Product Event Taxonomy

Key user/product lifecycle events are enumerated in the internal analytics package: signup, workspace creation, runtime registration, issue execution, autopilot runs, chat messages, and team invite lifecycle events to provide a comprehensive view of platform usage [server/internal/analytics/events.go:7-32]().

**Sources**:  
[server/internal/metrics/business.go:37-92](),  
[server/internal/metrics/labels.go:40-127](),  
[server/internal/analytics/events.go:7-32]()

---

## 3. Self-Host Telemetry and Configuration Surfaces

Multica respects operator choice in self-hosted deployments regarding telemetry and feature flags by dynamically providing configuration values through the backend `/api/config` endpoint. This endpoint reflects runtime environment variables and feature flag states, allowing runtime toggling without frontend rebuilds.

### Server Configuration Endpoint

- The `/api/config` handler constructs an `AppConfig` JSON payload that includes fields such as:  
  - `cdn_domain` and `cdn_signed` indicating the presence of a private CDN setup.  
  - `allow_signup` and `workspace_creation_disabled` toggles [server/internal/handler/config.go:13-61]().  
  - Public daemon URLs (`daemon_server_url`, `daemon_app_url`) exposed for frontend use in self-host scenarios.  
  - `feature_flags` map containing frontend-safe flag decisions.  
  - PostHog keys (`posthog_key`, `posthog_host`) only included when analytics are enabled; otherwise, keys are omitted to disable telemetry forwarding [server/internal/handler/config.go:103-133]().

### Frontend Configuration and Analytics Initialization

- The `AuthInitializer` component fetches the config on application startup, reading feature flags and telemetry settings [packages/core/platform/auth-initializer.tsx:55-114]().  
- If a valid PostHog key is received, `initAnalytics()` is called to bootstrap frontend analytics collection.  
- The global `configStore` is populated with the configuration, driving client-side behavior such as UI gating and telemetry.

This design enables safe self-hosted operation without forced telemetry and facilitates dynamic operator control.

**Sources**:  
[server/internal/handler/config.go:13-133](),  
[packages/core/platform/auth-initializer.tsx:55-114]()

---

## 4. Server Feature Flags and Core Surfaces

Feature flags enable staged rollouts and gating of commercial or experimental features in both backend and frontend.

### Core Server Feature Flag Keys

Defined in `server/internal/featureflags/keys.go`, key flags include:

| Flag                               | String Key                        | Purpose                                                                                       |
|-----------------------------------|---------------------------------|-----------------------------------------------------------------------------------------------|
| BillingWorkspaceSubscriptions      | `billing_workspace_subscriptions` | Controls workspace subscription billing features, seat reconciliation, and billing portal proxy. |
| ComposioMCPApps                   | `composio_mcp_apps`             | Enables Composio app management UI and related permission models.                              |
| PluginsV1                        | `plugins_v1`                   | Controls availability of the user-facing plugin catalog and lifecycle APIs.                    |
| TriageV1                         | `triage_v1`                    | Gates the Triage inbox and issue handling workflow.                                           |
| LocalSearchIndex                 | `local_search_index`            | Enables endpoints used by local search in web/desktop clients (on by default).                 |

Legacy flags like `agentBuilderCompat`, `agentSkillTogglesCompat`, and `resourceLabelsCompat` remain published always `true` to preserve client compatibility for desktop versions [server/internal/featureflags/keys.go:9-89]().

The frontend also defines its own set of feature flag keys in `packages/core/feature-flags/keys.ts` which mirror the server-side flags for client-side evaluation [packages/core/feature-flags/keys.ts:1-4]().

### Feature Flag Delivery Pipeline to Frontend

The evaluation and delivery of frontend-safe feature flags proceed as follows:

```mermaid
graph TD
    subgraph "ServerSpace[server/internal]"
        Env["Environment Variables & Operator Config"]
        FF_Service["featureflag.Service.IsEnabled()"]
        Keys_Go["server/internal/featureflags/keys.go"]
        Eval["EvaluateFrontendPublicFlags()"]
        Handler["Handler.GetConfig()"]
        AppCfg["AppConfig Struct"]
    end

    subgraph "ClientSpace[packages/core]"
        AuthInit["AuthInitializer"]
        ClientAPI["ApiClient.getConfig()"]
        CfgStore["configStore (packages/core/config/index.ts)"]
        Keys_TS["packages/core/feature-flags/keys.ts"]
        UseFeatureEnabled["useFeatureEnabled()"]
    end

    Env -- "reads flags" --> FF_Service
    Keys_Go -- "defines constants" --> Eval
    FF_Service -- "queries flag states" --> Eval
    Eval -- "map[string]bool" --> Handler
    Handler -- "serializes" --> AppCfg
    AppCfg -- "GET /api/config" --> ClientAPI
    ClientAPI -- "feature_flags in config" --> AuthInit
    AuthInit -- "setFeatureFlags()" --> CfgStore
    Keys_TS -- "defines constants" --> UseFeatureEnabled
    CfgStore -- "provides state" --> UseFeatureEnabled
```

The frontend accesses feature flags through the `configStore`, and convenience hooks `useFeatureEnabled()` provide typed read access [packages/core/config/index.ts:103-118](). This integration supports runtime feature toggling without redeploying frontend assets.

**Sources**:  
[server/internal/featureflags/keys.go:9-89](),  
[server/internal/handler/config.go:13-61](),  
[packages/core/platform/auth-initializer.tsx:55-83](),  
[packages/core/config/index.ts:103-118](),
[packages/core/feature-flags/keys.ts:1-4]()

---

# Summary Table of Key Code Entities and Responsibilities

| System/Feature                | Code Entity / File                     | Responsibility or Role                                             |
|------------------------------|--------------------------------------|-------------------------------------------------------------------|
| PostHog Analytics Clients     | `server/internal/analytics/events.go` | Interfaces and clients for analytics event dispatching            |
| Noop Analytics Client         | `server/internal/analytics/events.go` | Silent fallback for disabled analytics                            |
| Business Metrics             | `server/internal/metrics/business.go` | Prometheus counters/histograms for business telemetry             |
| Label Taxonomy               | `server/internal/metrics/labels.go`   | Defines allowed and forbidden metric labels                        |
| Configuration API            | `server/internal/handler/config.go`  | Endpoint implementing `/api/config` for public config and flags   |
| Client Config State          | `packages/core/config/index.ts`       | Zustand store holding runtime public client configuration         |
| Frontend Analytics Init      | `packages/core/platform/auth-initializer.tsx` | Initialization of PostHog and config fetch on frontend boot      |
| Server Feature Flags Keys    | `server/internal/featureflags/keys.go` | Core feature flag keys and predicates                              |
| Frontend Feature Flags Keys  | `packages/core/feature-flags/keys.ts` | Frontend-specific feature flag key constants                       |

---

This detailed reference enables developers and operators to understand how analytics and telemetry are structured within Multica, how product events translate into metrics, how self-host deployments control data flows, and how feature flags gate cutting-edge platform capabilities.

# End of 11.2 Analytics, Telemetry and Feature Flags

---

**Sources**

- [server/internal/analytics/events.go:7-91]()
- [server/internal/metrics/business.go:37-159]()
- [server/internal/metrics/labels.go:40-127]()
- [server/internal/handler/config.go:13-133]()
- [server/internal/featureflags/keys.go:1-89]()
- [packages/core/platform/auth-initializer.tsx:32-126]()
- [packages/core/config/index.ts:65-119]()
- [packages/core/feature-flags/keys.ts:1-4]()

---

# Page: Testing, CI and Development Workflow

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

# Page: Backend Testing (Go)

# Backend Testing (Go)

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
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [packages/core/analytics/benign-exceptions.test.ts](packages/core/analytics/benign-exceptions.test.ts)
- [packages/core/analytics/benign-exceptions.ts](packages/core/analytics/benign-exceptions.ts)
- [packages/core/api/ws-client.test.ts](packages/core/api/ws-client.test.ts)
- [packages/core/api/ws-client.ts](packages/core/api/ws-client.ts)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev.sh](scripts/dev.sh)
- [server/cmd/server/integration_test.go](server/cmd/server/integration_test.go)
- [server/cmd/server/scope_authorizer.go](server/cmd/server/scope_authorizer.go)
- [server/cmd/server/scope_authorizer_test.go](server/cmd/server/scope_authorizer_test.go)
- [server/internal/handler/handler_test.go](server/internal/handler/handler_test.go)
- [server/internal/realtime/hub.go](server/internal/realtime/hub.go)
- [server/internal/realtime/hub_send_teardown_test.go](server/internal/realtime/hub_send_teardown_test.go)
- [server/internal/realtime/hub_test.go](server/internal/realtime/hub_test.go)

</details>



This section covers the backend testing architecture for the Go services in Multica. The testing strategy prioritizes integration and handler testing backed by a live PostgreSQL test database, simulating production interactions to validate API contracts, business logic, event propagation, and concurrency safety using race-enabled suites.

---

## Test Infrastructure

Integration and unit testing for the backend Go services rely heavily on `testing.M` for lifecycle management and `httptest.Server` to host a test HTTP server inside the test process. PostgreSQL persistence is accessed through `pgxpool.Pool`, while the `realtime.Hub` and `events.Bus` systems are fully initialized to mirror runtime behaviors.

### Setup and Fixtures

Two primary `TestMain` implementations govern the test suites:
- **Integration tests** (`server/cmd/server/integration_test.go`) instantiate a database connection pool, start the real-time Hub and event Bus, and set up an `httptest.Server` running the complete Chi router and middleware stack. They seed a test user, workspace, runtime, and agent [server/cmd/server/integration_test.go:44-158]().
- **Handler tests** (`server/internal/handler/handler_test.go`) configure a dedicated workspace and agent runtime fixture to test standalone handler logic without full HTTP middleware routing overhead [server/internal/handler/handler_test.go:44-168]().

Both suites use isolated emails and slugs (`integration-test@multica.ai` / `integration-tests` and `handler-test@multica.ai` / `handler-tests`).

### Database Connection and Authentication

The test database URL is resolved via `DATABASE_URL` (defaulting to the local development instance). Because user auth relies on magic links, integration tests generate JWT tokens using `generateTestJWT` signed directly with the server's secret [server/cmd/server/integration_test.go:201-210]().

Sources: [server/cmd/server/integration_test.go:44-210](), [server/internal/handler/handler_test.go:44-187]()

---

## Helper Functions and Request Construction

Test suites provide helper functions to streamline HTTP request generation:
- `authRequest(t, method, path, body)` creates a JSON HTTP request, attaches `Authorization: Bearer <token>` and `X-Workspace-ID` headers, and executes it against the test server [server/cmd/server/integration_test.go:171-191]().
- `newRequest(method, path, body)` builds an `http.Request` with an optional JSON body for handler-level tests [server/internal/handler/handler_test.go:189-199]().

Sources: [server/cmd/server/integration_test.go:171-191](), [server/internal/handler/handler_test.go:189-199]()

---

## Test Execution Flow

```mermaid
graph TD
    subgraph "Test_Suite"
        TestCase["TestHealth"] --> AuthReq["authRequest"]
    end

    subgraph "Server_Entities"
        AuthReq -- "HTTP" --> Router["NewRouter"]
        Router -- "Middleware" --> Handler["Handler"]
        Handler -- "SQL" --> DB["pkg/db/generated"]
        Handler -- "Publish" --> Bus["events.Bus"]
    end

    subgraph "Persistence"
        DB --> Postgres["PostgreSQL"]
        Bus --> Listeners["NotificationListeners"]
    end
```
Sources: [server/cmd/server/integration_test.go:171-191](), [server/internal/handler/handler_test.go:189-199]()

---

## Test Utility (`testutil`)

Shared utilities in `server/internal/testutil` expose a `Fixture` wrapper around `pgxpool.Pool` to simplify database entity creation and automatic cleanup across tests without manual boilerplate SQL [server/internal/handler/handler_test.go:33-36]().

Sources: [server/internal/handler/handler_test.go:33-36]()

---

## Test Execution Scripts (`check.sh`, `test-go.sh`) and Agent CLI Guard

Test automation scripts enforce quality gates across developer environments and continuous integration pipelines:
- **`scripts/test-go.sh`** executes test suites with race detection enabled (`go test -race`), ensuring data race safety in asynchronous paths (.github/workflows/release.yml:70).
- **Agent CLI Guard** prevents unit tests from accidentally spawning local agent CLI processes (e.g., Claude Code or Codex binaries) that could leak or cause resource contention on host machines.
- **`scripts/check.sh`** coordinates end-to-end repository code checks, formatting validations, and test execution.

Sources: [.github/workflows/release.yml:70](), [scripts/check.sh]()

---

## Summary Table of Key Test Entities

| Entity | Role | File Location |
| :--- | :--- | :--- |
| `TestMain` | Integration suite setup & teardown | `server/cmd/server/integration_test.go` [server/cmd/server/integration_test.go:44-100]() |
| `TestMain` | Handler suite setup & teardown | `server/internal/handler/handler_test.go` [server/internal/handler/handler_test.go:44-102]() |
| `authRequest` | Authenticated HTTP client helper | `server/cmd/server/integration_test.go` [server/cmd/server/integration_test.go:171-191]() |
| `dbfx` | Test fixture data manager | `server/internal/handler/handler_test.go` [server/internal/handler/handler_test.go:33-36]() |
| `realtime.Hub` | WebSocket testing harness | `server/internal/realtime/hub.go` [server/internal/realtime/hub.go:1-25]() |

Sources: [server/cmd/server/integration_test.go:44-191](), [server/internal/handler/handler_test.go:33-102](), [server/internal/realtime/hub.go:1-25]()

---

# Sources
- server/cmd/server/integration_test.go:44-210
- server/internal/handler/handler_test.go:33-199
- server/internal/realtime/hub.go:1-25
- .github/workflows/release.yml:70
- scripts/check.sh

---

# Page: Frontend Testing (Vitest and Playwright E2E)

# Frontend Testing (Vitest and Playwright E2E)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/build/icon.icns](apps/desktop/build/icon.icns)
- [apps/desktop/resources/icon.png](apps/desktop/resources/icon.png)
- [apps/desktop/scripts/brand-dev-electron.mjs](apps/desktop/scripts/brand-dev-electron.mjs)
- [apps/desktop/scripts/dev.mjs](apps/desktop/scripts/dev.mjs)
- [apps/desktop/scripts/worktree-dev-env.mjs](apps/desktop/scripts/worktree-dev-env.mjs)
- [apps/desktop/scripts/worktree-dev-env.test.mjs](apps/desktop/scripts/worktree-dev-env.test.mjs)
- [apps/desktop/test/setup.ts](apps/desktop/test/setup.ts)
- [apps/desktop/tsconfig.web.json](apps/desktop/tsconfig.web.json)
- [e2e/issue-sidebar-containment.spec.ts](e2e/issue-sidebar-containment.spec.ts)
- [e2e/perf/README.md](e2e/perf/README.md)
- [e2e/perf/floating-chat-lifetime.spec.ts](e2e/perf/floating-chat-lifetime.spec.ts)
- [packages/core/runtimes/models.test.ts](packages/core/runtimes/models.test.ts)
- [packages/core/runtimes/models.ts](packages/core/runtimes/models.ts)
- [packages/views/agents/components/inspector/model-picker.test.tsx](packages/views/agents/components/inspector/model-picker.test.tsx)
- [packages/views/agents/components/inspector/model-picker.tsx](packages/views/agents/components/inspector/model-picker.tsx)
- [packages/views/agents/components/model-dropdown.test.tsx](packages/views/agents/components/model-dropdown.test.tsx)
- [packages/views/agents/components/model-dropdown.tsx](packages/views/agents/components/model-dropdown.tsx)
- [packages/views/chat/components/chat-message-list.autoscroll.test.tsx](packages/views/chat/components/chat-message-list.autoscroll.test.tsx)
- [packages/views/chat/components/chat-message-list.test.tsx](packages/views/chat/components/chat-message-list.test.tsx)
- [packages/views/chat/components/chat-message-list.tsx](packages/views/chat/components/chat-message-list.tsx)
- [packages/views/chat/components/chat-window-messages.test.tsx](packages/views/chat/components/chat-window-messages.test.tsx)
- [packages/views/chat/components/chat-window-messages.tsx](packages/views/chat/components/chat-window-messages.tsx)
- [packages/views/chat/components/stick-to-bottom.test.ts](packages/views/chat/components/stick-to-bottom.test.ts)
- [packages/views/chat/components/stick-to-bottom.ts](packages/views/chat/components/stick-to-bottom.ts)
- [packages/views/common/task-transcript/transcript-follow.test.ts](packages/views/common/task-transcript/transcript-follow.test.ts)
- [packages/views/common/task-transcript/transcript-follow.ts](packages/views/common/task-transcript/transcript-follow.ts)
- [packages/views/issues/components/comment-card.tsx](packages/views/issues/components/comment-card.tsx)
- [packages/views/issues/components/execution-log-section.test.tsx](packages/views/issues/components/execution-log-section.test.tsx)
- [packages/views/issues/components/execution-log-section.tsx](packages/views/issues/components/execution-log-section.tsx)
- [packages/views/issues/components/issue-agent-header-chip.test.tsx](packages/views/issues/components/issue-agent-header-chip.test.tsx)
- [packages/views/issues/components/issue-agent-header-chip.tsx](packages/views/issues/components/issue-agent-header-chip.tsx)
- [packages/views/issues/components/issue-detail.test.tsx](packages/views/issues/components/issue-detail.test.tsx)
- [packages/views/issues/components/issue-detail.tsx](packages/views/issues/components/issue-detail.tsx)
- [packages/views/layout/animated-right-sidebar.tsx](packages/views/layout/animated-right-sidebar.tsx)
- [packages/views/layout/page-header.test.tsx](packages/views/layout/page-header.test.tsx)
- [packages/views/layout/page-header.tsx](packages/views/layout/page-header.tsx)
- [packages/views/locales/en/issues.json](packages/views/locales/en/issues.json)
- [packages/views/locales/fr/issues.json](packages/views/locales/fr/issues.json)
- [packages/views/locales/ja/issues.json](packages/views/locales/ja/issues.json)
- [packages/views/locales/ko/issues.json](packages/views/locales/ko/issues.json)
- [packages/views/locales/zh-Hans/issues.json](packages/views/locales/zh-Hans/issues.json)
- [packages/views/locales/zh-Hant/issues.json](packages/views/locales/zh-Hant/issues.json)
- [server/internal/handler/runtime_model_catalog.go](server/internal/handler/runtime_model_catalog.go)
- [server/internal/handler/runtime_model_catalog_fallback_test.go](server/internal/handler/runtime_model_catalog_fallback_test.go)
- [server/internal/handler/runtime_model_catalog_redis_cache.go](server/internal/handler/runtime_model_catalog_redis_cache.go)
- [server/internal/handler/runtime_model_catalog_test.go](server/internal/handler/runtime_model_catalog_test.go)
- [server/pkg/agent/codebuddy_discovery_fallback_test.go](server/pkg/agent/codebuddy_discovery_fallback_test.go)
- [turbo.json](turbo.json)

</details>



Multica implements a multi-layered testing strategy for the frontend, combining **Vitest** for fast, isolated component and store unit tests across packages and apps, **Playwright** for end-to-end (E2E) validation of critical user journeys in `e2e/`, and a specialized UI performance suite in `e2e/perf` to measure responsiveness under live agent workloads.

---

## 1. Vitest Unit Testing and Component Isolation

Vitest is configured with the `jsdom` environment across packages and apps, such as `@multica/views` and `@multica/core`, enabling testing of React components, hooks, and Zustand stores in isolation. Tests are typically co-located with their features using the `.test.tsx` or `.test.ts` suffix and cover various UI behaviors, state interactions, and utility functions.

### Implementation Details

- **Testing Environment**: Vitest uses the `jsdom` DOM emulation to render React components.

- **Component Testing**: Components like issue detail, status picker, and model dropdown are rendered in isolation with mocked dependencies. For example, `IssueDetail` is tested in [packages/views/issues/components/issue-detail.test.tsx]() and `ExecutionLogSection` in [packages/views/issues/components/execution-log-section.test.tsx](). The `ChatList` component, which uses `react-virtuoso` for virtualization, has specific tests for autoscroll behavior [packages/views/chat/components/chat-message-list.autoscroll.test.tsx]() and general message list rendering [packages/views/chat/components/chat-message-list.test.tsx]().

- **Store and Hook Mocking**: Global state stores (e.g., `useAuthStore` [packages/views/issues/components/issue-detail.test.tsx:60-71]()) and hooks (e.g., `useWorkspaceId`, `useWorkspacePaths` [packages/views/issues/components/issue-detail.test.tsx:115-124]()) are mocked via `vi.mock` or `vi.hoisted` to ensure stable and predictable test states without network calls or incidental DOM dependencies. The `useIsMobile` hook is also mocked to control viewport behavior [packages/views/issues/components/issue-detail.test.tsx:43-46]().

- **Localization Support**: Tests wrap components with the `I18nProvider` and inject locale JSON dictionaries (e.g., `en/` JSON files like [packages/views/locales/en/issues.json]()) to verify translations and localization-specific rendering. This is evident in `IssueDetail` tests where `TEST_RESOURCES` is populated with `enAgents`, `enCommon`, and `enIssues` [packages/views/issues/components/issue-detail.test.tsx:16-20]().

- **Mutation Hooks**: React Query mutation wrappers such as `useUpdateIssue` and pin-related hooks `useCreatePin`/`useDeletePin` are mocked to assert mutation behaviors without backend calls.

Example: The hook `useIssueActions` manages update logic, pinning, and navigation for issues and is tested to ensure proper branching between direct mutations and modal-based confirmation dialogs when triggering state transitions that start agent runs. Its tests mock modal store, auth store, and query data to isolate scenarios [packages/views/issues/actions/__tests__/use-issue-actions.test.tsx:1-211]().

### Data Flow in Component Tests

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Frontend Unit Test: Component or Hook"]
    end

    subgraph "Code Entity Space"
        TEST[".test.tsx files in packages/views and packages/core"]
        MOCKS["vi.mock for Zustand stores, hooks, router, i18n"]
        COMPONENT["React Components / Hooks"]
        STORE["Zustand Stores and React Query hooks"]
        I18N["I18nProvider with locale JSONs"]
    end

    ["Frontend Unit Test: Component or Hook"] --> TEST
    TEST -- "Mocks state, hooks, network" --> MOCKS
    TEST -- "Renders, invokes" --> COMPONENT
    COMPONENT -- "Reads/writes state" --> STORE
    COMPONENT -- "Uses translations" --> I18N
```

Sources:
[packages/views/issues/actions/__tests__/use-issue-actions.test.tsx:1-211](),
[packages/views/issues/components/pickers/status-picker.test.tsx:1-150](),
[packages/views/agents/components/model-dropdown.test.tsx:1-172](),
[packages/views/issues/components/issue-detail.test.tsx:60-71](),
[packages/views/issues/components/issue-detail.test.tsx:115-124](),
[packages/views/issues/components/issue-detail.test.tsx:43-46](),
[packages/views/locales/en/issues.json](),
[packages/views/issues/components/issue-detail.test.tsx:16-20](),
[packages/views/issues/components/execution-log-section.test.tsx](),
[packages/views/chat/components/chat-message-list.autoscroll.test.tsx](),
[packages/views/chat/components/chat-message-list.test.tsx]()

---

## 2. Playwright E2E Suite (`e2e/`)

The E2E test suite, based in the `e2e/` directory, uses Playwright to validate critical user journeys spanning multiple frontend layers and backend interactions. It ensures the system functions correctly under real UI usage patterns including authentication, issue lifecycle, and user navigation. An example is `e2e/issue-sidebar-containment.spec.ts` which tests the containment behavior of the issue sidebar.

### Fixtures and Helpers

- **Fixtures (`e2e/fixtures.ts`)**: This module extends Playwright's base test object with custom fixtures to set up pre-authenticated browser sessions, workspace contexts, and API clients tailored for testing scenarios.

- **Helpers (`e2e/helpers.ts`)**: Provides utilities such as programmatic login (`loginAsDefault`), workspace seeding, and direct API request abstractions to control and inspect backend state without excessive UI navigation.

### Execution Flow

1. The test specification (e.g., `e2e/issues.spec.ts`) requests a Playwright test context with pre-built fixtures.

2. The fixtures invoke helper functions to perform backend API calls for user account setup, token generation, and authorization.

3. The backend server (`server/cmd/server`) processes requests and issues JWT tokens and session cookies.

4. The Playwright-driven browser opens UI pages with pre-authenticated states, enabling tests to perform UI actions (click, type, navigate).

5. UI actions trigger authorized REST and WebSocket calls to the server, which update backend state and propagate live changes.

Title: "E2E Test Setup and Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["User Story: Authenticate and Manage Issues"]
    end

    subgraph "Code Entity Space"
        SPEC["e2e/issues.spec.ts"]
        FIXTURE["e2e/fixtures.ts"]
        HELPER["e2e/helpers.ts"]
        SERVER["server/cmd/server"]
        DB["PostgreSQL Test DB"]
        WEB["Next.js Web App"]
    end

    ["User Story: Authenticate and Manage Issues"] --> SPEC
    SPEC -- "1. Requests test context" --> FIXTURE
    FIXTURE -- "2. Calls login helper" --> HELPER
    HELPER -- "3. Fetches verify token" --> DB
    HELPER -- "4. POST /auth/verify-code" --> SERVER
    SERVER -- "5. Issues Auth Cookie/JWT" --> FIXTURE
    SPEC -- "6. Interacts with UI pages" --> WEB
    WEB -- "7. Calls backend REST and WS" --> SERVER
```

Sources:
[e2e/fixtures.ts](), [e2e/helpers.ts](), [e2e/issues.spec.ts](), [e2e/issue-sidebar-containment.spec.ts]()

---

## 3. UI Performance Suite (`e2e/perf`)

Multica's specialized UI performance tests reside in the `e2e/perf/` directory, targeting responsiveness metrics such as typing latency and UI frame rates during realistic, heavy server load conditions (e.g., active agent background tasks). An example is `e2e/perf/floating-chat-lifetime.spec.ts` which measures the performance of the floating chat window.

### Suite Components

- **Test Runner Spec**: `e2e/perf/typing-under-live-runs.spec.ts` executes typing simulations while live background runs are active, measuring UI responsiveness.

- **Heavy Fixture**: `e2e/perf/fixtures/typing-under-live-runs.ts` seeds the workspace with large numbers of agents/tasks to simulate realistic load.

- **Playwright Config**: `playwright.perf.config.ts` customizes timeouts between test runs, sets tracing and screenshot capture for performance diagnostics.

- **Baseline Comparison Script**: `scripts/perf-compare.mjs` consumes the JSON trace reports from runs and compares them against stored baselines to highlight regressions.

- **CI Workflow**: The `.github/workflows/ui-performance.yml` runs the perf suite on schedule or on demand to affirm UI performance consistency.

Title: "Performance Suite Pipeline and Comparison Workflow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Performance Regression Verification"]
    end

    subgraph "Code Entity Space"
        WORKFLOW[".github/workflows/ui-performance.yml"]
        CONFIG["playwright.perf.config.ts"]
        PERF_SPEC["e2e/perf/typing-under-live-runs.spec.ts"]
        COMPARE_SCRIPT["scripts/perf-compare.mjs"]
        BASELINE["Baseline Metrics JSON"]
    end

    ["Performance Regression Verification"] --> WORKFLOW
    WORKFLOW -- "1. Execute Playwright config" --> CONFIG
    CONFIG -- "2. Run perf spec" --> PERF_SPEC
    PERF_SPEC -- "3. Generate performance data" --> COMPARE_SCRIPT
    COMPARE_SCRIPT -- "4. Compare with baselines" --> BASELINE
```

Sources:
[e2e/perf/README.md](), [.github/workflows/ui-performance.yml](), [playwright.perf.config.ts](), [scripts/perf-compare.mjs](), [e2e/perf/floating-chat-lifetime.spec.ts]()

---

# Overview Diagram: Frontend Testing Strategy

```mermaid
graph TD
    NL["Natural Language Space: Testing Goals"]
    CL["Code Entity Space:"]

    subgraph Vitest Unit Tests
      vitest_ts["Vitest configs, .test.ts/.test.tsx"]
      mocks["vi.mock: Zustand Stores, Hooks, I18n"]
      tests["Component and Hook Tests"]
      issue_detail_test["packages/views/issues/components/issue-detail.test.tsx"]
      exec_log_test["packages/views/issues/components/execution-log-section.test.tsx"]
      chat_list_test["packages/views/chat/components/chat-message-list.test.tsx"]
      chat_autoscroll_test["packages/views/chat/components/chat-message-list.autoscroll.test.tsx"]
    end

    subgraph Playwright E2E Suite
      e2e_spec["e2e/*.spec.ts"]
      fixtures["e2e/fixtures.ts"]
      helpers["e2e/helpers.ts"]
      browser["Playwright Browser Context"]
      issue_sidebar_e2e["e2e/issue-sidebar-containment.spec.ts"]
    end

    subgraph UI Performance Suite
      perf_spec["e2e/perf/*.spec.ts"]
      perf_config["playwright.perf.config.ts"]
      perf_compare["scripts/perf-compare.mjs"]
      baseline["Baseline Perf JSON"]
      ci_workflow[".github/workflows/ui-performance.yml"]
      floating_chat_perf["e2e/perf/floating-chat-lifetime.spec.ts"]
    end

    NL --> vitest_ts
    vitest_ts --> mocks
    mocks --> tests
    tests --> issue_detail_test
    tests --> exec_log_test
    tests --> chat_list_test
    tests --> chat_autoscroll_test

    NL --> e2e_spec
    e2e_spec --> fixtures
    fixtures --> helpers
    helpers --> browser
    e2e_spec --> issue_sidebar_e2e

    NL --> perf_spec
    perf_spec --> perf_config
    perf_spec --> perf_compare
    perf_compare --> baseline
    ci_workflow --> perf_spec
    perf_spec --> floating_chat_perf
```

---

This comprehensive testing approach enables early detection of regressions and regressions across all user-facing layers, from isolated UI components to full browser interactions, with a special focus on maintaining UI responsiveness.

# References

- Vitest tests are primarily found co-located in `packages/views/**/__tests__/` or alongside feature files with `.test.tsx` extensions, such as [packages/views/issues/actions/__tests__/use-issue-actions.test.tsx:1-211]() and [packages/views/issues/components/pickers/status-picker.test.tsx:1-150](). Specific examples include [packages/views/issues/components/issue-detail.test.tsx]() and [packages/views/issues/components/execution-log-section.test.tsx]().

- Playwright tests reside in `e2e/` with support code in `e2e/fixtures.ts` and `e2e/helpers.ts`. An example is [e2e/issue-sidebar-containment.spec.ts]().

- UI performance tests and configuration are in `e2e/perf/`, with CI integration in `.github/workflows/ui-performance.yml`. An example is [e2e/perf/floating-chat-lifetime.spec.ts]().

---

Sources:
[turbo.json:23-82](),
[packages/views/issues/actions/__tests__/use-issue-actions.test.tsx:1-211](),
[packages/views/issues/components/pickers/status-picker.test.tsx:1-150](),
[packages/views/agents/components/model-dropdown.test.tsx:1-172](),
[e2e/fixtures.ts](),
[e2e/helpers.ts](),
[e2e/issues.spec.ts](),
[e2e/perf/README.md](),
[.github/workflows/ui-performance.yml](),
[playwright.perf.config.ts](),
[scripts/perf-compare.mjs](),
[packages/views/issues/components/issue-detail.test.tsx](),
[packages/views/issues/components/execution-log-section.test.tsx](),
[packages/views/chat/components/chat-message-list.test.tsx](),
[packages/views/chat/components/chat-message-list.autoscroll.test.tsx](),
[e2e/issue-sidebar-containment.spec.ts](),
[e2e/perf/floating-chat-lifetime.spec.ts]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitattributes](.gitattributes)
- [.github/RELEASING.md](.github/RELEASING.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/desktop-smoke.yml](.github/workflows/desktop-smoke.yml)
- [.github/workflows/openclaw-config-smoke.yml](.github/workflows/openclaw-config-smoke.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [.vercelignore](.vercelignore)
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.web](Dockerfile.web)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/desktop/electron-builder.yml](apps/desktop/electron-builder.yml)
- [apps/desktop/eslint.config.mjs](apps/desktop/eslint.config.mjs)
- [apps/desktop/scripts/bundle-cli.mjs](apps/desktop/scripts/bundle-cli.mjs)
- [apps/desktop/scripts/bundle-cli.node-test.mjs](apps/desktop/scripts/bundle-cli.node-test.mjs)
- [apps/desktop/scripts/mac-update-floor.cjs](apps/desktop/scripts/mac-update-floor.cjs)
- [apps/desktop/scripts/mac-update-floor.test.mjs](apps/desktop/scripts/mac-update-floor.test.mjs)
- [apps/desktop/scripts/package.mjs](apps/desktop/scripts/package.mjs)
- [apps/desktop/scripts/package.test.mjs](apps/desktop/scripts/package.test.mjs)
- [apps/desktop/src/main/app-version.ts](apps/desktop/src/main/app-version.ts)
- [apps/desktop/src/main/context-menu.test.ts](apps/desktop/src/main/context-menu.test.ts)
- [apps/desktop/src/main/context-menu.ts](apps/desktop/src/main/context-menu.ts)
- [apps/desktop/src/main/external-url.test.ts](apps/desktop/src/main/external-url.test.ts)
- [apps/desktop/src/main/external-url.ts](apps/desktop/src/main/external-url.ts)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev-env.sh](scripts/dev-env.sh)
- [scripts/dev-env.test.sh](scripts/dev-env.test.sh)
- [scripts/dev.sh](scripts/dev.sh)
- [server/internal/service/plugin_sql_integration_test.go](server/internal/service/plugin_sql_integration_test.go)
- [server/pkg/db/generated/share_link.sql.go](server/pkg/db/generated/share_link.sql.go)

</details>



## Purpose and Scope  
This page documents the complete CI/CD and release pipeline implemented for the Multica codebase. It covers GitHub Actions workflows (`ci.yml` and `release.yml`), selective path filtering via `ci-scope`, the `frontend-quality` action, GoReleaser cross-platform CLI builds, multi-architecture Dockerfile designs (`Dockerfile` and `Dockerfile.web`), desktop packaging and version derivation (`electron-builder.yml` and `package.mjs`), Vercel configuration (`.vercelignore`), and release asset publishing for CLI and desktop applications.

---

## 1. GitHub Actions CI Workflows and Path Filtering

The centralized CI workflow is defined in `.github/workflows/ci.yml`. It leverages GitHub Actions' concurrency controls and job dependencies combined with path-filtering to optimize which parts of the codebase are tested and built based on changed files in a given push or pull request [.github/workflows/ci.yml:1-15]().

### Workflow Trigger and Concurrency  
The workflow triggers on pushes and pull requests targeting the `main` branch, on scheduled cron runs, and allows manual dispatch (`workflow_dispatch`). Concurrency groups use a composite key of workflow name, event type, and ref, enabling the cancellation of obsolete jobs when newer commits supersede prior ones on the same PR or branch [.github/workflows/ci.yml:1-15]().

### Path-Filtering via `ci-scope` Logic  
Path filtering runs the `dorny/paths-filter` action with filters defined in `.github/ci-paths.json`. This determines which logical scopes have changed (e.g., `backend`, `frontend`, `sqlc`, `runtime`, `installer`, `scripts`, `images`). A custom Node.js script, `scripts/ci-scope.mjs`, reads those filtered paths and decides which jobs should execute [.github/workflows/ci.yml:19-63]().

- **Backend changes** trigger SQLC verification [.github/workflows/ci.yml:64-88]().
- **Frontend changes** target sharded frontend build and test runners [.github/workflows/ci.yml:97-182]().

### Job Matrix, Sharding, and Quality Gates  
Frontend validation is split across parallel jobs to minimize feedback latency:
- `frontend-build`: Executes build, type checking, and linting for web and desktop TypeScript packages using Turbo cache and offline `pnpm install` [.github/workflows/ci.yml:97-150]().
- `frontend-quality`: Invoked as a reusable action step to validate code quality standards across packages [.github/workflows/ci.yml:151-153]().
- `frontend-test`: Runs Vitest unit tests split across shards to accelerate feedback without CPU contention [.github/workflows/ci.yml:154-182]().
- `sqlc-check`: Runs `make sqlc` and enforces that generated SQL files match migration state with strict `git diff` checks [.github/workflows/ci.yml:64-88]().

```mermaid
%% Title: CI Pipeline Scope Decision Architecture
graph TD
    Trigger["GitHub Event (push / PR / schedule / dispatch)"] --> ChangesJob["changes job (.github/workflows/ci.yml:19)"]
    ChangesJob --> PathsFilter["paths-filter action (using ci-paths.json)"]
    PathsFilter --> DecisionScript["scripts/ci-scope.mjs"]
    DecisionScript --> Outputs{"Job Outputs"}

    Outputs -->|sqlc == true| SqlcCheck["sqlc-check job (.github/workflows/ci.yml:64)"]
    Outputs -->|frontend == true| FrontendBuild["frontend-build job (.github/workflows/ci.yml:97)"]
    Outputs -->|frontend == true| FrontendTest["frontend-test job (.github/workflows/ci.yml:154)"]

    SqlcCheck --> MakeSqlc["make sqlc & git diff"]
    FrontendBuild --> TurboBuild["Turbo build/typecheck/lint"]
    FrontendBuild --> QualityAction[".github/actions/frontend-quality"]
    FrontendTest --> VitestShards["Vitest sharded tests"]
```

*Sources: [.github/workflows/ci.yml:1-182](), scripts/ci-scope.mjs (implied)*

---

## 2. Release Automation and GoReleaser

The release workflow (`.github/workflows/release.yml`) triggers on new git tags matching `v*.*.*` (excluding tags containing `-dirty`) [.github/workflows/release.yml:1-10]().

### Verify Job  
- **Checkout:** Fetches full git history (`fetch-depth: 0`) to obtain complete commit and tag graphs [.github/workflows/release.yml:28-32]().
- **Tag Validation:** Enforces strict semver compliance and checks that the tag is clean [.github/workflows/release.yml:33-53]().
- **Testing:** Runs Go tests with the race detector enabled (`scripts/test-go.sh --race`) [.github/workflows/release.yml:69-71]().
- **Security Scan:** Executes `go tool govulncheck ./...` in the `server` directory to scan for known vulnerabilities, supporting emergency bypass via repository variables [.github/workflows/release.yml:72-81]().

### Release Job and GoReleaser  
Only if the `verify` job succeeds and the repository owner is the canonical upstream (`multica-ai`), the `release` job runs `goreleaser/goreleaser-action` [.github/workflows/release.yml:83-118]().

#### GoReleaser Configuration Highlights  
Configured via `.goreleaser.yml`, GoReleaser builds the Go CLI binary `multica` cross-platform for Darwin, Linux, and Windows (amd64 and arm64 architectures) with CGO disabled (`CGO_ENABLED=0`) [.goreleaser.yml:1-31](). It injects version metadata via linker flags [.goreleaser.yml:16-21]():
```go
-X main.version={{.Version}}
-X main.commit={{.ShortCommit}}
-X main.buildCommit={{.FullCommit}}
-X main.date={{.Date}}
```
It produces versioned archives (`.tar.gz` and `.zip`), generates checksum files, and automatically publishes Homebrew formulas to `multica-ai/homebrew-tap` [.goreleaser.yml:32-92]().

```mermaid
%% Title: Release Pipeline and GoReleaser Flow
graph TD
    TagTrigger["Push Tag v*.*.* (.github/workflows/release.yml:5)"] --> VerifyJob["verify job"]
    VerifyJob --> ValidateTag["Validate SemVer & Clean Tag"]
    VerifyJob --> GoTests["Go tests with --race"]
    VerifyJob --> VulnCheck["govulncheck Security Scan"]
    VerifyJob -->|Success and upstream owner| ReleaseJob["release job"]

    ReleaseJob --> GoReleaser["goreleaser/goreleaser-action (.goreleaser.yml)"]
    GoReleaser --> CompileBinaries["Build multica binary (darwin/linux/windows, amd64/arm64)"]
    GoReleaser --> InjectLdflags["Inject version/commit metadata via ldflags"]
    GoReleaser --> CreateArchives["Create Tar.gz and Zip archives"]
    GoReleaser --> PublishHomebrew["Publish to multica-ai/homebrew-tap"]
```

*Sources: [.github/workflows/release.yml:1-118](), [.goreleaser.yml:1-93]*

---

## 3. Multi-Architecture Docker Image Pipeline

The release pipeline builds and pushes production Docker images for the backend and frontend with native multi-architecture support.

### Backend Docker Multi-Arch Build
- **Parallel Builders:** `docker-backend-build` runs concurrently on `linux/amd64` (`ubuntu-latest`) and `linux/arm64` (`ubuntu-24.04-arm`) [.github/workflows/release.yml:123-134]().
- **Buildx & Caching:** Configures `docker/setup-buildx-action` and caches build layers using GitHub Actions cache [.github/workflows/release.yml:152-172]().
- **Digest Export:** Pushes images by digest (`push-by-digest=true`) and uploads digest artifacts [.github/workflows/release.yml:173-190]().
- **Manifest Merge:** `docker-backend-merge` consumes all digest artifacts and creates a single multi-platform manifest list pushed to GitHub Container Registry (`ghcr.io/multica-ai/multica-backend`) [.github/workflows/release.yml:191-200]().

### Dockerfile Implementations
- **Backend Dockerfile (`Dockerfile`):** Multi-stage build using `golang:1.27.3-alpine` to compile binaries (`server`, `multica`, `migrate`, `maintenance`, backfill tools), running on an Alpine 3.21 runtime image with CA certificates and timezone data [Dockerfile:1-46]().
- **Frontend Dockerfile (`Dockerfile.web`):** Multi-stage Node.js 22 Alpine build (`deps`, `builder`, `runner`) with pinned patch versions (`node:22.23.4-alpine`), executing Turbo build for web standalone output and running Next.js on port 3000 [Dockerfile.web:1-89]().

```mermaid
%% Title: Docker Multi-Arch Build and Publish Flow
graph TD
    ReleaseTrigger["Tag Push Release"] --> BuildBackends["docker-backend-build job"]
    BuildBackends -->|"linux/amd64"| BuildBackendAMD64["Buildx Build and Push backend"]
    BuildBackends -->|"linux/arm64"| BuildBackendARM64["Buildx Build and Push backend"]
    BuildBackendAMD64 --> UploadDigestsAMD64["Upload Digest Artifact (amd64)"]
    BuildBackendARM64 --> UploadDigestsARM64["Upload Digest Artifact (arm64)"]

    UploadDigestsAMD64 --> BackendMerge["docker-backend-merge job"]
    BackendMerge --> UploadDigestsARM64

    BackendMerge --> ManifestCreate["docker buildx imagetools create multi-arch manifest list"]
    ManifestCreate --> PushManifest["Push to GHCR (multica-backend)"]

    ManifestCreate -.-> DockerfileBackend["Dockerfile: multi-stage Go build and alpine runtime"]
    DockerfileBackend -.-> BuildBackendAMD64
    DockerfileBackend -.-> BuildBackendARM64
```

*Sources: [.github/workflows/release.yml:123-200](), [Dockerfile:1-46](), [Dockerfile.web:1-90]*

---

## 4. Desktop Packaging and Release Pipeline

Desktop packaging for the Electron app (`apps/desktop`) is handled via `electron-builder` configuration (`apps/desktop/electron-builder.yml`) and a custom build script (`apps/desktop/scripts/package.mjs`) [apps/desktop/electron-builder.yml:1-139](), [apps/desktop/scripts/package.mjs:1-169]().

### Version Derivation and Git Integration
To keep Desktop and CLI versions in lockstep, `package.mjs` derives version strings directly from git tags using `git describe` [.apps/desktop/scripts/package.mjs:2-15]().
- **`DESCRIBE_ARGS`:** Defined as an explicit array `["describe", "--tags", "--match", "v[0-9]*", "--always", "--dirty"]` passed directly to `execFileSync` to avoid shell-quoting issues on Windows platforms [apps/desktop/scripts/package.mjs:144-151]().
- **`normalizeGitVersion(raw)`:** Transforms raw describe output into valid semver, stripping leading `v` tags, handling prerelease and dirty suffixes, and falling back safely to `0.0.0-g<hash>` when no tag is reachable [apps/desktop/scripts/package.mjs:125-138]().

### Electron Builder Configuration
Configured in `apps/desktop/electron-builder.yml`:
- Targets macOS (`dmg`, `zip` with notarization support), Linux (`AppImage`, `deb`, `rpm`), and Windows (`nsis`) [apps/desktop/electron-builder.yml:42-129]().
- Explicitly excludes `dist/**` to prevent multi-arch artifact pollution across build steps [apps/desktop/electron-builder.yml:24]().
- Bundles the shared license and NOTICE files into extra resources [apps/desktop/electron-builder.yml:27-31]().

```mermaid
%% Title: Desktop Packaging and Version Derivation Flow
graph TD
    PackageScript["apps/desktop/scripts/package.mjs"] --> DeriveVer["deriveVersion() function"]
    DeriveVer --> GitDescribe["git describe with DESCRIBE_ARGS array"]
    GitDescribe --> NormalizeVer["normalizeGitVersion() (semver coercion)"]
    NormalizeVer --> ElectronBuilder["electron-builder (apps/desktop/electron-builder.yml)"]

    ElectronBuilder --> MacTarget["macOS (DMG / ZIP / Notarize)"]
    ElectronBuilder --> LinuxTarget["Linux (AppImage / DEB / RPM)"]
    ElectronBuilder --> WinTarget["Windows (NSIS)"]
```

*Sources: [apps/desktop/electron-builder.yml:1-139](), [apps/desktop/scripts/package.mjs:1-169]()*

---

## 5. Installation and Distribution Scripts

### Unix Installer (`scripts/install.sh`)
- Installs the `multica` CLI binary on macOS or Linux, leveraging Homebrew tap when available or downloading binaries from GitHub Releases.
- Supports `--with-server` to automatically clone/pull repos, generate randomized secrets (`JWT_SECRET`, `POSTGRES_PASSWORD`, `MULTICA_VCS_SECRET_KEY`) into `.env`, and start Docker Compose self-host stacks while probing actual published host ports.

### Windows Installer (`scripts/install.ps1`)
- Provides equivalent PowerShell installation steps for Windows, detecting CPU architecture via WMI and managing container startup.

---

## Summary of Pipeline Components

| Component                   | File / Location                         | Role & Description                                               |
|----------------------------|----------------------------------------|-----------------------------------------------------------------|
| CI Workflow                | `.github/workflows/ci.yml`              | Event-triggered jobs with path filtering, sharded frontend builds, and SQL codegen checks. |
| Path Filter Logic          | `scripts/ci-scope.mjs`                   | Node.js logic to decide which CI jobs to run per changed paths. |
| Release Workflow           | `.github/workflows/release.yml`          | Tag-triggered release validation, vulnerability scanning, and publishing pipeline. |
| GoReleaser Config          | `.goreleaser.yml`                        | Defines cross-platform CLI builds, archiving, and Homebrew publishing. |
| Backend Dockerfile         | `Dockerfile`                            | Multi-stage Go compile and minimal Alpine container runtime.    |
| Frontend Dockerfile        | `Dockerfile.web`                        | Multi-stage Node.js Alpine build for Next.js web standalone app. |
| Desktop Packaging Script   | `apps/desktop/scripts/package.mjs`      | Git-derived versioning wrapper around `electron-builder`.       |
| Desktop Builder Config     | `apps/desktop/electron-builder.yml`     | Electron packaging config for macOS, Linux, and Windows.        |

---

# Diagram: CI/CD Domains Mapped to Code Entities

```mermaid
%% Title: CI/CD Domains Mapped to Code Entities
flowchart TD
    CI["CI Pipeline"] --> ci_yml[".github/workflows/ci.yml"]
    Release["Release Pipeline"] --> release_yml[".github/workflows/release.yml"]
    SQLGen["SQL Code Generation Check"] --> sqlc_check["sqlc-check job and server/pkg/db/generated"]
    GoRel["GoReleaser Build"] --> goreleaser_yml[".goreleaser.yml"]
    DockerBuild["Docker Build and Publish"] --> dockerfile_backend["Dockerfile (backend)"]
    DockerBuild --> dockerfile_web["Dockerfile.web (frontend)"]
    DesktopPack["Desktop Packaging"] --> package_mjs["apps/desktop/scripts/package.mjs"]
    DesktopPack --> electron_builder["apps/desktop/electron-builder.yml"]

    ci_yml -. uses . .-> "scripts/ci-scope.mjs"
    release_yml -. triggers . .-> goreleaser_yml
    release_yml -. triggers . .-> dockerfile_backend
    release_yml -. triggers . .-> dockerfile_web
    release_yml -. triggers . .-> package_mjs
```

*Sources: [.github/workflows/ci.yml:1-182](), [.github/workflows/release.yml:1-200](), [.goreleaser.yml:1-92](), [Dockerfile:1-46](), [Dockerfile.web:1-89](), [apps/desktop/scripts/package.mjs:1-169](), [apps/desktop/electron-builder.yml:1-139]()*

---

# Page: Landing Page and Documentation Site

# Landing Page and Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/docs/content/docs/meta.fr.json](apps/docs/content/docs/meta.fr.json)
- [apps/docs/content/docs/meta.ja.json](apps/docs/content/docs/meta.ja.json)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/content/docs/meta.ko.json](apps/docs/content/docs/meta.ko.json)
- [apps/docs/content/docs/meta.zh.json](apps/docs/content/docs/meta.zh.json)
- [apps/web/app/(landing)/about/page.tsx](apps/web/app/(landing)/about/page.tsx)
- [apps/web/app/(landing)/changelog/page.tsx](apps/web/app/(landing)/changelog/page.tsx)
- [apps/web/app/(landing)/homepage/page.tsx](apps/web/app/(landing)/homepage/page.tsx)
- [apps/web/app/(landing)/layout.tsx](apps/web/app/(landing)/layout.tsx)
- [apps/web/app/(landing)/page.tsx](apps/web/app/(landing)/page.tsx)
- [apps/web/features/landing/components/about-page-client.tsx](apps/web/features/landing/components/about-page-client.tsx)
- [apps/web/features/landing/components/faq-section.tsx](apps/web/features/landing/components/faq-section.tsx)
- [apps/web/features/landing/components/features-section.tsx](apps/web/features/landing/components/features-section.tsx)
- [apps/web/features/landing/components/how-it-works-section.tsx](apps/web/features/landing/components/how-it-works-section.tsx)
- [apps/web/features/landing/components/landing-footer.tsx](apps/web/features/landing/components/landing-footer.tsx)
- [apps/web/features/landing/components/landing-header.tsx](apps/web/features/landing/components/landing-header.tsx)
- [apps/web/features/landing/components/landing-hero.tsx](apps/web/features/landing/components/landing-hero.tsx)
- [apps/web/features/landing/components/open-source-section.tsx](apps/web/features/landing/components/open-source-section.tsx)
- [apps/web/features/landing/components/shared.tsx](apps/web/features/landing/components/shared.tsx)
- [apps/web/features/landing/i18n/context.tsx](apps/web/features/landing/i18n/context.tsx)
- [apps/web/features/landing/i18n/en.ts](apps/web/features/landing/i18n/en.ts)
- [apps/web/features/landing/i18n/index.ts](apps/web/features/landing/i18n/index.ts)
- [apps/web/features/landing/i18n/ja.ts](apps/web/features/landing/i18n/ja.ts)
- [apps/web/features/landing/i18n/ko.ts](apps/web/features/landing/i18n/ko.ts)
- [apps/web/features/landing/i18n/types.ts](apps/web/features/landing/i18n/types.ts)
- [apps/web/features/landing/i18n/zh.ts](apps/web/features/landing/i18n/zh.ts)
- [apps/web/package.json](apps/web/package.json)

</details>



Multica maintains a public-facing presence through two primary web properties: a marketing-oriented **Landing Page** and a comprehensive **Documentation Site**. Both are built using Next.js and emphasize a multilingual (English, Chinese, Japanese, and Korean) experience to support a global community of developers and teams [apps/web/features/landing/i18n/types.ts:4-7]().

The Landing Page is integrated directly into the main web application (`apps/web`), while the Documentation Site is a standalone application (`apps/docs`) powered by Fumadocs [apps/web/package.json:21-23]().

---

## Marketing Site (`apps/web/features/landing`)

The landing page serves as the primary acquisition channel, introducing Multica as an AI-native project management platform where agents act as first-class team members. It is architected as a modular component system located in `apps/web/features/landing/components/` [apps/web/features/landing/i18n/en.ts:4-35](), [apps/web/features/landing/components/landing-hero.tsx:12-18]().

### Internationalization (i18n)

Multica uses a strongly typed, dictionary-based i18n setup with translation factories generating `LandingDict` objects for supported locales: English (`en`), Simplified Chinese (`zh`), Korean (`ko`), and Japanese (`ja`) [apps/web/features/landing/i18n/types.ts:4-25](). Each dictionary includes all UI text for the landing page, including headers, hero sections, feature descriptions, FAQs, footer, and CTAs. The `useLocale` React hook handles locale state and exposes the translation object to components [apps/web/features/landing/i18n/context.tsx](), [apps/web/features/landing/i18n/en.ts:4-135]().

### Key Features of the Landing Page

- **Hero Section and CTAs:** Presents the core value proposition and provides key calls to action for starting a free trial, downloading the desktop app, or contacting sales [apps/web/features/landing/components/landing-hero.tsx:12-73]().
- **Teammates Feature:** Highlights AI agents as teammates that can be assigned tasks, comment, and update status autonomously.
- **Autonomous Task Management:** Demonstrates complete task lifecycle management with proactive block reporting and real-time WebSocket updates.
- **Skills System:** Explains reusable skills that agents can share to grow team capacity over time.
- **Runtime Dashboard:** Introduces unified management of local daemons and cloud runtimes, detecting 28 supported AI coding tools automatically [apps/web/features/landing/i18n/en.ts:103-125]().
- **Header and Footer:** Global site navigation with links to GitHub, dashboard, docs, changelog, and language switching. The header adapts CTAs based on authentication state and allows/disallows signup guided by an `allowSignup` flag passed into the translation dictionaries [apps/web/features/landing/components/landing-header.tsx:14-160](), [apps/web/features/landing/components/landing-footer.tsx:18-147]().
- **Support for 4 Languages:** English, Chinese, Korean, and Japanese translations are seamlessly integrated.

For a deep dive into the components, i18n contracts, and configuration, see the child page **[Landing Page Components and i18n](#13.1)**.

Sources: [apps/web/features/landing/i18n/en.ts:4-135](), [apps/web/features/landing/components/landing-hero.tsx:12-116](), [apps/web/features/landing/components/landing-header.tsx:14-160](), [apps/web/features/landing/i18n/types.ts:4-25]()

---

## Documentation Site (`apps/docs`)

The documentation site delivers comprehensive technical content for developers and users, organized across multiple categories like getting started, guides, providers, CLI reference, integrations, and developer topics. It supports multilingual MDX content built with Fumadocs, which compiles markdown into optimized React pages during the build [apps/web/package.json:13-14]().

### Content Organization and Build

- MDX documents are grouped by language suffixes `.zh.json`, `.ko.json`, `.ja.json`, and standard meta layouts [apps/docs/content/docs/meta.json:1-66](), [apps/docs/content/docs/meta.zh.json:1-66]().
- Categories enable logical navigation menus and filtering in the docs UI.
- The build step automatically converts MDX to static pages with Fumadocs tooling [apps/web/package.json:13-14]().

### Key Documentation Areas

- Cloud and self-hosted quickstarts.
- Agent and runtime configuration.
- CLI usage and commands.
- Detailed provider and integration setup (e.g., Slack, GitHub).
- Onboarding and developer guides.

For complete details on content structure, internationalization, and build/deployment, see **[Documentation Site (apps/docs)](#13.2)**.

Sources: [apps/web/package.json:13-23](), [apps/docs/content/docs/meta.json:1-66](), [apps/docs/content/docs/meta.zh.json:1-66]()

---

## Architecture Overview: Bridging Natural Language to Code Entities

This diagram shows how user intents expressed in natural language are mapped into the Next.js applications serving the landing page and docs site, integrating with shared UI and core logic packages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "UserIntentLanding"["\"I want to explore Multica and sign up\""]
        "UserIntentDocs"["\"How do I configure my local daemon?\""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        "LandingApp"["apps/web/app/(landing)/page.tsx"]
        "DocsApp"["apps/docs/app/[lang]/[...slug]/page.tsx"]
        
        subgraph "SharedPackages"
            "UI"["@multica/ui"]
            "CoreAuth"["@multica/core/auth"]
        end
    end

    "UserIntentLanding" --> "LandingApp"
    "UserIntentDocs" --> "DocsApp"

    "LandingApp" --> "UI"
    "LandingApp" --> "CoreAuth"
    "DocsApp" --> "UI"
```
Sources: [apps/web/package.json:16-30](), [apps/web/features/landing/components/landing-hero.tsx:6-8]()

---

## i18n Data Flow for Landing Page Content

A detailed tracking of localized strings from dictionary creation through the React i18n hook and into major landing page components.

```mermaid
graph LR
    subgraph "DictionaryLayer"
        "EN"["createEnDict apps/web/features/landing/i18n/en.ts"]
        "ZH"["createZhDict apps/web/features/landing/i18n/zh.ts"]
        "KO"["createKoDict apps/web/features/landing/i18n/ko.ts"]
        "JA"["createJaDict apps/web/features/landing/i18n/ja.ts"]
    end

    subgraph "HookLayer"
        "LocaleHook"["useLocale apps/web/features/landing/i18n/context.tsx"]
    end

    subgraph "ComponentLayer"
        "Hero"["LandingHero apps/web/features/landing/components/landing-hero.tsx"]
        "Header"["LandingHeader apps/web/features/landing/components/landing-header.tsx"]
        "Footer"["LandingFooter apps/web/features/landing/components/landing-footer.tsx"]
    end

    "EN" --> "LocaleHook"
    "ZH" --> "LocaleHook"
    "KO" --> "LocaleHook"
    "JA" --> "LocaleHook"
    
    "LocaleHook" -- "t.hero" --> "Hero"
    "LocaleHook" -- "t.header" --> "Header"
    "LocaleHook" -- "t.footer" --> "Footer"
```
Sources: [apps/web/features/landing/i18n/en.ts:4-4](), [apps/web/features/landing/i18n/zh.ts:4-4](), [apps/web/features/landing/i18n/ko.ts:5-5](), [apps/web/features/landing/i18n/ja.ts:5-5](), [apps/web/features/landing/components/landing-hero.tsx:12-13]()

---

## Page and Content Reference Table

| Component / File | Responsibility | Source |
| :--- | :--- | :--- |
| `LandingHero` | Main entry point, headline, and primary CTAs. | [apps/web/features/landing/components/landing-hero.tsx:12-73]() |
| `LandingHeader` | Navigation, GitHub links, and Auth-aware CTAs. | [apps/web/features/landing/components/landing-header.tsx:14-160]() |
| `LandingFooter` | Social links, copyright, and language switcher. | [apps/web/features/landing/components/landing-footer.tsx:18-147]() |
| `LandingDict` | TypeScript contract for all marketing site translations. | [apps/web/features/landing/i18n/types.ts:45-238]() |
| `createEnDict` | Factory for the English translation dictionary. | [apps/web/features/landing/i18n/en.ts:4-5]() |
| `useLocale` | React hook to access translations and current locale. | [apps/web/features/landing/i18n/context.tsx]() |

---

For detailed component implementation, internationalization setup, and configuration flags controlling signup flows, see the child page **[Landing Page Components and i18n](#13.1)**.

For complete documentation site structure, multilingual content management, and build deploy processes, see the child page **[Documentation Site (apps/docs)](#13.2)**.

Sources:  
[apps/web/features/landing/i18n/en.ts:4-135](),  
[apps/web/features/landing/components/landing-hero.tsx:12-116](),  
[apps/web/features/landing/components/landing-header.tsx:14-160](),  
[apps/web/features/landing/components/landing-footer.tsx:18-147](),  
[apps/web/features/landing/i18n/types.ts:4-25](),  
[apps/web/features/landing/i18n/context.tsx](),  
[apps/web/package.json:13-23]()

---

# Page: Landing Page Components and i18n

# Landing Page Components and i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SELF_HOSTING_AI.md](SELF_HOSTING_AI.md)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/app/(landing)/about/page.tsx](apps/web/app/(landing)/about/page.tsx)
- [apps/web/app/(landing)/changelog/page.tsx](apps/web/app/(landing)/changelog/page.tsx)
- [apps/web/app/(landing)/homepage/page.tsx](apps/web/app/(landing)/homepage/page.tsx)
- [apps/web/app/(landing)/layout.tsx](apps/web/app/(landing)/layout.tsx)
- [apps/web/app/(landing)/page.tsx](apps/web/app/(landing)/page.tsx)
- [apps/web/app/manifest.test.ts](apps/web/app/manifest.test.ts)
- [apps/web/app/manifest.ts](apps/web/app/manifest.ts)
- [apps/web/config/runtime-urls.test.ts](apps/web/config/runtime-urls.test.ts)
- [apps/web/config/runtime-urls.ts](apps/web/config/runtime-urls.ts)
- [apps/web/features/auth/auth-cookie.ts](apps/web/features/auth/auth-cookie.ts)
- [apps/web/features/landing/components/about-page-client.tsx](apps/web/features/landing/components/about-page-client.tsx)
- [apps/web/features/landing/components/faq-section.tsx](apps/web/features/landing/components/faq-section.tsx)
- [apps/web/features/landing/components/features-section.tsx](apps/web/features/landing/components/features-section.tsx)
- [apps/web/features/landing/components/how-it-works-section.tsx](apps/web/features/landing/components/how-it-works-section.tsx)
- [apps/web/features/landing/components/landing-footer.tsx](apps/web/features/landing/components/landing-footer.tsx)
- [apps/web/features/landing/components/landing-header.tsx](apps/web/features/landing/components/landing-header.tsx)
- [apps/web/features/landing/components/landing-hero.tsx](apps/web/features/landing/components/landing-hero.tsx)
- [apps/web/features/landing/components/open-source-section.tsx](apps/web/features/landing/components/open-source-section.tsx)
- [apps/web/features/landing/components/shared.tsx](apps/web/features/landing/components/shared.tsx)
- [apps/web/features/landing/i18n/context.tsx](apps/web/features/landing/i18n/context.tsx)
- [apps/web/features/landing/i18n/en.ts](apps/web/features/landing/i18n/en.ts)
- [apps/web/features/landing/i18n/index.ts](apps/web/features/landing/i18n/index.ts)
- [apps/web/features/landing/i18n/ja.ts](apps/web/features/landing/i18n/ja.ts)
- [apps/web/features/landing/i18n/ko.ts](apps/web/features/landing/i18n/ko.ts)
- [apps/web/features/landing/i18n/types.ts](apps/web/features/landing/i18n/types.ts)
- [apps/web/features/landing/i18n/zh.ts](apps/web/features/landing/i18n/zh.ts)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/proxy.test.ts](apps/web/proxy.test.ts)
- [apps/web/proxy.ts](apps/web/proxy.ts)
- [apps/web/public/icons/apple-touch-icon.png](apps/web/public/icons/apple-touch-icon.png)
- [apps/web/public/icons/icon-192.png](apps/web/public/icons/icon-192.png)
- [apps/web/public/icons/icon-512.png](apps/web/public/icons/icon-512.png)
- [apps/web/public/icons/icon-maskable-512.png](apps/web/public/icons/icon-maskable-512.png)
- [apps/web/public/icons/icon.svg](apps/web/public/icons/icon.svg)
- [packages/views/layout/dashboard-guard.tsx](packages/views/layout/dashboard-guard.tsx)
- [packages/views/layout/dashboard-layout.tsx](packages/views/layout/dashboard-layout.tsx)
- [packages/views/layout/index.ts](packages/views/layout/index.ts)
- [packages/views/layout/navigation-progress.test.tsx](packages/views/layout/navigation-progress.test.tsx)
- [packages/views/layout/use-dashboard-guard.ts](packages/views/layout/use-dashboard-guard.ts)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.ps1.test.ps1](scripts/install.ps1.test.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.sh](scripts/install.test.sh)

</details>



The purpose of this page is to document the public marketing site, public components, internationalization (i18n) contract, layout wrappers, and Next.js proxy/configuration layers for the Multica web application (`apps/web`). It covers how static dictionaries, layout wrappers, localized routing, and runtime URL rewrites are coordinated in the Next.js app router.

Sources: [apps/web/package.json:1-46](), [apps/web/next.config.ts:1-106]()

---

## 1. Architecture and Data Flow

The landing page follows a "Dictionary" pattern for internationalization. Instead of utilizing heavy runtime i18n libraries, Multica uses static TypeScript dictionary objects generated by factory functions. These functions inject dynamic configuration flags—most notably the `allowSignup` boolean—into the translation strings.

Title: "Landing Page Architecture and Code Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Marketing and Localization]"
        [PublicMarketingSite] --> [HeaderAndHero]
        [MultilingualSupport] --> [EnglishChineseKoreanJapanese]
    end

    subgraph "CodeEntitySpace [apps/web/features/landing/]"
        [LayoutNode] --> [LocaleProvider]
        [LocaleProvider] --> [LandingPage]
        [LandingPage] --> [LandingHeader]
        [LandingPage] --> [LandingHero]
        [LandingDictType] -.-> [createEnDict]
        [LandingDictType] -.-> [createZhDict]
        [LandingDictType] -.-> [createKoDict]
        [LandingDictType] -.-> [createJaDict]
    end

    [PublicMarketingSite] ===> [LayoutNode]
    [EnglishChineseKoreanJapanese] ===> [LandingDictType]
```
Sources: [apps/web/features/landing/i18n/types.ts:1-258](), [apps/web/features/landing/components/landing-hero.tsx:12-73]()

---

## 2. Internationalization (i18n) System

The i18n system is anchored by the `LandingDict` type contract (`[apps/web/features/landing/i18n/types.ts:56-258]()`), which specifies every localized label, section header, FAQ item, changelog entry, and contact sales form field.

### Dictionary Factories and Contracts
Dictionaries are initialized via factory functions that accept the `allowSignup: boolean` flag, allowing copy to dynamically adjust depending on whether user signups are permitted on that deployment instance:
*   **`createEnDict(allowSignup: boolean, docsHref: string)`**: Located at `[apps/web/features/landing/i18n/en.ts:4-7]()`, returns the base English dictionary.
*   **`createZhDict(allowSignup: boolean, docsHref: string)`**: Located at `[apps/web/features/landing/i18n/zh.ts:4-7]()`, returns Simplified Chinese translations.
*   **`createKoDict(allowSignup: boolean, docsHref: string)`**: Located at `[apps/web/features/landing/i18n/ko.ts:5-8]()`, returns Korean translations extending the English base.
*   **`createJaDict(allowSignup: boolean, docsHref: string)`**: Located at `[apps/web/features/landing/i18n/ja.ts:5-8]()`, returns Japanese translations extending the English base.

Title: "i18n Dictionary Factory Mapping"
```mermaid
graph LR
    subgraph "CodeEntitySpace [Factory Functions]"
        [createEnDict] -->|English| [LandingDict]
        [createZhDict] -->|Chinese| [LandingDict]
        [createKoDict] -->|Korean| [LandingDict]
        [createJaDict] -->|Japanese| [LandingDict]
    end

    subgraph "Runtime Usage"
        [useLocale] -->|Provides Active Dictionary| [LandingHeader]
        [useLocale] -->|Provides Active Dictionary| [LandingHero]
    end

    [LandingDict] --> [useLocale]
```
Sources: [apps/web/features/landing/i18n/en.ts:4-7](), [apps/web/features/landing/i18n/zh.ts:4-7](), [apps/web/features/landing/i18n/ko.ts:5-8](), [apps/web/features/landing/i18n/ja.ts:5-8]()

---

## 3. Core Components and Layouts

### LandingHero
`LandingHero` (`[apps/web/features/landing/components/landing-hero.tsx:12-73]()`) renders the main marketing entry point with responsive typography (`Instrument Serif`), call-to-action buttons, and supported agent provider badges.
*   **CTA Routing**: Uses `useAuthStore` to check if a user session exists, routing to the dashboard if authenticated or the standard trial/signup path otherwise (`[apps/web/features/landing/components/landing-hero.tsx:14-15]()`, `[apps/web/features/landing/components/landing-hero.tsx:38-40]()`).
*   **WorksWithRow**: Renders supported tool icons (`HERO_PROVIDERS`) linking to documentation (`[apps/web/features/landing/components/landing-hero.tsx:61-115]()`).

### LandingHeader
`LandingHeader` (`[apps/web/features/landing/components/landing-header.tsx:14-160]()`) supports both `dark` (transparent absolute position) and `light` (bordered white) variants. It integrates GitHub star counts (`[apps/web/features/landing/components/landing-header.tsx:21-22]()`) and mobile navigation toggles (`[apps/web/features/landing/components/landing-header.tsx:83-94]()`).

### HowItWorksSection
The `HowItWorksSection` component displays a step-by-step guide for users to get started with Multica. The content for these steps is dynamically loaded from the i18n dictionaries, adjusting based on the `allowSignup` flag. For example, the first step's title and description change depending on whether signups are enabled (`[apps/web/features/landing/i18n/en.ts:133-137](), [apps/web/features/landing/i18n/zh.ts:134-138](), [apps/web/features/landing/i18n/ko.ts:134-140](), [apps/web/features/landing/i18n/ja.ts:134-140]()`).

### FeaturesSection
The `FeaturesSection` component highlights key aspects of the Multica platform, such as "Teammates," "Autonomous," "Skills," and "Runtimes." Each feature includes a label, title, description, and a list of cards with more details. The content is sourced from the `features` property of the `LandingDict` (`[apps/web/features/landing/i18n/en.ts:33-125](), [apps/web/features/landing/i18n/zh.ts:33-120](), [apps/web/features/landing/i18n/ko.ts:35-126](), [apps/web/features/landing/i18n/ja.ts:35-126]()`).

### FAQSection
The `FAQSection` component presents a list of frequently asked questions and their answers. The content is retrieved from the `faq` property of the `LandingDict`.

### OpenSourceSection
The `OpenSourceSection` component emphasizes Multica's open-source nature, detailing benefits like self-hosting, vendor independence, transparency, and community collaboration. This section's content is also localized via the `LandingDict`.

### Changelog
The changelog page displays release notes, with content sourced from the `changelog` property of the `LandingDict` (`[apps/web/features/landing/i18n/types.ts:158-176]()`). This includes version numbers, dates, titles, and categorized changes (features, improvements, fixes).

### LandingFooter
The `LandingFooter` component provides standard footer content, including a tagline, CTA, and grouped links (product, resources, company). Its content is also localized through the `LandingDict` (`[apps/web/features/landing/i18n/types.ts:107-116]()`).

Sources: [apps/web/features/landing/components/landing-hero.tsx:1-151](), [apps/web/features/landing/components/landing-header.tsx:1-192](), [apps/web/features/landing/i18n/en.ts:1-149](), [apps/web/features/landing/i18n/zh.ts:1-121](), [apps/web/features/landing/i18n/ko.ts:1-194](), [apps/web/features/landing/i18n/ja.ts:1-188]()

---

## 4. Next.js Configuration, Proxy, and Manifest

The Next.js setup uses a custom proxy implementation and webpack rewrites to route API requests, uploads, websockets, and documentation seamlessly.

### Next.js Config Rewrites
`next.config.ts` (`[apps/web/next.config.ts:41-98]()`) sets up dynamic rewrites for documentation (`/docs/*`) and API routes (`/v1/*`, `/api/*`, `/ws`, `/health`, `/auth/*`, `/uploads/*`) by reading backend endpoints from environment variables. This ensures that requests to these paths are proxied to the appropriate backend service, whether in development or production. The `isDev` flag (`[apps/web/next.config.ts:19]()`) determines whether to use development-specific or production-specific URLs for the remote API and documentation.

### Proxy Routing
The proxy infrastructure intercepts incoming requests to handle legacy path rewrites, root-path redirects for authenticated users on non-marketing hosts, and locale header injection (`x-multica-locale`). This ensures consistent routing and localization behavior across the application.

### Web App Manifest
The web app manifest defines metadata for the Progressive Web App (PWA) experience, including the application name, short name, start URL, display mode, theme color, background color, and icons. This allows users to install the web application to their home screen and provides a more native-like experience. Icons are provided in various sizes and formats, including `icon-512.png`, `icon-192.png`, `apple-touch-icon.png`, and `icon.svg`.

Sources: [apps/web/next.config.ts:1-106](), [apps/web/package.json:1-46]()

---

# Page: Documentation Site (apps/docs)

# Documentation Site (apps/docs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/assigning-issues.ja.mdx](apps/docs/content/docs/assigning-issues.ja.mdx)
- [apps/docs/content/docs/assigning-issues.ko.mdx](apps/docs/content/docs/assigning-issues.ko.mdx)
- [apps/docs/content/docs/assigning-issues.mdx](apps/docs/content/docs/assigning-issues.mdx)
- [apps/docs/content/docs/assigning-issues.zh.mdx](apps/docs/content/docs/assigning-issues.zh.mdx)
- [apps/docs/content/docs/inbox.ja.mdx](apps/docs/content/docs/inbox.ja.mdx)
- [apps/docs/content/docs/inbox.ko.mdx](apps/docs/content/docs/inbox.ko.mdx)
- [apps/docs/content/docs/inbox.mdx](apps/docs/content/docs/inbox.mdx)
- [apps/docs/content/docs/inbox.zh.mdx](apps/docs/content/docs/inbox.zh.mdx)
- [apps/docs/content/docs/install-agent-runtime.fr.mdx](apps/docs/content/docs/install-agent-runtime.fr.mdx)
- [apps/docs/content/docs/install-agent-runtime.ja.mdx](apps/docs/content/docs/install-agent-runtime.ja.mdx)
- [apps/docs/content/docs/install-agent-runtime.ko.mdx](apps/docs/content/docs/install-agent-runtime.ko.mdx)
- [apps/docs/content/docs/install-agent-runtime.mdx](apps/docs/content/docs/install-agent-runtime.mdx)
- [apps/docs/content/docs/install-agent-runtime.zh.mdx](apps/docs/content/docs/install-agent-runtime.zh.mdx)
- [apps/docs/content/docs/issues.ja.mdx](apps/docs/content/docs/issues.ja.mdx)
- [apps/docs/content/docs/issues.ko.mdx](apps/docs/content/docs/issues.ko.mdx)
- [apps/docs/content/docs/issues.mdx](apps/docs/content/docs/issues.mdx)
- [apps/docs/content/docs/issues.zh.mdx](apps/docs/content/docs/issues.zh.mdx)
- [apps/docs/content/docs/meta.fr.json](apps/docs/content/docs/meta.fr.json)
- [apps/docs/content/docs/meta.ja.json](apps/docs/content/docs/meta.ja.json)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/content/docs/meta.ko.json](apps/docs/content/docs/meta.ko.json)
- [apps/docs/content/docs/meta.zh.json](apps/docs/content/docs/meta.zh.json)
- [apps/docs/content/docs/providers.ja.mdx](apps/docs/content/docs/providers.ja.mdx)
- [apps/docs/content/docs/providers.ko.mdx](apps/docs/content/docs/providers.ko.mdx)
- [apps/docs/content/docs/providers.mdx](apps/docs/content/docs/providers.mdx)
- [apps/docs/content/docs/providers.zh.mdx](apps/docs/content/docs/providers.zh.mdx)
- [apps/docs/content/docs/squads.ja.mdx](apps/docs/content/docs/squads.ja.mdx)
- [apps/docs/content/docs/squads.ko.mdx](apps/docs/content/docs/squads.ko.mdx)
- [apps/docs/content/docs/squads.mdx](apps/docs/content/docs/squads.mdx)
- [apps/docs/content/docs/squads.zh.mdx](apps/docs/content/docs/squads.zh.mdx)
- [server/internal/daemon/agents_probe.go](server/internal/daemon/agents_probe.go)
- [server/internal/daemon/agents_probe_dsh_test.go](server/internal/daemon/agents_probe_dsh_test.go)
- [server/internal/daemon/dsh_profile.go](server/internal/daemon/dsh_profile.go)
- [server/internal/daemon/dsh_profile_test.go](server/internal/daemon/dsh_profile_test.go)
- [server/internal/service/agent_ready.go](server/internal/service/agent_ready.go)
- [server/internal/service/reason_code_test.go](server/internal/service/reason_code_test.go)

</details>



The Multica documentation site, located in `apps/docs`, is a high-performance technical resource built with **Fumadocs** and Next.js. It provides end-to-end guidance for users and developers, covering everything from initial cloud onboarding to complex self-hosted deployments and deep technical references for the agent system and CLI.

### Purpose and Scope

This page documents the technical architecture, content organization, internationalization (i18n) model, and build/deploy pipelines for `apps/docs`. It bridges the user-facing documentation space with the underlying codebase components, ensuring consistency between guides and backend implementations.

### Content Structure and Organization

The documentation is authored in MDX and resides in `apps/docs/content/docs/`. It uses a file-based routing system where the directory hierarchy and metadata configuration files (`meta.json` and language variants) determine the URL structure and navigation tree.

#### Content Categories
The site is organized into logical domains to support different user journeys:
*   **Getting Started**: End-to-end walkthroughs for Multica Cloud and self-hosting, including prerequisites like Docker Compose v2 [apps/docs/content/docs/self-host-quickstart.mdx:34-36]().
*   **Guides & Workflows**: Instructions for managing issues, workflows, projects, and everyday collaboration.
*   **Providers & Runtimes**: Documentation on AI coding tools, model sources, and runtime configuration [apps/docs/content/docs/providers.mdx:95-97]() [apps/docs/content/docs/install-agent-runtime.mdx:104-106]().
*   **CLI Reference**: Comprehensive guide to the `multica` binary, covering installation, auth, issue management, and daemon control [apps/docs/content/docs/cli.mdx:8-177]().
*   **Integrations**: Setup guides for chat channels (Lark, Slack, WeCom, DingTalk, Telegram) and GitHub/VCS.
*   **Developers & Self-Hosting**: Detailed environment variable configurations, database setup, and self-hosted deployment [apps/docs/content/docs/self-host-quickstart.mdx:111-132]().

#### Bilingual Support (i18n)
Multica provides native support for English (`en`), Chinese (`zh`), Korean (`ko`), and Japanese (`ja`). 
*   **File Naming**: Translations are co-located with English source files using a suffix pattern: `providers.mdx` (EN), `providers.zh.mdx` (ZH), `providers.ko.mdx` (KO), and `providers.ja.mdx` (JA) [apps/docs/content/docs/providers.mdx:1-3](), [apps/docs/content/docs/providers.zh.mdx:1-3](), [apps/docs/content/docs/providers.ko.mdx:1-3](), [apps/docs/content/docs/providers.ja.mdx:1-3]().
*   **Navigation Metadata**: Language-specific navigation structures are maintained in `meta.json`, `meta.zh.json`, and corresponding localized schema files.

Sources: `apps/docs/content/docs/providers.mdx`, `apps/docs/content/docs/cli.mdx`, `apps/docs/content/docs/self-host-quickstart.mdx`, `apps/docs/content/docs/install-agent-runtime.mdx`, `apps/docs/content/docs/providers.zh.mdx`, `apps/docs/content/docs/providers.ko.mdx`, `apps/docs/content/docs/providers.ja.mdx`.

### Technical Implementation

The site leverages `fumadocs-ui` for the layout and `fumadocs-mdx` for processing content. It documents the distributed nature of Multica, specifically how the **Multica Service** (Web/API/DB) coordinates with the **Execution Computer** (Daemon/AI Tools) [apps/docs/content/docs/self-host-quickstart.mdx:8-13]().

#### Skill Injection Mechanism
A key technical detail documented is how Multica injects skills into different AI tools. Before a run, the daemon writes bound skills to specific paths so the tool discovers them natively [apps/docs/content/docs/providers.mdx:80-82]().

**Title: "Skill Injection Mapping by Provider"**
| Provider | Skill Path | Logic Variant |
| :--- | :--- | :--- |
| **Claude Code** | `.claude/skills/` | Standard injection [apps/docs/content/docs/providers.mdx:24-24](). |
| **Codex** | `$CODEX_HOME/skills/` | Per-task isolation via environment variable [apps/docs/content/docs/providers.mdx:88-88](). |
| **Hermes** | `HERMES_HOME/skills/` | Isolated only if skills are bound [apps/docs/content/docs/providers.mdx:89-89](). |
| **OpenClaw** | `skills/` | Relative to current task working directory [apps/docs/content/docs/providers.mdx:90-90](). |
| **QwenPaw** | `skills/` | Per-task workspace skills [apps/docs/content/docs/providers.mdx:43-43](). |

Sources: `apps/docs/content/docs/providers.mdx`.

### Deployment and Self-Hosting Architecture

The documentation provides a reference for the self-hosted stack, which consists of primary containers managed via `docker-compose.selfhost.yml` [apps/docs/content/docs/self-host-quickstart.mdx:74-75]().

**Title: "Self-Hosted Service Architecture"**
```mermaid
graph TD
    subgraph "DockerHost [Multica Service]"
        WEB["Frontend Container ghcr.io/multica-ai/multica-web"]
        API["Backend Container ghcr.io/multica-ai/multica-backend"]
        DB["PostgreSQL Container pgvector/pgvector:pg17"]
    end

    subgraph "LocalMachine [Execution Computer]"
        DAEMON["multica daemon CLI"]
        TOOL["AI Coding Tool claude, codex, cursor-agent, etc."]
    end

    DAEMON -- "Polls /api/daemon/tasks" --> API
    API -- "sqlc / pgx" --> DB
    WEB -- "Reverse Proxy / Forward" --> API
    DAEMON -- "Executes" --> TOOL
    TOOL -- "Writes results" --> DAEMON
```
Sources: `apps/docs/content/docs/self-host-quickstart.mdx`, `apps/docs/content/docs/install-agent-runtime.mdx`.

### System Entity Mapping

The documentation bridges high-level setup steps with specific backend services and environment configurations.

**Title: "Documentation Setup to Code Entity Mapping"**
```mermaid
graph TD
    subgraph "DocsSetup [apps/docs]"
        D_AUTH["Auth Setup Guide"]
        D_EMAIL["Email Configuration"]
        D_READY["Health Check Reference"]
        D_CLI["CLI Command Reference"]
        D_INSTALL_AGENT["Install AI Coding Tools"]
        D_PROVIDERS["AI Coding Tools Comparison"]
    end

    subgraph "BackendService [server/internal/service]"
        S_EMAIL["EmailService struct"]
        S_SMTP["openSMTPClient function"]
        S_RESEND["resend.Client"]
        S_RESOLVE["resolveFromEmail function"]
    end

    subgraph "BackendAPI [server/internal/handler]"
        H_READY["Readyz handler"]
    end

    subgraph "AgentVersionCheck [server/pkg/agent]"
        A_MIN_VERSIONS["MinVersions map"]
        A_CHECK_MIN_CLI_VERSION["CheckMinCLIVersion function"]
        A_SUPPORTS_TASK_SUPPLEMENT["SupportsTaskSupplement function"]
        A_PARSE_SEMVER["parseSemver function"]
    end

    D_AUTH -- "Configures" --> S_EMAIL
    D_EMAIL -- "Uses" --> S_SMTP
    D_EMAIL -- "Or uses" --> S_RESEND
    D_EMAIL -- "Derives from" --> S_RESOLVE
    D_READY -- "Points to" --> H_READY
    D_INSTALL_AGENT -- "References minimum versions" --> A_MIN_VERSIONS
    D_PROVIDERS -- "Details version-gated features" --> A_SUPPORTS_TASK_SUPPLEMENT
    A_CHECK_MIN_CLI_VERSION -- "Uses" --> A_PARSE_SEMVER
    A_SUPPORTS_TASK_SUPPLEMENT -- "Uses" --> A_PARSE_SEMVER
```

Sources: `server/internal/service/email.go`, `apps/docs/content/docs/self-host-quickstart.mdx`, `apps/docs/content/docs/auth-setup.mdx`, `apps/docs/content/docs/install-agent-runtime.mdx`, `apps/docs/content/docs/providers.mdx`, `server/pkg/agent/version.go`, `server/pkg/agent/version_test.go`.

### Key Configuration Parameters

The documentation defines the environment variable surface required for a functional deployment.

| Variable | Usage | Source |
| :--- | :--- | :--- |
| `FRONTEND_ORIGIN` | Public URL of the web app for CORS/Auth [apps/docs/content/docs/self-host-quickstart.mdx:109-109](). |
| `MULTICA_PUBLIC_URL` | API endpoint for daemon and browser connections [apps/docs/content/docs/self-host-quickstart.mdx:111-111](). |
| `SMTP_TLS` | Configures `implicit` (SSL/465) or `starttls` [server/internal/service/email.go:213-214](). |
| `RESEND_API_KEY` | API key for Resend-based email delivery [server/internal/service/email.go:178-178](). |
| `MULTICA_IMAGE_TAG` | Determines the version pulled from GHCR [apps/docs/content/docs/self-host-quickstart.zh.mdx:273-279](). |
| `SMTP_EHLO_NAME` | Explicit EHLO/HELO name for strict relays [server/internal/service/email.go:195-198](). |
| `MULTICA_<PROVIDER>_PATH` | Specifies absolute path for AI coding tool CLI if not in `PATH` [apps/docs/content/docs/install-agent-runtime.mdx:84-84](). |
| `MULTICA_DSH_PROFILE_BUNDLE` | Bundle for DeepSeek Harness runtime profile [apps/docs/content/docs/install-agent-runtime.mdx:58-58](). |
| `DEEPSEEK_API_KEY` | API key for DeepSeek Harness [apps/docs/content/docs/install-agent-runtime.mdx:58-58](). |

Sources: `apps/docs/content/docs/self-host-quickstart.mdx`, `server/internal/service/email.go`, `apps/docs/content/docs/self-host-quickstart.zh.mdx`, `apps/docs/content/docs/install-agent-runtime.mdx`.

---

# Page: Mobile Application (iOS)

# Mobile Application (iOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/docs/content/docs/developers/contributing.ja.mdx](apps/docs/content/docs/developers/contributing.ja.mdx)
- [apps/docs/content/docs/developers/contributing.ko.mdx](apps/docs/content/docs/developers/contributing.ko.mdx)
- [apps/docs/content/docs/developers/contributing.mdx](apps/docs/content/docs/developers/contributing.mdx)
- [apps/docs/content/docs/developers/contributing.zh.mdx](apps/docs/content/docs/developers/contributing.zh.mdx)
- [apps/docs/content/docs/developers/conventions.ja.mdx](apps/docs/content/docs/developers/conventions.ja.mdx)
- [apps/docs/content/docs/developers/conventions.ko.mdx](apps/docs/content/docs/developers/conventions.ko.mdx)
- [apps/docs/content/docs/developers/conventions.mdx](apps/docs/content/docs/developers/conventions.mdx)
- [apps/docs/content/docs/developers/conventions.zh.mdx](apps/docs/content/docs/developers/conventions.zh.mdx)
- [apps/mobile/CLAUDE.md](apps/mobile/CLAUDE.md)
- [apps/mobile/data/realtime/chat-ws-updaters.ts](apps/mobile/data/realtime/chat-ws-updaters.ts)
- [apps/mobile/data/schemas.ts](apps/mobile/data/schemas.ts)
- [apps/mobile/docs/markdown-rendering-adr.md](apps/mobile/docs/markdown-rendering-adr.md)
- [apps/mobile/lib/markdown/code-block.tsx](apps/mobile/lib/markdown/code-block.tsx)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/scripts/ios-run.sh](apps/mobile/scripts/ios-run.sh)
- [apps/mobile/scripts/ios-run.test.sh](apps/mobile/scripts/ios-run.test.sh)
- [apps/mobile/vitest.config.ts](apps/mobile/vitest.config.ts)
- [packages/core/chat/queries.test.ts](packages/core/chat/queries.test.ts)
- [packages/core/chat/queries.ts](packages/core/chat/queries.ts)
- [packages/core/realtime/use-realtime-sync-task-messages.test.tsx](packages/core/realtime/use-realtime-sync-task-messages.test.tsx)
- [packages/views/common/task-transcript/transcript-button.test.tsx](packages/views/common/task-transcript/transcript-button.test.tsx)
- [packages/views/common/task-transcript/transcript-button.tsx](packages/views/common/task-transcript/transcript-button.tsx)
- [packages/views/issues/components/inline-comment-run.focus.test.tsx](packages/views/issues/components/inline-comment-run.focus.test.tsx)
- [packages/views/issues/components/issue-agent-header-chip.focus.test.tsx](packages/views/issues/components/issue-agent-header-chip.focus.test.tsx)

</details>



The Multica mobile application for iOS provides a native experience for managing projects and interacting with AI agents on the go. Built with **Expo** and **React Native**, it offers a dedicated client that prioritizes mobile-specific interactions while maintaining functional parity with its web and desktop counterparts [apps/mobile/package.json:46-72]().

This page provides a high-level overview of the iOS application's architecture, its relationship to other Multica clients, and how it leverages shared types while maintaining an independent data layer and UI.

For deep technical details, see the child pages:
- [Mobile Architecture and Data Layer](#14.1) — Expo Router `app/` structure, `apps/mobile/data` (schemas, queries, realtime updaters), API client, auth/workspace stores, secure storage, and import rules.
- [Mobile Screens and Components](#14.2) — Mobile screens (workspace selection, issues, projects, chat, inbox, settings), iOS-native components, tab navigation, and parity rules.

---

## Relationship to Web and Desktop Applications

The iOS application is a distinct React Native codebase rather than a wrapper around the web frontend. This separation allows for platform-specific optimizations and UI patterns suitable for touch interfaces.

The monorepo enforces strict package boundaries where mobile owns its UI, state, hooks, providers, i18n, build, and release processes [AGENTS.md:21](). It shares only types and pure functions from `@multica/core` [apps/docs/content/docs/developers/conventions.mdx:38-41](). The main repository manages mobile development through specific scripts in `apps/mobile/package.json` [apps/mobile/package.json:6-21]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        MobileClient["Mobile Client (iOS)"]
        IndependentDataLayer["Independent Data Layer"]
        TypeSharingRules["Type Sharing Rules"]
        SharedCore["Shared Core Logic"]

        MobileClient --> IndependentDataLayer
        MobileClient --> TypeSharingRules
        TypeSharingRules --> SharedCore
    end

    subgraph "Code Entity Space"
        subgraph "apps/mobile"
            MobilePackageJson["apps/mobile/package.json"]
            ExpoRouterEntry["expo-router/entry"]
            MobileSchemasFile["apps/mobile/data/schemas.ts"]
            MobileApiHelpers["Mobile API Client/Queries"]
            MobileRealtimeUpdaters["apps/mobile/data/realtime/chat-ws-updaters.ts"]
        end
        subgraph "packages/core"
            CoreTypes["@multica/core/types"]
            CoreApiSchemas["@multica/core/api/schemas"]
            CoreChatQueries["@multica/core/chat/queries"]
        end

        MobilePackageJson -- "Entry Point" --> ExpoRouterEntry
        MobileSchemasFile -- "Defines Schemas" --> MobileApiHelpers
        MobileApiHelpers -- "Uses" --> MobileSchemasFile
        MobileRealtimeUpdaters -- "Patches Cache" --> MobileApiHelpers
        MobileSchemasFile -- "Imports Types From" --> CoreTypes
        CoreApiSchemas -- "Defines Shared Schemas" --> CoreTypes
        CoreChatQueries -- "Defines Query Keys" --> CoreTypes
        CoreTypes -- "Shared Types" --> MobileSchemasFile
    end

    classDef default stroke:#333,stroke-width:2px;
```
Sources:
- [apps/mobile/package.json:5-21]()
- [apps/mobile/data/schemas.ts:1-67]()
- [AGENTS.md:21]()
- [apps/docs/content/docs/developers/conventions.mdx:38-41]()
- [apps/mobile/data/realtime/chat-ws-updaters.ts:1-5]()

---

## Independent Data Layer and Schemas

To ensure optimal performance and responsiveness on mobile, the iOS application implements its own data layer in `apps/mobile/data/`. This layer handles API requests, local state management, and backend synchronization using lenient Zod schemas to protect against wire drift [apps/mobile/data/schemas.ts:1-11]().

For example, `AttachmentSchema` [apps/mobile/data/schemas.ts:51-67]() and `CommentSchema` [apps/mobile/data/schemas.ts:79-97]() define localized validation rules with graceful fallback defaults, ensuring that malformed payloads do not crash mobile screens. This approach aligns with the "Parse, don't cast" rule for API response compatibility [AGENTS.md:67-67]().

Sources:
- [apps/mobile/data/schemas.ts:1-97]()
- [AGENTS.md:67-67]()

---

## Sharing Only Types from `@multica/core`

The `@multica/core` package serves as a central repository for shared business logic, but mobile selectively imports only types and pure functions [apps/docs/content/docs/developers/conventions.mdx:38-41](). Mobile code must not import web/desktop React pages, stores, or platform implementations [apps/docs/content/docs/developers/conventions.mdx:38-41]().

### Entity Type Consistency
Mobile utilizes TypeScript interfaces for core entities defined in `@multica/core/types`:
- **Issue Schema**: `IssueSchema` [apps/mobile/data/schemas.ts:42]()
- **AgentTask**: `AgentTask` [apps/mobile/data/schemas.ts:18]()
- **Chat Query Options**: `chatKeys` [packages/core/chat/queries.ts:33-69]()

Sources:
- [apps/mobile/data/schemas.ts:18]()
- [apps/mobile/data/schemas.ts:42]()
- [packages/core/chat/queries.ts:33-69]()
- [apps/docs/content/docs/developers/conventions.mdx:38-41]()

---

## Data Synchronization and Real-time Updaters

The mobile application handles real-time updates through dedicated WebSocket updaters that reconcile incoming events with local client caches, matching patterns established in core query managers [packages/core/chat/queries.ts:33-69]() and mobile data handlers [apps/mobile/data/realtime/chat-ws-updaters.ts:1-5]().

```mermaid
graph TD
    subgraph "Backend Realtime Hub"
        RealtimeHub["server/pkg/protocol/events.go"] --> WSEventStream[WebSocket Event Stream]
    end

    subgraph "Mobile Client Tier"
        MobileWSClient[Mobile WebSocket Client]
        MobileWSUpdaters["apps/mobile/data/realtime/chat-ws-updaters.ts"]
        MobileQueryClient["@tanstack/react-query"]
        NativeScreens["Mobile UI Components"]

        WSEventStream --> MobileWSClient
        MobileWSClient --> MobileWSUpdaters
        MobileWSUpdaters -- "Patches Cache" --> MobileQueryClient
        MobileQueryClient -- "Provides Data To" --> NativeScreens
    end

    classDef default stroke:#333,stroke-width:2px;
```
Sources:
- [packages/core/chat/queries.ts:33-69]()
- [apps/mobile/data/realtime/chat-ws-updaters.ts:1-5]()

---

## Child Pages

For detailed architectural specifications, implementation guides, and component inventories, refer to the child pages:
1. **[Mobile Architecture and Data Layer](#14.1)** — Expo Router structure, data layer schemas, API integration, auth stores, and secure storage rules.
2. **[Mobile Screens and Components](#14.2)** — Mobile views, navigation, editor/markdown rendering, and platform parity guidelines.

Sources:
- [apps/mobile/package.json:1-93]()
- [apps/mobile/data/schemas.ts:1-50]()

---

# Page: Mobile Architecture and Data Layer

# Mobile Architecture and Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/docs/content/docs/developers/contributing.ja.mdx](apps/docs/content/docs/developers/contributing.ja.mdx)
- [apps/docs/content/docs/developers/contributing.ko.mdx](apps/docs/content/docs/developers/contributing.ko.mdx)
- [apps/docs/content/docs/developers/contributing.mdx](apps/docs/content/docs/developers/contributing.mdx)
- [apps/docs/content/docs/developers/contributing.zh.mdx](apps/docs/content/docs/developers/contributing.zh.mdx)
- [apps/docs/content/docs/developers/conventions.ja.mdx](apps/docs/content/docs/developers/conventions.ja.mdx)
- [apps/docs/content/docs/developers/conventions.ko.mdx](apps/docs/content/docs/developers/conventions.ko.mdx)
- [apps/docs/content/docs/developers/conventions.mdx](apps/docs/content/docs/developers/conventions.mdx)
- [apps/docs/content/docs/developers/conventions.zh.mdx](apps/docs/content/docs/developers/conventions.zh.mdx)
- [apps/mobile/CLAUDE.md](apps/mobile/CLAUDE.md)
- [apps/mobile/data/realtime/chat-ws-updaters.ts](apps/mobile/data/realtime/chat-ws-updaters.ts)
- [apps/mobile/data/schemas.ts](apps/mobile/data/schemas.ts)
- [apps/mobile/docs/markdown-rendering-adr.md](apps/mobile/docs/markdown-rendering-adr.md)
- [apps/mobile/lib/markdown/code-block.tsx](apps/mobile/lib/markdown/code-block.tsx)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/mobile/scripts/ios-run.sh](apps/mobile/scripts/ios-run.sh)
- [apps/mobile/scripts/ios-run.test.sh](apps/mobile/scripts/ios-run.test.sh)
- [apps/mobile/vitest.config.ts](apps/mobile/vitest.config.ts)
- [packages/core/chat/queries.test.ts](packages/core/chat/queries.test.ts)
- [packages/core/chat/queries.ts](packages/core/chat/queries.ts)
- [packages/core/realtime/use-realtime-sync-task-messages.test.tsx](packages/core/realtime/use-realtime-sync-task-messages.test.tsx)
- [packages/views/common/task-transcript/transcript-button.test.tsx](packages/views/common/task-transcript/transcript-button.test.tsx)
- [packages/views/common/task-transcript/transcript-button.tsx](packages/views/common/task-transcript/transcript-button.tsx)
- [packages/views/issues/components/inline-comment-run.focus.test.tsx](packages/views/issues/components/inline-comment-run.focus.test.tsx)
- [packages/views/issues/components/issue-agent-header-chip.focus.test.tsx](packages/views/issues/components/issue-agent-header-chip.focus.test.tsx)

</details>



This page details the architecture of the Multica mobile application (`apps/mobile/`), focusing on its file-system routing, independent data layer (`apps/mobile/data/`), schemas, API client integration, state management stores, secure storage, and real-time WebSocket updaters.

## Purpose and Scope

The Multica mobile application provides a native iOS experience powered by Expo and React Native. While it targets the same Go backend API as the web and desktop clients, its frontend architecture is entirely independent. The mobile app maintains its own navigation tree (`apps/mobile/app/`), state stores, and validation schemas (`apps/mobile/data/schemas.ts`). Per monorepo boundary rules, mobile shares only types and pure functions from `@multica/core`, avoiding runtime coupling with web-specific packages. [AGENTS.md:21-22]()

Sources:
- [AGENTS.md:21-22]()
- [apps/mobile/package.json:1-30]()

## Expo Router App Structure

The mobile application is structured around Expo Router, using file-system based routing inside the `apps/mobile/app/` directory. The entry point is managed by `expo-router/entry` as configured in `apps/mobile/package.json`. [apps/mobile/package.json:5]()

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        ER["expo-router/entry"] --> AppLayout["apps/mobile/app/_layout.tsx"]
        AppLayout --> IndexRoute["apps/mobile/app/index.tsx"]
        AppLayout --> WorkspaceRoute["apps/mobile/app/[slug]/_layout.tsx"]
        WorkspaceRoute --> IssuesRoute["apps/mobile/app/[slug]/issues/index.tsx"]
        WorkspaceRoute --> ChatRoute["apps/mobile/app/[slug]/chat/index.tsx"]
    end
```
Title: Expo Router Navigation Hierarchy
Sources:
- [apps/mobile/package.json:5]()

## Independent Data Layer and Schemas

Mobile maintains an independent data layer located under `apps/mobile/data/`. This directory houses API response handlers, query options, and local Zod validation schemas.

### Parse, Don't Cast (Mobile Schemas)

To satisfy the "Parse, don't cast" robustness rule, mobile uses `apps/mobile/data/schemas.ts` to validate network responses via Zod before rendering. Schemas are defined leniently using `.loose()` and safe default fallbacks so that backend schema evolution or missing fields do not trigger runtime crashes. For example, the `AttachmentSchema` [apps/mobile/data/schemas.ts:51-67]() is designed to be loose and provide defaults for missing fields. Similarly, `CommentSchema` [apps/mobile/data/schemas.ts:79-97]() includes `catch(undefined)` for optional fields like `deleted_at` to gracefully handle malformed values. This approach aligns with the API compatibility rule of providing defaults for optional fields and fallbacks for unknown server enums. [AGENTS.md:67-68]()

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        API["ApiClient Response"] --> Parse["parseWithFallback(AttachmentSchema, json)"]
        Parse --> Valid["Validated Attachment Object"]
        Parse --> Fallback["EMPTY_ATTACHMENT_LIST Fallback"]
    end
```
Title: Mobile Zod Validation Pipeline
Sources:
- [apps/mobile/data/schemas.ts:1-74]()
- [apps/mobile/data/schemas.ts:51-67]()
- [apps/mobile/data/schemas.ts:79-97]()
- [AGENTS.md:67-68]()

## API Client, Authentication and Workspace Stores

The mobile application connects to the backend through the shared `ApiClient` from `@multica/core/api`. State management for authentication sessions and workspace selection is handled via Zustand stores configured with secure platform-specific persistence.

### Workspace Rehydration Logic

When a user switches workspaces on mobile, local workspace-aware stores invalidate their cache and rehydrate from namespaced storage partitions. The `chatKeys` utility [packages/core/chat/queries.ts:33-69]() demonstrates how `wsId` is used as part of the query key for cache isolation per workspace. The actual workspace context is derived from the `ApiClient`'s `X-Workspace-Slug` header, which is set by the URL-driven `[workspaceSlug]` layout. [packages/core/chat/queries.ts:26-32]()

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        AuthStore["authStore.getState()"] --> Check{"Slug Changed?"}
        Check -- "Yes" --> Update["Update Namespace Key"]
        Update --> Rehydrate["registerForWorkspaceRehydration"]
        Rehydrate --> Storage["defaultStorage.getItem(key:slug)"]
    end
```
Title: Mobile Workspace Rehydration Flow
Sources:
- [packages/core/chat/queries.ts:26-32]()
- [packages/core/chat/queries.ts:33-69]()

## Secure Storage Integration

Sensitive authentication tokens, secure session headers, and device keys are stored using `expo-secure-store` [apps/mobile/package.json:57](). The default storage interface abstracts these capabilities so core data routines interact with secure platform adapters without direct mobile framework bindings.

Sources:
- [apps/mobile/package.json:57]()

## Real-time WebSocket Updaters

The mobile app maintains real-time synchronization with the Go backend WebSocket hub using specialized updater functions. When broadcast events arrive, these updaters directly patch or invalidate the TanStack `QueryClient` cache.

### WS Updater Cache Management

Events such as `chat:message` or issue updates are processed via custom updater modules (e.g., `apps/mobile/data/realtime/chat-ws-updaters.ts`) to keep local query caches consistent without requiring manual re-fetches. For instance, `chatKeys.taskMessages(taskId)` [packages/core/chat/queries.ts:68]() is used to manage task messages, and `isTaskMessageTaskId` [packages/core/chat/queries.ts:73-75]() validates task IDs for real-time updates. The `mergeTaskMessagesBySeq` function [packages/core/chat/queries.test.ts:76-102]() handles merging incoming task messages by sequence number, ensuring the list remains ordered and duplicates are handled correctly. The `applyChatDoneToCache` function [apps/mobile/data/realtime/chat-ws-updaters.ts:113-156]() demonstrates how `chat:done` payloads are applied to the messages cache, including inline patching for immediate UI updates and subsequent invalidation for authoritative data. Similarly, `applyChatQuickActionsToCache` [apps/mobile/data/realtime/chat-ws-updaters.ts:179-182]() patches quick actions directly into the cache.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        WS["WSClient Event Stream"] -->|Event: 'chat:message'| Updater["upsertChatMessageToCaches"]
        Updater --> QC["QueryClient.setQueryData"]
        WS -->|Event: 'issue:updated'| IssueUpdater["onIssueUpdated"]
        IssueUpdater --> QC
        WS -->|Event: 'chat:done'| ApplyChatDone["applyChatDoneToCache"]
        ApplyChatDone --> QC
        WS -->|Event: 'chat:quick_actions'| ApplyQuickActions["applyChatQuickActionsToCache"]
        ApplyQuickActions --> QC
    end
```
Title: Real-time Query Cache Patching
Sources:
- [packages/core/chat/queries.ts:33-69]()
- [packages/core/chat/queries.ts:68]()
- [packages/core/chat/queries.ts:73-75]()
- [packages/core/chat/queries.test.ts:76-102]()
- [apps/mobile/data/realtime/chat-ws-updaters.ts:113-156]()
- [apps/mobile/data/realtime/chat-ws-updaters.ts:179-182]()

## Import Rules and Package Boundaries

To prevent coupling between platform apps, the monorepo enforces strict import constraints on `@multica/mobile`:

*   **Allowed Imports:** Shared TypeScript types (`Issue`, `AgentTask`, `Attachment`), query key factories (`chatKeys`, `issueKeys`), and pure utility functions from `@multica/core`. This is explicitly stated in `AGENTS.md` [AGENTS.md:21-22]() and `conventions.mdx` [apps/docs/content/docs/developers/conventions.mdx:38]().
*   **Prohibited Imports:** Web-specific React components, `packages/views` page components, Next.js routers (`next/*`), or browser-only DOM globals. This is also enforced by the monorepo rules [AGENTS.md:11-28](), [apps/docs/content/docs/developers/conventions.mdx:30-38]().

Sources:
- [AGENTS.md:11-28]()
- [AGENTS.md:21-22]()
- [apps/mobile/package.json:22-26]()
- [apps/docs/content/docs/developers/conventions.mdx:30-38]()

---

# Page: Mobile Screens and Components

# Mobile Screens and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/app/(app)/[workspace]/project/[id]/add-resource.tsx](apps/mobile/app/(app)/[workspace]/project/[id]/add-resource.tsx)
- [apps/mobile/components/issue/activity-row.tsx](apps/mobile/components/issue/activity-row.tsx)
- [apps/mobile/components/project/project-resources-section.tsx](apps/mobile/components/project/project-resources-section.tsx)
- [apps/mobile/components/ui/priority-icon.tsx](apps/mobile/components/ui/priority-icon.tsx)
- [apps/mobile/components/ui/project-priority-icon.tsx](apps/mobile/components/ui/project-priority-icon.tsx)
- [apps/mobile/data/mutations/projects.test.ts](apps/mobile/data/mutations/projects.test.ts)
- [apps/mobile/data/mutations/projects.ts](apps/mobile/data/mutations/projects.ts)
- [apps/mobile/data/realtime/chat-ws-updaters.ts](apps/mobile/data/realtime/chat-ws-updaters.ts)
- [apps/mobile/data/realtime/project-ws-updaters.test.ts](apps/mobile/data/realtime/project-ws-updaters.test.ts)
- [apps/mobile/data/realtime/project-ws-updaters.ts](apps/mobile/data/realtime/project-ws-updaters.ts)
- [apps/mobile/data/schemas.ts](apps/mobile/data/schemas.ts)
- [apps/web/app/custom.css](apps/web/app/custom.css)
- [e2e/project-resource-ref.spec.ts](e2e/project-resource-ref.spec.ts)
- [packages/core/chat/queries.test.ts](packages/core/chat/queries.test.ts)
- [packages/core/chat/queries.ts](packages/core/chat/queries.ts)
- [packages/core/github/repo-ref.test.ts](packages/core/github/repo-ref.test.ts)
- [packages/core/github/repo-ref.ts](packages/core/github/repo-ref.ts)
- [packages/core/issues/config/index.ts](packages/core/issues/config/index.ts)
- [packages/core/issues/config/priority.ts](packages/core/issues/config/priority.ts)
- [packages/core/issues/config/status.ts](packages/core/issues/config/status.ts)
- [packages/core/projects/config.ts](packages/core/projects/config.ts)
- [packages/core/projects/resource-queries.test.tsx](packages/core/projects/resource-queries.test.tsx)
- [packages/core/projects/resource-queries.ts](packages/core/projects/resource-queries.ts)
- [packages/core/realtime/use-realtime-sync-task-messages.test.tsx](packages/core/realtime/use-realtime-sync-task-messages.test.tsx)
- [packages/core/types/dingtalk.ts](packages/core/types/dingtalk.ts)
- [packages/core/workspace/hooks.test.tsx](packages/core/workspace/hooks.test.tsx)
- [packages/ui/components/ui/kbd.tsx](packages/ui/components/ui/kbd.tsx)
- [packages/ui/styles/tokens.css](packages/ui/styles/tokens.css)
- [packages/views/common/task-transcript/transcript-button.test.tsx](packages/views/common/task-transcript/transcript-button.test.tsx)
- [packages/views/common/task-transcript/transcript-button.tsx](packages/views/common/task-transcript/transcript-button.tsx)
- [packages/views/issues/components/inline-comment-run.focus.test.tsx](packages/views/issues/components/inline-comment-run.focus.test.tsx)
- [packages/views/issues/components/issue-agent-header-chip.focus.test.tsx](packages/views/issues/components/issue-agent-header-chip.focus.test.tsx)
- [packages/views/issues/components/issues-cold-load-loop.test.tsx](packages/views/issues/components/issues-cold-load-loop.test.tsx)
- [packages/views/issues/components/status-heading.tsx](packages/views/issues/components/status-heading.tsx)
- [packages/views/issues/components/use-drag-settle.test.tsx](packages/views/issues/components/use-drag-settle.test.tsx)
- [packages/views/issues/components/use-drag-settle.ts](packages/views/issues/components/use-drag-settle.ts)
- [packages/views/locales/en/projects.json](packages/views/locales/en/projects.json)
- [packages/views/locales/ja/projects.json](packages/views/locales/ja/projects.json)
- [packages/views/locales/ko/projects.json](packages/views/locales/ko/projects.json)
- [packages/views/locales/zh-Hans/projects.json](packages/views/locales/zh-Hans/projects.json)
- [packages/views/modals/create-project.test.tsx](packages/views/modals/create-project.test.tsx)
- [packages/views/modals/create-project.tsx](packages/views/modals/create-project.tsx)
- [packages/views/projects/components/local-directory-mode-dialog.test.tsx](packages/views/projects/components/local-directory-mode-dialog.test.tsx)
- [packages/views/projects/components/local-directory-mode-dialog.tsx](packages/views/projects/components/local-directory-mode-dialog.tsx)
- [packages/views/projects/components/project-picker.open-state.test.tsx](packages/views/projects/components/project-picker.open-state.test.tsx)
- [packages/views/projects/components/project-resources-github-ref.test.tsx](packages/views/projects/components/project-resources-github-ref.test.tsx)
- [packages/views/projects/components/project-resources-section.tsx](packages/views/projects/components/project-resources-section.tsx)
- [packages/views/settings/components/dingtalk-tab.test.tsx](packages/views/settings/components/dingtalk-tab.test.tsx)
- [packages/views/settings/components/dingtalk-tab.tsx](packages/views/settings/components/dingtalk-tab.tsx)
- [server/internal/handler/dingtalk.go](server/internal/handler/dingtalk.go)
- [server/pkg/db/generated/dingtalk.sql.go](server/pkg/db/generated/dingtalk.sql.go)

</details>



This page documents the technical implementation of the Multica mobile application (iOS), focusing on screen structure, native component choices, tab navigation, the composer and markdown rendering architecture (ADR), and strict behavioral parity rules with the web and desktop platforms.

## 1. Overview and Architecture

The mobile application is built using **Expo/React Native**, leveraging a shared logic layer from `@multica/core`. It follows an independent data layer pattern where it imports only types and pure utility functions to ensure lightweight performance on mobile hardware.

*   **Navigation**: Powered by Expo Router with a bottom tab bar for primary top-level views.
*   **Data Fetching**: Utilizes `tanstack/react-query` for caching and `ApiClient` for REST interactions.
*   **Behavioral Parity**: The mobile app implements strict parity for core features like Inbox deduplication and Agent activity indicators to ensure a consistent experience across devices [apps/mobile/lib/inbox-display.ts:4-8]().
*   **Schema Validation**: Mobile-local Zod schemas provide lenient parsing for API responses, ensuring that enum drift results in a graceful downgrade rather than a crash [apps/mobile/data/schemas.ts:1-11]().

Sources: [apps/mobile/CLAUDE.md:1](), [apps/mobile/lib/inbox-display.ts:4-8](), [apps/mobile/data/schemas.ts:1-11]()

## 2. Mobile Screens and Routing

The mobile UI is designed for high-density information display while adhering to iOS-native interaction patterns. It spans key workspace modules: workspace selection, issues, projects, chat, inbox, and settings.

### Screen Route Resolution
```mermaid
graph TD
    WorkspaceSelectionRoute["/workspace-select"] --> WorkspaceStore["useWorkspaceStore"]
    IssuesRoute["/issues"] --> IssueListOptions["agentListOptions / memberListOptions"]
    ChatRoute["/chat"] --> ChatWindowComponent["ChatWindow"]
    InboxRoute["/inbox"] --> InboxDisplayLogic["deduplicateInboxItems"]
    ProjectsRoute["/projects"] --> ProjectListOptions["projectListOptions"]
```
Sources: [apps/mobile/CLAUDE.md:1](), [packages/views/modals/create-project.tsx:154-155]()

*   **Workspace Selection**: Handles multi-tenant organization switching, reading active workspace identifiers from `useWorkspaceStore` and syncing session state.
*   **Issues**: Implements list, board, and filter views, querying data through `agentListOptions` and `memberListOptions` [packages/views/modals/create-project.tsx:154-155]().
*   **Projects**: Displays project directories, status trackers, and resource links via `projectListOptions` [packages/mobile/data/mutations/projects.ts:1-10]().
*   **Chat**: Integrates `ChatWindow`, `ChatInput`, and thread lists, supporting agent sessions, queue management, and real-time streaming [packages/core/chat/queries.ts:77-82](), [packages/core/chat/queries.ts:107-119]().
*   **Inbox**: Mirrors the Linear-style "one entry per issue" model using deduplication logic to align unread counts across platforms [apps/mobile/lib/inbox-display.ts:55-61]().
*   **Settings**: Houses user profile configuration, notification preferences, and application telemetry switches.

Sources: [apps/mobile/CLAUDE.md:1](), [packages/views/modals/create-project.tsx:154-155](), [apps/mobile/lib/inbox-display.ts:55-61](), [packages/core/chat/queries.ts:77-82](), [packages/core/chat/queries.ts:107-119](), [apps/mobile/data/mutations/projects.ts:1-10]()

## 3. iOS-Native Components and Tab Navigation

The mobile layout relies on native primitives optimized for iOS performance and touch gestures.

*   **Tab Navigation**: Bottom tab navigation uses Expo Router, mapping workspace paths and personal routes to native tab bar items with localized labels.
*   **Inbox List Item**: Renders actor avatars, status icons, and localized relative time strings [packages/views/inbox/components/inbox-list-item.tsx:23-35]().
*   **Agent Activity Indicators**: Small badges showing avatar stacks of agents currently assigned to an issue, utilizing shimmering "Working" labels for active tasks and muted "Queued" labels for pending items [packages/views/issues/components/issue-agent-activity-indicator.tsx:53-66]().
*   **Chat Thread Lists**: Displays agent avatars, last-message previews, and unread count badges [packages/views/chat/components/chat-thread-list.tsx:66-70]().
*   **Project Resources Section**: Displays attached GitHub repositories and local directories, including their execution modes (in-place or worktree). It uses `isDesktopShell()` to conditionally enable local directory picking and `runtimeAdvertisesLocalWorktree` to determine worktree mode availability [packages/views/projects/components/project-resources-section.tsx:139-161]().
*   **Project Priority Icon**: Displays the priority of a project using a dedicated icon component [apps/mobile/components/ui/project-priority-icon.tsx:1-10]().

Sources: [packages/views/inbox/components/inbox-list-item.tsx:23-35](), [packages/views/issues/components/issue-agent-activity-indicator.tsx:53-66](), [packages/views/chat/components/chat-thread-list.tsx:66-70](), [packages/views/projects/components/project-resources-section.tsx:139-161](), [apps/mobile/components/ui/project-priority-icon.tsx:1-10]()

## 4. Composer and Markdown Rendering Architecture (ADR)

The mobile client implements a specialized architecture for text composition and rich markdown rendering, detailed in the mobile ADR [apps/mobile/docs/markdown-rendering-adr.md]().

### Mobile Composer and Markdown Rendering Architecture
```mermaid
graph TD
    UserMarkdownInput["Markdown Input Text"] --> ContentEditorRef["ContentEditor"]
    ContentEditorRef --> MarkdownParser["apps/mobile/lib/markdown/code-block.tsx"]
    MarkdownParser --> RenderedComponent["React Native Text/View Components"]
    DraftStorage["multica:chat:drafts"] --> ChatInputComponent["ChatInput"]
```
Sources: [apps/mobile/lib/markdown/code-block.tsx:1-10](), [packages/views/modals/create-project.test.tsx:76-90](), [packages/core/chat/store.ts:20-25]()

*   **Draft Persistence**: Draft texts and attachments are stored locally using storage adapters matching `multica:chat:drafts` and `multica:chat:draft-attachments` keys [packages/core/chat/store.ts:20-22]().
*   **Markdown Parsing**: Unlike the web platform which relies on full Tiptap DOM editors, the mobile app uses a lightweight markdown parser that transforms syntax trees into native React Native text nodes and code block wrappers [apps/mobile/lib/markdown/code-block.tsx:1-15]().
*   **Composer Submit Flow**: `ChatInput` coordinates file drops, coordinated uploads, and message submission while handling draft state restoration across sessions [packages/views/modals/create-project.test.tsx:93-115]().

Sources: [apps/mobile/lib/markdown/code-block.tsx:1-15](), [packages/views/modals/create-project.test.tsx:76-115](), [packages/core/chat/store.ts:20-30]()

## 5. Behavioral Parity Rules with Web and Desktop

To maintain consistency across platforms, the mobile app adheres to strict parity rules regarding data display, message ordering, and counts.

| Feature | Logic Location | Parity Rule |
| :--- | :--- | :--- |
| **Inbox Grouping** | `deduplicateInboxItems` | Must group by `issue_id` so mobile unread counts match web [apps/mobile/lib/inbox-display.ts:57-61](). |
| **Quick Create Titles** | `stripQuickCreatePrefix` | Titles like "Created ABC-123: Title" must be stripped to "Title" on all platforms [apps/mobile/lib/inbox-display.ts:19-34](). |
| **Agent Activity** | `selectIssueTasks` | "Working" vs "Queued" status must be derived from the same task snapshot logic [packages/views/issues/components/issue-agent-activity-indicator.tsx:55-59](). |
| **Chat Sorting** | `sortChatSessions` | Pinned sessions first, then by `last_message.created_at` or `updated_at` [packages/core/chat/queries.ts:97-104](). |
| **Task Transcript** | `mergeTaskMessagesBySeq` | Must backfill missing sequences and keep list ordered by `seq` to heal WS gaps [packages/core/realtime/use-realtime-sync-task-messages.test.tsx:10-11](). |
| **Project Resource Ref Validation** | `githubRefHasError` | Validates GitHub repository references for format and length, ensuring consistency across platforms [packages/views/projects/components/github-ref-field.tsx:1-10]().
| **Local Directory Mode Dialog** | `LocalDirectoryModeOptions` | Presents options for how agents interact with local directories (in-place vs. worktree), with specific messaging for Git repositories and server version compatibility [packages/views/projects/components/local-directory-mode-dialog.tsx:1-10]().

Sources: [apps/mobile/lib/inbox-display.ts:19-61](), [packages/views/issues/components/issue-agent-activity-indicator.tsx:55-59](), [packages/core/chat/queries.ts:97-104](), [packages/core/realtime/use-realtime-sync-task-messages.test.tsx:10-11](), [packages/views/projects/components/github-ref-field.tsx:1-10](), [packages/views/projects/components/local-directory-mode-dialog.tsx:1-10]()

## 6. Data Flow and Synchronization

Mobile data flow relies on `tanstack/react-query` for server state synchronization and `Zustand` for local UI state management.

```mermaid
sequenceDiagram
    participant WS as WebSocket Client
    participant RS as useRealtimeSync
    participant QC as React Query Cache
    participant UI as Mobile Screen

    WS->>RS: "issue:updated" Event
    RS->>QC: invalidateQueries(["issues", wsId])
    QC->>UI: Trigger Re-render
    
    Note over RS, QC: On Reconnect Gap
    RS->>QC: invalidateChatMessageQueries(sessionId)
    RS->>QC: refetchPendingChatAggregate(wsId)
```
Sources: [packages/core/realtime/use-realtime-sync.ts:139-166](), [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx:103-124]()

*   **Real-time Invalidation**: The hook `useRealtimeSync` processes incoming WebSocket payloads, invalidating workspace-scoped query caches to instantly update mobile screens [packages/core/realtime/use-realtime-sync.ts:103-124]().
*   **State Isolation**: Zustand stores manage ephemeral UI states (such as active session selection, draft keys, and modal visibilities) without polluting server cache [AGENTS.md:52-53]().
*   **Project Resource Updates**: Real-time updates for project resources are handled by `projectWsUpdaters`, which invalidate relevant queries upon receiving `project_resource:created`, `project_resource:updated`, or `project_resource:deleted` events [apps/mobile/data/realtime/project-ws-updaters.ts:1-10]().

Sources: [packages/core/realtime/use-realtime-sync.ts:103-166](), [AGENTS.md:52-53](), [apps/mobile/data/realtime/project-ws-updaters.ts:1-10]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



Multica features a decentralized and extensible plugin system designed to augment AI agents with specialized skills, surfaces, and remote tool capabilities. Plugins are defined by a structured manifest (`multica.plugin.json`) and can contribute logic ranging from local instruction sets (Skills) to complex integrations with third-party services via the Model Context Protocol (MCP).

As a parent page, this document provides a high-level overview of the plugin architecture, management UI, and extension points. For deep technical specifications, see child pages [Plugin Manifest and Contract](#15.1) and [Remote MCP and Example Plugins](#15.2).

## Overview and Architecture

The plugin system allows developers to package and distribute agent enhancements and UI extensions securely. The backend manages plugin lifecycles through a catalog supporting versioning and cryptographic trust tiers using Ed25519 signatures.

**Plugin Contribution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Request"]
        SkillDesc["Skill Instructions"]
    end

    subgraph "Code Entity Space"
        Manifest["PluginPackageSchema (Manifest) [packages/core/api/schemas.ts:71-74]"]
        PluginInstall["PluginInstallationSchema (Installed Plugin) [packages/core/api/schemas.ts:139-156]"]
        MCPTool["PluginMCPTool (Tool Definition) [packages/core/api/schemas.ts:224-230]"]
        AgentRuntime["AgentRuntime (Agent Execution Environment) [packages/core/types/agent.ts:94]"]
        
        Manifest -- "Defines" --> PluginInstall
        PluginInstall -- "Contributes" --> MCPTool
        MCPTool -- "Invoked By" --> AgentRuntime
    end

    UserIntent --> AgentRuntime
    SkillDesc --> Manifest
```
Sources: [packages/core/api/schemas.ts:71-74](), [packages/core/api/schemas.ts:139-156](), [packages/core/api/schemas.ts:224-230](), [packages/core/types/agent.ts:94]()

For details on the manifest format, signature verification, and the `packages/plugin-sdk`, see [Plugin Manifest and Contract](#15.1).

## Remote MCP and Tool Discovery

Plugins can define endpoints that the Multica backend connects to via streamable HTTP transport. This enables agents to discover and invoke tools dynamically based on endpoint policies and tool intent risk levels. The `DaemonCapabilityRemoteMCPV1` capability indicates daemon support for this feature [server/pkg/protocol/messages.go:10]().

*   **Discovery**: The system polls remote servers to identify available `PluginMCPTool` definitions and schema digests [packages/core/api/schemas.ts:224-230]().
*   **Authentication**: Supports OAuth flows and token issuance via `PluginTokenIssue` [packages/core/api/schemas.ts:216-220]().
*   **Security**: Enforces endpoint policies and approval requirements to restrict unauthorized actions.

For implementation details on remote transports and authoring guides, see [Remote MCP and Example Plugins](#15.2).

Sources: [packages/core/api/schemas.ts:216-230](), [server/pkg/protocol/messages.go:10]()

## Plugin Management UI and Catalog

Users interact with plugins through the workspace settings, managing installations, configuration fields, and action history.

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Catalog** | `PluginPackageListResponseSchema` | List of available plugins with metadata [packages/core/api/schemas.ts:71-74](). |
| **Installation** | `PluginInstallationSchema` | The state and configuration of a plugin within a workspace [packages/core/api/schemas.ts:139-156](). |
| **Tooling** | `PluginMCPTool` | Metadata for individual tools contributed by a plugin [packages/core/api/schemas.ts:224-230](). |
| **Invocations** | `PluginInvocationSchema` | History of plugin-triggered actions, errors, and latency [packages/core/api/schemas.ts:199-211](). |

Sources: [packages/core/api/schemas.ts:71-74](), [packages/core/api/schemas.ts:139-156](), [packages/core/api/schemas.ts:199-211](), [packages/core/api/schemas.ts:224-230]()

## System Integration

The backend exposes a dedicated plugin bridge router (`pluginBridgePrefix`) to handle Action API calls and surface routing securely from client views [server/cmd/server/router.go:61](). The `X-Multica-Plugin-Installation` header is used to identify the plugin making the request [server/cmd/server/router.go:86-87](). The `registerPluginActionRoutes` function defines the API endpoints available to plugins [server/cmd/server/router.go:106-115]().

**API Plugin Interaction**
```mermaid
graph LR
    subgraph "Frontend"
        UI["SettingsPluginsUI"]
        Client["ApiClient [packages/core/api/client.ts]"]
    end

    subgraph "Backend"
        Router["ChiRouter [server/cmd/server/router.go]"]
        BridgePrefix["pluginBridgePrefix '/api/plugin-bridge/v1' [server/cmd/server/router.go:61]"]
        PluginActionRoutes["registerPluginActionRoutes [server/cmd/server/router.go:106-115]"]
        Handler["handler.Handler [server/internal/handler/handler.go]"]
    end

    UI --> Client
    Client -- "GET /api/plugins" --> Router
    Client -- "X-Multica-Plugin-Installation Header [server/cmd/server/router.go:86-87]" --> BridgePrefix
    BridgePrefix -- "Routes to" --> PluginActionRoutes
    PluginActionRoutes --> Handler
```
Sources: [server/cmd/server/router.go:61](), [server/cmd/server/router.go:86-87](), [server/cmd/server/router.go:106-115]()

---

## Child Pages

*   [Plugin Manifest and Contract](#15.1) — Detailed specification of `multica.plugin.json`, `pkg/plugincontract`, Ed25519 signature verification, and plugin-bridge Action APIs.
*   [Remote MCP and Example Plugins](#15.2) — Guide to remote MCP transport, OAuth flows, tool intent risk levels, and reference implementations like `hello-panel` and `deploy-sentinel`.

---

# Page: Plugin Manifest and Contract

# Plugin Manifest and Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.vercelignore](.vercelignore)
- [Dockerfile.web](Dockerfile.web)
- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/internal/service/plugin_sql_integration_test.go](server/internal/service/plugin_sql_integration_test.go)
- [server/pkg/db/generated/share_link.sql.go](server/pkg/db/generated/share_link.sql.go)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>





This page details section 15.1 of the Multica documentation, covering the `multica.plugin.json` manifest format, the Go backend `plugincontract` types, `packages/plugin-sdk`, the bundled catalog with Ed25519 signature verification and `trust_roots.json`, and the plugin-bridge Action API and UI surfaces.

## Plugin Manifest (`multica.plugin.json`)

Every plugin must include a `multica.plugin.json` manifest file at its root. This file declares the plugin's identity, version constraints, required capabilities, and functional contributions.

### Manifest Schema Fields
The manifest schema is validated across the stack using corresponding Zod schemas [packages/core/api/schemas.ts:100-109]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `api_version` | `string` | Must be `multica.plugin/v1`. |
| `kind` | `string` | Classification of the plugin (e.g., `extension`). |
| `metadata` | `object` | Identity records including `key`, `version`, `name`, `description`, and `publisher`. |
| `compatibility` | `object` | SemVer constraints targeting Multica server and CLI versions. |
| `requested_capabilities` | `string[]` | Granted scopes such as `network_access` or `filesystem_access`. |
| `contributes` | `object` | Functional extensions grouped by surfaces, hooks, and resources. |

### Contribution Types
Plugins declare their integration points through three primary contribution structures [packages/core/types/index.ts:114-136]():
1. **Surfaces**: UI panels rendered inside web or desktop client areas via iframe or secure embedding [packages/core/api/schemas.ts:111-117]().
2. **Hooks**: Automated triggers responding to system events or cron schedules using webhook or MCP transports [packages/core/api/schemas.ts:119-131]().
3. **Resources**: Static or dynamic assets loaded by the application runtime [packages/core/api/schemas.ts:133-137]().

Sources: [packages/core/api/schemas.ts:100-137](), [packages/core/types/index.ts:114-136]()

## Go Plugin Contract and Routing

The Go backend enforces the plugin contract through registered router endpoints and data structures mirroring the plugin specification. 

### Plugin Bridge Routes
The server exposes a versioned API prefix for plugin bridge operations [server/cmd/server/router.go:61-61](). The `registerPluginActionRoutes` function configures endpoints that handle workspace contexts, issue inspection, comments, and isolated plugin key-value storage [server/cmd/server/router.go:106-116]():

- `GET /api/plugin-bridge/v1/context` (`h.GetPluginContext`) [server/cmd/server/router.go:107]()
- `GET /api/plugin-bridge/v1/issues/{id}` (`h.GetPluginIssue`) [server/cmd/server/router.go:108]()
- `PATCH /api/plugin-bridge/v1/issues/{id}` (`h.PatchPluginIssue`) [server/cmd/server/router.go:109]()
- `GET /api/plugin-bridge/v1/issues/{id}/comments` (`h.ListPluginComments`) [server/cmd/server/router.go:110]()
- `POST /api/plugin-bridge/v1/issues/{id}/comments` (`h.CreatePluginComment`) [server/cmd/server/router.go:111]()
- `GET /api/plugin-bridge/v1/storage` (`h.ListPluginStorage`) [server/cmd/server/router.go:112]()
- `GET /api/plugin-bridge/v1/storage/{key}` (`h.GetPluginStorage`) [server/cmd/server/router.go:113]()
- `PUT /api/plugin-bridge/v1/storage/{key}` (`h.PutPluginStorage`) [server/cmd/server/router.go:114]()
- `DELETE /api/plugin-bridge/v1/storage/{key}` (`h.DeletePluginStorage`) [server/cmd/server/router.go:115]()

### Natural Language to Code Entity Space: Manifest and Contract Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Plugin Manifest Configuration"]
        B["Plugin UI Surface Definition"]
        C["Plugin Action API Route"]
    end

    subgraph "CodeEntitySpace"
        A --> D["PluginInstallationSchema (packages/core/api/schemas.ts)"]
        B --> E["PluginSurfaceSchema (packages/core/api/schemas.ts)"]
        C --> F["registerPluginActionRoutes (server/cmd/server/router.go)"]
    end

    D -- "Defines structure" --> G["packages/core/api/schemas.ts"]
    E -- "Defines structure" --> G
    F -- "Registers handlers" --> H["server/cmd/server/router.go"]
    G -- "Used by" --> I["ApiClient (packages/core/api/client.ts)"]
    H -- "Implements" --> J["handler.Handler (server/internal/handler)"]
    J -- "Interacts with" --> K["db.Queries (server/pkg/db/generated)"]
```
Sources: [server/cmd/server/router.go:106-116](), [packages/core/api/schemas.ts:100-137](), [packages/core/api/client.ts:172-183](), [server/internal/handler/handler.go:1-139]()

## Bundled Catalog and Ed25519 Security

Multica maintains a catalog of verified extensions to guarantee supply-chain integrity.

### Signature Verification and Trust Roots
- **Manifest & Artifact Digests**: Installed plugins are verified against cryptographically secure digests.
- **`trust_roots.json`**: The backend includes a set of trusted public keys. Any plugin artifact whose Ed25519 signature fails verification against these roots is rejected.
- **Token Issuance**: Secure communication between host frames and plugin runtimes utilizes `PluginTokenIssue`, minting short-lived signing secrets [packages/core/api/schemas.ts:220-221]().

Sources: [packages/core/api/schemas.ts:220-221]()

## Plugin-Bridge Action API and UI Surfaces

Frontend clients and embedded plugin frames communicate via specialized CORS headers and client proxies.

### CORS and Capabilities
Browser requests from plugin surfaces pass custom headers such as `X-Multica-Plugin-Installation` to authenticate workspace context. These headers are explicitly allowed in server CORS preflight policies [server/cmd/server/router.go:69-87]().

The `AppCapabilityChatDraftRestoreV1` [server/pkg/protocol/messages.go:99-106]() is an example of a client capability advertised by the frontend to the backend, indicating support for specific features. This mechanism allows the server to adapt its responses based on client capabilities, ensuring compatibility across different client versions.

### Sequence: Plugin Bridge Action Execution

```mermaid
sequenceDiagram
    participant PluginUI as "Plugin UI Frame"
    participant WebApp as "Multica Web App"
    participant ApiClient as "packages/core/api/client.ts"
    participant ServerRouter as "server/cmd/server/router.go"
    participant Handler as "server/internal/handler"
    participant DB as "PostgreSQL DB"

    PluginUI->>WebApp: "Action API Call (e.g., get issue context)"
    WebApp->>ApiClient: "Call client.getPluginContext()"
    ApiClient->>ServerRouter: "HTTP GET /api/plugin-bridge/v1/context"
    Note over ApiClient,ServerRouter: "Includes X-Multica-Plugin-Installation header"
    ServerRouter->>ServerRouter: "CORS Preflight Check (corsAllowedHeaders) [server/cmd/server/router.go:69-87]"
    ServerRouter->>Handler: "h.GetPluginContext() [server/cmd/server/router.go:107]"
    Handler->>DB: "Fetch workspace and plugin installation scope"
    DB-->>Handler: "Workspace and Plugin Data"
    Handler-->>ServerRouter: "PluginContext JSON Response"
    ServerRouter-->>ApiClient: "HTTP 200 OK (JSON)"
    ApiClient-->>WebApp: "Parsed PluginContext data"
    WebApp-->>PluginUI: "Render UI based on context"
```
Sources: [server/cmd/server/router.go:69-116](), [packages/core/api/client.ts:1-233](), [packages/core/api/schemas.ts:1-221](), [packages/core/types/events.ts:1-245](), [packages/core/realtime/use-realtime-sync.ts:1-181](), [server/pkg/protocol/messages.go:99-106]()

---

# Page: Remote MCP and Example Plugins

# Remote MCP and Example Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/providers.fr.mdx](apps/docs/content/docs/providers.fr.mdx)
- [packages/core/agents/mcp-support.test.ts](packages/core/agents/mcp-support.test.ts)
- [packages/core/agents/mcp-support.ts](packages/core/agents/mcp-support.ts)
- [packages/views/agents/components/agent-detail-inspector.tsx](packages/views/agents/components/agent-detail-inspector.tsx)
- [packages/views/agents/components/agent-detail-page.test.tsx](packages/views/agents/components/agent-detail-page.test.tsx)
- [packages/views/agents/components/agent-detail-page.tsx](packages/views/agents/components/agent-detail-page.tsx)
- [packages/views/agents/components/agent-overview-pane.test.tsx](packages/views/agents/components/agent-overview-pane.test.tsx)
- [packages/views/agents/components/agent-overview-pane.tsx](packages/views/agents/components/agent-overview-pane.tsx)
- [packages/views/agents/create/create-agent-ui.test.ts](packages/views/agents/create/create-agent-ui.test.ts)
- [packages/views/agents/create/use-create-agent-submit.test.tsx](packages/views/agents/create/use-create-agent-submit.test.tsx)
- [packages/views/agents/create/use-create-agent-submit.ts](packages/views/agents/create/use-create-agent-submit.ts)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/pi_mcp_real_integration_test.go](server/internal/daemon/execenv/pi_mcp_real_integration_test.go)
- [server/internal/daemon/execenv/pi_mcp_test.go](server/internal/daemon/execenv/pi_mcp_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/runtime_mcp.go](server/internal/daemon/runtime_mcp.go)
- [server/internal/daemon/runtime_mcp_test.go](server/internal/daemon/runtime_mcp_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)

</details>



## Purpose and Scope

This page covers the technical implementation of Remote Model Context Protocol (MCP) in Multica, focusing on the `server/pkg/remotemcp` streamable-HTTP transport layer, OAuth credential flows, endpoint security policies, `tool_intent` risk levels, and agent MCP integration [packages/core/agents/mcp-support.ts:1](). It also documents the reference plugin implementations (`hello-panel`, `deploy-sentinel`, `triage-notify`, `schedule-pulse`, and `release-checklist`) and provides a comprehensive authoring guide.

---

## Remote MCP Transport and Architecture

The Remote MCP subsystem enables Multica to interact with hosted MCP servers via streamable HTTP transports, bypassing the process-bound stdio limitations of local daemon processes.

### Streamable-HTTP Transport Layer

The backend package `server/pkg/remotemcp` manages outbound HTTP communication with remote MCP servers. It establishes persistent or streamed HTTP connections to exchange JSON-RPC payloads, handle tool discovery, and execute tool calls requested by agents.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentTaskExecution"] --> B["ToolInvocationRequest"]
    end

    subgraph "CodeEntitySpace"
        B --> C["server/pkg/remotemcp"]
        C --> D["PluginMCPToolSchema"]
        D --> E["PluginInvocationSchema"]
    end

    C -- "Streamable HTTP" --> F["RemoteMCPServerEndpoint"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
```
*Diagram: Bridging natural language task requests to `server/pkg/remotemcp` transport execution.*

Sources: [packages/core/api/schemas.ts:130-147](), [packages/core/api/schemas.ts:224-230]()

---

## Endpoint Policy and Risk Levels

To protect workspace resources, remote MCP endpoints and their tools undergo strict evaluation policies before being made available to execution agents.

### Tool Intent and Risk Classification

Each tool exposed by a remote MCP plugin includes metadata describing its operation:
*   **`tool_intent`**: Semantic classification of the tool's purpose (e.g., read, write, notify, deploy).
*   **Risk Levels**: Categorized to inform workspace administrators of potential side effects (e.g., destructive actions, external network transmission).
*   **Approval Gates**: Discovered tools generate a `schema_digest` and start in an unapproved state until explicitly authorized by a workspace admin [packages/core/api/schemas.ts:227-229]().

### Connection Policies (`allowed_hosts`)

The backend validates remote endpoint domains against a strict allowlist (`allowed_hosts`) to prevent SSRF and unauthorized data exfiltration before opening HTTP streams.

```mermaid
graph TD
    subgraph "SecurityPolicySpace"
        A["EndpointRegistration"] --> B["HostValidation"]
        B -->| "Allowed" | C["allowed_hosts Policy"]
        B -->| "Blocked" | D["Reject Connection"]
    end

    subgraph "ToolApprovalSpace"
        C --> E["PluginMCPToolSchema"]
        E --> F["Admin Approval UI"]
        F -->| "Approved" | G["Agent Tool Registry"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
```
*Diagram: Endpoint policy validation and admin tool approval flow.*

Sources: [packages/core/api/schemas.ts:190-202](), [packages/core/api/schemas.ts:224-230]()

---

## OAuth Authentication Flow

Hosted MCP providers frequently require delegated user authorization. Multica implements an OAuth credential exchange sequence integrated with backend routers and frontend redirection handlers.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Next.js Frontend"
    participant Backend as "Go Backend (Chi Router)"
    participant Provider as "OAuth Provider"

    User->>Frontend: Click "Connect Plugin"
    Frontend->>Backend: Initiate OAuth Request
    Backend-->>Frontend: Return authorization_url
    Frontend->>Provider: Redirect User Agent
    User->>Provider: Grant Access Permissions
    Provider->>Backend: GET /api/plugins/remote-mcp/oauth/callback
    Backend->>Backend: Exchange code for bearer tokens
    Backend-->>Frontend: Sync Credential State (Authorized)
```
*Diagram: OAuth authentication sequence for remote MCP plugins.*

Sources: [server/cmd/server/router.go:101-111](), [server/internal/handler/handler.go:98-102](), [packages/core/api/client.ts:152-162]()

---

## MCP Support in Agents

Agent runtimes determine whether they can consume MCP configurations based on provider capabilities. The frontend configuration interface utilizes `providerSupportsMcpConfig` to toggle visibility of MCP settings tabs [packages/core/agents/mcp-support.ts:32]().

The `agent` table in the database stores the `mcp_config` as a `jsonb` field [server/pkg/db/generated/agent.sql.go:149](). This configuration is then passed to the daemon during task execution. The `daemon` package's `execenv` subpackage is responsible for injecting runtime configurations, including MCP details, into the agent's execution environment [server/internal/daemon/execenv/runtime_config.go:157-166](). The `TaskService` also handles the `runtime_mcp_overlay` during task enqueue, which is built by the `ComposioOverlayBuilder` [server/internal/service/task.go:66-73](). This overlay contains the MCP session URL and connected apps, which are then passed to the agent's prompt [server/internal/daemon/prompt.go:70-71]().

The `daemon` itself processes the `runtime_mcp_overlay` to configure the agent's environment. Specifically, the `prepareMcpConfig` function in `server/internal/daemon/runtime_mcp.go` is responsible for taking the `runtime_mcp_overlay` and generating the necessary MCP configuration files or environment variables for the agent's execution. This includes handling different providers like `pi` (for Pi-specific MCP configuration) [server/internal/daemon/execenv/pi_mcp_test.go:1](). The `execenv.Prepare` function [server/internal/daemon/execenv/execenv.go:107]() receives the `McpConfig` and `CursorMcpAuthSource` as parameters, which are then used by provider-specific logic to set up the MCP environment.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentWorkbenchCapabilities"] --> B["MCPConfigurationTab"]
    end

    subgraph "CodeEntitySpace"
        B --> C["packages/core/agents/mcp-support.ts"]
        C --> D["providerSupportsMcpConfig"]
        D --> E["AgentOverviewPane"]
        E --> F["db.Agent.McpConfig"]
        F --> G["server/internal/daemon/execenv.Prepare"]
        G --> H["server/internal/service.ComposioOverlayBuilder"]
        H --> I["db.AgentTaskQueue.RuntimeMcpOverlay"]
        I --> J["server/internal/daemon.prepareMcpConfig"]
        J --> K["server/internal/daemon.perTurnContextBlocks"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
```
*Diagram: Bridging agent capability tabs to `packages/core/agents/mcp-support.ts` validation logic.*

Sources: [packages/core/agents/mcp-support.ts:1-35](), [packages/views/agents/components/agent-overview-pane.tsx:197-206](), [server/pkg/db/generated/agent.sql.go:149](), [server/internal/daemon/execenv/runtime_config.go:157-166](), [server/internal/service/task.go:66-73](), [server/internal/daemon/prompt.go:70-71](), [server/internal/daemon/runtime_mcp.go:1](), [server/internal/daemon/execenv/pi_mcp_test.go:1](), [server/internal/daemon/execenv/execenv.go:107]()

---

## Reference Plugin Implementations

Multica includes several reference plugins under the plugin directory structure to demonstrate core architectural patterns:

1.  **`hello-panel`**: A minimal reference plugin implementing a custom UI panel contribution and basic greeting tool.
2.  **`deploy-sentinel`**: Integrates webhook monitoring with remote MCP tools to inspect deployment health and trigger rollbacks.
3.  **`triage-notify`**: Combines agent skills with notification channels to summarize incoming error events and post actionable triage reports.
4.  **`schedule-pulse`**: Implements periodic cron-triggered tasks via remote MCP endpoints for routine workspace maintenance.
5.  **`release-checklist`**: Provides automated validation tools that verify issue completion status against deployment milestones prior to release tagging.

Sources: [packages/core/api/schemas.ts:130-147]()

---

## Plugin Authoring Guide

Developers authoring custom plugins for Multica must adhere to the `multica.plugin/v1` contract format.

### Step-by-Step Authoring Process
1.  **Manifest Definition**: Create a `multica.plugin.json` containing contributions for remote MCP endpoints, UI panels, or agent skills [packages/core/api/schemas.ts:71]().
2.  **Transport Implementation**: Implement the streamable-HTTP protocol for tool discovery and JSON-RPC execution.
3.  **Security & Scopes**: Define required `allowed_hosts` and declare `tool_intent` risk levels for each exported tool.
4.  **Admin Verification**: Package the plugin with an Ed25519 signature for trust validation against the workspace's root catalog.

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/views/agents/components/tabs/integrations-tab.test.tsx](packages/views/agents/components/tabs/integrations-tab.test.tsx)
- [packages/views/agents/components/tabs/integrations-tab.tsx](packages/views/agents/components/tabs/integrations-tab.tsx)
- [packages/views/settings/components/slack-tab.tsx](packages/views/settings/components/slack-tab.tsx)
- [packages/views/settings/components/wecom-mark.tsx](packages/views/settings/components/wecom-mark.tsx)
- [packages/views/settings/components/wecom-tab.test.tsx](packages/views/settings/components/wecom-tab.test.tsx)
- [packages/views/settings/components/wecom-tab.tsx](packages/views/settings/components/wecom-tab.tsx)
- [server/internal/handler/wecom_web.go](server/internal/handler/wecom_web.go)
- [server/internal/handler/wecom_web_test.go](server/internal/handler/wecom_web_test.go)
- [server/internal/integrations/wecom/installation.go](server/internal/integrations/wecom/installation.go)
- [server/internal/service/object_cleanup_claim_test.go](server/internal/service/object_cleanup_claim_test.go)
- [server/internal/service/runtime_health_gate_test.go](server/internal/service/runtime_health_gate_test.go)
- [server/pkg/db/generated/channel.sql.go](server/pkg/db/generated/channel.sql.go)
- [server/pkg/db/generated/source_context.sql.go](server/pkg/db/generated/source_context.sql.go)
- [server/pkg/db/queries/channel.sql](server/pkg/db/queries/channel.sql)
- [server/pkg/db/queries/source_context.sql](server/pkg/db/queries/source_context.sql)

</details>



## Purpose and Scope

This page provides a high-level overview of external integrations in Multica, spanning real-time chat channels (Lark/Feishu, Slack, WeCom, DingTalk, and Telegram) and developer platforms like GitHub. These integrations bridge external communications and version control workflows with Multica's AI-native project management engine.

Because this is a parent page, it summarizes core architecture and high-level workflows. Detailed implementations, setup guides, and internal mechanics are documented in the child pages:
- [Channel Engine Architecture](#16.1)
- [Platform-Specific Integration Setup](#16.2)
- [GitHub Integration](#16.3)

Sources:
- `server/internal/integrations/channel/engine/router.go:35-60`()
- `server/internal/handler/github.go:56-139`()

---

## Chat Channel Architecture and Engine

Multica uses a channel-agnostic **Channel Engine** (`server/internal/integrations/channel/engine/`) to ingest and process messages from external messaging platforms. The `engine.Supervisor` manages platform connection leases and WebSocket lifecycles [server/internal/integrations/channel/engine/supervisor.go:22-104](), while the `engine.Router` executes a standardized inbound pipeline: installation routing, deduplication, identity resolution, session binding, and task triggering [server/internal/integrations/channel/engine/router.go:35-59]().

The `engine.Router` is designed to be platform-agnostic. When a message arrives, a platform-specific `ResolverSet` is registered with the `Router` [server/internal/integrations/channel/engine/router.go:147-148](). This `ResolverSet` handles the translation of platform payloads into a `channel.InboundMessage` and then routes it through a common pipeline [server/internal/integrations/channel/engine/router.go:21-30](). This design ensures that adding new platforms only requires implementing a new `ResolverSet` rather than modifying the core `Router` logic [server/internal/integrations/channel/engine/router.go:32-35]().

### Natural Language to Code Mapping: Chat Inbound Flow

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserMsg["Chat Message: '@Mika review MUL-123'"]
    end

    subgraph "External Platforms"
        Lark["Lark / Feishu"]
        Slack["Slack Socket Mode"]
        WeCom["WeCom / DingTalk"]
        DingTalk["DingTalk"]
        Telegram["Telegram"]
    end

    subgraph "Code Entity Space (Backend)"
        InboundMsg["channel.InboundMessage\nserver/internal/integrations/channel/message.go"]
        Supervisor["engine.Supervisor\nserver/internal/integrations/channel/engine/supervisor.go"]
        Router["engine.Router\nserver/internal/integrations/channel/engine/router.go"]
        ResolverSet["engine.ResolverSet\nserver/internal/integrations/channel/engine/resolvers.go"]
        SessionBinder["engine.SessionBinder\nserver/internal/integrations/channel/engine/resolvers.go"]
        ChatSession["engine.ChatSession\nserver/internal/integrations/channel/engine/session.go"]
        DBQueries["db.Queries\nserver/pkg/db/generated/channel.sql.go"]
    end

    UserMsg --> Lark
    UserMsg --> Slack
    UserMsg --> WeCom
    UserMsg --> DingTalk
    UserMsg --> Telegram
    
    Lark -- "Translates to" --> InboundMsg
    Slack -- "Translates to" --> InboundMsg
    WeCom -- "Translates to" --> InboundMsg
    DingTalk -- "Translates to" --> InboundMsg
    Telegram -- "Translates to" --> InboundMsg
    
    InboundMsg --> Supervisor
    Supervisor --> Router
    Router -- "Routes by channel.Type" --> ResolverSet
    ResolverSet -- "Uses" --> SessionBinder
    SessionBinder -- "Manages" --> ChatSession
    ChatSession -- "Persists via" --> DBQueries
```

Sources:
- `server/internal/integrations/channel/engine/router.go:35-60`()
- `server/internal/integrations/channel/engine/supervisor.go:22-104`()
- `server/internal/integrations/channel/engine/session.go:22-35`()
- `server/internal/integrations/channel/engine/router.go:21-35`()
- `server/internal/integrations/channel/engine/router.go:147-148`()
- `server/internal/integrations/channel/engine/resolvers.go:15-18`()

For deep dives into batching, debouncing, session continuity, and issue linking, see [Channel Engine Architecture](#16.1).

---

## Platform-Specific Integration Setup

Each chat platform implements platform adapters that map native events into normalized `channel.InboundMessage` structs. Supported platforms include:
- **Lark / Feishu**: Uses a `feishuInstallationResolver` to resolve installations [server/internal/integrations/lark/feishu_resolvers.go:70-92](), a `feishuIdentityResolver` for sender identity [server/internal/integrations/lark/feishu_resolvers.go:96-117](), and a `feishuDeduper` for deduplication [server/internal/integrations/lark/feishu_resolvers.go:121-153](). It also includes a registration service, WebSocket frame decoder, and outbound/outcome replier.
- **Slack**: Employs an `installationResolver` [server/internal/integrations/slack/resolvers.go:145-161](), `identityResolver` [server/internal/integrations/slack/resolvers.go:163-184](), and `deduper` [server/internal/integrations/slack/resolvers.go:186-217]() for its pipeline stages. It supports Socket Mode, slash commands, and media ingest.
- **WeCom**: Manages installations via `InstallationService` [server/internal/integrations/wecom/installation.go:52-123]() which handles secret encryption and credential probing. It includes a WebSocket sender and relay for outbound messages and media handling. The `RegisterWecomBYO` handler [server/internal/handler/wecom_web.go:127-182]() allows administrators to register a user-supplied WeCom smart-bot.
- **DingTalk**: Integrates with agent groups and provides connection labels [packages/views/agents/components/tabs/integrations-tab.tsx:21-25]().
- **Telegram**: Handles installations and provides a bind button [packages/views/agents/components/tabs/integrations-tab.tsx:29-30]().

Workspaces manage these connections and platform-specific settings through the UI settings panels, such as `IntegrationsTab` [packages/views/agents/components/tabs/integrations-tab.tsx:46-443]() for agents and `SlackTab` [packages/views/settings/components/slack-tab.tsx:50-596]() or `WecomTab` [packages/views/settings/components/wecom-tab.tsx:52-591]() for workspace settings.

For platform registration steps, credentials configuration, and UI tabs setup, see [Platform-Specific Integration Setup](#16.2).

Sources:
- `server/internal/integrations/lark/feishu_resolvers.go:47-66`()
- `server/internal/integrations/slack/resolvers.go:32-53`()
- `server/internal/integrations/lark/feishu_resolvers.go:70-92`()
- `server/internal/integrations/lark/feishu_resolvers.go:96-117`()
- `server/internal/integrations/lark/feishu_resolvers.go:121-153`()
- `server/internal/integrations/slack/resolvers.go:145-161`()
- `server/internal/integrations/slack/resolvers.go:163-184`()
- `server/internal/integrations/slack/resolvers.go:186-217`()
- `server/internal/integrations/wecom/installation.go:52-123`()
- `server/internal/handler/wecom_web.go:127-182`()
- `packages/views/agents/components/tabs/integrations-tab.tsx:21-25`()
- `packages/views/agents/components/tabs/integrations-tab.tsx:29-30`()
- `packages/views/agents/components/tabs/integrations-tab.tsx:46-444`()
- `packages/views/settings/components/slack-tab.tsx:50-597`()
- `packages/views/settings/components/wecom-tab.tsx:52-592`()

---

## GitHub Integration

The GitHub integration connects repositories to Multica workspaces via GitHub App webhooks and authenticated API snapshots (`server/internal/handler/github.go`) [server/internal/handler/github.go:56-139](). It automatically links pull requests to issues based on identifiers in branch names, titles, or closing keywords (e.g., `Closes MUL-123`) [server/internal/handler/github_test.go:85-154]().

### Natural Language to Code Mapping: GitHub PR Sync

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        CommitMsg["PR Title: 'MUL-123 Fix login redirect'"]
        CloseIntent["PR Body: 'Closes MUL-123'"]
    end

    subgraph "GitHub Webhook"
        WebhookEvt["github.WebhookHandler\nserver/internal/handler/github.go"]
    end

    subgraph "Code Entity Space (Backend)"
        PullReqDB["db.GithubPullRequest\nserver/pkg/db/generated/github.sql.go"]
        IssuePullRequestLink["db.IssuePullRequest\nserver/pkg/db/queries/github.sql"]
        GhSnapshotRefresh["ghsnapshot.Refresh\nserver/internal/service/ghsnapshot.go"]
        RepoConfig["db.VCSConfig\nserver/pkg/db/generated/vcs.sql.go"]
    end

    CommitMsg --> WebhookEvt
    CloseIntent --> WebhookEvt
    
    WebhookEvt -- "Parses & Stores" --> PullReqDB
    WebhookEvt -- "Links to" --> IssuePullRequestLink
    PullReqDB -- "Triggers" --> GhSnapshotRefresh
    RepoConfig -- "Configures" --> WebhookEvt
```

Sources:
- `server/internal/handler/github.go:65-139`()
- `server/pkg/db/queries/github.sql:82-162`()
- `server/internal/handler/github_test.go:85-154`()
- `server/pkg/db/generated/github.sql.go:1-3501`() (example of generated DB types)
- `server/pkg/db/generated/vcs.sql.go:1-3501`() (example of generated DB types)
- `server/internal/service/ghsnapshot.go:1-100`() (example of snapshot service)

For details on webhook handling, PR status mapping, auto-linking rules, and repository configurations, see [GitHub Integration](#16.3).

---

## Child Pages

- [Channel Engine Architecture](#16.1) — Details on `engine.Supervisor`, `engine.Router`, deduplication, message batching, and session continuity.
- [Platform-Specific Integration Setup](#16.2) — Setup guides for Lark, Slack, WeCom, DingTalk, Telegram, and frontend settings tabs.
- [GitHub Integration](#16.3) — In-depth guide on webhook processing, PR status syncing, CI rollup snapshots, and close-intent rules.

---

# Page: Channel Engine Architecture

# Channel Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/views/agents/components/tabs/integrations-tab.test.tsx](packages/views/agents/components/tabs/integrations-tab.test.tsx)
- [packages/views/agents/components/tabs/integrations-tab.tsx](packages/views/agents/components/tabs/integrations-tab.tsx)
- [packages/views/settings/components/slack-tab.tsx](packages/views/settings/components/slack-tab.tsx)
- [packages/views/settings/components/wecom-mark.tsx](packages/views/settings/components/wecom-mark.tsx)
- [packages/views/settings/components/wecom-tab.test.tsx](packages/views/settings/components/wecom-tab.test.tsx)
- [packages/views/settings/components/wecom-tab.tsx](packages/views/settings/components/wecom-tab.tsx)
- [server/internal/handler/wecom_web.go](server/internal/handler/wecom_web.go)
- [server/internal/handler/wecom_web_test.go](server/internal/handler/wecom_web_test.go)
- [server/internal/integrations/channel/engine/resolvers.go](server/internal/integrations/channel/engine/resolvers.go)
- [server/internal/integrations/channel/engine/router.go](server/internal/integrations/channel/engine/router.go)
- [server/internal/integrations/channel/engine/router_test.go](server/internal/integrations/channel/engine/router_test.go)
- [server/internal/integrations/channel/engine/session.go](server/internal/integrations/channel/engine/session.go)
- [server/internal/integrations/channel/engine/session_db_test.go](server/internal/integrations/channel/engine/session_db_test.go)
- [server/internal/integrations/channel/engine/session_test.go](server/internal/integrations/channel/engine/session_test.go)
- [server/internal/integrations/lark/feishu_resolvers.go](server/internal/integrations/lark/feishu_resolvers.go)
- [server/internal/integrations/lark/feishu_resolvers_test.go](server/internal/integrations/lark/feishu_resolvers_test.go)
- [server/internal/integrations/slack/resolvers.go](server/internal/integrations/slack/resolvers.go)
- [server/internal/integrations/wecom/installation.go](server/internal/integrations/wecom/installation.go)
- [server/internal/service/object_cleanup_claim_test.go](server/internal/service/object_cleanup_claim_test.go)
- [server/internal/service/runtime_health_gate_test.go](server/internal/service/runtime_health_gate_test.go)
- [server/pkg/db/generated/channel.sql.go](server/pkg/db/generated/channel.sql.go)
- [server/pkg/db/generated/source_context.sql.go](server/pkg/db/generated/source_context.sql.go)
- [server/pkg/db/queries/channel.sql](server/pkg/db/queries/channel.sql)
- [server/pkg/db/queries/source_context.sql](server/pkg/db/queries/source_context.sql)

</details>



The Channel Engine serves as the platform-agnostic middleware responsible for bridging external IM platforms (such as Lark/Feishu, Slack, WeCom, DingTalk, and Telegram) with the Multica AI agent system and issue tracking core.
Sources: [server/internal/integrations/channel/engine/router.go:21-30]()

---

## 1. Overview and Core Components

The architecture employs a **Supervisor-Router** design pattern. Platform-specific adapters normalize incoming webhooks and WebSocket frames into a standard inbound message schema (`channel.InboundMessage`), which is then processed by the shared routing engine.

### Key Types and Interfaces
*   `engine.Router`: Coordinates the core inbound pipeline, executing deduplication, security validation, session binding, and task dispatching [server/internal/integrations/channel/engine/router.go:35-59]().
*   `engine.ResolverSet`: An interface bundle implemented per platform to resolve installation records, workspace identifiers, and external user identities [server/internal/integrations/channel/engine/resolvers.go:15-18]().
*   `engine.ChatSession`: Manages the mapping between external chat threads and internal `chat_session` entities [server/internal/integrations/channel/engine/session.go:21-29]().

Title: Natural Language Space to Code Entity Space: Inbound Routing
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External IM Message"] --> B["Platform Webhook/WebSocket Adapter"]
    end
    subgraph "Code Entity Space"
        B -- "channel.InboundMessage" --> C["engine.Router.Handle()"]
        C -- "channel.Type" --> D["engine.ResolverSet"]
        D -- "ResolvedInstallation" --> E["db.ChannelInstallation"]
        C -- "messageID" --> F["engine.Deduper.Claim()"]
        C -- "sessionID" --> G["engine.SessionBinder.EnsureSession()"]
    end
```
Sources: [server/internal/integrations/channel/engine/router.go:35-59](), [server/internal/integrations/channel/engine/resolvers.go:15-18](), [server/internal/integrations/channel/engine/session.go:21-29]()

---

## 2. Inbound Message Pipeline and Deduplication

When a message arrives from an external platform adapter, it flows through a sequential pipeline in `engine.Router.Handle` [server/internal/integrations/channel/engine/router.go:189-250]():

1.  **Installation Resolution**: Maps external app identifiers (e.g., Slack `api_app_id` or Feishu `app_id`) to a tenant workspace via `ResolvedInstallation` [server/internal/integrations/lark/feishu_resolvers.go:72-92](). This step uses `GetChannelInstallationByAppID` [server/pkg/db/queries/channel.sql:88-99]() to find the `channel_installation` record.
2.  **Two-Phase Deduplication**: Uses a `Deduper` implementation to claim a unique `message_id` with a generated `claim_token`. The transaction is finalized (`Mark`) only after the message has safely landed in the database storage [server/internal/integrations/channel/engine/router_test.go:41-78](). This involves `ClaimLarkInboundDedup` and `MarkLarkInboundDedupProcessed` [server/internal/integrations/lark/feishu_resolvers.go:123-144]().
3.  **Identity Resolution**: Maps external user IDs to Multica users via `channel_user_binding` and verifies active workspace membership [server/internal/integrations/lark/feishu_resolvers.go:98-117](). This uses `GetLarkUserBindingByOpenID` and `IsWorkspaceMember` [server/internal/integrations/lark/feishu_resolvers.go:99-109]().

Sources: [server/internal/integrations/channel/engine/router.go:189-250](), [server/internal/integrations/channel/engine/router_test.go:41-78](), [server/internal/integrations/lark/feishu_resolvers.go:72-92](), [server/internal/integrations/lark/feishu_resolvers.go:98-117](), [server/internal/integrations/lark/feishu_resolvers.go:123-144](), [server/pkg/db/queries/channel.sql:88-99]()

---

## 3. Session Continuity and Issue Mapping

Multica maintains strict context continuity between external threaded conversations and internal agent sessions through dedicated database bindings.

| Entity | Purpose | Key Fields |
| :--- | :--- | :--- |
| `ChatSession` | Core agent conversation container | `id`, `workspace_id`, `agent_id`, `status` |
| `ChannelChatSessionBinding` | Maps external thread/chat to `chat_session` | `channel_chat_id`, `channel_type`, `chat_session_id`, `route_revision` |
| `ChannelUserBinding` | Links platform user identity to Multica user | `channel_user_id`, `multica_user_id`, `workspace_id` |

Session binding isolation rules vary by platform:
*   **Slack**: Isolated by `channel_id` for direct messages, and `channel_id:thread_ts` for threaded discussions [server/internal/integrations/slack/resolvers.go:86-102](). The `slackSessionRouting` function determines the `bindingKey` and `config` for a given message [server/internal/integrations/slack/resolvers.go:71-102]().
*   **Feishu/Lark**: Isolated by `chat_id` or `chat_id:thread_id` [server/internal/integrations/lark/feishu_resolvers.go:168-180](). The `larkSessionRouting` function (not shown in provided files, but implied by `feishuSessionBinder.StartSession` [server/internal/integrations/lark/feishu_resolvers.go:168-176]()) performs this logic.

The `engine.ChatSession` service provides methods like `EnsureSession` and `StartSession` to manage these bindings [server/internal/integrations/channel/engine/session.go:160-162](). `EnsureSession` creates or retrieves a `chat_session` and its `channel_chat_session_binding` [server/internal/integrations/channel/engine/session.go:200-202](). `StartSession` handles the creation of a new chat session, potentially retiring an old binding and creating a new one with an incremented `route_revision` [server/internal/integrations/channel/engine/session_db_test.go:135-175]().

Sources: [server/internal/integrations/channel/engine/session.go:21-29](), [server/internal/integrations/slack/resolvers.go:71-102](), [server/internal/integrations/slack/resolvers.go:86-102](), [server/internal/integrations/lark/feishu_resolvers.go:168-180](), [server/internal/integrations/channel/engine/session.go:160-162](), [server/internal/integrations/channel/engine/session.go:200-202](), [server/internal/integrations/channel/engine/session_db_test.go:135-175]()

---

## 4. Command Parsing, Debounce, and Media Ingestion

Incoming messages are inspected for explicit platform commands (such as `/issue`) via `ParseIssueCommand` [server/internal/integrations/channel/engine/router_test.go:147-153](). Standard chat text invokes the `pendingBatcher` to debounce high-frequency message streams into cohesive agent execution runs [server/internal/integrations/channel/engine/router.go:152-154](). The `EnableRunBatching` method initializes this batcher [server/internal/integrations/channel/engine/router.go:152-154]().

Media ingestion is handled by the `MediaResolver` interface [server/internal/integrations/channel/engine/resolvers.go:300-303](). The `Router` manages a media queue and concurrency limits for processing attachments [server/internal/integrations/channel/engine/router.go:48-54](). The `BindMedia` method in `SessionBinder` is responsible for linking resolved media to the `chat_message` and potentially the `issue` [server/internal/integrations/channel/engine/session.go:164-172]().

Title: Natural Language Space to Code Entity Space: Media & Execution Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Uploaded Image or File"] --> B["Media Webhook Payload"]
    end
    subgraph "Code Entity Space"
        B -- "channel.InboundMessage" --> C["engine.Router.Handle()"]
        C -- "AppendParams" --> D["engine.ChatSession.AppendUserMessage()"]
        D -- "db.ChatMessage" --> E["db.CreateChatMessage()"]
        C -- "MediaResolver.HasMedia()" --> F{Has Media?}
        F -- "Yes" --> G["Async Background Goroutine"]
        G -- "channelmedia.DownloadAndStore()" --> H["storage.UploadToStorage()"]
        H -- "BindMediaParams" --> I["engine.ChatSession.BindMediaRefs()"]
        I -- "db.Attachment" --> J["db.CreateAttachment()"]
        I -- "db.ChatMessage" --> K["db.LinkAttachmentsToChatMessage()"]
        C -- "IssueCommand" --> L["engine.IssueCreator.CreateIssue()"]
        C -- "No IssueCommand" --> M["engine.pendingBatcher.Add()"]
        M -- "Debounced" --> N["engine.TaskEnqueuer.EnqueueTask()"]
    end
```
Sources: [server/internal/integrations/channel/engine/router.go:67-71](), [server/internal/integrations/channel/engine/session.go:164-172](), [server/internal/integrations/channel/engine/router_test.go:147-153](), [server/internal/integrations/channel/engine/router.go:152-154](), [server/internal/integrations/channel/engine/resolvers.go:300-303](), [server/internal/integrations/channel/engine/router.go:48-54](), [server/internal/integrations/channel/engine/session.go:164-172]()

---

## 5. Outbound Replies and Event Bus Integration

Agent responses and lifecycle events are published internally through the `events.Bus` utilizing protocol constants like `protocol.EventChatDone` [server/pkg/protocol/events.go:75-87]().

*   **Subscribers**: Platform adapters (e.g., `wecom.Outbound` or Slack socket handlers) subscribe to completion events.
*   **Resolution**: Outbound handlers query `ChannelChatSessionBinding` to retrieve the correct `channel_chat_id`.
*   **Delivery Mode**:
    *   **Stateless**: Slack and Lark execute outbound REST API client requests.
    *   **Stateful**: WeCom utilizes local websocket connection registries (`sendersRegistry`) to push frames downstream.
*   **Replier Outcomes**: The `OutboundReplier` protocol maps internal engine states to actionable feedback outcomes, such as `OutcomeNeedsBinding`, `OutcomeAgentOffline`, and `OutcomeIssueUsage` [server/internal/integrations/channel/engine/resolvers.go:23-34]().
*   **Leases**: The `channel_reply_delivery` table and `AcquireChannelReplyDelivery` query [server/pkg/db/generated/channel.sql:14-36]() manage leases for reply delivery, ensuring only one process attempts to deliver a reply at a time and handling retries. Similarly, `channel_installation` uses `ws_lease_token` and `ws_lease_expires_at` for WebSocket connection leases, managed by `AcquireChannelWSLease` [server/pkg/db/generated/channel.sql:95-107]().

Sources: [server/pkg/protocol/events.go:75-87](), [server/internal/integrations/channel/engine/resolvers.go:23-34](), [server/pkg/db/generated/channel.sql:14-36](), [server/pkg/db/generated/channel.sql:95-107]()

---

# Page: Platform-Specific Integration Setup

# Platform-Specific Integration Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/components/issue/activity-row.tsx](apps/mobile/components/issue/activity-row.tsx)
- [apps/mobile/components/ui/priority-icon.tsx](apps/mobile/components/ui/priority-icon.tsx)
- [apps/mobile/components/ui/project-priority-icon.tsx](apps/mobile/components/ui/project-priority-icon.tsx)
- [apps/web/app/custom.css](apps/web/app/custom.css)
- [packages/core/issues/config/index.ts](packages/core/issues/config/index.ts)
- [packages/core/issues/config/priority.ts](packages/core/issues/config/priority.ts)
- [packages/core/issues/config/status.ts](packages/core/issues/config/status.ts)
- [packages/core/projects/config.ts](packages/core/projects/config.ts)
- [packages/core/types/dingtalk.ts](packages/core/types/dingtalk.ts)
- [packages/core/types/wecom.ts](packages/core/types/wecom.ts)
- [packages/core/workspace/hooks.test.tsx](packages/core/workspace/hooks.test.tsx)
- [packages/ui/components/ui/kbd.tsx](packages/ui/components/ui/kbd.tsx)
- [packages/ui/styles/tokens.css](packages/ui/styles/tokens.css)
- [packages/views/issues/components/issues-cold-load-loop.test.tsx](packages/views/issues/components/issues-cold-load-loop.test.tsx)
- [packages/views/issues/components/status-heading.tsx](packages/views/issues/components/status-heading.tsx)
- [packages/views/issues/components/use-drag-settle.test.tsx](packages/views/issues/components/use-drag-settle.test.tsx)
- [packages/views/issues/components/use-drag-settle.ts](packages/views/issues/components/use-drag-settle.ts)
- [packages/views/settings/components/dingtalk-tab.test.tsx](packages/views/settings/components/dingtalk-tab.test.tsx)
- [packages/views/settings/components/dingtalk-tab.tsx](packages/views/settings/components/dingtalk-tab.tsx)
- [server/cmd/server/wecom_dedup_wiring_test.go](server/cmd/server/wecom_dedup_wiring_test.go)
- [server/cmd/server/wecom_replier_wiring_test.go](server/cmd/server/wecom_replier_wiring_test.go)
- [server/internal/daemon/execenv/runtime_config_delivery_test.go](server/internal/daemon/execenv/runtime_config_delivery_test.go)
- [server/internal/daemon/worktree_finalize_failure_reason_test.go](server/internal/daemon/worktree_finalize_failure_reason_test.go)
- [server/internal/handler/chat_delete_cancel_broadcast_test.go](server/internal/handler/chat_delete_cancel_broadcast_test.go)
- [server/internal/handler/dingtalk.go](server/internal/handler/dingtalk.go)
- [server/internal/integrations/channel/engine/inline_id_marker_test.go](server/internal/integrations/channel/engine/inline_id_marker_test.go)
- [server/internal/integrations/channel/engine/regression_quoted_body_swallows_directive_test.go](server/internal/integrations/channel/engine/regression_quoted_body_swallows_directive_test.go)
- [server/internal/integrations/channel/issue_link.go](server/internal/integrations/channel/issue_link.go)
- [server/internal/integrations/channel/message.go](server/internal/integrations/channel/message.go)
- [server/internal/integrations/channel/reference_links.go](server/internal/integrations/channel/reference_links.go)
- [server/internal/integrations/channel/reference_links_test.go](server/internal/integrations/channel/reference_links_test.go)
- [server/internal/integrations/lark/client.go](server/internal/integrations/lark/client.go)
- [server/internal/integrations/lark/http_client.go](server/internal/integrations/lark/http_client.go)
- [server/internal/integrations/lark/http_client_listmessages_test.go](server/internal/integrations/lark/http_client_listmessages_test.go)
- [server/internal/integrations/lark/http_client_test.go](server/internal/integrations/lark/http_client_test.go)
- [server/internal/integrations/lark/http_client_tokenrefresh_test.go](server/internal/integrations/lark/http_client_tokenrefresh_test.go)
- [server/internal/integrations/lark/inbound_enricher.go](server/internal/integrations/lark/inbound_enricher.go)
- [server/internal/integrations/lark/inbound_enricher_recent_test.go](server/internal/integrations/lark/inbound_enricher_recent_test.go)
- [server/internal/integrations/lark/inbound_enricher_test.go](server/internal/integrations/lark/inbound_enricher_test.go)
- [server/internal/integrations/lark/outbound.go](server/internal/integrations/lark/outbound.go)
- [server/internal/integrations/lark/outbound_test.go](server/internal/integrations/lark/outbound_test.go)
- [server/internal/integrations/lark/outcome_replier.go](server/internal/integrations/lark/outcome_replier.go)
- [server/internal/integrations/lark/outcome_replier_test.go](server/internal/integrations/lark/outcome_replier_test.go)
- [server/internal/integrations/lark/reference_links.go](server/internal/integrations/lark/reference_links.go)
- [server/internal/integrations/lark/reference_links_test.go](server/internal/integrations/lark/reference_links_test.go)
- [server/internal/integrations/lark/typing_indicator.go](server/internal/integrations/lark/typing_indicator.go)
- [server/internal/integrations/lark/typing_indicator_test.go](server/internal/integrations/lark/typing_indicator_test.go)
- [server/internal/integrations/slack/typing_indicator.go](server/internal/integrations/slack/typing_indicator.go)
- [server/internal/integrations/slack/typing_indicator_archive_test.go](server/internal/integrations/slack/typing_indicator_archive_test.go)
- [server/internal/integrations/slack/typing_indicator_test.go](server/internal/integrations/slack/typing_indicator_test.go)
- [server/internal/integrations/wecom/attachment_revocation_db_test.go](server/internal/integrations/wecom/attachment_revocation_db_test.go)
- [server/internal/integrations/wecom/attachment_revocation_test.go](server/internal/integrations/wecom/attachment_revocation_test.go)
- [server/internal/integrations/wecom/dedupe_redis.go](server/internal/integrations/wecom/dedupe_redis.go)
- [server/internal/integrations/wecom/failure_origin_test.go](server/internal/integrations/wecom/failure_origin_test.go)
- [server/internal/integrations/wecom/helpers_test.go](server/internal/integrations/wecom/helpers_test.go)
- [server/internal/integrations/wecom/inbox_message.go](server/internal/integrations/wecom/inbox_message.go)
- [server/internal/integrations/wecom/inbox_message_test.go](server/internal/integrations/wecom/inbox_message_test.go)
- [server/internal/integrations/wecom/language_lint_test.go](server/internal/integrations/wecom/language_lint_test.go)
- [server/internal/integrations/wecom/locale_wiring_test.go](server/internal/integrations/wecom/locale_wiring_test.go)
- [server/internal/integrations/wecom/long_reply_test.go](server/internal/integrations/wecom/long_reply_test.go)
- [server/internal/integrations/wecom/media_upload.go](server/internal/integrations/wecom/media_upload.go)
- [server/internal/integrations/wecom/media_upload_test.go](server/internal/integrations/wecom/media_upload_test.go)
- [server/internal/integrations/wecom/outbound.go](server/internal/integrations/wecom/outbound.go)
- [server/internal/integrations/wecom/outbound_inbox_relay_db_test.go](server/internal/integrations/wecom/outbound_inbox_relay_db_test.go)
- [server/internal/integrations/wecom/outbound_inbox_wait_test.go](server/internal/integrations/wecom/outbound_inbox_wait_test.go)
- [server/internal/integrations/wecom/outbound_media.go](server/internal/integrations/wecom/outbound_media.go)
- [server/internal/integrations/wecom/outbound_media_test.go](server/internal/integrations/wecom/outbound_media_test.go)
- [server/internal/integrations/wecom/outbound_test.go](server/internal/integrations/wecom/outbound_test.go)
- [server/internal/integrations/wecom/outbound_two_replica_db_test.go](server/internal/integrations/wecom/outbound_two_replica_db_test.go)
- [server/internal/integrations/wecom/outbound_whitespace_test.go](server/internal/integrations/wecom/outbound_whitespace_test.go)
- [server/internal/integrations/wecom/quoted_marker_position_test.go](server/internal/integrations/wecom/quoted_marker_position_test.go)
- [server/internal/integrations/wecom/quoted_media_bind_db_test.go](server/internal/integrations/wecom/quoted_media_bind_db_test.go)
- [server/internal/integrations/wecom/quoted_media_test.go](server/internal/integrations/wecom/quoted_media_test.go)
- [server/internal/integrations/wecom/receipt_dedup_test.go](server/internal/integrations/wecom/receipt_dedup_test.go)
- [server/internal/integrations/wecom/regression_quoted_directive_test.go](server/internal/integrations/wecom/regression_quoted_directive_test.go)
- [server/internal/integrations/wecom/relay_ordering_db_test.go](server/internal/integrations/wecom/relay_ordering_db_test.go)
- [server/internal/integrations/wecom/relay_outbound.go](server/internal/integrations/wecom/relay_outbound.go)
- [server/internal/integrations/wecom/relay_outbound_attribution_test.go](server/internal/integrations/wecom/relay_outbound_attribution_test.go)
- [server/internal/integrations/wecom/relay_publish_state_test.go](server/internal/integrations/wecom/relay_publish_state_test.go)
- [server/internal/integrations/wecom/relay_relayed_send_test.go](server/internal/integrations/wecom/relay_relayed_send_test.go)
- [server/internal/integrations/wecom/relay_settle_budget_test.go](server/internal/integrations/wecom/relay_settle_budget_test.go)
- [server/internal/integrations/wecom/replier.go](server/internal/integrations/wecom/replier.go)
- [server/internal/integrations/wecom/replier_test.go](server/internal/integrations/wecom/replier_test.go)
- [server/internal/integrations/wecom/resolvers_test.go](server/internal/integrations/wecom/resolvers_test.go)
- [server/internal/integrations/wecom/send_verdict_test.go](server/internal/integrations/wecom/send_verdict_test.go)
- [server/internal/integrations/wecom/senders_registry.go](server/internal/integrations/wecom/senders_registry.go)
- [server/internal/integrations/wecom/senders_registry_test.go](server/internal/integrations/wecom/senders_registry_test.go)
- [server/internal/integrations/wecom/strings.go](server/internal/integrations/wecom/strings.go)
- [server/internal/integrations/wecom/trace_test.go](server/internal/integrations/wecom/trace_test.go)
- [server/internal/integrations/wecom/types.go](server/internal/integrations/wecom/types.go)
- [server/internal/integrations/wecom/typing_indicator.go](server/internal/integrations/wecom/typing_indicator.go)
- [server/internal/integrations/wecom/voice_test.go](server/internal/integrations/wecom/voice_test.go)
- [server/internal/integrations/wecom/wecom_channel.go](server/internal/integrations/wecom/wecom_channel.go)
- [server/internal/integrations/wecom/wecom_resolvers.go](server/internal/integrations/wecom/wecom_resolvers.go)
- [server/internal/integrations/wecom/ws_frame.go](server/internal/integrations/wecom/ws_frame.go)
- [server/internal/integrations/wecom/ws_frame_test.go](server/internal/integrations/wecom/ws_frame_test.go)
- [server/internal/integrations/wecom/ws_sender.go](server/internal/integrations/wecom/ws_sender.go)
- [server/internal/service/task_archive_cancel_test.go](server/internal/service/task_archive_cancel_test.go)
- [server/pkg/db/generated/dingtalk.sql.go](server/pkg/db/generated/dingtalk.sql.go)

</details>



This page documents the setup, data flow, architecture, and implementation details for Multica's supported chat platforms: Lark/Feishu, Slack, WeCom, DingTalk, and Telegram, alongside their corresponding workspace settings UI tabs. These integrations allow AI agents to act as first-class team members within external communication channels.

## Integration Architecture & Message Routing

External chat platforms interact with Multica via the unified channel engine supervisor and router. Inbound messages are normalized into channel-agnostic events, authenticated against workspace membership, and dispatched into the agent task queue.

### Chat-to-Agent Code Execution Flow

The following diagram bridges the natural language space to code entity space by mapping external platform transports directly to Go backend packages and functions.

**Chat-to-Code Entity Flow**
```mermaid
graph TD
    subgraph "External Platforms"
        UserMsg["User Message"]
    end

    subgraph "Go Backend (server/internal/integrations/)"
        LarkWS["lark.ws_connector"]
        WeComWS["wecom.wecomChannel"]
        SlackSocket["slack.slackChannel"]
        DingStream["dingtalk.inboundHandler"]
        TelegramPoll["telegram.botHandler"]
    end

    subgraph "Routing & Engine Layer"
        Router["engine.Router"]
        InboundHandler["channel.InboundHandler"]
    end

    subgraph "Task & Database Layer"
        TaskSvc["TaskService.EnqueueTaskForIssue"]
        ChannelSQL["db.UpsertChannelInstallation"]
    end

    UserMsg -->|WebSocket| LarkWS
    UserMsg -->|aibot WebSocket| WeComWS
    UserMsg -->|Socket Mode| SlackSocket
    DingStream -->|Stream Mode| Router
    TelegramPoll -->|Long Polling| Router

    LarkWS -->|RouteFrame| Router
    WeComWS -->|RouteFrame| Router
    SlackSocket -->|RouteEvent| Router
    Router -->|Dispatch| InboundHandler
    InboundHandler -->|CreateTask| TaskSvc
    InboundHandler -->|Query| ChannelSQL
```
Sources: [server/internal/integrations/channel/engine/router.go:1-20](), [server/pkg/db/queries/channel.sql:18-39]()

---

## Lark / Feishu

The Lark integration supports mainland Feishu and international Lark, providing device-flow installation, automated WS frame decoding, and conversational enrichment.

### Key Components & Data Flow
*   **RegistrationService**: Manages the `lark_installation` lifecycle, including the device-flow scan-to-bind sequence [server/internal/integrations/lark/registration_service.go:114-138]().
*   **WebSocket Frame Decoder**: Unmarshals raw binary/JSON frames from Lark into typed structs (`ws_frame_decoder.go`).
*   **Inbound Enricher**: Inlines surrounding group chat context, quoted messages, and recent thread history using a default window (`DefaultRecentContextSize` = 10) [server/internal/integrations/lark/inbound_enricher.go:37-60]().
*   **Outcome Replier**: Sends agent responses back to Lark. It implements fallback retry handling; for instance, if a thread reply fails due to group restrictions (Lark error `230071`), it falls back to the chat-level [server/internal/integrations/lark/outcome_replier_test.go:37-81]().

**Lark Registration & Dispatch Class Architecture**
```mermaid
classDiagram
    class RegistrationService {
        +RegistrationServiceConfig cfg
        +RegistrationClient client
        +APIClient api
        +ChannelStore queries
        +Begin(ctx) Session
    }
    class WSFrameDecoder {
        +Decode(frame []byte) Message
    }
    class OutcomeReplier {
        +SendInteractiveCard(ctx, p)
        +SendTextMessage(ctx, p)
    }

    RegistrationService --> APIClient : "calls GetBotInfo"
    WSFrameDecoder --> Router : "feeds inbound messages"
    OutcomeReplier --> APIClient : "delivers agent output"
```
Sources: [server/internal/integrations/lark/registration_service.go:114-138](), [server/internal/integrations/lark/outcome_replier_test.go:37-81]()

### Setup and Settings UI
Users configure Lark in **Settings → Integrations → Lark** (`packages/views/settings/components/lark-tab.tsx`).
*   **Bot Binding**: Installs are agent-scoped via a unique constraint `(workspace_id, agent_id, channel_type)` on `channel_installation` [server/pkg/db/queries/channel.sql:18-39]().
*   **Environment Variables**: Requires `MULTICA_LARK_SECRET_KEY` for encrypting application secrets at rest [packages/views/settings/components/lark-tab.tsx:116-117]().
*   **International Mode Control**: Managed via `LARK_INTL_CONNECT_ENABLED` [packages/views/settings/components/lark-tab.tsx:53-53]().

Sources: [packages/views/settings/components/lark-tab.tsx:53-117](), [server/pkg/db/queries/channel.sql:18-39]()

---

## Slack

Slack integration uses **Socket Mode**, removing the requirement for public ingress webhooks.

### Implementation Details
*   **Socket Mode Connection**: `slackChannel` establishes a WebSocket connection to Slack edge servers using App-level tokens (`xapp-`).
*   **Slash Commands**: Supports `/issue` for rapid issue creation, `/new` for starting session threads, and `/clear` to reset agent context. The manifest for these commands is provided in the documentation [apps/docs/content/docs/slack-bot-integration.mdx:34-43]().
*   **Media Ingestion**: Supports attachments up to 20 MiB, requiring the `files:read` OAuth scope [apps/docs/content/docs/slack-bot-integration.mdx:49-49]().
*   **Team-Keyed Install**: Slack installations use `UpsertChannelInstallationByAppID` in `channel.sql` where the Slack team ID (`config ->> 'app_id'`) uniquely maps to a single installation row per workspace [server/pkg/db/queries/channel.sql:61-74]().

### Setup and Settings UI
Configured in **Settings → Integrations → Slack** (`packages/views/settings/components/slack-tab.tsx`):
1.  **Bot User OAuth Token** (`xoxb-`): For API calls and message publishing [apps/docs/content/docs/slack-bot-integration.mdx:89-91]().
2.  **App-level Token** (`xapp-`): For Socket Mode connections (`connections:write`) [apps/docs/content/docs/slack-bot-integration.mdx:94-98]().

Sources: [server/pkg/db/queries/channel.sql:61-74](), [packages/views/settings/components/slack-tab.tsx:1-40](), [apps/docs/content/docs/slack-bot-integration.mdx:34-98]()

---

## WeCom (企业微信)

WeCom uses the **aibot (智能机器人)** smart-bot protocol over persistent WebSockets.

### Connection Logic & Relay
*   **WebSocket Sender**: WeCom allows exactly one active connection per bot. `wecom.Outbound` and `sendersRegistry` manage this singleton socket per server replica [server/internal/integrations/wecom/outbound.go:106-126](). The `wsSender` struct, defined in `ws_sender.go`, is responsible for managing the WebSocket connection and sending frames [server/internal/integrations/wecom/ws_sender.go:1-10]().
*   **Multi-Replica Relay**: Because events arrive asynchronously via `events.Bus`, a reply generated on a replica without the active socket uses `RelayOutbound` over Redis Streams to forward the frame to the lease-holding replica [server/internal/integrations/wecom/outbound.go:17-30](), [server/internal/integrations/wecom/relay_outbound.go:73-113](). The `RelayOutbound` mechanism ensures ordering of replies for a given installation [server/internal/integrations/wecom/relay_outbound.go:43-48]().
*   **WebSocket Frame Decoder**: The `ws_frame.go` file defines the wire format for WeCom aibot WebSockets, including commands like `aibot_msg_callback` for inbound messages and `aibot_send_msg` for outbound messages [server/internal/integrations/wecom/ws_frame.go:1-12]().
*   **Outbound Replier**: The `replier.go` file implements `engine.OutboundReplier` for WeCom, handling outcomes like `needs_binding`, `agent_offline`, `agent_archived`, and `issue_created` by sending text messages over the aibot WebSocket [server/internal/integrations/wecom/replier.go:1-10](). It ensures binding tokens are sent privately to the sender, not to group chats [server/internal/integrations/wecom/replier_test.go:1-9]().
*   **Media Ingest and Outbound**: WeCom performs speech recognition server-side; voice callbacks deliver transcripts directly [server/internal/integrations/wecom/ws_frame.go:96-98](). File and image attachments are decrypted using AES keys provided in the message body [server/internal/integrations/wecom/ws_frame.go:151-154](). For outbound media, the `outbound_media.go` file handles delivering agent-produced files, ensuring the text answer is sent first, and then files are sent as separate messages, respecting WeCom's size limits and `msgtype` validation [server/internal/integrations/wecom/outbound_media.go:1-26]().

**WeCom Outbound Message Flow**
```mermaid
graph TD
    subgraph "Replica A (Event Publisher)"
        EventBus[("events.Bus")]
        OutboundSubscriber[wecom.Outbound]
    end

    subgraph "Redis Stream"
        RelayPublisher[realtime.ShardedStreamRelay]
        RelayConsumer[realtime.ShardedStreamRelay]
    end

    subgraph "Replica B (WS Lease Holder)"
        RelayOutbound[wecom.RelayOutbound]
        WSSender[wecom.wsSender]
        WecomChannel[wecom.wecomChannel]
        WecomAPI[WeCom API]
    end

    EventBus -- "EventChatDone / EventInboxNew" --> OutboundSubscriber
    OutboundSubscriber -- "If off-lease" --> RelayPublisher
    RelayPublisher -- "Publish frame to Redis Stream" --> RelayConsumer
    RelayConsumer -- "DeliverWecomOutbound" --> RelayOutbound
    RelayOutbound -- "If on-lease" --> WSSender
    WSSender -- "Send aibot_send_msg / aibot_respond_msg" --> WecomChannel
    WecomChannel -- "WebSocket" --> WecomAPI
```
Sources: [server/internal/integrations/wecom/outbound.go:106-126](), [server/internal/integrations/wecom/ws_frame.go:96-154](), [server/internal/integrations/wecom/relay_outbound.go:73-113](), [server/internal/integrations/wecom/ws_sender.go:1-10](), [server/internal/integrations/wecom/replier.go:1-10](), [server/internal/integrations/wecom/replier_test.go:1-9](), [server/internal/integrations/wecom/outbound_media.go:1-26]()

---

## DingTalk & Telegram

### DingTalk
*   **Stream Mode**: Operates similarly to Slack's Socket Mode using the DingTalk Stream SDK, avoiding inbound webhooks.
*   **Group Routing**: Administrators can map specific DingTalk group chats to custom agents using `dingtalk_group_route` tables. Managed via `packages/views/agents/components/tabs/integrations-tab.tsx`.

Sources: [server/pkg/db/generated/dingtalk.sql.go:1-10](), [packages/views/agents/components/tabs/integrations-tab.tsx:21-25]()

### Telegram
*   **Bot API Integration**: Communicates via long-polling or webhook updates against the Telegram Bot API. The `telegram.botHandler` is responsible for processing incoming updates [server/internal/integrations/telegram/inbound.go:1-10]().
*   **Session Continuity**: Maps incoming Telegram `chat_id` and user IDs to Multica chat sessions and user bindings. The `recent_context.go` file manages the recent message context for Telegram chats [server/internal/integrations/telegram/recent_context.go:1-10]().
*   **Media Ingest**: The `media_ingest.go` file handles downloading and processing media attachments from Telegram messages [server/internal/integrations/telegram/media_ingest.go:1-10]().

Sources: [server/pkg/db/generated/dingtalk.sql.go:1-10](), [packages/views/agents/components/tabs/integrations-tab.tsx:21-25](), [server/internal/integrations/telegram/inbound.go:1-10](), [server/internal/integrations/telegram/recent_context.go:1-10](), [server/internal/integrations/telegram/media_ingest.go:1-10]()

---

## Settings UI Integration Tabs

Management of chat integrations spans workspace settings and agent configuration panes.

| UI Component File | Scope | Key Functions |
| :--- | :--- | :--- |
| `packages/views/settings/components/lark-tab.tsx` | Workspace | Lists installations, renders QR bind dialogs, handles disconnects [packages/views/settings/components/lark-tab.tsx:65-108]() |
| `packages/views/settings/components/slack-tab.tsx` | Workspace | Manages Slack tokens, scopes, and app credentials |
| `packages/views/settings/components/wecom-tab.tsx` | Workspace | Configures WeCom aibot parameters and corp IDs |
| `packages/views/settings/components/dingtalk-tab.tsx` | Workspace | Configures DingTalk bot parameters and corp IDs [packages/views/settings/components/dingtalk-tab.tsx:1-10]() |
| `packages/views/agents/components/tabs/integrations-tab.tsx` | Agent | Binds specific agents to Lark, Slack, WeCom, or DingTalk bots |

Sources: [packages/views/settings/components/lark-tab.tsx:65-108](), [server/pkg/db/queries/channel.sql:18-74](), [packages/views/settings/components/dingtalk-tab.tsx:1-10]()

---

# Page: GitHub Integration

# GitHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/github-integration.ja.mdx](apps/docs/content/docs/github-integration.ja.mdx)
- [apps/docs/content/docs/github-integration.ko.mdx](apps/docs/content/docs/github-integration.ko.mdx)
- [apps/docs/content/docs/github-integration.mdx](apps/docs/content/docs/github-integration.mdx)
- [apps/docs/content/docs/github-integration.zh.mdx](apps/docs/content/docs/github-integration.zh.mdx)
- [packages/core/github/pull-request-status.ts](packages/core/github/pull-request-status.ts)
- [packages/core/types/github.ts](packages/core/types/github.ts)
- [packages/views/issues/components/pull-request-list.test.tsx](packages/views/issues/components/pull-request-list.test.tsx)
- [packages/views/issues/components/pull-request-list.tsx](packages/views/issues/components/pull-request-list.tsx)
- [server/internal/handler/github.go](server/internal/handler/github.go)
- [server/internal/handler/github_test.go](server/internal/handler/github_test.go)
- [server/internal/handler/pr_auto_complete.go](server/internal/handler/pr_auto_complete.go)
- [server/pkg/db/generated/github.sql.go](server/pkg/db/generated/github.sql.go)
- [server/pkg/db/queries/github.sql](server/pkg/db/queries/github.sql)

</details>



## Purpose and Scope
This page documents the GitHub integration architecture within Multica. It covers inbound GitHub webhook ingestion, pull-request (PR) auto-linking rules, close-intent processing, pull-request list rendering and status mapping in the frontend, the `ghsnapshot` background/event-driven refresh pipeline, repository configuration, and documentation structures.

---

## 1. GitHub Webhook Handling and Routing

Multica receives GitHub events via a dedicated webhook endpoint routed through the Chi HTTP router [server/internal/handler/github.go:24](). Webhooks are authenticated using HMAC-SHA256 signatures supplied in the `X-Hub-Signature-256` header, validated against the configured `GITHUB_WEBHOOK_SECRET` [server/internal/handler/github.go:1760-1770]().

The webhook handler inspects the `X-GitHub-Event` header (e.g., `pull_request`, `check_suite`, `check_run`, `status`, `installation`) and fans out events to all Multica workspaces bound to the given GitHub `installation_id` [server/internal/handler/github.go:1772-1780]().

```go
// server/internal/handler/github.go
// Handles verification, parsing, and routing of GitHub webhook payloads.
```

- **Installation Events**: `installation.created`, `installation.deleted`, and `installation.suspend` manage workspace-to-installation bindings in the `github_installation` table [server/pkg/db/queries/github.sql:5](). The `handleInstallationEvent` function processes these [server/internal/handler/github.go:1800-1802]().
- **Pull Request Events**: `opened`, `synchronize`, `reopened`, `closed`, and `edited` trigger PR entity upserts and issue link resolution. The `handlePullRequestEvent` function processes these [server/internal/handler/github.go:1803-1805]().

Sources: [server/internal/handler/github.go:1](), [server/pkg/db/queries/github.sql:5]()

---

## 2. PR Linking and Close-Intent Rules

Multica automatically links pull requests to issues based on identifiers extracted from branch names, PR titles, and PR bodies.

### Identifier Extraction & Close Intents
- **Branch Names & Titles**: Parsed for any alphanumeric issue identifier matching the workspace prefix (e.g., `MUL-123`). Any match establishes a direct link [server/internal/handler/github_test.go:32](). The `extractIdentifiers` function is responsible for this [server/internal/handler/github.go:1659-1688]().
- **PR Bodies**: Bare mentions (e.g., "Related to MUL-123") do not link the PR. Only mentions immediately following closing keywords (`closes`, `fixed`, `resolved` and their inflections) establish a link with closing intent [server/internal/handler/github_test.go:85](). The `extractClosingIdentifiers` function handles this [server/internal/handler/github.go:1690-1719](). The `prClaimedIdentifiers` function combines these to get all identifiers linked by a PR [server/internal/handler/github.go:1721-1730]().

### Merge-to-Done Transition
When a pull request is merged, Multica evaluates whether the target issue should automatically transition to a configured status (default `Done`). This is managed by the `pr_auto_complete.go` logic. An issue transitions to the target status if:
1. Every linked PR is `Merged` [apps/docs/content/docs/github-integration.mdx:103]().
2. The issue is not `done` or `cancelled`, not in Triage, does not already have the target status, and has not been explicitly opted out of status changes [apps/docs/content/docs/github-integration.mdx:104]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["PR Body: 'Closes MUL-123'"] --> B["Branch: 'mul-123-fix'"]
    end
    subgraph "Code Entity Space"
      A --> C["extractClosingIdentifiers()"]
      B --> D["extractIdentifiers()"]
      C & D --> E["prClaimedIdentifiers()"]
      E --> F["UpsertGitHubPullRequest()"]
      F --> G["Check PR Auto-Complete Rules (pr_auto_complete.go)"]
      G --> H["UpdateIssueStatus(TargetStatus)"]
    end
```

Sources: [server/internal/handler/github_test.go:32](), [server/internal/handler/github_test.go:85](), [server/internal/handler/github.go:1659-1688](), [server/internal/handler/github.go:1690-1719](), [server/internal/handler/github.go:1721-1730](), [apps/docs/content/docs/github-integration.mdx:103-104]()

---

## 3. Pull-Request List UI and Status Mapping

The frontend renders linked pull requests within issue detail panels using the `PullRequestList` component [packages/views/issues/components/pull-request-list.tsx:46]().

### Status Mapping & Derivation
Pull request states (`open`, `draft`, `merged`, `closed`) are mapped to Lucide icons and Tailwind CSS classes [packages/views/issues/components/pull-request-list.tsx:63-71](). CI statuses and mergeability verdicts are derived via helper functions in `@multica/core/github/pull-request-status.ts`:
- **CI Statuses (`deriveChecksStatus`)**: Aggregates check runs into `failed`, `pending`, `passed`, `none` (no checks), or `unavailable` states [packages/core/github/pull-request-status.ts:59-93]().
- **Merge Status (`deriveMergeStatus`)**: Evaluates GitHub's `mergeable` and `merge_state_status` flags (e.g., `clean`, `dirty`, `blocked`, `behind`, `unstable`) [packages/core/github/pull-request-status.ts:126-138]().
- **Stale Snapshots**: If a snapshot is older than a threshold, the UI greys out CI/merge elements and indicates the snapshot age [packages/core/types/github.ts:142-143](). This is reflected in the `snapshot_stale` field of `GitHubPullRequest`.

```mermaid
graph TD
    subgraph "UI Component Layer"
      A["IssueDetail (Parent)"] --> B["PullRequestList"]
      B --> C["PullRequestRow"]
    end
    subgraph "Core Derivation Logic"
      C --> D["deriveChecksStatus()"]
      C --> E["deriveMergeStatus()"]
      C --> F["shouldShowPullRequestStats()"]
    end
    subgraph "Data Types"
      D & E & F --> G["GitHubPullRequest (from @multica/core/types)"]
    end
```

Sources: [packages/views/issues/components/pull-request-list.tsx:1](), [packages/views/issues/components/pull-request-list.test.tsx:1](), [packages/core/github/pull-request-status.ts:1](), [packages/core/types/github.ts:1](), [packages/views/issues/components/pull-request-list.tsx:63-71](), [packages/core/github/pull-request-status.ts:59-93](), [packages/core/github/pull-request-status.ts:126-138]()

---

## 4. GitHub API Snapshot (`ghsnapshot`) Refresh

To display accurate CI checks, commit statuses, and merge conflicts without relying solely on noisy webhooks, Multica runs an authenticated GraphQL/REST query pipeline (`ghsnapshot`).

```go
// server/internal/integrations/ghsnapshot/refresh.go
// Manages periodic and event-driven fetching of PR state snapshots.
```

When check suites, check runs, or PR synchronize events occur, `ghsnapshot.Refresh()` fetches an authenticated GitHub API snapshot using the GitHub App private key (`GITHUB_APP_PRIVATE_KEY`) [apps/docs/content/docs/github-integration.mdx:158](). The snapshot updates head SHAs, mergeable states, additions/deletions, and check-run rollups stored in `github_pull_request` and `github_pull_request_check_run` tables [server/pkg/db/queries/github.sql:137-161](). The `issuePullRequestRowToResponse` function in the handler checks if the `SnapshotHeadSha` matches the `HeadSha` to determine if the snapshot is current and available [server/internal/handler/github.go:1500-1506]().

```mermaid
graph TD
    subgraph "Event & Polling Trigger"
      A["Webhook Event (check_run / pull_request)"] --> B["ghsnapshot.Refresh()"]
    end
    subgraph "Data Fetch & Persistence"
      B --> C["GitHub GraphQL API"]
      C --> D["UpsertGitHubPullRequestSnapshot()"]
      D --> E["Update github_pull_request_check_run"]
    end
    subgraph "Frontend Display Logic"
      F["issuePullRequestRowToResponse()"] --> G["GitHubPullRequestResponse.SnapshotAvailable"]
    end
    C -- "GraphQL/REST" --> D
    D -- "DB write" --> "github_pull_request"
    D -- "DB write" --> "github_pull_request_check_run"
```

Sources: [server/internal/integrations/ghsnapshot/refresh.go:1](), [server/pkg/db/generated/github.sql.go:1](), [apps/docs/content/docs/github-integration.mdx:158](), [server/pkg/db/queries/github.sql:137-161](), [server/internal/handler/github.go:1500-1506]()

---

## 5. Repository Configuration and Documentation

Self-hosted deployments require configuring a custom GitHub App and setting environment variables to enable API snapshots and webhook validation [apps/docs/content/docs/github-integration.mdx:106]().

### Environment Variables
- `GITHUB_APP_SLUG`: The public URL slug of the GitHub App [apps/docs/content/docs/github-integration.mdx:173]().
- `GITHUB_WEBHOOK_SECRET`: Secret used to verify `X-Hub-Signature-256` signatures [apps/docs/content/docs/github-integration.mdx:174]().
- `GITHUB_APP_ID`: Numeric ID of the GitHub App [apps/docs/content/docs/github-integration.mdx:183]().
- `GITHUB_APP_PRIVATE_KEY`: PEM private key used to sign JWTs for GitHub API authentication [apps/docs/content/docs/github-integration.mdx:184]().

These environment variables are typically configured in the Helm chart's `values.yaml` or via Kubernetes secrets.

### Documentation Pages
Documentation content is maintained in multilingual MDX files under `apps/docs/content/docs/`:
- English: `apps/docs/content/docs/github-integration.mdx` [apps/docs/content/docs/github-integration.mdx:1]()
- Chinese: `apps/docs/content/docs/github-integration.zh.mdx` [apps/docs/content/docs/github-integration.zh.mdx:1]()
- Korean: `apps/docs/content/docs/github-integration.ko.mdx` [apps/docs/content/docs/github-integration.ko.mdx:1]()
- Japanese: `apps/docs/content/docs/github-integration.ja.mdx` [apps/docs/content/docs/github-integration.ja.mdx:1]()

Sources: [apps/docs/content/docs/github-integration.mdx:1](), [apps/docs/content/docs/github-integration.zh.mdx:1](), [apps/docs/content/docs/github-integration.ko.mdx:1](), [apps/docs/content/docs/github-integration.ja.mdx:1]()

---

# Page: Glossary

# Glossary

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
- [CLAUDE.md](CLAUDE.md)
- [CLI_INSTALL.md](CLI_INSTALL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/docs/public/images/docs/workspace-overview.webp](apps/docs/public/images/docs/workspace-overview.webp)
- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [docker-compose.selfhost.build.yml](docker-compose.selfhost.build.yml)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/tsconfig.json](packages/ui/tsconfig.json)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [scripts/check.sh](scripts/check.sh)
- [scripts/check.test.sh](scripts/check.test.sh)
- [scripts/dev.sh](scripts/dev.sh)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



This page defines the core technical terms, domain concepts, abbreviations, and architectural components used throughout the Multica codebase. It serves as a reference for onboarding engineers to understand the mapping between abstract system concepts and concrete code entities, linking natural language domain models to exact structs, handlers, and service methods.

---

## Core Domain Entities

The following terms represent the primary data models and business objects in the system.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Actor** | A polymorphic reference to either a `User` (human) or an `Agent` (AI). Used for assignees, creators, and comment authors. | [server/pkg/db/generated/models.go:174-196]() |
| **Agent** | An AI-powered teammate configured with specific instructions, tools, MCP configurations, and skills. | [server/internal/handler/agent.go:49-136]() |
| **Issue** | The primary unit of work (task), containing status, priority, custom properties, and an assignee. | [server/pkg/db/generated/models.go:174-196]() |
| **Skill** | A reusable set of instructions and files injected into an Agent's execution environment. | [server/internal/handler/agent.go:128-128]() |
| **Workspace** | A multi-tenant container for issues, agents, projects, and members, providing data isolation. | [server/internal/handler/daemon.go:178-178]() |
| **Project** | A collection of issues used to organize work at a higher level, linking local directories and GitHub repos. | [server/pkg/db/generated/models.go:239-251]() |
| **Runtime** | A compute environment (local machine daemon or cloud node) capable of executing agent tasks. | [server/internal/daemon/daemon.go:42-52]() |
| **Squad** | A grouping of agents and humans under a leader agent for stable task routing and evaluations. | [packages/core/api/client.ts:216-217]() |
| **Autopilot** | Scheduled or webhook-triggered agent runs for recurring tasks like standups, audits, or issue generation. | [packages/core/api/client.ts:154-155]() |

**Sources:** [server/internal/handler/agent.go:49-136](), [server/pkg/db/generated/models.go:174-251](), [server/internal/handler/daemon.go:178-186](), [server/internal/daemon/daemon.go:42-52](), [packages/core/api/client.ts:154-217]().

---

## Agent System & Task Execution

These terms describe how AI agents interact with the system, claim work, and execute tasks on local or remote runtimes.

### Daemon, Runtime, and Prepare Lease
*   **Daemon**: A local background process (`multica daemon`) that connects the developer's machine to the Multica server via WebSockets and REST APIs, polling or receiving push hints for queued tasks [server/internal/daemon/daemon.go:1-40]().
*   **Runtime**: A registered instance of an agent provider (such as Claude Code, Codex, or OpenClaw) hosted by a daemon [server/internal/handler/daemon.go:92-111]().
*   **Prepare Lease**: A temporal reservation (`prepare_lease_expires_at`) assigned to a task when a daemon claims it, ensuring that task preparation timeouts or stalled network handshakes do not permanently lock out execution [server/pkg/db/generated/agent.sql.go:35-80](). The lease duration is defined by `taskPrepareLeaseRefresh` and `taskPrepareLeaseTimeout` [server/internal/daemon/daemon.go:147-149]().

### Execution Environment and Meta Skills
*   **Execution Environment (ExecEnv)**: An isolated temporary directory where the daemon clones or worktrees the repository, injecting runtime configuration files and environment variables. The root directory is resolved by `execenv.ResolveRootDir` [server/internal/daemon/execenv/execenv_test.go:77-78]() and prepared by `execenv.Prepare` [server/internal/daemon/execenv/execenv_test.go:107-115]().
*   **Meta Skill (CLAUDE.md / AGENTS.md)**: An auto-managed markdown file injected into the workdir (`execenv.InjectRuntimeConfig`) that teaches the agent about available `multica` CLI commands, task context, and reply protocols [server/internal/daemon/execenv/runtime_config.go:161-166](). The content is delimited by `runtimeMarkerBegin` and `runtimeMarkerEnd` [server/internal/daemon/execenv/runtime_config.go:32-33]().
*   **Task Kind / Review Gate**: Tasks carry execution metadata and status. A **Review Gate** represents the stage where an agent hands work back for human verification rather than merging directly into main. The `TaskKind` enum defines different types of tasks [server/pkg/protocol/messages.go:100-107]().

**Sources:** [server/internal/daemon/daemon.go:1-40](), [server/internal/handler/daemon.go:92-111](), [server/pkg/db/generated/agent.sql.go:35-80](), [server/internal/daemon/execenv/execenv_test.go:77-78](), [server/internal/daemon/execenv/execenv_test.go:107-115](), [server/internal/daemon/execenv/runtime_config.go:161-166](), [server/internal/daemon/execenv/runtime_config.go:32-33](), [server/pkg/protocol/messages.go:100-107](), [server/internal/daemon/daemon.go:147-149]().

---

## Plugins and External Integrations

### Channel Installations and Plugin Contributions
*   **Channel Installation**: A bridge connecting third-party chat platforms (such as Lark, Slack, WeCom, DingTalk, or Telegram) to workspace issues and agent sessions via inbound webhooks or socket modes. Handled by the `channel.Engine` and various integration handlers [server/cmd/server/router.go:32-39]().
*   **Plugin Contribution**: Extension definitions declared via `multica.plugin.json` manifests, providing UI surfaces, Action APIs, and Model Context Protocol (MCP) tools verified with Ed25519 signatures. The `PluginInstallation` type represents an installed plugin [packages/core/api/client.ts:172-172](). Plugin actions are routed via `registerPluginActionRoutes` [server/cmd/server/router.go:106-116]().

**Sources:** [server/cmd/server/router.go:32-39](), [packages/core/api/client.ts:172-172](), [server/cmd/server/router.go:106-116]().

---

## Architectural Diagrams

### Code Entity Mapping: Natural Language to Go Structs
This diagram associates high-level domain concepts with their concrete Go backend representations in `db` and handler packages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User[""User / Human Member""]
        Agent[""AI Agent Teammate""]
        Issue[""Issue / Task Item""]
        Daemon[""Local Daemon""]
        Runtime[""Agent Runtime""]
    end

    subgraph "CodeEntitySpace"
        DB_User[""db.User (server/pkg/db/generated/models.go)""]
        DB_Agent[""db.Agent / handler.AgentResponse (server/internal/handler/agent.go)""]
        DB_Issue[""db.Issue (server/pkg/db/generated/models.go)""]
        DB_AgentTaskQueue[""db.AgentTaskQueue (server/pkg/db/generated/models.go)""]
        Daemon_Struct[""daemon.Daemon (server/internal/daemon/daemon.go)""]
        DB_AgentRuntime[""db.AgentRuntime (server/pkg/db/generated/models.go)""]
    end

    User --> DB_User
    Agent --> DB_Agent
    Issue --> DB_Issue
    Issue --> DB_AgentTaskQueue
    Daemon --> Daemon_Struct
    Runtime --> DB_AgentRuntime

    DB_Agent -- "executes on" --> DB_AgentRuntime
    DB_AgentTaskQueue -- "managed by" --> Daemon_Struct
    DB_AgentRuntime -- "polled by" --> Daemon_Struct
```
**Sources:** [server/internal/handler/agent.go:49-136](), [server/pkg/db/generated/models.go:174-196](), [server/internal/daemon/daemon.go:1-40](), [server/pkg/db/generated/models.go:26-26]()

### Code Entity Mapping: Task Execution Flow
This diagram maps task lifecycle events from natural language triggers to service operations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Assign[""Assign Issue to Agent""]
        Claim[""Daemon Claims Work""]
        Execute[""Run Agent CLI in ExecEnv""]
        Review[""Human Review Gate""]
    end

    subgraph "CodeEntitySpace"
        Enqueue[""TaskService.EnqueueTaskForIssue (server/internal/service/task.go)""]
        ClaimAPI[""handler.ClaimAgentTask (server/internal/handler/daemon.go)""]
        PrepareEnv[""execenv.Prepare (server/internal/daemon/execenv/execenv.go)""]
        Complete[""TaskService.CompleteTask (server/internal/service/task.go)""]
    end

    Assign --> Enqueue
    Claim --> ClaimAPI
    Execute --> PrepareEnv
    Review --> Complete
```
**Sources:** [server/internal/service/task.go:39-121](), [server/internal/handler/daemon.go:114-166](), [server/internal/daemon/execenv/execenv.go:1-50]()

### Data Flow: Daemon Task Claiming and Execution
This sequence diagram illustrates how a local daemon communicates with the backend to claim, prepare, and execute a task.

```mermaid
sequenceDiagram
    participant D as "Daemon (daemon.go)"
    participant H as "Handler (handler/daemon.go)"
    participant TS as "TaskService (service/task.go)"
    participant DB as "PostgreSQL (agent.sql.go)"
    participant EE as "ExecEnv (execenv.go)"

    D->>H: "POST /api/daemon/runtimes/{id}/tasks/claim"
    H->>TS: "ClaimTask()"
    TS->>DB: "SELECT ... FOR UPDATE SKIP LOCKED (GetClaimableTask)"
    DB-->>TS: "db.AgentTaskQueue"
    TS-->>H: "Task Response"
    H-->>D: "JSON Task Payload"
    D->>EE: "execenv.Prepare() (Setup workdir & CLAUDE.md)"
    EE-->>D: "Isolated Environment Ready"
    D->>H: "POST /api/daemon/tasks/{id}/start"
    H->>TS: "Mark Task Running (StartTask)"
    TS->>DB: "UPDATE agent_task_queue SET status='running'"
```
**Sources:** [server/internal/daemon/daemon.go:1-150](), [server/internal/handler/daemon.go:114-166](), [server/internal/service/task.go:39-121](), [server/pkg/db/generated/agent.sql.go:14-113]()

---

## Abbreviations

| Abbreviation | Full Term | Context | Code Pointer |
|:---|:---|:---|:---|
| **PAT** | Personal Access Token | User-generated tokens for CLI and API authentication. | [server/internal/handler/daemon.go:70-77]() |
| **MDT** | Multica Daemon Token | Prefix (`mdt_`) for persistent daemon authentication. | [server/internal/handler/daemon.go:62-63]() |
| **MAT** | Multica Agent Token | Prefix (`mat_`) for task-scoped agent execution tokens. | [server/internal/daemon/types.go:10-10]() |
| **WS** | WebSocket | Real-time communication protocol used by `realtime.Hub`. | [server/internal/service/task.go:41-43]() |
| **CLI** | Command Line Interface | The `multica` binary used by human developers and daemon subprocesses. | [README.md:107-107]() |
| **MCP** | Model Context Protocol | Standard protocol for exposing tools and resources to AI agents. | [server/internal/service/task.go:62-73]() |

**Sources:** [server/internal/handler/daemon.go:62-77](), [server/internal/daemon/types.go:10-10](), [server/internal/service/task.go:41-73](), [README.md:107-107]()