<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)
- [scripts/install.sh](scripts/install.sh)

</details>



This page provides an initial setup overview for OneCLI, covering deployment options, prerequisites, core environment configuration, and verification paths. It serves as a high-level guide before diving into specific operational modes.

For detailed setup guides, see the child pages:
- For containerized deployments, see [Docker Quick Start](#2.1).
- For local source code work, see [Local Development Setup](#2.2).
- For configuration reference, see [Environment Configuration](#2.3).

---

## Installation Options Comparison

OneCLI supports two primary installation paths depending on your operational goals and environment.

| Aspect | Docker Deployment | Local Development |
|--------|------------------|-------------------|
| **Setup Time** | ~2 minutes (single command) | ~10 minutes (toolchain install) |
| **Prerequisites** | Docker & Docker Compose | Node.js 22+, pnpm 9, Rust |
| **Database** | PostgreSQL 18 (Alpine) | Local PostgreSQL instance |
| **Secret Management** | Auto-generated via `install.sh` [scripts/install.sh:134-144]() | Auto-generated via `pnpm dev` |
| **Port Configuration** | 10254 (Web), 10255 (Gateway), 10256 (API) [docker/docker-compose.yml:79-126]() | 10254 (Web), 10255 (Gateway), 10256 (API) |
| **Hosted Agents** | Included (Runner service profile) [docker/docker-compose.yml:4-9]() | Optional (Requires Docker socket) |
| **Best For** | Production, testing, self-hosting | Contributing, debugging, feature development |

**Docker Deployment** uses a split-service compose topology defined in `docker/docker-compose.yml` [docker/docker-compose.yml:11-139](), separating the Next.js dashboard (`web`), the Hono-based `api` control plane [docker/docker-compose.yml:62](), and the Rust `gateway` proxy [docker/docker-compose.yml:153]().

**Local Development** uses a `pnpm` workspace [turbo.json:1-3]() managed via `mise`. The development runner coordinates local processes and provisions required secrets into `.env` files automatically [.env.example:3-8]().

Sources: [docker/docker-compose.yml:1-160](), [.env.example:1-47](), [scripts/install.sh:45-47]()

---

## Installation Prerequisites

### Docker Path Requirements

```mermaid
graph TD
    subgraph "Host System"
        Docker["Docker Engine & Compose"]
        Net["ONECLI_BIND_HOST"]
    end

    subgraph "onecli-stack [docker-compose.yml]"
        API["onecli-api (Node)"]
        Web["onecli-web (Next.js)"]
        GW["onecli-gateway (Rust)"]
        PG["postgres:18-alpine"]
        RNR["onecli-runner (Rust)"]
    end

    Docker -->|"orchestrates"| onecli_stack
    Net -->|"binds ports"| Web
    Net -->|"binds ports"| GW
    Net -->|"binds ports"| API
```

- **Docker Engine**: Required to execute service containers. The installation script inspects the host Docker GID configuration to ensure unprivileged runners can spawn sandboxes [scripts/install.sh:174-181]().
- **Published Ports**: Default host bindings map ports `10254` (Web), `10255` (Gateway), `10256` (API), and `5432` (PostgreSQL) [docker/docker-compose.yml:24-79]().
- **Data Persistence**: Database files reside in the `pgdata` Docker volume [docker/docker-compose.yml:21-22]().

### Local Development Path Requirements

- **Node.js & pnpm**: Required for managing monorepo packages under `apps/` and `packages/` [turbo.json:184-189]().
- **Rust Toolchain**: Required for compiling the `@onecli/gateway` service workspace [turbo.json:190-193]().
- **Database**: A running PostgreSQL instance configured via `DATABASE_URL` [.env.example:14-15](), which can be initialized via `docker compose` helpers [docker/docker-compose.yml:12-32]().

Sources: [docker/docker-compose.yml:11-159](), [scripts/install.sh:174-181](), [.env.example:1-15]()

---

## Setup Decision Tree

This diagram outlines the path selection and execution flow for setting up OneCLI.

```mermaid
graph TD
    Start["GettingStarted"]
    
    Choice{"Installation Goal?"}
    Start --> Choice
    
    Choice -->|"Quick Testing<br/>Self-Hosting"| Docker["Docker Install Script"]
    Choice -->|"Development<br/>Contributing"| Local["Local Development"]
    
    Docker --> Script["curl -fsSL onecli.sh/install | sh"]
    Script --> Provision["scripts/install.sh"]
    Provision --> Up["docker compose up -d"]
    
    Local --> Clone["git clone onecli/onecli"]
    Clone --> PNPMInstall["pnpm install"]
    PNPMInstall --> DevStart["pnpm dev"]
    DevStart --> Wizard["scripts/setup/wizard.mjs"]
    
    Up --> Access["Access localhost:10254"]
    Wizard --> Access
```

**Docker Path Execution:** The `scripts/install.sh` script fetches the correct compose profile [scripts/install.sh:55-76](), provisions required secrets such as `BETTER_AUTH_SECRET` and `SECRET_ENCRYPTION_KEY` [scripts/install.sh:134-144](), and starts the stack.

**Local Path Execution:** Running `pnpm dev` triggers the setup wizard [scripts/setup/wizard.mjs:1-6](), which checks for port conflicts [scripts/setup/wizard.mjs:68-83]() and populates `docker/.env`.

Sources: [scripts/install.sh:1-165](), [scripts/setup/wizard.mjs:1-180](), [.env.example:3-8]()

---

## Environment Configuration Overview

OneCLI reads centralized environment variables validated at startup via validation modules [packages/api/src/lib/public-origins.ts:1-33]().

| Variable | Purpose | Default / Logic |
|----------|---------|-----------------|
| `ONECLI_EXTERNAL_URL` | Canonical public URL | Derived from bind host or localhost [packages/api/src/lib/public-origins.ts:18-29]() |
| `SECRET_ENCRYPTION_KEY` | Encrypts stored secrets at rest | 32-byte base64 string [docker/docker-compose.yml:95]() |
| `BETTER_AUTH_SECRET` | Authentication session signing | Required string value [docker/docker-compose.yml:91]() |
| `GATEWAY_INTERNAL_SECRET` | Gateway-to-API inter-service token | Secures internal endpoints [docker/docker-compose.yml:97]() |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://onecli:onecli@postgres:5432/onecli` [docker/docker-compose.yml:81]() |

### Networking Modes
The system resolves its routing topology based on `ONECLI_EXTERNAL_URL` [packages/api/src/lib/public-origins.ts:1-15]():
- **Ports Mode**: When configured with `http`, services run on distinct host ports (`10254`, `10255`, `10256`) [packages/api/src/lib/public-origins.ts:8-10]().
- **Proxy Mode**: When configured with `https`, a single reverse-proxy origin routes `/v1`, `/auth`, and `/gw` paths [packages/api/src/lib/public-origins.ts:8-10]().

Sources: [docker/docker-compose.yml:80-139](), [packages/api/src/lib/public-origins.ts:1-138]()

---

## First-Run Verification

### Service Health
The self-hosted Docker architecture runs a one-shot `migrations` service that verifies and updates the schema before the `api` control plane starts [docker/docker-compose.yml:40-77](). The dashboard (`web`) and `gateway` depend on the `api` health check [docker/docker-compose.yml:60-62]().

### Next Steps & Child Pages
For deeper implementation details on initial setup procedures, refer to the child documentation:
- For containerized configurations and profiles, see [Docker Quick Start](#2.1).
- For monorepo workflows and running services locally, see [Local Development Setup](#2.2).
- For complete parameter reference and validation rules, see [Environment Configuration](#2.3).

Sources: [docker/docker-compose.yml:40-77](), [docs/self-hosting.md:1-153]()

---

