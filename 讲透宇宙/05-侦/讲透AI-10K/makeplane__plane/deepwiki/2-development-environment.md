<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · page 2 Development Environment · fetched 2026-11-19 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/api/tests/RUNNING_TESTS.md](apps/api/tests/RUNNING_TESTS.md)
- [docker-compose-local.yml](docker-compose-local.yml)
- [docker-compose-test.yml](docker-compose-test.yml)
- [docker-compose.yml](docker-compose.yml)

</details>



This section covers everything needed to run Plane locally for development, understand the build system, and contribute changes back to the project. It serves as the high-level entry point for developers working across the monorepo.

For production deployment configuration, see [Deployment and Infrastructure](#6). For details on the individual applications and shared packages, see [Core Applications and Services](#1.2) and [Shared Packages](#3).

---

## Overview

The Plane development environment splits responsibilities into two distinct execution tiers to optimize developer iteration speed:

1. **Backend Infrastructure** — PostgreSQL, Redis (Valkey), RabbitMQ, MinIO, the Django API server (`apps/api`), and background workers run in isolated containers via `docker-compose-local.yml` [docker-compose-local.yml:1-151](). Python dependencies are managed using `uv` [AGENTS.md:25-34]().
2. **Frontend Applications** — `apps/web`, `apps/admin`, `apps/space`, and `apps/live` run natively on the host using `pnpm dev` driven by the Turborepo task runner [CONTRIBUTING.md:73-77](), [AGENTS.md:5-11]().

This architecture allows frontend changes to benefit from hot-module reloading without requiring container rebuilds, while stateful backend services remain stable in Docker.

**Diagram: Development Startup Flow**

```mermaid
flowchart TD
  A["CloneRepo"] --> B["RunSetupScript[setup.sh]"]
  B --> C["StartDockerStack[docker-compose-local.yml]"]
  C --> D["StartFrontendDev[pnpm dev]"]
  D --> E["AccessAdmin[http://localhost:3001/god-mode/]"]
  D --> F["AccessWeb[http://localhost:3000]"]
```

Sources: [setup.sh:1-97](), [CONTRIBUTING.md:53-81](), [docker-compose-local.yml:1-151]()

---

## Prerequisites

| Requirement | Minimum Version / Spec | Notes |
|---|---|---|
| Docker Engine | Any recent stable | Must be running at setup time [CONTRIBUTING.md:39]() |
| Node.js | 20+ (LTS) | Required for frontend pnpm workspaces [CONTRIBUTING.md:40]() |
| Python | 3.12 + `uv` | Used by Django API server outside Docker [CONTRIBUTING.md:41](), [AGENTS.md:27]() |
| PostgreSQL | v14 (v15.7-alpine used) | Provided via `docker-compose-local.yml` [CONTRIBUTING.md:42](), [docker-compose-local.yml:52]() |
| Redis / Valkey | v6.2.7 (Valkey 7.2.11 used) | Provided via `docker-compose-local.yml` [CONTRIBUTING.md:43](), [docker-compose-local.yml:3]() |
| RAM | 12 GB Minimum | 8 GB may cause build or OOM failures during container init [CONTRIBUTING.md:44-45]() |

Sources: [CONTRIBUTING.md:38-46](), [docker-compose-local.yml:1-151]()

---

## Architecture and Code Entity Mapping

The local environment bridges native frontend asset building with containerized backend services, shared packages, and translation directories.

**Diagram: System Components to Code Entities**

```mermaid
graph TD
  subgraph "Backend Infrastructure [docker-compose-local.yml]"
    DB["plane-db: postgres:15.7-alpine"]
    Redis["plane-redis: valkey:7.2.11-alpine"]
    MQ["plane-mq: rabbitmq:3.13.6-management-alpine"]
    MinIO["plane-minio: pgsty/silo"]
    API["api: apps/api/Dockerfile.dev"]
  end
  subgraph "Frontend Monorepo Apps [turbo.json]"
    Web["apps/web"]
    Admin["apps/admin"]
    Space["apps/space"]
    Live["apps/live"]
  end
  subgraph "Shared Packages [packages/]"
    I18n["packages/i18n/src/locales/"]
    State["packages/shared-state"]
  end
  DB --> API
  Redis --> API
  MQ --> API
  MinIO --> API
  API --> Web
  API --> Admin
```

Sources: [docker-compose-local.yml:1-151](), [turbo.json:1-92](), [CONTRIBUTING.md:119-127]()

---

## Sub-topics and Child Pages

For detailed implementation guides, refer to the dedicated child pages:

- **[Local Development Setup](#2.1)** — Step-by-step instructions for initializing `.env` files via `setup.sh`, running `docker-compose-local.yml`, and executing database migrations.
- **[Build System and Task Orchestration](#2.2)** — Explanation of the Turborepo task graph (`turbo.json`), Vite/react-router configurations, `tsdown` builds, OxLint code checks, and `uv` backend package management.
- **[Contributing Guidelines](#2.3)** — Guidelines for opening issues following naming conventions, running tests (`apps/api/tests/RUNNING_TESTS.md`), using OxLint/oxfmt toolchains, and managing localizations under `packages/i18n/src/locales/` [CONTRIBUTING.md:18-127](), [AGENTS.md:8-22]().

Sources: [CONTRIBUTING.md:18-127](), [setup.sh:1-97](), [docker-compose-local.yml:1-151](), [turbo.json:1-92]()

---

