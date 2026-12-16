<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 1 Overview · fetched 2026-11-19 -->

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

