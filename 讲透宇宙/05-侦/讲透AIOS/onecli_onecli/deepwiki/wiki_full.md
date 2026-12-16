# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [assets/onecli-architecture-dark.svg](assets/onecli-architecture-dark.svg)
- [assets/onecli-architecture-light.svg](assets/onecli-architecture-light.svg)
- [assets/onecli-flow-dark.gif](assets/onecli-flow-dark.gif)
- [assets/onecli-flow-light.gif](assets/onecli-flow-light.gif)
- [assets/onecli-logo-dark.gif](assets/onecli-logo-dark.gif)
- [assets/onecli-logo-light.gif](assets/onecli-logo-light.gif)
- [package.json](package.json)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/src/index.ts](packages/db/src/index.ts)

</details>



This page provides a high-level introduction to OneCLI v2, a platform for running sandboxed AI agents as a team [README.md:40-42](). It combines a Rust credential-injection gateway [README.md:93-93](), Next.js web dashboard [README.md:91-91](), Hono API control plane [README.md:92-92](), and a hosted agent execution plane [README.md:83-84]() into a unified team-scale architecture.

For a detailed tour of the project layout, see [Repository Map](#1.1). For details on the dual-licensing model and enterprise boundaries, see [Editions and Open-Core Licensing](#1.2).

Sources: [README.md:40-43](), [README.md:83-93]()

## Purpose

OneCLI acts as a secure harness that provides agents with a sandboxed environment, managed identity, and a credential injection gateway [README.md:42-43](). Instead of hardcoding API keys into agent environments, developers store credentials once in OneCLI. The gateway injects them transparently into outbound requests, ensuring agents never see the actual secrets [README.md:42-43]().

**Key Value Propositions:**
*   **Security**: Agents work in isolated sandboxes; the gateway swaps placeholder keys for real credentials at request time, meaning keys never leave the platform [README.md:42-43]().
*   **Team Multiplayer**: Provision agents based on company identity (IdP), allowing everyone in a workspace to have their own sandboxed agent [README.md:63-64]().
*   **Human-in-the-Loop**: Deterministic approval cards in the dashboard or Slack for sensitive actions like sending emails or deleting tickets [README.md:66-66]().
*   **Durable Agents**: Agents possess persistent memory, skills, schedules, and a dedicated filesystem/shell [README.md:71-79]().

Sources: [README.md:42-43](), [README.md:63-67](), [README.md:71-79]()

## Core Architecture

OneCLI v2 uses a distributed, split-service architecture to support hosted agents and team-scale orchestration [CHANGELOG.md:57-57]().

### System Components Diagram

The following diagram maps natural language system roles to the exact code entities and application directories in the monorepo.

```mermaid
graph TB
    subgraph "Control_Plane" ["Control Plane"]
        Web["Web Dashboard apps/web"]
        API["API Server apps/api-server"]
        DB["Database packages/db"]
    end

    subgraph "Execution_Plane" ["Execution Plane"]
        Runner["Runner apps/runner"]
        Sandbox["Agent Sandbox"]
        Supervisor["Sandbox Supervisor apps/sandbox-supervisor"]
        Gateway["Rust Gateway apps/gateway"]
    end

    subgraph "Access_Layer" ["Access Layer"]
        SSH["SSH Terminator apps/ssh-terminator"]
        Slack["Channel Adapter apps/channel-adapter"]
    end

    Web -->|"Manage"| API
    API -->|"ORM"| DB
    Runner -->|"Polls"| API
    Runner -->|"Orchestrates"| Sandbox
    Sandbox -->|"Contains"| Supervisor
    Sandbox -->|"HTTPS Egress"| Gateway
    Gateway -->|"Verify Grants"| API
    Slack -->|"Mirror Chat"| API
    SSH -->|"Bridge Exec"| Sandbox
```
**Diagram: Component Interaction and Code Entities**

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Web Dashboard** | `apps/web` | Next.js interface for managing agents, memory, skills, and connections [README.md:91-91](). |
| **API Server** | `apps/api-server` | Control plane owning the database, conversation state, and work queue [README.md:92-92](). |
| **Rust Gateway** | `apps/gateway` | High-performance proxy that intercepts requests and injects credentials [README.md:93-93](). |
| **Runner** | `apps/runner` | Outbound-only daemon that manages the lifecycle (start/park/reap) of agent sandboxes [README.md:94-94](). |
| **Supervisor** | `apps/sandbox-supervisor` | Process running inside the sandbox implementing a vendor-neutral harness interface [README.md:95-95](). |
| **SSH Terminator** | `apps/ssh-terminator` | Handles SSH connections with short-lived certificates, bridging into sandboxes [README.md:96-96](). |
| **Channel Adapter** | `apps/channel-adapter` | Slack daemon managing one Slack app per agent [README.md:97-97](). |

Sources: [README.md:91-97](), [CHANGELOG.md:57-57]()

## Data Flow: Request Lifecycle

The primary function of the OneCLI Gateway is on-demand credential injection [README.md:78-78]().

```mermaid
sequenceDiagram
    participant Agent as "Agent Sandbox"
    participant Gateway as "Rust Gateway apps/gateway"
    participant API as "API Server apps/api-server"
    participant Vault as "Secret Store / External Vault"
    participant Remote as "External API e.g. GitHub"

    Agent->>Gateway: HTTPS Request Proxy-Auth: AgentToken
    Note over Gateway: MITM Interception
    Gateway->>API: Resolve Credentials Host: api.github.com
    API->>Vault: Fetch/Decrypt AES-256-GCM
    Vault-->>API: Decrypted Secret
    API-->>Gateway: Injection Config Header: Authorization
    Note over Gateway: Injects Bearer Secret
    Gateway->>Remote: Final Request
    Remote-->>Gateway: 200 OK
    Gateway-->>Agent: 200 OK
    Gateway->>API: Log Activity Event
```
**Diagram: Credential Resolution and Injection Flow**

1.  **MITM Interception**: The Rust gateway intercepts outbound traffic using MITM for HTTPS [README.md:93-93]().
2.  **Authentication**: Agents authenticate with the gateway using access tokens via `Proxy-Authorization` headers [README.md:93-93]().
3.  **Grants & Policy**: The gateway enforces **Agent Grants** (per-agent credential access) and unified **Policy Rules** [CHANGELOG.md:71-71](), [CHANGELOG.md:112-112]().
4.  **Injection**: Secrets are decrypted at request time and injected as headers, query parameters, or URL path segments [README.md:98-98](), [CHANGELOG.md:137-137]().

Sources: [README.md:93-98](), [CHANGELOG.md:71-71](), [CHANGELOG.md:112-112](), [CHANGELOG.md:137-137]()

## Key Concepts

### Secret Management
Secrets are encrypted at rest using **AES-256-GCM** via `SECRET_ENCRYPTION_KEY` [README.md:98-98]().
*   **Host/Path Patterns**: Secrets are matched to requests based on specific target URLs [README.md:98-98]().
*   **External Vaults**: Support for on-demand injection from Bitwarden or 1Password [README.md:78-78]().

### Agent Management & Grants
OneCLI uses a granular **Agent Grants** model that governs per-agent access [CHANGELOG.md:71-71]().
*   **Identity**: Agents are provisioned per person, integrated with company IdPs [README.md:63-64]().
*   **Isolation**: Every agent runs in a sandboxed environment with its own isolated filesystem [README.md:73-73]().

### Hosted Agent Infrastructure
The execution plane is designed for flexibility across local and cloud environments [README.md:81-81]().
*   **Outbound Runner**: The `apps/runner` holds no inbound ports and can run behind NAT, in VPCs, or on a laptop [README.md:81-81]().
*   **Pluggable Backend**: The `apps/ssh-terminator` uses a pluggable substrate to bridge into Docker or Kubernetes sandboxes [README.md:96-96]().

### Channels & Slack Integration
OneCLI provides chat-native interaction [README.md:79-79]().
*   **Channel Adapter**: Mirrors conversation state between the control plane and Slack [README.md:97-97]().
*   **Approval Cards**: Interactive cards allow humans to approve or deny specific agent actions directly within the chat thread [CHANGELOG.md:49-49]().

Sources: [README.md:63-81](), [README.md:96-98](), [CHANGELOG.md:49-49](), [CHANGELOG.md:71-71]()

---

## Child Pages

- **[Repository Map](#1.1)**: Detailed directory tour of `apps/`, `packages/`, `docker/`, and `scripts/`.
- **[Editions and Open-Core Licensing](#1.2)**: Cloud vs. on-premises editions, the Apache-2.0 / Enterprise dual license, and the automated `ee/` boundary enforcement tests.

---

# Page: Repository Map

# Repository Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/next.config.js](apps/web/next.config.js)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope
This document provides a comprehensive structural tour of the OneCLI monorepo. It details the workspace organization, application boundaries (`apps/`), shared domain packages (`packages/`), container infrastructure (`docker/`), automation scripts (`scripts/`), and documentation resources (`docs/`). This guide serves as a map for developers navigating the codebase to locate system components, control-plane routes, sandbox runtimes, and license boundaries.

---

## 1. Workspace Layout & Package Management
The OneCLI repository is managed as a pnpm workspace orchestrated via Turborepo [package.json:1-36](). The root configuration defines build tasks, test harnesses, linting pipelines, and dual-license boundaries combining Apache-2.0 open-source code with enterprise modules [package.json:1-43]().

```mermaid
graph TD
    Root["Root Monorepo (onecli)"] --> Apps["apps/ (Services & Daemons)"]
    Root --> Packages["packages/ (Domain Libraries)"]
    Root --> Docker["docker/ (Container Artifacts)"]
    Root --> Scripts["scripts/ (Automation & Setup)"]
    Root --> Docs["docs/ (Guides & Specifications)"]

    Apps --> Web["apps/web"]
    Apps --> ApiServer["apps/api-server"]
    Apps --> Gateway["apps/gateway"]
    Apps --> Runner["apps/runner"]
    Apps --> Supervisor["apps/sandbox-supervisor"]
    Apps --> SshTerm["apps/ssh-terminator"]
    Apps --> ChannelAdapter["apps/channel-adapter"]

    Packages --> ApiPkg["packages/api"]
    Packages --> DbPkg["packages/db"]
    Packages --> UiPkg["packages/ui"]
    Packages --> ProtocolPkg["packages/agent-protocol"]
    Packages --> ChannelsPkg["packages/channels"]
    Packages --> SshCertPkg["packages/ssh-cert"]
```
*Sources: [package.json:1-54](), [README.md:83-99]()*.

---

## 2. Applications (`apps/`)
The `apps/` directory houses independent deployable services, web frontends, and integration daemons. Each application leverages shared workspace packages to implement its business logic.

### Web Dashboard (`apps/web`)
The management interface built with Next.js (App Router), React, and Tailwind CSS [apps/web/package.json:1-70](). It handles agent creation, memory and skill management, OAuth connection flows, and billing interfaces [README.md:91](). It supports runtime selection between cloud and on-premise editions (`NEXT_PUBLIC_EDITION`) [apps/web/next.config.js:1-57]().

### API Control Plane (`apps/api-server`)
The centralized Hono-based HTTP server acting as the control plane [README.md:92](). It manages the database models, conversation state machines, and exposes APIs consumed by the web dashboard and CLI.

### Rust Gateway (`apps/gateway`)
A high-performance Rust service that acts as an outbound forward proxy [README.md:93](). It intercepts HTTPS traffic (via MITM certificate generation), matches host and path patterns against access rules, and dynamically injects secrets and OAuth credentials into outbound requests [README.md:98]().

### Runner (`apps/runner`)
An outbound-only daemon responsible for polling the control plane for due work, provisioning container sandboxes, and managing their lifecycles (start, park, reap) without exposing inbound listening ports [README.md:81, 94]().

### Sandbox Supervisor (`apps/sandbox-supervisor`)
An in-sandbox helper process speaking a vendor-neutral harness interface that coordinates agent turn execution, tool invocation, and process supervision [README.md:95]().

### SSH Terminator (`apps/ssh-terminator`)
The SSH front door service that terminates secure shell connections using short-lived certificates issued via `@onecli/ssh-cert` and bridges sessions directly into active sandboxes [README.md:96]().

### Channel Adapter (`apps/channel-adapter`)
A lightweight, database-less adapter daemon handling messaging platform protocols (such as Slack Socket Mode) to route inbound chats and interactive approval cards directly to specific agents [README.md:97]().

### End-to-End Test Suites (`apps/gateway-e2e`, `apps/hosted-e2e`)
Dedicated test packages containing integration and functional suites for validating gateway interception behavior and hosted agent lifecycles [pnpm-lock.yaml:115-185]().

*Sources: [README.md:83-99](), [apps/web/next.config.js:1-57](), [apps/web/package.json:1-70](), [pnpm-lock.yaml:115-185]()*.

---

## 3. Shared Packages (`packages/`)
Core domain logic, database schemas, and protocol definitions are modularized inside `packages/` to allow cross-application reuse.

```mermaid
graph LR
    ApiServer["apps/api-server"] --> ApiPkg["packages/api"]
    Web["apps/web"] --> ApiPkg
    Web --> UiPkg["packages/ui"]
    ApiPkg --> DbPkg["packages/db"]
    ApiPkg --> ProtocolPkg["packages/agent-protocol"]
    ApiPkg --> ChannelsPkg["packages/channels"]
    ApiPkg --> SshCertPkg["packages/ssh-cert"]
    
    subgraph "Code Entity Mapping"
    ApiPkg -->|"src/index.ts"| HonoApp["Hono Control Plane"]
    DbPkg -->|"src/index.ts"| PrismaClient["Prisma Client Instance"]
    ProtocolPkg -->|"Interface Definition"| Harness["Agent Harness Protocol"]
    end
```
*Sources: [packages/api/package.json:1-22](), [packages/db/src/index.ts:1-33]()*.

### API Package (`packages/api`)
Contains the comprehensive Hono route catalog, service layers, validation schemas, and enterprise extension modules (`src/ee/`) [packages/api/package.json:1-22](). It enforces license boundaries via automated verification suites [packages/api/src/licensing/ee-boundary.test.ts:1-30]().

### Database Package (`packages/db`)
Hosts the Prisma schema, database migrations, and database client initialization logic [packages/db/src/index.ts:1-33](). It handles database URL composition from individual environment variables (supporting containerized deployments) [packages/db/src/index.ts:3-11]() and caches Prisma instances during local development hot reloads [packages/db/src/index.ts:22-26]().

### UI Component System (`packages/ui`)
The shared design system library providing styled React primitives, layout containers, and interaction components used across the web dashboard [apps/web/package.json:1-26]().

### Agent Protocol (`packages/agent-protocol`)
Defines the standardized harness interface, runner wire protocols, turn events, and transport definitions used between the runner, supervisor, and control plane [README.md:95]().

### Channels Package (`packages/channels`)
Implements provider-neutral messaging channel abstractions, approval card formatting, and ingestion logic for chat platforms.

### SSH Certificate Package (`packages/ssh-cert`)
Manages short-lived cryptographic certificate authorities and signing logic for authenticating SSH connections through the `ssh-terminator` [README.md:96]().

*Sources: [packages/api/package.json:1-22](), [packages/db/src/index.ts:1-33](), [packages/api/src/licensing/ee-boundary.test.ts:1-30]()*.

---

## 4. Infrastructure, Tooling, and Support Directories
Beyond the application and package boundaries, the repository includes container definitions, setup scripts, and developer documentation.

### Container Artifacts (`docker/`)
Contains Dockerfiles and docker-compose configurations (such as `docker/docker-compose.dev.yml` and `docker/agent.Dockerfile`) utilized for local database bring-up and agent image builds [package.json:17-20]().

### Automation Scripts (`scripts/`)
Houses development helpers and setup automation scripts (e.g., `scripts/dev.mjs` and `scripts/setup/index.mjs`) that initialize environment variables, configure development databases, and manage monorepo task execution [package.json:6-7]().

### Documentation (`docs/`)
Maintains technical guides, developer handbooks, and specialized specifications (such as `docs/development.md` and `docs/vault-integration.md`) detailing vault pairing, local workflows, and architecture specifics [README.md:78, 109]().

*Sources: [package.json:6-20](), [README.md:78, 109]()*.

---

# Page: Editions and Open-Core Licensing

# Editions and Open-Core Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [apps/web/src/lib/env.ts](apps/web/src/lib/env.ts)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap](packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/licensing/ee-boundary.ts](packages/api/src/licensing/ee-boundary.ts)

</details>



## Purpose and Scope
This page details OneCLI's open-core licensing model, distinguishing between cloud-hosted and self-hosted (on-premise) editions, the separation of Apache-2.0 core components from OneCLI Enterprise License components under `ee/` directories, and the automated architecture tests that enforce code boundaries and dependency directions (`packages/api/src/licensing/ee-boundary.test.ts`) [packages/api/src/licensing/ee-boundary.test.ts:22-30]().

---

## 1. Cloud vs. On-Premise Editions
OneCLI is distributed in two operational editions governed by build-time flags and environment configuration:
* **Self-Hosted (On-Premise):** The default open-source edition. Covers all core monorepo packages and apps (`apps/web`, `apps/api-server`, `apps/gateway`, `apps/runner`, etc.) under the Apache-2.0 license. Self-hosters can run the full agent-team stack in production without commercial licensing [LICENSE-ENTERPRISE:22-24]().
* **Cloud-Hosted:** Includes enterprise and multi-tenant billing infrastructure, Single Sign-On (SSO/SCIM) integrations, advanced AWS Marketplace metering, and managed Redis event buses. These components reside within protected enterprise directories (`ee/`) governed by the OneCLI Enterprise License [LICENSE-ENTERPRISE:5-15]().

The web application and API control plane inspect build-time edition settings via centralized parsers (`parseEdition`) and capability helpers (`capabilitiesFor`, `CAPS`) [apps/web/src/lib/env.ts:16-42]().

```mermaid
graph TD
    sub5["Code_Entity_Space"]
    subgraph NaturalLanguageSpace ["Edition & Licensing Architecture"]
        A["On-Premise Build"] -->|Apache-2.0| B["Core Monorepo Apps & Packages"]
        C["Cloud / Enterprise Build"] -->|OneCLI Enterprise License| D["apps/web/src/ee/"]
        C -->|OneCLI Enterprise License| E["packages/api/src/ee/"]
        C -->|OneCLI Enterprise License| F["apps/gateway/crates/ee/"]
        B --> G["EDITION_INFO / parseEdition"]
        D --> H["CAPS / capabilitiesFor"]
    end
```
*Sources:* `apps/web/src/lib/env.ts`, `LICENSE-ENTERPRISE`, `packages/api/src/licensing/ee-boundary.ts`

---

## 2. Apache-2.0 and Enterprise Dual Licensing
OneCLI employs an open-core dual license model:
* **Apache License 2.0 (`LICENSE`):** Covers all standard source files, packages, and runner infrastructure. It permits perpetual, worldwide, non-exclusive, royalty-free copyright and patent licenses for use, modification, and distribution [LICENSE:67-71]().
* **OneCLI Enterprise License (`LICENSE-ENTERPRISE`):** Strictly governs the enterprise components located within designated paths [LICENSE-ENTERPRISE:5-6](). It permits evaluation, development, and internal non-production use for free, but requires a paid subscription for production deployment [LICENSE-ENTERPRISE:31-40]().

Every licensed directory includes an explicit notice file (`apps/web/src/ee/LICENSE`, `packages/api/src/ee/LICENSE`) pointing back to the root enterprise terms [apps/web/src/ee/LICENSE:1-15](), [packages/api/src/ee/LICENSE:1-15]().

---

## 3. The `ee/` Directory Boundaries
Enterprise code is physically isolated into three distinct directory roots (`LICENSED_ROOTS`) [packages/api/src/licensing/ee-boundary.ts:25-30]():

| Licensed Root Path | Component Type | Scope |
| :--- | :--- | :--- |
| `apps/web/src/ee/` | Next.js Dashboard / React | Enterprise settings, billing portals, SSO/SCIM admin panels, analytics |
| `packages/api/src/ee/` | Hono Control Plane / TypeScript | AWS Marketplace client, Redis state stores, Cognito identity hooks, billing meters |
| `apps/gateway/crates/ee/` | Rust Gateway Crate (`ee`) | KMS envelope crypto, budget enforcement, RBAC resolution, HA approval caches |

---

## 4. Automated `ee-boundary` Enforcement Test
To ensure that free self-hosted builds never accidentally bundle or depend on commercial enterprise features, OneCLI runs an automated test suite (`packages/api/src/licensing/ee-boundary.test.ts`) on every build and pre-push hook [packages/api/src/licensing/ee-boundary.test.ts:22-30]().

### Rule 1: Contents & Snapshot Pins
Only enterprise or hosted-platform code may reside under a `LICENSED_ROOT`. The exact set of files within these directories is pinned via a Vitest snapshot (`packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap`) [packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap:3-135](). Adding or removing a file forces a deliberate code review decision [packages/api/src/licensing/ee-boundary.ts:10-14]().

### Rule 2: Directionality & Seams
Shared open-source code may import other shared code, but **never** statically import code from `ee/` directories [packages/api/src/licensing/ee-boundary.ts:15-18](). The only exceptions are declared **Seams** (`SEAMS`) [packages/api/src/licensing/ee-boundary.ts:38-56]().

* **Permanent Seams (`permanent: true`):** Structural composition roots (such as `packages/api/src/edition-defaults.ts`, `packages/api/src/app.ts`, and the Rust gateway binary crate) that wire commercial implementations into the application at boot time [packages/api/src/licensing/ee-boundary.ts:58-106]().
* **Debt Seams (`permanent: false`):** Temporary free surfaces embedding enterprise controls. These are pinned with exact counts (`CROSSING_DEBT`), requiring debt reduction whenever a seam is refactored [packages/api/src/licensing/ee-boundary.ts:44-48]().

```mermaid
graph TD
    sub5["Code_Entity_Space"]
    subgraph NaturalLanguageSpace ["Seam Enforcement & Verification Flow"]
        A["gitFiles()"] --> B["ee-boundary.test.ts"]
        B -->|Check Source Files| C{Is Under Licensed Path?}
        C -->|Yes| D["Validate against Snapshot (Rule 1)"]
        C -->|No| E{Finds Static Imports to ee/?}
        E -->|Yes| F{Is declared in SEAMS?}
        F -->|No| G["Fail Test: Unauthorized Crossing"]
        F -->|Yes| H["Verify Seam count & CROSSING_DEBT (Rule 2)"]
        E -->|No| I["Pass File Check"]
    end
```
*Sources:* `packages/api/src/licensing/ee-boundary.test.ts`, `packages/api/src/licensing/ee-boundary.ts`

### Dynamic Seams and Licensed Mirrors
* **Dynamic Seams (`DYNAMIC_SEAMS`):** Dynamic imports (`import(".../ee/...")` or Next.js `next/dynamic`) carry no build-time static coupling but execute enterprise logic at runtime; every site is explicitly enumerated and checked [packages/api/src/licensing/ee-boundary.test.ts:132-160]().
* **Licensed Mirrors (`LICENSED_MIRRORS`):** Apache-licensed fallback implementations that mimic enterprise behavior when running in non-enterprise deployments. They require explicit header notices and automated verification [packages/api/src/licensing/ee-boundary.test.ts:162-166]().

---

# Page: Getting Started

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

# Page: Docker Quick Start

# Docker Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This page covers the technical implementation of running OneCLI using the containerized Docker stack via `scripts/install.sh` [scripts/install.sh:1-48]() and `docker/docker-compose.yml` [docker/docker-compose.yml:1-135](). It details environment detection, port bindings versus proxy routing modes, optional service profiles (`runner`, `channel-adapter`), persistent volume configuration, and health check dependencies.

Sources: [docker/docker-compose.yml:1-135](), [scripts/install.sh:1-48]()

---

## Quick Installation & Environment Bootstrap

The automated installation script (`scripts/install.sh`) handles environment probing, dependency checks, secret generation, and stack initialization [scripts/install.sh:45-48](). 

### Installation Script Workflow

```mermaid
graph TD
    Start["curl -fsSL https://onecli.sh/install | sh"] --> Detect["detect_bind_host()"]
    Detect --> CheckPort["port_in_use()"]
    CheckPort --> EnvGen["ensure_env_secret()"]
    EnvGen --> DockerCheck["detect_docker_gid()"]
    DockerCheck --> ComposeUp["docker compose up -d --wait"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language to Code Entity Space mapping for installation bootstrapping.*

When executed, `scripts/install.sh` invokes several key shell functions to configure the host environment:
1. **`detect_bind_host()`**: Probes the local environment (`Darwin`, WSL via `/proc/sys/fs/binfmt_misc/WSLInterop`, or Linux `docker0` bridge via `ip -4 addr show docker0`) to determine a safe loopback or bridge IP rather than exposing services globally on `0.0.0.0` [scripts/install.sh:80-120]().
2. **`port_in_use()`**: Validates network availability across default dashboard, API, and gateway ports using `lsof` or `ss` [scripts/install.sh:122-130]().
3. **`ensure_env_secret()`**: Idempotently provisions critical cryptographic material (`SECRET_ENCRYPTION_KEY`, `GATEWAY_INTERNAL_SECRET`, `BETTER_AUTH_SECRET`) into `$ENV_FILE` if missing [scripts/install.sh:134-144]().
4. **`detect_docker_gid()`**: Inspects `/var/run/docker.sock` via an ephemeral Alpine container to resolve the correct Docker socket group ID for unprivileged sandbox execution [scripts/install.sh:174-181]().

Sources: [scripts/install.sh:45-181]()

---

## Service Architecture & Composition

The OneCLI self-hosted architecture is structured as a multi-service Docker Compose stack (`docker/docker-compose.yml`), isolating the control plane, data store, MITM gateway, and web dashboard [docker/docker-compose.yml:3-11](). All services apply container hardening by dropping all Linux capabilities (`cap_drop: [ALL]`) and enforcing `no-new-privileges` [docker/docker-compose.yml:44-47](), [docker/docker-compose.yml:69-72]().

### Docker Compose Stack Dependency Graph

```mermaid
graph TB
    subgraph Container_Runtime["Docker Runtime Engine"]
        postgres["postgres:18-alpine<br/>[docker/docker-compose.yml:15]"]
        migrations["onecli-migrations<br/>[docker/docker-compose.yml:41]"]
        api["onecli-api<br/>[docker/docker-compose.yml:63]"]
        web["onecli-web<br/>[docker/docker-compose.yml]"]
        gateway["onecli-gateway<br/>[docker/docker-compose.yml]"]
    end

    postgres -->|"service_healthy"| migrations
    migrations -->|"service_completed_successfully"| api
    api -->|"service_healthy"| web
    api -->|"service_healthy"| gateway

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Component dependency topology mapping runtime containers to schema initialization.*

Sources: [docker/docker-compose.yml:12-77]()

---

## Ports Mode vs. Proxy Mode

OneCLI supports two distinct networking topologies determined by the `ONECLI_EXTERNAL_URL` environment variable [docker/docker-compose.yml:103-108]():

1. **Ports Mode (Default / HTTP)**:
   - When `ONECLI_EXTERNAL_URL` uses `http://` or is unset, individual services bind directly to host ports (`10254` for web, `10255` for the Rust gateway, `10256` for the API control plane) [docker/docker-compose.yml:79](), [docker/docker-compose.yml:124-126]().
   - Bind addresses default to `ONECLI_BIND_HOST` (e.g., `127.0.0.1` or the Docker bridge IP) [docker/docker-compose.yml:24](), [docker/docker-compose.yml:123]().

2. **Proxy Mode (HTTPS)**:
   - When `ONECLI_EXTERNAL_URL` uses `https://`, the system assumes a single public origin backed by an external reverse proxy (such as Nginx, Caddy, or Traefik) which terminates TLS and routes traffic paths (`/v1`, `/auth`, `/gw`) to the respective internal container ports [docker/docker-compose.yml:103-108]().

Sources: [docker/docker-compose.yml:79-134](), [scripts/install.sh:9-12]()

---

## Service Profiles (`runner`, `channel-adapter`)

Optional operational planes can be enabled via Docker Compose service profiles (`COMPOSE_PROFILES`) [scripts/install.sh:32-35]():

- **`runner`**: Deploys `onecli-runner`, an outbound-only daemon that polls the control plane for due agent work, managing isolated Docker sandboxes. It requires access to the Docker socket with the correct group ID (`detect_docker_gid`) [scripts/install.sh:166-181]().
- **`channel-adapter`**: Deploys `onecli-channel-adapter`, a stateless daemon handling chat platform integrations (such as Slack Socket Mode) and interactive approval cards [docker/docker-compose.yml:3-4]().

Sources: [docker/docker-compose.yml:3-4](), [scripts/install.sh:32-35]()

---

## Volumes and Health Checks

Persistent state and database transactions rely on named Docker volumes, while startup ordering is strictly enforced via container health checks [docker/docker-compose.yml:21-30](), [docker/docker-compose.yml:50-57]().

| Volume / Check Target | Implementation Detail | Reference |
| :--- | :--- | :--- |
| `pgdata` | Mounts PostgreSQL data to `/var/lib/postgresql` ensuring durability across container restarts. | [docker/docker-compose.yml:21-22]() |
| `postgres` Health Check | Executes `pg_isready -U ${POSTGRES_USER:-onecli}` every `5s` with a `15s` start period and `10` retries. | [docker/docker-compose.yml:25-30]() |
| `migrations` One-Shot | Runs Prisma schema deployment against `DATABASE_URL` upon PostgreSQL health readiness, then exits (`restart: "no"`). | [docker/docker-compose.yml:40-58]() |

Sources: [docker/docker-compose.yml:21-58]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [apps/web/next.config.js](apps/web/next.config.js)
- [apps/web/package.json](apps/web/package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [turbo.json](turbo.json)

</details>



This page provides comprehensive instructions for setting up the OneCLI local development environment. It details the toolchain prerequisites (`pnpm`, `mise`, `turbo`), database initialization, orchestration of the multi-service architecture—the Next.js Web Dashboard (`:10254`), Hono API Server (`:10256`), and Rust Gateway (`:10255`)—and the single-origin dev proxy mechanism. References `docs/development.md`.

Sources: [.env.example:3-8](), [apps/web/next.config.js:35-40](), [turbo.json:199-216]()

---

## 1. Prerequisites & Toolchain Setup

Local development relies on a monorepo workspace managed by `pnpm` and orchestrated via `turbo`. The required host toolchain consists of:

| Tool | Role | Version / Reference |
|------|------|---------------------|
| **Node.js** | Next.js dashboard & TypeScript API control plane runtime | `v22` recommended |
| **pnpm** | Workspace package manager | `v9+` |
| **Rust** | Gateway proxy compiler & runtime | `stable` |
| **PostgreSQL** | Primary datastore for users, sessions, secrets, and policies | `v15+` |
| **Mise (Optional)** | Toolchain version manager | `.tool-versions` / config |

Sources: [.github/actions/setup-node/action.yml:13](), [.github/workflows/ci.yml:78-79]()

---

## 2. Monorepo Initialization & Database Setup

On first initialization, workspace dependencies are installed and the Prisma client is generated for database interactions.

```bash
pnpm install
pnpm --filter @onecli/db generate
```

The local database can be spun up via Docker or a native PostgreSQL instance. The standard dev connection string defaults to `postgresql://onecli:onecli@localhost:5432/onecli` [/.env.example:15](). Migrations are applied to the development database to set up the schema defined in `packages/db/prisma/schema.prisma`:

```bash
pnpm --filter @onecli/db exec prisma migrate deploy
```

Sources: [.env.example:13-16](), [packages/db/prisma/schema.prisma:1-8]()

---

## 3. Architecture & Service Orchestration

OneCLI local development runs three primary backend and frontend processes concurrently, managed by `turbo` tasks defined in `turbo.json`:
1. **Next.js Web Dashboard (`@onecli/web`)**: Bound to port `10254` (`apps/web/package.json:8`).
2. **API Control Plane (`@onecli/api-server`)**: Bound to port `10256`.
3. **Rust Gateway (`@onecli/gateway`)**: Bound to port `10255` (`turbo.json:214-216`).

### Natural Language to Code Entity Space: Dev Orchestration Flow

```mermaid
graph TB
    subgraph "Workspace Orchestration Layer"
        PNPM[""pnpm dev" command"]
        Turbo["Turbo Task Orchestrator<br/>(turbo.json)"]
    end
    
    subgraph "Web App (:10254)"
        NextDev["next dev --port 10254<br/>(apps/web/package.json)"]
        NextConfig["Single-Origin Proxy Rewrites<br/>(apps/web/next.config.js)"]
    end
    
    subgraph "API Control Plane (:10256)"
        ApiServer["Hono API Server<br/>(apps/api-server)"]
        BetterAuth["Better-Auth Session Service<br/>(packages/api/src/lib/better-auth.ts)"]
    end
    
    subgraph "Proxy Service (:10255)"
        Gateway["Rust Gateway Binary<br/>(apps/gateway)"]
        PolicyEngine["Policy & Credential Engine<br/>(apps/gateway/src/policy_engine)"]
    end
    
    subgraph "Data Layer"
        PG["PostgreSQL Database<br/>(packages/db/prisma/schema.prisma)"]
    end
    
    PNPM --> Turbo
    Turbo -->|"Task: dev"| NextDev
    Turbo -->|"Task: @onecli/gateway#dev"| Gateway
    
    NextDev --> NextConfig
    NextConfig -->|"Proxy /v1 & /auth"| ApiServer
    NextConfig -->|"Proxy /gw/*"| Gateway
    
    ApiServer --> BetterAuth
    ApiServer --> PG
    Gateway --> PG
```

Sources: [turbo.json:199-216](), [apps/web/package.json:8](), [apps/web/next.config.js:35-40](), [packages/db/prisma/schema.prisma:1-8]()

---

## 4. The Single-Origin Development Proxy

In local development, the web dashboard (`:10254`), API server (`:10256`), and Rust gateway (`:10255`) run as separate local processes. To prevent browser cookie scoping and CORS barriers when working with tunnels (such as ngrok or Cloudflare Tunnels), Next.js acts as a single-origin dev proxy.

The rewrite rules configured in `apps/web/next.config.js` forward incoming traffic for `/v1`, `/auth`, and gateway routes to their respective internal service ports:

```javascript
const devApiUrl = (process.env.INTERNAL_API_URL ?? "http://localhost:10256").replace(/\/+$/, "");
const devGatewayUrl = (process.env.GATEWAY_INTERNAL_URL ?? "http://localhost:10255").replace(/\/+$/, "");
```

### Natural Language to Code Entity Space: Dev Proxy Request Routing

```mermaid
sequenceDiagram
    participant Browser as Browser Client
    participant NextDev as Next.js Dev Server<br/>(apps/web/next.config.js:35-40)
    participant ApiServer as Hono API Server<br/>(:10256)
    participant Gateway as Rust Gateway<br/>(:10255)

    Browser->>NextDev: HTTP GET /v1/workspaces (API Request)
    NextDev->>ApiServer: Rewrite to devApiUrl (/v1/workspaces)
    ApiServer-->>NextDev: JSON Response
    NextDev-->>Browser: Proxied Response (Same-Origin Cookie)

    Browser->>NextDev: HTTP GET /gw/agent-stream (Gateway Request)
    NextDev->>Gateway: Rewrite to devGatewayUrl (/gw/agent-stream)
    Gateway-->>NextDev: Upstream Stream / SSE Response
    NextDev-->>Browser: Proxied Stream
```

Sources: [apps/web/next.config.js:28-40](), [apps/web/next.config.js:124-131]()

---

## 5. Environment File Management & Auto-Generation

OneCLI uses a root `.env` file for local development settings. On the first execution of `pnpm dev`, the bootstrap script automatically creates and maintains `.env` by generating necessary cryptographic secrets (`BETTER_AUTH_SECRET`, `SECRET_ENCRYPTION_KEY`, `GATEWAY_INTERNAL_SECRET`, `RUNNER_TOKEN`, `CHANNEL_ADAPTER_TOKEN`) and setting up the local `DATABASE_URL` [/.env.example:3-8](). 

Environment variables are validated centrally in `packages/api/src/lib/env.ts` and passed through task boundaries via `turbo.json`.

```typescript
export const BETTER_AUTH_SECRET = process.env.BETTER_AUTH_SECRET ?? "";
export const SECRET_ENCRYPTION_KEY = process.env.SECRET_ENCRYPTION_KEY ?? "";
export const GATEWAY_INTERNAL_SECRET = process.env.GATEWAY_INTERNAL_SECRET ?? "";
```

Sources: [.env.example:3-8](), [packages/api/src/lib/env.ts:50-68](), [turbo.json:5-18]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [apps/web/src/lib/env.ts](apps/web/src/lib/env.ts)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [turbo.json](turbo.json)

</details>



This page documents the environment variables used across OneCLI, their purposes, validation rules, and the mechanics of how configuration is resolved, validated, and loaded by `packages/api/src/lib/env.ts`, `apps/web/src/lib/env.ts`, and `packages/api/src/lib/public-origins.ts`.

---

## 1. Configuration Architecture & Sources

OneCLI deployment configurations are loaded from shell environments, `.env` files, or orchestrator injection mechanisms. Turborepo manages pass-through variables across the monorepo workspace [turbo.json:4-198](). 

Default secrets and configuration templates are defined in `.env.example`, which serves as a reference for optional overrides [.env.example:1-13]. Local development setup scripts automatically generate required cryptographic keys on first run if they are absent [.env.example:3-8].

Sources: [.env.example:1-13](), [turbo.json:4-198]()

---

## 2. Public Origins Resolver (`public-origins.ts`)

The single source of truth for resolving deployment URLs is `packages/api/src/lib/public-origins.ts`. It takes a canonical input, `ONECLI_EXTERNAL_URL`, and derives service endpoints based on the scheme [packages/api/src/lib/public-origins.ts:1-15]:

- **`http` (Ports Mode)**: The API server and gateway run on separate ports (`10256` and `10255` by default) on the same host [packages/api/src/lib/public-origins.test.ts:18-24]().
- **`https` (Proxy Mode)**: Operates under a single origin; a reverse proxy terminates TLS and routes `/v1` + `/auth` to the API server and `/gw/*` to the gateway [packages/api/src/lib/public-origins.test.ts:66-73]().

Malformed inputs throw an `OriginConfigError` to prevent misconfigured redirects or security regressions [packages/api/src/lib/public-origins.ts:141-146]().

### Diagram: Public Origins Resolution (Natural Language to Code Space)

```mermaid
graph TD
    UserConfig[""User Configuration (ONECLI_EXTERNAL_URL)""] --> Resolver[""resolvePublicOrigins() in public-origins.ts""]
    Resolver --> CheckScheme{""Inspect Scheme""}
    CheckScheme -- ""http (Ports Mode)"" --> PortsMode[""resolvePublicOrigins() yields separate API/Gateway ports""]
    CheckScheme -- ""https (Proxy Mode)"" --> ProxyMode[""resolvePublicOrigins() yields single origin with /gw path prefix""]
    Resolver --> ValidateHost[""HOST_PATTERN regex validation""]
    ValidateHost -- ""Invalid"" --> Err[""throw OriginConfigError""]
    ValidateHost -- ""Valid"" --> Success[""Return ResolvedPublicOrigins struct""]
```
Sources: [packages/api/src/lib/public-origins.ts:46-146](), [packages/api/src/lib/public-origins.test.ts:18-73]()

---

## 3. Centralized Environment Access (`env.ts`)

Both the API package and the web application isolate `process.env` reads inside dedicated helper modules: `packages/api/src/lib/env.ts` and `apps/web/src/lib/env.ts`. These modules parse editions, compute capabilities, and manage cryptographic secrets.

### Diagram: Environment Validation & Module Loading

```mermaid
graph TD
    ProcessEnv[""process.env ambient inputs""] --> ParseEdition[""parseEdition() in packages/api/src/lib/edition.ts""]
    ParseEdition --> EditionInfo[""EDITION_INFO constant""]
    EditionInfo --> IsEntitled[""isEntitled() check""]
    IsEntitled --> Capabilities[""capabilitiesFor() evaluates CAPS""]
    ProcessEnv --> PublicOrigins[""public-origins.ts resolves appOrigin() & apiOrigin()""]
    Capabilities --> APIEnv[""packages/api/src/lib/env.ts exports (BETTER_AUTH_SECRET, SECRET_ENCRYPTION_KEY, etc.)""]
    PublicOrigins --> APIEnv
```
Sources: [packages/api/src/lib/env.ts:9-47](), [apps/web/src/lib/env.ts:16-46]()

---

## 4. Core Environment Variables Reference

### Database Configuration
- **`DATABASE_URL`**: PostgreSQL connection string for Prisma (`packages/db`) and direct SQL queries in the gateway [packages/db/prisma/schema.prisma:5-8]().

### Authentication & Secrets
- **`BETTER_AUTH_SECRET`**: HMAC secret used to sign session cookies in self-hosted deployments [packages/api/src/lib/env.ts:50-55]().
- **`SECRET_ENCRYPTION_KEY`**: Base64-encoded 32-byte key for AES-256-GCM encryption of stored agent secrets [apps/web/src/lib/env.ts:54]().
- **`GATEWAY_INTERNAL_SECRET`**: Shared secret for authentication between the Rust gateway and internal API endpoints [packages/api/src/lib/env.ts:66-68]().
- **`GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET`**: Optional OAuth provider credentials for Google sign-in [packages/api/src/lib/env.ts:72-74]().

### Hosted Agent Infrastructure
- **`RUNNER_TOKEN`**: Registration anchor token required for runner daemons to connect to the control plane [packages/api/src/lib/env.ts:137-145]().
- **`RUNNER_AGENT_IMAGE`**: Docker image tag used when provisioning sandboxes [turbo.json:143]().
- **`ONECLI_AGENT_PROXY_ADDRESS`**: Scheme-less host/port used by agent containers as their `HTTPS_PROXY` target [.env.example:89-94]().

### Egress Configuration
- **`EGRESS_IPV4_ADDRESSES`**: Comma-separated list of static IPv4 addresses used by the gateway, served publicly at `GET /v1/instance/egress` [.env.example:96-104]().
- **`EGRESS_REGION`**: Region label reported alongside published egress addresses [.env.example:105-106]().

Sources: [packages/db/prisma/schema.prisma:5-8](), [packages/api/src/lib/env.ts:50-145](), [.env.example:89-106](), [turbo.json:143]()

---

## 5. Test Environment Isolation (`hermetic-env.ts`)

Unit test suites utilize a hermetic environment normalization helper located at `packages/api/src/testing/hermetic-env.ts`. Because environment reads freeze at module load time in Node.js, `AMBIENT_HAZARD_VARS` deletes risky ambient configuration values (such as real database URLs, Stripe keys, and production secrets) before test files execute [packages/api/src/testing/hermetic-env.ts:1-55]().

Sources: [packages/api/src/testing/hermetic-env.ts:1-172]()

---

## 6. CORS and Cross-Origin Contracts

The Hono API control plane configures credentialed Cross-Origin Resource Sharing (CORS) using `trustedBrowserOrigin` to ensure that only authorized dashboard origins can send session cookies or bearer tokens [apps/api-server/src/app.ts:39-67](). Strict validation guarantees that untrusted origins (such as sibling subdomains or arbitrary ports) receive no `Access-Control-Allow-Origin` headers [packages/api/src/lib/cors-contract.test.ts:99-138]().

Sources: [apps/api-server/src/app.ts:39-67](), [packages/api/src/lib/cors-contract.test.ts:34-138]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/gateway/Cargo.lock](apps/gateway/Cargo.lock)
- [apps/gateway/Cargo.toml](apps/gateway/Cargo.toml)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [turbo.json](turbo.json)

</details>



This page provides a high-level overview of OneCLI's multi-service architecture, explaining how the data plane, control plane, database layer, management UI, and multi-tenancy model fit together [README.md:83-99](). As a parent page, it introduces each major subsystem and links to dedicated child pages for deep technical details.

## Overview of Subsystems

OneCLI is partitioned into distinct subsystems handling traffic proxying, control plane operations, web management, data persistence, and tenant isolation [README.md:91-98](). 

```mermaid
graph TB
    subgraph "Natural Language Space: Management UI"
        Web["Next.js Web Dashboard<br/>apps/web"]
    end

    subgraph "Natural Language Space: Control Plane"
        API["Hono API Control Plane<br/>apps/api-server"]
        PkgAPI["API Client Library<br/>packages/api"]
    end

    subgraph "Natural Language Space: Data Store"
        DB[("PostgreSQL Database<br/>packages/db/prisma/schema.prisma")]
    end

    subgraph "Natural Language Space: Data Plane"
        Gateway["Rust Gateway Proxy<br/>apps/gateway"]
    end

    Web -->|"Calls HTTP / Server Actions"| API
    API -->|"Uses Service Catalog"| PkgAPI
    PkgAPI -->|"Prisma Client Queries"| DB
    Gateway -->|"Resolves Policies & Secrets"| DB
```
**Sources**: [README.md:91-98](), [apps/gateway/Cargo.toml:13-38](), [packages/db/prisma/schema.prisma:1-15]()

For detailed information on each component, refer to the following child pages:
- [Rust Gateway (Proxy)](#3.1)
- [Next.js Web Dashboard](#3.2)
- [Database Layer](#3.3)
- [API Control Plane (@onecli/api & api-server)](#3.4)
- [Multi-Tenancy: Organizations & Workspaces](#3.5)

---

## 3.1 Rust Gateway (Proxy)

The Rust gateway is the high-performance data plane responsible for intercepting outbound HTTPS traffic from sandboxed agents, managing certificate authorities, and performing credential injection based on evaluated grants and policy rules [README.md:93-98](). Built as a Tokio-powered asynchronous service in `apps/gateway`, it uses `hyper` and `rustls` to inspect flows without exposing underlying secrets to the agent environment [apps/gateway/Cargo.toml:5-38]().

For deep technical details on crate boundaries, MITM interception, and proxy authentication, see [Rust Gateway (Proxy)](#3.1).

**Sources**: [README.md:93-98](), [apps/gateway/Cargo.toml:5-38]()

---

## 3.2 Next.js Web Dashboard

The web dashboard (`apps/web`) provides the primary management UI and chat interface for users [README.md:91](). It handles authentication flows, routing, layout configuration via shared `@onecli/ui` components, and typed API communication with the control plane.

For deep technical details on routing structure, session handling, and authentication integration, see [Next.js Web Dashboard](#3.2).

**Sources**: [README.md:91](), [turbo.json:1-10]()

---

## 3.3 Database Layer

State persistence is anchored by a PostgreSQL database managed through Prisma via the `@onecli/db` package [packages/db/prisma/schema.prisma:5-83](). Core models define the relational hierarchy for multi-tenancy, secrets, agents, conversations, and runner infrastructure.

```mermaid
graph LR
    subgraph "Code Entity Space: @onecli/db Models"
        Org["Organization<br/>packages/db/prisma/schema.prisma:16"]
        Ws["Workspace<br/>packages/db/prisma/schema.prisma"]
        Agent["Agent<br/>packages/db/prisma/schema.prisma"]
        Secret["Secret<br/>packages/db/prisma/schema.prisma:63"]
    end

    Org -->|"Has Many"| Ws
    Ws -->|"Contains"| Agent
    Org -->|"Owns Encrypted"| Secret
```
**Sources**: [packages/db/prisma/schema.prisma:16-83]()

For schema definitions, indexing strategies, and client initialization details, see [Database Layer](#3.3).

**Sources**: [packages/db/prisma/schema.prisma:1-83]()

---

## 3.4 API Control Plane (@onecli/api & api-server)

The control plane (`apps/api-server` backed by `packages/api`) implements the Hono-based HTTP routing layer, authentication middleware, service validation logic, and CORS/origin security bindings. It exposes the core API catalog consumed by the Next.js dashboard and external SDK clients.

For route catalogs, middleware stacks, and service composition patterns, see [API Control Plane (@onecli/api & api-server)](#3.4).

**Sources**: [README.md:92](), [turbo.json:1-10]()

---

## 3.5 Multi-Tenancy: Organizations & Workspaces

OneCLI organizes users, agents, and resources using a structured tenancy hierarchy rooted at the `Organization` and scoped down to individual `Workspace` boundaries [packages/db/prisma/schema.prisma:16-60](). This model manages member access bindings, role-based controls, invitations, and context resolution across server actions.

For details on the tenant hierarchy, workspace access roles, and migration strategies, see [Multi-Tenancy: Organizations & Workspaces](#3.5).

**Sources**: [packages/db/prisma/schema.prisma:16-60]()

---

# Page: Rust Gateway (Proxy)

# Rust Gateway (Proxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gateway-e2e/tests/upstream-timeout.test.ts](apps/gateway-e2e/tests/upstream-timeout.test.ts)
- [apps/gateway/Cargo.lock](apps/gateway/Cargo.lock)
- [apps/gateway/Cargo.toml](apps/gateway/Cargo.toml)
- [apps/gateway/crates/proxy/src/forward.rs](apps/gateway/crates/proxy/src/forward.rs)
- [apps/gateway/crates/proxy/src/response.rs](apps/gateway/crates/proxy/src/response.rs)
- [apps/web/src/lib/gateway-auth.ts](apps/web/src/lib/gateway-auth.ts)

</details>



The Rust Gateway is OneCLI's high-performance HTTP/HTTPS proxy workspace (`apps/gateway/Cargo.toml`) [apps/gateway/Cargo.toml:1-38]() that performs transparent credential injection, policy enforcement, and Man-in-the-Middle (MITM) inspection. It intercepts outbound requests from AI agents, validates credentials, matches requests against stored secrets or OAuth connections, and injects real credentials before forwarding requests to upstream APIs.

---

## Workspace Layout & Crate Layer Map

The gateway workspace is organized as a virtual manifest over a flat `crates/` directory in `apps/gateway/Cargo.toml` [apps/gateway/Cargo.toml:1-4](). The composition root is `crates/onecli-gateway`, while other members are modular library crates split to enforce strict architectural boundaries (including enterprise-licensed crates under `crates/ee/ee`) [apps/gateway/Cargo.toml:13-38]().

Title: Gateway Crate Architecture and Dependencies
```mermaid
graph TB
    subgraph "Composition Root"
        OG["onecli-gateway<br/>crates/onecli-gateway"]
    end

    subgraph "Proxy & Core Layer"
        PR["proxy<br/>crates/proxy"]
        INJ["inject<br/>crates/inject"]
        POL["policy<br/>crates/policy"]
        PE["policy-engine<br/>crates/policy-engine"]
    end

    subgraph "Infrastructure & Security"
        CA["ca<br/>crates/ca"]
        VAULT["vault<br/>crates/vault"]
        DB["db<br/>crates/db"]
        CACHE["cache<br/>crates/cache"]
    end

    OG --> PR
    PR --> INJ
    PR --> POL
    PR --> PE
    PR --> CA
    PE --> DB
    PE --> VAULT
    PE --> CACHE
```
Sources: [apps/gateway/Cargo.toml:13-38]()

---

## Proxy Authentication & Connection Handling

The gateway accepts agent requests via explicit proxying or transparent tunneling (`CONNECT`). 

- **Agent Authentication**: Outbound requests carry agent tokens validated via proxy headers or token extractors.
- **Browser Fetch Options**: Web dashboard calls to the gateway use `getGatewayFetchOptions` (`apps/web/src/lib/gateway-auth.ts`) which supplies the active workspace ID in `X-Workspace-Id` and either session cookies (for on-premise) or Cognito Bearer tokens (for cloud) [apps/web/src/lib/gateway-auth.ts:18-46]().
- **Authentication Failures**: When an agent token is missing or invalid, the gateway responds with `407 Proxy Authentication Required` and a `proxy-authenticate` header via `proxy_auth_required` [apps/gateway/crates/proxy/src/response.rs:10-18]().

Title: Gateway Authentication Flow
```mermaid
sequenceDiagram
    participant AG as "Agent / Client"
    participant GW as "onecli-gateway"
    participant FP as "forward.rs"
    participant RESP as "response.rs"

    AG->>GW: "CONNECT / HTTP/1.1 or Request"
    GW->>FP: "forward_request()"
    alt "Missing / Invalid Token"
        FP->>RESP: "proxy_auth_required()"
        RESP-->>AG: "407 Proxy Authentication Required"
    else "Authenticated"
        FP->>GW: "Process Upstream Forwarding"
    end
```
Sources: [apps/gateway/crates/proxy/src/forward.rs:1-16](), [apps/gateway/crates/proxy/src/response.rs:10-18](), [apps/web/src/lib/gateway-auth.ts:18-46]()

---

## MITM Interception & CA Management

The gateway acts as its own Certificate Authority to enable TLS inspection on HTTPS traffic.

- **Dynamic Certificates**: The `ca` crate manages the Root CA and dynamically issues leaf certificates for intercepted hostnames, caching them in a thread-safe structure.
- **Rule Resolution**: Inside MITM tunnels, rule resolution and policy evaluation occur on every request to ensure immediate reactivity to UI configuration changes.

Title: MITM Interception and Certificate Generation
```mermaid
graph TB
    subgraph "Client Request"
        Client["AgentContainer"]
    end

    subgraph "Gateway TLS Termination"
        Connect["CONNECT Method"]
        MITM["mitm.rs"]
        CA["CertificateAuthority<br/>crates/ca"]
    end

    subgraph "Policy & Forwarding"
        Policy["PolicyEngine<br/>connect.rs"]
        Forward["forward.rs"]
    end

    Client -->|CONNECT| Connect
    Connect --> MITM
    MITM -->|Generate Leaf Cert| CA
    MITM --> Policy
    Policy --> Forward
```
Sources: [apps/gateway/Cargo.toml:14-38]()

---

## Credential Injection & Policy Rules

Before forwarding requests to external upstream providers, the gateway inspects matching rules and injects credentials.

- **Header Filtering**: Hop-by-hop headers (such as `connection`, `keep-alive`, `proxy-authorization`, `transfer-encoding`, `upgrade`, etc.) are stripped from both request and response paths in `is_forwarded_request_header` and `is_forwarded_response_header` [apps/gateway/crates/proxy/src/forward.rs:33-63]().
- **Bearer Realm URL Detection**: The proxy scans `WWW-Authenticate` challenges using `split_outside_quotes` and `value_has_bearer_url_realm` to detect token endpoints [apps/gateway/crates/proxy/src/forward.rs:77-169]().
- **Unconnected App Handling**: When an app is not connected (`app_not_connected` or `app_not_connected_unknown_provider`), the gateway returns a structured JSON error directing the agent and user to the dashboard connection URL [apps/gateway/crates/proxy/src/response.rs:107-167]().

Title: Credential Injection and Header Filtering Pipeline
```mermaid
graph LR
    subgraph "Request Processing"
        Req["Incoming Request"]
        Filter["is_forwarded_request_header()<br/>forward.rs"]
        Inject["Credential Injection<br/>crates/inject"]
        Upstream["Upstream API"]
    end

    subgraph "Response Processing"
        Resp["Upstream Response"]
        RespFilter["is_forwarded_response_header()<br/>forward.rs"]
        ClientResp["Client Response"]
    end

    Req --> Filter
    Filter --> Inject
    Inject --> Upstream
    Upstream --> Resp
    Resp --> RespFilter
    RespFilter --> ClientResp
```
Sources: [apps/gateway/crates/proxy/src/forward.rs:33-169](), [apps/gateway/crates/proxy/src/response.rs:107-167]()

---

## Request Forwarding, Upstream Deadlines, and Response Handling

The forwarding engine streams requests to upstream servers and handles timeouts robustly.

- **Upstream Header Deadlines**: As validated in end-to-end tests (`upstream-timeout.test.ts`), a silent upstream that accepts a request but fails to send response headers within the configured bound (`GATEWAY_UPSTREAM_HEADER_TIMEOUT_SECS`) triggers a sanitized, non-retryable `504 Gateway Timeout` (`upstream_timeout`), preventing request replays [apps/gateway-e2e/tests/upstream-timeout.test.ts:9-125]().
- **Streaming Guarantee**: The header timeout bounds only the wait for initial response headers, ensuring that long-streaming response bodies (such as SSE streams or large downloads) complete successfully [apps/gateway-e2e/tests/upstream-timeout.test.ts:56-83]().
- **Error Responses**: The response module provides helpers like `json_error`, `bad_gateway`, and `multiple_connections_axum` to construct uniform JSON error payloads [apps/gateway/crates/proxy/src/response.rs:33-101]().

Title: Upstream Forwarding and Timeout Enforcement
```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Forwarder as "forward.rs"
    participant Upstream as "Upstream Server"

    Agent->>Forwarder: "HTTP Request"
    Forwarder->>Upstream: "Forward Request"
    alt "Header Timeout Exceeded"
        Upstream-->>Forwarder: "No Headers (Silent)"
        Note over Forwarder: "Enforce GATEWAY_UPSTREAM_HEADER_TIMEOUT_SECS"
        Forwarder-->>Agent: "504 Gateway Timeout (upstream_timeout)"
    else "Headers Received within Bound"
        Upstream-->>Forwarder: "Response Headers"
        Forwarder-->>Agent: "Stream Response Body (SSE / Chunks)"
    end
```
Sources: [apps/gateway/crates/proxy/src/forward.rs:1-3](), [apps/gateway-e2e/tests/upstream-timeout.test.ts:9-155](), [apps/gateway/crates/proxy/src/response.rs:33-101]()

---

## Sources

- [apps/gateway/Cargo.toml]()
- [apps/gateway/Cargo.lock]()
- [apps/gateway/crates/proxy/src/forward.rs]()
- [apps/gateway/crates/proxy/src/response.rs]()
- [apps/gateway-e2e/tests/upstream-timeout.test.ts]()
- [apps/web/src/lib/gateway-auth.ts]()

---

# Page: Next.js Web Dashboard

# Next.js Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.js](apps/web/next.config.js)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/app/layout.tsx](apps/web/src/app/layout.tsx)
- [apps/web/src/lib/api/index.ts](apps/web/src/lib/api/index.ts)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/routes/channel-reach-wire.pg.test.ts](packages/api/src/routes/channel-reach-wire.pg.test.ts)
- [packages/api/src/services/channels/agent-reach-service.ts](packages/api/src/services/channels/agent-reach-service.ts)
- [packages/api/src/services/channels/agent-reach.pg.test.ts](packages/api/src/services/channels/agent-reach.pg.test.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Next.js Web Dashboard serves as the management UI and control plane for OneCLI, providing a web-based interface for configuring credentials, agents, and traffic policies. It handles server-side rendering, API client abstractions through `@onecli/api`, and runtime origin resolution across different deployment environments.

**Sources:** [apps/web/package.json:2-34](), [apps/web/src/app/layout.tsx:32-48]()

---

## Architecture & Routing Configuration

The web application is built as a standalone Next.js 16 container (`apps/web`) utilizing React 19 and Tailwind CSS [apps/web/next.config.js:44](), [apps/web/package.json:35-40](). It configures build-time version resolution, output modes, and runtime environment injections.

### Next.js Configuration and Redirects

The configuration file `apps/web/next.config.js` defines app version resolution, asset compression toggles for development versus production, and permanent redirects for legacy paths (such as mapping historical project paths `/p/` to workspace paths `/w/`) [apps/web/next.config.js:10-122]().

```mermaid
graph TB
    subgraph "Next.js Config (apps/web/next.config.js)"
        Config["nextConfig object"]
        Redirects["redirects() function<br/>/p/:path+ -> /w/:path+"]
        Rewrites["rewrites() function<br/>Single-origin dev proxy"]
        Env["env mapping<br/>NEXT_PUBLIC_EDITION"]
    end

    Config --> Redirects
    Config --> Rewrites
    Config --> Env
```

**Sources:** [apps/web/next.config.js:10-122]()

---

## API Client Layer & Hooks

The dashboard communicates with the backend control plane via a strongly-typed client layer exported through `apps/web/src/lib/api/index.ts`. This module aggregates domain-specific operations into grouped exports.

### API Domains

```mermaid
graph LR
    subgraph "Client Index (apps/web/src/lib/api/index.ts)"
        Agents["agents"]
        Secrets["secrets"]
        Policy["policy"]
        Workspaces["workspaces"]
        Channels["channels"]
    end

    subgraph "Backend Services (@onecli/api)"
        ApiRoutes["Hono API Routes"]
    end

    Agents -.-> ApiRoutes
    Secrets -.-> ApiRoutes
    Policy -.-> ApiRoutes
    Workspaces -.-> ApiRoutes
    Channels -.-> ApiRoutes
```

**Sources:** [apps/web/src/lib/api/index.ts:1-69]()

---

## Root Layout and Runtime Origin Resolution

The root layout (`apps/web/src/app/layout.tsx`) wraps the application in authentication, query, and theme providers [apps/web/src/app/layout.tsx:94-108](). Because API and gateway origins are runtime environment decisions rather than build-time constants, the layout uses dynamic rendering and an injected browser origin script [apps/web/src/app/layout.tsx:28-48]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        OriginScript["Runtime Origin Script"]
        ApiExports["API Client Modules"]
        WorkspaceRedirects["Legacy Path Redirects"]
    end

    subgraph "Code Entity Space"
        layoutScript["browserOriginScript()<br/>apps/web/src/app/layout.tsx"]
        apiIndex["api exports<br/>apps/web/src/lib/api/index.ts"]
        nextRedirects["redirects()<br/>apps/web/next.config.js"]
    end

    OriginScript -.-> layoutScript
    ApiExports -.-> apiIndex
    WorkspaceRedirects -.-> nextRedirects
```

**Sources:** [apps/web/src/app/layout.tsx:45-48](), [apps/web/src/lib/api/index.ts:35-69](), [apps/web/next.config.js:95-122]()

---

## Child Pages & Scoped Details

This page provides a high-level overview of the Next.js Web Dashboard. Detailed technical documentation for specific subsystems is covered in the following child pages:

- **Authentication System**: For details on better-auth sessions, login/signup flows, CLI auth sessions, post-auth redirects, and SSO session enforcement, see [Authentication System](#3.2.1).
- **Dashboard User Interface**: For details on the dashboard layout, sidebar and header navigation, organization/workspace switchers, global CSS, and shared `@onecli/ui` components, see [Dashboard User Interface](#3.2.2).

**Sources:** [apps/web/next.config.js:1-139](), [apps/web/src/app/layout.tsx:1-112]()

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/auth/login/_components/login-content.tsx](apps/web/src/app/auth/login/_components/login-content.tsx)
- [apps/web/src/app/auth/login/page.tsx](apps/web/src/app/auth/login/page.tsx)
- [apps/web/src/app/setup-error/page.tsx](apps/web/src/app/setup-error/page.tsx)
- [apps/web/src/lib/api/attachments.ts](apps/web/src/lib/api/attachments.ts)
- [apps/web/src/lib/api/client.test.ts](apps/web/src/lib/api/client.test.ts)
- [apps/web/src/lib/api/client.ts](apps/web/src/lib/api/client.ts)
- [apps/web/src/lib/auth/auth-provider.tsx](apps/web/src/lib/auth/auth-provider.tsx)
- [apps/web/src/lib/auth/auth-server.ts](apps/web/src/lib/auth/auth-server.ts)
- [apps/web/src/lib/auth/use-post-auth-redirect.ts](apps/web/src/lib/auth/use-post-auth-redirect.ts)
- [apps/web/src/lib/cli-auth/api.test.ts](apps/web/src/lib/cli-auth/api.test.ts)
- [apps/web/src/lib/cli-auth/api.ts](apps/web/src/lib/cli-auth/api.ts)
- [apps/web/src/lib/navigation.test.ts](apps/web/src/lib/navigation.test.ts)
- [apps/web/src/lib/navigation.ts](apps/web/src/lib/navigation.ts)
- [apps/web/src/proxy.ts](apps/web/src/proxy.ts)
- [packages/api/src/middleware/auth/api-key.ts](packages/api/src/middleware/auth/api-key.ts)
- [packages/api/src/middleware/auth/resolve.ts](packages/api/src/middleware/auth/resolve.ts)
- [packages/api/src/routes/user.ts](packages/api/src/routes/user.ts)
- [packages/api/src/services/api-key-service.ts](packages/api/src/services/api-key-service.ts)
- [packages/api/src/services/audit-service.ts](packages/api/src/services/audit-service.ts)

</details>



The Authentication System manages user access to the OneCLI web dashboard, API control plane, and CLI sessions. It handles session lifecycle via `better-auth`, post-authentication synchronization, CLI device-auth flows, setup pre-flight verification, and tenant membership enforcement.

---

## Authentication Modes & Session Architecture

OneCLI operates under a dual-mode identity model determined at runtime by environment configuration. In self-hosted environments, session handling relies on `better-auth` backed by PostgreSQL tables (such as `sessions` and `users`), while cloud deployments integrate with AWS Cognito or enterprise identity providers.

- **Session Persistence**: Self-hosted sessions run on database-backed tokens managed via `better-auth`.
- **Shared Secrets**: The `BETTER_AUTH_SECRET` environment variable acts as the signing HMAC key for cookies, shared between the Next.js frontend, Hono API server, and the Rust credential-injection gateway.
- **API Key & CLI Credential Mapping**: Programmatic and CLI access leverage personal (`oc_`) and organization (`oc_org_`) tokens mapped through `apiKey` models.

**Sources:** [apps/web/src/lib/auth/auth-server.ts:13-21](), [packages/api/src/middleware/auth/api-key.ts:40-94](), [packages/api/src/services/api-key-service.ts:6-43]()

---

## Setup Validation and Error Interception

Before handling application requests, the Next.js middleware performs pre-flight verification to ensure required secrets and encryption keys are present. If a misconfiguration is detected, the request is intercepted and redirected to the setup-error view.

### Pre-flight Verification Logic
The `getSetupError` function inside the proxy middleware checks for foundational environment variables [apps/web/src/proxy.ts:16-33]():
1. **Auth Secret**: `BETTER_AUTH_SECRET` must be configured so sessions can be cryptographically signed [apps/web/src/proxy.ts:22-25]().
2. **Encryption Key**: `SECRET_ENCRYPTION_KEY` must be provided to secure stored secrets at rest [apps/web/src/proxy.ts:27-30]().

When an error condition is met, requests to non-API paths are redirected to `/setup-error` carrying a specific query code [apps/web/src/proxy.ts:77-82](). The setup-error page renders diagnostic instructions and shell commands (such as `openssl rand -base64 32`) to remediate the missing environment [apps/web/src/app/setup-error/page.tsx:10-58]().

Title: Setup Validation and Error Interception Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Inbound Dashboard Request"] --> B["Proxy Middleware Check"]
    B --> C{"Is Setup Valid?"}
    C -- "No: Missing Secret or Key" --> D["Redirect to /setup-error?code=..."]
    C -- "Yes" --> E["Process Request / Inject Headers"]
    end

    subgraph "Code Entity Space"
    A --> PXY["proxy(request) in apps/web/src/proxy.ts"]
    PXY --> VLD["getSetupError()"]
    VLD -- "missing-auth-secret / missing-encryption-key" --> SEP["SetupErrorPage in apps/web/src/app/setup-error/page.tsx"]
    VLD -- "null" --> NXT["NextResponse.next()"]
    end
```

**Sources:** [apps/web/src/proxy.ts:16-82](), [apps/web/src/app/setup-error/page.tsx:10-103]()

---

## Login, Signup, and Post-Auth Redirects

The login and signup flows transition users from authentication providers into the OneCLI workspace hierarchy. Because initial organization, workspace, and default agent provisioning happen lazily upon session establishment, freshly authenticated visitors must pass through a synchronization hook.

### Post-Auth Synchronization Hook
The `usePostAuthRedirect` hook manages user redirection post-login [apps/web/src/lib/auth/use-post-auth-redirect.ts:23-27](). 
- It pings the session endpoint (`GET /v1/auth/session`), which evaluates membership state and provisions personal workspaces if absent [apps/web/src/lib/auth/use-post-auth-redirect.ts:50-56]().
- It checks `localStorage` for pending callbacks such as `claimCallbackUrl` or `inviteCallbackUrl`, routing users directly to their destination or redeeming invitation tokens via `/v1/invitations/accept` [apps/web/src/lib/auth/use-post-auth-redirect.ts:42-104]().
- It handles rate limits (`429`) and authentication expiry (`401`), triggering sign-out or retry prompts when necessary [apps/web/src/lib/auth/use-post-auth-redirect.ts:113-124]().

Title: Post-Authentication Redirection and Provisioning Flow
```mermaid
sequenceDiagram
    participant U as "User Browser"
    participant H as "usePostAuthRedirect Hook"
    participant API as "API Server (/v1/auth/session)"
    participant DB as "PostgreSQL Database"

    U->>H: Authentication Successful
    H->>API: GET /v1/auth/session (with cookies)
    API->>DB: Resolve User & Active Memberships
    DB-->>API: User Record / Provision Default Workspace
    API-->>H: 200 OK with { workspaceId }
    alt Invitation / Claim Pending
        H->>API: POST /v1/invitations/accept
        API-->>H: Joined Organization ID
        H->>U: Redirect to /org/{id}/workspaces
    else Standard Login
        H->>U: Redirect to /w/{workspaceId}/overview or /org
    end
```

**Sources:** [apps/web/src/lib/auth/use-post-auth-redirect.ts:23-141](), [packages/api/src/middleware/auth/resolve.ts:11-34]()

---

## CLI Authentication Sessions

To authenticate external CLI clients against a workspace, OneCLI provides a device-auth handshake flow managed through web UI confirmation screens and API routes.

### CLI Session Workflow
1. The CLI initiates an auth request, generating a short-lived device code.
2. The user visits the CLI connect screen in the web dashboard, where `getCliConnectOptions` fetches the user's available organizations and workspaces [apps/web/src/lib/cli-auth/api.ts:19-21]().
3. The user confirms the session by posting the device code and target workspace ID (`X-Workspace-Id` header) to `/v1/auth/cli/confirm` via `confirmCliSession` [apps/web/src/lib/cli-auth/api.ts:32-45]().
4. The API associates the CLI session with the authenticated user and grants the CLI a scoped API token.

**Sources:** [apps/web/src/lib/cli-auth/api.ts:1-45](), [apps/web/src/lib/cli-auth/api.test.ts:23-52]()

---

## Tenant Session Enforcement and Workspace Resolution

When requests hit the API control plane, active session headers are validated and scoped to specific organizations and workspaces using membership resolution helpers.

### Membership Fences
The tenancy resolution layer enforces strict permission boundaries [packages/api/src/middleware/auth/resolve.ts:35-111]():
- `hasActiveMembership`: Validates whether a user holds an active membership status within a target organization [packages/api/src/middleware/auth/resolve.ts:35-44]().
- `resolveOrganizationId`: Inspects the `x-organization-id` header against user membership bindings [packages/api/src/middleware/auth/resolve.ts:46-59]().
- `resolveWorkspaceId`: Inspects `x-workspace-id`, verifying that the target workspace belongs to an organization where the user holds membership [packages/api/src/middleware/auth/resolve.ts:61-111](). In cloud deployments, fallback to default workspaces is disabled to prevent cross-tenant leakage [packages/api/src/middleware/auth/resolve.ts:67-70]().

**Sources:** [packages/api/src/middleware/auth/resolve.ts:1-111](), [packages/api/src/services/audit-service.ts:1-127]()

---

# Page: Dashboard User Interface

# Dashboard User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mise.toml](.mise.toml)
- [apps/web/src/app/(dashboard)/_components/dashboard-header.tsx](apps/web/src/app/(dashboard)/_components/dashboard-header.tsx)
- [apps/web/src/app/(dashboard)/_components/dashboard-sidebar.tsx](apps/web/src/app/(dashboard)/_components/dashboard-sidebar.tsx)
- [apps/web/src/app/(dashboard)/_components/get-started-button.tsx](apps/web/src/app/(dashboard)/_components/get-started-button.tsx)
- [apps/web/src/app/(dashboard)/_components/page-header.tsx](apps/web/src/app/(dashboard)/_components/page-header.tsx)
- [apps/web/src/app/(dashboard)/layout.tsx](apps/web/src/app/(dashboard)/layout.tsx)
- [apps/web/src/lib/dashboard/org-switcher.tsx](apps/web/src/lib/dashboard/org-switcher.tsx)
- [apps/web/src/lib/nav-config.ts](apps/web/src/lib/nav-config.ts)
- [packages/api/src/apps/app-permissions/types.ts](packages/api/src/apps/app-permissions/types.ts)
- [packages/db/prisma/migrations/20260404124759_add_cli_auth_sessions/migration.sql](packages/db/prisma/migrations/20260404124759_add_cli_auth_sessions/migration.sql)
- [packages/ui/src/styles/globals.css](packages/ui/src/styles/globals.css)

</details>



## Purpose and Scope

This page details the implementation of the OneCLI web dashboard user interface, focusing on layout composition, the sidebar and header shells, organization and workspace switchers, navigation configuration, theme and global CSS styling, and integration with shared `@onecli/ui` components.

---

## Dashboard Layout and Shell Architecture

The core layout for all dashboard routes is implemented in `DashboardLayout` [apps/web/src/app/(dashboard)/layout.tsx:17-155](). It verifies user authentication, initializes session state, and checks for workspace or organization redirects before rendering the dashboard shell.

The shell wraps content inside `SidebarProvider` [apps/web/src/app/(dashboard)/layout.tsx:125](), incorporating `DashboardSidebar` [apps/web/src/app/(dashboard)/layout.tsx:129]() and `DashboardHeader` [apps/web/src/app/(dashboard)/layout.tsx:132](). Special view modes—such as settings sub-navigation (`isSettings`) and full-height agent chat views (`isAgentPage`)—conditionally omit standard layout constraints to fit specialized panes [apps/web/src/app/(dashboard)/layout.tsx:34-39]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RootLayout["Dashboard Layout Shell"]
        AuthVerification["Authentication & Session Check"]
        SettingsPane["Settings Sub-Navigation Pane"]
        AgentCanvas["Agent Chat Full-Height Canvas"]
    end

    subgraph "CodeEntitySpace"
        DashboardLayout["DashboardLayout (apps/web/src/app/(dashboard)/layout.tsx)"]
        ApiFetch["apiFetch('/v1/auth/session')"]
        SettingsNav["SettingsNav (apps/web/src/lib/nav-config.ts)"]
        IsAgentPage["isAgentPagePath (apps/web/src/lib/navigation.ts)"]
    end

    RootLayout --> DashboardLayout
    AuthVerification --> ApiFetch
    SettingsPane --> SettingsNav
    AgentCanvas --> IsAgentPage
```

**Sources:** [apps/web/src/app/(dashboard)/layout.tsx:17-155](), [apps/web/src/lib/nav-config.ts:39-69]()

---

## Navigation Configuration and Switchers

Navigation items and workspace configurations are centrally managed in `nav-config.ts` [apps/web/src/lib/nav-config.ts:1-228](). The configuration adapts dynamically based on deployment environment capabilities (`CAPS`) and runtime entitlements (`NavEntitlement`, `NavAvailability`) [apps/web/src/lib/nav-config.ts:48-62]().

- **Workspace Navigation**: Generated via `workspaceNavItems`, exposing routes for Overview, Connections, Activity, and Workspace Settings [apps/web/src/lib/nav-config.ts:83-105]().
- **Organization Navigation**: Generated via `getNavItems`, provisioning routes for Workspaces, Global Connections, Global Policy, Channels, Skills, and administrative groups (Members, Groups, Usage, Billing, Organization Settings) [apps/web/src/lib/nav-config.ts:107-166]().
- **Organization Switcher**: The `OrgSwitcher` component utilizes `@onecli/ui/components/dropdown-menu` [apps/web/src/lib/dashboard/org-switcher.tsx:24-47]() combined with `useActiveOrg` [apps/web/src/lib/dashboard/use-active-org.tsx] to manage multi-tenant context switches.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        OrgDropdown["Organization Switcher Dropdown"]
        WorkspaceNav["Workspace Navigation Builder"]
        OrgNav["Organization Navigation Builder"]
    end

    subgraph "CodeEntitySpace"
        OrgSwitcher["OrgSwitcher (apps/web/src/lib/dashboard/org-switcher.tsx)"]
        WorkspaceNavItems["workspaceNavItems (apps/web/src/lib/nav-config.ts)"]
        GetNavItems["getNavItems (apps/web/src/lib/nav-config.ts)"]
    end

    OrgDropdown --> OrgSwitcher
    WorkspaceNav --> WorkspaceNavItems
    OrgNav --> GetNavItems
```

**Sources:** [apps/web/src/lib/nav-config.ts:83-166](), [apps/web/src/lib/dashboard/org-switcher.tsx:13-49]()

---

## Theme, Global CSS, and Animations

The visual theme and layout styling are defined in `packages/ui/src/styles/globals.css` [packages/ui/src/styles/globals.css:1-227](). Tailwind v4 `@theme` directives establish custom animations such as `--animate-shimmer` (used for live-activity captions) and `--animate-pulse-ring` (used for installation beacons) [packages/ui/src/styles/globals.css:23-50]().

Color schemes support both light and dark modes using OKLCH color tokens and CSS variables [packages/ui/src/styles/globals.css:53-130](). The OneCLI brand color (`--brand: #14994c`) is explicitly configured for active sidebar states and brand buttons [packages/ui/src/styles/globals.css:87-88, 127-128]().

**Sources:** [packages/ui/src/styles/globals.css:1-227]()

---

## Shared `@onecli/ui` Components and Patterns

The dashboard consumes shared components from the `@onecli/ui` package to maintain visual and functional consistency across monorepo applications:

- **Sidebar Provider**: `SidebarProvider` and `SidebarInset` manage responsive collapsing states and mobile drawer interactions (`useIsMobile`) [apps/web/src/app/(dashboard)/layout.tsx:125-130]().
- **Page Headers**: Standardized text headings are rendered via `PageHeader`, accepting `title` and optional `description` properties [apps/web/src/app/(dashboard)/_components/page-header.tsx:1-13]().
- **Get Started Actions**: The `GetStartedButton` component checks current workspace agent rosters using `useAgents` and conditionally routes users to active chat threads or the agent creation wizard [apps/web/src/app/(dashboard)/_components/get-started-button.tsx:31-95]().

**Sources:** [apps/web/src/app/(dashboard)/layout.tsx:125-152](), [apps/web/src/app/(dashboard)/_components/page-header.tsx:1-13](), [apps/web/src/app/(dashboard)/_components/get-started-button.tsx:31-95]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql](packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [turbo.json](turbo.json)

</details>



## Purpose and Scope

This document describes OneCLI's database architecture, including the multi-tenant schema design, the Prisma ORM configuration, and support for both standard PostgreSQL and individual environment variable connection strings. The database layer serves as the source of truth for the Next.js dashboard, the Hono API control plane, and the Rust proxy gateway, managing entities such as `Organization`, `Workspace`, `User`, `Agent`, `Secret`, `Runner`, `Sandbox`, `Conversation`, `Turn`, and `Channel*`.

**Sources:** [packages/db/prisma/schema.prisma:1-83](), [packages/db/src/index.ts:1-30]()

---

## Database Provider Architecture

OneCLI uses PostgreSQL as its primary database engine. The application can connect to a database using a standard `DATABASE_URL` or by constructing one from individual environment variables (common in AWS ECS or RDS setups).

| Connection Method | Environment Variables | Implementation |
|----------|----------|-------------|
| **Standard URL** | `DATABASE_URL` | Direct Prisma connection |
| **Individual Vars** | `DB_HOST`, `DB_USERNAME`, `DB_PASSWORD`, `DB_NAME`, `DB_PORT` | Constructed at runtime in `@onecli/db` |

The `initDb` function in the database package ensures a singleton `PrismaClient` instance is used, caching it in non-production environments to prevent connection exhaustion during hot reloads.

```mermaid
graph TB
    subgraph "Runtime Initialization [packages/db/src/index.ts]"
        ["EnvCheck"] -- "Check process.env.DATABASE_URL" --> ["Decision"]
        ["VarCheck"] -- "Check process.env.DB_HOST" --> ["Decision"]
        ["Decision"]{{"Connection Type?"}}
    end
    
    subgraph "Manual Construction"
        ["Construct"] -- "Build URL string from DB_HOST, DB_USER, etc." --> ["PrismaClient"]
    end
    
    subgraph "Unified Interface"
        ["PrismaClient"] -- "initDb() [packages/db/src/index.ts:17]" --> ["PostgreSQL"]
        ["Schema"] -- "Prisma Schema [packages/db/prisma/schema.prisma]" --> ["PrismaClient"]
    end
    
    subgraph "External Storage"
        ["PostgreSQL"](("(PostgreSQL Server)"))
    end
    
    ["Decision"] -->|"URL Set"| ["PrismaClient"]
    ["Decision"] -->|"Vars Set"| ["Construct"]
```

**Diagram: Database Connection Initialization**

**Sources:** [packages/db/src/index.ts:4-30](), [packages/db/prisma/schema.prisma:5-8]()

---

## Prisma ORM Configuration

The database layer uses Prisma as the ORM, providing type-safe database access. The configuration is centralized in the `@onecli/db` workspace package.

### Generator and Datasource

```prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}
```

**Sources:** [packages/db/prisma/schema.prisma:1-8]()

---

## Schema Design & Core Models

OneCLI utilizes a multi-tenant architecture where data is scoped by `Organization` and `Workspace`. Users belong to organizations via membership relations. Functional entities like Agents, Secrets, Sandboxes, Conversations, Turns, and Channels are linked hierarchically to Workspaces or Organizations.

```mermaid
erDiagram
    "Organization" ||--o{ "Workspace" : "contains"
    "Organization" ||--o{ "Secret" : "owns"
    "Workspace" ||--o{ "Agent" : "contains"
    "Workspace" ||--o{ "Sandbox" : "runs"
    "Workspace" ||--o{ "Conversation" : "hosts"
    "Conversation" ||--o{ "Turn" : "contains"
    "Agent" ||--o{ "Turn" : "executes"

    "Organization" {
        String id PK
        String name
        String slug UNIQUE
        String subscriptionStatus
    }
    "Workspace" {
        String id PK
        String organizationId FK
        String name
    }
    "Agent" {
        String id PK
        String workspaceId FK
        String accessToken UNIQUE
    }
    "Sandbox" {
        String id PK
        String workspaceId FK
        String status
    }
    "Conversation" {
        String id PK
        String workspaceId FK
    }
    "Turn" {
        String id PK
        String conversationId FK
        String agentId FK
        Int sequenceNumber
    }
```

**Diagram: Multi-tenant Entity Relationship**

**Sources:** [packages/db/prisma/schema.prisma:16-175]()

### Core Model Breakdown

- **Organization:** The primary billing and collaboration entity. Holds subscription state, Stripe customer ID, and global settings. [packages/db/prisma/schema.prisma:16-83]()
- **Workspace:** A sub-container within an Organization for grouping agents, secrets, and operational resources. [packages/db/prisma/schema.prisma:156-175]()
- **User:** Stores identity information managed by authentication systems. [packages/db/prisma/schema.prisma:214-239]()
- **Agent:** Represents an autonomous client or container running tasks within a workspace. [packages/db/prisma/schema.prisma:271-290]()
- **Secret:** Stores sensitive credentials used for secure gateway injection and API operations. [packages/db/prisma/schema.prisma:292-310]()
- **Runner:** Manages sandbox infrastructure nodes executing agent container workloads. [packages/db/prisma/schema.prisma:350-380]()
- **Sandbox:** Represents individual isolated container instances provisioned for execution. [packages/db/prisma/schema.prisma:382-415]()
- **Conversation & Turn:** Records interactive multi-turn messaging sessions between users and agents, tracking sequence numbers and telemetry. [packages/db/prisma/schema.prisma:420-480]()
- **Channel\*:** Models provider-neutral messaging integration structures (e.g., Slack integrations, routing targets, ingestion doors). [packages/db/prisma/schema.prisma:500-560]()

---

## Indexes and Performance Optimization

Prisma schema definitions include targeted indexes on foreign keys, high-frequency lookup columns (such as agent access tokens and conversation identifiers), and composite temporal indexes (such as audit logs and turn sequence ordering) to guarantee low-latency query performance across the control plane and gateway execution paths.

**Sources:** [packages/db/prisma/schema.prisma:1-2302]()

---

## Denormalization and Migrations

Migrations introduce denormalized fields to improve performance and simplify audit logging.

- **Audit Logging:** The `AuditLog` model tracks system actions. Denormalized fields like `user_email` are backfilled from the `User` table to ensure permanent record keeping even if a user is deleted. [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql:21-21](), [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql:19-30]()
- **ConnectedService:** Stores OAuth state for third-party integrations, linked to the `User`. [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql:2-16]()

**Sources:** [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql:1-91](), [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql:1-42]()

---

# Page: API Control Plane (@onecli/api & api-server)

# API Control Plane (@onecli/api & api-server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/lib/actions/app-config.ts](apps/web/src/lib/actions/app-config.ts)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/app.ts](packages/api/src/app.ts)
- [packages/api/src/index.ts](packages/api/src/index.ts)
- [packages/api/src/lib/app-origin.test.ts](packages/api/src/lib/app-origin.test.ts)
- [packages/api/src/lib/app-origin.ts](packages/api/src/lib/app-origin.ts)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)
- [packages/api/src/lib/request-origin.ts](packages/api/src/lib/request-origin.ts)
- [packages/api/src/middleware/auth.ts](packages/api/src/middleware/auth.ts)
- [packages/api/src/middleware/auth/api-key.ts](packages/api/src/middleware/auth/api-key.ts)
- [packages/api/src/middleware/auth/resolve.ts](packages/api/src/middleware/auth/resolve.ts)
- [packages/api/src/providers/index.ts](packages/api/src/providers/index.ts)
- [packages/api/src/providers/types.ts](packages/api/src/providers/types.ts)
- [packages/api/src/routes/apps-callback-origin.test.ts](packages/api/src/routes/apps-callback-origin.test.ts)
- [packages/api/src/routes/apps.ts](packages/api/src/routes/apps.ts)
- [packages/api/src/routes/auth-session.ts](packages/api/src/routes/auth-session.ts)
- [packages/api/src/routes/user.ts](packages/api/src/routes/user.ts)
- [packages/api/src/services/api-key-service.ts](packages/api/src/services/api-key-service.ts)
- [packages/api/src/services/audit-service.ts](packages/api/src/services/audit-service.ts)

</details>



The API control plane is built on Hono, partitioned into a reusable business logic package (`@onecli/api`) and a standalone executable runtime (`apps/api-server`). It exposes a unified `/v1` REST interface, manages session and API key authentication, enforces organizational tenancy and role-based access control (RBAC), handles public origin negotiation for split-host deployments, and executes secure cross-origin resource sharing (CORS).

Sources: `packages/api/src/lib/request-origin.ts:1-34` [packages/api/src/lib/request-origin.ts:1-34](), `packages/api/src/lib/public-origins.ts:1-48` [packages/api/src/lib/public-origins.ts:1-48]()

---

## 1. Application Composition & Route Catalog

The API application is structured as a factory function pattern. `packages/api/src/app.ts` exports route registration routines that assemble sub-routers into a root Hono application bound to generic environment types (`ApiEnv`), while `apps/api-server/src/app.ts` instantiates the runtime server with global middleware like request logging, CORS enforcement, and database bindings.

### Route Domain Summary

| Domain Prefix | Module / File Path | Core Responsibility |
| :--- | :--- | :--- |
| `/v1/apps` | `packages/api/src/routes/apps.ts` | App registry, OAuth connections, and app configurations |
| `/v1/user` | `packages/api/src/routes/user.ts` | Authenticated user profile and session identity |
| `/v1/auth` | `packages/api/src/routes/auth-session.ts` | CLI auth session handshake and authentication state |
| `/v1/health` | `apps/api-server/src/app.ts` | Instance health and readiness checks |

Natural language concepts map to concrete code entities in the control plane request handling lifecycle:

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["App Integration Routing"]
    B["OAuth Connection Callback"]
    C["API Request Validation"]
  end

  subgraph "Code Entity Space"
    D["appRoutes() in packages/api/src/routes/apps.ts"]
    E["getApiCallbackOrigin() in packages/api/src/lib/request-origin.ts"]
    F["authMiddleware in packages/api/src/middleware/auth.ts"]
  end

  A --> D
  B --> E
  C --> F
```

Sources: `packages/api/src/routes/apps.ts:1-79` [packages/api/src/routes/apps.ts:1-79](), `packages/api/src/lib/request-origin.ts:52-57` [packages/api/src/lib/request-origin.ts:52-57]()

---

## 2. Middleware Stack & Tenancy Resolution

The control plane middleware pipeline processes incoming requests through security, authentication, and context resolution layers before route handlers execute.

### Tenancy Context Resolution

Requests authenticate via either session cookies or bearer tokens (`API_KEY`). Workspace and organization boundaries are resolved via explicit HTTP headers (`X-Workspace-Id`, `X-Organization-Id`) or inferred through membership checks against the Prisma database.

```mermaid
sequenceDiagram
    participant Client as "API Client / Web App"
    participant Server as "api-server"
    participant Auth as "authMiddleware"
    participant Resolver as "resolveWorkspaceId()"
    participant DB as "db (Prisma)"

    Client->>Server: HTTP Request + Headers
    Server->>Auth: Execute authMiddleware
    Auth->>DB: Validate Session or API Key
    DB-->>Auth: Return User / Org ID
    Auth->>Resolver: resolveWorkspaceId(request, userId)
    Resolver->>DB: Verify activeMembershipWhere & canAccessWorkspaceAsUser
    DB-->>Resolver: Valid Workspace Context
    Resolver-->>Auth: Workspace ID bound to context
    Auth-->>Server: Proceed to Route Handler
```

- **`resolveWorkspaceId`**: Inspects `X-Workspace-Id`. If omitted in self-hosted mode, it falls back to the user's default workspace via `findUserDefaultWorkspace`. In cloud mode (`IS_CLOUD`), missing headers yield `null` to enforce explicit workspace selection [packages/api/src/middleware/auth/resolve.ts:61-111]().
- **`hasActiveMembership`**: Validates active organization membership statuses using standard Prisma query constraints [packages/api/src/middleware/auth/resolve.ts:35-44]().

Sources: `packages/api/src/middleware/auth/resolve.ts:1-111` [packages/api/src/middleware/auth/resolve.ts:1-111](), `apps/web/src/lib/api-fetch.ts:42-65` [apps/web/src/lib/api-fetch.ts:42-65]()

---

## 3. Public Origin & CORS Architecture

The control plane handles deployment topologies where the API server and the Next.js dashboard run on separate hosts or shared ports.

### Origin Resolution Functions

- **`getRequestOrigin(request)`**: Derives scheme and host. Trusts proxy headers (`X-Forwarded-Host`, `X-Forwarded-Proto`) for reverse proxies (nginx, Caddy, Cloudflare Tunnel) with fallback to `Host` [packages/api/src/lib/request-origin.ts:12-34]().
- **`getApiCallbackOrigin(request)`**: Returns the stable `/v1` callback origin used for OAuth provider redirection, prioritizing explicit `API_URL` configuration [packages/api/src/lib/request-origin.ts:36-57]().
- **`getAppOrigin(request, signedOrigin)`**: Determines the browser landing destination, respecting configured `APP_URL`, signed OAuth state origins, and trusted referers [packages/api/src/lib/request-origin.ts:111-118]().

### Credentialed CORS Contract

To prevent unauthorized cross-origin access alongside credentials, the CORS middleware evaluates requests against an explicit list of trusted browser origins (`trustedBrowserOrigin`), rejecting unlisted origins or arbitrary wildcards even when request cookies are present [packages/api/src/lib/cors-contract.test.ts:53-63]().

Sources: `packages/api/src/lib/request-origin.ts:1-119` [packages/api/src/lib/request-origin.ts:1-118](), `packages/api/src/lib/app-origin.ts:53-75` [packages/api/src/lib/app-origin.ts:53-75](), `packages/api/src/lib/cors-contract.test.ts:53-89` [packages/api/src/lib/cors-contract.test.ts:53-89]()

---

## 4. Services Layer & Validation

Business logic is encapsulated inside dedicated service modules located in `packages/api/src/services/` and `packages/api/src/apps/`, interacting directly with the persistence layer via `@onecli/db`.

### Core Service Functions

| Service Module | Key Function / Class | Description |
| :--- | :--- | :--- |
| `audit-service.ts` | `logAuditEvent()` | Records security events, data mutations, and administrative actions with structured JSON metadata [packages/api/src/services/audit-service.ts:152-162]() |
| `api-key-service.ts` | `createServiceApiKey()` / `generateApiKey()` | Provisions personal and service API keys with scoped prefixes (`oc_` vs `oc_org_`) [packages/api/src/services/api-key-service.ts:6-122]() |
| `app-config-service.ts` | `upsertAppConfig()` / `listConfiguredProviders()` | Manages provider-specific application integration toggles and persistence |

Validation is enforced using Zod schemas (e.g., `parseConfigBody` [packages/api/src/routes/apps.ts:58]()) before data reaches Prisma write operations.

Sources: `packages/api/src/services/audit-service.ts:138-162` [packages/api/src/services/audit-service.ts:138-162](), `packages/api/src/services/api-key-service.ts:6-123` [packages/api/src/services/api-key-service.ts:6-122]()

---

# Page: Multi-Tenancy: Organizations & Workspaces

# Multi-Tenancy: Organizations & Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/next.config.js](apps/web/next.config.js)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [apps/web/src/lib/team/_components/join-form.tsx](apps/web/src/lib/team/_components/join-form.tsx)
- [packages/api/package.json](packages/api/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The multi-tenancy architecture provides logical isolation across teams while allowing shared control planes and flexible access delegation. This page details the organization and workspace hierarchy, workspace access control bindings, server action context resolution, team invitations, and the legacy project-to-workspace migration layer.

---

## 1. Org & Workspace Hierarchy

OneCLI uses a two-tier tenancy model:
1. **Organization (`Organization`)**: The top-level tenant representing a company, enterprise, or billing boundary. Organizations contain users, organization-level settings, and billing profiles.
2. **Workspace (`Workspace`)**: A partitioned operational unit contained within an Organization. Workspaces house isolated operational resources such as agents, secrets, channels, and rules.

Users interact with the system through membership bindings mapped to organizations. Within these organizations, access to specific workspaces is mediated by roles and granular access bindings.

```mermaid
graph TD
  Org["Organization"] --> W1["Workspace A"]
  Org --> W2["Workspace B"]
  Org --> M["OrganizationMemberships"]
  W1 --> Agents1["Agents & Secrets"]
  W2 --> Agents2["Agents & Secrets"]

  classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 1: The hierarchical structure mapping organizations to multiple workspaces and contained resources.*

**Sources:** `apps/web/src/lib/actions/resolve-user.ts:25-52` ()

---

## 2. Workspace Access Bindings and Roles

Access to workspaces within an organization is governed by a combination of organization-level roles and direct/group-based workspace access bindings.

### Roles and Permissions
Users hold a role within an organization (such as Owner or Admin) managed via `getUserRole` [apps/web/src/lib/actions/resolve-user.ts:14-17](). Admins and Owners bypass individual workspace restrictions via `canManageAllWorkspaces` [apps/web/src/lib/actions/resolve-user.ts:13-17](), which permits access to all workspaces within their parent organization.

### Workspace Access Bindings
For standard members, workspace access is explicitly granted using `hasWorkspaceAccessBinding` [apps/web/src/lib/actions/resolve-user.ts:15](). This ensures that users only consume or modify resources inside workspaces where they have been explicitly provisioned or included via group mapping.

```mermaid
graph TD
  Req["Incoming Request"] --> CheckRole{User Org Role}
  CheckRole -->|Owner / Admin| Grant["Access Granted (canManageAllWorkspaces)"]
  CheckRole -->|Member| CheckBinding{hasWorkspaceAccessBinding}
  CheckBinding -->|True| Grant
  CheckBinding -->|False| Deny["Access Denied"]

  classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 2: Authorization evaluation flow combining organization roles and workspace bindings.*

**Sources:** `apps/web/src/lib/actions/resolve-user.ts:13-19` (), `apps/web/src/lib/actions/resolve-user.ts:176-196` ()

---

## 3. Context Resolution in Server Actions

Next.js Server Actions dynamically resolve the executing user's identity, active organization, and target workspace using `resolveWorkspaceContext` [apps/web/src/lib/actions/resolve-user.ts:155-206](). 

The context resolution flow executes the following sequence:
1. **Authentication Check**: `resolveAuthenticatedUser` [apps/web/src/lib/actions/resolve-user.ts:54-129]() validates the session via `getServerSession()` [apps/web/src/lib/actions/resolve-user.ts:55](), resolves external identity conflicts, and enforces SSO JIT policies [apps/web/src/lib/actions/resolve-user.ts:94]() and SSO session requirements [apps/web/src/lib/actions/resolve-user.ts:119]().
2. **Header Parsing**: `resolveWorkspaceFromHeaders` [apps/web/src/lib/actions/resolve-user.ts:131-149]() reads the `x-workspace-id` HTTP request header set by the dashboard client.
3. **Authorization & Validation**: Validates that the workspace belongs to an organization where the user has an active membership (`activeMembershipWhere`) [apps/web/src/lib/actions/resolve-user.ts:48-51]() and satisfies either workspace-level bindings or administrative privileges [apps/web/src/lib/actions/resolve-user.ts:176-196]().
4. **Fallback Handling**: If options specify `fallbackToDefault` [apps/web/src/lib/actions/resolve-user.ts:151-153](), the runtime resolves the user's default workspace (`findUserDefaultWorkspace`) [apps/web/src/lib/actions/resolve-user.ts:200]() subject to the same access validation constraints.

```mermaid
sequenceDiagram
  participant Client as "Client Server Action"
  participant UC as "resolveWorkspaceContext()"
  participant Auth as "resolveAuthenticatedUser()"
  participant DB as "@onecli/db"

  Client->>UC: "Invoke server action"
  UC->>Auth: "Validate session & SSO"
  Auth-->>UC: "User object & active memberships"
  UC->>DB: "Query workspace by x-workspace-id header"
  DB-->>UC: "Workspace record"
  UC->>UC: "Verify hasWorkspaceAccessBinding() or canManageAllWorkspaces()"
  UC-->>Client: "UserContext { userId, email, organizationId, workspaceId }"

  classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 3: Code entity interaction flow during server action context resolution.*

**Sources:** `apps/web/src/lib/actions/resolve-user.ts:54-129` (), `apps/web/src/lib/actions/resolve-user.ts:131-149` (), `apps/web/src/lib/actions/resolve-user.ts:155-206` ()

---

## 4. Invitations and Onboarding

Team onboarding is coordinated via invitation tokens and automated membership provisioning. When an invited user accepts an invitation via the `JoinForm` component, the system executes an acceptance mutation using `useAcceptInvitation` [apps/web/src/lib/team/_components/join-form.tsx:19]().

```mermaid
graph TD
  Invite["Invitation Link / Token"] --> UI["JoinForm Component"]
  UI --> Mutate["useAcceptInvitation() Mutation"]
  Mutate --> Success["Toast & window.location.assign()"]
  Success --> Redirect["Land inside /org/{organizationId}/workspaces"]

  classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 4: Invitation acceptance pipeline from user interface component to organization dashboard routing.*

Upon successful token validation and membership creation, the client performs a full-page assignment (`window.location.assign`) rather than a shallow router push to re-pin the active organization session cookies inside the newly joined organization [apps/web/src/lib/team/_components/join-form.tsx:26-30]().

**Sources:** `apps/web/src/lib/team/_components/join-form.tsx:17-33` ()

---

## 5. Legacy Project-to-Workspace Migration

To support older deep links, bookmarks, and legacy API integrations created prior to the terminology migration from "projects" to "workspaces", Next.js routing includes a permanent redirect layer in `next.config.js` [apps/web/next.config.js:90-101]().

Because entity identifiers survived the rename migration verbatim, deep links matching legacy routes are mapped directly onto the new workspace architecture:

```javascript
// From apps/web/next.config.js
{ source: "/p/:path+", destination: "/w/:path+", permanent: true }
```

This permanent `308` redirect rule ensures that legacy `/p/{id}` URLs automatically point to `/w/{id}` without breaking access bindings or existing agent configurations.

**Sources:** `apps/web/next.config.js:90-102` ()

---

# Page: Secret Management

# Secret Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [packages/api/src/services/secret-service.ts](packages/api/src/services/secret-service.ts)
- [packages/api/src/validations/secret.test.ts](packages/api/src/validations/secret.test.ts)
- [packages/api/src/validations/secret.ts](packages/api/src/validations/secret.ts)

</details>



This page provides a high-level overview of the secret management system in OneCLI, covering how credentials (API keys, tokens) are created, stored securely, encrypted at rest, and injected into matching outbound HTTP requests by the proxy gateway. 

Secrets are organized within workspaces and can be scoped to specific provider types (such as Anthropic and OpenAI) or configured as generic secrets for arbitrary third-party APIs. 

As a parent page, this overview outlines the core concepts. For detailed implementation specifics, refer to the following child pages:
- **Creating Secrets:** For secret creation through the UI and server actions, secret types, API key validation, and scoping, see [Creating Secrets](#4.1).
- **Secret Encryption:** For AES-256-GCM at-rest encryption details, `SECRET_ENCRYPTION_KEY`, and the KMS envelope contract, see [Secret Encryption](#4.2).
- **Injection Configuration:** For host/path patterns, header names, value formats, and request matching rules, see [Injection Configuration](#4.3).

---

## Architecture and Code Entity Mapping

The secret management subsystem bridges user-facing dashboard actions, API control plane validation services, encryption routines, and Rust gateway interception layers.

Title: Secret Management Architecture and Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Secret"]
        IC["Injection Configuration"]
        ENC["Encryption & KMS"]
        VS["Value Source"]
    end

    subgraph "Code Entity Space"
        DB_S["db.secret (Prisma Model)"]
        SVC_S["secret-service.ts"]
        ACT_S["lib/actions/secrets.ts"]
        VAL_S["validations/secret.ts"]
        G_INJ["secret_inject.rs"]
    end

    S --> DB_S
    S --> ACT_S
    IC --> VAL_S
    IC --> G_INJ
    VS --> SVC_S
    ENC --> SVC_S
    ACT_S --> SVC_S
    SVC_S --> DB_S
```

Sources: [packages/api/src/services/secret-service.ts:1-20](), [apps/web/src/lib/actions/secrets.ts:28-45](), [packages/api/src/validations/secret.ts:66-74]()

---

## Creating and Managing Secrets

Secrets are scoped to a `workspaceId` [packages/api/src/services/secret-service.ts:142-159]() and managed via Next.js server actions [apps/web/src/lib/actions/secrets.ts:28-45]() that wrap underlying API services. The UI supports creating Anthropic, OpenAI, and generic secret entries, performing real-time validation checks against provider endpoints where applicable [apps/web/src/lib/actions/secrets.ts:106-181]().

For detailed workflows on secret creation, validation logic, provider-specific handling, and workspace vs. organization scoping, see [Creating Secrets](#4.1).

Sources: [apps/web/src/lib/actions/secrets.ts:28-181](), [packages/api/src/services/secret-service.ts:142-159]()

---

## Secret Encryption and Storage

Inline secret values are encrypted at rest using `AES-256-GCM` governed by the `SECRET_ENCRYPTION_KEY` configuration. Alternatively, secrets can reference external vaults via `opRef` strings where values are resolved dynamically.

Title: Secret Encryption and Storage Workflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Dashboard Input"]
        VAL["Validation & Scope"]
        ENC["AES-256-GCM Encryption"]
        STORE["Database Storage"]
    end

    subgraph "Code Entity Space"
        ACT["apps/web/src/lib/actions/secrets.ts"]
        SVC["packages/api/src/services/secret-service.ts"]
        CRYPTO["CryptoService / KMS"]
        PRISMA["db.secret (Prisma)"]
    end

    UI --> ACT
    ACT --> SVC
    SVC --> VAL
    VAL --> CRYPTO
    CRYPTO --> ENC
    ENC --> PRISMA
    PRISMA --> STORE
```

For comprehensive details on encryption keys, envelope contracts, and decryption handling across TypeScript and Rust components, see [Secret Encryption](#4.2).

Sources: [packages/api/src/services/secret-service.ts:41-44](), [apps/web/src/lib/actions/secrets.ts:28-45]()

---

## Injection Configuration and Gateway Matching

Once stored, secrets are matched against outbound HTTP traffic by the Rust gateway using host patterns (`hostPattern`), optional path filters (`pathPattern`), and custom injection configuration (`injectionConfig`) [packages/api/src/services/secret-service.ts:142-159](). Secrets can be injected via HTTP headers, query parameters, or URL path templates/regexes [packages/api/src/validations/secret.ts:66-74]().

For deep dives into host/path wildcard rules, header formatting, and request interception mechanics, see [Injection Configuration](#4.3).

Sources: [packages/api/src/services/secret-service.ts:142-159](), [packages/api/src/validations/secret.ts:66-74]()

---

# Page: Creating Secrets

# Creating Secrets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [packages/api/src/services/secret-service.ts](packages/api/src/services/secret-service.ts)
- [packages/api/src/validations/secret.test.ts](packages/api/src/validations/secret.test.ts)
- [packages/api/src/validations/secret.ts](packages/api/src/validations/secret.ts)

</details>



This page describes the process of creating secrets through the OneCLI web dashboard and server actions, covering secret types (LLM provider vs. generic), key validation logic for Anthropic and OpenAI, and resource scoping across organizations and workspaces. For technical details about how secrets are encrypted at rest, see **4.2 Secret Encryption**. For request matching and injection rules, see **4.3 Injection Configuration**.

## Overview

Secrets provide the credentials required by agents and proxies to interact with external APIs. They are managed via the web dashboard and stored in the database with AES-256-GCM encryption. The lifecycle is driven by Next.js Server Actions in `apps/web/src/lib/actions/secrets.ts` [apps/web/src/lib/actions/secrets.ts:28-45]() which invoke service functions in `packages/api/src/services/secret-service.ts` [packages/api/src/services/secret-service.ts:142-160]().

Sources: [apps/web/src/lib/actions/secrets.ts:28-45](), [packages/api/src/services/secret-service.ts:142-160]()

## Secret Types: LLM Provider vs. Generic

OneCLI distinguishes between **LLM Provider secrets** (Anthropic and OpenAI) and **Generic secrets**. Each type carries distinct behavior regarding host patterns, metadata extraction, and automatic linking.

| Type | Classification | Default Host Pattern | Metadata Extracted | Purpose |
|------|---------------|---------------------|--------------------|---------|
| `anthropic` | LLM Provider | `api.anthropic.com` | `authMode` (`api-key` or OAuth) | Proxies Anthropic model requests |
| `openai` | LLM Provider | `api.openai.com` / `chatgpt.com` | `authMode`, optional `accountId` | Proxies OpenAI model requests / Codex |
| `generic` | Generic Secret | User-defined | None / Custom `opDisplay` | Custom headers, parameters, or URL paths |

Sources: [packages/api/src/services/secret-service.ts:35-39](), [packages/api/src/services/secret-service.ts:98-116](), [packages/api/src/services/secret-service.ts:22-33]()

## Org- vs. Workspace-Scoped Secrets

Secrets can be scoped at either the **Workspace** level or the **Organization** level via the `ResourceScope` interface [packages/api/src/services/resource-scope.ts:1-10]().

* **Workspace-Scoped Secrets**: Tied explicitly to a single workspace (`workspaceId`). Only agents and execution contexts running within that workspace can access or inject the secret.
* **Organization-Scoped Secrets**: Tied to the parent organization, making them available across multiple workspaces contained within that organization, subject to workspace access bindings.

The scoping rules are enforced through helper functions like `scopeWhere` and `scopeCreate` located in `packages/api/src/services/resource-scope.ts` and utilized across queries in `packages/api/src/services/secret-service.ts` [packages/api/src/services/secret-service.ts:5-6]().

Sources: [packages/api/src/services/resource-scope.ts:1-15](), [packages/api/src/services/secret-service.ts:5-6](), [packages/api/src/services/secret-service.ts:142-145]()

## Creation Flow and Validation

The secret creation workflow spans the Next.js UI layer, server actions, and core service validation rules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserSubmitsSecretForm"] --> B["SelectSecretType"]
        B --> C["ProvideCredentialValue"]
        C --> D["ConfigureHostAndInjection"]
    end

    subgraph "CodeEntitySpace"
        D --> E["createSecret (apps/web/src/lib/actions/secrets.ts)"]
        E --> F["resolveWorkspaceContext (apps/web/src/lib/actions/resolve-user.ts)"]
        F --> G["createSecretService (packages/api/src/services/secret-service.ts)"]
        G --> H["buildInjectionConfig (packages/api/src/services/secret-service.ts)"]
        H --> I["db.secret.create (Prisma Client)"]
    end

    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```

**Diagram: Secret Creation Flow from Natural Language UI to Code Entities**

Sources: [apps/web/src/lib/actions/secrets.ts:28-45](), [apps/web/src/lib/actions/resolve-user.ts:155-157](), [packages/api/src/services/secret-service.ts:46-74]()

### Anthropic and OpenAI Key Validation

Before persistence, API keys for LLM providers undergo validation to ensure reachability and proper permissions. These checks are implemented as server actions in `apps/web/src/lib/actions/secrets.ts` [apps/web/src/lib/actions/secrets.ts:106-181]().

* **Anthropic Validation**: `validateAnthropicKey` queries `https://api.anthropic.com/v1/models` using the `x-api-key` header and `anthropic-version: 2023-06-01` [apps/web/src/lib/actions/secrets.ts:106-122](). OAuth subscription tokens (`sk-ant-oat`) bypass remote calls and undergo format-only verification [apps/web/src/lib/actions/secrets.ts:111-113]().
* **OpenAI Validation**: `validateOpenaiKey` queries `https://api.openai.com/v1/models` using a `Bearer` authorization header [apps/web/src/lib/actions/secrets.ts:148-157]().

Both functions inspect HTTP status codes (such as `401` for invalid keys and `403` for permission failures) to return structured validation results [apps/web/src/lib/actions/secrets.ts:126-134](), [apps/web/src/lib/actions/secrets.ts:161-168]().

Sources: [apps/web/src/lib/actions/secrets.ts:106-181]()

## Technical Implementation & Persistence

When a secret is created, `createSecretService` processes the input, constructs metadata, encrypts the secret payload using the cryptographic provider, and persists the record via Prisma.

```mermaid
sequenceDiagram
    participant UI as ServerAction
    participant Svc as secret-service.ts
    participant Val as validations/secret.ts
    participant Crypto as providers/index.ts
    participant DB as Prisma Client

    UI->>Svc: createSecretService(scope, input, userId)
    Svc->>Val: parseOpenaiAuthJson / detectAuthMode
    Svc->>Crypto: getCrypto().encrypt(plaintext)
    Crypto-->>Svc: encryptedBuffer
    Svc->>DB: db.secret.create({ data: ... })
    DB-->>Svc: Secret Record
    Svc-->>UI: Created Secret Object
```

**Diagram: Secret Persistence Sequence**

Sources: [packages/api/src/services/secret-service.ts:1-21](), [packages/api/src/services/secret-service.ts:98-116](), [packages/api/src/providers/index.ts:1-5]()

### Host Pattern and Path Safety Validations

Host patterns and injection configurations are validated using Zod schemas in `packages/api/src/validations/secret.ts` [packages/api/src/validations/secret.ts:66-74]() to prevent insecure injection:
* **Host Wildcards**: `wildcardShapeError` enforces that wildcards occupy entire labels (e.g., `*.example.com`) and prohibits wildcards from spanning public suffixes (e.g., `*.com`) [packages/api/src/validations/secret.ts:168-183]().
* **Path Safety**: `isPathSafeValue` ensures path-injected secrets do not contain structural characters (`/`, `?`, `#`, `%`, whitespace, or control characters) that could alter request routing [packages/api/src/validations/secret.ts:131-137]().

Sources: [packages/api/src/validations/secret.ts:66-74](), [packages/api/src/validations/secret.ts:131-137](), [packages/api/src/validations/secret.ts:168-183]()

---

# Page: Secret Encryption

# Secret Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap](packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap)
- [packages/api/src/licensing/ee-boundary.ts](packages/api/src/licensing/ee-boundary.ts)
- [packages/api/src/services/secret-service.ts](packages/api/src/services/secret-service.ts)
- [packages/api/src/validations/secret.test.ts](packages/api/src/validations/secret.test.ts)
- [packages/api/src/validations/secret.ts](packages/api/src/validations/secret.ts)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This page provides technical details of OneCLI's secret encryption system, including the AES-256-GCM encryption algorithms, the `SECRET_ENCRYPTION_KEY` environment variable, key management, and the KMS envelope contract pinned across TypeScript and Rust. The system ensures that sensitive credentials (API keys, tokens, passwords) are never stored in plaintext in the database. Secrets are encrypted immediately upon creation and decrypted only when needed by the proxy service to inject credentials into matching requests.

OneCLI supports two primary encryption backends: a local **AES-256-GCM** implementation for self-hosted deployments and a **KMS envelope encryption** implementation for the hosted platform.

**Sources:** [docker/docker-compose.yml:93-95]()

---

## Encryption Algorithms and Formats

OneCLI maintains interoperability between its Node.js dashboard (management plane) and Rust gateway (injection plane) by using standardized wire formats. Two formats coexist, identified by the number of colon-separated parts:

| Format | Part Count | Structure | Backend |
| :--- | :--- | :--- | :--- |
| **Local AES** | 3 | `{iv}:{authTag}:{ciphertext}` | `SECRET_ENCRYPTION_KEY` |
| **KMS Envelope** | 4 | `{encryptedDataKey}:{iv}:{authTag}:{ciphertext}` | `KMS_KEY_ARN` (EE) |

### AES-256-GCM (Local)
For self-hosted deployments, OneCLI uses AES-256-GCM. This authenticated encryption algorithm provides both confidentiality and integrity guarantees.

*   **Cipher**: AES-256 (32-byte key).
*   **IV/Nonce**: 96 bits (12 bytes), randomly generated per operation.
*   **Auth Tag**: 128 bits (16 bytes), ensures data integrity.

### KMS Envelope Encryption (Enterprise/Cloud)
In cloud environments, OneCLI utilizes envelope encryption. A unique Data Encryption Key (DEK) is generated for every secret, used to encrypt the payload via AES-256-GCM, and then the DEK itself is encrypted using an AWS KMS Customer Master Key (CMK).

**Sources:** [docker/docker-compose.yml:93-95]()

---

## Encryption Key Management

### The SECRET_ENCRYPTION_KEY
In the local backend, all operations use a symmetric key stored in the `SECRET_ENCRYPTION_KEY` environment variable.
- Must be **32 bytes** (256 bits).
- Must be **Base64-encoded**.

### CryptoService Initialization and Code Mapping
The crypto initialization logic selects exactly one backend based on the environment configuration, bridging high-level deployment modes to specific code entities and functions.

```mermaid
graph TD
    Start["[CryptoService::from_env]"] --> CheckEnv{"env('SECRET_ENCRYPTION_KEY')?"}
    CheckEnv -- "Ok(key_b64)" --> Decode["base64::decode"]
    Decode -- "Ok(bytes)" --> CheckLen{"len == 32?"}
    CheckLen -- "No" --> Fail["bail! Invalid Key Length"]
    CheckLen -- "Yes" --> LocalAES["CryptoService { aes: Some(key), kms: None }"]
    CheckEnv -- "Err" --> KMSInit["KmsEnvelopeCrypto::from_env()"]
    KMSInit --> KMSBackend["CryptoService { aes: None, kms: Some(kms) }"]
```
**Diagram: Backend Selection and Initialization Code Mapping**

**Sources:** [docker/docker-compose.yml:93-95]()

---

## Data Flow: Encryption and Decryption

### Encryption Flow
The encryption service dispatches encryption to the configured backend. For local AES, it seals the plaintext using AEAD primitives.

```mermaid
sequenceDiagram
    participant Logic as "Gateway/Web Logic"
    participant CS as "CryptoService::encrypt()"
    participant AES as "encrypt_aes (crypto.rs)"
    participant RNG as "SystemRandom"

    Logic->>CS: encrypt(plaintext)
    CS->>AES: seal(plaintext)
    AES->>RNG: fill(iv_buffer)
    AES->>AES: seal_in_place_append_tag
    AES-->>CS: {iv}:{tag}:{cipher}
    CS-->>Logic: Base64 String
```
**Diagram: Encryption Logic Flow**

**Sources:** [docker/docker-compose.yml:93-95]()

### Decryption Flow and Entity Mapping
Decryption is performed just-in-time when the gateway intercepts a request matching a secret's host pattern. The gateway identifies the wire format by splitting the string and counting the parts.

```mermaid
graph TD
    subgraph "CryptoService::decrypt"
        Input["Encrypted String"] --> Split["split(':')"]
        Split --> Count{Part Count?}
        Count -- "3" --> DecryptAES["decrypt_aes()"]
        Count -- "4" --> DecryptKMS["kms.decrypt()"]
        
        DecryptAES --> B64["Base64 Decode Parts"]
        B64 --> Concat["Concat: Ciphertext + Tag"]
        Concat --> Open["Open In Place"]
        Open --> Plaintext["Plaintext String"]
    end
    
    Plaintext --> Inject["secret_inject::build_injections"]
```
**Diagram: Decryption Dispatch and Processing Entity Mapping**

**Sources:** [docker/docker-compose.yml:93-95]()

---

## Security Considerations

### Cross-Format Protection
A deployment configured for local AES will explicitly fail if it encounters a KMS-formatted secret, and vice-versa. This prevents accidental decryption attempts with the wrong cryptographic context.

### Integrity and Authentication
The use of GCM mode ensures that the authentication tag is verified during decryption. If a secret value is tampered with in the database, the decryption call will return an error, and the gateway will refuse to inject the corrupted credential.

### External Vaults (1Password/Bitwarden)
For secrets where the value source is external (e.g. 1Password), the gateway does not use this local encryption system for the secret value itself. Instead, it stores references (e.g., `opRef`) and fetches the plaintext on-demand from the external provider.

**Sources:** [docker/docker-compose.yml:93-95](), [packages/api/src/services/secret-service.ts:76-80]()

---

# Page: Injection Configuration

# Injection Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-cache-seed.yml](.github/workflows/ci-cache-seed.yml)
- [apps/gateway-e2e/README.md](apps/gateway-e2e/README.md)
- [apps/gateway-e2e/src/binary.ts](apps/gateway-e2e/src/binary.ts)
- [apps/gateway-e2e/src/env.ts](apps/gateway-e2e/src/env.ts)
- [apps/gateway-e2e/src/fixtures.ts](apps/gateway-e2e/src/fixtures.ts)
- [apps/gateway-e2e/src/gateway.ts](apps/gateway-e2e/src/gateway.ts)
- [apps/gateway-e2e/tests/inject.test.ts](apps/gateway-e2e/tests/inject.test.ts)
- [apps/gateway-e2e/tests/platform-llm.test.ts](apps/gateway-e2e/tests/platform-llm.test.ts)
- [apps/gateway-e2e/tests/upstream-timeout.test.ts](apps/gateway-e2e/tests/upstream-timeout.test.ts)
- [apps/gateway/crates/proxy/src/forward.rs](apps/gateway/crates/proxy/src/forward.rs)
- [apps/gateway/crates/proxy/src/response.rs](apps/gateway/crates/proxy/src/response.rs)
- [packages/api/src/services/secret-service.ts](packages/api/src/services/secret-service.ts)
- [packages/api/src/validations/secret.test.ts](packages/api/src/validations/secret.test.ts)
- [packages/api/src/validations/secret.ts](packages/api/src/validations/secret.ts)

</details>



This page provides a detailed technical explanation of how the OneCLI gateway matches intercepted HTTP requests to stored credentials and performs header, parameter, and path injection. It covers host and path pattern matching, configuration validation schemas, path safety checks, and the data flow between the control plane and the Rust proxy engine.

Sources: `packages/api/src/services/secret-service.ts:46-74](), [packages/api/src/validations/secret.ts:17-74]()`

---

## Overview

When the Rust gateway intercepts an outbound request, it evaluates stored secrets and app connections to transform a generic request into an authenticated one [packages/api/src/services/secret-service.ts:142-159](). The control plane validates and normalizes these injection configurations before persisting them to the database, where the gateway loads them to modify matching HTTP traffic.

Sources: `packages/api/src/services/secret-service.ts:142-159]()`

---

## Data Entities and Validation Schemas

Secret injection configurations are strongly typed using Zod schemas in `packages/api/src/validations/secret.ts`. The `injectionConfigSchema` union validates four distinct injection modes [packages/api/src/validations/secret.ts:66-74]():

| Injection Mode | Code Schema Entity | Structure & Requirements |
| :--- | :--- | :--- |
| **Header Injection** | `headerInjectionSchema` | Requires `headerName`, optional `valueFormat` (defaults to `{value}`) [packages/api/src/validations/secret.ts:17-22]() |
| **Parameter Injection** | `paramInjectionSchema` | Requires `paramName`, optional `paramFormat` [packages/api/src/validations/secret.ts:24-29]() |
| **Path Template** | `pathTemplateInjectionSchema` | Must start with `/` and contain `{value}` exactly once [packages/api/src/validations/secret.ts:33-45]() |
| **Path Regex** | `pathRegexInjectionSchema` | Requires valid `pathRegex` and `pathReplacement` containing `{value}` [packages/api/src/validations/secret.ts:49-64]() |

The `buildInjectionConfig` helper translates validated input shapes into Prisma JSON values (`Prisma.InputJsonValue`) for storage [packages/api/src/services/secret-service.ts:46-74]().

Sources: `packages/api/src/services/secret-service.ts:46-74](), [packages/api/src/validations/secret.ts:17-74]()`

---

## Pattern Matching and Host Validation

To prevent credential leakage across distinct owners or public suffixes, the control plane enforces strict wildcard shapes via `wildcardShapeError` [packages/api/src/validations/secret.ts:168-183](). Wildcards must be whole labels, and every label after the first wildcard must be literal [packages/api/src/validations/secret.ts:168-183]().

### Code Entity Mapping: Secret Configuration and Validation
The following diagram bridges natural language secret configurations to their corresponding TypeScript validation and service functions.

Title: "Secret Configuration Code Entity Mapping"
```mermaid
graph TD
    UserUI[""Web UI / Server Action""] -->|submits| CreateSecretInput[""CreateSecretInput (secret.ts)""]
    CreateSecretInput -->|validated by| InjectionConfigSchema[""injectionConfigSchema (secret.ts)""]
    InjectionConfigSchema -->|processed by| BuildInjectionConfig[""buildInjectionConfig (secret-service.ts)""]
    BuildInjectionConfig -->|persists| PrismaJson[""Prisma.InputJsonValue (Database)""]
    
    subgraph ValidationModule ["packages/api/src/validations/secret.ts"]
        HeaderSch[""headerInjectionSchema""]
        ParamSch[""paramInjectionSchema""]
        PathTplSch[""pathTemplateInjectionSchema""]
        PathRegSch[""pathRegexInjectionSchema""]
        WildcardChk[""wildcardShapeError()""]
    end
    
    InjectionConfigSchema --> HeaderSch
    InjectionConfigSchema --> ParamSch
    InjectionConfigSchema --> PathTplSch
    InjectionConfigSchema --> PathRegSch
    CreateSecretInput --> WildcardChk
```
Sources: `packages/api/src/services/secret-service.ts:46-74](), [packages/api/src/validations/secret.ts:17-74]()`

---

## Path Safety and Verification

When a secret is injected directly into a URL path (`pathTemplate` or `pathRegex`), an inline value containing path-structural characters could alter request routing. 

The `isPathSafeValue` function checks that plaintext values do not contain `/`, `?`, `#`, `%`, whitespace, or control characters [packages/api/src/validations/secret.ts:131-137](). This write-time validation gives immediate feedback in the API layer [packages/api/src/services/secret-service.ts:80-96](), while the gateway provides an authoritative runtime guard [packages/api/src/validations/secret.ts:125-130]().

Sources: `packages/api/src/services/secret-service.ts:80-96](), [packages/api/src/validations/secret.ts:125-137]()`

---

## Gateway Matching and Injection Flow

When an agent request flows through the proxy, the gateway extracts context, matches host/path patterns, and applies the appropriate injection rules.

### Code Entity Mapping: Gateway Proxy Forwarding & Injection
The following diagram associates the proxy forwarding pipeline with internal functions handling request inspection and header modifications.

Title: "Gateway Request Forwarding and Injection Pipeline"
```mermaid
flowchart TD
    Incoming[""hyper::Request (Client)""] --> ForwardReq[""forward_request (forward.rs)""]
    ForwardReq --> ExtractToken[""extract_agent_token()""]
    ExtractToken --> MatchRules[""Match Host & Path Patterns""]
    MatchRules --> CheckGrant[""Verify Agent Grants""]
    CheckGrant --> ApplyInject[""Apply Header / Param / Path Injections""]
    ApplyInject --> Upstream[""Upstream Server Target""]
    
    subgraph ProxyCrate ["apps/gateway/crates/proxy/src/forward.rs"]
        ForwardReq
        ExtractToken
        MatchRules
    end
```
Sources: `apps/gateway/crates/proxy/src/forward.rs:49-55](), [apps/gateway-e2e/tests/inject.test.ts:10-31]()`

---

## Specialized Injections & Testing

Integration test suites in `apps/gateway-e2e` verify header formatting (`valueFormat: "Bearer {value}"`), path scoping, and proper cleanup of client-supplied credentials [apps/gateway-e2e/tests/inject.test.ts:34-74](). Upstream timeout deadlines and sanitization rules are similarly enforced to ensure failed or silent upstreams return bounded errors without leaking transport details [apps/gateway-e2e/tests/upstream-timeout.test.ts:85-155]().

Sources: `apps/gateway-e2e/tests/inject.test.ts:34-74](), [apps/gateway-e2e/tests/upstream-timeout.test.ts:85-155]()`

---

# Page: Agent Management

# Agent Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-agents.ts](apps/web/src/hooks/use-agents.ts)
- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [packages/api/src/routes/agents.ts](packages/api/src/routes/agents.ts)
- [packages/api/src/routes/container-config.ts](packages/api/src/routes/container-config.ts)
- [packages/api/src/services/agent-service.ts](packages/api/src/services/agent-service.ts)
- [packages/api/src/validations/agent.ts](packages/api/src/validations/agent.ts)

</details>



This page serves as the parent overview for agent lifecycle management within OneCLI. Agents represent autonomous AI systems, background workers, or human-driven chat sessions that interact with external APIs through the Rust credential-injection gateway [packages/api/src/services/agent-service.ts:26-45](). 

As a parent page, this document provides a high-level summary of agent identity, token provisioning, and container configuration, while delegating specific operational planes—such as grants, conversations, approvals, and persistent capabilities—to dedicated child pages.

---

## Agent Concept and Data Model

Agents are managed within workspaces and identified by unique URL-safe slugs and `aoc_`-prefixed access tokens [packages/api/src/services/agent-service.ts:26-31](). OneCLI supports both "Bring Your Own" (`byo`) external agents and fully managed "Hosted" (`hosted`) agents running inside sandboxes [packages/api/src/validations/agent.ts:6-7]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Agent Entity Model"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    subgraph "CodeEntitySpace"
        DB["@onecli/db: Agent Model"]
        Validation["packages/api/src/validations/agent.ts:createAgentSchema"]
        Service["packages/api/src/services/agent-service.ts:createAgent"]
    end

    User["Dashboard User / API Client"] -->|POST /v1/agents| Validation
    Validation -->|Parsed Input| Service
    Service -->|Prisma Write| DB
```
**Sources:**
- [packages/api/src/services/agent-service.ts:26-45]()
- [packages/api/src/validations/agent.ts:1-7]()

The `Agent` schema tracks identity metadata, execution harnesses, and instructions for hosted workloads [packages/api/src/validations/agent.ts:33-61](). The legacy concept of a global "default agent" has been retired, requiring all clients to explicitly reference an agent identifier [packages/api/src/routes/agents.ts:118-126]().

---

## Container Configuration and Proxy Authentication

When an agent runtime or runner initializes, it requests environment injection parameters via `GET /container-config` [packages/api/src/routes/container-config.ts:34-39](). The API control plane resolves the agent identifier, verifies workspace permissions, and compiles the necessary proxy URLs, access tokens, and CA certificates [packages/api/src/routes/container-config.ts:48-114]().

```mermaid
sequenceDiagram
    participant SDK as "Agent SDK / Runner"
    participant Route as "packages/api/src/routes/container-config.ts"
    participant Service as "packages/api/src/services/container-config-service.ts"
    
    SDK->>Route: "GET /v1/container-config?agent=my-agent"
    Route->>Service: "resolveContainerConfigAgent(workspaceId, 'my-agent')"
    Service-->>Route: "Agent resolved with accessToken"
    Route->>Service: "buildContainerConfig(agent, workspaceId)"
    Service-->>Route: "Proxy environment & CA cert payload"
    Route-->>SDK: "JSON response (HTTP_PROXY, ONECLI_AGENT_TOKEN)"
```
**Sources:**
- [packages/api/src/routes/container-config.ts:34-126]()
- [packages/api/src/services/container-config-service.ts:48-51]()

---

## Child Pages Overview

Agent capabilities and operational flows branch out into specialized domains. For detailed information, consult the following child pages:

- **[Agent Grants](#5.1)** — Covers per-agent credential access using the attach model, granting connections and secrets, the allow/ask/block tri-state, and how grants compile into gateway policy rules.
- **[Conversations, Turns & Chat](#5.2)** — Explores the conversation plane, including `Conversation` and `Turn` data models, turn lifecycles, sequence numbers, transcript rendering, live replay in the chat UI, and transcript streaming.
- **[Approvals](#5.3)** — Details the human-in-the-loop approval mechanism, handling approval requests from the gateway or agents, dashboard popovers, action rows, and channel-based interactive approval cards.
- **[Agent Memory, Skills & Crons](#5.4)** — Documents persistent agent memories, skill packages (including the built-in gateway skill), and scheduled cron jobs, along with their database models, API routes, and sandbox synchronization routines.

**Sources:**
- [apps/web/src/lib/actions/agents.ts:16-67]()
- [packages/api/src/routes/agents.ts:40-64]()

---

# Page: Agent Grants

# Agent Grants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-agents.ts](apps/web/src/hooks/use-agents.ts)
- [packages/api/src/ee/testing/gateway-enforce-seed.ts](packages/api/src/ee/testing/gateway-enforce-seed.ts)
- [packages/api/src/routes/agents.ts](packages/api/src/routes/agents.ts)
- [packages/api/src/routes/container-config.ts](packages/api/src/routes/container-config.ts)
- [packages/api/src/services/agent-service.ts](packages/api/src/services/agent-service.ts)
- [packages/api/src/validations/agent.ts](packages/api/src/validations/agent.ts)

</details>



Agent Grants define the per-agent credential access model (referred to in the codebase as the **attach-model**). This system controls which specific `Secret` and `AppConnection` entities an AI agent is permitted to use when proxying traffic through the OneCLI Gateway.

## Overview

The grant system ensures that agents only access credentials they explicitly need. Unlike traditional global credential pools, OneCLI evaluates access on a per-agent basis. When an agent initiates a connection, the Gateway resolves a set of injection instructions by compiling the published policy rules associated with that agent's identity.

### The Attach Model
The "attach-model" is the architectural pattern where credentials (`Secret` and `AppConnection` records) are explicitly bound to an `Agent` identity via `PolicyRuleV2` structures [packages/api/src/ee/testing/gateway-enforce-seed.ts:66-70](). 

Sources: [packages/api/src/ee/testing/gateway-enforce-seed.ts:66-70]()

## Permission States (Tri-state System)

OneCLI utilizes a tri-state permission system to manage how agents interact with credentials and network targets:

| State | Gateway Behavior |
| :--- | :--- |
| **Allow** | The request is permitted, and if a grant exists, credentials are automatically injected into request headers or payloads. |
| **Ask** | The request is paused, and a manual approval is required via the dashboard before the Gateway proceeds. |
| **Block** | The Gateway immediately terminates the request and returns a `403`-equivalent error response. |

In the API control plane, these actions are represented in the `PolicyRuleV2` model, where the `action` field handles allow/block behavior and associated flags trigger the "Ask" state [packages/api/src/ee/testing/gateway-enforce-seed.ts:68-68]().

Sources: [packages/api/src/ee/testing/gateway-enforce-seed.ts:68-68]()

## Data Flow: From Grant to Injection

Granting access involves establishing relations between an `Agent` and target resources via policy rules and identity mappings.

### 1. Identity Matching
The Gateway identifies the agent using the `accessToken` extracted from proxy requests. On the control-plane side, agents are uniquely identified by their `identifier` string and internal UUID `id` [packages/api/src/services/agent-service.ts:44-51]().

### 2. Automatic Grants (LLM Keys)
When a hosted or standard agent is created via `createAgent`, the system automatically attempts to attach default LLM keys using `autoAttachLlmKeys` [packages/api/src/services/agent-service.ts:17-17](), [packages/api/src/services/agent-service.ts:171-176]().

### 3. Target Resolution
Grants link an `Agent` identity to specific targets:
*   **Secret**: A specific named secret record [packages/api/src/ee/testing/gateway-enforce-seed.ts:70-70]().
*   **Connection**: An OAuth app connection record (`AppConnection`) [packages/api/src/ee/testing/gateway-enforce-seed.ts:69-69]().

### Diagram: Grant Compilation to Code Entities
This diagram bridges Natural Language grant configuration to the corresponding code entities and database models.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User grants Anthropic Key to coding-agent"]
    end

    subgraph "Code_Entity_Space_API_DB"
        Agent["Agent (id, identifier)"]
        PolicyRule["PolicyRuleV2 (action=allow)"]
        Identity["PolicyRuleIdentity (agentId)"]
        Target["PolicyRuleTarget (secretId/connectionId)"]
    end

    subgraph "Code_Entity_Space_Services"
        GrantSvc["autoAttachLlmKeys"]
        AgentSvc["createAgent"]
        ContainerSvc["buildContainerConfig"]
    end

    User --> AgentSvc
    AgentSvc --> GrantSvc
    GrantSvc --> PolicyRule
    PolicyRule --> Identity
    PolicyRule --> Target
    Identity --> Agent
    ContainerSvc --> PolicyRule
```
*Sources: [packages/api/src/services/agent-service.ts:17-17](), [packages/api/src/services/agent-service.ts:171-176](), [packages/api/src/ee/testing/gateway-enforce-seed.ts:66-70](), [packages/api/src/routes/container-config.ts:109-114]()*

## Compiling Grants to Policy Rules

Grants are compiled directly into policy rules (`PolicyRuleV2`, `PolicyRuleIdentity`, `PolicyRuleTarget`), allowing OneCLI to enforce secret access with the same engine used for network traffic rules [packages/api/src/ee/testing/gateway-enforce-seed.ts:66-68]().

### Injection Selection vs. Enforcement
*   **Enforcement**: Handled by the Gateway policy engine to validate target reachability and actions.
*   **Selection**: Handled by `buildContainerConfig` and related resolver functions to assemble runtime environment variables [packages/api/src/routes/container-config.ts:109-114]().

Sources: [packages/api/src/routes/container-config.ts:109-114](), [packages/api/src/ee/testing/gateway-enforce-seed.ts:66-68]()

## Implementation Details

### Key Functions and Routes
*   **`resolveContainerConfigAgent`**: Resolves the agent requesting container settings, validating explicit identifiers against the workspace [packages/api/src/routes/container-config.ts:48-51]().
*   **`listAgentsWithGrantsSummary`**: A projection service used by the API to list agents alongside their attached connection summaries [packages/api/src/routes/agents.ts:57-61]().
*   **`containerConfigRoutes`**: Hono route handler managing `GET /container-config` and validating agent existence errors such as `AGENT_NOT_FOUND` or `AGENT_REQUIRED` [packages/api/src/routes/container-config.ts:23-38](), [packages/api/src/routes/container-config.ts:63-89]().

### Dashboard Interaction and Cache Invalidation
The Next.js web application manages agent creation and grants via hooks like `useCreateAgent` [apps/web/src/hooks/use-agents.ts:57-79](). Upon mutating agents or grants, mutations invalidate the root queries and flush the gateway cache via `invalidateGatewayCache` [apps/web/src/hooks/use-agents.ts:62-72]().

### Diagram: Container Config Resolution Flow
```mermaid
sequenceDiagram
    participant SDK as "AgentRunner / SDK"
    participant Route as "containerConfigRoutes"
    participant Service as "resolveContainerConfigAgent"
    participant DB as "PrismaClient"

    SDK->>Route: GET /v1/container-config?agent=my-agent
    Route->>Service: resolveContainerConfigAgent(workspaceId, agentIdentifier)
    Service->>DB: db.agent.findFirst(identifier)
    DB-->>Service: Agent Record
    Service->>DB: findInjectableSecretOfType()
    DB-->>Service: Granted Secrets & Connections
    Service-->>Route: Resolution Success / Config Payload
    Route-->>SDK: JSON Configuration Response
```
*Sources: [packages/api/src/routes/container-config.ts:34-126](), [packages/api/src/services/agent-service.ts:160-169]()`

---

# Page: Conversations, Turns & Chat

# Conversations, Turns & Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/mirror.test.ts](apps/channel-adapter/src/mirror.test.ts)
- [apps/gateway-e2e/tests/session-cookie.test.ts](apps/gateway-e2e/tests/session-cookie.test.ts)
- [apps/gateway-e2e/tests/unlicensed.test.ts](apps/gateway-e2e/tests/unlicensed.test.ts)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/activity-line.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/activity-line.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/direct-thread-section.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/direct-thread-section.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.test.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.test.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/lib/chat/transcript.test.ts](apps/web/src/lib/chat/transcript.test.ts)
- [apps/web/src/lib/chat/transcript.ts](apps/web/src/lib/chat/transcript.ts)
- [packages/agent-protocol/src/index.ts](packages/agent-protocol/src/index.ts)
- [packages/api/src/services/channels/providers/slack/session-root.test.ts](packages/api/src/services/channels/providers/slack/session-root.test.ts)
- [packages/api/src/services/conversation.pg.test.ts](packages/api/src/services/conversation.pg.test.ts)
- [packages/api/src/services/turn-service.ts](packages/api/src/services/turn-service.ts)
- [packages/api/src/validations/conversation.ts](packages/api/src/validations/conversation.ts)

</details>



## Purpose and Scope
This page details the conversation plane in OneCLI, which manages interactions between users (or automation sources) and sandboxed AI agents. It covers the `Conversation` and `Turn` data models, atomic sequence numbering (`seq`), the turn lifecycle (including active, unsettled, and mid-run follow-up states), the transcript streaming architecture governed by the delta law, and client-side transcript rendering in the dashboard chat UI via `foldTranscript` and `TurnBlock`.

---

## 1. Conversation & Turn Models & Sequence Architecture

The conversation plane relies on PostgreSQL for strict concurrency control, transactional isolation, and event ordering. A conversation contains an ordered sequence of turns, and each turn records messages, metadata, attachments, and execution status.

### The One-Active-Turn Invariant
Concurrent posts to the same conversation are strictly fenced by a PostgreSQL partial unique index (`turns_one_active_per_conversation`) that permits at most one turn in an active state (`queued`, `dispatched`, `running`) per conversation [packages/api/src/services/conversation.pg.test.ts:22-26] [packages/api/src/validations/conversation.ts:36-61]. Two concurrent posts cannot both acquire the lock, preventing race conditions during message dispatch.

### Atomic Sequence Numbers (`seq`)
Events emitted during a turn are assigned a monotonically increasing sequence number (`seq`) allocated atomically from the conversation row via an atomic increment holding a row lock until commit [packages/api/src/services/turn-service.ts:58-61]. This guarantees that event numbers match their commit order, allowing live-tail readers to fetch historical events up to a given sequence number and stream subsequent events without skipping late-committing rows [packages/api/src/services/conversation.pg.test.ts:24-26].

```mermaid
graph TD
    Client["Client POST /turns"] -->|Acquires Row Lock| DB["PostgreSQL Database"]
    DB -->|Checks Partial Unique Index| Index["turns_one_active_per_conversation"]
    Index -->|Validates Single Active Turn| Commit["Commit & Allocate seq"]
    Commit -->|Emits Event| EventBus["Event Bus / Stream"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    %% Sources: packages/api/src/services/conversation.pg.test.ts:22-26, packages/api/src/services/turn-service.ts:58-61
```
*Sources: [packages/api/src/services/conversation.pg.test.ts:22-26](), [packages/api/src/services/turn-service.ts:58-61]()*

---

## 2. Turn Lifecycle & Follow-Up Mechanics

Turns progress through a well-defined lifecycle represented by `TURN_STATUSES` [packages/api/src/validations/conversation.ts:41-50]. 

### Lifecycle States
* **`queued`**: The message has been accepted, and the sandbox is either waking up or waiting for dispatcher assignment.
* **`dispatched`**: Claimed by a runner under `SKIP LOCKED` [packages/api/src/services/conversation.pg.test.ts:27-28].
* **`running`**: Active execution inside the sandbox harness (`jcode`).
* **`done`** / **`failed`** / **`aborted`**: Terminal states marking successful completion, error termination, or user cancellation.
* **`joining`** / **`joined`**: Mid-run follow-up states.

### Follow-Up Steering Arc
When a user sends a message while a turn is already active, it spawns a follow-up row (`joining`). This row steers directly into the active run without violating the one-active-turn invariant. Once consumed by the harness, the follow-up settles to `joined` or gets promoted to `queued` if unprocessed [packages/api/src/validations/conversation.ts:36-40].

| Status Category | Included Statuses | Description |
| :--- | :--- | :--- |
| **Active Set** | `queued`, `dispatched`, `running` | Occupies the conversation and triggers the partial unique index guard [packages/api/src/validations/conversation.ts:57-61]. |
| **Unsettled Set** | `queued`, `dispatched`, `running`, `joining` | Indicates the user is still owed an outcome, used by web polling predicates [packages/api/src/validations/conversation.ts:68-71]. |
| **Terminal Set** | `done`, `failed`, `aborted` | Finalized turns where execution has concluded. |

```mermaid
graph TD
    Start["User Sends Message"] --> Queued["TurnState: queued"]
    Queued --> Dispatched["TurnState: dispatched"]
    Dispatched --> Running["TurnState: running"]
    Running -->|Success| Done["TurnState: done"]
    Running -->|Error| Failed["TurnState: failed"]
    Running -->|Cancel| Aborted["TurnState: aborted"]
    
    Running -->|Follow-up Sent| Joining["TurnState: joining"]
    Joining -->|Consumed| Joined["TurnState: joined"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    %% Sources: packages/api/src/validations/conversation.ts:41-71
```
*Sources: [packages/api/src/validations/conversation.ts:41-71]()*

---

## 3. Transcript Streaming & Durability (The Delta Law)

The transcript architecture distinguishes between **ephemeral deltas** (which stream to live clients and vanish) and **durable records** (which persist in the database).

### The Durability Map
Controlled by `DURABILITY` in `turn-service.ts`, event types are explicitly declared as persistent or transient [packages/api/src/services/turn-service.ts:74-102]:
* **Ephemeral (`false`)**: `text.delta`, `thinking.delta`, `message.joined`. Storing raw deltas would create thousands of rows for a single paragraph.
* **Durable (`true`)**: `turn.started`, `tool.started`, `tool.finished`, `approval.pending`, `turn.done`, `error`, `text`, `notice`.

### NUL Byte Sanitization
To prevent PostgreSQL transaction rollbacks caused by binary data or control characters in agent outputs or tool results, the control plane sanitizes payloads using `withoutNulBytes` before database insertion [packages/api/src/services/turn-service.ts:123-137].

```mermaid
graph TD
    Event["AgentEvent from Harness"] --> Check["DURABILITY check in turn-service.ts"]
    Check -->|Ephemeral: text.delta, thinking.delta| StreamOnly["Broadcast to EventBus / WebSocket"]
    Check -->|Durable: text, tool.finished, error| Sanitize["withoutNulBytes() Sanitization"]
    Sanitize --> DBStore["Persist into Prisma Transcript Store"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    %% Sources: packages/api/src/services/turn-service.ts:74-137
```
*Sources: [packages/api/src/services/turn-service.ts:74-137]()*

---

## 4. Chat UI & Transcript Rendering

The Next.js dashboard renders chat transcripts using pure utility functions in `apps/web/src/lib/chat/transcript.ts` paired with React components like `TurnBlock` and `DirectThreadSection`.

### Transcript Folding (`foldTranscript`)
The `foldTranscript` function converts a flat array of `TurnEvent` objects into an array of `RenderedTurn` views [apps/web/src/lib/chat/transcript.ts:105-124]. 
* **The Replacement Rule**: A durable `text` event replaces `liveText` entirely rather than appending to it [apps/web/src/lib/chat/transcript.ts:135-141]. This prevents duplicate rendering between live deltas and historical records.
* **Work Logs**: Tool calls and narration segments are interleaved in true stream order (`WorkItem`), providing a live execution log while a turn is active [apps/web/src/lib/chat/transcript.ts:39-60].

### Component Architecture
* **`DirectThreadSection`**: Manages the mounted direct thread, latches anchors for bounded stream replays, and coordinates polling, attachments, and abort actions [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/direct-thread-section.tsx:54-125].
* **`TurnBlock`**: Renders user bubbles, mid-run follow-ups, tool call disclosures, error notices, and markdown answers (`ChatMarkdown`) [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/agents/[agentId]/chat/_components/turn-block.tsx:64-118].
* **`ActivityLine`**: Displays agent status with visual cues (dimmed weight, pulse animation, italic styling) during execution [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/activity-line.tsx:30-55].

```mermaid
graph TD
    Events["TurnEvent[] from API"] --> Fold["foldTranscript() in transcript.ts"]
    Fold --> Rendered["RenderedTurn[]"]
    Rendered --> TB["TurnBlock Component"]
    TB --> UB["UserBubble / FollowUps"]
    TB --> WL["Work Log / ToolCallRow"]
    TB --> MD["ChatMarkdown (Answer Bubble)"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    %% Sources: apps/web/src/lib/chat/transcript.ts:105-124, apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx:64-118
```
*Sources: [apps/web/src/lib/chat/transcript.ts:105-124](), [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx:64-118]()*

---

## 5. Natural Language Space to Code Entity Space

The following diagrams map conceptual conversation operations to specific functions, database constraints, and route files in the codebase.

### Diagram: Turn Execution and Storage Bridge
```mermaid
graph TD
    UserAction["User Types Message in UI"] -->|POST /conversations/:id/turns| Route["api-server Route Handler"]
    Route -->|Calls Service| TurnSvc["turn-service.ts: createTurn()"]
    TurnSvc -->|Enforces Invariant| DBIndex["PostgreSQL Index: turns_one_active_per_conversation"]
    TurnSvc -->|Allocates seq| DBSeq["Conversation Row seq Counter"]
    TurnSvc -->|Dispatches Work| Runner["runner-service.ts / Sandbox Supervisor"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    %% Sources: packages/api/src/services/turn-service.ts:58-61, packages/api/src/services/conversation.pg.test.ts:22-26
```
*Sources: [packages/api/src/services/turn-service.ts:58-61](), [packages/api/src/services/conversation.pg.test.ts:22-26]()*

### Diagram: Transcript Rendering Pipeline Bridge
```mermaid
graph TD
    Stream["useConversationStream Hook"] -->|Receives WebSocket Events| Merge["mergeEvents() in transcript.ts"]
    Merge --> Fold["foldTranscript() in transcript.ts"]
    Fold --> State["RenderedTurn State Object"]
    State --> Component["TurnBlock Component in turn-block.tsx"]
    Component --> UI["DOM Node Rendered in Chat UI"]

    subSources["Sources"]
    style subSources fill:none,stroke:none
    %% Sources: apps/web/src/lib/chat/transcript.ts:105-124, apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx:64-118
```
*Sources: [apps/web/src/lib/chat/transcript.ts:105-124](), [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx:64-118]()*

---

# Page: Approvals

# Approvals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-approvals.ts](apps/web/src/hooks/use-approvals.ts)
- [apps/web/src/lib/api/approvals.ts](apps/web/src/lib/api/approvals.ts)
- [apps/web/src/lib/api/channel-approvals.ts](apps/web/src/lib/api/channel-approvals.ts)
- [apps/web/src/lib/components/approvals/action-approval-row.tsx](apps/web/src/lib/components/approvals/action-approval-row.tsx)
- [apps/web/src/lib/components/approvals/approval-actions.tsx](apps/web/src/lib/components/approvals/approval-actions.tsx)
- [apps/web/src/lib/components/approvals/approvals-popover.test.tsx](apps/web/src/lib/components/approvals/approvals-popover.test.tsx)

</details>



The human-in-the-loop approval loop provides governance over agent behaviors by intercepting high-risk outbound network requests and channel-level actions, surfacing them through a unified dashboard inbox ("the one inbox"), and resolving them via direct gateway calls or typed API mutations.

---

## 1. Overview of Approval Types

OneCLI handles two distinct classes of runtime approvals:
1. **Gateway Prompts**: Network-level interception where agents attempt outbound HTTP calls that match strict policy rules (e.g., `ask` actions). The gateway halts the TCP/HTTP request, creates a held request record, and polls or exposes it via `apps/web/src/lib/api/approvals.ts` [apps/web/src/lib/api/approvals.ts:1-77]().
2. **Channel Actions & Reach Asks**: App-layer messaging operations or external person contact requests originating from channel adapters (e.g., Slack integrations). These are managed via `apps/web/src/lib/api/channel-approvals.ts` [apps/web/src/lib/api/channel-approvals.ts:1-43]().

Sources: [apps/web/src/lib/api/approvals.ts:1-77](), [apps/web/src/lib/api/channel-approvals.ts:1-43]()

---

## 2. Gateway Approvals and Long-Polling

Gateway approvals are retrieved directly from the Rust gateway API rather than the Hono control plane [apps/web/src/lib/api/approvals.ts:1-8](). 

### Client Implementation
The client queries `GET /v1/approvals/pending` on the gateway and handles decision submissions via `POST /v1/approvals/:id/decision` [apps/web/src/lib/api/approvals.ts:48-100](). The `PendingApproval` interface contains the request's HTTP method, URL, host, path, headers, body preview, structured summary, and agent metadata [apps/web/src/lib/api/approvals.ts:26-40]().

### React Query Hooks
The hook `usePendingApprovals` manages live synchronization with the gateway [apps/web/src/hooks/use-approvals.ts:31-61](). Because the gateway long-polls requests (holding idle connections for ~30 seconds), the hook implements a dynamic `refetchInterval`:
- When the list is empty, it polls rapidly (`1s`) to catch new long-poll releases [apps/web/src/hooks/use-approvals.ts:49-54]().
- When approvals are pending, it backs off to `5s` [apps/web/src/hooks/use-approvals.ts:52-54]().
- When errors occur (e.g., gateway restart), it backs off to `30s` to prevent busy-looping [apps/web/src/hooks/use-approvals.ts:49-51]().

Decision mutations (`useDecideApproval`) perform optimistic updates by removing the item from the local cache immediately, rolling back on error, and returning a `DecisionOutcome` (`delivered` or `already_settled`) [apps/web/src/hooks/use-approvals.ts:100-146]().

```mermaid
graph TD
    A["usePendingApprovals"] -->|GET /v1/approvals/pending| B["gatewayGet"]
    B -->|Long-poll ~30s| C["Rust Gateway"]
    C -->|Response / Held Request| D["PendingApproval[]"]
    E["ApprovalActions"] -->|useDecideApproval| F["decide"]
    F -->|POST /v1/approvals/id/decision| C
```
*Sources: [apps/web/src/lib/api/approvals.ts:1-100](), [apps/web/src/hooks/use-approvals.ts:31-146]()*, [apps/web/src/lib/components/approvals/approval-actions.tsx:23-105]()

---

## 3. Channel Approvals and Action Rows

Channel approvals consist of `PendingActionApprovalItem` (one-shot tool or message actions) and `PendingReachAskItem` (space/external user contact permissions) [apps/web/src/lib/api/channel-approvals.ts:6-37]().

### Action Approval Rows
The component `ActionApprovalRow` renders pending action approvals inside the dashboard popover [apps/web/src/lib/components/approvals/action-approval-row.tsx:31-202](). It supports:
- Inline approval and rejection [apps/web/src/lib/components/approvals/action-approval-row.tsx:84-117]().
- A details dialog showing full text and policy options [apps/web/src/lib/components/approvals/action-approval-row.tsx:119-166]().
- An "Approve + always allow" shortcut when `offersAlwaysAllow` is true [apps/web/src/lib/components/approvals/action-approval-row.tsx:13-13], [apps/web/src/lib/components/approvals/action-approval-row.tsx:150-159]().
- A rejection dialog allowing users to input an optional steering reason passed back verbatim to the agent [apps/web/src/lib/components/approvals/action-approval-row.tsx:168-202]().

```mermaid
graph TD
    A["PendingChannelApprovalItem"] -->|kind: action| B["ActionApprovalRow"]
    A -->|kind: reach| C["ReachAskRow"]
    B -->|useDecideChannelAction| D["listPendingChannelApprovals"]
    B -->|Details/Reject Dialog| E["DialogContent"]
    E -->|approve_always| F["Workspace Policy Update"]
```
*Sources: [apps/web/src/lib/api/channel-approvals.ts:1-43](), [apps/web/src/lib/components/approvals/action-approval-row.tsx:31-202]()*, [apps/web/src/hooks/use-approvals.ts:148-176]()

---

## 4. The Unified Approvals Inbox

The dashboard aggregates gateway prompts, action approvals, and reach asks into a single age-sorted inbox (`ApprovalsPopover`) [apps/web/src/lib/components/approvals/approvals-popover.test.tsx:9-117](). 

It combines queries from `usePendingApprovals` and `usePendingChannelApprovals`, sorting items chronologically by `createdAt` so that oldest requests appear first regardless of their underlying subsystem [apps/web/src/lib/components/approvals/approvals-popover.test.tsx:56-94]().

Sources: [apps/web/src/lib/components/approvals/approvals-popover.test.tsx:9-117](), [apps/web/src/hooks/use-approvals.ts:31-165]()

---

# Page: Agent Memory, Skills & Crons

# Agent Memory, Skills & Crons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hosted-e2e/src/v1.ts](apps/hosted-e2e/src/v1.ts)
- [apps/hosted-e2e/tests/cron.test.ts](apps/hosted-e2e/tests/cron.test.ts)
- [apps/hosted-e2e/tests/live-swarm-wake.test.ts](apps/hosted-e2e/tests/live-swarm-wake.test.ts)
- [apps/hosted-e2e/tests/wake-delivery.test.ts](apps/hosted-e2e/tests/wake-delivery.test.ts)
- [apps/sandbox-supervisor/src/capabilities/crons.test.ts](apps/sandbox-supervisor/src/capabilities/crons.test.ts)
- [apps/sandbox-supervisor/src/capabilities/crons.ts](apps/sandbox-supervisor/src/capabilities/crons.ts)
- [apps/sandbox-supervisor/src/harness/background-merge.test.ts](apps/sandbox-supervisor/src/harness/background-merge.test.ts)
- [apps/sandbox-supervisor/src/harness/background-merge.ts](apps/sandbox-supervisor/src/harness/background-merge.ts)
- [apps/sandbox-supervisor/src/harness/jcode-background.ts](apps/sandbox-supervisor/src/harness/jcode-background.ts)
- [apps/sandbox-supervisor/src/supervisor.steering.test.ts](apps/sandbox-supervisor/src/supervisor.steering.test.ts)
- [packages/api/src/lib/better-auth.ts](packages/api/src/lib/better-auth.ts)
- [packages/api/src/lib/skills/gateway-skill.ts](packages/api/src/lib/skills/gateway-skill.ts)
- [packages/api/src/routes/skill.ts](packages/api/src/routes/skill.ts)
- [packages/api/src/services/due-work.ts](packages/api/src/services/due-work.ts)
- [packages/api/src/services/follow-ups.pg.test.ts](packages/api/src/services/follow-ups.pg.test.ts)
- [packages/api/src/services/sandbox-service.ts](packages/api/src/services/sandbox-service.ts)

</details>



## Purpose and Scope

This page covers the technical architecture of agent persistent memory, dynamic skill packages (with a deep dive into the OneCLI gateway skill), and scheduled agent background tasks (crons). It details how agent home state is synchronized, how instruction fragments and platform tools are supplied to agent sandboxes, and how automated tasks execute and report back to origin threads through the control plane.

Sources: [packages/api/src/lib/skills/gateway-skill.ts:1-167](), [apps/sandbox-supervisor/src/capabilities/crons.ts:1-100]()

---

## 1. Agent Memory & State Synchronization

Agent memory in OneCLI relies on durable storage and sandbox-side sync mechanisms. Sandboxes maintain local home directories that persist agent working state, configuration, and generated files across turns.

State synchronization between the control plane and runner-hosted sandboxes uses generation numbers (`homeAppliedGeneration`) and lifecycle events (`home.synced`) handled in sandbox services [packages/api/src/services/sandbox-service.ts:157-181](). When a sandbox starts or updates, the control plane constructs a spawn payload containing necessary environment variables, certificates, and credential stubs [packages/api/src/services/sandbox-service.ts:122-148]().

```mermaid
graph TD
    sub5[""Sandbox Lifecycle State""] -->|"home.synced"| code1["applyRunnerEvent in sandbox-service.ts"]
    sub5 -->|"Generation Check"| code2["buildSandboxStartPayload in sandbox-service.ts"]
```

Sources: [packages/api/src/services/sandbox-service.ts:1-181]()

---

## 2. Skill Packages & The Gateway Skill

Skills dynamically extend agent capabilities by injecting markdown instructions and tool definitions into the agent harness. The central skill in OneCLI is the **gateway skill**, which instructs the agent to route outbound HTTPS traffic through the transparent OneCLI proxy (`HTTPS_PROXY`).

The gateway skill API is exposed via a Hono router (`packages/api/src/routes/skill.ts`) protected by session authentication middleware [packages/api/src/routes/skill.ts:6-19](). It serves markdown documentation that teaches the agent how to handle credential errors, create credential stubs (`"onecli-managed"`), and extract connection URLs when an app is not connected [packages/api/src/lib/skills/gateway-skill.ts:30-167]().

```mermaid
graph TD
    sub1[""Natural Language: Agent Requests Gateway Skill""] -->|"GET /skill/gateway"| code1["skillRoutes in packages/api/src/routes/skill.ts"]
    code1 -->|"Loads Template"| code2["getGatewaySkill in packages/api/src/lib/skills/gateway-skill.ts"]
    code2 -->|"Injects Proxy Rules & Stubs"| code3["Markdown Response"]
```

Sources: [packages/api/src/lib/skills/gateway-skill.ts:1-167](), [packages/api/src/routes/skill.ts:1-19]()

---

## 3. Scheduled Agent Crons

Agents can schedule recurring or one-shot tasks using platform tools (`schedule_task`, `list_tasks`, `cancel_task`) defined in the sandbox supervisor capabilities [apps/sandbox-supervisor/src/capabilities/crons.ts:41-100](). 

### Cron Syntax and Execution
The scheduler supports two formats:
1. **Recurring Work**: Standard 5-field cron expressions (minute, hour, day-of-month, month, day-of-week) [apps/sandbox-supervisor/src/capabilities/crons.ts:24-26]().
2. **One-Shot Work**: ISO 8601 local datetime strings for tasks that run once and complete [apps/sandbox-supervisor/src/capabilities/crons.ts:27-31]().

Cron runs execute in dedicated cron-sourced conversations, and their reports are delivered back to the origin thread where the schedule was created [apps/hosted-e2e/tests/cron.test.ts:50-72](). Dueness and dispatch are managed through Postgres-backed polling mechanisms [packages/api/src/services/due-work.ts:24-37]().

```mermaid
graph TD
    sub1[""Natural Language: Schedule Task in Chat""] -->|"schedule_task Tool"| code1["cronsTools in apps/sandbox-supervisor/src/capabilities/crons.ts"]
    code1 -->|"Due Work Poll"| code2["claimDueWork in packages/api/src/services/due-work.ts"]
    code2 -->|"Executes Run"| code3["Cron Conversation in apps/hosted-e2e/tests/cron.test.ts"]
    code3 -->|"Delivers Report"| code4["Origin Thread"]
```

Sources: [packages/api/src/services/due-work.ts:24-37](), [apps/sandbox-supervisor/src/capabilities/crons.ts:1-100](), [apps/hosted-e2e/tests/cron.test.ts:1-154]()

---

# Page: App Connections & Vault Integration

# App Connections & Vault Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/mirror.ts](apps/channel-adapter/src/mirror.ts)
- [packages/api/src/apps/app-permissions/index.ts](packages/api/src/apps/app-permissions/index.ts)
- [packages/api/src/apps/registry.ts](packages/api/src/apps/registry.ts)
- [packages/api/src/lib/app-origin.test.ts](packages/api/src/lib/app-origin.test.ts)
- [packages/api/src/lib/app-origin.ts](packages/api/src/lib/app-origin.ts)
- [packages/api/src/lib/request-origin.ts](packages/api/src/lib/request-origin.ts)
- [packages/api/src/routes/apps-callback-origin.test.ts](packages/api/src/routes/apps-callback-origin.test.ts)
- [packages/api/src/routes/apps.ts](packages/api/src/routes/apps.ts)

</details>



The **App Connections & Vault Integration** subsystem manages high-level authentication, third-party authorization lifecycles (such as OAuth 2.0 flows, token refreshes, and app permissions), and on-demand credential fetching from external vaults like Bitwarden or 1Password. 

The architecture bridges user-facing management workflows in the Next.js dashboard and Hono API control plane with high-performance runtime credential injection in the Rust gateway.

### System Overview

Credential sources extend beyond raw static secrets to include managed application connections and external vault references. The TypeScript API registry defines application metadata, permissions, and routing, while the gateway enforces request-time interception and credential injection.

#### Natural Language to Code Entity Map

| Concept | Code Entity | Responsibility |
|:---|:---|:---|
| **App Catalog** | `getApps()` | Central registry of all supported client-safe integrations (`AppDefinition`) [packages/api/src/apps/registry.ts:125-128](). |
| **App Routes** | `appRoutes()` | Hono control plane handlers for listing, managing, and connecting apps [packages/api/src/routes/apps.ts:78-80](). |
| **Origin Resolver** | `getAppOrigin()` / `getApiCallbackOrigin()` | Derives correct redirect and dashboard origins across single-host and split-host topologies [packages/api/src/lib/request-origin.ts:30-56](). |
| **Permission Registry** | `getAppPermissionDefinition()` | Maps providers to fine-grained tool catalogs and permission levels [packages/api/src/apps/app-permissions/index.ts:82-84](). |

```mermaid
graph TD
    subgraph "TypeScript API Space"
        Registry["registry.ts: getApps()"] --> AppDef["AppDefinition (e.g. github, slack, stripe)"]
        Routes["apps.ts: appRoutes()"] --> ConnSvc["connection-service.ts"]
        Origin["request-origin.ts: getApiCallbackOrigin()"] --> OAuth["OAuth State & Handshake"]
    end

    subgraph "Database Space"
        DB[("Prisma DB: AppConfig / Connection")]
    end

    ConnSvc -. "Queries/Mutates" .-> DB
    AppDef -. "Metadata & Scopes" .-> Routes
```
Sources: [packages/api/src/apps/registry.ts:125-128](), [packages/api/src/routes/apps.ts:78-80](), [packages/api/src/lib/request-origin.ts:30-56](), [packages/api/src/apps/app-permissions/index.ts:82-84]()

---

### OAuth App Connections

OAuth connections allow agents to access third-party services using delegated user identities. OneCLI supports a **Bring Your Own Credentials (BYOC)** model, allowing operators to supply custom OAuth client IDs and secrets.

The API control plane handles authorization handshakes, validates cryptographically signed OAuth states, and manages token storage [packages/api/src/routes/apps.ts:163-185](). Origin resolution helpers like `getApiCallbackOrigin` and `getAppOrigin` ensure that OAuth redirects function correctly even in split-host deployments where the API server and Next.js dashboard run on separate domains [packages/api/src/lib/request-origin.ts:30-56]().

For detailed information on the OAuth authorize/callback flows, signed state verification, and UI integration, see [OAuth App Connections](#6.1).

Sources: [packages/api/src/routes/apps.ts:163-185](), [packages/api/src/lib/request-origin.ts:30-56]()

---

### App Registry & Permission Catalogs

The application registry provides a centralized catalog of supported providers—including GitHub, GitLab, Google Workspace, Slack, Notion, and Stripe—along with their connection requirements and brand assets [packages/api/src/apps/registry.ts:64-123](). 

Each provider is paired with an app-permission catalog that defines granular tool groups and host patterns [packages/api/src/apps/app-permissions/index.ts:86-88](). These definitions govern what outbound requests the Rust gateway can intercept and modify.

For detailed provider definitions, tool catalogs, and host pattern matching, see [App Registry & Permission Catalogs](#6.2).

Sources: [packages/api/src/apps/registry.ts:64-123](), [packages/api/src/apps/app-permissions/index.ts:86-88]()

---

### Vault Integration (Bitwarden / 1Password)

For enterprises requiring external secret management, OneCLI supports direct integration with password managers such as Bitwarden and 1Password. Rather than storing plain or encrypted secrets in the local PostgreSQL database, the system fetches credentials on demand.

The gateway delegates credential resolution to an internal service layer when encountering vault-backed references in outbound proxy requests. 

For setup instructions, pairing procedures, and gateway fetch semantics, see [Vault Integration (Bitwarden / 1Password)](#6.3). References also include `docs/vault-integration.md`.

Sources: [packages/api/src/routes/apps.ts:78-198]()

---

### Connection Management Infrastructure

The dashboard and API control plane expose unified endpoints for inspecting active connections, toggling application availability, and auditing credential usage.

```mermaid
graph LR
    subgraph "Control Plane"
        UI["Next.js Dashboard"] -->|Server Actions| Hono["packages/api/src/routes/apps.ts"]
        Hono --> DB[("Prisma: Connection & AppConfig")]
    end

    subgraph "Execution Plane"
        Gateway["Rust Gateway Proxy"] -->|On-Demand Fetch| Hono
        Gateway -->|Credential Injection| Upstream["Third-Party APIs"]
    end

    DB -.-> Gateway
```
Sources: [packages/api/src/routes/apps.ts:78-198]()

| Component | Responsibility | Source |
|:---|:---|:---|
| `appRoutes` | Hono route definitions for listing apps, connections, and managing states. | [packages/api/src/routes/apps.ts:78-80]() |
| `getRequestOrigin` | Resolves the public scheme and host from incoming requests or proxies. | [packages/api/src/lib/request-origin.ts:30-34]() |
| `getApiCallbackOrigin` | Determines the precise `/v1` OAuth redirect origin across topologies. | [packages/api/src/lib/request-origin.ts:52-56]() |
| `permissionRegistry` | Maps provider identifiers to fine-grained tool and host permission sets. | [packages/api/src/apps/app-permissions/index.ts:76-80]() |

Sources: [packages/api/src/routes/apps.ts:78-198](), [packages/api/src/lib/request-origin.ts:30-56](), [packages/api/src/apps/app-permissions/index.ts:76-80]()

---

# Page: OAuth App Connections

# OAuth App Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/(connect)/app-connect/[provider]/page.tsx](apps/web/src/app/(connect)/app-connect/[provider]/page.tsx)
- [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx](apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx)
- [apps/web/src/app/(connect)/app-connect/_components/credentials-flow.tsx](apps/web/src/app/(connect)/app-connect/_components/credentials-flow.tsx)
- [apps/web/src/lib/actions/app-config.ts](apps/web/src/lib/actions/app-config.ts)
- [packages/api/src/app.ts](packages/api/src/app.ts)
- [packages/api/src/apps/connect-credentials.test.ts](packages/api/src/apps/connect-credentials.test.ts)
- [packages/api/src/apps/connect-credentials.ts](packages/api/src/apps/connect-credentials.ts)
- [packages/api/src/index.ts](packages/api/src/index.ts)
- [packages/api/src/lib/app-origin.test.ts](packages/api/src/lib/app-origin.test.ts)
- [packages/api/src/lib/app-origin.ts](packages/api/src/lib/app-origin.ts)
- [packages/api/src/lib/request-origin.ts](packages/api/src/lib/request-origin.ts)
- [packages/api/src/middleware/auth.ts](packages/api/src/middleware/auth.ts)
- [packages/api/src/providers/index.ts](packages/api/src/providers/index.ts)
- [packages/api/src/providers/types.ts](packages/api/src/providers/types.ts)
- [packages/api/src/routes/apps-callback-origin.test.ts](packages/api/src/routes/apps-callback-origin.test.ts)
- [packages/api/src/routes/apps.ts](packages/api/src/routes/apps.ts)
- [packages/api/src/routes/auth-session.ts](packages/api/src/routes/auth-session.ts)

</details>



OAuth App Connections provide the mechanism for AI agents to securely interact with third-party APIs (such as GitHub, Google Workspace, Slack, or Notion) using delegated authorization protocols. OneCLI acts as an intermediary gateway, orchestrating the OAuth lifecycle, managing token encryption, and abstracting raw credentials so that sandboxed agents interact only via injected headers or proxy routes.

Sources: [packages/api/src/routes/apps.ts:77-161](), [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx:1-50]()

## Overview & Connection Types

The platform supports multiple connection methods implemented through the app registry [packages/api/src/apps/registry.ts:1]() and client-side connect flows [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx:1-50]():

1. **OAuth 2.0**: The standard redirect, code exchange, and token refresh flow [packages/api/src/routes/apps.ts:7-24]().
2. **API Key**: Direct credential submission where users provide static keys or tokens [apps/web/src/app/(connect)/app-connect/_components/credentials-flow.tsx:36-58]().
3. **Credentials Import**: Specialized flows supporting file uploads (e.g., Google Service Account JSON keys) mapped to internal field contracts [apps/web/src/app/(connect)/app-connect/_components/credentials-flow.tsx:18-38]().

### Bring Your Own Credentials (BYOC) & AppConfig
Users can override default platform credentials by providing their own developer application credentials (Client ID and Client Secret) through the `AppConfig` service [packages/api/src/routes/apps.ts:50-57](). The database layer tracks these preferences and connection instances using `AppConfig` and `Connection` models [packages/api/src/routes/apps.ts:87-157]().

Sources: [packages/api/src/routes/apps.ts:50-157](), [apps/web/src/app/(connect)/app-connect/_components/credentials-flow.tsx:18-58]()

## OAuth Flow and Lifecycle

The OAuth connection sequence transitions across the browser dashboard, the Hono control plane API, and the external provider.

### 1. Authorization Initiation
Initiating a connection opens a dashboard popup route at `[provider]/page.tsx` [apps/web/src/app/(connect)/app-connect/[provider]/page.tsx:21-35](). The component evaluates platform env defaults and custom BYOC configurations via `checkAppConfigExists` [apps/web/src/app/(connect)/app-connect/[provider]/page.tsx:36-51](). Once validated, the `ConnectFlow` component redirects the browser to the API authorization route `GET /v1/apps/:id/authorize` [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx:92-110]().

### 2. Signed State & CSRF Protection
To prevent cross-site request forgery and guarantee instance affinity, requests mint a signed state containing a cryptographic nonce and origin using `signOAuthState` and `verifyOAuthState` [packages/api/src/routes/apps.ts:20-24]().

### 3. Token Exchange & Callback
Upon user consent, the provider calls back to the API server. The backend processes the exchange, saves the secure tokens via `connection-service.ts`, and redirects the browser back to the dashboard UI [packages/api/src/routes/apps.ts:38-44]().

```mermaid
sequenceDiagram
    participant Browser as "Browser (Client)"
    participant ConnectPage as "ConnectPage [/app-connect/[provider]/page.tsx]"
    participant ConnectFlow as "ConnectFlow [connect-flow.tsx]"
    participant ApiServer as "ApiServer [/v1/apps/:id/authorize]"
    participant Provider as "OAuthProvider"

    Browser->>ConnectPage: "GET /app-connect/:provider"
    ConnectPage->>ConnectPage: "checkAppConfigExists()"
    ConnectPage->>ConnectFlow: "Render ConnectFlow"
    ConnectFlow->>ApiServer: "Redirect to /v1/apps/:id/authorize?_workspace=:id"
    ApiServer->>ApiServer: "signOAuthState()"
    ApiServer->>Provider: "Redirect to Provider Login"
    Provider->>ApiServer: "Callback /v1/apps/:id/callback?code=:code&state=:state"
    ApiServer->>ApiServer: "verifyOAuthState() & token exchange"
    ApiServer->>Browser: "HTTP 302 Redirect to App Origin (/app-connect/:provider?status=success)"
```
Sources: [apps/web/src/app/(connect)/app-connect/[provider]/page.tsx:21-89](), [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx:92-110](), [packages/api/src/routes/apps.ts:20-44]()

## Origin Resolution Across Split-Host Deployments

In split-host deployments (such as self-hosted Docker environments where the API server and Next.js dashboard run on separate ports or domains), resolving the correct HTTP origin is critical for successful redirects.

* **API Callback Origin (`getApiCallbackOrigin`)**: Ensures the `redirect_uri` sent to the provider matches the canonical API domain (`API_URL` or fallback request headers) [packages/api/src/lib/request-origin.ts:52-56]().
* **App Origin (`getAppOrigin`)**: Determines where the browser returns after consent. It prioritizes configured `APP_URL`, followed by the origin signed into the OAuth state, a trusted referer check (`trustedRefererOrigin`), and finally `getRequestOrigin` [packages/api/src/lib/request-origin.ts:111-118]().
* **Split-Host Test Guard**: Validated in dedicated test suites to ensure proxy redirects point to the dashboard host rather than dead-ending on the API server [packages/api/src/routes/apps-callback-origin.test.ts:48-73]().

Sources: [packages/api/src/lib/request-origin.ts:52-118](), [packages/api/src/routes/apps-callback-origin.test.ts:48-96]()

## Non-OAuth and Credentials Flow

For applications utilizing API keys or file-based credential imports (such as Google service account JSON files), the UI renders `CredentialsFlow` rather than triggering an OAuth redirect [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx:179-204]().

* **Submission Endpoint**: Form values are submitted via `POST /v1/apps/:id/connect` [apps/web/src/app/(connect)/app-connect/_components/credentials-flow.tsx:139-151]().
* **Credential Resolution**: `resolveConnectCredentials` processes submitted fields, strips server-side owned properties (e.g., `orgAwsExternalId`), validates required fields, trims surrounding whitespace to prevent downstream token rejections (such as Stripe 401 errors), and shapes metadata [packages/api/src/apps/connect-credentials.ts:70-189]().

Sources: [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx:139-204](), [packages/api/src/apps/connect-credentials.ts:70-189]()

## Implementation Reference & Code Entity Mapping

The following diagram maps high-level architectural components to their precise code symbols in the codebase.

```mermaid
graph TD
    subgraph "UI Component Space"
        CP["ConnectPage [app-connect/[provider]/page.tsx]"]
        CF["ConnectFlow [connect-flow.tsx]"]
        CRD["CredentialsFlow [credentials-flow.tsx]"]
    end

    subgraph "API Control Plane Space"
        AR["appRoutes [packages/api/src/routes/apps.ts]"]
        CC["resolveConnectCredentials [connect-credentials.ts]"]
        OS["signOAuthState [oauth-state.ts]"]
        RO["getAppOrigin [request-origin.ts]"]
    end

    CP -->|"Renders"| CF
    CF -->|"Redirects"| AR
    CF -->|"Submits API Key"| CRD
    CRD -->|"POST /connect"| AR
    AR -->|"Validates Fields"| CC
    AR -->|"Mints State"| OS
    AR -->|"Resolves Callback"| RO
```
Sources: [apps/web/src/app/(connect)/app-connect/[provider]/page.tsx:21-90](), [apps/web/src/app/(connect)/app-connect/_components/connect-flow.tsx:66-110](), [packages/api/src/routes/apps.ts:20-56](), [packages/api/src/apps/connect-credentials.ts:70-100]()

---

# Page: App Registry & Permission Catalogs

# App Registry & Permission Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/mirror.ts](apps/channel-adapter/src/mirror.ts)
- [apps/web/public/icons/gitlab.svg](apps/web/public/icons/gitlab.svg)
- [apps/web/src/hooks/use-connections.ts](apps/web/src/hooks/use-connections.ts)
- [apps/web/src/lib/api/connections.ts](apps/web/src/lib/api/connections.ts)
- [packages/api/src/apps/app-permissions/flyio.ts](packages/api/src/apps/app-permissions/flyio.ts)
- [packages/api/src/apps/app-permissions/github.ts](packages/api/src/apps/app-permissions/github.ts)
- [packages/api/src/apps/app-permissions/gitlab.ts](packages/api/src/apps/app-permissions/gitlab.ts)
- [packages/api/src/apps/app-permissions/index.ts](packages/api/src/apps/app-permissions/index.ts)
- [packages/api/src/apps/gitlab.ts](packages/api/src/apps/gitlab.ts)
- [packages/api/src/apps/google-sheets.ts](packages/api/src/apps/google-sheets.ts)
- [packages/api/src/apps/registry.ts](packages/api/src/apps/registry.ts)
- [packages/api/src/apps/types.ts](packages/api/src/apps/types.ts)

</details>



This page details the implementation of OneCLI's client-safe app registry and granular permission catalogs (`packages/api/src/apps/`). It covers the data structures defining third-party integrations (GitHub, GitLab, Google Workspace, Fly.io, Notion, Sentry, Stripe, etc.), connection methods, app-permission tool catalogs, host patterns, provider icons, and how chat channel mirrors consume the registry to render interactive connection cards.

---

## 1. Client-Safe App Registry Architecture

The app registry functions as a pure-data, client-safe catalog containing static definitions for over fifty third-party providers [packages/api/src/apps/registry.ts:64-123](). Because it is imported directly by client-side dashboard components and channel adapters [apps/channel-adapter/src/mirror.ts:2-4](), it must remain strictly free of Node.js builtins. OAuth handlers requiring cryptographic or Node-specific modules load them lazily via dynamic `import("node:...")` calls [packages/api/src/apps/types.ts:67-68]().

The primary entry points are `getApps()` and `getApp(id)`, which expose the static list of `AppDefinition` objects [packages/api/src/apps/registry.ts:125-128]().

### Bridge Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SupportedThirdPartyApps"] --> B["GitHubIntegration"]
        A --> C["FlyIoCloud"]
        A --> D["GoogleWorkspaceSuite"]
    end

    subgraph "CodeEntitySpace"
        B --> E["github: AppDefinition @ packages/api/src/apps/github.ts"]
        C --> F["flyio: AppDefinition @ packages/api/src/apps/flyio.ts"]
        D --> G["googleSheets: AppDefinition @ packages/api/src/apps/google-sheets.ts"]
        E --> H["getApp(id): AppDefinition @ packages/api/src/apps/registry.ts:127"]
        F --> H
        G --> H
    end
```
**Sources:** [packages/api/src/apps/registry.ts:125-128](), [packages/api/src/apps/github.ts:1](), [packages/api/src/apps/flyio.ts:1](), [packages/api/src/apps/google-sheets.ts:9-11]()

---

## 2. Connection Methods & App Definitions

Each provider is modeled by the `AppDefinition` interface, which defines its metadata (ID, display name, icons, description) and its `ConnectionMethod` [packages/api/src/apps/types.ts:137-144](). 

The codebase defines three primary connection types via the `ConnectionMethod` union [packages/api/src/apps/types.ts:54-126]():
1. **`oauth`**: Configured with default OAuth scopes, human-friendly `OAuthPermission` descriptors [packages/api/src/apps/types.ts:21-30](), an optional `fragmentCallback` handler [packages/api/src/apps/types.ts:63-65](), and required async functions `buildAuthUrl` and `exchangeCode` [packages/api/src/apps/types.ts:69-74]().
2. **`api_key`**: Collects credential fields (such as token or secret values) with UI metadata (labels, placeholders, secret masks, help URLs) and an optional `resolveMetadata` hook [packages/api/src/apps/types.ts:77-96]().
3. **`credentials_import`**: Handles multi-field imports or JSON file uploads via `fileImport`, mapping file keys to form fields and executing credential exchange [packages/api/src/apps/types.ts:98-126]().

Additionally, providers can support Bring-Your-Own-Credentials (`configurable` fields for custom OAuth client IDs and secrets) and platform `envDefaults` [packages/api/src/apps/types.ts:165-172]().

### Code Entity Mapping: Connection and Config Classes

```mermaid
classDiagram
    class AppDefinition {
        +string id
        +string name
        +string icon
        +string description
        +ConnectionMethod connectionMethod
        +Configurable configurable
    }
    class ConnectionMethod {
        <<union>>
        OAuthConnection
        ApiKeyConnection
        CredentialsImportConnection
    }
    class OAuthConnection {
        +string type
        +string[] defaultScopes
        +OAuthPermission[] permissions
        +buildAuthUrl()
        +exchangeCode()
    }
    class ApiKeyConnection {
        +string type
        +ApiKeyField[] fields
        +resolveMetadata()
    }

    AppDefinition "1" *-- "1" ConnectionMethod
    ConnectionMethod <|-- OAuthConnection
    ConnectionMethod <|-- ApiKeyConnection
```
**Sources:** [packages/api/src/apps/types.ts:54-126](), [packages/api/src/apps/types.ts:137-173]()

---

## 3. Permission Catalogs & Tool Definitions

While `AppDefinition` handles dashboard UI and authentication flows, granular runtime enforcement relies on `AppPermissionDefinition` stored in a separate permission registry [packages/api/src/apps/app-permissions/index.ts:76-88]().

Each permission definition maps a provider to categorized tool groups (`read`, `write`) containing individual `AppTool` entries [packages/api/src/apps/app-permissions/types.ts:1-16](). Each tool specifies exact host patterns, path patterns, HTTP methods, and optional GraphQL operation selectors [packages/api/src/apps/app-permissions/github.ts:1-149]().

### Examples of Permission Definitions
* **GitHub / GitHub App**: Defines tools such as `git_clone`, `get_repo`, `graphql_query` under read groups, and `git_push`, `create_pull`, `graphql_mutation` under write groups [packages/api/src/apps/app-permissions/github.ts:3-149]().
* **Fly.io**: Maps machine and volume APIs on `api.machines.dev` and `api.fly.io` into distinct read and write tools [packages/api/src/apps/app-permissions/flyio.ts:3-154]().
* **GitLab**: Exposes project, issue, and merge request endpoints with support for wildcard write methods [packages/api/src/apps/app-permissions/gitlab.ts:3-154]().

The permission registry exposes registration helpers `registerAppPermission`, `getAppPermissionDefinition`, and `getAppPermissionDefinitions()` [packages/api/src/apps/app-permissions/index.ts:82-90]().

**Sources:** [packages/api/src/apps/app-permissions/index.ts:76-90](), [packages/api/src/apps/app-permissions/github.ts:1-149](), [packages/api/src/apps/app-permissions/flyio.ts:3-154](), [packages/api/src/apps/app-permissions/gitlab.ts:3-154]()

---

## 4. Host Patterns, Icons, and Channel Card Integration

App definitions declare visual assets via `icon` (and optional `darkIcon` paths pointing to SVGs such as `packages/api/src/apps/gitlab.ts` and `apps/web/public/icons/gitlab.svg`) [packages/api/src/apps/types.ts:140-142]().

In multi-channel deployments, the channel adapter daemon uses the app registry to parse and render interactive connection cards when an agent outputs dashboard connection links [apps/channel-adapter/src/mirror.ts:19-40]().

### Card Parsing and Validation Flow
The mirror module uses `CONNECT_LINK_RE` to detect markdown or plain-text URLs pointing to connection flows (`.../connections?connect=<provider>` or `.../connections/apps/<provider>`) [apps/channel-adapter/src/mirror.ts:32-40](). Before rendering a chat card block, `cardLinks()` validates the provider against the client-safe registry via `getApp(provider)` [apps/channel-adapter/src/mirror.ts:85-94](). This prevents model-hallucinated providers from injecting spoofed UI cards [apps/channel-adapter/src/mirror.ts:89-94]().

```mermaid
graph TD
    subgraph "ChannelAdapterMirror"
        A["AgentAnswerText"] --> B["findConnectLinkMatches()"]
        B --> C["ExtractProviderId"]
        C --> D["getApp(provider) @ registry.ts"]
        D -->|Found in Catalog| E["cardLinks() Build Card Block"]
        D -->|Unknown / Hallucinated| F["RetainRawProseLink"]
    end
```
**Sources:** [apps/channel-adapter/src/mirror.ts:32-100](), [packages/api/src/apps/registry.ts:127-128]()

---

# Page: Vault Integration (Bitwarden / 1Password)

# Vault Integration (Bitwarden / 1Password)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gateway/Cargo.lock](apps/gateway/Cargo.lock)
- [apps/gateway/Cargo.toml](apps/gateway/Cargo.toml)
- [apps/web/src/hooks/use-vault-status.ts](apps/web/src/hooks/use-vault-status.ts)
- [docs/vault-integration.md](docs/vault-integration.md)

</details>



Connecting an external password manager to OneCLI allows the gateway to fetch credentials on-demand without storing them on the server or database. Two providers are supported with distinct models: **Bitwarden** (as an on-demand hostname-matched fallback via the Agent Access SDK) and **1Password** (as an explicit value source via Service Account tokens and `op://` references). This page references `docs/vault-integration.md`.

## Overview

The vault integration acts as a credential source beyond raw secrets and OAuth connections. When an agent makes an HTTPS request through the gateway, the proxy engine checks local database secrets first. If no match is found and an external vault is connected, it queries the vault.

### Key Features
- **Zero-Persistence**: Credentials fetched from Bitwarden are held in memory briefly and never written to disk [apps/gateway/Cargo.toml:30]().
- **Encrypted Transport**: The Bitwarden provider uses the Noise protocol over a WebSocket relay to communicate with the client application [docs/vault-integration.md:85-90]().
- **Provider Agnostic**: Built on a trait-based architecture (`VaultProvider`) allowing the gateway to orchestrate multiple backends [apps/gateway/Cargo.toml:30]().

---

## Technical Architecture

The vault system is composed of an orchestrator (`VaultService`) that manages implementations of the `VaultProvider` trait.

### System Components & Code Entities
The following diagram maps the logical flow of a credential request to specific Rust entities.

"Credential Fetch Flow"
```mermaid
graph TD
    subgraph "Proxy Logic [apps/gateway/crates/proxy/src/lib.rs]"
        A["RequestInterception"] --> B["VaultService::request_credential"]
    end

    subgraph "Vault Orchestration [apps/gateway/crates/vault/src/mod.rs]"
        B --> C["VaultService::find_provider"]
        C --> D["BitwardenVaultProvider::request_credential"]
        C --> D2["OnePasswordVaultProvider::request_credential"]
    end

    subgraph "Bitwarden Provider [apps/gateway/crates/vault/src/bitwarden.rs]"
        D --> E["BitwardenUserSession"]
        E --> F["RemoteClient"]
        F --> G["BitwardenAppWebSocket"]
    end

    subgraph "Persistence Layer [apps/gateway/crates/vault/src/bitwarden_db.rs]"
        E -.-> H["BitwardenConnectionStore"]
        H -.-> I["DB: VaultConnectionTable"]
    end
```
Sources: [apps/gateway/Cargo.toml:30](), [docs/vault-integration.md:80-91]()

---

## Bitwarden Pairing Process

Pairing establishes a secure link between the OneCLI Gateway and the user's Bitwarden vault using a Pre-Shared Key (PSK) handshake via the Agent Access CLI (`aac`).

### Data Flow: Pairing a Bitwarden Vault
The dashboard sends a PSK and a fingerprint to the gateway API endpoint, which performs the Noise protocol handshake.

"Pairing Sequence"
```mermaid
sequenceDiagram
    participant U as "WebDashboard [apps/web/src/hooks/use-vault-status.ts]"
    participant G as "GatewayAPI [apps/gateway/crates/vault/src/api.rs]"
    participant P as "BitwardenVaultProvider [apps/gateway/crates/vault/src/bitwarden.rs]"
    participant DB as "PostgreSQL [apps/gateway/crates/vault/src/bitwarden_db.rs]"
    participant B as "BitwardenApp [aac]"

    U->>G: "POST /v1/vault/bitwarden/pair"
    G->>P: "pair(workspace_id, params)"
    P->>P: "BitwardenIdentityProvider::generate()"
    P->>B: "NoiseHandshakeViaWebSocket"
    B-->>P: "RemoteClientNotification::Ready"
    P->>DB: "BitwardenConnectionStore::save()"
    G-->>U: "200OK"
```
Sources: [apps/web/src/hooks/use-vault-status.ts:68-117](), [apps/gateway/Cargo.toml:30](), [docs/vault-integration.md:28-40]()

---

## 1Password Integration

Unlike Bitwarden's hostname-matched fallback model, 1Password connects using a Service Account token and supplies values for secrets explicitly referenced via `op://vault/item/field` URI syntax [docs/vault-integration.md:74-79]().

- **Service Account Authentication**: Configured via the Next.js dashboard connections tab (`Connections` > `Vaults` > `1Password`) [docs/vault-integration.md:78]().
- **On-Demand Resolution**: The gateway resolves `op://` references using the Node/Rust 1Password SDK bridge at request time so values never reside persistently in the OneCLI database [docs/vault-integration.md:76]().
- **Interactive Picker**: The UI provides a vault/item/field picker backed by backend routes (`GET /v1/vault/onepassword/{vaults,items,fields}`) [docs/vault-integration.md:78]().

"1Password Resolution Flow"
```mermaid
graph TD
    subgraph "Secret Resolution [apps/gateway/crates/vault/src/onepassword.rs]"
        A["SecretReference op://..."] --> B["OnePasswordVaultProvider::resolve"]
        B --> C["OnePasswordApiClient"]
        C --> D["1PasswordServiceAccountAPI"]
    end
```
Sources: [docs/vault-integration.md:74-80](), [apps/gateway/Cargo.toml:30]()

---

## Dashboard Integration

The Next.js dashboard provides management hooks for vault status, pairing, and disconnection.

| Hook / Function | File Path | Role |
| :--- | :--- | :--- |
| `useVaultStatus` | `apps/web/src/hooks/use-vault-status.ts` | Polls `/v1/vault/:provider/status` for connection state [apps/web/src/hooks/use-vault-status.ts:34-66]() |
| `useVaultPair` | `apps/web/src/hooks/use-vault-status.ts` | Submits PSK and fingerprint hex strings for pairing [apps/web/src/hooks/use-vault-status.ts:68-117]() |
| `useVaultDisconnect` | `apps/web/src/hooks/use-vault-status.ts` | Issues a `DELETE` request to tear down vault sessions [apps/web/src/hooks/use-vault-status.ts:119-151]() |
| `getGatewayApiUrl` | `apps/web/src/hooks/use-vault-status.ts` | Resolves gateway endpoints for cloud vs local development [apps/web/src/hooks/use-vault-status.ts:9-17]() |

Sources: [apps/web/src/hooks/use-vault-status.ts:9-151]()

---

# Page: Policy & Governance

# Policy & Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gateway/Cargo.lock](apps/gateway/Cargo.lock)
- [apps/gateway/Cargo.toml](apps/gateway/Cargo.toml)
- [packages/api/src/routes/gateway.ts](packages/api/src/routes/gateway.ts)

</details>



Traffic policy rules provide a governance layer for the OneCLI gateway, allowing administrators to control traffic patterns for AI agents. Rules can be used to prevent agents from accessing sensitive endpoints (Block), set up manual review workflows (Manual Approval), or protect upstream APIs from excessive usage (Rate Limit). Rules are evaluated in real-time by the Rust gateway and can be scoped to specific agents or applied globally across an account.

This is a parent page. For detailed authoring guides, see [Creating and Managing Rules](#7.1). For runtime execution details, see [Gateway Policy Enforcement](#7.2).

## Overview of Policy Logic

The policy system operates by matching incoming request metadata against a set of defined rules. Each rule consists of a matching pattern (Host, Path, and Method) and an associated action.

| Action | Behavior | Gateway Response |
| :--- | :--- | :--- |
| **Block** | Immediately terminates the request if patterns match. | `403 Forbidden` |
| **Manual Approval** | Suspends the request until an administrator approves it via the dashboard. | `202 Accepted` (Pending) |
| **Rate Limit** | Tracks request volume in fixed time windows (minute, hour, day). | `429 Too Many Requests` |

The gateway evaluates rules sequentially. The `PolicyDecision` enum represents the final outcome of this evaluation [apps/gateway/src/policy.rs:57-74](). In a deny-by-default posture, the gateway specifically checks for `BlockedByDefaultPolicy` if no explicit allow rule is found [apps/gateway/src/policy.rs:72-73](). Enforcement happens both for standard HTTP requests in `forward.rs` and for WebSocket upgrades in `websocket.rs` [apps/gateway/src/gateway/websocket.rs:154-192]().

### Policy Data Flow

This diagram illustrates how a policy rule bridges the Natural Language Space (Dashboard UI) to the Code Entity Space in the Rust gateway.

**Rule Configuration to Enforcement**
```mermaid
graph TD
    subgraph "Next.js Dashboard (Natural Language Space)"
        A["RuleDialog"] -- "updateRule()" --> B["ServerAction"]
        B -- "Prisma" --> C[("PostgreSQL")]
    end

    subgraph "Rust Gateway (Code Entity Space)"
        D["db.rs::PolicyV2Rules"] -- "Loaded into" --> E["PolicyEngine"]
        E -- "evaluate()" --> F["PolicyDecision"]
        F -- "If RateLimit" --> G["check_rate_limit()"]
        G -- "incr(key)" --> H["CacheStore"]
    end

    C -.-> D
```
Sources: [apps/gateway/src/connect.rs:106-106](), [apps/gateway/src/gateway/mitm.rs:92-110](), [apps/gateway/src/policy_engine.rs:1-20](), [apps/gateway/src/policy.rs:16-39]()

## Creating and Managing Rules

Rules are managed through the dashboard interface and persisted in the database. Administrators can configure host patterns, path patterns, and specific HTTP methods to target precise API endpoints. In the modern attach-model, agent permissions are compiled into these policy rules to determine which credentials (`Secret` or app connections) an agent may use [apps/gateway/src/connect.rs:31-60]().

For detailed instructions on authoring policy rules, per-agent scoping, block vs rate-limit vs ask actions, and org-level policy, see [Creating and Managing Rules](#7.1).

### Key Components
- **`PolicyEngine`**: The central component in the gateway that evaluates requests against cached policy rules [apps/gateway/src/policy_engine.rs:44]().
- **Injection Rules**: Credentials matched during the `CONNECT` phase are converted into `InjectionRule` structs, which are then applied during the MITM phase [apps/gateway/src/connect.rs:77-80]().
- **`ResolvedRules`**: A container for all context needed for a request, including `policy_rules_v2` and `available_apps` [apps/gateway/src/gateway/mitm.rs:27-28]().

Sources: [apps/gateway/src/connect.rs:77-113](), [apps/gateway/src/gateway/mitm.rs:99-112]()

## Gateway Policy Enforcement

The Rust gateway performs policy enforcement at the request level. It re-resolves rules from the cache for every individual HTTP request within a MITM session to ensure that dashboard changes take effect immediately without requiring the agent to reconnect [apps/gateway/src/gateway/mitm.rs:99-101]().

For a technical deep dive into first-match semantics, rate-limit windows, block responses, cache invalidation, and enforcement test fixtures, see [Gateway Policy Enforcement](#7.2).

### Enforcement Mechanism

During the request lifecycle, the gateway calls `policy_engine::evaluate` to determine if a request should proceed. This evaluation considers the agent context (`ProxyContext`), the target host/path, and whether the request contains injected credentials [apps/gateway/src/gateway/forward.rs:24-25]().

**Gateway Evaluation Logic**
```mermaid
graph TD
    subgraph "gateway::mitm.rs"
        H["resolve_rules()"] --> I["CacheStoreLookup"]
    end

    subgraph "policy_engine.rs"
        I -- "Rules" --> J["evaluate()"]
        J --> K{"PolicyDecision"}
        K -- "Allow" --> L["forward_request()"]
        K -- "Blocked" --> M["json_error()"]
    end

    subgraph "gateway::forward.rs"
        L --> O["hooks::pre_forward()"]
        O -- "BudgetQuotaCheck" --> P["UpstreamDispatch"]
    end
```
Sources: [apps/gateway/src/gateway/mitm.rs:99-112](), [apps/gateway/src/gateway/forward.rs:144-156](), [apps/gateway/src/gateway/hooks.rs:147-158]()

### Special Bypasses and Hooks
- **LLM Host Detection**: The gateway uses `is_llm_host` to identify traffic to providers like OpenAI or Anthropic, which may be treated differently by the policy engine [apps/gateway/src/policy.rs:174-184]().
- **Cloud Hooks**: In the Cloud edition, the gateway executes additional hooks for `granular_access` (e.g., scoping specific resources) and `budget` (checking spend caps) during the `pre_forward` stage [apps/gateway/src/gateway/hooks.rs:163-192]().

Sources: [apps/gateway/src/policy.rs:174-184](), [apps/gateway/src/gateway/hooks.rs:1-20]()

---

# Page: Creating and Managing Rules

# Creating and Managing Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/mirror.ts](apps/channel-adapter/src/mirror.ts)
- [packages/api/src/apps/app-permissions/index.ts](packages/api/src/apps/app-permissions/index.ts)
- [packages/api/src/apps/registry.ts](packages/api/src/apps/registry.ts)
- [packages/api/src/routes/gateway.ts](packages/api/src/routes/gateway.ts)

</details>



Policy rules allow administrators to control traffic flowing through the OneCLI gateway. Rules can be configured to block requests entirely, enforce rate limits, or require manual approval based on host patterns, path patterns, and HTTP methods. Rules can be applied globally across an organization or workspace, or scoped to specific agents.

## Rule Configuration Flow

The management of rules is handled through the Next.js dashboard, which interacts with the database via Server Actions and subsequently notifies the Rust gateway to invalidate its local policy cache. The policy editor supports multiple target kinds: **App** (pre-defined tool permissions), **Secret** (credential-specific rules), **Connection** (specific OAuth instances), and **Network** (raw host/path rules) [apps/gateway/src/policy_engine/assemble.rs:49-82]().

### Data Flow for Rule Creation
1. **UI Input**: Users interact with the `PolicyRuleForm` component. The form manages state for `hostPattern`, `pathPattern`, and `method`, as well as specialized configurations for App and Secret targets [apps/web/src/lib/policy-editor/policy-rule-form.tsx:80-91]().
2. **Action Dispatch**: The hook wrapper manages the underlying API calls to persist the rule in the database [apps/web/src/lib/policy-editor/policy-rule-form.tsx:43-43]().
3. **Target Derivation**: The system flattens rule targets into an editable form state. If a rule's targets are too complex, the form enters a locked state to prevent data loss [apps/web/src/lib/policy-editor/policy-rule-form.tsx:166-183]().
4. **Database Persistence**: The rules are stored using a granular schema supporting structured `targets` and `conditions` [apps/gateway/src/policy_engine/assemble.rs:118-146]().
5. **Gateway Decoding**: The Rust gateway loads these rows and uses `decode_targets` to map them into internal `Target` variants, resolving secret IDs to their associated host patterns [apps/gateway/src/policy_engine/assemble.rs:43-84](), [apps/gateway/src/policy_engine/assemble.rs:92-104]().

### Code Entity Space: Rule Management
The following diagram maps the dashboard components to the underlying gateway service logic, bridging natural language management concepts to Rust code entities.

Title: "Dashboard to Service Mapping"
```mermaid
graph TD
    subgraph "UI_Layer_React"
        PRF["PolicyRuleForm"]
        ATF["AppTargetFields"]
        STF["SecretTargetFields"]
    end

    subgraph "Hooks_and_API"
        UCP["useCreatePolicyRule"]
        UUP["useUpdatePolicyRule"]
        GAPI["GatewayAPI"]
    end

    subgraph "Rust_Gateway_Logic"
        ASSEM["assemble_v2"]
        D_TARG["decode_targets"]
        D_ID["decode_identities"]
    end

    PRF --> ATF
    PRF --> STF
    PRF --> UCP
    PRF --> UUP
    UCP --> GAPI
    UUP --> GAPI
    GAPI --> ASSEM
    ASSEM --> D_TARG
    ASSEM --> D_ID
```
Sources: [apps/web/src/lib/policy-editor/policy-rule-form.tsx:43-63](), [apps/gateway/src/policy_engine/assemble.rs:18-32](), [apps/gateway/src/policy_engine/assemble.rs:43-84]()

## Configuring Patterns and Scoping

Rules use pattern matching to identify target requests. The Rust gateway evaluates these using `matches_request` for network patterns and `app_target_matches` for app-specific logic [apps/gateway/src/policy.rs:138-163](), [apps/gateway/src/policy_engine/catalog.rs:104-112]().

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| **Host Pattern** | Matches the request domain (e.g., `api.github.com`). | [apps/gateway/src/policy_engine/assemble.rs:51-51]() |
| **Path Pattern** | Matches specific endpoints (e.g., `/v1/chat/*`). | [apps/gateway/src/policy_engine/assemble.rs:52-52]() |
| **Method** | Restricts rule to specific HTTP verbs (`GET`, `POST`, etc.). | [apps/gateway/src/policy_engine/assemble.rs:53-53]() |
| **Identity** | Scopes rule to an `Agent`, `User`, or `Group`. | [apps/gateway/src/policy_engine/assemble.rs:18-32]() |
| **App Tools** | Narrow which endpoints match within a provider's catalog. | [apps/gateway/src/policy_engine/catalog.rs:138-153]() |

Sources: [apps/gateway/src/policy_engine/assemble.rs:49-84](), [apps/gateway/src/policy_engine/catalog.rs:104-153]()

## Actions and Enforcement

When a request matches a rule's patterns, the gateway executes the configured action.

### 1. Action Types
The gateway engine supports `Action::Allow` and `Action::Block` [apps/gateway/src/policy_engine/assemble.rs:133-137](). The `PolicyDecision` enum represents the final result of evaluation, including `RateLimited` and `ManualApproval` states [apps/gateway/src/policy.rs:58-74]().

### 2. Rate Limiting
Rate limits are enforced using a sliding-window counter in the caching layer. The gateway calculates the window based on the current Unix timestamp and the configured window size (Minute, Hour, or Day) [apps/gateway/src/policy.rs:88-121]().

### Implementation Logic: Enforcement Flow
The following sequence diagram illustrates how the gateway evaluates incoming requests against compiled policy rules.

Title: "Gateway Enforcement Logic"
```mermaid
sequenceDiagram
    participant A as AgentContainer
    participant G as RustGatewayProxy
    participant P as PolicyEngine
    participant C as CacheStore
    
    A->>G: HTTPRequest
    G->>P: evaluate_v2
    Note over P: matches_request OR app_target_matches
    alt Action == "Block"
        P-->>G: PolicyDecision::Blocked
        G-->>A: 403Forbidden
    else Action == "RateLimit"
        G->>C: check_rate_limit
        alt Over Limit
            C-->>G: PolicyDecision::RateLimited
            G-->>A: 429TooManyRequests
        else Under Limit
            G->>Upstream: ForwardRequest
        end
    else Action == "Allow"
        G->>Upstream: ForwardRequest
    end
```
Sources: [apps/gateway/src/policy.rs:88-121](), [apps/gateway/src/policy.rs:138-163](), [apps/gateway/src/policy_engine/assemble.rs:118-146]()

## Target Kind Specialization

### App Targets
App targets allow for high-level control over specific integrations. The gateway expands these using a generated catalog file containing `hostPattern`, `paths`, and `methods` for various tools [apps/gateway/src/policy_engine/catalog.rs:36-47](). Permissions are mapped through the provider registry [packages/api/src/apps/app-permissions/index.ts:76-90]().

### Secret Targets
Secret targets allow rules to be applied based on the specific credential being used. The gateway resolves a `secret_id` to its associated host patterns via the secret lookup tables [apps/gateway/src/policy_engine/assemble.rs:92-104]().

### Connection Targets
Connection targets bind a policy decision to a specific OAuth connection ID. This allows for per-account granular control, such as blocking write operations for a specific provider account while allowing them for others [apps/gateway/src/policy_engine/assemble.rs:62-77]().

Sources: [apps/gateway/src/policy_engine/catalog.rs:1-13](), [apps/gateway/src/policy_engine/assemble.rs:62-84](), [packages/api/src/apps/app-permissions/index.ts:76-90]()

---

# Page: Gateway Policy Enforcement

# Gateway Policy Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-cache-seed.yml](.github/workflows/ci-cache-seed.yml)
- [apps/gateway-e2e/README.md](apps/gateway-e2e/README.md)
- [apps/gateway-e2e/src/binary.ts](apps/gateway-e2e/src/binary.ts)
- [apps/gateway-e2e/src/env.ts](apps/gateway-e2e/src/env.ts)
- [apps/gateway-e2e/src/fixtures.ts](apps/gateway-e2e/src/fixtures.ts)
- [apps/gateway-e2e/src/gateway.ts](apps/gateway-e2e/src/gateway.ts)
- [apps/gateway-e2e/tests/inject.test.ts](apps/gateway-e2e/tests/inject.test.ts)
- [apps/gateway-e2e/tests/platform-llm.test.ts](apps/gateway-e2e/tests/platform-llm.test.ts)
- [apps/gateway-e2e/tests/upstream-timeout.test.ts](apps/gateway-e2e/tests/upstream-timeout.test.ts)
- [apps/gateway/crates/proxy/src/forward.rs](apps/gateway/crates/proxy/src/forward.rs)
- [apps/gateway/crates/proxy/src/response.rs](apps/gateway/crates/proxy/src/response.rs)
- [packages/api/src/ee/testing/gateway-enforce-seed.ts](packages/api/src/ee/testing/gateway-enforce-seed.ts)

</details>



## Purpose and Scope
This page details how the OneCLI gateway policy engine evaluates traffic rules at request time. It covers first-match semantics, rate-limiting windows, block responses, cache invalidation mechanisms, and the database test fixtures used to validate enforcement behavior across the TypeScript control plane and Rust proxy boundary.

---

## 1. Request-Time Policy Evaluation & First-Match Semantics

When an agent routes an outbound HTTP request through the gateway proxy, the evaluation pipeline resolves applicable rules using first-match semantics within defined organizational and workspace scopes.

### Evaluation Flow
1. **Identity Resolution**: The proxy inspects the agent's authentication token and establishes a `ProxyContext` [apps/gateway/crates/proxy/src/forward.rs:28]().
2. **Rule Fetching & Caching**: Rules and app connections are retrieved via cache or database loaders.
3. **Engine Evaluation**: The policy engine evaluates rules against the request's method, path, host, and agent identity. Rules are ordered by scope and priority, where lower priority numbers take precedence, adopting strict first-match semantics.

```mermaid
graph TD
    subgraph "Code Space: apps/gateway/crates/proxy"
        FR["forward.rs::forward_request"] --> RC["ProxyContext"]
        RC --> PE["policy_engine::evaluate"]
        PE --> DEC["PolicyDecision (Allow / Block / RateLimited / Approval)"]
    end

    subgraph "Database Space: @onecli/db"
        DB["db.rs::PolicyV2Rules"] -.-> PE
    end

        style FR fill:#f9f,stroke:#333,stroke-width:2px
        style PE fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [apps/gateway/crates/proxy/src/forward.rs:28](), [apps/gateway/crates/proxy/src/forward.rs:140-152]()

---

## 2. Enforcement Actions & Responses

When the evaluation engine reaches a decision, the proxy executes one of several terminal or gate-keeping actions.

### Block Responses
If a request violates policy rules (`PolicyDecision::Blocked`), the gateway immediately terminates forwarding and returns a standardized JSON error response via `response::json_error` carrying a `403 Forbidden` status [apps/gateway/crates/proxy/src/response.rs:45-47](). These error payloads are explicitly marked non-retryable to prevent agents from looping on blocked operations.

### Rate-Limiting Windows
Rate limits are enforced using fixed-window counters backed by the gateway's `CacheStore`. Counters are atomically incremented with a Time-To-Live (TTL) matching the window duration (`minute`, `hour`, or `day`). When limits are exhausted, the gateway responds with `429 Too Many Requests` containing retry headers.

### Manual Approval Flow
For requests requiring human-in-the-loop authorization (`PolicyDecision::ManualApproval`), requests are intercepted and held in an `ApprovalStore` pending administrative action in the dashboard or via connected messaging channels.

```mermaid
graph TD
    subgraph "Response Space: apps/gateway/crates/proxy/src/response.rs"
        DECISION["PolicyDecision"] --> |"Blocked"| BLK["response::json_error(StatusCode::FORBIDDEN)"]
        DECISION --> |"RateLimited"| RL["response::rate_limited()"]
        DECISION --> |"ManualApproval"| MA["forward.rs::handle_approval()"]
        DECISION --> |"Allow"| FWD["forward_request() -> Upstream"]
    end

        style DECISION fill:#f9f,stroke:#333,stroke-width:2px
        style BLK fill:#f9f,stroke:#333,stroke-width:2px
        style FWD fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [apps/gateway/crates/proxy/src/forward.rs:154-192](), [apps/gateway/crates/proxy/src/response.rs:45-47]()

---

## 3. Cache Management & Invalidation

To maintain low latency on proxy paths, connection choices, rules, and policy outcomes are cached with short TTLs. 

### Invalidation Pipeline
When a user updates rules or connections in the Next.js dashboard, an invalidation hook targets the gateway cache endpoint to flush stale keys instantly.

```mermaid
sequenceDiagram
    participant Web as "apps/web (Next.js)"
    participant Hook as "use-invalidate-cache.ts::useInvalidateGatewayCache"
    participant Gateway as "apps/gateway (Rust Proxy)"
    participant Cache as "cache.rs::CacheStore"

    Web->>Hook: "trigger invalidate()"
    Hook->>Gateway: "POST /api/cache/invalidate"
    Gateway->>Cache: "del_by_prefix('connect:')"
    Cache-->>Gateway: "OK"
    Gateway-->>Web: "200 OK"
```
Sources: [apps/gateway/crates/proxy/src/forward.rs:21](), [packages/api/src/ee/testing/gateway-enforce-seed.ts:1-25]()

---

## 4. Enforcement Test Fixtures

To ensure policy rules and grant compilation logic remain synchronized between the TypeScript control plane and the Rust gateway engine, OneCLI maintains explicit database seed fixtures.

### Fixture Seeding & Contract Testing
The script `packages/api/src/ee/testing/gateway-enforce-seed.ts` populates isolated Postgres rows prefixed with `gwenf-` (organizations, workspaces, agents, secrets, and app connections). These fixtures verify rule target behaviors, multi-connection discrimination, and credential injection boundaries against test runners.

```mermaid
graph TD
    subgraph "Control Plane: @onecli/api"
        SEED["gateway-enforce-seed.ts"] --> DB[("PostgreSQL Database")]
    end

    subgraph "Proxy Engine: apps/gateway"
        TEST["enforce_pg_test.rs"] -.-> DB
    end

        style SEED fill:#f9f,stroke:#333,stroke-width:2px
        style TEST fill:#f9f,stroke:#333,stroke-width:2px
        style DB fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [packages/api/src/ee/testing/gateway-enforce-seed.ts:1-74](), [apps/gateway-e2e/tests/inject.test.ts:1-32]()

---

# Page: Agent Integration (Containers & CLI)

# Agent Integration (Containers & CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-agents.ts](apps/web/src/hooks/use-agents.ts)
- [apps/web/src/lib/api/attachments.ts](apps/web/src/lib/api/attachments.ts)
- [apps/web/src/lib/api/client.test.ts](apps/web/src/lib/api/client.test.ts)
- [apps/web/src/lib/api/client.ts](apps/web/src/lib/api/client.ts)
- [apps/web/src/lib/auth/use-post-auth-redirect.ts](apps/web/src/lib/auth/use-post-auth-redirect.ts)
- [apps/web/src/lib/cli-auth/api.test.ts](apps/web/src/lib/cli-auth/api.test.ts)
- [apps/web/src/lib/cli-auth/api.ts](apps/web/src/lib/cli-auth/api.ts)
- [packages/api/src/routes/agents.ts](packages/api/src/routes/agents.ts)
- [packages/api/src/routes/container-config.ts](packages/api/src/routes/container-config.ts)
- [packages/api/src/services/agent-service.ts](packages/api/src/services/agent-service.ts)
- [packages/api/src/validations/agent.ts](packages/api/src/validations/agent.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how external agent containers, runtime orchestrators, and local developer command-line interfaces (CLIs) connect to OneCLI workspaces. OneCLI bridges external workloads into the credential-injection gateway and API control plane using workspace API keys, browser-assisted CLI auth handshakes, and container configuration contracts.

This is a **PARENT** page. It covers architectural concepts broadly and links to dedicated child pages for deep technical specifications:
- For workspace API key provisioning, rotation, and CLI device sessions, see [API Keys & CLI Auth](#8.1).
- For proxy environment variables, CA certificate injection, and runtime container wiring, see [Container Configuration](#8.2).

Sources: [packages/api/src/routes/container-config.ts:23-51](), [apps/web/src/lib/cli-auth/api.ts:32-45]()

---

## Architecture Overview

External agent environments interact with OneCLI through two distinct integration surfaces: **container runtimes** that execute autonomous agents via automated orchestration scripts, and **local CLIs** operated by developers interacting with workspaces from their machines. 

The API control plane exposes dedicated endpoints to provision these connections securely, mapping incoming requests to specific workspace contexts and agent identifiers.

### Diagram: Agent and CLI Integration Flow

```mermaid
graph TB
    subgraph "Execution & CLI Plane"
        CLI["Developer CLI"]
        Orchestrator["Agent Container / Runner"]
    end

    subgraph "API Control Plane (@onecli/api)"
        CliAuth["cliAuthRoutes<br/>packages/api/src/routes/cli-auth.ts"]
        ContainerConfig["containerConfigRoutes<br/>packages/api/src/routes/container-config.ts"]
        AgentResolver["resolveContainerConfigAgent()<br/>packages/services/container-config-service.ts"]
    end

    subgraph "Gateway & Proxy Plane"
        Proxy["Credential Injection Gateway<br/>packages/gateway"]
    end

    CLI -->|POST /v1/auth/cli/confirm| CliAuth
    Orchestrator -->|GET /v1/container-config| ContainerConfig
    ContainerConfig --> AgentResolver
    Orchestrator -->|Proxy Traffic| Proxy
```

Sources: [packages/api/src/routes/container-config.ts:34-51](), [apps/web/src/lib/cli-auth/api.ts:32-45]()

---

## 8.1 API Keys & CLI Auth

Workspace API keys provide programmatic authentication for agents and runner daemons. These keys carry permissions scoped directly to a specific workspace and are evaluated by authentication middleware on every control-plane request.

For interactive CLI usage, OneCLI implements a device-auth session handshake. Users initiate login from their terminal, which generates a short-lived device code. Visiting the web dashboard allows the user to confirm the session, associating the CLI client securely with their authenticated user profile and target workspace via `confirmCliSession` [apps/web/src/lib/cli-auth/api.ts:32-45]().

For detailed information on token provisioning, rotation, API key middleware, and the CLI session exchange protocol, see [API Keys & CLI Auth](#8.1).

Sources: [packages/api/src/routes/container-config.ts:3-7](), [apps/web/src/lib/cli-auth/api.ts:32-45]()

---

## 8.2 Container Configuration

External agent orchestrators configure sandbox containers to route outbound traffic through OneCLI's credential-injection proxy. Rather than requiring orchestrators to manage proxy URLs, CA certificates, and environment variables manually, the control plane provides an automated contract via `GET /v1/container-config` [packages/api/src/routes/container-config.ts:34-134]().

The service resolves the target agent identifier [packages/api/src/routes/container-config.ts:48-51](), verifies workspace ownership, and returns a payload containing required proxy environment variables (`HTTPS_PROXY`, `HTTP_PROXY`), the proxy's MITM CA certificate in PEM format, and container-side certificate paths.

For detailed information on proxy environment variables, certificate delivery, shell fragments, and container host mappings, see [Container Configuration](#8.2).

Sources: [packages/api/src/routes/container-config.ts:34-134]()

---

# Page: API Keys & CLI Auth

# API Keys & CLI Auth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [apps/web/src/lib/api/attachments.ts](apps/web/src/lib/api/attachments.ts)
- [apps/web/src/lib/api/client.test.ts](apps/web/src/lib/api/client.test.ts)
- [apps/web/src/lib/api/client.ts](apps/web/src/lib/api/client.ts)
- [apps/web/src/lib/auth/use-post-auth-redirect.ts](apps/web/src/lib/auth/use-post-auth-redirect.ts)
- [apps/web/src/lib/cli-auth/api.test.ts](apps/web/src/lib/cli-auth/api.test.ts)
- [apps/web/src/lib/cli-auth/api.ts](apps/web/src/lib/cli-auth/api.ts)
- [packages/api/src/middleware/auth/api-key.ts](packages/api/src/middleware/auth/api-key.ts)
- [packages/api/src/middleware/auth/resolve.ts](packages/api/src/middleware/auth/resolve.ts)
- [packages/api/src/routes/user.ts](packages/api/src/routes/user.ts)
- [packages/api/src/services/api-key-service.ts](packages/api/src/services/api-key-service.ts)
- [packages/api/src/services/audit-service.ts](packages/api/src/services/audit-service.ts)

</details>



## Purpose and Scope

This page details the implementation of workspace API keys and the CLI authentication session handshake within OneCLI. Workspace API keys provide programmatic and machine access to the control plane, utilizing cryptographic generation, strict scoping (workspace vs organization), and personal-versus-service key classification. The CLI auth session handshake allows command-line interface users to securely exchange a device login code for an authenticated workspace context via the web dashboard.

---

## Workspace API Key Architecture & Provisioning

API keys are generated cryptographically using `randomBytes` and carry prefixes depending on their resource scope: workspace-scoped keys use `oc_`, while organization-scoped administrator keys use `oc_org_` [packages/api/src/services/api-key-service.ts:6-9]().

### Scopes and Generation Functions

- **`generateApiKey(scope?: ResourceScope)`**: Produces the prefixed hex string [packages/api/src/services/api-key-service.ts:6-9]().
- **`ensureApiKey(userId: string, scope: ResourceScope)`**: Idempotently fetches an existing personal API key for the user within the given scope, or lazily provisions one if none exists [packages/api/src/services/api-key-service.ts:58-78](). This ensures dashboard read paths return the user's personal key for proper audit attribution [packages/api/src/services/api-key-service.ts:45-57]().
- **`regenerateApiKey(userId: string, scope: ResourceScope)`**: Rotates the user's personal key by generating a new token and updating or inserting the database record [packages/api/src/services/api-key-service.ts:11-43]().

```typescript
export const generateApiKey = (scope?: ResourceScope) => {
  const prefix = scope && isOrgScope(scope) ? "oc_org_" : "oc_";
  return `${prefix}${randomBytes(32).toString("hex")}`;
};
```

**Sources:** [packages/api/src/services/api-key-service.ts:1-78]()

---

## User Keys vs. Service Keys

OneCLI separates API keys into two operational kinds (`kind: "user"` vs `kind: "service"`):

1. **User Keys (`kind: "user"`)**: Tied directly to a human user and a specific scope (workspace or organization). Personal key management helpers like `ensureApiKey` and `regenerateApiKey` explicitly filter by `kind: "user"` to prevent interference with automated machine credentials [packages/api/src/services/api-key-service.ts:22-25]().
2. **Service Keys (`kind: "service"`)**: Platform-minted machine credentials created for specialized background integrations (such as channel presences and approval daemons) [packages/api/src/services/api-key-service.ts:81-90](). Although generated for automation, they reference an underlying human user (`userId`) whose workspace access and permissions are re-validated on every use [packages/api/src/services/api-key-service.ts:91-113]().

Service keys are torn down via explicit revocation helpers that strictly target `kind: "service"` rows to prevent accidental deletion of human user keys [packages/api/src/services/api-key-service.ts:115-122]().

**Sources:** [packages/api/src/services/api-key-service.ts:22-122]()

---

## API-Key Authentication & Tenancy Resolution

When a request enters the Hono API control plane carrying an API key in its headers, the authentication middleware resolves the principal and binds the tenant context (`organizationId` and `workspaceId`) [packages/api/src/middleware/auth/resolve.ts:46-111]().

Tenancy headers such as `X-Workspace-Id` and `X-Organization-Id` dictate explicit scoping:
- **`resolveOrganizationId`**: Validates the `X-Organization-Id` header against active user organization memberships [packages/api/src/middleware/auth/resolve.ts:46-59]().
- **`resolveWorkspaceId`**: Resolves the target workspace via `X-Workspace-Id`, enforcing multi-org user membership rules and role access checks (`canAccessWorkspaceAsUser`) [packages/api/src/middleware/auth/resolve.ts:61-111]().

**Sources:** [packages/api/src/middleware/auth/resolve.ts:46-111]()

---

## CLI Auth Session Handshake

The CLI authentication handshake bridges an unauthenticated CLI device flow with an authenticated web dashboard session.

### Handshake Sequence

**Diagram: CLI Auth Session Handshake**

```mermaid
sequenceDiagram
    participant CLI as "OneCLI CLI"
    participant API as "API Control Plane"
    participant Web as "Next.js Dashboard<br/>(apps/web)"
    
    CLI->>API: "Initiate Device Login (Get Code)"
    API-->>CLI: "Display Device Code (e.g. ABCD-1234)"
    CLI->>Web: "Open Browser to /auth/cli"
    
    Web->>API: "GET /v1/auth/cli/options"
    API-->>Web: "CliConnectOptions (Orgs & Workspaces)"
    
    Note over Web: "User selects workspace & confirms"
    
    Web->>API: "POST /v1/auth/cli/confirm (X-Workspace-Id, code)"
    activate API
    API->>API: "Bind CLI session to Workspace"
    API-->>Web: "204 No Content"
    deactivate API
    
    CLI->>API: "Poll / Exchange Code for Token"
    API-->>CLI: "Issue Workspace API Key"
```

**Sources:** [apps/web/src/lib/cli-auth/api.ts:19-45](), [apps/web/src/lib/cli-auth/api.test.ts:40-52]()

### CLI Auth Web Actions

The dashboard provides client utilities to fetch connection options and complete the confirmation step [apps/web/src/lib/cli-auth/api.ts:19-45]():

- **`getCliConnectOptions()`**: Queries `GET /v1/auth/cli/options` to retrieve organizations and their nested workspaces [apps/web/src/lib/cli-auth/api.ts:19-21]().
- **`confirmCliSession(code: string, workspaceId: string)`**: Submits the device code via `POST /v1/auth/cli/confirm`, injecting the chosen workspace via the `X-Workspace-Id` header [apps/web/src/lib/cli-auth/api.ts:32-45]().

**Sources:** [apps/web/src/lib/cli-auth/api.ts:1-45](), [apps/web/src/lib/cli-auth/api.test.ts:1-52]()

---

## Code Entity Architecture

**Diagram: Code Entity Space for API Keys and CLI Auth**

```mermaid
graph TD
    subgraph "Web Actions & Client (apps/web/src/lib/)"
        ApiKeyAction["api-key.ts<br/>(getApiKey, regenerateApiKey)"]
        CliAuthClient["cli-auth/api.ts<br/>(getCliConnectOptions, confirmCliSession)"]
    end

    subgraph "API Services (packages/api/src/services/)"
        ApiKeyService["api-key-service.ts<br/>(ensureApiKey, regenerateApiKey, createServiceApiKey)"]
        ResolveService["middleware/auth/resolve.ts<br/>(resolveWorkspaceId, resolveOrganizationId)"]
    end

    ApiKeyAction --> ApiKeyService
    CliAuthClient --> ResolveService
```

**Sources:** [apps/web/src/lib/actions/api-key.ts:1-45](), [apps/web/src/lib/cli-auth/api.ts:1-45](), [packages/api/src/services/api-key-service.ts:1-122](), [packages/api/src/middleware/auth/resolve.ts:46-111]()

---

# Page: Container Configuration

# Container Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sandbox-supervisor/src/harness/testing/mock-provider.ts](apps/sandbox-supervisor/src/harness/testing/mock-provider.ts)
- [apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts](apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts)
- [apps/web/src/hooks/use-agents.ts](apps/web/src/hooks/use-agents.ts)
- [docker/agent.Dockerfile](docker/agent.Dockerfile)
- [packages/api/src/routes/agents.ts](packages/api/src/routes/agents.ts)
- [packages/api/src/routes/container-config.ts](packages/api/src/routes/container-config.ts)
- [packages/api/src/routes/instance.ts](packages/api/src/routes/instance.ts)
- [packages/api/src/services/agent-service.ts](packages/api/src/services/agent-service.ts)
- [packages/api/src/validations/agent.ts](packages/api/src/validations/agent.ts)

</details>



This page documents how the OneCLI SDK and runner plane configure Docker containers to route traffic through the gateway with proper CA certificate trust. It covers the specific environment variables, volume mounts, and host mappings that are injected into container arguments. The configuration is server-controlled via the `/v1/container-config` endpoint [packages/api/src/routes/container-config.ts:34-134](), allowing the gateway to update injection logic without requiring SDK or runner updates.

## Purpose and Scope

The container configuration system ensures that AI agents running in sandboxes are transparently intercepted by the OneCLI gateway. The SDK or hosted runner calls `GET /v1/container-config` [packages/api/src/routes/container-config.ts:34-34]() to retrieve a payload containing environment variables, CA certificate data, and networking instructions. The server controls all variable names and paths; the client simply applies them to the container runtime.

Sources: [packages/api/src/routes/container-config.ts:30-34](), [packages/api/src/routes/container-config.ts:109-114]()

## Agent Resolution Logic

Before a configuration is built, the API must resolve which `Agent` identity the container will assume. This resolution relies on an explicit agent identifier parameter (`agent=`) or falls back to legacy default semantics for older workspaces [packages/api/src/routes/container-config.ts:39-51]().

### Agent Resolution Flow

```mermaid
sequenceDiagram
    participant Client as "SDK / Runner"
    participant API as "containerConfigRoutes (routes/container-config.ts)"
    participant Svc as "resolveContainerConfigAgent (services/container-config-service.ts)"
    participant DB as "db.agent (Prisma)"

    Client->>API: "GET /v1/container-config?agent=identifier"
    API->>Svc: "resolveContainerConfigAgent(workspaceId, agentIdentifier)"
    
    alt identifier provided
        Svc->>DB: "findFirst({ where: { identifier, workspaceId } })"
        DB-->>Svc: "Agent Record"
    else identifier omitted (Legacy)
        Svc->>DB: "findFirst({ where: { isDefault: true, workspaceId } })"
        Note over Svc,DB: "Only works for pre-v2 workspaces"
    end

    Svc-->>API: "Resolution Result"
    
    alt identifier-not-found
        API-->>Client: "404 AGENT_NOT_FOUND"
    else no-legacy-default
        API-->>Client: "404 AGENT_REQUIRED / NO_AGENTS"
    else success
        API->>Svc: "buildContainerConfig({ agent, ... })"
        Svc-->>API: "Config Object"
        API-->>Client: "200 OK (JSON Config)"
    end
```

Sources: [packages/api/src/routes/container-config.ts:39-51](), [packages/api/src/routes/container-config.ts:53-71](), [packages/api/src/routes/container-config.ts:73-107](), [packages/api/src/services/agent-service.ts:160-169]()

## Configuration Assembly

The `buildContainerConfig` function assembles the final payload. This includes the agent's unique access token, which is used for proxy authentication and request scoping.

### Entity Mapping: Logic to Code

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Route Handler** | `containerConfigRoutes` | Expresses HTTP route logic in `packages/api/src/routes/container-config.ts` [packages/api/src/routes/container-config.ts:23-23]() |
| **Resolution Helper** | `resolveContainerConfigAgent` | Maps query parameters or legacy defaults to an `Agent` record. |
| **Payload Builder** | `buildContainerConfig` | Composes the environment and certificate data for the agent. |
| **Token Generator** | `generateAccessToken` | Creates the `aoc_` prefixed token used in proxy URLs [packages/api/src/services/agent-service.ts:26-27](). |
| **Agent Identifier** | `IDENTIFIER_REGEX` | Validates the agent slug format [packages/api/src/validations/agent.ts:4-4](). |

Sources: [packages/api/src/routes/container-config.ts:23-23](), [packages/api/src/services/agent-service.ts:26-27](), [packages/api/src/services/container-config-service.ts:5-7](), [packages/api/src/validations/agent.ts:4-4]()

## Proxy and Environment Injection

The configuration payload instructs the container to route traffic through the gateway by setting standard proxy environment variables.

### Proxy URL Construction
The gateway URL follows the format: `http://x:{accessToken}@{gatewayHost}:{port}`.
*   **Username**: Always `x`.
*   **Password**: The agent's `accessToken` (e.g., `aoc_...`).
*   **Host**: Usually `host.docker.internal` for local development or a specific service discovery address in production environments.

### Injected Environment Variables
| Variable | Purpose |
| :--- | :--- |
| `HTTP_PROXY` / `HTTPS_PROXY` | Standard routing variables for tools like `curl`, Python `requests`, etc. |
| `NODE_EXTRA_CA_CERTS` | Points to the mounted CA certificate file for Node.js runtimes. |
| `NODE_USE_ENV_PROXY` | Forces Node.js runtimes to respect environment proxy settings. |
| `GIT_TERMINAL_PROMPT` | Set to `0` to prevent Git from hanging on authentication prompts during proxy operations. |
| `GIT_HTTP_PROXY_AUTHMETHOD` | Set to `basic` to ensure Git uses the embedded token correctly. |

Sources: [packages/api/src/routes/container-config.ts:34-134](), [packages/api/src/services/agent-service.ts:48-48]()

## CA Certificate Management

Because the gateway performs Man-in-the-Middle (MITM) interception to inspect traffic and inject credentials, the agent container must trust the gateway's root CA certificate.

### CA Infrastructure Flow

```mermaid
graph TD
    subgraph "GatewayRuntime"
        CA_Gen["ca.rs: load_or_generate"]
        CA_PEM["ca.rs: ca_cert_pem"]
    end

    subgraph "ControlPlaneAPI"
        ConfigRoute["container-config.ts: containerConfigRoutes"]
    end

    subgraph "AgentSandboxContainer"
        CertFile["/tmp/onecli-gateway-ca.pem"]
        EnvVar["NODE_EXTRA_CA_CERTS"]
    end

    CA_Gen --> CA_PEM
    CA_PEM -- "PEM String" --> ConfigRoute
    ConfigRoute -- "caCertificate field" --> CertFile
    CertFile -. "Trusted by" .-> EnvVar
```

Sources: [apps/gateway/src/ca.rs:62-89](), [apps/gateway/src/ca.rs:122-124](), [packages/api/src/routes/container-config.ts:116-124]()

### Implementation Details
*   **Generation**: The gateway generates a root CA on startup or loads it from environment configuration.
*   **Mounting**: The SDK writes the `caCertificate` string to a temporary file on the host and mounts it into the container at the designated path (`caCertificateContainerPath`, typically `/tmp/onecli-gateway-ca.pem`).
*   **Trust**: Tools like Node.js are configured via `NODE_EXTRA_CA_CERTS` to include this file in their trusted root store.

Sources: [packages/api/src/routes/container-config.ts:116-124]()

## Networking and Host Mappings

To ensure the container can reach the gateway, especially on Linux environments where `host.docker.internal` is not automatically configured by default, the container configuration includes explicit host mappings.

### Linux Host Mapping
For Linux environments, the configuration injects:
`--add-host host.docker.internal:host-gateway`

This allows proxy environment variables (e.g., `HTTPS_PROXY=http://... @host.docker.internal:10255`) to resolve correctly to the host machine where the OneCLI gateway service is listening.

Sources: [packages/api/src/routes/container-config.ts:34-134]()

---

# Page: Deployment

# Deployment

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



This page provides an overview of OneCLI's deployment architecture and available deployment topologies for self-hosted and cloud installations. OneCLI uses a distributed architecture supporting standard team self-hosting, enterprise environments, and fully managed cloud platforms [docker/docker-compose.yml:3-10]().

For detailed instructions on deploying the Docker compose stack, service configurations, container hardening, and sandbox reaping, see [Docker Deployment](#9.1). For production-specific best practices, including external databases, origin and CORS configuration, egress IPs, scaling, and monitoring, see [Production Considerations](#9.2). For initial setup paths and environment variable validation, see [Getting Started](#2) and [Environment Configuration](#2.3).

---

## Deployment Modes & Editions

OneCLI supports multiple operational modes determined by environment variables like `ENTERPRISE_ENABLED` [docker/docker-compose.yml:84-90](). The system adapts its authentication providers, authorization layers, and scalability features based on the deployment tier.

**Deployment Topology & Entity Mapping**

```mermaid
graph TB
    subgraph "CloudDeployment[Cloud / Enterprise - apps/api-server/src/app.ts]"
        C_API["onecli-api:10256"]
        C_Web["onecli-web:10254"]
        C_Proxy["onecli-gateway:10255"]
        C_DB[("External_PostgreSQL")]
        C_Auth["Cognito_/_SSO_Provider"]
        
        C_Web --> C_DB
        C_API --> C_DB
        C_API --> C_Auth
        C_Proxy --> C_API
    end
    
    subgraph "SelfHosted[Standard Docker Compose - docker/docker-compose.yml]"
        S_Web["web:10254"]
        S_API["api:10256"]
        S_Proxy["gateway:10255"]
        S_DB[("postgres:18-alpine")]
        S_Migrate["onecli-migrations"]
        
        S_Migrate --> S_DB
        S_API --> S_DB
        S_Web --> S_API
        S_Proxy --> S_API
    end
```
Sources: [docker/docker-compose.yml:11-133](), [apps/api-server/src/app.ts:30-37]()

- **Standard OSS**: Self-hosted stack using PostgreSQL (`postgres:18-alpine`) and local state encryption via `SECRET_ENCRYPTION_KEY` [docker/docker-compose.yml:15-20]().
- **Enterprise**: Unlocks advanced security, SSO, SCIM provisioning, and multi-node capabilities via `ENTERPRISE_ENABLED=true` [docker/docker-compose.yml:84-90]().
- **Cloud**: Managed platform utilizing external RDS and cloud-native identity providers like AWS Cognito [apps/api-server/src/app.ts:30-37]().

---

## Service Architecture & Topologies

OneCLI v2+ uses a split-service architecture separating the Next.js dashboard (`web`), the Hono control plane (`api`), the Rust credential-injection proxy (`gateway`), and optional agent execution daemons [docker/docker-compose.yml:62-143]().

**Service Communication & Control Plane Flow**

```mermaid
graph LR
    subgraph "ClientSpace[Client / Agent Container]"
        Agent["AI_Agent_Container"]
    end

    subgraph "OneCLIStack[docker/docker-compose.yml]"
        Web["onecli-web:10254"]
        API["onecli-api:10256"]
        Gateway["onecli-gateway:10255"]
        Terminator["ssh-terminator:10257"]
    end

    Agent -->|"Proxy Request"| Gateway
    Gateway -->|"Credential Fetch"| API
    Web -->|"Management Actions"| API
    Agent -->|"Shell Session"| Terminator
```
Sources: [docker/docker-compose.yml:62-143](), [packages/api/src/lib/public-origins.ts:1-15]()

### Networking & Origin Derivation
The deployment derives all internal and external service URLs from the canonical `ONECLI_EXTERNAL_URL` configuration using `resolvePublicOrigins` [packages/api/src/lib/public-origins.ts:1-15](). It supports two distinct networking modes:
- **Ports Mode (`http`)**: Services operate on distinct ports on the same host [packages/api/src/lib/public-origins.ts:5-10]().
- **Proxy Mode (`https`)**: A reverse proxy consolidates traffic under a single origin, routing `/v1`, `/auth`, and `/gw` paths to backend services [packages/api/src/lib/public-origins.ts:5-10]().

For detailed configuration of origins, CORS policies, and proxy routing, see [Production Considerations](#9.2).

---

## Database Initialization & Migrations

Database schema management is decoupled from the main API process using a dedicated one-shot container [docker/docker-compose.yml:40-59](). 

The migration lifecycle ensures atomic schema upgrades:
1. The `postgres` service starts and completes its health check [docker/docker-compose.yml:25-30]().
2. The `migrations` container executes pending Prisma migrations and exits [docker/docker-compose.yml:40-43]().
3. The `api` service boots only after the migrations container completes successfully [docker/docker-compose.yml:76-77]().
4. The dashboard (`web`) and MITM proxy (`gateway`) wait for the API service to report healthy [docker/docker-compose.yml:62-133]().

Sources: [docker/docker-compose.yml:25-133]()

---

## Installation & Upgrading

Installs are managed via automated wrapper scripts or raw compose files [scripts/install.sh:45-57](), [docs/self-hosting.md:8-37]().

- **Scripted Install**: The curl-to-sh installer handles prerequisite checks, directory creation under `~/.onecli`, secret generation, and stack bootstrapping [scripts/install.sh:49-57]().
- **Upgrades**: Re-running the installation script or wizard updates all container images and refreshes running agent sandboxes [scripts/install.sh:37-43](), [docs/self-hosting.md:38-59]().

For step-by-step instructions on service stacks, compose files, and container hardening, see [Docker Deployment](#9.1).

---

## Hosted Agent & Production Overview

When deploying agent runners or production environments, additional infrastructure components come into play [scripts/install.sh:32-35](). 

- **Hosted Agent Infrastructure**: Enables secure execution of AI agent sandboxes via the `runner`, `sandbox-supervisor`, and `ssh-terminator` services [docker/docker-compose.yml:143](). For details, see [Hosted Agent Infrastructure](#11).
- **Production Hardening**: Requires externalizing database storage, configuring strict CORS rules via `trustedBrowserOrigin`, and managing resource limits [packages/api/src/lib/public-origins.ts:1-15](), [packages/api/src/lib/cors-contract.test.ts:1-67](). For complete guidelines, see [Production Considerations](#9.2).

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.yml](docker/docker-compose.yml)
- [scripts/install.sh](scripts/install.sh)

</details>



This document details the multi-service Docker deployment stack for OneCLI, covering the compose stack service-by-service, container hardening practices, volume management, installation and upgrade flows, and sandbox reaping logic. For production scaling considerations, refer to [9.2 Production Considerations](). For local development workflows without Docker, refer to [2.2 Local Development Setup]().

## Compose Stack Service-by-Service

The OneCLI self-hosted stack is orchestrated via `docker/docker-compose.yml` [docker/docker-compose.yml:3-11](). It defines a core set of services for the data layer, control plane, and traffic proxy, along with optional service profiles for hosted agents and communication channels.

**Service Topology and Code Entites**

```mermaid
graph TB
    subgraph "OneCLI Docker Stack"
        Postgres["postgres<br/>postgres:18-alpine"]
        Migrations["migrations<br/>onecli-migrations"]
        API["api<br/>onecli-api"]
        Web["web<br/>onecli-web"]
        Gateway["gateway<br/>onecli-gateway"]
        Runner["runner<br/>onecli-runner"]
        Terminator["ssh-terminator<br/>onecli-ssh-terminator"]
        Adapter["channel-adapter<br/>onecli-channel-adapter"]
    end

    Migrations -->|Depends On Healthy| Postgres
    API -->|Depends On Success| Migrations
    API -->|Depends On Healthy| Postgres
    Web -->|Depends On Healthy| API
    Gateway -->|Depends On Healthy| API
    Runner -->|Depends On API| API
    Terminator -->|Depends On API| API
    Adapter -->|Depends On API| API
```
Sources: [docker/docker-compose.yml:11-197]()

### Core and Profile Services Reference

| Service Name | Image Ref / Build Source | Role and Configuration |
| :--- | :--- | :--- |
| `postgres` | `postgres:18-alpine` | Primary transactional database storing models for organizations, workspaces, users, agents, and secrets [docker/docker-compose.yml:15-32](). |
| `migrations` | `ghcr.io/onecli/onecli-migrations` | One-shot initialization container applying Prisma database migrations, exiting upon completion [docker/docker-compose.yml:40-58](). |
| `api` | `ghcr.io/onecli/onecli-api` | Hono-based control plane server handling core API routes, authentication, and internal vault logic [docker/docker-compose.yml:62-108](). |
| `web` | `ghcr.io/onecli/onecli-web` | Next.js dashboard providing the user interface and server actions [docker/docker-compose.yml:144-165](). |
| `gateway` | `ghcr.io/onecli/onecli-gateway` | Rust-based MITM reverse proxy responsible for dynamic credential injection and policy enforcement [docker/docker-compose.yml:171-197](). |
| `runner` | `ghcr.io/onecli/onecli-runner` | Outbound-only runner daemon polling control plane for execution work and managing Docker agent sandboxes (profile: `runner`) [scripts/install.sh:32-35](). |
| `ssh-terminator` | `ghcr.io/onecli/onecli-ssh-terminator` | SSH front door issuing short-lived certificates and bridging shell sessions into agent containers [docker/docker-compose.yml:98-102](). |
| `channel-adapter` | `ghcr.io/onecli/onecli-channel-adapter` | Stateless messaging daemon connecting communication channels like Slack Socket Mode to the control plane [scripts/install.sh:162-164](). |

Sources: [docker/docker-compose.yml:11-197](), [scripts/install.sh:32-35]()

## Container Hardening

All OneCLI production containers apply strict security constraints to minimize attack surface and enforce principle of least privilege.

**Container Security Hardening**

```mermaid
graph LR
    subgraph "Hardening Controls"
        NonRoot["Non-Root User<br/>(Baked into Image)"]
        NoPriv["security_opt:<br/>no-new-privileges:true"]
        CapDrop["cap_drop:<br/>ALL"]
    end

    subgraph "Enforced Services"
        S_Mig["migrations"]
        S_API["api"]
        S_Web["web"]
        S_GW["gateway"]
    end

    NonRoot --> S_Mig
    NonRoot --> S_API
    NonRoot --> S_Web
    NonRoot --> S_GW
    
    NoPriv --> S_Mig
    NoPriv --> S_API
    
    CapDrop --> S_Mig
    CapDrop --> S_API
```
Sources: [docker/docker-compose.yml:44-47](), [docker/docker-compose.yml:69-72]()

Services execute using non-root users baked into container images, explicitly dropping all Linux capabilities via `cap_drop: [ALL]` and prohibiting privilege escalation via `security_opt: [no-new-privileges:true]` [docker/docker-compose.yml:44-47](), [docker/docker-compose.yml:69-72]().

Sources: [docker/docker-compose.yml:44-47](), [docker/docker-compose.yml:69-72]()

## Install and Upgrade Flow

The automated installation and upgrade script (`scripts/install.sh`) handles environment bootstrapping, Docker orchestration, and container synchronization.

**Installation and Upgrade Pipeline**

```mermaid
graph TD
    Start["curl -fsSL onecli.sh/install | sh"] --> Detect["Detect Bind Host & Ports<br/>scripts/install.sh:80-130"]
    Detect --> Secrets["Generate Required Secrets<br/>(BETTER_AUTH_SECRET, SECRET_ENCRYPTION_KEY)"]
    Secrets --> Compose["Download docker-compose.yml<br/>scripts/install.sh:55-76"]
    Compose --> Pull["docker compose pull"]
    Pull --> Up["docker compose up -d --wait"]
    Up --> Reaping{"ONECLI_KEEP_SANDBOXES=1?"}
    Reaping -->|No| Reap["Restart Active Sandboxes<br/>onto New Image"]
    Reaping -->|Yes| Done["Upgrade Complete"]
    Reap --> Done
```
Sources: [scripts/install.sh:37-44](), [scripts/install.sh:134-144]()

### Sandbox Reaping Logic
When re-running the installation script for upgrades, the script pulls updated container images and restarts the project [scripts/install.sh:37-39](). By default, it also reaps and restarts existing agent sandboxes to ensure they run on the newly published agent image version [scripts/install.sh:38-39](). This behavior can be bypassed by exporting `ONECLI_KEEP_SANDBOXES=1` before executing the upgrade script [scripts/install.sh:40-43]().

Sources: [scripts/install.sh:37-44]()

---

# Page: Production Considerations

# Production Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/lib/app-origin.test.ts](packages/api/src/lib/app-origin.test.ts)
- [packages/api/src/lib/app-origin.ts](packages/api/src/lib/app-origin.ts)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)
- [packages/api/src/lib/request-origin.ts](packages/api/src/lib/request-origin.ts)
- [packages/api/src/routes/apps-callback-origin.test.ts](packages/api/src/routes/apps-callback-origin.test.ts)
- [packages/api/src/routes/apps.ts](packages/api/src/routes/apps.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [turbo.json](turbo.json)

</details>



This wiki page covers best practices and technical specifications for deploying OneCLI in production environments. It details external database configurations, proxy vs. ports networking modes, origin and CORS resolution logic, published egress identities, horizontal scaling topologies, and system monitoring.

---

## 1. Database Architecture

Production deployments require an external PostgreSQL instance for persistence, multi-replica synchronization, and backup management. 

### External PostgreSQL
The database connection is defined via the `DATABASE_URL` environment variable, which must be injected into the API control plane, the migration runner, and the Rust gateway [packages/db/prisma/schema.prisma:5-8](). 
- **Migrations:** Applied via a one-shot container execution (`prisma migrate deploy`) prior to launching the API control plane [docs/self-hosting.md:105-111]().
- **Gateway Database Access:** The Rust gateway connects directly to PostgreSQL using `sqlx` to perform high-performance, read-only lookups for session tokens, API keys, and secret metadata [apps/gateway/src/db.rs:1-18]().

**Diagram: Database Connectivity and Data Flow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        API["api-server (packages/api)"]
        GW["onecli-gateway (apps/gateway)"]
        Mig["migrations (Prisma Engine)"]
    end

    subgraph "Data Space"
        DB[("PostgreSQL Instance")]
        Schema["Prisma Schema [packages/db/prisma/schema.prisma]"]
    end

    Mig -->|"prisma migrate deploy"| DB
    API -->|"Read/Write (Prisma Client)"| DB
    GW -->|"Read-only Queries (sqlx Pool)"| DB
    Schema -.->|"Defines Schema"| DB
```
Sources: [packages/db/prisma/schema.prisma:5-8](), [docs/self-hosting.md:105-111]()

---

## 2. Networking Modes & Origin Configuration

OneCLI determines its public routing behavior based on the scheme and configuration of `ONECLI_EXTERNAL_URL` [.env.example:27-46]().

### Ports Mode vs. Proxy Mode
- **Ports Mode (`http` scheme):** The API server, web dashboard, and Rust gateway run on distinct ports (`10256`, `10254`, and `10255` respectively) on the host network.
- **Proxy Mode (`https` scheme):** A reverse proxy (such as Nginx, Caddy, or an AWS ALB) terminates TLS and routes traffic to internal container ports based on path prefixes (`/v1` and `/auth` to the API server, `/gw` to the gateway, and everything else to the web dashboard) [.env.example:27-46]().

### Origin and CORS Resolution
The API server dynamically resolves incoming request origins, API callback URIs, and browser destinations using request header inspection [`originFromHeaders`]([packages/api/src/lib/app-origin.ts:53-75]()) and environment overrides [`getAppOrigin`]([packages/api/src/lib/request-origin.ts:111-118]()).

**Diagram: Request Origin Resolution Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        Req["Incoming HTTP Request"]
        HeaderFn["originFromHeaders() [packages/api/src/lib/app-origin.ts]"]
        AppOrigin["getAppOrigin() [packages/api/src/lib/request-origin.ts]"]
        ApiCallback["getApiCallbackOrigin() [packages/api/src/lib/request-origin.ts]"]
    end

    Req --> HeaderFn
    HeaderFn -->|"X-Forwarded-Host / Host"| AppOrigin
    HeaderFn -->|"API Endpoint Matching"| ApiCallback
```
Sources: [.env.example:27-46](), [packages/api/src/lib/app-origin.ts:53-75](), [packages/api/src/lib/request-origin.ts:111-118]()

---

## 3. Published Egress Identity

For enterprise environments requiring strict egress filtering, OneCLI allows operators to publish fixed outbound IPv4 addresses. 

- **Configuration:** Set `EGRESS_IPV4_ADDRESSES` as a comma-separated list of IPv4 literals (no CIDR suffix) along with an optional `EGRESS_REGION` label [.env.example:96-106]().
- **Endpoint:** When configured, the API server publishes this data via `GET /v1/instance/egress` matching the AWS `ip-ranges.json` schema. Unconfigured instances return a `404` status code [.env.example:96-106]().

Sources: [.env.example:96-106]()

---

## 4. Scaling & High Availability

### Gateway Horizontal Scaling
Running multiple instances of the Rust gateway requires an enterprise license (`ENTERPRISE_ENABLED=true`) coupled with a Redis instance (`REDIS_HOST`, `REDIS_PORT`) to synchronize rate-limiting windows and cache invalidation across nodes [turbo.json:217-226]().

### Hosted Agent Infrastructure
The runner daemon (`runner`) orchestrates agent sandboxes. Production scaling variables limit resource consumption:
- `RUNNER_MAX_SANDBOXES`: Maximum concurrent agent sandboxes [turbo.json:148-148]().
- `RUNNER_SANDBOX_MEMORY_MB`: Memory allocation per sandbox (default `2048`) [turbo.json:149-149]().
- `RUNNER_SANDBOX_CPUS`: CPU shares per sandbox [turbo.json:150-150]().

Sources: [turbo.json:148-152](), [turbo.json:217-226]()

---

## 5. Monitoring, Health Checks & Versioning

- **Health Endpoints:** The gateway exposes `/healthz`, and the API server exposes `/v1/health` to verify database connectivity and migration status.
- **Structured Logging:** Production log output should be set to JSON format by configuring `LOG_FORMAT=json` for ingestion into external log management pipelines.
- **Versioning:** Deployments should pin exact release tags using `ONECLI_VERSION` in the orchestration environment [docs/self-hosting.md:76-85]().

Sources: [docs/self-hosting.md:76-85]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [package.json](package.json)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/src/index.ts](packages/db/src/index.ts)

</details>



This page serves as a high-level overview of development practices, workflows, and architecture for contributors to the OneCLI codebase. For detailed information, consult the child pages:
- Monorepo Structure: See [Monorepo Structure](#10.1).
- Build System: See [Build System](#10.2).
- CI/CD Pipeline: See [CI/CD Pipeline](#10.3).
- Database Migrations: See [Database Migrations](#10.4).
- Testing Strategy: See [Testing Strategy](#10.5).

Sources: [package.json:1-54](), [CONTRIBUTING.md:1-103]()

---

## Monorepo Structure

OneCLI is organized as a pnpm workspace monorepo [package.json:38]() separating core applications under `apps/` and shared packages under `packages/`. It enforces shared linting, TypeScript configurations, and dependency conventions across all internal modules.

For details on the workspace layout, app-to-package relationships, and dependency conventions, see [Monorepo Structure](#10.1).

Sources: [package.json:1-54]()

---

## Build System

The project uses a Turbo task graph [package.json:5]() to orchestrate builds, linting, type-checking, and tests. Setup helpers like `scripts/setup/index.mjs` [package.json:7]() and custom launcher scripts like `scripts/dev.mjs` [package.json:6]() simplify local development workflows. Cargo release profiles govern Rust binaries.

For details on task graphs, caching, build helpers, and common commands, see [Build System](#10.2).

Sources: [package.json:4-27]()

---

## CI/CD Pipeline

GitHub Actions workflows execute continuous integration tasks including linting, building, TypeScript unit tests, Rust cargo tests, and end-to-end suites. Automated guards enforce client-bundle integrity, migration drift checks, and enterprise boundary compliance via tests such as `ee-boundary.test.ts` [packages/api/src/licensing/ee-boundary.test.ts:1-22](). Release-please handles versioning, and multi-architecture images are published to GHCR. Husky manages pre-push hooks [package.json:26]().

### CI and Boundary Enforcement Architecture

```mermaid
graph TD
    subgraph "Code Entities"
        BoundaryTest["packages/api/src/licensing/ee-boundary.test.ts"]
        PackageJson["package.json"]
        GitHubWorkflow[".github/workflows/ci.yml"]
    end

    subgraph "System Operations"
        PrePush["husky pre-push"] -- "Runs" --> Check["pnpm run check"]
        Check -- "Executes" --> LicensingTest["test:licensing"]
        LicensingTest -- "Invokes" --> BoundaryTest
        GitHubWorkflow -- "Triggers" --> CIBuild["pnpm build & test"]
    end

    BoundaryTest -.-> EELicense["LICENSE-ENTERPRISE"]
```

Sources: [package.json:13-15](), [packages/api/src/licensing/ee-boundary.test.ts:1-35]()

For details on workflow jobs, branch protections, guards, and release automation, see [CI/CD Pipeline](#10.3).

Sources: [package.json:13-26](), [packages/api/src/licensing/ee-boundary.test.ts:1-35]()

---

## Database Migrations

Database schema changes are managed via Prisma ORM (`packages/db/prisma/schema.prisma`). Developers use commands like `pnpm db:migrate` [package.json:23]() and `pnpm db:push` [package.json:22]() to apply schema changes, following conventions such as pluralization, snake_case constraints, and UUID denormalization.

For details on migration workflows, history conventions, and drift detection, see [Database Migrations](#10.4).

Sources: [package.json:21-24]()

---

## Testing Strategy

OneCLI employs a multi-tier testing strategy ranging from Vitest unit suites, `.pg.test.ts` Postgres proof suites with hermetic environment isolation, Rust `cargo test` suites, to gateway-e2e and hosted-e2e integration environments.

### Testing Harness Topology

```mermaid
graph TD
    subgraph "Test Harnesses"
        VitestUnit["Vitest Unit Tests"]
        PGTest["Postgres Proof Suites (.pg.test.ts)"]
        CargoTest["Rust Cargo Tests"]
        E2ESuites["Gateway & Hosted E2E Suites"]
    end

    subgraph "Code Entities & Scripts"
        TurboTest["turbo run test"]
        PackageScript["package.json test scripts"]
        LicensingTestTarget["pnpm --filter @onecli/api test:licensing"]
    end

    PackageScript -- "Invokes" --> TurboTest
    PackageScript -- "Invokes" --> LicensingTestTarget
    TurboTest -- "Executes" --> VitestUnit
    TurboTest -- "Executes" --> CargoTest
    PGTest -.-> DBClient["packages/db"]
    E2ESuites -.-> GatewayApp["apps/gateway"]
```

Sources: [package.json:13-25]()

For details on test tiers, environment isolation, proof suites, and execution harnesses, see [Testing Strategy](#10.5).

Sources: [package.json:13-25]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [apps/web/eslint.config.js](apps/web/eslint.config.js)
- [package.json](package.json)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/eslint-config/base.js](packages/eslint-config/base.js)
- [packages/eslint-config/next.js](packages/eslint-config/next.js)
- [packages/eslint-config/package.json](packages/eslint-config/package.json)
- [packages/eslint-config/react-internal.js](packages/eslint-config/react-internal.js)
- [packages/typescript-config/package.json](packages/typescript-config/package.json)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



This document details the pnpm workspace layout, package organization, shared configuration layers (ESLint and TypeScript), dependency conventions, and task orchestration structure of the OneCLI monorepo. It governs how runtime applications in `apps/` and shared libraries in `packages/` are structured and interconnected.

For build pipeline caching and execution flows, see [Build System](#10.2). For database package specifics, see [Database Migrations](#10.4).

## Workspace Layout & pnpm Configuration

OneCLI is structured as a pnpm workspace orchestrated by Turbo [package.json:35-38](). The root `package.json` defines the workspace boundaries, engine constraints (`node >= 22`), package manager version (`pnpm@9.0.0`), and shared scripts for building, linting, formatting, and testing [package.json:1-54]().

**Workspace Dependency Graph**

```mermaid
graph TB
    Root["Root package.json<br/>(package.json:1-54)"]
    Workspace["pnpm Workspace<br/>(pnpm-lock.yaml)"]
    Apps["apps/*"]
    Packages["packages/*"]
    
    Root --> Workspace
    Workspace --> Apps
    Workspace --> Packages
    
    Apps --> Web["@onecli/web<br/>(apps/web)"]
    Apps --> Gateway["@onecli/gateway<br/>(apps/gateway)"]
    
    Packages --> DB["@onecli/db<br/>(packages/db)"]
    Packages --> UI["@onecli/ui<br/>(packages/ui)"]
    Packages --> ESLint["@onecli/eslint-config<br/>(packages/eslint-config)"]
    Packages --> TSConfig["@onecli/typescript-config"]
    
    Web -.->|workspace:*| DB
    Web -.->|workspace:*| UI
    Web -.->|workspace:*| ESLint
    DB -.->|workspace:*| TSConfig
```

**Sources:** [package.json:1-54](), [packages/db/package.json:1-28](), [packages/eslint-config/package.json:1-25]()

## Applications vs. Shared Packages

The monorepo separates deployment-ready services (`apps/`) from reusable libraries (`packages/`).

### Applications (`apps/`)
- **`apps/web`**: The Next.js management dashboard [apps/web/eslint.config.js:1-6](). Configured via custom Next.js ESLint rules and connected to the backend control plane.
- **`apps/gateway`**: The Rust proxy gateway handling credential injection, MITM request interception, and egress rule enforcement.

### Shared Packages (`packages/`)
- **`packages/db`**: Prisma ORM abstraction layer, database client initialization [packages/db/src/index.ts:1-33](), and migration scripts [packages/db/package.json:1-28]().
- **`packages/ui`**: Shared React component library including primitive UI elements and layout components like `SidebarProvider` [packages/ui/src/components/sidebar.tsx:55-141]().
- **`packages/eslint-config`**: Monorepo-wide ESLint configuration profiles [packages/eslint-config/package.json:1-25]().
- **`packages/typescript-config`**: Centralized TypeScript compilation targets and compiler options.

**Sources:** [packages/db/src/index.ts:1-33](), [packages/db/package.json:1-28](), [packages/eslint-config/package.json:1-25](), [packages/ui/src/components/sidebar.tsx:55-141](), [apps/web/eslint.config.js:1-6]()

## Shared ESLint & TypeScript Configurations

To maintain uniform code quality and lint rules across TypeScript and React codebases, OneCLI encapsulates lint configurations within `packages/eslint-config`.

**ESLint Configuration Resolution**

```mermaid
graph LR
    Consumer["Consumer App/Package<br/>(apps/web, packages/ui)"] --> NextConfig["@onecli/eslint-config/next-js<br/>(packages/eslint-config/next.js)"]
    Consumer --> ReactConfig["@onecli/eslint-config/react-internal<br/>(packages/eslint-config/react-internal.js)"]
    Consumer --> BaseConfig["@onecli/eslint-config/base<br/>(packages/eslint-config/base.js)"]
    
    NextConfig --> BaseConfig
    ReactConfig --> BaseConfig
    
    BaseConfig --> JS["@eslint/js"]
    BaseConfig --> Prettier["eslint-config-prettier"]
    BaseConfig --> TSES["typescript-eslint"]
    BaseConfig --> Turbo["eslint-plugin-turbo"]
```

**Sources:** [packages/eslint-config/base.js:1-32](), [packages/eslint-config/next.js:1-46](), [packages/eslint-config/react-internal.js:1-35](), [apps/web/eslint.config.js:1-6]()

The configuration package exports three main entry points defined in `packages/eslint-config/package.json:7-11`:
1. **`./base`**: Standard JavaScript/TypeScript rules, Prettier integration, and Turbo environment variable checks [packages/eslint-config/base.js:1-32]().
2. **`./next-js`**: Next.js core web vitals, React hooks rules, and accessibility plugins for dashboard web applications [packages/eslint-config/next.js:1-46]().
3. **`./react-internal`**: Component library configuration tailored for shared packages such as `packages/ui` [packages/eslint-config/react-internal.js:1-35]().

**Sources:** [packages/eslint-config/package.json:1-25](), [packages/eslint-config/base.js:1-32](), [packages/eslint-config/next.js:1-46](), [packages/eslint-config/react-internal.js:1-35]()

## Dependency Conventions & Protocols

Internal packages within the OneCLI monorepo adhere to strict dependency conventions:
- **`workspace:*` Protocol**: All internal references between packages and apps use `workspace:*` to guarantee that pnpm resolves local workspace packages rather than registry versions during development and build phases [packages/db/package.json:24]().
- **Database Client Singleton Pattern**: Packages like `@onecli/db` export a pre-initialized Prisma client singleton (`db`) configured with environment fallback parsing and global hot-reload caching in non-production environments [packages/db/src/index.ts:17-30]().

**Sources:** [packages/db/package.json:1-28](), [packages/db/src/index.ts:1-33](), [package.json:1-54]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [apps/gateway/Cargo.lock](apps/gateway/Cargo.lock)
- [apps/gateway/Cargo.toml](apps/gateway/Cargo.toml)
- [package.json](package.json)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [turbo.json](turbo.json)

</details>



This document details the build orchestration system used by OneCLI to coordinate compilation, type checking, linting, and testing across its polyglot monorepo. The system utilizes **Turbo** as its primary task runner to enable parallel execution, incremental builds, and caching.

## Overview

OneCLI employs **Turbo** to manage tasks spanning multiple apps and packages within the `pnpm` workspace. It orchestrates builds for both TypeScript-based Next.js apps and Rust services through a unified pipeline, ensuring efficiency and consistency.

Key aspects of the build system include:

- **Parallel Execution:** Turbo runs independent tasks in parallel, accelerating the overall build process.
- **Incremental Builds:** Only packages with changed inputs or dependencies are rebuilt.
- **Task Dependencies:** Turbo constructs a directed acyclic graph (DAG) of tasks respecting package dependencies, e.g., building dependencies before dependents.
- **Environment Management:** Critical environment variables are propagated and tracked to guarantee build correctness and caching safety.
- **Edition-Aware Builds:** Support for different editions (OSS, Cloud, Onprem) allows swapping implementations or configurations at build time as needed.

Environment variables that affect the build or runtime behavior are declared in `turbo.json` under `globalEnv` and `globalPassThroughEnv` to control caching and task execution [turbo.json:1-183](), [package.json:1-54]().

**Sources:** [turbo.json:1-183](), [package.json:1-54]()

---

## Turbo Configuration

The `turbo.json` file defines the task graph, inputs, outputs, caching, and environment variable scoping for all tasks.

### Key Features of turbo.json

- **Global Environment Variables:** Lists of env vars under `globalEnv` and `globalPassThroughEnv` determine which environment values are shared and influence caching.
- **Tasks and Dependencies:** Tasks such as `build`, `lint`, `check-types`, etc., are configured with dependencies and their relevant inputs and outputs.
- **Rust Integration:** The Rust gateway workspace build (`@onecli/gateway#build`) is integrated as a Turbo task with explicit inputs of `crates/**`, `Cargo.toml`, and `Cargo.lock`, and output caching of `target/release/**`.
- **Persistent Dev Tasks:** Development tasks for the gateway and ssh-terminator are marked `persistent` and uncached to allow live server reloads during development.

### Task Pipeline Diagram (Excerpt)

```mermaid
graph TD
  Build["build"]
  Lint["lint"]
  CheckTypes["check-types"]
  Test["test"]
  Dev["dev"]

  BuildDep["^build"]
  LintDep["^lint"]
  CheckTypesDep["^check-types"]

  BuildDep --> Build
  LintDep --> Lint
  CheckTypesDep --> CheckTypes
  Build --> CheckTypes

  GatewayBuild["@onecli/gateway#build"]
  GatewayDev["@onecli/gateway#dev"]

  GatewayBuild --> Build
  GatewayBuild --> TargetRelease["target/release/**"]

  Build --> NextDist[".next/**"]
  Build --> DistDist["dist/**"]
```

This diagram illustrates how the `build` task depends on the `@onecli/gateway#build` Rust build task and generates outputs for the Next.js `.next` directory as well as generic `dist` folders. The dev tasks run persistently for live reloads without caching interference.

**Sources:** [turbo.json:184-245]()

---

## Core Build Commands

The root `package.json` defines scripts that wrap Turbo commands or launch helper scripts for common developer workflows.

| Command           | Implementation                                | Purpose                                                                                   |
|-------------------|-----------------------------------------------|-------------------------------------------------------------------------------------------|
| `pnpm build`       | `dotenv -e .env -- turbo run build`           | Runs production builds across all workspace projects with dependency ordering.            |
| `pnpm check-types` | `turbo run check-types`                        | Runs TypeScript and Rust type checks for all packages.                                   |
| `pnpm lint`        | `turbo run lint`                               | Runs linting across workspace packages.                                                  |
| `pnpm test`        | `turbo run test`                               | Runs all unit and integration tests.                                                     |
| `pnpm dev`         | `node scripts/dev.mjs`                          | Starts the development environment with live reload helpers and orchestration.           |
| `pnpm setup`       | `node scripts/setup/index.mjs`                  | Runs setup scripts for initial environment provisioning, secrets, and local configs.     |

The usage of `dotenv -e .env` in build scripts ensures local environment variables are loaded consistently.

**Sources:** [package.json:4-27](), [turbo.json:184-250]()

---

## Build Flow: Mapping Natural Language Concepts to Code Entities

This diagram bridges the conceptual build elements to the actual code entities and configuration files in the OneCLI repository.

```mermaid
graph LR
  subgraph "Orchestration"
    TurboJson["turbo.json"]
    RootPkg["package.json"]
  end

  subgraph "RustGateway"
    GatewayTask["@onecli/gateway#build"]
    CargoToml["apps/gateway/Cargo.toml"]
  end

  subgraph "TypeScriptWorkspace"
    DbPkg["packages/db/package.json"]
    PrismaSchema["packages/db/prisma/schema.prisma"]
  end

  RootPkg -->|invokes| TurboJson
  TurboJson -->|defines task| GatewayTask
  GatewayTask -->|inputs include| CargoToml

  DbPkg -->|tsc & prisma commands| PrismaSchema
```

This representation highlights how the root package triggers the Turbo task graph defined in `turbo.json`, which includes the Rust gateway build and TypeScript type-checking/migrations. The database Prisma schema resides in the `@onecli/db` package, influencing db generation commands.

**Sources:** [turbo.json:1-193](), [package.json:1-54](), [packages/db/package.json:1-28](), [packages/db/prisma/schema.prisma:1-130]()

---

## Polyglot Build Execution

### TypeScript & Next.js Workspace Pipeline

- The build caches `.next/**` and `dist/**` folder outputs to enable incremental rebuilds.
- `.next/cache/**` is explicitly excluded from caching to limit cache size and avoid caching ephemeral build caches.
- Formatting commands run Prettier across frontend & backend TypeScript/JS files and also run Prisma schema format on the db package.
- Type checking is done via `tsc --noEmit` per package, orchestrated by Turbo to run after builds.

### Rust Gateway Build Pipeline

- The Rust build task under `@onecli/gateway#build` watches `crates/**`, `Cargo.toml`, and `Cargo.lock` inputs.
- The build output is cached in `target/release/**` for optimal incremental compilation.
- A dedicated persistent no-cache dev task (`@onecli/gateway#dev`) runs the Rust gateway in dev mode to allow hot-reload cycles without cache invalidation.

**Sources:** [turbo.json:184-245](), [package.json:4-16](), [packages/db/package.json:10-18]()

---

## Scripts and Helpers

### `scripts/dev.mjs`

This script starts the development environment. It coordinates:

- Starting the Next.js app in dev mode.
- Launching the Rust gateway in dev mode.
- Managing environment variables and orchestrating process lifecycles.

### `scripts/setup/`

This directory contains setup helpers to provision:

- Initial `.env` files with generated secrets.
- Local database configuration.
- Certificates and other infrastructure dependencies.

These scripts streamline first-time setup and local environment bootstrapping.

**Sources:** [package.json:6-7](), inferred from scripts folder structure.

---

## Cargo Release Profiles for Rust Gateway

The Rust gateway’s workspace is declared in `apps/gateway/Cargo.toml`. It uses:

- Workspace member list scoped explicitly for license segmentation (Apache-2.0 vs Enterprise-edition crates).
- A `release` profile optimized for production builds with:
  - `opt-level = 3` for maximum optimization.
  - `strip = true` to reduce binary size.
  - `lto = "fat"` for link-time optimization.
  - `codegen-units = 1` for better codegen.
  - `panic = "abort"` to remove unwinding overhead.

The `dev` profile for packages uses `opt-level = 3` as well, an atypical choice to speed up dev iteration with optimized debug builds, trading off some compile time for runtime performance during development.

**Cargo Release Profile Excerpt:**

```toml
[profile.release]
opt-level = 3
strip = true
lto = "fat"
codegen-units = 1
panic = "abort"

[profile.dev.package."*"]
opt-level = 3
```

This setup balances fast optimized builds for production and sufficiently optimized dev builds.

**Sources:** [apps/gateway/Cargo.toml:6-104]()

---

## Database Build & Migration Commands

The database package `@onecli/db` wraps Prisma commands via npm scripts and Turbo tasks.

| Command         | Implementation                       | Purpose                               |
|-----------------|------------------------------------|-------------------------------------|
| `db:generate`   | `prisma generate`                   | Generate Prisma client typings      |
| `db:push`       | `prisma db push`                   | Push schema changes to DB directly  |
| `db:migrate`    | `prisma migrate dev`               | Apply migrations in dev environment |
| `db:migrate:deploy` | `prisma migrate deploy`          | Apply migrations in production      |
| `db:studio`     | `prisma studio`                    | Launch Prisma GUI                   |

The `db:push` and `db:migrate` commands are always wrapped in `dotenv -e .env` to load secrets and connection strings.

**Sources:** [package.json:21-24](), [packages/db/package.json:10-18](), [packages/db/prisma/schema.prisma:5-130]()

---

# Summary Table of Common Build Commands

| Command              | Description                                | Invokes                          |
|----------------------|--------------------------------------------|---------------------------------|
| `pnpm build`         | Production build of entire repo            | Turbo `build` task              |
| `pnpm dev`           | Start all services in development mode     | Runs `scripts/dev.mjs`          |
| `pnpm lint`          | Run linters on all packages                 | Turbo `lint` task               |
| `pnpm check-types`   | TypeScript and Rust type checks             | Turbo `check-types` task        |
| `pnpm test`          | Run all tests                               | Turbo `test` task               |
| `pnpm setup`         | Setup local environment; generate secrets   | Runs `scripts/setup/index.mjs`  |
| `pnpm db:generate`   | Generate Prisma client                      | Prisma CLI                     |
| `pnpm db:push`       | Push schema changes without migrations      | Prisma CLI                     |
| `pnpm db:migrate`    | Run database migrations                      | Prisma CLI                     |
| `pnpm db:studio`     | Launch Prisma Studio                        | Prisma CLI                     |

These commands form the foundation of developer interaction with the OneCLI monorepo’s build and development system.

---

# Diagram: Build Command Flow to Code Entities

```mermaid
graph TD
  Pnpm["pnpm cli"]
  Turbo["Turbo Task Runner"]
  Scripts["scripts/dev.mjs"]
  Setup["scripts/setup/index.mjs"]
  RustGateway["apps/gateway (Rust build)"]
  TSWorkspace["pnpm workspace (TS build, lint, test)"]
  Prisma["@onecli/db prisma commands"]
  Env[".env environment variables"]

  Pnpm -- triggers --> Turbo
  Turbo -- runs build/dev/lint/test --> RustGateway
  Turbo -- runs build/lint/test/check-types --> TSWorkspace
  Pnpm -- runs --> Scripts
  Pnpm -- runs --> Setup
  Pnpm -- runs --> Prisma
  RustGateway -- defined in --> "apps/gateway/Cargo.toml"
  TSWorkspace -- includes --> "packages/api", "apps/web", etc.
  Prisma -- reads --> "packages/db/prisma/schema.prisma"
  Env -- read by all --> Turbo
```

This diagram maps how high-level commands flow down into the monorepo’s build steps and code locations, showing the interplay between orchestrators, scripts, and language-specific builds.

**Sources:** [package.json:4-27](), [turbo.json:1-193](), [apps/gateway/Cargo.toml:1-104](), [packages/db/prisma/schema.prisma:1-130]()

---

# Notes on Environment Variable Handling

The build system depends heavily on environment variables for configuration and caching validity:

- `turbo.json` designates many env vars as globally passed through, such as `DATABASE_URL`, `SECRET_ENCRYPTION_KEY`, feature flags, API URLs, and cloud provider credentials.
- This controlled environment dissemination ensures that cache keys include relevant config but don’t become invalidated by unrelated env changes.
- Commonly needed secrets for development are generated and managed by `scripts/setup`.
- Helper modules like `api/src/lib/env.ts` provide centralized typed access to env vars with fallbacks to support both server and browser builds.

---

# References

- **Root package.json:** declares commonly used scripts for build orchestration and format checking [package.json:1-54]()
- **Turbo Configuration (turbo.json):** defines the task graph, caching, persistent dev tasks, and environment variables [turbo.json:1-183]()
- **Rust Gateway Workspace (Cargo.toml):** explicit crate members, license boundaries, and release build profiles [apps/gateway/Cargo.toml:1-104]()
- **Database Package Schema and Scripts:** Prisma schema and migration commands [packages/db/prisma/schema.prisma:1-130](), [packages/db/package.json:1-28]()

---

**End of Build System documentation.**

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-node/action.yml](.github/actions/setup-node/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.husky/pre-push](.husky/pre-push)
- [apps/web/public/icons/google-calendar.svg](apps/web/public/icons/google-calendar.svg)
- [packages/db/prisma/migrations/20260331091843_rename_google_to_gmail/migration.sql](packages/db/prisma/migrations/20260331091843_rename_google_to_gmail/migration.sql)

</details>



This document details the OneCLI continuous integration and continuous deployment workflows implemented using GitHub Actions. These workflows orchestrate code quality validation, cross-language contract testing, migration drift checks, release versioning, multi-architecture Docker image publishing, and pre-push code checks to ensure the robustness of the OneCLI platform.

The CI/CD pipeline consists primarily of three GitHub workflows:

- **CI** — performs linting, building, testing across TypeScript and Rust, migration drift checks, and client bundle verification.
- **Release** — automates release version bumping using `release-please` on merges to the `main` branch.
- **Publish** — builds and pushes multi-architecture Docker images for all main OneCLI services to GitHub Container Registry (GHCR).

Additionally, the repository uses a Husky pre-push hook to enforce local checks before code is pushed remotely.

For broader context about the monorepo and build system that underpin these workflows, refer to the [Monorepo Structure]() and [Build System]() pages. For details on deployment, see [Docker Deployment]().

---

## Workflow Overview

| Workflow       | GitHub File                | Trigger               | Responsibility                                                                              |
|----------------|----------------------------|-----------------------|---------------------------------------------------------------------------------------------|
| **CI**         | `.github/workflows/ci.yml` | Pull request to `main`| Linting, building, unit tests (TypeScript and Rust), migration drift checks, E2E testing. Client bundle guard ensuring server-only import correctness. |
| **Release**    | `.github/workflows/release.yml` | Push to `main`      | Runs `release-please` to update release PR version bumps and changelogs.                    |
| **Publish**    | `.github/workflows/publish.yml` | Tag push on `v*` tags| Multi-architecture Docker image builds and publishing to GHCR for all OneCLI services.      |

The Husky pre-push hook performs a local check via the command `pnpm run check` with `TURBO_UI=false`, ensuring code correctness locally before pushing.

**Sources:**  
[.github/workflows/ci.yml:1-164](),  
[.github/workflows/release.yml:1-27](),  
[.github/workflows/publish.yml:1-153](),  
.husky/pre-push:1-2(),  
.github/actions/setup-node/action.yml:1-23()

---

## Pipeline Architecture

The pipeline comprises three interconnected workflows acting sequentially through the development and release lifecycle:

```mermaid
flowchart TD
    Dev["Developer commits to PR branch"]
    PR["Pull Request created/updated"]
    CI["CI Workflow<br/>.github/workflows/ci.yml"]
    Merge["Merge to main"]
    Release["Release Workflow<br/>.github/workflows/release.yml"]
    ReleasePR["Release Please PR created"]
    MergeRelease["Merge Release PR"]
    Tag["Git tag created (v*)"]
    Publish["Publish Workflow<br/>.github/workflows/publish.yml"]
    GHCR["GitHub Container Registry<br/>ghcr.io/onecli/onecli-*"]
    GHRelease["GitHub Release created"]
    
    Dev --> PR
    PR --> CI
    CI -->|"All checks pass"| Merge
    Merge --> Release
    Release --> ReleasePR
    ReleasePR -->|"Manual merge"| MergeRelease
    MergeRelease --> Tag
    MergeRelease --> GHRelease
    Tag --> Publish
    Publish --> GHCR
```

The CI workflow validates code quality on pull requests before merge. Upon merging to `main`, the release workflow runs `release-please` to prepare version bumps and generate a release PR. Merging the release PR creates a git tag that triggers the publish workflow to build and push multi-architecture Docker images.

**Sources:** [.github/workflows/ci.yml:3-16](), [.github/workflows/release.yml:1-27](), [.github/workflows/publish.yml:1-17]()

---

## CI Workflow: Validation and Contract Testing

The core CI workflow file `.github/workflows/ci.yml` performs extensive validation tasks on every pull request targeting `main`.

### Jobs Breakdown

| Job Name  | Purpose                                               | Key Steps                                                       |
|-----------|-------------------------------------------------------|----------------------------------------------------------------|
| `lint`    | Run eslint and format validations                      | `pnpm lint` and `pnpm run format:check`                        |
| `build`   | Build and type-check excluding the Rust gateway       | `pnpm check-types` and `pnpm build`                            |
| `unit-ts` | TypeScript unit and integration tests (with Postgres) | Runs Prisma migrations on a Postgres container, then `pnpm test`, including integration `.pg.test.ts` |
| `unit-rust` | Rust tests for the gateway and contract enforcement | Runs Rust cargo tests in the `apps/gateway` workspace          |
| `e2e`     | End-to-end tests on the licensed enterprise edition   | Runs E2E tests using a full production-like environment        |

### Key Features

- **Client Bundle Guard**  
  After the build step, the workflow runs a grep search over client bundles in `apps/web/.next/static/chunks` to detect forbidden imports of the `app-permissions` package, which should remain server-only. This prevents leaking permission mapping to client bundles.

- **Migration Drift Check**  
  If any Prisma schema or migration files change, a shadow database is spun up using Postgres docker container. The workflow runs `prisma migrate diff` between the current migrations and the Prisma schema to detect drift, failing CI if inconsistencies are found.

- **Cross-Language Contract Tests**  
  The Rust gateway and TypeScript API share cryptographic and serialization contracts for payload encryption (KMS envelope), session cookie parsing, and policy translation. If contract files change, the Rust test suite and E2E suites are triggered for validation.

- **Integrated Database Environment**  
  Postgres and Redis containers are launched to provide real backend components for running integration-grade tests. Prisma migrations are deployed as part of the setup.

### Job Data Flow and Dependency

```mermaid
flowchart TD
    PR["Pull Request"]
    LintBuild["lint + build jobs\n(pnpm lint/build)"]
    MigrationCheck["Migration Drift Check\n(prisma migrate diff)"]
    UnitTS["Unit Test (TS)\nPostgres Docker + prisma migrate deploy + pnpm test"]
    UnitRust["Unit Test (Rust)\ncargo test & contract validation"]
    E2E["End-to-End Test (Enterprise)\nFull stack with Redis & KMS"]
    ClientBundleGuard["Client Bundle Guard\ngrep in .next chunks"]

    PR --> LintBuild
    LintBuild --> MigrationCheck
    MigrationCheck --> UnitTS
    MigrationCheck --> UnitRust
    UnitTS --> ClientBundleGuard
    UnitRust --> E2E
```

This sequence ensures lint/build jobs finish first, then migration check runs if migrations changed, followed by the unit tests in TypeScript and Rust. The E2E tests run last, dependent on the correctness of contracts and integration.

**Sources:**  
[.github/workflows/ci.yml:40-164]()  

---

## Release Workflow: Versioning with release-please

The release workflow file `.github/workflows/release.yml` runs on pushes to the `main` branch.

### Purpose

It uses the `release-please` GitHub Action to:

- Analyze commit history and determine the next semantic version bump.
- Create or update a release pull request with updated changelogs and version bumps.
- This PR is manually merged by maintainers, creating the `vX.Y.Z` git tag.

This process automates release management, ensuring consistent, incremental releases.

**Sources:**  
[.github/workflows/release.yml:1-27]()  

---

## Publish Workflow: Multi-Architecture Docker Builds

The publish workflow in `.github/workflows/publish.yml` builds and pushes OneCLI service images with multi-architecture manifests targeting Linux `amd64` and `arm64`.

### Services Covered

- `web` (Next.js dashboard & API)
- `gateway` (Rust HTTP proxy)
- `api` (Hono control plane)
- `migrations` (one-shot Prisma migrations runner)
- `runner` (hosted agent process daemon)
- `agent` (sandbox base image)
- `channel-adapter` (Slack integration daemon)
- `ssh-terminator` (SSH front door gateway)

### Workflow Structure

**Build Job**

A matrix strategy runs builds for every service on both `amd64` and `arm64`:

- Each job checks out code, logs in to GitHub Container Registry using the `GITHUB_TOKEN`, sets up Docker Buildx, extracts metadata, and builds the Docker image using the corresponding Dockerfile in `docker/<service>.Dockerfile`.
- Caches builds scoped by service and architecture for efficiency.
- Pushes image digests which are stored as artifacts for manifest creation.

**Merge Job**

- Downloads the image digests from the build jobs.
- Logs into GHCR again.
- Uses `docker buildx imagetools create` to create multi-arch manifests combining the amd64 and arm64 images.
- Tags images with:
  - Full semantic version (from `package.json`).
  - Major.minor version.
  - `latest` tag for stable releases (non-prerelease).

This ensures that pulling `latest` or specific version tags works transparently on both architectures.

### Version Injection

The `APP_VERSION` build argument is set during image build by extracting the version from `package.json`:

```yaml
build-args: |
  APP_VERSION=${{ steps.appversion.outputs.value }}
```

This version constant is consumed by both the Rust gateway and web dashboard at runtime.

**Sources:**  
[.github/workflows/publish.yml:12-153]()  

---

## Versioning in Runtime Components

To maintain version consistency across the entire platform, OneCLI synchronizes version information from the `package.json` file injected into both Rust and TypeScript environments during build:

| Component          | Version Source                           | Code Reference                         |
|--------------------|----------------------------------------|--------------------------------------|
| Docker images      | `APP_VERSION` build arg                 | [.github/workflows/publish.yml:81-82]()          |
| Rust Gateway       | `app_version()` reading `APP_VERSION` env var with fallback to Cargo | [apps/gateway/src/version.rs:8-13]()              |
| Web Dashboard      | `APP_VERSION` constant in environment  | [apps/web/src/lib/env.ts:34]()                      |

This approach guarantees that version strings in logs or UIs match the deployed binaries and images for precise diagnostics and support.

**Sources:**  
[.github/workflows/publish.yml:81-82](),  
apps/gateway/src/version.rs:8-13(),  
apps/web/src/lib/env.ts:34()

---

## Husky Pre-Push Hook

The repository uses a simple Husky `pre-push` hook to ensure local code correctness before pushing upstream.

- The hook runs the command:

```bash
TURBO_UI=false pnpm run check
```

- This disables UI build artifacts in the check and runs the suite of pre-push validations defined in package scripts.

This mitigates accidental pushes of code that would fail later CI stages.

**Sources:**  
.husky/pre-push:1-2()  

---

## Summary Mermaid Diagram

Below is a natural language to code-entity mapping diagram for core workflow components bridging intent to implementation:

```mermaid
flowchart TD
    PR["Pull Request"]
    CI["CI Workflow:\n.github/workflows/ci.yml"]
    LINT["Lint & Format\n(pnpm lint)"]
    BUILD["Build & Type Check\n(pnpm build/check-types)"]
    UNIT_TS["Unit Tests TS\n(pnpm test)"]
    UNIT_RUST["Unit Tests Rust\n(cargo test)"]
    E2E["E2E Tests\n(pnpm test @onecli/gateway-e2e)"]
    MIGRATION_CHECK["Migration Drift Check\n(prisma migrate diff)"]
    CLIENT_BUNDLE_GUARD["Client Bundle Guard\n(grep 'dashboards_list')"]

    PR --> CI
    CI --> LINT
    CI --> BUILD
    BUILD --> CLIENT_BUNDLE_GUARD
    BUILD --> MIGRATION_CHECK
    MIGRATION_CHECK --> UNIT_TS
    MIGRATION_CHECK --> UNIT_RUST
    UNIT_RUST --> E2E
```

This diagram clarifies how individual steps within the CI work together to validate incremental code changes, migrations, cross-language contracts, and integration scenarios.

---

## References

| Filename                                      | Description                                                |
|-----------------------------------------------|------------------------------------------------------------|
| `.github/workflows/ci.yml`                     | Primary CI pipeline definition with lint/build/test jobs.  |
| `.github/workflows/publish.yml`                | Multi-arch Docker build and publish pipeline.               |
| `.github/workflows/release.yml`                | Automated version bump and release PR management.           |
| `.husky/pre-push`                              | Local pre-push verification hook.                           |
| `.github/actions/setup-node/action.yml`        | GitHub Action composite to install node and dependencies.  |
| `apps/gateway/src/version.rs`                   | Rust runtime version extraction helper function.            |
| `apps/web/src/lib/env.ts`                        | Web app environment version constant.                        |

---

**Sources:**  
[.github/workflows/ci.yml:1-164](),  
[.github/workflows/publish.yml:1-153](),  
[.github/workflows/release.yml:1-27](),  
.husky/pre-push:1-2(),  
.github/actions/setup-node/action.yml:1-23(),  
apps/gateway/src/version.rs:8-13(),  
apps/web/src/lib/env.ts:34()

---

# Page: Database Migrations

# Database Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/prisma/migrations/20260322124629_snake_case_constraints/migration.sql](packages/db/prisma/migrations/20260322124629_snake_case_constraints/migration.sql)
- [packages/db/prisma/migrations/20260322210001_pluralize_constraints/migration.sql](packages/db/prisma/migrations/20260322210001_pluralize_constraints/migration.sql)
- [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql](packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql)
- [packages/db/src/index.ts](packages/db/src/index.ts)

</details>



This page details the management of database schema changes in OneCLI using the Prisma migration system. It explains how migrations are generated, applied, and structured, delves into conventions used in migration history, and covers drift checks that ensure schema consistency.

---

## Purpose and Scope

OneCLI uses Prisma as its ORM and schema migration tool for PostgreSQL (production) and PGlite (development embedded). Reliable migration handling is essential to evolve the database schema safely in both development and production environments. This page covers:

- The Prisma migration workflow and key CLI commands (`generate`, `push`, `migrate`).
- Naming and schema design conventions in migrations, including pluralization of constraints, snake_case enforcement, and UUID denormalization.
- Common migration patterns like denormalization backfilling and foreign key addition in multiple phases.
- Migration drift detection measures.

---

## Prisma Migration Workflow in OneCLI

### Available Commands

OneCLI defines npm scripts under `package.json` for Prisma database management related to migrations:

- `pnpm db:generate`: Runs `prisma generate` to update Prisma Client TypeScript types after schema changes.
- `pnpm db:push`: Runs `prisma db push` to synchronize the database schema directly with the Prisma declarative schema, without generating migrations. Useful for fast prototyping or local dev.
- `pnpm db:migrate`: Runs `prisma migrate dev` to generate timestamped migration directories, apply changes to the dev database, and generate Prisma Client.
- `pnpm db:migrate:deploy`: Runs `prisma migrate deploy` for non-interactive, production deployment of already generated migrations.

These scripts serve different roles: `db:push` for schema sync without history, `db:migrate` for iterative development with migration files, and `db:migrate:deploy` for production migration application [package.json:21-23]().

### Migration File Structure and Location

Migrations are stored as timestamp-prefixed folders in the folder `packages/db/prisma/migrations/`. Each migration folder contains one or more `.sql` files that describe the incremental schema change in raw SQL executed against PostgreSQL.

---

## Conventions and Best Practices in Migration History

### 1. Pluralization of Constraints & Identifiers

Initially, many tables had singular names and associated constraint/index names reflected this. A migration was introduced to pluralize table names (e.g., from `agent` to `agents`) and rename related primary keys, foreign keys, and indexes accordingly to keep names consistent:

- Primary Keys renamed from e.g. `agent_pkey` to `agents_pkey`.
- Foreign Keys renamed from e.g. `agent_userId_fkey` to `agent_user_id_fkey`.
- Indexes renamed similarly for naming consistency.

This reflects a convention in OneCLI schema design to use plural table names and snake_case for constraints to align with Postgres best practices and to improve clarity [packages/db/prisma/migrations/20260322210001_pluralize_constraints/migration.sql:1-37]().

### 2. Enforcing snake_case for Constraints and Columns

Another foundational migration addresses capitalization and naming style of constraints:

- CamelCase PostgreSQL constraints like `"AgentSecret_pkey"` were renamed to `"agent_secret_pkey"`.
- Foreign keys and indexes were also renamed into snake_case (e.g. `"AgentSecret_agentId_fkey"` to `"agent_secret_agent_id_fkey"`).

This uniform snake_case style applies across tables, columns, indexes, and constraints. It is important for maintainability, tooling compatibility, and convention consistency [packages/db/prisma/migrations/20260322124629_snake_case_constraints/migration.sql:1-86]().

### 3. UUID Denormalization with Multi-Phase Backfill

Denormalization and audit tracking are introduced in a complex migration that:

- Adds nullable columns to existing tables (`user_email`, `created_by_user_id`, `updated_at`).
- Backfills these columns from joins on users or related entities.
- Sets `NOT NULL` constraints safely after backfill.
- Adds foreign keys referencing the user entity to enforce integrity.

This approach avoids downtime by migrating data step-wise. For example, the `account_members.user_email` field is added nullable, backfilled from the `users` table, then marked non-nullable.

Such phased migrations are the recommended way to evolve existing large tables with minimal service disruption [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql:1-91]().

---

## Migration History Example

A recent exemplar migration named `20260325115851_uuid_and_denormalize` applies four phases:

1. **Add nullable columns for email, timestamps, and foreign keys.**  
2. **Backfill these columns via UPDATE queries joining with `users` or other reference tables.**  
3. **Set NOT NULL constraints to enforce presence after backfill.**  
4. **Add foreign key constraints to ensure referential integrity of denormalized fields.**

This migration handles audit columns on tables like `agent_secrets`, `account_members`, `onboarding_surveys`, and introduces foreign keys on the users table [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql:1-91]().

---

## Drift Checking and CI Integration

Migration drift occurs if the database schema does not align with Prisma's expected schema defined in migration history or `schema.prisma`. OneCLI incorporates CI checks (see `10.3 CI/CD Pipeline`) that run `prisma migrate deploy` and similar commands non-interactively to detect drift early before production deployment.

This ensures consistency between expected schema state and actual database state, preventing runtime errors.

---

## Data Flow Diagram: Migration Workflow and Prisma Client Initialization

```mermaid
flowchart TD
    subgraph DevWorkflow["Development Workflow"]
        A["Edit schema.prisma"]
        B["Run `pnpm db:migrate` (generate + apply migration)"]
        C["Migration folder with timestamped SQL files"]
        D["Database schema updated (Postgres)"]
        E["Run `pnpm db:generate` (generate Prisma Client)"]
        F["Type-safe PrismaClient.ts generated"]
    end

    subgraph ProdWorkflow["Production Workflow"]
        X["Existing migration SQL files"]
        Y["Run `pnpm db:migrate:deploy` (no generation)"]
        Z["Apply all pending migrations to Postgres"]
    end

    A --> B --> C --> D
    C --> E --> F
    X --> Y --> Z
```

Sources: [package.json:21-23](), [packages/db/src/index.ts:4-30](), [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql:1-91]()

---

## Data Flow Diagram: Prisma Client Initialization in @onecli/db

```mermaid
flowchart TD
    Start["Call initDb()"]
    CheckEnv{"process.env.DATABASE_URL set?"}
    BuildURL["Construct DATABASE_URL from DB_HOST, DB_PORT, DB_USERNAME, DB_PASSWORD"]
    CheckCache{"globalForPrisma.prisma already set?"}
    NewClient["Create new PrismaClient() instance"]
    CacheClient["If development, assign to globalForPrisma.prisma"]
    ReturnClient["Return PrismaClient instance"]

    Start --> CheckEnv
    CheckEnv -- No --> BuildURL
    BuildURL --> CheckCache
    CheckEnv -- Yes --> CheckCache
    CheckCache -- Yes --> ReturnClient
    CheckCache -- No --> NewClient
    NewClient --> CacheClient
    CacheClient --> ReturnClient
```

This singleton pattern avoids connection exhaustion due to hot reloads in development by caching the Prisma client; in production, a fresh client is always created. Environment variables for the connection URL are built dynamically when running in containerized or secrets-managed environments [packages/db/src/index.ts:4-30]().

---

## Summary

- OneCLI uses Prisma to manage database migrations for PostgreSQL.
- Migration scripts live in `packages/db/prisma/migrations/` as timestamped directories containing SQL.
- CLI commands `db:migrate`, `db:migrate:deploy`, and `db:push` serve different use-cases from development to production.
- Naming conventions strictly enforce pluralized table names and snake_case for constraints, indexes, and columns.
- Complex migrations use multi-phase data backfills followed by adding constraints.
- Prisma Client initialization is encapsulated with an environment-aware singleton pattern in `@onecli/db`.
- Drift checks in CI ensure migration state consistency before production deploys.

---

**Sources:**

- [package.json:21-23]()
- [packages/db/src/index.ts:4-30]()
- [packages/db/prisma/migrations/20260325115851_uuid_and_denormalize/migration.sql:1-91]()
- [packages/db/prisma/migrations/20260322210001_pluralize_constraints/migration.sql:1-37]()
- [packages/db/prisma/migrations/20260322124629_snake_case_constraints/migration.sql:1-86]()
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql:1-42]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/actions/setup-node/action.yml](.github/actions/setup-node/action.yml)
- [.github/workflows/ci-cache-seed.yml](.github/workflows/ci-cache-seed.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [apps/gateway-e2e/README.md](apps/gateway-e2e/README.md)
- [apps/gateway-e2e/src/binary.ts](apps/gateway-e2e/src/binary.ts)
- [apps/gateway-e2e/src/env.ts](apps/gateway-e2e/src/env.ts)
- [apps/gateway-e2e/src/fixtures.ts](apps/gateway-e2e/src/fixtures.ts)
- [apps/gateway-e2e/src/gateway.ts](apps/gateway-e2e/src/gateway.ts)
- [apps/gateway-e2e/tests/inject.test.ts](apps/gateway-e2e/tests/inject.test.ts)
- [apps/gateway-e2e/tests/platform-llm.test.ts](apps/gateway-e2e/tests/platform-llm.test.ts)
- [apps/hosted-e2e/src/v1.ts](apps/hosted-e2e/src/v1.ts)
- [apps/hosted-e2e/tests/cron.test.ts](apps/hosted-e2e/tests/cron.test.ts)
- [apps/hosted-e2e/tests/live-swarm-wake.test.ts](apps/hosted-e2e/tests/live-swarm-wake.test.ts)
- [apps/hosted-e2e/tests/wake-delivery.test.ts](apps/hosted-e2e/tests/wake-delivery.test.ts)
- [apps/sandbox-supervisor/src/capabilities/crons.test.ts](apps/sandbox-supervisor/src/capabilities/crons.test.ts)
- [apps/sandbox-supervisor/src/capabilities/crons.ts](apps/sandbox-supervisor/src/capabilities/crons.ts)
- [apps/sandbox-supervisor/src/harness/background-merge.test.ts](apps/sandbox-supervisor/src/harness/background-merge.test.ts)
- [apps/sandbox-supervisor/src/harness/background-merge.ts](apps/sandbox-supervisor/src/harness/background-merge.ts)
- [apps/sandbox-supervisor/src/harness/jcode-background.ts](apps/sandbox-supervisor/src/harness/jcode-background.ts)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [turbo.json](turbo.json)

</details>



This page describes the testing strategy used in the OneCLI codebase, focusing on the various test tiers and harnesses that ensure code correctness, integration fidelity, environment isolation, and end-to-end system validation. It covers unit tests with Vitest, integration-level Postgres proof suites, environment hermeticity in tests, Rust cargo tests, and high-level end-to-end tests conducted via the gateway-e2e and hosted-e2e suites.

---

## Purpose and Scope

Testing in OneCLI is arranged into multiple layers designed to provide increasing confidence as code moves from isolated logic to full-system runtime behavior:

- **Unit Tests (Vitest):** Fast execution, isolated logic with mocks, testing pure functions and modules.
- **Postgres Proof Suites (`.pg.test.ts`):** Integration-style tests targeting the database layer with real writes and reads, simulating gateway or API interactions with a real throwaway Postgres instance.
- **Hermetic Environment Isolation:** Strict normalization of environment variables to prevent dev or CI environment pollution causing non-deterministic results.
- **Rust Cargo Tests:** Native Rust tests centering on the gateway and other Rust crates, ensuring correctness for lower-level components like credential injection and TLS proxying.
- **Gateway-E2E and Hosted-E2E Suites:** Broad end-to-end black-box system tests launching real gateway and hosted agent services, testing all layers including the runtime interaction of distributed components in scenarios simulating real-world usage.

This multi-tier approach balances speed and coverage: unit tests provide fast feedback on small code units, Postgres proof suites validate critical database interactions, and e2e suites verify whole-system correctness and real-world scenarios.

---

## 1. Vitest Unit Tests

Vitest is the primary test runner used for Node.js and TypeScript code in OneCLI, especially in packages such as `@onecli/api`, `@onecli/db`, and frontend components. It supports test isolation, advanced features like `vi.hoisted` mocks, and concurrency. Unit tests typically focus on small modules with mocked dependencies to achieve fast execution.

The CI (`.github/workflows/ci.yml`) runs Vitest in multiple jobs, filtering out the Rust gateway which uses cargo tests. It runs all suites except the gateway in a recursive PNPM workspace invocation with concurrency, targeting a stable ambient environment to avoid test flakiness [`.github/workflows/ci.yml:111-154`]().

---

## 2. Postgres Proof Suites (`.pg.test.ts`)

The `.pg.test.ts` tests form an integration tier that runs against a real Postgres instance started (usually via Docker) in CI or dev environments. These tests create throwaway databases, run Prisma migrations, and exercise database read/writes under real conditions. They verify boundary contracts such as policy rule generation, data consistency, and concurrency safety.

The CI spins up a dedicated Postgres container on port 5440 for these tests, runs migrations, and sets the `POLICY_PROOF_DATABASE_URL` environment variable for test isolation [`.github/workflows/ci.yml:127-138`]().

The Postgres-based tests are critical because they exercise the live schema and ORM logic as used by the gateway and API, revealing subtle bugs that pure unit tests cannot catch. They run primarily in the API and DB package test suites.

---

## 3. Hermetic Environment Isolation

One key challenge in complex multi-package projects like OneCLI is ensuring tests run reproducibly regardless of developer or CI environment. Environment variables such as `EDITION`, `DATABASE_URL`, or service credentials can leak information or change test logic subtly.

To combat this, the project employs a **Hermetic Test Environment** mechanism that normalizes the Node.js process environment before any test modules load. This removes or resets environment variables considered hazardous (`AMBIENT_HAZARD_VARS`) such as all real secrets, deployment URLs, cloud-enabled flags, and infrastructure endpoints [packages/api/src/testing/hermetic-env.ts](). The approach folds `EDITION` into `NEXT_PUBLIC_EDITION` and removes the original `EDITION` to restore test-time edition pinning per file.

This pre-test cleanup is wired into the Vitest configuration via `hermetic-env.setup.ts` to run before each test file module graph evaluates. It ensures tests start with a clean, known baseline environment to prevent implicit dependencies on any local developer machines or CI runners.

Hermetic isolation allows test suites to pin an edition explicitly per file (`cloud` or `onprem`) without interference, and underpins reliable CI gating.

---

## 4. Rust Cargo Tests

The gateway, implemented primarily in Rust under `apps/gateway`, uses native Rust cargo tests to verify its internal logic. These tests cover core capabilities such as credential injection, MITM TLS proxying, CA management, and runtime behaviors that cannot be easily tested via JS.

Rust tests are executed separately from Node-based tests and are built/asserted in the CI and local dev workflows. They provide thorough type-safe coverage at the systems programming level.

Additionally, some cross-language contract tests such as the KMS envelope encryption contracts have counterparts both in Rust and TypeScript to ensure consistent implementation [referenced in `.github/workflows/ci.yml` notes about kms-crypto.contract.test.ts and kms_crypto.rs]().

---

## 5. Gateway-E2E / Hosted-E2E Suites

### Overview

The `gateway-e2e` and `hosted-e2e` applications provide high-level black-box end-to-end test suites that spawn real OneCLI runtime components and simulate integrated workflows. Their key features include:

- Spawning a real `gateway` binary process configured with test env.
- Starting test upstream HTTP servers to intercept and observe gateway requests.
- Controlling environment variables to pin editions and configuration.
- Running real data seeding and interaction with the API-backed database.
- Testing enterprise edition behavior and licensing gates.
- Harnessing the full runtime stack including the hosted agent infrastructure in some hosted-e2e tests.

---

### Code Entity Overview for Gateway-E2E

Below is a diagram illustrating key code entities and flow in the gateway-e2e suites:

```mermaid
flowchart TD
  NL["Natural Language Space: 'End-to-End Tests' Scenario"]
  GW["Code Entity: apps/gateway-e2e/src/gateway.ts"]
  SCN["Code Entity: apps/gateway-e2e/src/scenario.js"]
  PROXY["Code Entity: apps/gateway-e2e/src/proxy.js"]
  TESTS["Code Entity: apps/gateway-e2e/tests/*.test.ts"]

  NL --> SCN
  NL --> TESTS
  SCN --> GW
  SCN --> PROXY
  PROXY --> GW
  TESTS --> SCN
  TESTS --> PROXY
```

In this layering:

- `gateway.ts` manages spawning and controlling the gateway process, handling logs, waiting for readiness, and graceful termination.
- The `scenario.js` module provides scenario-driven abstractions that seed test state, configure environments, and wrap gateway usage into repeatable test flows.
- The `proxy.js` module operates HTTP client proxy helpers that route requests through the gateway to upstream mock servers and record intercepted data.
- The test files compose scenarios using these utilities to validate specific behaviors such as key injection, trial credit enforcement, etc.

Sources: `apps/gateway-e2e/src/gateway.ts:1-193`  
Sources: `apps/gateway-e2e/tests/platform-llm.test.ts:1-176`  

---

### Gateway-E2E Data Flow Example

The following diagram shows a typical test request flow through the gateway-e2e harness:

```mermaid
sequenceDiagram
  participant Test as Test Suite (Vitest)
  participant Proxy as apps/gateway-e2e/src/proxy.js
  participant Gateway as Gateway Binary Process
  participant Upstream as Upstream Mock Server

  Test->>Proxy: Initiate proxied HTTP request (to Upstream)
  Proxy->>Gateway: Forward request through gateway listening port
  Gateway->>Upstream: Forward proxied request (with injections etc.)
  Upstream-->>Gateway: Response to proxied request
  Gateway-->>Proxy: Forward response to proxy client
  Proxy-->>Test: Deliver response for assertions
```

This flow validates that the gateway injects credentials or enforces policy correctly before the request reaches upstream, and that the full stack handles the request end-to-end properly.

Sources: `apps/gateway-e2e/src/proxy.js` (implied)  
Sources: `apps/gateway-e2e/src/gateway.ts`  

---

### Hosted-E2E Suites

The hosted-e2e suites extend beyond the gateway to include hosted agent management infrastructure (`runner`, `sandbox-supervisor`, `channel-adapter`, `ssh-terminator`). They test:

- Running agents across the hosted plane.
- Sandbox lifecycle operations.
- Cron job and background task execution.
- Permission, credential injection, and approval flows with external channels like Slack.

This leverages similar spawn-and-control harnesses but with more components coordinated concurrently, reflecting realistic hosted cloud deployments.

---

## 6. CI Workflow and Environment

The GitHub CI pipeline stitches together the entire test stratification:

- Starts ephemeral Postgres containers for DB-integrated tests.
- Runs unit tests filtered by package and type.
- Runs Rust tests separately (not shown but implied).
- Runs a single comprehensive end-to-end test job with enterprise edition environment variables set.
- Enforces type checking, linting, and migration drift checking pre-test to maintain code health.

Careful environment variable management ensures deterministic test results: the `hermetic-env` setup removes ambient test hazards, and token/secrets injection is managed on a per-test and per-scenario basis, avoiding leakage or cross-test contamination.

This pipeline ensures each push to `main` branch is gated by a full test pass across layers.

---

## Summary Table: Testing Layers & Characteristics

| Test Layer                 | Purpose                               | Tooling/Type              | Environment             | Typical Location                  |
|----------------------------|-------------------------------------|---------------------------|-------------------------|---------------------------------|
| Unit Tests                 | Fast isolated module logic           | Vitest (Node.js)           | Hermetic                 | packages/api, packages/db, etc.  |
| Postgres Proof Suites      | DB schema & ORM integration          | Vitest + Postgres          | Dockerized throwaway DB  | `.pg.test.ts` files in packages  |
| Hermetic Env Isolation     | Normalize env vars in tests          | Custom setup (`hermetic-env.ts`) | Reset all hazardous vars | Applied per test file automatically |
| Rust Cargo Tests           | Native Rust component tests          | Cargo                     | Hermetic/Isolated        | `apps/gateway` Rust crates       |
| Gateway-E2E / Hosted-E2E   | Black-box system end-to-end tests    | Node spawn & HTTP proxies  | Configured fixtures      | `apps/gateway-e2e`, `apps/hosted-e2e` |

---

## References and Further Reading

- See package-specific README files under `apps/gateway-e2e/README.md` and `apps/hosted-e2e/README.md` for test suite details and usage.
- Review environment variable handling in `packages/api/src/testing/hermetic-env.ts` and `packages/api/src/lib/env.ts` for hermetic test environment logic.
- The primary CI workflow is defined in `.github/workflows/ci.yml`, illustrating orchestration of DB startup, tests, and build steps.
- The gateway process spawn and management utilities are in `apps/gateway-e2e/src/gateway.ts`.

---

This layered testing system guarantees robust verification of OneCLI's multi-language, multi-service platform, safeguarding business logic correctness, integration fidelity, and overall system runtime behavior.

---

Sources:  
- `packages/api/src/testing/hermetic-env.ts:1-45`  
- `.github/workflows/ci.yml:111-154`  
- `apps/gateway-e2e/src/gateway.ts:1-193`  
- `apps/gateway-e2e/tests/platform-llm.test.ts:1-176`  
- `packages/api/src/lib/env.ts:1-159`  
- `.github/workflows/ci.yml:127-138`  
- `apps/gateway-e2e/README.md`  
- `.github/workflows/ci.yml:40-164`

---

# Page: Hosted Agent Infrastructure

# Hosted Agent Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/routes/runner.ts](packages/api/src/routes/runner.ts)
- [packages/api/src/services/watch-fire-service.test.ts](packages/api/src/services/watch-fire-service.test.ts)
- [packages/api/src/services/watch-fire-service.ts](packages/api/src/services/watch-fire-service.ts)

</details>



The Hosted Agent Infrastructure forms the core execution plane in OneCLI, orchestrating the managed lifecycle, runtime supervision, secure access, and communication protocols for sandboxed AI agents. This infrastructure is designed for secure, isolated, and controlled execution of agents, with an emphasis on **outbound-only** connectivity from the runner side, allowing easy deployment behind NATs or restricted environments without inbound port exposure [README.md:81-81]().

This page provides a high-level overview of the hosted agent components and their interactions. Detailed design, implementation, and protocol specifics are covered in linked child pages.

---

## Architecture Overview

The agent execution plane encompasses multiple cooperating services and runtime components. These are logically grouped into:

- The **Runner Service**: outbound daemon managing sandbox lifecycle and control plane communication.
- The **Sandbox Supervisor**: in-container agent runtime supervisor handling turn execution and process management.
- The **SSH Terminator**: inbound SSH front door transforming connections into sandbox exec sessions.
- The **Channel Adapter**: messaging platform bridge (notably Slack) for agent interaction.
- The **Agent Protocol**: shared interface and wire format specification enabling coordination among these components.

### Hosted Agent Infrastructure Components

```mermaid
graph TD
  subgraph ControlPlane["API Server (Control Plane)"]
    API["apps/api-server"]
  end

  subgraph ExecutionPlane["Execution Plane"]
    Runner["apps/runner"]
    Terminator["apps/ssh-terminator"]
    ChannelAdapter["apps/channel-adapter"]
  end

  subgraph Sandbox["Agent Sandbox"]
    Supervisor["apps/sandbox-supervisor"]
    Harness["Agent Runtime (e.g., jcode)"]
  end

  %% Interactions
  Runner -->|Polls Due Work Queue| API
  Runner -->|Manages Sandboxes Lifecycle| Supervisor
  Terminator -->|SSH Exec Access| Supervisor
  Supervisor -->|Harness Interface| Harness
  ChannelAdapter -->|Handles Slack Events| API
```

**Brief mappings from natural language to code entities:**

- **Runner:** `apps/runner` — responsible for polling control plane, starting and managing sandboxes.
- **Sandbox Supervisor:** `apps/sandbox-supervisor` — runs inside sandboxes, provides harness interface for runtime.
- **SSH Terminator:** `apps/ssh-terminator` — manages SSH sessions, handles short-lived certificates.
- **Channel Adapter:** `apps/channel-adapter` — Slack daemon managing agent Slack apps.
- **API Server:** `apps/api-server` — control plane owning the database and work queue.

Sources: [README.md:91-97](), [apps/sandbox-supervisor/src/supervisor.ts:44-62](), [packages/api/src/routes/runner.ts:1-180](), [apps/ssh-terminator/src/backend/types.ts:1-119]()

---

## Core Components Overview

### Runner Service

The **Runner** is the outbound-only daemon that orchestrates the sandbox containers for agents. It polls the control plane API server for due work items via the work queue, activates agent sandboxes by starting, parking, or reaping containers, and manages installation fingerprints for efficient updates. The runner does not serve any inbound connections, making it suitable for secure environments with no exposed network ports [README.md:94-94](), [packages/api/src/routes/runner.ts:120-180]().

It authenticates using short-lived runner tokens (prefixed `rnr_`) and handles heartbeats, work claiming, and event reporting through the control plane’s runner routes. It never directly accesses the core database; its source of truth is the control plane API [packages/api/src/routes/runner.ts:130-154]().

For detailed behavior about polling, sandbox lifecycle management, and RBAC concepts, see [Runner Service](#11.1).

---

### Sandbox Supervisor

Each sandbox container runs a **Sandbox Supervisor**, which embodies a vendor-neutral harness interface that abstracts the runtime environment. The supervisor:

- Handles turn-based execution requests delivered by the runner.
- Maintains isolated conversation sessions to ensure context boundaries between parallel conversations [apps/sandbox-supervisor/src/supervisor.conversations.test.ts:21-24]().
- Manages process lifecycles such as long-running background tasks (`process_start`, `process_watch`), capabilities, and provider refusal logic [apps/sandbox-supervisor/src/processes/manager.ts:17-41]().

The supervisor communicates with the actual agent runtime harness (e.g., the `jcode` runtime adapter), forwarding execution commands and relaying events. It is the core component that interprets and executes agent turns within the isolated container environment [apps/sandbox-supervisor/src/supervisor.ts:44-62]().

For the full supervision logic including turn steering, memory & skill synchronization, see [Sandbox Supervisor](#11.2).

---

### SSH Terminator

The **SSH Terminator** provides a secure SSH access front door into agents’ sandboxes. It issues short-lived SSH certificates via the `@onecli/ssh-cert` package, authenticating and authorizing SSH sessions efficiently [README.md:96-96]().

This component bridges SSH connections into the sandbox environment using pluggable substrate backends:

- `docker exec` for Docker container sandboxes.
- Kubernetes API `pods/exec` for Kubernetes managed sandboxes.

The terminator routes shell stdin/stdout bidirectionally between the user and the supervisor inside the sandbox, running the agent’s runtime shell interactively.

```mermaid
sequenceDiagram
    participant User as "SSH Client"
    participant Terminator as "ssh-terminator"
    participant Backend as "Backend (docker exec / kube exec)"
    participant Supervisor as "Sandbox Supervisor"

    User->>Terminator: Connect (Cert + Grant)
    Terminator->>Terminator: Resolve session context (`Resolver.open()` [src/backend/types.ts:32])
    Terminator->>Backend: Start exec session (`buildKubeGuestCommand()` [src/backend/kube/exec-backend.ts:31])
    Backend->>Supervisor: Pipe stdin/stdout
    Supervisor->>User: Interactive Shell
```

For technical details on user identity dropping, short-lived cert management, exec backends, and session records, see [SSH Terminator](#11.3).

---

### Channel Adapter (Slack Integration)

The **Channel Adapter** is the dedicated daemon responsible for integrating platform-neutral messaging channels, initially implemented for Slack. It:

- Runs one adapter instance per agent to maintain a separate Slack app identity.
- Manages Slack Socket Mode events, mirrors messages into agent conversations, and handles approval cards for human-in-the-loop workflows.
- Communicates with the API server to synchronize state and deliveries [README.md:97-97]().

This daemon operates without a backing database (stateless) and focuses on real-time event handling and forwarding.

For the mirror system architecture, channel-specific logic, and approval cards, see [Channel Adapter Daemon](#12.2).

---

### Agent Protocol

The **Agent Protocol** is implemented in the `@onecli/agent-protocol` package and defines the unified interface, wire format, and type schemas shared by all hosted agent components:

- Harness interfaces connecting supervisor and runtimes.
- Runner wire protocol for polling, heartbeats, event delivery.
- Turn events and channel wire types.
- Failure codes and transport semantics [apps/sandbox-supervisor/src/supervisor.ts:1-15](), [packages/api/src/routes/runner.ts:1-180]().

It ensures consistent communication and semantic alignment across processes, enabling multi-service orchestration of agent workloads.

For a deep dive into protocol types, event handling, and transport mechanisms, see [Agent Protocol](#11.4).

---

## Summary of Relations and Dataflow

```mermaid
graph TD
  RunnerDaemon["Runner Service (`apps/runner`)"]
  API["API Server (Control Plane)"]
  Supervisor["Sandbox Supervisor (`apps/sandbox-supervisor`)"]
  RuntimeHarness["Agent Runtime Harness (e.g., `jcode`)"]
  SSHTerminator["SSH Terminator (`apps/ssh-terminator`)"]
  ChannelAdapter["Channel Adapter (`apps/channel-adapter`)"]

  RunnerDaemon-- "Polls /runner/work" --> API
  RunnerDaemon-- "Start/Park/Reap Sandboxes" --> Supervisor
  Supervisor-- "Communicate Harness Commands" --> RuntimeHarness
  SSHTerminator-- "Exec SSH Sessions" --> Supervisor
  ChannelAdapter-- "Slack Events & Approvals" --> API
```

This schema shows how the runner service acts as the work coordinator by polling the control plane, managing sandbox lifecycles and starting supervisors within sandboxes. Supervisors coordinate workloads with the underlying harness runtime. Users interact via SSH sessions managed by the ssh-terminator, while channel adapter daemons interface agents with Slack.

---

## Navigation to Child Pages

For detailed architecture, implementation, and APIs, see:

- [Runner Service](#11.1): Polling model, sandbox lifecycle, fingerprints, RBAC.
- [Sandbox Supervisor](#11.2): Harness interface, turn execution, process management.
- [SSH Terminator](#11.3): SSH certificates, exec backends, session handling.
- [Agent Protocol](#11.4): Shared wire protocol, event formats, transport contracts.

---

# References

- [README.md:81-97]()
- [apps/sandbox-supervisor/src/supervisor.ts:1-62]()
- [packs/api/src/routes/runner.ts:1-180]()
- [apps/ssh-terminator/src/backend/types.ts:1-119]()
- [apps/ssh-terminator/src/backend/kube/exec-backend.ts:31-46]()

---

*This page is part of the OneCLI technical documentation. It provides a structured overview of the hosted agent execution infrastructure and serves as the parent for detailed subpages describing each component.*

---

# Page: Runner Service

# Runner Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sandbox-supervisor/src/supervisor.steering.test.ts](apps/sandbox-supervisor/src/supervisor.steering.test.ts)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [packages/api/src/lib/better-auth.ts](packages/api/src/lib/better-auth.ts)
- [packages/api/src/routes/runner.ts](packages/api/src/routes/runner.ts)
- [packages/api/src/services/due-work.ts](packages/api/src/services/due-work.ts)
- [packages/api/src/services/follow-ups.pg.test.ts](packages/api/src/services/follow-ups.pg.test.ts)
- [packages/api/src/services/sandbox-service.ts](packages/api/src/services/sandbox-service.ts)
- [packages/api/src/services/watch-fire-service.test.ts](packages/api/src/services/watch-fire-service.test.ts)
- [packages/api/src/services/watch-fire-service.ts](packages/api/src/services/watch-fire-service.ts)
- [scripts/install.sh](scripts/install.sh)

</details>



The **Runner Service** is the outbound-only daemon within OneCLI responsible for orchestrating hosted AI agent sandboxes. It continuously polls the API control plane for due work, manages sandbox lifecycles by starting, parking, and reaping them, handles installation fingerprints to enable multi-instance safety, and enforces runner RBAC and token authentication. It bridges the gap between the logical control plane and container runtime environments like Docker.

## Purpose and Scope

- Run as an autonomous background process to synchronize sandbox lifecycle state with the OneCLI API.
- Poll the control plane for "due work" such as sandbox startups and stop requests.
- Start, stop ("park"), and reap (clean up) agent sandbox containers.
- Manage sandbox spawn payloads including agent credentials and environment configuration.
- Handle runner authentication tokens and registration for zero-touch operation.
- Ensure mutual exclusivity of runners via installation fingerprints to avoid resource conflicts.
- Provide the sandbox environment configured for egress proxying through OneCLI's Rust Gateway.

This service is strictly **outbound-only** — it does not listen for incoming connections but instead polls the API, making it firewall/NAT friendly.

---

## System Architecture and Data Flow

### Entity Interaction Overview

```mermaid
graph TD
    subgraph "Control Plane (OneCLI API)"
        API["API Server"]
        DB[("PostgreSQL")]
    end

    subgraph "Runner Host"
        RNR["Runner Daemon"]
        DOCKER["Docker Engine"]
        
        subgraph "Sandboxes"
            SB1["Agent Sandbox A"]
            SB2["Agent Sandbox B"]
        end
    end

    RNR -- "Polls for work using rnr_ token" --> API
    API -- "Reads/Writes Agent & Runner State" --> DB
    RNR -- "Manage containers: spawn/stop/reap" --> DOCKER
    DOCKER -- "Manages" --> SB1
    DOCKER -- "Manages" --> SB2
    
    SB1 -- "Outbound egress via Proxy configured" --> GW["Rust Gateway"]
```

- The Runner daemon polls the API server using a runner-specific `rnr_` authorization token.
- The API server queries PostgreSQL for due work and assigns sandbox management actions.
- The Runner manages local sandboxes through the Docker daemon, applying appropriate container configuration.
- Sandboxes route their egress traffic through the Rust Gateway for credential injection and policy enforcement.

**Sources:** `[docker/docker-compose.yml:62-104]`, `[scripts/install.sh:158-160]`

---

## Implementation Details

### Installation and Authentication

- During installation, the Runner service receives a pre-shared runner token with a `rnr_` prefix.
- This token authenticates Runner API requests without interactive login or manual configuration.
- The token is generated and persisted by the installation script `scripts/install.sh` to maintain zero-touch registration and operation.
- The Runner process runs as a non-root user with all Linux capabilities dropped except Docker socket access, improving security posture.

```shell
# Token generator extract from install.sh
generate_runner_token() {
  printf 'rnr_%s' "$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')"
}
```

- The Runner service is hardened via Docker Compose with `no-new-privileges:true` and capability drops.  
**Sources:** `[scripts/install.sh:158-160]`, `[docker/docker-compose.yml:69-72]`

### Runner API Routes and Polling

- The Runner authenticates exclusively using the `rnr_` token with the dedicated runner middleware.
- It calls `/runner/register` once at startup to confirm registration.
- Long polling on `/runner/work` fetches due work atomically carried out by claims to prevent duplication across multiple runners.
- Work includes sandbox start requests, stop requests, turn dispatches, and cleanup tasks.
- When no work is available, the poll is held for up to 25 seconds to reduce load without missing immediate dispatches.

**Sources:** `[packages/api/src/routes/runner.ts:127-180]`

### Sandbox Lifecycle Management

- The service interacts with the sandbox lifecycle through `sandbox-service.ts` which:
  - Defines lifecycle states: `unprovisioned`, `starting`, `running`, `stopping`, `stopped`, `failed`.
  - Builds spawn payloads for sandboxes with the latest agent environment, tokens, and config from the control plane.
  - Enforces credential presence before starting (cannot start sandbox without an injectable LLM model key).
  - Updates sandbox status on lifecycle events reported from the runner side.

```typescript
// Sandbox lifecycle states
export const SANDBOX_STATUSES = [
  "unprovisioned",
  "starting",
  "running",
  "stopping",
  "stopped",
  "failed",
] as const;
```

- The Runner applies lifecycle events reported by its supervised sandboxes, updating states accordingly.
- Sandboxes are parked (stopped) when idle or at capacity limits, preserving resources.
- Reaping happens during maintenance (e.g. upgrades) to remove dangling containers.

**Sources:** `[packages/api/src/services/sandbox-service.ts:18-179]`

### Due Work Dispatch Seam

- The Runner calls into the "due work" service to claim tasks it should perform.
- This module uses `FOR UPDATE SKIP LOCKED` SQL to ensure claims are atomic and unique per runner, safeguarding scale-out.
- It detects stalled dispatches and reclaims or fails them appropriately.
- Maintains a lease and signal system to enable short-latency re-polling when new work appears.

**Excerpt on due work and claim semantics:**

```typescript
const STALE_CLAIM_SECONDS = 300; // Claim older than this are stale (dead runner)

export const heldAwakeCeilingFor = (capabilities: unknown): number => {...};
```

**Sources:** `[packages/api/src/services/due-work.ts:1-162]`

---

## Installation Fingerprint and Multi-Instance Safety

- The Runner uses an "installation fingerprint" baked into its environment to uniquely identify the OneCLI instance it belongs to.
- This fingerprint prevents multiple Runner instances from managing the same sandboxes concurrently, avoiding resource conflicts.
- It ensures operations and sandbox management are scoped exclusively.

---

## Runner and Sandbox Supervisor Relationship

- After the Runner starts a sandbox container, the internal **Sandbox Supervisor** (bundled inside the sandbox image) takes over in-container orchestration of agent turn execution, process management, cron jobs, and watches.
- The Supervisor communicates with the Runner and control plane for operational coordination but runs independently.
- The Runner handles container lifecycle, network context and environment configuration necessary for the Supervisor to function correctly.

### Sandbox Container Environment Diagram

```mermaid
graph TB
    subgraph "Agent Sandbox Container"
        SUP["Sandbox Supervisor (inside)"]
        
        subgraph "Process Management"
            PM["ProcessEntry objects"]
            WATCH["Watch objects"]
        end
        
        subgraph "OS Processes"
            PROC1["Agent Task 1"]
            PROC2["Agent Task 2"]
        end
    end

    SUP -- "spawn()" --> PROC1
    SUP -- "monitor tail/exit" --> PROC2
    PM -- "tracks running processes" --> PROC1
    WATCH -- "triggers on exit patterns/pattern matches" --> PROC1
```

- This internal management enables streaming turn execution, steering, and multi-process capabilities in the sandbox environment.

**Sources:** `[apps/sandbox-supervisor/src/processes/manager.ts:101-174]`

---

## Substrate Backends

- The primary backend for self-hosted instances is the **Docker** daemon accessed via the Unix socket.
- Docker group ID is detected at install inside containers to configure runner permissions.
- Kubernetes and other container platforms may be supported as backends but are mostly encapsulated inside sandbox supervisor and SSH terminator modules.

| Substrate | Description                     | Source Reference                           |
|-----------|---------------------------------|--------------------------------------------|
| Docker    | Local Unix-socket container runtime | `[scripts/install.sh:174-181]`             |
| Kubernetes| Pod exec based container runtime     | `[apps/ssh-terminator/src/backend/kube/exec-backend.ts:14-30]` |

---

## Maintenance and Upgrade Path

- The installation script`install.sh` is also the upgrade tool.
- Re-running the install script:
  - Pulls latest images including the runner and sandbox base image.
  - Restarts the Runner service.
  - Reaps existing sandboxes to force restarted containers onto the new image, unless `ONECLI_KEEP_SANDBOXES=1` is set.
- This approach prevents image drift and ensures consistent runtime environments.

**Sources:** `[scripts/install.sh:37-43]`

---

## Summary Diagram: Runner Service Natural Language to Code Entities

```mermaid
graph TD
    NLRunner["Runner Service\n(outbound-only daemon\nmanaging sandboxes)"]
    API["OneCLI API Control Plane\n@onecli/api (runner-service.ts)"]
    DB["PostgreSQL DB\n@onecli/db (sandbox, runner tables)"]
    Docker["Docker Engine\nContainer runtime"]
    SB["Agent Sandbox container\nsandbox-supervisor inside"]
    Token["Runner rnr_ token\n(provided by install.sh)"]

    NLRunner -->|polls work & reports events| API
    API -->|reads/writes sandbox & runner state| DB
    NLRunner -->|starts/stops containers| Docker
    Docker -->|hosts| SB
    NLRunner -->|uses token for auth| Token

    classDef codeEntity fill:#f9f9f9,stroke:#ccc,font-family:monospace;
    API:::codeEntity
    DB:::codeEntity
    Token:::codeEntity
    Docker:::codeEntity
    SB:::codeEntity
```

---

## Detailed Responsibilities Mapping

| Natural Language Function         | Code Entity / Function / Module                       | Responsibilities and Notes                                    |
|----------------------------------|------------------------------------------------------|---------------------------------------------------------------|
| Poll control plane for due work  | `claimDueWork` in `due-work.ts`                       | Atomic claims with `FOR UPDATE SKIP LOCKED` to avoid duplication |
| Register runner                  | `registerRunner` in `runner-service.ts`              | Zero-touch registration via token from install                  |
| Start, stop, reap sandboxes      | `buildSandboxStartPayload`, `applyRunnerEvent` in `sandbox-service.ts` | Compose spawn config, update sandbox lifecycle states           |
| Sweep stale turns & follow-ups   | `failStalledTurns`, `settleSweptTurns`               | Handling stuck or abandoned work                                |
| Runner authentication middleware | `runnerAuth` in middleware                            | Authenticates API requests using `rnr_` tokens                 |
| Token generation during install  | `generate_runner_token()` in `install.sh`             | Generates cryptographically secure token                        |
| Detect Docker group ID           | `detect_docker_gid()` in `install.sh`                 | Grants runner container access to Docker socket                |

**Sources:** `[packages/api/src/services/due-work.ts]`, `[packages/api/src/services/sandbox-service.ts]`, `[packages/api/src/routes/runner.ts]`, `[scripts/install.sh]`

---

# References

- [docker-compose.yml](docker/docker-compose.yml)
- [install.sh](scripts/install.sh)
- [API service: due-work.ts](packages/api/src/services/due-work.ts)
- [API service: sandbox-service.ts](packages/api/src/services/sandbox-service.ts)
- [API routes: runner.ts](packages/api/src/routes/runner.ts)
- [sandbox-supervisor process manager](apps/sandbox-supervisor/src/processes/manager.ts)

---

This concludes the technical overview and implementation details of the OneCLI **Runner Service**, which is foundational for hosted-agent sandbox management and secure, scalable AI agent execution orchestration.

---

# Page: Sandbox Supervisor

# Sandbox Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/adapter.test.ts](apps/channel-adapter/src/adapter.test.ts)
- [apps/channel-adapter/src/slack/mirror-posts.ts](apps/channel-adapter/src/slack/mirror-posts.ts)
- [apps/gateway-e2e/tests/approval.test.ts](apps/gateway-e2e/tests/approval.test.ts)
- [apps/gateway/crates/server/src/lib.rs](apps/gateway/crates/server/src/lib.rs)
- [apps/hosted-e2e/tests/browser-trust.test.ts](apps/hosted-e2e/tests/browser-trust.test.ts)
- [apps/sandbox-supervisor/src/capabilities/machine.test.ts](apps/sandbox-supervisor/src/capabilities/machine.test.ts)
- [apps/sandbox-supervisor/src/capabilities/machine.ts](apps/sandbox-supervisor/src/capabilities/machine.ts)
- [apps/sandbox-supervisor/src/capabilities/processes.ts](apps/sandbox-supervisor/src/capabilities/processes.ts)
- [apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts](apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.pin.test.ts](apps/sandbox-supervisor/src/harness/jcode.pin.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts](apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts)
- [apps/sandbox-supervisor/src/processes/manager.ts](apps/sandbox-supervisor/src/processes/manager.ts)
- [apps/sandbox-supervisor/src/provider-refusal.test.ts](apps/sandbox-supervisor/src/provider-refusal.test.ts)
- [apps/sandbox-supervisor/src/provider-refusal.ts](apps/sandbox-supervisor/src/provider-refusal.ts)
- [apps/sandbox-supervisor/src/supervisor.conversations.test.ts](apps/sandbox-supervisor/src/supervisor.conversations.test.ts)
- [apps/sandbox-supervisor/src/supervisor.ts](apps/sandbox-supervisor/src/supervisor.ts)
- [apps/ssh-terminator/package.json](apps/ssh-terminator/package.json)
- [apps/ssh-terminator/src/backend/kube/exec-backend.ts](apps/ssh-terminator/src/backend/kube/exec-backend.ts)
- [apps/ssh-terminator/src/backend/types.ts](apps/ssh-terminator/src/backend/types.ts)
- [packages/agent-protocol/src/failure-codes.ts](packages/agent-protocol/src/failure-codes.ts)

</details>



The **Sandbox Supervisor** is the core component running inside every agent sandbox container. It acts as the in-sandbox control hub, implementing the vendor-neutral `Harness` interface and coordinating turn execution, task steering, background process management, capability injection, and error handling.

Its primary goals are to isolate individual conversation contexts within the shared sandbox environment, enable responsive abort handling during active turns, restrict direct runtime behaviors to platform-governed protocols, and provide robust recovery from execution failures.

---

## Core Responsibilities and Architecture

The Sandbox Supervisor is designed around two fundamental requirements that shape its control flow:

1. **One harness session per conversation**  
   Although all conversations share the same sandbox environment, each conversation maintains a distinct `HarnessSession` to prevent context bleed and state pollution. This ensures that contexts are isolated despite shared filesystem and in-memory resources.

2. **Abort handling during active turns**  
   The supervisor never awaits turn execution directly inside the transport read loop. Instead, it dispatches incoming work to per-conversation queues, allowing new messages such as aborts to be handled promptly even while a turn is running. This design supports asynchronous concurrent turn execution across different conversations.

This event-driven, queue-based concurrency architecture enables robust multitasking and responsiveness inside the sandbox [apps/sandbox-supervisor/src/supervisor.ts:45-63]().

---

## Turn Execution and Steering

When a `turn.deliver` event arrives from the control plane, the supervisor follows this processing pipeline:

- **Home synchronization**: Materializes the agent's persistent "Home" directory from disk state into memory. This includes memory graphs, skills, attachment files, and other durable data [apps/sandbox-supervisor/src/home/materializer.ts]().

- **Session management**: Resumes or creates a `HarnessSession` bound to the target conversation. This session encapsulates the conversation's runtime context and LLM connection.

- **Prompt and environment setup**: The supervisor aggressively overrides the runtime’s system prompts with platform-authored versions that deny vendor identity leaks and strictly control integration tooling usage. It also fences environment variables to disable native tools that bypass the gateway, forcing all outbound requests to route through platform middleware [apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts:20-140]().

- **Turn execution**: The supervisor forwards the user input message to the configured `Harness` adapter (primarily the `jcode` runtime) and streams the turn's event flow (`text.delta`, `tool.call`, etc.) back to the control plane transport.

- **Memory and skill harvesting**: Post turn-completion, the supervisor scans for updates to memory and skills and notifies the control plane to persist state changes [apps/sandbox-supervisor/src/home/memory-harvest.ts]().

If a turn is aborted, the supervisor immediately signals the active `HarnessSession` to cancel it, ensuring prompt abort delivery without waiting for turn completion [apps/sandbox-supervisor/src/supervisor.ts:40-60]().

---

## Machine and Processes Capabilities

The supervisor manages embedded capabilities exposed as "fragments" or "tools," which the agent may invoke during turn processing:

| Capability | Description | Code Symbol | Notes |
|------------|-------------|-------------|-------|
| **Machine** | Defines the durable filesystem and runtime contract. The agent is educated on what survives sandbox restarts (e.g., `/workspace`, `.home`) and what tools are available locally, such as node, python, chromium, nix, podman, and the baked runtime environment. | `machineFragment` ([apps/sandbox-supervisor/src/capabilities/machine.ts]()) | Prevents vendor/runtime identity leaks by omitting runtime vendor names from the taught prompt [apps/sandbox-supervisor/src/capabilities/machine.test.ts]() |
| **Processes** | Background process manager tools (`process_start`, `process_status`, `process_stop`, `process_watch`). These enable the agent to run and monitor long-lived background jobs or sub-tasks persistently across turns. | `createProcessManager()`, `createProcessObserver()` ([apps/sandbox-supervisor/src/processes/manager.ts]()) | The `ProcessObserver` polls the agent's `jcode` daemon and the OS process list to detect and relay process state changes [apps/sandbox-supervisor/src/processes/observer.ts]() |
| **Crons** | Scheduled agent tasks managed via the supervisor's cron tools | `cronsTools` ([apps/sandbox-supervisor/src/capabilities/crons.ts]()) | Agents can schedule periodic or event-driven tasks |
| **Memory** | Explicit tools to read and modify the agent memory state and knowledge graphs | `memoryTools` ([apps/sandbox-supervisor/src/capabilities/memory.ts]()) | Memory harvesting syncs changes back to control plane |
| **Skills** | Interfaces to install or update agent skill packages | `skillsTools` ([apps/sandbox-supervisor/src/capabilities/skills.ts]()) | Skills management is coordinated between agent and supervisor |
| **Attachments** | File attachments management within conversations | Functions like `createAttachmentAssembler` [apps/sandbox-supervisor/src/home/attachments.ts]() | Supports inline images and file references in chat |

These tools run locally within the supervisor's runtime context and sandbox to maintain control and observability without leaking privileged credentials or access keys.

---

## Provider Refusal Handling and Failure Codes

The supervisor has specialized logic to detect and classify refusals or errors resulting from model provider interactions, onboarding limits, and harness lifecycle events. Using the `TURN_FAILURE_CODES` vocabulary, it distinguishes scenarios such as:

- Model provider refusal due to usage limits or invalid keys (`model_provider_error`)
- Trial credit exhaustion (`trial_credit_exhausted`)
- Harness busy/rejecting new turns because a prior run is still active (`harness_busy`)
- Harness restart or start failure (`agent_restarted`, `agent_start_failed`)

On detecting such errors from the harness adapter (especially the `jcode` runtime), the supervisor implements recovery behaviors like canceling orphan runs, retrying with backoff, and surfacing user-friendly error messages to the control plane [apps/sandbox-supervisor/src/provider-refusal.ts](), [apps/packages/agent-protocol/src/failure-codes.ts](), [apps/sandbox-supervisor/src/supervisor.ts:10-15]().

---

## The Jcode Runtime Adapter and Prompt Overriding

The primary harness implementation is the `jcode` adapter, which wraps a separate `jcode` daemon process running inside the container. This adapter communicates with the harness via a well-defined protocol.

Key platform controls exercised by the supervisor over `jcode` include:

- A **pinned binary resolution** system that prevents the runtime from self-updating unexpectedly, relying on strict environment variable (`ONECLI_JCODE_BINARY`) control [apps/sandbox-supervisor/src/harness/jcode.pin.test.ts]().
- Complete **replacement of default prompts** with a platform-authored system prompt that forbids the agent from identifying the vendor or runtime, forcing use of the credential-injecting gateway, and disabling native runtime tools that could bypass platform policies [apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts]().
- Disabling **native tools** (e.g., Gmail, memory) inside the harness environment via environment variables like `JCODE_DISABLED_TOOLS` [apps/sandbox-supervisor/src/harness/jcode.ts]().
- Disabling the runtime's autonomous **wake mode** to ensure all execution proceeds via the supervisor's turn dispatch [apps/sandbox-supervisor/src/harness/jcode-wake.ts]().

The supervisor performs on-boot healing of prompt overlays and deletes additive hooks that the agent might plant in an attempt to regain runtime identity or capabilities [apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts:110-141]().

---

## Error Handling and Signal Cleanup

The Supervisor handles Unix signals (e.g., `SIGTERM`) by registering cleanup handlers that gracefully terminate all background process groups started during the agent's lifecycle. This ensures logs and state are flushed reliably before container exit [apps/sandbox-supervisor/src/supervisor.ts:81-100]().

For `harness_busy` refusal errors, the supervisor triggers self-heal cycles where orphan turns are canceled and retry attempts are made before giving up [apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts]().

---

## Bridging System Concepts to Code Structure

### Sandbox Supervisor Data Flow

```mermaid
graph TD
  subgraph ControlPlane["Control Plane Space (Transport)"]
    WI1[WorkItem: turn.deliver]
    WI2[WorkItem: turn.abort]
    Supervisor["Supervisor (runSupervisor)"]
    WI1 --> Supervisor
    WI2 --> Supervisor
  end

  subgraph SupervisorProcess["Sandbox Supervisor (Code Entity Space)"]
    Supervisor --> ConvRT["ConversationRuntime"]
    ConvRT --> Queue["queue: Promise<void> (turn serialization)"]
    Queue --> HomeSync["applyHomeSync() (home materialization)"]
    HomeSync --> Session["HarnessSession (jcode adapter)"]
    Session --> Harvest["MemoryHarvester.harvest()"]
    Supervisor --> ProcMgr["ProcessManager"]
    ProcMgr --> Observer["createProcessObserver()"]
  end

  subgraph FilesystemRuntime["Container Filesystem & Runtime"]
    HomeSync --> HomeDir["Agent Home: .home, .onecli/memory, skills"]
    Observer --> JcodeDaemon["jcode daemon"]
  end
```

### High-Level Sandbox Supervisor Components and Roles

```mermaid
graph TD
  Supervisor["Sandbox Supervisor"]
  JcodeAdapter["jcode Harness Adapter (jcode client)"]
  ProcessMgr["ProcessManager"]
  Prompts["Prompt & Env Overrides"]
  ProviderRefusal["Provider Refusal Handling"]

  Supervisor --> JcodeAdapter
  Supervisor --> ProcessMgr
  Supervisor --> Prompts
  Supervisor --> ProviderRefusal
```

---

## Related and Child Pages

For a detailed deep dive into the `jcode` harness adapter—its tool mappings, prompt construction, pinning mechanism, background merge logic, and the mock provider used in tests—see [jcode Harness Adapter](#11.2.1).

---

## Summary

The Sandbox Supervisor forms the resilient, secure, and extensible in-sandbox backbone for agent execution in OneCLI. It carefully isolates conversation contexts, conducts turn execution with prompt and environment fencing, monitors and manages background processes, injects platform capabilities, and autonomously recovers from runtime refusals and failures — all while coordinating with the control plane through a rigorous event stream.

**Sources:**

- `apps/sandbox-supervisor/src/supervisor.ts` [1-180](), [400-620]()
- `apps/sandbox-supervisor/src/harness/jcode.ts` [20-80]()
- `apps/sandbox-supervisor/src/harness/jcode.pin.test.ts` [1-160]()
- `apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts` [1-163]()
- `apps/sandbox-supervisor/src/capabilities/machine.ts` [1-80]()
- `apps/sandbox-supervisor/src/capabilities/machine.test.ts` [1-120]()
- `apps/sandbox-supervisor/src/processes/manager.ts` [1-50]()
- `apps/sandbox-supervisor/src/processes/observer.ts` [1-80]()
- `apps/sandbox-supervisor/src/provider-refusal.ts` [1-50]()
- `packages/agent-protocol/src/failure-codes.ts` [1-58]()
- `apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts` [1-40]()

---

# Page: jcode Harness Adapter

# jcode Harness Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sandbox-supervisor/src/capabilities/processes.ts](apps/sandbox-supervisor/src/capabilities/processes.ts)
- [apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts](apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts](apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.tools.test.ts](apps/sandbox-supervisor/src/harness/jcode.tools.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.ts](apps/sandbox-supervisor/src/harness/jcode.ts)
- [apps/sandbox-supervisor/src/harness/testing/mock-provider.ts](apps/sandbox-supervisor/src/harness/testing/mock-provider.ts)
- [apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts](apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts)
- [apps/sandbox-supervisor/src/processes/manager.ts](apps/sandbox-supervisor/src/processes/manager.ts)
- [apps/sandbox-supervisor/src/supervisor.conversations.test.ts](apps/sandbox-supervisor/src/supervisor.conversations.test.ts)
- [apps/ssh-terminator/package.json](apps/ssh-terminator/package.json)
- [apps/ssh-terminator/src/backend/kube/exec-backend.ts](apps/ssh-terminator/src/backend/kube/exec-backend.ts)
- [apps/ssh-terminator/src/backend/types.ts](apps/ssh-terminator/src/backend/types.ts)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx)
- [docker/agent.Dockerfile](docker/agent.Dockerfile)
- [docs/channels-slack.md](docs/channels-slack.md)
- [packages/api/src/routes/instance.ts](packages/api/src/routes/instance.ts)
- [packages/api/src/services/channels/channel-integration-service.ts](packages/api/src/services/channels/channel-integration-service.ts)

</details>



This page presents a detailed technical deep dive into the **jcode runtime adapter** used in the OneCLI hosted agent infrastructure. The jcode harness adapter forms the critical anti-corruption layer between the platform and the upstream [jcode](https://github.com/1jehuang/jcode) runtime, managing how agents instantiate, operate, and interact with the model provider and runtime tools.

We cover the following key topics in full implementation detail:

- The tool mapping and disabled tool set enforcing platform guardrails.
- Prompt construction, including platform identity and swarm discipline.
- State pinning and cleanup across agent lifecycle.
- Background merge tasks and the self-wake mechanism.
- The mock OpenAI-compatible model provider used in integration tests.

This page is a leaf in the Hosted Agent Infrastructure documentation (Section 11.2.1). It focuses exclusively on the jcode harness adapter implemented primarily in `apps/sandbox-supervisor/src/harness/jcode.ts` and its test/mock-related code.

---

## 1. Overview: Role and Invariant Boundaries

The jcode harness adapter sits directly inside the sandbox supervisor, implementing the harness interface (§11.2), and managing interactions with the jcode binary/runtime.

### Anti-Corruption Layer

The adapter abstracts all jcode-specific concepts from the rest of the platform and enforces strict invariants:

- Zero branching on vendor-specific terms above it.
- No exposure of vendor identity to the model.
- Environment and config constants pin the runtime behavior.
- Every vendor version pin and patch is centrally tracked here.

This ensures the platform remains shielded from jcode's evolving internal behavior while retaining necessary runtime features.

```mermaid
flowchart TD
  "Hosted Agent Supervisor" -->|"Harness Interface"| "jcode Harness Adapter (apps/sandbox-supervisor/src/harness/jcode.ts)"
  "jcode Harness Adapter" -->|"SDK (calls, config, tooling)"| "jcode Runtime Binary (pinned vendor release)"
  "jcode Runtime Binary" -->|"Model API Calls"| "OpenAI-Compatible LLM Provider"
  "jcode Harness Adapter" -->|"Background & Wake Tasks"| "Background Merge / Swarm / Wake Modules"
  classDef adapter fill:#fff,stroke:#000,stroke-width:1px;
  class "jcode Harness Adapter (apps/sandbox-supervisor/src/harness/jcode.ts)" adapter;
```

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:1-127`  
- `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts:1-140`

---

## 2. Tool Mapping and Disabled Tools

### Tool Disable List (`JCODE_DISABLED_TOOLS_VALUE`)

The adapter specifies an explicit comma-separated list of *disabled* native tools that jcode ships with but which are deliberately removed from the model's visible tool list. This is foundational to platform security and policy enforcement because:

- Some vendor tools duplicate or compete with platform-native versions (e.g., `schedule`, `skill_manage`).
- Some tools can leak vendor identity or telemetry (`maintainer_feedback`, `jcode_docs`).
- Some native tools require zero credentials or external flows that break platform governance (`gmail`, `integration_tools`).
- The `browser` tool (a Firefox extension bridge) is disabled because it cannot work in a headless sandbox.
- The universal meta-tool `mcp` must never be disabled by name, as it disables all dynamic `mcp__*` tools including the platform bridge.

Removing these tools from the model-visible catalog is the ONLY safe way to enforce these restrictions. If the model calls a disabled tool, it's fatal.

```ts
// Example disabled tools pin (from test suite)
schedule,skill_manage,gmail,integration_tools,memory,maintainer_feedback,jcode_docs,browser
```

This list is exposed as the launch environment variable `JCODE_DISABLED_TOOLS`, linking runtime condition to verified test expectations.

### Managed Config Toml Pins

The adapter also pins the `mcp_tools = "eager"` configuration under `[tools]`, controlling dynamic MCP tooling load to ensure platform tools cannot be dropped stealthily.

It also pins `check_updates = false` to disable the jcode runtime's auto-update thread, enforced by a tri-part pinning scheme:

- Vendored binary pinned.
- Environment variables: `JCODE_NO_AUTO_UPDATE=1`.
- Managed config's `check_updates=false` setting.

```mermaid
flowchart TD
  EnvVars["Launch Environment\nJCODE_DISABLED_TOOLS, JCODE_SWARM_ENV, JCODE_NO_AUTO_UPDATE"] -->|Overrides| jcodeRuntime["jcode Runtime (Pinned binary)"]
  jcodeRuntime -->|Configured by| configToml["Managed config.toml"]
  configToml -->|Pins| ManagedConfigKeys["tools.mcp_tools = eager\ncheck_updates = false"]
  jcodeRuntime -.->|Exposure to Model| LLMProvider["OpenAI-Compatible Provider"]
  jcodeRuntime -.->|Native tools hidden| ModelToolList["Model-visible tools"]
```

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:29-105`  
- `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts:1-140`

---

## 3. Prompt Construction and Identity Control

The adapter enforces platform identity hygiene by overwriting and healing jcode's prompt slots. The baseline prompt `PLATFORM_SYSTEM_PROMPT` overrides the vendor's default system prompt to steer the model identity away from:

- Vendor or runtime branding (e.g., "jcode" or "coding assistant").
- Vendor-provided identities, toolsets, or instructions that conflict with platform identity.
- Unsafe recommendations to use native vendor tooling.

Additionally, the platform appends a **Swarm discipline prompt block** (`SWARM_LIGHT_PROMPT`) which:

- Caps concurrent helpers spawned (e.g., max 8).
- Disallows recursive spawning or passing sentinel flags for recursion (`swarm-deep`).
- Discourages wasting modeling effort on discovering runtime topology or relay hygiene.
- Directs the model to route all external calls via the platform gateway.

The adapter manages writing these prompts atomically and read-only at two slots simultaneously (agent durable volume and project overlay path), healing either if tampered.

This assures no accidental vendor prompt fragments leak to the model, protecting platform identity and security.

```mermaid
flowchart LR
  PLATFORM_SYSTEM_PROMPT["Platform System Prompt\n(clean, no vendor names)"] --> WriteTo["Write to:\n - <home>/.jcode-home/system-prompt.md\n - <project>/.jcode/system-prompt.md"]
  SWARM_LIGHT_PROMPT["Swarm Discipline Prompt\n(concurrency, fan-out limits, no recursion)"] --> WriteTo
  WriteTo -->|Read by harness startup| jcodeRuntime
  jcodeRuntime -->|Reads prompts, empties overlays| Model
```

The prompt construction module also deletes additive hooks (e.g., `prompt-overlay.md`) to clear any agent-injected upstream overlays that might accidentally reintroduce unauthorized text.

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts:1-163`  
- `apps/sandbox-supervisor/src/harness/jcode.ts:14-17,21-23`

---

## 4. Pinning and Directory Cleanup

### Home and Workspace Directory Constants

- The adapter defines `POSIX_HOME_DIRNAME` set to `.home` to designate the agent's POSIX home directory inside the workspace volume.
- `JCODE_HOME_DIRNAME` points to `.jcode-home` (the durable runtime home).

These directories correspond exactly to the agent image's user home contract, ensuring stable paths for file writes, config, and IPC sockets.

### Runtime Binary Resolution and Cleanup

The runtime binary used by the adapter is pinned to a vendored, checksum-verified release inside the agent image. It never relies on the SDK's fallback binary or a system-wide `jcode` executable on `$PATH`.

On agent startup:

- The adapter deletes the updater state directories created by the runtime's built-in updater which is disabled on purpose.
- This prevents silent exec-based mid-run updates that break socket connections.
- These cleanup steps fix repeated failure modes observed in initial deployments.

This tight control over the binary and its update internals enforces platform stability invariant §9.

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:107-127`  
- `docker/agent.Dockerfile:1-135`

---

## 5. Background Merge and Self-Wake

To enhance runtime orchestration and turn handling, the adapter implements the following features:

### Background Merge

- `mergeBackgroundTasks` is invoked by the harness to merge partial outputs or events in the background.
- Concrete background task constructors like `createJcodeBackgroundTasks`, `createJcodeSwarmTasks`, and `createJcodeWakeFeed` create harness-native background tasks supporting concurrency, fan-out, and wake semantics.

### Self-Wake

- The adapter manages the runtime wake behavior on turn completion.
- It patches runtime config and environment flags to enable an *external* wake ownership mode (available in jcode v0.81+).
- This prevents leaked invisible turns where the runtime autonomously runs a wake turn with no subscribers, which caused message leaks.
- The self-wake mechanism integrates tightly into the supervisor transport and turn event plumbing.

These tasks and features improve agent responsiveness, coordination, and resource cleanup, ensuring correctness of multi-turn conversational flows.

```mermaid
flowchart TD
  TurnCompletion -->|Fire background tasks| BackgroundMergeTasks
  BackgroundMergeTasks -->|Fan-out helper turns| SwarmTasks
  BackgroundMergeTasks -->|Trigger event| WakeFeed
  WakeFeed -->|Starts new turn| jcodeRuntime
  jcodeRuntime -->|Produces events/results| SupervisorTransport
```

Sources:  
- `apps/sandbox-supervisor/src/harness/jcode.ts:24-27`

---

## 6. Mock Provider for Tests

The adapter defines a **mock model provider** for live integration testing inside the sandbox supervisor tests:

- Implemented in `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts`.
- Serves an OpenAI-compatible SSE `/chat/completions` endpoint.
- Supports scripted responses keyed on the last user message content.
- Supports a special `"LONGRUN"` marker to simulate long-running turns with keepalive deltas.
- Tracks request metadata including tool names visible to the model for verifying disabled tool hides.
- The adapter rewrites its jcode runtime config at launch during tests to pin the default model to this mock provider profile.
- This enables deterministic tests of runtime behavior (e.g., self-wake scenarios, background merges) without unstable external dependencies.

```mermaid
flowchart LR
  TestScript --> MockProvider["MockProvider (Test SSE Server)"]
  jcodeHarnessAdapter -->|Uses provider profile| MockProvider
  MockProvider -- Simulates --> jcodeRuntime
  jcodeRuntime -->|Streams completions| Supervisor
```

Sources:  
- `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts`  
- `apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts:1-190`  
- `apps/sandbox-supervisor/src/harness/jcode.ts:42-60`

---

## 7. Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
  NL_NaturalLanguage["Natural Language: jcode runtime adapter"] --> AdapterCode["Code: apps/sandbox-supervisor/src/harness/jcode.ts"]
  NL_Tools["Natural Language: Disabled native tools list"] --> ToolsCode["Constant: JCODE_DISABLED_TOOLS_VALUE in jcode.tools.test.ts"]
  NL_Prompt["Natural Language: Platform system and swarm prompt construction"] --> PromptCode["Constants: PLATFORM_SYSTEM_PROMPT & SWARM_LIGHT_PROMPT\nTests: jcode.prompt.test.ts"]
  NL_SelfWake["Natural Language: Self-wake fix & background merge"] --> WakeCode["Modules: background-merge.ts, jcode-background.ts, jcode-wake.ts"]
  NL_MockProvider["Natural Language: OpenAI-compatible mock provider for live tests"] --> MockCode["Module: harness/testing/mock-provider.ts\nTest: jcode-selfwake.live.test.ts"]
  
  AdapterCode -. imports & uses .-> ToolsCode
  AdapterCode -. writes .-> PromptCode
  AdapterCode -. calls .-> WakeCode
  AdapterCode -. injects test fixtures .-> MockCode
```

---

## 8. Summary Table of Key Code Artifacts

| Feature                      | Code Location                               | Purpose                                                  |
|------------------------------|--------------------------------------------|----------------------------------------------------------|
| jcode Adapter Harness        | `apps/sandbox-supervisor/src/harness/jcode.ts` | Core adapter implementing vendor-specific interface and controls. |
| Disabled Tools Constant      | `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts` | Pins disabled tool names preventing vendor tool use.    |
| Prompt Construction & Hygiene| `apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts` | Constructs platform system and swarm discipline prompts. |
| Background & Wake Tasks      | `apps/sandbox-supervisor/src/harness/background-merge.ts` and related | Background task orchestration and wake handling.        |
| Mock AI Provider             | `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts` | OpenAI-compatible mock server used in live runtime tests.|

---

# End of jcode Harness Adapter Page

---

**Sources:**  
- `apps/sandbox-supervisor/src/harness/jcode.ts:1-127`  
- `apps/sandbox-supervisor/src/harness/jcode.tools.test.ts:1-140`  
- `apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts:1-163`  
- `apps/sandbox-supervisor/src/harness/testing/mock-provider.ts:1-190`  
- `apps/sandbox-supervisor/src/jcode-selfwake.live.test.ts:1-190`  
- `docker/agent.Dockerfile:1-135`

---

# Page: SSH Terminator

# SSH Terminator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [apps/sandbox-supervisor/src/capabilities/processes.ts](apps/sandbox-supervisor/src/capabilities/processes.ts)
- [apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts](apps/sandbox-supervisor/src/harness/jcode.adapter.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts](apps/sandbox-supervisor/src/harness/jcode.prompt.test.ts)
- [apps/sandbox-supervisor/src/processes/manager.ts](apps/sandbox-supervisor/src/processes/manager.ts)
- [apps/sandbox-supervisor/src/supervisor.conversations.test.ts](apps/sandbox-supervisor/src/supervisor.conversations.test.ts)
- [apps/ssh-terminator/package.json](apps/ssh-terminator/package.json)
- [apps/ssh-terminator/src/backend/kube/exec-backend.ts](apps/ssh-terminator/src/backend/kube/exec-backend.ts)
- [apps/ssh-terminator/src/backend/types.ts](apps/ssh-terminator/src/backend/types.ts)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [scripts/install.sh](scripts/install.sh)
- [turbo.json](turbo.json)

</details>



The **SSH Terminator** is the SSH front door for OneCLI’s hosted agents, enabling secure SSH access into sandboxed agent containers. It issues short-lived SSH certificates using the `@onecli/ssh-cert` package, maintains session records, and bridges client sessions into containerized sandboxes via pluggable substrate backends — namely Docker-exec for self-hosted and development environments, and Kubernetes-exec for cloud deployments.

This page details the Terminator’s implementation, request lifecycle, backend abstractions, data flow, key classes, and graceful shutdown management.

---

## Purpose and Scope

- **Primary Role:** Front-facing SSH server accepting client connections authenticated by short-lived SSH certificates.
- **Authentication:** Certificate based on ephemeral CA key from `@onecli/ssh-cert`, coupled with validated agent grants.
- **Session Management:** Tracks live session states with leases and enforces rate limits and idle timeouts.
- **Backend Bridging:** Converts SSH client requests into container exec calls using substrate-specific backends (`Docker` or `Kubernetes`).
- **Supported Protocols:** Interactive shells, exec commands, SFTP, and Visual Studio Code Remote (via SSH).
- **Graceful Shutdown:** Provides proper draining and cleanup logic on termination signals.

---

## System Architecture

### Composition Root

The SSH Terminator’s composition root resides in `src/index.ts`. On startup, it:

- Loads configuration and environment variables, including secrets and SSH CA signing credentials (from environment or AWS Secrets Manager).
- Selects and instantiates the appropriate substrate backend (`DockerExecBackend` or `KubeExecBackend`).
- Initiates signal handlers for graceful shutdown.
- Starts the SSH server listening on the configured port, binding handlers to incoming connections and requests.

This orchestration is encapsulated in the `main()` function [apps/ssh-terminator/src/index.ts:40-68]().

### Backend Abstraction

The Terminator defines a generic substrate abstraction governed by the `TerminatorBackend<T>` interface, combining a `Resolver<T>` and `ExecBackend<T>`:

- **Resolver<T>**: Given a certificate and grant, verifies internal trust, resolves the target sandbox (container ID or Pod info), or returns a `waking` status if still initializing. Supports closing inactive sessions.
- **ExecBackend<T>**: Opens an execution stream (`exec`) into the resolved target and returns an `ExecHandle` representing the running exec session, supporting input/output connection, resize handling, and clean disposal.

This substrate abstraction allows the Terminator core to remain independent of the platform while delegating substrate logic to pluggable backend implementations [apps/ssh-terminator/src/backend/types.ts:13-119]().

### Supported Backends

1. **Kubernetes Backend (`kube`)**  
   - Utilizes the Kubernetes API server’s `/pods/exec` subresource.  
   - Executes commands as the `node` user via the `setpriv` utility inside the Pod container.  
   - Supports PTY with merged `stdout`+`stderr` streams over WebSocket with keepalive pings.  
   - Uses `@kubernetes/client-node` for API communication.  
   - Source: [apps/ssh-terminator/src/backend/kube/exec-backend.ts:14-200]().

2. **Docker Backend (`docker`)**  
   - Interacts directly with the Docker Engine API over the Unix socket.  
   - Executes `docker exec` with user set to `"node"`.  
   - Inherits environment variables required for secured proxy egress.  
   - Handles backpressure by pausing and resuming the socket stream.  
   - Source: [apps/ssh-terminator/src/backend/docker/exec-backend.ts:10-140]().

---

## Code Entity Map: Backends and Core Types

```mermaid
classDiagram
    direction LR

    class TerminatorBackend {
        <<interface>>
        +resolver: Resolver<T>
        +exec: ExecBackend<T>
    }

    class Resolver {
        <<interface>>
        +open(input: {certificate:string, grant:string}): Promise<ResolverAnswer<T>>
        +close(sessionId: string): Promise<void>
    }

    class ExecBackend {
        <<interface>>
        +exec(target: T, request: RelayRequest, io: ExecIo, tty: boolean): Promise<ExecHandle>
    }

    class DockerExecBackend {
        +createDockerExecBackend()
        +exec()
    }

    class KubeExecBackend {
        +createKubeExecBackend()
        +exec()
    }

    TerminatorBackend --> Resolver
    TerminatorBackend --> ExecBackend
    ExecBackend <|.. DockerExecBackend : Implements
    ExecBackend <|.. KubeExecBackend : Implements
```

---

## Request Lifecycle and Relay

### High-Level Flow

When a client connects via SSH:

1. **Authentication:**  
   The client presents an ephemeral SSH certificate signed by the platform’s CA, plus a grant token proving authorization.

2. **Resolution:**  
   The Terminator calls the backend’s `Resolver.open({certificate, grant})` method to:

   - Verify the certificate and grant token.
   - Query the control plane for the target sandbox container/pod.
   - Return either `{ status: "waking" }` if sandbox is preparing, or `{ status: "ready", target, expiresAt }`.

3. **Request Handling:**  
   On sandbox readiness:

   - The Terminator builds a substrate-neutral guest payload shell script that:

     - Attempts to `cd` into the durable home `/workspace`, or falls back to `/home/node`.
     - Sets up environment variables (e.g., proxy addresses, CA certificates) so the sandboxed session can perform authenticated egress.
     - Launches the requested command or shell.

4. **Exec & IO Establishment:**  
   The backend’s `ExecBackend.exec()` call opens a stream into the sandbox. It returns an `ExecHandle` representing the live execution with `stdin`, `stdout`, `stderr` bindings.

5. **Relay:**  
   The Terminator runs `runRelay()`, bridging the SSH channel’s input/output streams to the backend’s byte pipes. Window resize events propagate to support terminal resizing.

6. **Session Management:**  
   The Terminator enforces session leases, idle timeouts, and monitors for disconnects to cleanly close backends.

---

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant SSHClient as "SSH Client"
    participant Terminator as "ssh-terminator"
    participant ControlPlane as "Control Plane (Resolver)"
    participant ExecBackend as "DockerExecBackend / KubeExecBackend"
    participant Sandbox as "Agent Sandbox"

    SSHClient->>Terminator: Connect with SSH Cert + Grant
    Terminator->>ControlPlane: Resolver.open({certificate, grant})
    alt Sandbox waking
        ControlPlane-->>Terminator: { status: "waking" }
        Terminator->>SSHClient: Banner "Sandbox warming up"
        Terminator---ControlPlane: Poll periodic retry
    else Sandbox ready
        ControlPlane-->>Terminator: { status: "ready", target, expiresAt }
        Terminator->>Terminator: buildGuestPayload()
        Terminator->>ExecBackend: exec(target, requestPayload, io, tty)
        ExecBackend-->>Sandbox: Start shell / command
        Sandbox-->>ExecBackend: Stream established
        ExecBackend-->>Terminator: ExecHandle
        Terminator->>Terminator: runRelay() (pipe SSH <-> Exec streams)
        SSHClient<<-->>Sandbox: Interactive session
    end  
```

---

## Execution Details and Features

### In-Guest Identity and Environment

- The Terminator standardizes sessions to launch as the non-root `node` user (UID 1000) inside containers.
- On Kubernetes, it prepends commands with `setpriv --reuid node --regid node` to drop privileges.
- On Docker, it configures the `User: "node"` field in the exec API call.
- All sessions `cd` into `/workspace`, a durable home volume, with a fallback to `/home/node` if absent.
- Environment variables for the OneCLI gateway proxy and CA certificates are injected for agent-authenticated outbound egress [apps/ssh-terminator/src/relay.ts:43-53](), [apps/ssh-terminator/src/backend/docker/exec-backend.ts:70-80]().

### SSH Protocol Support

- Supports interactive shells, `exec` commands, and SFTP (`/usr/lib/openssh/sftp-server` in the container).
- Handles TTY allocation with merged streams as required.
- Supports dynamic terminal resizing through SSH `window-change` messages.
- Implements server-side keepalive for Kubernetes exec sessions over WebSockets.

### Backpressure and Stream Flow Control

- Docker backend handles backpressure by pausing the socket stream when sink `write()` returns false, resuming on the drain event.
- Kubernetes exec backend uses WebSocket pings to keep connections alive.

### Session Lease and Rate Limiting

- The Terminator tracks session time-to-live (TTL) based on certificate expiry and configured max session durations.
- Limits max concurrent sessions per agent, max mints per hour of SSH certs, and idle timeouts to enforce resource constraints.

### Graceful Shutdown

- On `SIGTERM`, the terminator stops accepting new connections.
- It sends a "server shutting down" banner to active sessions.
- Waits up to 20 seconds for sessions to disconnect before forcefully exiting.
- Prevents session state corruption and enables safe rolling upgrades or restarts.

---

## Key Files and Their Roles

| File | Primary Responsibility |
|-------|-----------------------|
| `src/index.ts` | Service bootstrap, config loading, signal handling, backend selection [40-68](#) |
| `src/backend/types.ts` | Core substrate abstractions: `Resolver`, `ExecBackend`, `TerminatorBackend` [13-119]() |
| `src/backend/kube/exec-backend.ts` | Kubernetes exec backend implementation [9-120]() |
| `src/backend/docker/exec-backend.ts` | Docker exec backend implementation [10-140]() |
| `src/relay.ts` | Core relay mediating SSH channel to Exec stream, building guest payloads [10-118]() |
| `@onecli/ssh-cert` (package) | SSH CA and ephemeral cert generation and validation |

---

## Guest Payload Script Example

To bridge an SSH request into the sandbox, the Terminator generates a shell script that:

- Ensures the session lands in `/workspace` (durable home).
- Falls back to `/home/node` if `/workspace` does not exist.
- Launches the requested shell, exec command, or SFTP server.

Example fragment from `buildGuestPayload()` (pseudo-representation):

```sh
if [ -d /workspace ]; then
  cd /workspace
else
  cd /home/node || exit 1
fi

# Export environment (proxy addresses, CA cert, etc)
export HTTP_PROXY=...
export HTTPS_PROXY=...
export NO_PROXY=...
export SSL_CERT_FILE=...

# Start interactive shell or exec requested command
exec /bin/sh -c "$COMMAND"
```

---

## Session and Relay Classes (Conceptual)

```mermaid
classDiagram
    class Session {
        +sessionId: string
        +certificate: string
        +grant: string
        +expiresAt: Date
        +dispose(): void
    }

    class Relay {
        +channel: ssh2.ServerChannel
        +execHandle: ExecHandle
        +runRelay(): Promise<void>
        +handleResize(cols: number, rows: number): void
        +dispose(): void
    }

    Relay *-- Session : manages
    Relay o-- ExecHandle : bridges streams
```

- `Session`: Tracks the authentication material, lease expiry, and lifecycle of the SSH session.
- `Relay`: Connects the SSH channel’s streams to the backend’s `ExecHandle`. Handles terminal resize forwarding and session disposal.

---

## Summary Table of Features and Implementation Details

| Feature | Implementation Detail | Source |
|---|---|---|
| SSH Certificate Authentication | Short-lived CA certs minted via `@onecli/ssh-cert` | [index.ts:19-28]() |
| Backend Substrate Abstraction | `TerminatorBackend<T>`, `Resolver`, `ExecBackend` interfaces | [backend/types.ts:13-119]() |
| Kubernetes Exec Backend | Kube API `/pods/exec` with WS, `setpriv` user drop | [backend/kube/exec-backend.ts:14-200]() |
| Docker Exec Backend | Docker Engine API socket, `User: "node"` exec calls | [backend/docker/exec-backend.ts:10-140]() |
| Relay Pipe | `runRelay()` method bridges SSH <-> backend streams | [relay.ts:30-118]() |
| In-Guest Environment | Durable home `/workspace`, proxy env injection | [relay.ts:43-53](), [docker/exec-backend.ts:70-80]() |
| Terminal Resizing | SSH window-change event propagated to backend | [relay.ts:130-134]() |
| Session Lease and Limits | TTL enforcement, max sessions per agent, idle timeout | [index.ts:100-138]() |
| Graceful Shutdown | Banner live sessions, stop accepts, 20s grace | [index.ts:144-159]() |

---

# References

- `apps/ssh-terminator/src/index.ts:19-68, 100-159`  
- `apps/ssh-terminator/src/backend/types.ts:13-119`  
- `apps/ssh-terminator/src/backend/kube/exec-backend.ts:14-200`  
- `apps/ssh-terminator/src/backend/docker/exec-backend.ts:10-140`  
- `apps/ssh-terminator/src/relay.ts:10-118, 130-134`  
- `packages/ssh-cert` (external, referenced package)  

---

This architecture ensures that OneCLI provides secure, seamless SSH access into its sandbox platform, harmonizing ephemeral certificate authentication, precise session lifecycle control, and container execution bridges over multiple infrastructure substrates.

---

# Page: Agent Protocol

# Agent Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/mirror.test.ts](apps/channel-adapter/src/mirror.test.ts)
- [apps/channel-adapter/src/providers.ts](apps/channel-adapter/src/providers.ts)
- [apps/channel-adapter/src/slack/adapter-provider.test.ts](apps/channel-adapter/src/slack/adapter-provider.test.ts)
- [apps/channel-adapter/src/slack/adapter-provider.ts](apps/channel-adapter/src/slack/adapter-provider.ts)
- [apps/channel-adapter/src/slack/mirror-posts.ts](apps/channel-adapter/src/slack/mirror-posts.ts)
- [apps/channel-adapter/src/targets.test.ts](apps/channel-adapter/src/targets.test.ts)
- [apps/channel-adapter/src/targets.ts](apps/channel-adapter/src/targets.ts)
- [apps/channel-adapter/src/test/fakes.ts](apps/channel-adapter/src/test/fakes.ts)
- [apps/gateway-e2e/tests/stripe-governance.test.ts](apps/gateway-e2e/tests/stripe-governance.test.ts)
- [apps/sandbox-supervisor/src/provider-refusal.test.ts](apps/sandbox-supervisor/src/provider-refusal.test.ts)
- [apps/sandbox-supervisor/src/provider-refusal.ts](apps/sandbox-supervisor/src/provider-refusal.ts)
- [apps/sandbox-supervisor/src/supervisor.ts](apps/sandbox-supervisor/src/supervisor.ts)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/activity-line.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/activity-line.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/lib/chat/transcript.test.ts](apps/web/src/lib/chat/transcript.test.ts)
- [apps/web/src/lib/chat/transcript.ts](apps/web/src/lib/chat/transcript.ts)
- [packages/agent-protocol/src/channel-wire.ts](packages/agent-protocol/src/channel-wire.ts)
- [packages/agent-protocol/src/failure-codes.ts](packages/agent-protocol/src/failure-codes.ts)
- [packages/agent-protocol/src/index.ts](packages/agent-protocol/src/index.ts)
- [packages/api/src/services/channels/channel-adapter-service.ts](packages/api/src/services/channels/channel-adapter-service.ts)
- [packages/api/src/services/channels/providers/slack/session-root.test.ts](packages/api/src/services/channels/providers/slack/session-root.test.ts)
- [packages/api/src/services/turn-service.ts](packages/api/src/services/turn-service.ts)

</details>



The `@onecli/agent-protocol` package defines the vendor-neutral harness interface, the runner wire protocol, turn event types, channel wire protocol types, failure codes, and the transport schema that binds the hosted agent infrastructure components together. It is the foundational contract that enables the OneCLI control plane to orchestrate AI agents across multiple runtimes, execution planes, and communication channels, while keeping their lifecycle and events consistent regardless of implementation details.

---

## Purpose and Scope

This package serves as the common shared language and protocol layer between:

- The **Control Plane** (API server / backend control logic),
- The **Runner** (agent execution daemon managing containers/sandboxes),
- The **Sandbox Supervisor** (sandbox-side runtime harness interface and event stream), and
- The **Channel Adapter** (mirroring agent conversations into chat platforms).

It defines the detailed wire formats, event vocabularies, capability fragments, lifecycle semantics, failure modes, and transport contracts. This standardization enables OneCLI to support multiple harnesses (e.g., `jcode`) and channel providers (Slack, etc.) while reusing core logic and tooling.

---

## Protocol Architecture and Data Flow

The Agent Protocol facilitates a layered chain of communication and control:

```mermaid
sequenceDiagram
    participant CP as "Control Plane (API Server)"
    participant R as "Runner Daemon"
    participant S as "Sandbox Supervisor"
    participant H as "Agent Harness (e.g., jcode)"

    CP->>R: Polls for [RunnerWorkItem] via HTTP API
    R->>S: Delivers Turn execution request (via IPC - socket/stdio)
    S->>H: Executes harness instructions for each Turn
    H-->>S: Emits events (text, tool calls, progress)
    S->>R: Sends [TurnEvent] transcripts (aggregated)
    R->>CP: Posts transcript events and turn statuses over HTTP
```

- **Control Plane**: Orchestrates agent work, issues Turns to the Runner.
- **Runner**: Manages sandbox lifecycle, polls for work, sends work requests to the Sandbox Supervisor.
- **Sandbox Supervisor**: Runs the agent harness, mediates event streaming (task output, tool calls, turn lifecycle).
- **Agent Harness**: Implements the concrete AI runtime interface (e.g., `jcode`).

This design guarantees concurrency isolation at the conversation level: turns from different conversations run concurrently; turns from the same conversation run sequentially to preserve order.

**Sources:**  
[packages/agent-protocol/src/index.ts:1-164](),  
[apps/sandbox-supervisor/src/supervisor.ts:1-163](),  
[apps/channel-adapter/src/mirror.test.ts:12-19]()

---

## Harness Interface and Key Types

At its core, the package defines a **Harness interface** representing the sandbox-side agent runtime session. The harness exposes methods to:

- Start and abort a session,
- Send input to the agent (e.g., instructions + state),
- Receive streams of turn events (text segments, tool call lifecycle events, progress),
- Declare supported capabilities (e.g., processes, memory, crons),
- Manage background tasks.

### Core Entities

| Entity | Description | Location |
|--------|-------------|----------|
| `Harness` | The main interface for sandbox agent runtimes managing turn execution and event streaming. | `@onecli/agent-protocol/src/harness.ts` |
| `TurnInput` | The input payload type for a turn: the message, context, environment. | `@onecli/agent-protocol/src/harness.ts` |
| `AgentEvent` | Typed event union for events emitted during turns: text, tool calls, notice, error, done. | `@onecli/agent-protocol/src/events.ts` |
| `HarnessCapabilities` | Capability flags indicating features available in the harness (files, crons, processes). | `@onecli/agent-protocol/src/harness.ts` |

The supervisor interacts with the harness by establishing and managing a session (`HarnessSession`), delivering turn inputs, and streaming back typed events. These events form a consistent transcript of activity.

**Sources:**  
[packages/agent-protocol/src/index.ts:28-41]()  
[apps/sandbox-supervisor/src/supervisor.ts:6-163]()

---

## Runner Wire Protocol

The Runner communicates with the control plane and the supervisor using a set of wire message schemas, all defined with zod and exported from the package.

### Important Message Types:

- `RunnerRegisterRequest` and `RunnerRegisterResponse`: Registration handshake to identify runner instances.
- `RunnerWorkRequest` and `RunnerWorkResponse`: Polling and assignment of work items from the control plane.
- `RunnerEvent`: Streaming event messages describing turn progress and results.
- `RunnerSandboxCheckRequest`/`Response`: Health and status check messages.
- `RunnerToolCallRequest`/`Response`: Requests and responses for invoking platform tools from the runner.

The runner side also exposes constants limiting payload sizes for turn events and working sets (e.g., `MAX_RUNNER_EVENTS_PER_POST`).

This wire protocol is implemented as a long-polling HTTP API between control plane and runner daemon, and local IPC between runner daemon and sandbox supervisor.

**Sources:**  
[packages/agent-protocol/src/runner-wire.ts:1-163](),  
[packages/agent-protocol/src/index.ts:122-163]()

---

## Turn Events and Durability Model

### Event Types Streamed During a Turn

The protocol defines a rich set of turn events which the sandbox supervisor emits as the agent proceeds:

| Event Type        | Description                                          | Durable?    |
|-------------------|------------------------------------------------------|-------------|
| `turn.started`    | Signals start of turn processing                      | Yes         |
| `text.delta`      | Incremental text/narration streamed during turn      | No (transient) |
| `text`            | Coalesced final answer text                           | Yes         |
| `tool.started`    | Tool call invocation starts                           | Yes         |
| `tool.finished`   | Tool call invocation finishes                         | Yes         |
| `approval.pending`| Human-in-the-loop approval requested                  | Yes         |
| `turn.done`       | Turn completed successfully                           | Yes         |
| `error`           | Terminal failure event                                | Yes         |
| `notice`          | Non-fatal warnings for the run                        | Yes         |
| `thinking.delta`  | Model reasoning text being streamed                   | No (transient) |
| `message.joined`  | Follow-up messages joined delivery                    | No          |

> **Durability model:** Only a subset of events are persisted and exposed in transcripts. The "durable" events form the stable conversation history; `text.delta` and `thinking.delta` stream live progress and vanish on refresh.

### Event Folding in the Reader

The OneCLI web front-end folds these events into a coherent per-turn view by:

- Accumulating `text.delta` as live narration tail
- Replacing narration with the durable `text` event as the final answer
- Tracking tool calls start and finish to show progress/work log
- Rendering appropriate notices/errors

**Sources:**  
[packages/agent-protocol/src/index.ts:2-17](),  
[apps/web/src/lib/chat/transcript.ts:1-167](),  
[apps/web/src/lib/chat/transcript.test.ts:1-165]()

---

## Failure Codes and Lifecycle States

The agent protocol uses well-defined **string codes** for failures and sandbox start errors. These codes allow the control plane to categorize failures for retries, backoffs, and UI messaging.

| Failure Type               | Codes & Meaning                                           | Recovery Strategy                                     |
|----------------------------|----------------------------------------------------------|------------------------------------------------------|
| **Turn Failure Codes**      | (from `TURN_FAILURE_CODES`)                               |                                                      |
| - `agent_restarted`         | Harness died after stream opened                          | Visible failure to user                               |
| - `agent_start_failed`      | Harness died before stream opened                         | Silent background restart                            |
| - `model_provider_error`    | Model provider refused (e.g., no credits)                 | Replace raw error with canonical message             |
| - `harness_busy`            | Harness occupied by another turn                          | Cancel + backoff, retry                              |
| **Sandbox Start Failure**   | (from `SANDBOX_START_FAILURE_REASONS`)                    |                                                      |
| - `image_unavailable`       | Docker image pull failed                                  | Notify admin for fix                                  |
| - `at_capacity`             | Runner host resource limits reached                       | Wait or scale runner                                  |
| - `start_failed`            | Generic start failure                                     | Check logs, retry                                    |

These constants are centrally defined and imported wherever lifecycle decisions are made.

**Sources:**  
[packages/agent-protocol/src/failure-codes.ts:1-62](),  
[packages/api/src/services/turn-service.ts:1-182]()

---

## Channel Wire Protocol Types

The package also contains the wire protocol definitions used between the **Channel Adapter** and the control plane. This protocol is distinct from the sandbox harness protocol and adapted for robust channel integration.

- Defines schemas for:
  - Registration and authentication of adapters,
  - Config feeds listing presences and links,
  - Batched work turns to be processed,
  - Ingest requests from raw provider events,
  - Decision requests and responses (reach, action),
  - Mentions and approvals.

- These types are used by channel adaptors (e.g., Slack) to do mirror posting, update cursor positions, handle approvals, and map provider events into OneCLI conversations.

- The adapter never touches sandbox or turn internals; it only sees the channel slice relevant to its presences (agent representations in chat).

- The protocol uses **Compare-And-Swap (CAS)** ordering on mirror cursors to achieve **at-most-once** posting semantics to external platforms (e.g., Slack). This protects against duplicate chat messages in face of crashes/restarts.

**Sources:**  
[packages/agent-protocol/src/channel-wire.ts:1-168](),  
[apps/channel-adapter/src/mirror.test.ts:13-142](),  
[apps/channel-adapter/src/slack/mirror-posts.ts:1-148]()

---

## Transport and Attachment Handling

The protocol also specifies:

- Limits on attachment sizes, media types, and chunk encoding used within the supervisor’s home-sync model.
- Attachments are uploaded and referenced by manifests; they traverse controlled filesystem paths inside the sandbox.
- Inline images and metadata are bounded by size to avoid abuse or runaway resource consumption.

This ensures robust and secure handling of supplementary content agents generate as part of their turns.

**Sources:**  
[packages/agent-protocol/src/index.ts:44-60]()  
[apps/sandbox-supervisor/src/supervisor.ts:2-25]()

---

## Summary Diagram: Agent Protocol Landscape and Code Entities

```mermaid
graph TD
    subgraph AgentProtocolPackage[@onecli/agent-protocol]
        AP_Harness["Harness Interface\n(src/harness.ts)"]
        AP_Events["Turn Events & Schemas\n(src/events.ts)"]
        AP_Failure["Failure Codes\n(src/failure-codes.ts)"]
        AP_RunnerWire["Runner Wire Protocol\n(src/runner-wire.ts)"]
        AP_ChannelWire["Channel Wire Protocol\n(src/channel-wire.ts)"]
        AP_Attachments["Attachment Limits\n(src/attachments.ts)"]
    end

    subgraph SandboxSupervisor[apps/sandbox-supervisor]
        SS_Supervisor["Supervisor Loop\n(supervisor.ts)"]
        SS_Capabilities["Capabilities Modules\n(capabilities/...)"]
    end

    subgraph RunnerDaemon[apps/runner]
        R_Worker["Runner Daemon\n(worker.ts)"]
    end

    subgraph ControlPlane[packages/api]
        CP_TurnService["Turn Service\n(services/turn-service.ts)"]
        CP_Channels["Channel Adapter Service\n(services/channels/...)"]
    end

    subgraph ChannelAdapter[apps/channel-adapter]
        CA_Mirror["Mirror Logic\n(mirror.ts, slack/mirror-posts.ts)"]
        CA_Adapter["Adapter Runtimes\n(adapter-provider.ts)"]
    end

    CP_TurnService -->|Consumes| AP_Events
    CP_TurnService -->|Handles| AP_Failure
    R_Worker -->|Uses| AP_RunnerWire
    SS_Supervisor -->|Implements| AP_Harness
    SS_Supervisor -->|Emits| AP_Events
    CA_Mirror -->|Uses| AP_ChannelWire
    CA_Adapter -->|Uses| AP_ChannelWire
    CA_Mirror -->|Posts| ControlPlane
```

---

## Detailed Transport Contracts and Usage Notes

- **Runner to Control Plane Interaction:**  
  Executes long-polling `RunnerWorkRequest` HTTP POSTs, receiving assigned work and streaming events back (`RunnerEvent[]`), with limits (`MAX_RUNNER_EVENTS_PER_POST`, `MAX_SANDBOX_CHECK_IDS`) enforced to ensure consistent batch sizes.

- **Supervisor Harness Session Management:**  
  `HarnessSession` instances maintain per-conversation state, handle aborts, and fold background tasks concurrently. The supervisor supports multiple capabilities, enabling features like memory, processes, scheduled crons, and attachments.

- **Channel Adapter Event Mirroring:**  
  Follows strict ordering laws incorporating CAS-based mirror cursor updates before Slack/other provider posting, avoiding duplicates. The adapter converts OneCLI turn events into platform-native message blocks, using rich markdown and interactive connect cards when applicable.

- **Failure Mode Handling:**  
  Lifecycle failure codes enable the control plane and dashboard UIs to present friendly messages and perform self-healing actions such as silent restarts, backoffs, or user-directed fixes.

---

# References to Code and Tests for Further Detail

| Aspect                               | File & Lines                      |
|------------------------------------|---------------------------------|
| Failure Codes                      | `packages/agent-protocol/src/failure-codes.ts:1-62`  |
| Harness Interface types            | `packages/agent-protocol/src/harness.ts` (not shown excerpt but core) |
| Runner Wire Protocol schemas       | `packages/agent-protocol/src/runner-wire.ts:1-163`  |
| Channel Wire Protocol schemas      | `packages/agent-protocol/src/channel-wire.ts:1-168` |
| Supervisor main logic              | `apps/sandbox-supervisor/src/supervisor.ts:1-163`   |
| Channel Adapter mirror tests       | `apps/channel-adapter/src/mirror.test.ts:12-142`    |
| Channel Adapter Slack posts        | `apps/channel-adapter/src/slack/mirror-posts.ts:1-148` |
| Turn service and transcript folding| `packages/api/src/services/turn-service.ts:1-182`   |
| Transcript folding & reader logic  | `apps/web/src/lib/chat/transcript.ts:1-167`         |

---

This completes a detailed technical overview of the OneCLI `@onecli/agent-protocol` package, covering its harness interface, runner wire protocol, turn events, channel wire types, failure codes, and transport mechanisms. The package orchestrates a comprehensive protocol stack ensuring robust AI agent execution, event streaming, and platform integration.

**Sources:**  
[packages/agent-protocol/src/index.ts](),  
[packages/agent-protocol/src/failure-codes.ts](),  
[packages/agent-protocol/src/channel-wire.ts](),  
[packages/agent-protocol/src/runner-wire.ts](),  
[apps/sandbox-supervisor/src/supervisor.ts](),  
[apps/channel-adapter/src/mirror.test.ts](),  
[apps/channel-adapter/src/slack/mirror-posts.ts](),  
[packages/api/src/services/turn-service.ts](),  
[apps/web/src/lib/chat/transcript.ts]()

---

# Page: Channels (Slack Integration)

# Channels (Slack Integration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sandbox-supervisor/src/harness/jcode.tools.test.ts](apps/sandbox-supervisor/src/harness/jcode.tools.test.ts)
- [apps/sandbox-supervisor/src/harness/jcode.ts](apps/sandbox-supervisor/src/harness/jcode.ts)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.test.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-integration-card.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx)
- [docs/channels-slack.md](docs/channels-slack.md)
- [packages/api/src/services/channels/channel-ingestion-service.ts](packages/api/src/services/channels/channel-ingestion-service.ts)
- [packages/api/src/services/channels/channel-integration-service.ts](packages/api/src/services/channels/channel-integration-service.ts)
- [packages/api/src/services/channels/channels.pg.test.ts](packages/api/src/services/channels/channels.pg.test.ts)
- [packages/api/src/services/channels/providers/slack/dispatch.ts](packages/api/src/services/channels/providers/slack/dispatch.ts)
- [packages/api/src/services/channels/providers/slack/provider.ts](packages/api/src/services/channels/providers/slack/provider.ts)
- [packages/api/src/services/channels/providers/slack/reach-card.ts](packages/api/src/services/channels/providers/slack/reach-card.ts)
- [packages/api/src/services/channels/reach-facet-contract.test.ts](packages/api/src/services/channels/reach-facet-contract.test.ts)
- [packages/api/src/services/channels/turn-receipt-service.ts](packages/api/src/services/channels/turn-receipt-service.ts)
- [packages/api/src/services/channels/types.ts](packages/api/src/services/channels/types.ts)

</details>



The **Channels** subsystem provides a provider-neutral messaging channel abstraction that allows OneCLI agents to connect and interact with users on external chat platforms, with Slack as the initial implemented provider. The goal is to let agents be reached from chat platforms in a consistent and secure way, while allowing seamless appliance of policies, presence tracking, and integrations.

This page offers a high-level overview of the Channels architecture, its core concepts, and how it integrates Slack messaging surfaces. For detailed implementation information and operational guidance, see the linked child pages.

---

## Overview and Scope

OneCLI’s Channels form a critical messaging surface that exposes agent conversations through chat platforms such as Slack. Key points:

- Channels are provider-agnostic abstractions over message & invite ingress/egress, presence, and interaction.
- Slack is the first supported platform; more (e.g. Teams, WhatsApp) can be added by extending the provider registry.
- The Channels control plane manages integrations, ingestion doors, idempotency, security fences, and turn receipts.
- The Channel Adapter process handles real-time Slack Socket Mode transport with no database state, mirrors messages between Slack and the Control Plane, posts approval cards, and manages targets.
- Per-agent Slack app presences support attaching multiple bots for agent-specific identity and manage reach grants for spaces and external users.
- The Channels UI in the dashboard surfaces presence cards, reach cards, and org integration cards for configuration and monitoring.

This parent page introduces key concepts and links down to the detailed child pages:

- **Channels Control Plane (#12.1)** — Integrations, credential rotation, ingress doors, idempotency, security fences, and turn receipts.
- **Channel Adapter Daemon (#12.2)** — The stateless adapter daemon implementing Slack Socket Mode transport, mirroring logic, agent-target mapping, and approval card posting.
- **Agent Presence & Reach Grants (#12.3)** — Management of per-agent Slack presences, reach grants for spaces & users, and the dashboard UI components.

---

## Core Concepts

### Provider-Neutral Channel Registry

Channels define a union of supported messaging providers. The API and generic services rely on unions and contracts in the codebase that ensure a type-safe and provider-generic shape for channel-related entities such as:

- **ChannelProviderId:** String unions of known providers (currently "slack") [packages/api/src/services/channels/types.ts:5-50]()
- **ChannelTransport:** How inbound events reach the system, e.g. via webhooks ("events") or long-lived websocket clients ("socket").
- **Presence and App Modes:** Differentiate agent-flavor Slack apps from legacy plain bots, with immutable app flavors.
- **Turn Receipts:** Tracking and attaching "seen" marks and session-based indicators on agent turns.

These abstractions ensure new providers can be added while sharing shared infrastructure and client-side API shapes.

---

### Messaging Path: Natural Language ↔ OneCLI Code Entities

The core flow involves converting user messages on Slack into OneCLI turns and routing agent answers back with thread and session context preserved.

```mermaid
graph TD
  subgraph "Slack Chat Platform"
    slackUser["Slack User"]
    slackBot["Slack Bot User"]
  end
  subgraph "apps/channel-adapter"
    slackClient["slack/client.ts"]
    slackReceiver["slack/receiver.ts"]
    mirror["mirror.ts"]
    cpClient["control-plane.ts"]
  end
  subgraph "Control Plane / Sandbox"
    apiRoutes["/v1/agents/:id/work"]
    sandboxSupervisor["Sandbox Supervisor"]
  end
  
  slackUser -->|Events / Socket Events| slackReceiver
  slackReceiver -->|AdapterWorkItem| cpClient
  cpClient -->|HTTP POST| apiRoutes
  apiRoutes --> sandboxSupervisor
  sandboxSupervisor -->|Turn Result| apiRoutes
  apiRoutes -->|Poll| cpClient
  cpClient --> mirror
  mirror -->|postMessage / postBlocks| slackClient
  slackClient --> slackBot
  slackBot --> slackUser
```

This flow is implemented by the Channel Adapter's database-less process listening on Slack events (via Socket Mode or Events API) and posting messages back through Slack APIs, while relaying events and approvals via the Control Plane's API and using model abstractions for turns, conversations, and attachments.

Sources:  
- `apps/channel-adapter/src/mirror.ts` [1-50]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [8-142]()  
- `apps/channel-adapter/src/slack/client.ts` [1-20]()  

---

### Channels Control Plane (#12.1)

The Channels control plane implements the business logic and persistent state for channel integrations:

- Manages Slack Org Integrations and credentials with rotate-on-use logic to avoid stale tokens.
- Idempotency in ingestion doors by storing event IDs and preventing duplicate processing for events retried by Slack.
- Security fences to enforce org membership and agent-level access to messages.
- Processing of inbound messages (DMs, group messages, invites) and mapping external users to OneCLI users via linked identities.
- Per-turn receipts to signal "seen" status through emoji reactions or thread work-status.

This area is where authorized ingress of external chat events gets validated, turned into OneCLI turns, and connected to agent conversations.

For details, see [Channels Control Plane](#12.1).

Sources:  
- `packages/api/src/services/channels/channel-ingestion-service.ts` [1-183]()  
- `packages/api/src/services/channels/types.ts` [1-176]()  
- `packages/api/src/services/channels/channels.pg.test.ts` [1-176]()  

---

### Channel Adapter Daemon (#12.2)

The Channel Adapter is a process running independently from the API server:

- Implements Slack Socket Mode transport for real-time event streaming without exposing public endpoints.
- Maintains no database state; all persistent state lives in the Control Plane.
- Polls the Control Plane for work items such as mirrored posts or approval card actions.
- Manages "Mirror Posts" that relay messages between Slack and the OneCLI conversation plane, guaranteeing at-most-once delivery using CAS cursors.
- Renders Slack Block Kit-based approval cards to grant human-in-the-loop decisions on privileged actions.
- Supports posting connection cards and other interactive components.

This daemon acts as a real-time bridge between Slack's event stream and the OneCLI API.

For details, see [Channel Adapter Daemon](#12.2).

Sources:  
- `apps/channel-adapter/src/mirror.ts` [15-118]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [1-165]()  

---

### Agent Presence & Reach Grants (#12.3)

Channels track per-agent presences on Slack, enabling flexible, fine-grained reach policies and multi-app management:

- Each Slack bot user attached to an agent creates an **AgentChannel presence**, holding transport mode, credentials, and app mode.
- **Reach Grants:** Sponsors or owners control which external users or spaces can reach an agent, through owner-DM approval cards.
- The `reach-card.ts` defines Slack Block Kit cards for granting or denying agent access to external users or group threads.
- Presence statuses track readiness and health (`pending_setup`, `active`, `disabled`, `needs_attention`).
- The dashboard surfaces presence lists, attachment flows, and integration health through UI components.

This model improves security and configurability of agent accessibility to Slack users.

For details, see [Agent Presence & Reach Grants](#12.3).

Sources:  
- `packages/api/src/services/channels/providers/slack/reach-card.ts` [1-185]()  
- `apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx` [1-199]()  

---

## Slack Integration Highlights

- **Credential Management and Rotation:** Slack refresh tokens are stored and rotated with safeguards against dead or stale tokens. Paste errors are actively detected and advised upon [packages/api/src/services/channels/providers/slack/provider.ts:150-179]().
- **Inbound Event Dispatch:** The Slack provider decodes and interprets inbound events uniformly for both webhooks and socket modes, applying fences and ensuring bots don't reply to themselves [packages/api/src/services/channels/providers/slack/dispatch.ts:30-122]().
- **Approval and Reach Cards:** Rendered as Slack Block Kit messages with contextual buttons enabling interactive approvals; guarded to neutralize user input for security [packages/api/src/services/channels/providers/slack/reach-card.ts:30-185]().

---

## Summary Diagram: Channel Flow and Key Code Entities

```mermaid
graph LR
  subgraph Slack Platform
    SlackUser["User"]
    SlackBot["Bot User"]
  end

  subgraph Channel Adapter (db-less)
    SlackReceiver["slack/receiver.ts"]
    CPClient["control-plane.ts"]
    Mirror["mirror.ts"]
    SlackClient["slack/client.ts"]
    ApprovalCards["Approval Cards (slack/mirror-posts.ts)"]
  end

  subgraph Control Plane API (packages/api)
    ChannelIntegrationService["channel-integration-service.ts"]
    ChannelIngestionService["channel-ingestion-service.ts"]
    TurnReceiptService["turn-receipt-service.ts"]
    SlackProvider["providers/slack/provider.ts"]
    SlackDispatch["providers/slack/dispatch.ts"]
    ReachCard["providers/slack/reach-card.ts"]
  end

  SlackUser -->|Events| SlackReceiver
  SlackReceiver --> CPClient
  CPClient -->|POST /v1/agents/:id/work| ChannelIngestionService
  ChannelIngestionService --> TurnReceiptService
  ChannelIngestionService --> SlackProvider
  SlackProvider --> SlackDispatch
  SlackDispatch --> ChannelIngestionService
  CPClient --> Mirror
  Mirror --> SlackClient
  SlackClient --> SlackBot
  ApprovalCards --> SlackClient
  ReachCard --> ChannelIntegrationService
  ReachCard --> TurnReceiptService
```

---

## Conclusion

The Channels subsystem enables real-time, secure, and provider-neutral messaging so that AI agents are accessible over Slack and other platforms in the future. The split between the Control Plane managing persistence and security, and the lightweight stateless Channel Adapter handling real-time event transport and interactive messaging, ensures scalability and flexibility. The detailed mechanics of credential rotation, fences, reach grants, and UI cards are covered fully in the child pages.

---

## See Also

- [Channels Control Plane](#12.1) — Detailed integration lifecycle, credentials, ingress doors, idempotency, and turn receipts.
- [Channel Adapter Daemon](#12.2) — Socket Mode transport, mirroring system, approval cards, and real-time message delivery.
- [Agent Presence & Reach Grants](#12.3) — Slack app presence management, reach grants, and dashboard UI components.

---

Sources:  
- `packages/api/src/services/channels/channels.pg.test.ts` [1-176]()  
- `packages/api/src/services/channels/types.ts` [1-176]()  
- `packages/api/src/services/channels/channel-ingestion-service.ts` [1-183]()  
- `packages/api/src/services/channels/providers/slack/provider.ts` [1-179]()  
- `packages/api/src/services/channels/providers/slack/dispatch.ts` [1-174]()  
- `packages/api/src/services/channels/turn-receipt-service.ts` [1-150]()  
- `packages/api/src/services/channels/providers/slack/reach-card.ts` [1-185]()  
- `apps/channel-adapter/src/mirror.ts` [1-118]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [8-142]()  
- `apps/channel-adapter/src/slack/mirror-posts.ts` [128-142]()  
- `apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.test.tsx` [1-199]()

---

# Page: Channels Control Plane

# Channels Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/adapter.ts](apps/channel-adapter/src/adapter.ts)
- [apps/channel-adapter/src/control-plane.ts](apps/channel-adapter/src/control-plane.ts)
- [packages/api/src/routes/channel-inbound-slack.ts](packages/api/src/routes/channel-inbound-slack.ts)
- [packages/api/src/services/channels/channel-ingestion-service.ts](packages/api/src/services/channels/channel-ingestion-service.ts)
- [packages/api/src/services/channels/channels.pg.test.ts](packages/api/src/services/channels/channels.pg.test.ts)
- [packages/api/src/services/channels/providers/slack/dispatch.ts](packages/api/src/services/channels/providers/slack/dispatch.ts)
- [packages/api/src/services/channels/providers/slack/interpret.test.ts](packages/api/src/services/channels/providers/slack/interpret.test.ts)
- [packages/api/src/services/channels/providers/slack/interpret.ts](packages/api/src/services/channels/providers/slack/interpret.ts)
- [packages/api/src/services/channels/providers/slack/manifest.ts](packages/api/src/services/channels/providers/slack/manifest.ts)
- [packages/api/src/services/channels/providers/slack/provider.ts](packages/api/src/services/channels/providers/slack/provider.ts)
- [packages/api/src/services/channels/providers/slack/reach-card.ts](packages/api/src/services/channels/providers/slack/reach-card.ts)
- [packages/api/src/services/channels/reach-facet-contract.test.ts](packages/api/src/services/channels/reach-facet-contract.test.ts)
- [packages/api/src/services/channels/turn-receipt-service.ts](packages/api/src/services/channels/turn-receipt-service.ts)
- [packages/api/src/services/channels/types.ts](packages/api/src/services/channels/types.ts)

</details>



This page documents the **Channels Control Plane** of OneCLI, focused on the management and implementation of provider-neutral external messaging channels (particularly Slack). It covers the lifecycle and rotation of integration credentials, ingestion doors for direct messages, group messages, and invites, idempotency handling, security fences, and the mechanism of turn receipts as seen from the control plane.

---

## Overview and Purpose

The Channels Control Plane is the server-side core for managing third-party chat integrations supporting AI agents in OneCLI. Its main responsibilities are:

- Handling the integrations and credentials, including **rotate-on-use** semantics for credentials to minimize credential exposure.
- Receiving and ingesting inbound events via **ingestion doors** for personal direct messages (DMs), group messages, and invite notifications.
- Enforcing **idempotency** to avoid message replay duplication.
- Holding **security fences** that restrict access based on organizational membership and workspace roles.
- Managing **turn receipts** for AI agent interaction acknowledgement via reactions or thread status indicators.

The control plane accepts channel events from multiple transport modes (e.g., Slack events via HTTP or socket mode), normalizes them, and enforces policy before creating conversation turns for agents. It also handles the approval and reach granting flows that gate human interaction controls on agents inside these channels.

The design is provider-neutral: Slack is implemented first but the control plane exposes operations through generic abstractions used by any messaging platform integration.

Sources: [packages/api/src/services/channels/channel-ingestion-service.ts:1-183](), [packages/api/src/services/channels/providers/slack/provider.ts:1-179](), [packages/api/src/services/channels/providers/slack/dispatch.ts:1-174]().

---

## 1. Integrations and Credentials: Rotate-on-Use

OneCLI requires persistent credentials for each org's channel integration that authorize outbound requests on behalf of an agent. The credentials are not static but must be **rotated on use** to ensure freshness and security.

- The process involves storing OAuth tokens or API tokens for the integration provider (e.g., a Slack OAuth refresh token) under the organizational context.
- The rotation logic detects tokens nearing expiry (or whose lifespan is close to a critical cliff) and proactively requests fresh tokens from the provider's API.
- Dead credentials (such as revoked or invalid tokens) trigger a failure response requiring user action to re-paste or reconnect.
- The OAuth flow and rotation are encapsulated in provider-specific modules, e.g., the Slack provider integrates tightly with Slack's concepts of access and refresh tokens and error codes to manage rotation and detect unusable credentials.

Each integration credential is associated with a **tenant** identity (e.g., a Slack workspace) and maintains a `credentialsJson` string that the control plane decrypts and uses for API calls. Rotation updates the persisted `credentialsJson` atomically while verifying that tenants are not silently re-bound.

### Key Class and Function

- **`slackProvider.connectIntegration(rawCredential)`** validates, parses, and refreshes Slack OAuth credentials, guarding against common mistakes such as pasting an access token instead of a refresh token, and handles rotation errors with precise retry or failure responses.

- The `rotateConfigToken` API is invoked internally to refresh tokens safely and minimize race conditions.

Sources: [packages/api/src/services/channels/providers/slack/provider.ts:164-179](), [packages/api/src/services/channels/providers/slack/provider.ts:33-66](), [packages/api/src/services/channels/channels.pg.test.ts:15-61]()

---

## 2. Ingestion Doors: DMs, Group Messages, and Invites

**Ingestion doors** are the entry points where provider-generated events—representing chat interactions—arrive to OneCLI for processing into conversation turns and agent actions. The control plane exposes these doors to receive:

- Direct message events (DMs), which map to personal conversations.
- Group message events with mentions or replies inside shared channels.
- Group invites, e.g., when the bot is added to a channel.
- Leave notifications when the bot is removed.

The ingestion path obeys two crucial invariants:

### Idempotency

- Each event carries an **event ID**.
- The ingestion door applies an **insert-first deduplication** strategy to prevent replay duplicates. It attempts to insert an `channel_ingested_events` record keyed by the event ID. If a **unique constraint violation** occurs (Postgres error code `P2002`), it means the event was seen before, signaling a duplicate with no side effects.
- Insert-first means that a crash between the insert and subsequent turn creation may lose the message, but this tradeoff avoids generating duplicate agent turns or responses on redelivery.

### Security Fence

- Events coming from the provider carry external user and thread identities.
- The control plane maps the provider identities to internal **OneCLI users** via `ChannelUserLink` or verified email associations.
- Only active org members with the proper Team/Workspace RBAC access are allowed.
- Suspended or non-member users are refused.
- Agent-authored messages (i.e., bot's own messages) are rejected at the door.

### Flow Description

1. **Event Classification**: The incoming raw event is interpreted (via `interpretSlackEvent`) to resolve its type and routing door (direct, group, invite, or ignore).

2. **Authorization**: Internal authorization checks link the provider user ID to a platform user and confirm access.

3. **Deduplication**: The event is recorded once by event ID; duplicates are short-circuited.

4. **Turn Creation**: The ingestion door creates a conversation turn with the relevant conversation ID and associated data, or declines with appropriate refusal.

5. **Follow-Up Handling**: Mid-turn follow-up messages are accepted but handled differently in the session.

### Key Functions

- `dispatchSlackEvent(input)` handles raw Slack events, routes them to appropriate ingestion services (`ingestDirectMessage`, `ingestGroupMessage`, `ingestGroupInvite`, or `ingestGroupLeave`), and attaches turn receipts post-acceptance.

- `recordEventOnce(agentChannelId, eventId)` implements the deduplication strategy.

- `authorizeChannelUser(...)` maps provider users onto authorized internal users with active workspace membership.

Sources: [packages/api/src/services/channels/providers/slack/dispatch.ts:33-122](), [packages/api/src/services/channels/channel-ingestion-service.ts:38-183](), [packages/api/src/services/channels/providers/slack/interpret.ts:1-179]()

---

## 3. Security Fences and Authorization

The Channels Control Plane ensures tight fences around who can interact with agents via channels:

- **Org Membership Fence**: Only users who are active members of the organization owning the channel integration or workspace can participate. Suspended members or outsiders are refused.

- **Workspace RBAC Fence**: Access to conversations is gated by workspace roles and access bindings. This is especially important in RBAC-enabled deployments.

- **Agent Echo Guard**: Messages believed to be authored by the agent's own bot user (including bot-authored DMs or messages) are rejected to prevent infinite loops ("echoes").

- **Guest Speaker Resolution**: In group conversation contexts, external users can be resolved as guests or permanent members; permissions are enforced accordingly.

These checks are interwoven in the ingestion doors:

- The classification step (in `interpretSlackEvent`) rejects bot messages and unaddressed bot posts.

- The ingestion service’s `authorizeChannelUser` resolves and gates user access.

Sources: [packages/api/src/services/channels/channel-ingestion-service.ts:161-183](), [packages/api/src/services/channels/providers/slack/interpret.test.ts:37-134](), [packages/api/src/services/channels/providers/slack/interpret.ts:6-46]()

---

## 4. Turn Receipts: Seen Marks and Agent Working Status

After an inbound event successfully creates a conversation turn, the control plane creates **turn receipts** to acknowledge that the agent has seen or is processing the message. These receipts serve two interactive and UI roles:

- **Reaction Receipt**: An AI-chosen emoji (e.g., a "seen" reaction) on the triggering message in the channel, signaling acknowledgment.

- **Session Receipt (Thread Work Status)**: For agent-flavor presences in group threads, the native platform session indicator ("<agent> is working…") is set on the thread, providing a live status indicator visible in the UI.

### Receipt Lifecycle

- Receipts are persisted in a dedicated ledger table linked to agent presences and turns.

- Receipt setting is asynchronous and detached from the ingestion path to avoid delaying acknowledgments.

- Detachment introduces a race condition: the receipt might set after the turn finishes. To recover, logic exists to clear the receipt if the turn has already completed.

### Provider-Specific Behavior

- Slack supports native thread work status for agent-flavored presences and fallback reaction emoji for others.

- For unthreaded direct messages, the agent can post a narration card describing the working status in-line.

### Key Function

- `attachTurnReceipt(input)` decrypts presence credentials, chooses the best receipt mechanism, and posts the relevant status or reaction. It retries on failures and falls back gracefully.

- `receiptForAcceptedTurn` invokes the attach or move receipt logic after event ingestion, deciding whether to update or move the acknowledgment based on the kind of turn created.

Sources: [packages/api/src/services/channels/turn-receipt-service.ts:1-150](), [packages/api/src/services/channels/providers/slack/dispatch.ts:133-174]()

---

## 5. Data Flow Summary

### Mermaid Diagram: Channel Event Processing Data Flow

```mermaid
sequenceDiagram
  participant Provider as Messaging Provider (e.g. Slack)
  participant Adapter as Channel Adapter (socket/events)
  participant ControlPlane as Channels Control Plane (API Server)
  participant DB as Postgres DB
  participant Agent as AI Agent Execution Plane

  Provider->>Adapter: Push event (DM, group message, invite)
  Adapter->>ControlPlane: ingest(presenceId, eventId, rawEvent)
  ControlPlane->>ControlPlane: interpretSlackEvent(rawEvent) => DoorCall
  ControlPlane->>DB: recordEventOnce(presenceId, eventId)
  alt Already recorded?
    DB-->>ControlPlane: Duplicate error (P2002)
    ControlPlane-->>Adapter: outcome="duplicate"
  else
    ControlPlane->>DB: authorizeChannelUser(...)
    alt User authorized?
      ControlPlane->>DB: createTurn(...)
      ControlPlane-->>Adapter: outcome="turn" + turn info
      ControlPlane->>ControlPlane: attachTurnReceipt(...)
    else
      ControlPlane-->>Adapter: outcome="refused" + message
    end
  end
  Agent->>ControlPlane: Reacts to turns; posts answers via Mirror Pass
  ControlPlane->>Provider: Post reactions/working status (turn receipts)
```

This diagram illustrates the flow of events from the messaging provider through the adapter, control plane ingestion doors, deduplication, authorization, turn creation, and receipt posting, culminating in agent responses.

Sources: [packages/api/src/services/channels/providers/slack/dispatch.ts:20-122](), [packages/api/src/services/channels/channel-ingestion-service.ts:23-183](), [packages/api/src/services/channels/turn-receipt-service.ts:11-150]()

---

## 6. Key Classes, Types, and Services in the Codebase

| Component                               | Description                                                                                      | Location                                      |
|---------------------------------------|------------------------------------------------------------------------------------------------|-----------------------------------------------|
| `ChannelProvider`                     | Interface describing provider adapter implementations, such as Slack                         | `packages/api/src/services/channels/types.ts` |
| `slackProvider`                       | Slack channel provider implementing channel-provider interface, incl. dispatch, rotation     | `packages/api/src/services/channels/providers/slack/provider.ts` |
| `dispatchSlackEvent`                  | Entry point function that maps raw Slack events to ingestion door calls                        | `packages/api/src/services/channels/providers/slack/dispatch.ts` |
| `interpretSlackEvent`                 | Transforms raw Slack events into typed door calls, implementing the echo guard                 | `packages/api/src/services/channels/providers/slack/interpret.ts`  |
| `authorizeChannelUser`                | Maps external user IDs to internal user IDs and enforces membership/access fences             | `packages/api/src/services/channels/channel-ingestion-service.ts` |
| `recordEventOnce`                     | Deduplicates inbound events by inserting event ID on first sight                               | `packages/api/src/services/channels/channel-ingestion-service.ts` |
| `attachTurnReceipt`                   | Posts seen reaction or session status after turn creation, handling race conditions           | `packages/api/src/services/channels/turn-receipt-service.ts`       |
| `ControlPlaneClient`                  | Typed HTTP client abstraction used by external adapter daemons to communicate with control plane | `apps/channel-adapter/src/control-plane.ts`                        |
| `createAdapter`                      | The orchestrator in the channel-adapter app, managing provider connections and event pumping   | `apps/channel-adapter/src/adapter.ts`                            |

Sources: Combined from all main files listed above.

---

## 7. Provider Neutrality and Extensibility

The control plane is designed to be **provider-neutral**:

- The central channel services use abstractions like `ChannelProviderId`, `ChannelTransport`, and generic ingestion outcomes.

- Slack is implemented first as the canonical example, with provider-specific code contained within its subdirectory (`providers/slack`).

- Future providers (e.g., WhatsApp, Teams) can implement the `ChannelProvider` interface following Slack’s pattern.

- The **reach facet contract** ensures the access and approval cards can be provider-agnostic (tested by a fictional non-Slack provider implementation).

### Mermaid Diagram: Natural Language to Code Entities for Provider Neutrality

```mermaid
graph TD

  NL1["Messaging Provider (Provider Neutral)"] -->|implements| CP1[ChannelProvider Interface]
  CP1 -->|example| SL[slackProvider]
  CP1 -->|submodule| reachFacet[reach facet (reach-card.ts)]
  CP1 -->|submodule| dispatchFacet[dispatchInbound (dispatch.ts)]
  CP1 -->|submodule| actionApprovalFacet[actionApprovalCard (action-approval-card.ts)]
  CP1 -->|Hooks into| ingestionService[channel-ingestion-service.ts]
  ingestionService -->|calls| authorizeUser[authorizeChannelUser function]
  ingestionService -->|calls| createTurnService[turn-service.ts]
  ingestionService -->|calls| attachmentsService[attachment-service.ts]
  ingestionService -->|communicates with| DB[Postgres Database]

  style CP1 fill:#eee,stroke:#333,stroke-width:2px
  style SL fill:#ddd,stroke:#333,stroke-width:1px
  style ingestionService fill:#eee,stroke:#333,stroke-width:2px
```

Sources: [packages/api/src/services/channels/types.ts:1-176](), [packages/api/src/services/channels/reach-facet-contract.test.ts](), [packages/api/src/services/channels/providers/slack/reach-card.ts]()

---

## 8. Idempotency and Security Fence Enforcement Logic

### Idempotency
- Implements insert-first deduplication of events in `channel_ingested_events` table.
- Unique constraint violation errors are captured to detect duplicates.
- Pruning of old ingested events happens asynchronously after insert to keep table size manageable.

### Security Fences
- Agent's own messages are dismissed in `interpretSlackEvent` with echo-guard guards.
- Members' active workspace access checked via `canAccessWorkspaceAsUser`.
- Suspended or non-members refused.
- Access is realized via `authorizeChannelUser` mapping channel externalUserId to internal userId guarded by membership and workspace access predicates.

This tight integration between event deduplication, authorization, and turn ingestion ensures the system performs reliably and denies unauthorized or echo events effectively.

Sources: [packages/api/src/services/channels/channel-ingestion-service.ts:30-179](), [packages/api/src/services/channels/providers/slack/interpret.ts:1-179](), [packages/api/src/services/channels/providers/slack/interpret.test.ts:1-134]()

---

## 9. Turn Receipts and Completion Progress Tracking

Turn receipts provide the signaling to channel users that their message has been seen and is being processed:

- **AttachReceiptInput** defines inputs including presenceId, turnId, channel and message timestamp, thread identifiers, and text content.

- Receipt implementation distinguishes whether the presence "appMode" is `agent` (enabling native work status) or `regular` (emoji reactions).

- The receipt logic attempts to call `setThreadWorkStatus` on the provider for agent-mode presences with threading established.

- If unavailable or for unthreaded DMs, it falls back to posting reaction emoji or narration cards inline.

- Turn receipts are **restart-safe** and **best-effort** without affecting primary message turn ingestion.

- Self-clearing on turn completion prevents stale "working" signals.

Sources: [packages/api/src/services/channels/turn-receipt-service.ts:1-150]()

---

# Summary

The Channels Control Plane implementation in OneCLI arranges a highly robust, secure, and provider-neutral framework that ingests messaging platform events, ensures strict authorization with organizational context, deduplicates repeated events by design, supports selective credential rotation, and provides rich user feedback through agent turn receipts. This foundation allows OneCLI to safely and efficiently operate AI agents inside 3rd-party chat platforms like Slack, with planned extensibility for future providers.

---

# References

- Main integration logic and credential rotation: `packages/api/src/services/channels/providers/slack/provider.ts`
- Event dispatch and ingestion doors: `packages/api/src/services/channels/providers/slack/dispatch.ts` and `channel-ingestion-service.ts`
- Turn receipts management: `turn-receipt-service.ts`
- Provider-neutral channel types: `types.ts`
- Adapter control plane client: `apps/channel-adapter/src/control-plane.ts`
- Adapter runtime orchestrator: `apps/channel-adapter/src/adapter.ts`
- Unit tests and fixtures ensuring correctness of fences and idempotency: `channels.pg.test.ts`

---

# Appendix: Channel Event Processing In OneCLI

```mermaid
graph TD

  Slack("Slack Messaging Provider") -->|HTTP & Socket| AdapterSocket("Channel Adapter\n(socket mode)")
  Slack -->|HTTP Webhooks| AdapterEvents("Channel Adapter\n(events mode)")

  AdapterSocket -->|Ingest Event| CPIngest["Channels Control Plane\nIngestion Doors"]
  AdapterEvents -->|Ingest Event| CPIngest

  CPIngest --> |Deduplicate, Authorize| DB["Postgres DB\n(channel_ingested_events,\nagent_channels, users, turns)"]
  CPIngest --> |Create Turn| CPTurn["Turn Service"]
  CPIngest --> |Attach Receipt| CPReceipt["Turn Receipt Service"]

  CPEval["Control Plane\nAuthorization & Fences"] -.-> DB
  CPReceipt -->|Update Reaction/Status| Slack

  Note[Note: The agent execution plane responds to new turns asynchronously, posting replies back to Slack through the adapter mirror pass.]

```

This diagram bridges the natural flow of data from Slack through OneCLI components, emphasizing the role of the Channels Control Plane services managing ingestion, authorization, and receipts.

---

**End of Channels Control Plane (12.1) documentation.**

---

# Page: Channel Adapter Daemon

# Channel Adapter Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/mirror.test.ts](apps/channel-adapter/src/mirror.test.ts)
- [apps/channel-adapter/src/providers.ts](apps/channel-adapter/src/providers.ts)
- [apps/channel-adapter/src/slack/adapter-provider.test.ts](apps/channel-adapter/src/slack/adapter-provider.test.ts)
- [apps/channel-adapter/src/slack/adapter-provider.ts](apps/channel-adapter/src/slack/adapter-provider.ts)
- [apps/channel-adapter/src/slack/mirror-posts.test.ts](apps/channel-adapter/src/slack/mirror-posts.test.ts)
- [apps/channel-adapter/src/targets.test.ts](apps/channel-adapter/src/targets.test.ts)
- [apps/channel-adapter/src/targets.ts](apps/channel-adapter/src/targets.ts)
- [apps/channel-adapter/src/test/fakes.ts](apps/channel-adapter/src/test/fakes.ts)
- [apps/gateway-e2e/tests/stripe-governance.test.ts](apps/gateway-e2e/tests/stripe-governance.test.ts)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/activity-line.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/activity-line.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/lib/chat/live-replay.test.ts](apps/web/src/lib/chat/live-replay.test.ts)
- [apps/web/src/lib/chat/transcript.test.ts](apps/web/src/lib/chat/transcript.test.ts)
- [apps/web/src/lib/chat/transcript.ts](apps/web/src/lib/chat/transcript.ts)
- [packages/agent-protocol/package.json](packages/agent-protocol/package.json)
- [packages/agent-protocol/src/channel-wire.ts](packages/agent-protocol/src/channel-wire.ts)
- [packages/agent-protocol/src/index.ts](packages/agent-protocol/src/index.ts)
- [packages/api/src/services/channels/channel-adapter-service.ts](packages/api/src/services/channels/channel-adapter-service.ts)
- [packages/api/src/services/channels/providers/slack/session-root.test.ts](packages/api/src/services/channels/providers/slack/session-root.test.ts)
- [packages/api/src/services/turn-service.ts](packages/api/src/services/turn-service.ts)

</details>



The **Channel Adapter Daemon** is a critical component within OneCLI's hosted agent infrastructure that performs real-time bridging between messaging platforms (currently Slack via Socket Mode) and the control-plane API. It operates without a database, maintaining state via leases and a controlled config feed from the control plane. Its primary responsibilities include:

- Maintaining a live connection to Slack’s Socket Mode transport.
- Polling the API control-plane client for assigned presences and associated work items.
- Posting mirrored conversation turns and follow-ups from the control plane back into Slack.
- Managing reply targets for answers and approval cards in threads and direct messages.
- Handling control-plane oriented events such as presence leases and agent approvals.
- Ensuring at-most-once posting semantics via leasing and cursor compare-and-swap (CAS) guarantees.

This page dives into the implementation details, data flow, key abstractions, and event handling mechanisms making up the channel-adapter process.

---

## 1. Design Overview

The channel-adapter daemon is stateless in terms of persistent storage; it relies on a *control-plane client* (a dedicated HTTP client to the OneCLI API server) for configuration and event work batches. It combines this with a persistent Slack Socket Mode connection for real-time message ingestion and reply posting.

The key roles are:

- **Slack Socket Mode Transport**: Maintains a WebSocket connection with Slack's Socket Mode endpoint to receive incoming events (e.g. user messages, app mentions).
- **Control-Plane Client**: Subscribes to a control-plane config feed delivering *presences* (agent Slack identities and conversation links) and work items (conversation turns needing posting).
- **Mirror Posts**: After verifying ownership of presence leases, the daemon reflects conversation turn completions (answers) back into Slack, maintaining continuity and at-most-once posting.
- **Targets and Reply Addressing**: Uses a shared linking scheme to resolve appropriate Slack threading and channels for mirrored replies.
- **Approval Cards**: Manages the posting and updating of interactive approval cards in Slack channels to facilitate human-in-the-loop governance.

### Core Challenges Addressed

- **Database-Less State Management**: All adapter lifecycle state (such as presence ownership and cursor positions) is managed in the control plane DB and synchronized over HTTP. This avoids the complexity of local persistent databases.
- **Lease-based Sharding**: Presence ownership is granted via leases assigned to adapter instances, allowing multiple adapters to distribute load safely without conflicting posts.
- **Idempotency & Ordering**: Compare-and-swap semantics for cursor advancement ensure exactly-once mirror behavior even with adapter restarts or race conditions.
- **Threaded Reply Targeting**: Replies are carefully addressed considering Slack's thread structure, ensuring that threaded questions are answered in the correct Slack thread, and direct messages without threads are handled gracefully.

---

## 2. Key Components and Data Flow

### 2.1 Control-Plane Service API

The core server-side service supporting the channel adapter lives in the file `packages/api/src/services/channels/channel-adapter-service.ts`. It exposes operations for:

- **Adapter Registration**: Secure registration with support for legacy token anchors and per-instance minted tokens using a randomized `cha_` prefixed token.
- **Heartbeat and Liveness Tracking**: Updates liveness timestamps and prunes stale adapter instances.
- **Presence Lease Ownership**: Assigns presence leases to adapter instances to partition presence management.
- **Config Feed**: Provides the live visibility of presences and links owned by the adapter, including the list of conversation links and mirror cursors.
- **Batched Work Poll**: Serves batches of finished conversation turns that require posting into Slack, respecting presence leases.
- **Approval Card Management**: Partial support for approval card states and event handling (details elsewhere).

The service centers on raw SQL queries and transactions to avoid Prisma auto-updates that could interfere with etag and lease timestamp stability, ensuring stable cache/eTag-driven efficiency on the client side [packages/api/src/services/channels/channel-adapter-service.ts:1-182]().

---

### 2.2 Adapter Wire Protocol

The channel adapter's API contract with the control plane is defined in `packages/agent-protocol/src/channel-wire.ts`. This module:

- Defines Zod-validated JSON schemas for all HTTP request and response payloads.
- Covers registration request/response, config feed response, and presence shapes.
- Defines the **work items** (conversation turns) that the adapter receives in batch polls.
- Each **AdapterWorkItem** bundles a turn with conversation/link metadata and optional follow-ups.
- Mirrors the at-most-once semantics through cursor values (knownCursor, mirrorCursor).
- Defines per-turn fields for source thread IDs, timestamps, error codes, and user attribution.

The typed wire contract provides the shape of the *config* and *work response* feeds which drive the adapter process [packages/agent-protocol/src/channel-wire.ts:1-168]().

---

### 2.3 Slack Mirror Posts and Reply Targets

The adapter reflects completed conversation turns back into Slack using the **mirror posts** mechanism from the `/mirror` module. The function `mirrorFinishedTurn` orchestrates query of the conversation transcript from the control plane and posts answer messages and follow-ups into Slack via the Slack API [apps/channel-adapter/src/mirror.test.ts:1-192](), [apps/channel-adapter/src/mirror.ts (not shown)]().

Reply targets for posting messages in Slack are computed using the rule set in `apps/channel-adapter/src/targets.ts`:

- Replies in **direct (DM) conversations** use the channel ID, and optionally a thread timestamp if the turn has a `sourceThreadId`.
- Replies in **group** conversations decode the external thread ID (composed as `<channel>:<threadRootTs>`) to get channel and threadTs.
- The adapter ensures it always posts to the *correct Slack thread* for the conversation and turn, avoiding misplaced answers or thread confusion.

The `replyTargetForTurn` and `replyTargetForLink` functions encapsulate the addressing logic shared by mirrored replies and approval cards [apps/channel-adapter/src/targets.ts:1-56]().

---

### 2.4 Slack Session Root and Ingestion Doors

The Slack event model uses a concept called the **session root** to scope conversations to a Slack thread timestamp (`thread_ts`). The adapter implements:

- Logic to key direct messages (DMs) sessions by the user's own message timestamp to work around Slack's requirement for threads in session state.
- Logic to key group conversations by the thread root timestamp, enabling agents to answer in the correct thread.
- Special cases for threaded DMs that have explicit thread roots and therefore can display Slack's native typing indicators.

The dispatch and ingestion code for Slack events confirm the session root to handle receipts and loading states consistently, preserving user experience on uploads/agent typing indicators [packages/api/src/services/channels/providers/slack/session-root.test.ts:1-188]().

---

### 2.5 Mirror Posting Guarantees

The mirroring process employs strong ordering:

- The adapter advances the mirror cursor in the control plane BEFORE posting to Slack.
- If this **compare-and-swap (CAS)** on the cursor fails, the adapter skips posting, avoiding duplicate posts from overlapping adapter instances or reboots.
- This guarantees at-most-once posting semantics at the cost of a potential missed mirror post in the event of a crash right after cursor update—an acceptable tradeoff (prefer no duplicates over missed messages).
- Tests validate posting order and CAS behavior [apps/channel-adapter/src/mirror.test.ts:20-142]().

---

## 3. Class and Function Summary

| Class/Function           | Description                                                                                     | File/Lines                   |
|-------------------------|-------------------------------------------------------------------------------------------------|------------------------------|
| `registerAdapter`       | Registers the adapter with control plane; supports legacy and per-instance minting tokens.       | `channel-adapter-service.ts:68-150` |
| `heartbeatAdapter`      | Updates adapter lastSeenAt timestamp for liveness monitoring.                                   | `channel-adapter-service.ts:152-157` |
| `adapterConfigResponseSchema` | Zod schema defining config feed shape including presences and links.                            | `channel-wire.ts:87-90`       |
| `AdapterWorkItem`       | Interface representing a conversation turn and metadata to process and mirror.                   | `channel-wire.ts:123-158`     |
| `mirrorFinishedTurn`    | Function that polls transcript, processes turn events, and posts mirrored messages to Slack.    | `mirror.ts` (tested via `mirror.test.ts`) |
| `replyTargetForLink`    | Computes Slack reply address (channel and threadTs) for a conversation link.                     | `targets.ts:27-29`            |
| `replyTargetForTurn`    | Computes Slack reply target for a turn, narrowing the link address by source threadId if set.    | `targets.ts:46-56`            |
| `foldTranscript`        | Client-side fold over transcript events to render turn answers, live tails, activities, tools.  | `apps/web/src/lib/chat/transcript.ts:105-184` |
| `originLabel`           | Maps message source keys (e.g. "slack") to user-friendly display labels for UI components.       | `apps/web/src/app/(dashboard)/w/.../turn-block.tsx:61-62` |

---

## 4. Technical Data Flow Diagram

### Natural Language to Code Entity Mapping: Components and Contracts

```mermaid
graph TD
  A["Slack Socket Mode Transport"] -->|Events (message, app_mention)| B["Slack Event Dispatcher"]
  B -->|Ingest messages| C["Channel Ingestion Service"]
  C -->|Process messages| D["Adapter Control Plane Client"]

  D -->|Fetch config: presences & links| E["Channel Adapter Config Feed<br/>`adapterConfigResponseSchema`"]
  D -->|Fetch work batches| F["Work Item Batch Poll<br/>`AdapterWorkItem` schema"]
  F -->|Process turns| G["Mirror Posts<br/>`mirrorFinishedTurn`"]
  G -->|Post replies (chat.postMessage)| A

  subgraph Control Plane (OneCLI API Server)
    E
    F
  end

  classDef codeEntity fill:#eee,stroke:#333,stroke-width:1px;
  class B,C,D,E,F,G codeEntity;
```

**Explanation:**

- The adapter listens on Slack's Socket Mode WebSocket for incoming events.
- Events pass through ingestion doors which interpret and transform into internal control-plane requests.
- The control-plane client manages an HTTP config feed driving presence ownership and work (conversation turns).
- Finished turns are mirrored back into Slack via API calls, posted as messages or threads, creating a closed loop.
- Control plane shard ownership and leases ensure safe distributed operation.

Sources:  
- apps/channel-adapter/src/mirror.test.ts:1-192  
- packages/agent-protocol/src/channel-wire.ts:1-168  
- packages/api/src/services/channels/channel-adapter-service.ts:1-182

---

## 5. Replay and Rendering Pipeline: From Transcript to Slack Posts

The conversation transcript maintained in the control-plane is streamed as event batches back to the adapter and also folded into a consumable structure in client UI:

- **Transcript events** include `text.delta` (live narration), `text` (final answer), `tool.started`, `tool.finished`, and others.
- The adapter calls `foldTranscript` to reduce this event log into a `RenderedTurn` object model.
- `RenderedTurn` contains the final durable answer text, a chronological work log (tools and narration), live partial text for streaming, and activity captions.
- The adapter mirrors the durable text and follow-ups to Slack, applying Slack-specific escaping and attribution.
- Slack posts include icons when agent avatars are configured.
- The web UI components like `TurnBlock` consume these objects for rendering.

### Data Flow Snippet

```mermaid
sequenceDiagram
  participant CP as Control Plane
  participant CA as Channel Adapter
  participant SL as Slack API
  participant UI as Web Dashboard UI

  CP->>CA: Send batch of finished turn work items
  CA->>CP: Fetch events for turn transcript
  CA->>CA: foldTranscript(events) -> RenderedTurn
  CA->>SL: chat.postMessage with answer and follow-ups
  SL->>CA: Post success
  UI->>CP: Query conversation transcript
  UI->>foldTranscript: Render turns with full work log
```

Sources:  
- apps/web/src/lib/chat/transcript.ts:1-167  
- apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx:1-146  
- apps/channel-adapter/src/mirror.test.ts:1-192

---

## 6. Leasing and Ownership Model

The channel adapter leverages a **presence-ownership lease model**, coordinated through the control plane service:

- Each adapter instance registers with the control plane, receiving an `adapterId` and potentially a minted token.
- The control plane assigns **presences** (agent+workspace Slack identities + linked conversations) to adapters via leases keyed by adapterId.
- The adapter instance polls only for its assigned presences and work batches, achieving a horizontal scale without collisions.
- Leases are periodically renewed via heartbeat updates.
- Stale adapter instances and leases are garbage collected opportunistically during registration calls.
- Cursor updates for mirrored posts use CAS semantics to achieve at-most-once consistency across distributed adapter instances.

This model ensures safe sharding of the fleet and fault-tolerant, continuous mirroring even during pluggable scale changes.

Sources:  
- packages/api/src/services/channels/channel-adapter-service.ts:1-182

---

## 7. Summary

The Channel Adapter Daemon implements the database-less real-time bridge between Slack Socket Mode and the OneCLI control plane for Slack-based agent presence and interactions. Its design integrates:

- Secure registration with per-instance token minting.
- Sharded presence ownership and leasing.
- Batched polling for finished conversation turns.
- Safe, idempotent mirroring of conversation answers and follow-ups into Slack threads.
- Thread-aware reply targeting consistent with Slack’s DM/threading model.
- Interactive approval card management enabling human-in-the-loop operations.

Its statelessness and lease-driven architecture enable controlled horizontal scaling and resilience within the hosted agent ecosystem.

---

# Appendix: Important File References

| Purpose                                         | File Location                                    |
|------------------------------------------------|-------------------------------------------------|
| Mirror posting tests and logic                  | `apps/channel-adapter/src/mirror.test.ts`       |
| Channel adapter service (registration, leasing) | `packages/api/src/services/channels/channel-adapter-service.ts` |
| Adapter wire protocol definitions               | `packages/agent-protocol/src/channel-wire.ts`   |
| Reply targets and addressing                     | `apps/channel-adapter/src/targets.ts`            |
| Slack session root tests                          | `packages/api/src/services/channels/providers/slack/session-root.test.ts` |
| Transcript folding and UI components             | `apps/web/src/lib/chat/transcript.ts`, `.../turn-block.tsx` |

---

This page completes the in-depth technical documentation for the **Channel Adapter Daemon** as the database-less process responsible for Slack integration in the OneCLI hosted agent platform.

Sources:  
- apps/channel-adapter/src/mirror.test.ts  
- packages/api/src/services/channels/channel-adapter-service.ts  
- packages/agent-protocol/src/channel-wire.ts  
- apps/channel-adapter/src/targets.ts  
- packages/api/src/services/channels/providers/slack/session-root.test.ts  
- apps/web/src/lib/chat/transcript.ts  
- apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/chat/_components/turn-block.tsx

---

# Page: Agent Presence & Reach Grants

# 12.3 Agent Presence & Reach Grants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/channel-user-links-card.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/channel-user-links-card.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-cards-row.test.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-cards-row.test.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-cards-row.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-cards-row.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-shared-app-card.test.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-shared-app-card.test.tsx)
- [apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-shared-app-card.tsx](apps/web/src/app/(dashboard)/org/[orgId]/(admin)/channels/_components/slack-shared-app-card.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/channels-section.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-attach-card.test.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-attach-card.test.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-attach-card.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-attach-card.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-presence-card.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-presence-card.tsx)
- [apps/web/src/hooks/use-channels.ts](apps/web/src/hooks/use-channels.ts)
- [apps/web/src/lib/api/channels.ts](apps/web/src/lib/api/channels.ts)
- [apps/web/src/lib/api/index.ts](apps/web/src/lib/api/index.ts)
- [packages/api/src/routes/agent-channels.ts](packages/api/src/routes/agent-channels.ts)
- [packages/api/src/routes/channel-reach-wire.pg.test.ts](packages/api/src/routes/channel-reach-wire.pg.test.ts)
- [packages/api/src/routes/channel-routes.test.ts](packages/api/src/routes/channel-routes.test.ts)
- [packages/api/src/services/channels/agent-channel-service.ts](packages/api/src/services/channels/agent-channel-service.ts)
- [packages/api/src/services/channels/agent-reach-service.ts](packages/api/src/services/channels/agent-reach-service.ts)
- [packages/api/src/services/channels/agent-reach.pg.test.ts](packages/api/src/services/channels/agent-reach.pg.test.ts)
- [packages/api/src/validations/channels.ts](packages/api/src/validations/channels.ts)

</details>



## Purpose and Scope

This page documents the design and implementation of the **Agent Presence & Reach Grants** system within OneCLI. This feature manages per-agent Slack presences, authorization grants for spaces (channels) and external people, and the UI components for reach cards shown on the dashboard. It also covers the integration of these features with the dashboard channels UI, including attach cards, presence cards, and org integration cards.

The system is essential for controlling how AI agents deployed in Slack channels and direct messages receive messages and decide whom to respond to, while providing workspace administrators a fine-grained governance interface.

---

## 1. Overview: Agent Channel Presences and Reach Grants

Each AI agent can be connected to multiple Slack presences—distinct bot user identities installed in one or more Slack workspaces. For each presence, **reach grants** determine who the agent may answer in various Slack channels ("spaces") or individual external users ("people") who have messaged the agent directly.

- **AgentChannelPresence** represents a bot presence attached to an agent within a Slack workspace.
- **AgentReachGrant** records per-agent, per-channel or per-person permissions (`approved`, `members_only`, or `blocked`), shaping who the agent answers.

This separation allows complex control: e.g., the agent might answer everyone in a channel but block some direct message users, or vice versa.

### Key Roles

- The **agent** is an AI interface running in a workspace.
- The **channel integration** reflects the organization-wide Slack app installation.
- The **presence** is the installed bot user identity through which the agent listens and responds.
- **Grant states** control reach: `approved` (open to all), `members_only` (OneCLI users only), `blocked` (no answers).

---

## 2. Core Services and Data Flow

### 2.1 Agent Channel Service (packages/api/src/services/channels/agent-channel-service.ts)

Located in `agent-channel-service.ts`, this service manages the **lifecycle of per-agent channel presences** through steps including attach, complete (OAuth/paste token), activate, and detach.

- The **presence lifecycle**: attach → active → detach.
- The service controls OAuth state signing with a 30-minute TTL.
- When hydrating reach grants for spaces (`hydrateSpaceLabels`), it lazily fetches and persists display labels for channels missing them.
- It enforces that only **hosted agents** may join channels (`requireHostedAgent`).

The main data shape is:

```ts
interface AgentChannelStatus {
  provider: ChannelProviderId;
  status: string;
  transport: ChannelTransport;
  externalId: string;
  identityRef: string | null;
  identityName: string | null;
  tenant: { externalId: string; name: string | null };
  managedBy: { name: string | null; email: string } | null;
  groupThreads: { externalThreadId: string; createdAt: Date }[];
  spaces: {
    externalRef: string;
    label: string | null;
    state: ReachState | "members_only";
    decidedAt: Date | null;
  }[];
  people: {
    externalRef: string;
    label: string | null;
    state: ReachState;
    decidedAt: Date | null;
  }[];
}
```

This combines presence state and both **space** and **person reach states**.

### 2.2 Agent Reach Service (packages/api/src/services/channels/agent-reach-service.ts)

This service manages the **reach grants ledger** through the model `AgentReachGrant`.

- Grants can be for `space` (Slack channels) or `external_user` (DM senders without OneCLI accounts).
- States are normalized: legacy states like `denied` are treated as `members_only`.
- The core states are:
  - `pending` (no decision yet),
  - `approved` (everyone in a channel allowed),
  - `members_only` (OneCLI users only),
  - `blocked` (no one allowed).
- Person grants only allow `approved` or `blocked`.
- The service handles querying and setting reach states, enforcing that decisions must be done by authorized workspace users.
- It constructs **pending reach messages** referencing workspace owners with dashboard links, enabling human-in-the-loop decisions.

---

## 3. API Routes and Client Bindings

### 3.1 Agent Channel Routes (packages/api/src/routes/agent-channels.ts)

The REST API planner for `/v1/agents/:agentId/channels/*` covers:

- **GET** `/channels` returns a comprehensive agent channels view: presences, posture, integrations, adapter state.
- **GET** `/channels/:provider/manifest` fetches the app manifest or posture data.
- **POST** `/channels/:provider` attaches a new presence (creates an app connection for the agent).
- **POST** `/channels/:provider/complete` completes the presence via pasted tokens or OAuth callback.
- **DELETE** `/channels/:provider` detaches a presence.
- **PUT** endpoints settle reach grant states for spaces and people.
- Actions like dismissing rows or setting contact policies.

Audit events are recorded for create/update/delete activities, but the gateway reads none of these tables to avoid cache noise.

### 3.2 Frontend Query and Mutation Hooks (apps/web/src/hooks/use-channels.ts)

This React query hook module supplies the dashboard with client hooks:

- `useAgentChannels(agentId)` fetches the agent’s combined presence and reach state.
- Hooks for attaching, completing, detaching channels.
- Hooks for setting reach states on spaces and people.
- Hooks to dismiss reach rows (forget decisions).
- Hooks to list contacts and to set contact policies.

Mutations invalidate cached queries appropriately to keep UI coherent without impacting the gateway cache.

---

## 4. Dashboard UI Components (React)

These components render the UI cards in the agent channels dashboard section.

### 4.1 SlackPresenceCard (apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-presence-card.tsx)

- Displays the presence identity (`@botname` or `agent @ workspace`), managed by member name.
- Shows the status visually: `Connected`, `Disabled`, or `Needs attention`.
- Presents group thread and channel counts.
- Lists **reach rows** in two sections:
  - **Channels** (per-space reach rows, with toggles for `approved`, `members_only`, `blocked`)
  - **People** (direct message reach with two answer states: `approved` or `blocked`).
- Provides a detach button to uninstall the presence.

### 4.2 SlackAttachCard (apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-attach-card.tsx)

- Unattached presence UI:
  - Offers multiple connection modes depending on deployment posture: Webhooks ("events") or Socket mode.
  - The "events" mode shows an install popup that opens synchronously during a user click to survive popup blockers. The popup is blank initially and pointed at Slack's install URL once returned.
  - If popup is blocked, a fallback clickable install link is shown.
  - The socket mode requires no popup.
- Handles mode picking if the server offers multiple transports.
- Supports clearing existing installations and re-trying setup.
- Handles guided attach flows with mutation hooks.

---

## 5. Reach Grants: Concepts and Workflow

### 5.1 Reach Subject Kinds and States

```mermaid
classDiagram
    class AgentReachGrant {
        +agentId: string
        +integrationId: string
        +subjectKind: "space" | "external_user"
        +externalRef: string
        +state: ReachState
        +subjectLabel: string | null
    }

    class ReachState {
        <<enumeration>>
        pending
        approved
        members_only
        blocked
        denied (legacy → normalized 'members_only')
        revoked (legacy → normalized 'members_only')
        left
        expired
    }

    AgentReachGrant --> "1" ReachState : has state
```

- Grants are scoped by `agentId`, `integrationId` (org-level Slack app), `subjectKind` (space or external user), and `externalRef` (channel or user ID).
- State is normalized so legacy values don't require data migration.

### 5.2 Reach Grant Update Flow

- Invitations or guest attempts create `pending` grants initially.
- Workspace owners receive **reach cards** in their direct messages to approve/deny.
- When the owner clicks `approve`/`members_only`/`blocked` on the card, the backend updates the grant row.
- The dashboard UI reflects these grants and allows manual overrides.
- When a presence is removed from a channel, the grant is marked `left` but preserved in history.
- The next invite or mention re-activates the pending process for fresh decision.

---

## 6. System Architecture Diagrams

### 6.1 Natural Language Space to Code Entities: Agent Channel Presence & Reach Grants

```mermaid
graph TD
    NL_Agent["Agent"]
    NL_SlackPresence["Slack Presence"]
    NL_ReachGrant["Reach Grant (Space/Person)"]
    NL_Dashboard["Dashboard UI"]

    CE_AgentChannelStatus["AgentChannelStatus (agent-channel-service.ts)"]
    CE_AgentReachGrant["AgentReachGrant (DB Model)"]
    CE_AgentReachService["agent-reach-service.ts"]
    CE_AgentChannelService["agent-channel-service.ts"]
    CE_ApiRoutes["agent-channels.ts (API routes)"]
    CE_Hooks["use-channels.ts (React hooks)"]
    CE_UI_SlackPresenceCard["SlackPresenceCard.tsx"]
    CE_UI_SlackAttachCard["SlackAttachCard.tsx"]

    NL_Agent --> CE_AgentChannelStatus
    NL_SlackPresence --> CE_AgentChannelStatus
    NL_ReachGrant --> CE_AgentReachGrant
    CE_AgentReachGrant --> CE_AgentReachService
    CE_AgentChannelStatus --> CE_AgentChannelService
    CE_AgentChannelService --> CE_AgentReachService
    CE_AgentChannelService --> CE_ApiRoutes
    CE_AgentReachService --> CE_ApiRoutes
    CE_ApiRoutes --> CE_Hooks
    CE_Hooks --> NL_Dashboard
    NL_Dashboard --> CE_UI_SlackPresenceCard
    NL_Dashboard --> CE_UI_SlackAttachCard
```

This diagram maps the conceptual components of agent presence and reach grants to their key code entities, showing service layers, API routes, React hooks, and UI components.

### 6.2 System Data & Control Flow: Agent Presence Attach & Reach Grant Decision

```mermaid
sequenceDiagram
    participant User as User (Dashboard)
    participant Dashboard as Dashboard UI
    participant API as API Server (agent-channels.ts)
    participant AgentChanSvc as AgentChannelService
    participant ReachSvc as AgentReachService
    participant Database as Postgres DB
    participant Slack as Slack (External)

    User->>Dashboard: Click "Attach Slack Presence"
    Dashboard->>API: POST /agents/:id/channels/slack {transport}
    API->>AgentChanSvc: createPresence()
    AgentChanSvc->>Database: Insert presence (pending_setup)
    AgentChanSvc->>Slack: Create Slack app or generate install URL
    AgentChanSvc->>API: Response with installUrl/settingsUrl
    API->>Dashboard: Send install URLs

    Note right of User: User completes OAuth or enters tokens

    User->>Dashboard: POST /agents/:id/channels/slack/complete {tokens}
    Dashboard->>API: completePresence()
    API->>AgentChanSvc: activatePresence()
    AgentChanSvc->>Database: Update presence with credentials + status "active"
    AgentChanSvc->>AgentChanSvc: mint approvals service key

    Slack->>API: Slack events (mentions, invites)
    API->>ReachSvc: create or update reach grants (space or external_user)
    ReachSvc->>Database: Upsert grants as "pending"
    ReachSvc->>API: Compose and send reach cards to workspace owner DM

    User->>Dashboard: Click decision on reach card (approve/members_only/blocked)
    Dashboard->>API: PUT /agents/:id/channels/slack/reach/... {state}
    API->>ReachSvc: setReachState()
    ReachSvc->>Database: Update reach grant with new state and decidedAt timestamp

    API->>Dashboard: Confirm decision update

    Note right of Slack: Subsequent messages check reach grants before forwarding to agent
```

This detailed flow shows the interaction from attaching a Slack presence, completing setup, receiving Slack events that create reach grants, and the dashboard interfaces where users make reach decisions that govern agent behaviour.

---

## 7. Detailed Implementation Notes

### 7.1 Agent Channel Service (`agent-channel-service.ts`)

- `createPresence()` initializes a presence row with optional transport mode (`events` or `socket`).
- `completePresence()` stores encrypted credentials, changes presence status to active, and mints an approvals API key.
- `hydrateSpaceLabels()` enriches grants missing channel labels asynchronously, fetching via the Slack API with cached credentials.

### 7.2 Agent Reach Service (`agent-reach-service.ts`)

- The reach ledger is stored in `AgentReachGrant` table, keyed by `(agentId, integrationId, subjectKind, externalRef)`.
- The states are normalized: `denied` and `revoked` are mapped to `members_only`.
- Functions exist to:
  - Query grants (`resolveSpaceReach()`, `resolvePersonReach()`).
  - Set grants (`setSpaceReachState()`, `setPersonReachState()`).
  - Dismiss grants (`dismissReachRow()`).
- Composes **pending reach messages** for owners with dashboard URLs.
- Audit events from these operations leverage `recordAuditEvent()`.

### 7.3 Channels API (routes)

- The routes offer RESTful operations following the lifecycle above.
- Each handler checks workspace and agent access, parses providers and transports, validates input using Zod (`channels.ts` validations).
- Audit logging occurs after mutation operations.
- API errors use `ServiceError` with HTTP semantic error codes.

### 7.4 Frontend UseHooks (React)

Hook implementations in `use-channels.ts` wrap the API endpoints:

- Queries cache with `react-query`.
- Mutations trigger invalidations to keep the UI consistent.
- Specific hooks for:
  - Attaching/detaching channels.
  - Completing presence with token paste.
  - Setting per-space and per-person reach states.
  - Dismissing reach rows.
  - Managing contacts and their policies.

### 7.5 Dashboard UI Components

- `SlackPresenceCard` renders presence details including status badges and listings of reach grants for spaces and people.
- `SlackAttachCard` provides the attach interface:
  - Popup techniques for Slack OAuth flows.
  - Transport mode picker.
  - Guided setup flows with success/error handling.
- Components use shared UI primitives (`@onecli/ui/components`) and icons from the Slack app package.

---

## 8. Summary

The Agent Presence & Reach Grants subsystem in OneCLI enables secure, fine-grained, and user-friendly management of Slack bot presences tied to AI agents. It spans backend services managing agent-channel states and grants, REST API endpoints exposing these capabilities, React hooks for client consumption, and sophisticated dashboard UI components.

The system's design isolates presence lifecycle management from reach grant authorization, enabling the agent to respond appropriately depending on channel policies and individual user permissions, all recorded and auditable by workspace administrators.

---

# Mermaid Diagrams (recap)

### Agent Channel Presence & Reach Grants Mapping

```mermaid
graph TD
    NL_Agent["Agent"]
    NL_SlackPresence["Slack Presence"]
    NL_ReachGrant["Reach Grant (Space/Person)"]
    NL_Dashboard["Dashboard UI"]

    CE_AgentChannelStatus["AgentChannelStatus (agent-channel-service.ts)"]
    CE_AgentReachGrant["AgentReachGrant (DB Model)"]
    CE_AgentReachService["agent-reach-service.ts"]
    CE_AgentChannelService["agent-channel-service.ts"]
    CE_ApiRoutes["agent-channels.ts (API routes)"]
    CE_Hooks["use-channels.ts (React hooks)"]
    CE_UI_SlackPresenceCard["SlackPresenceCard.tsx"]
    CE_UI_SlackAttachCard["SlackAttachCard.tsx"]

    NL_Agent --> CE_AgentChannelStatus
    NL_SlackPresence --> CE_AgentChannelStatus
    NL_ReachGrant --> CE_AgentReachGrant
    CE_AgentReachGrant --> CE_AgentReachService
    CE_AgentChannelStatus --> CE_AgentChannelService
    CE_AgentChannelService --> CE_AgentReachService
    CE_AgentChannelService --> CE_ApiRoutes
    CE_AgentReachService --> CE_ApiRoutes
    CE_ApiRoutes --> CE_Hooks
    CE_Hooks --> NL_Dashboard
    NL_Dashboard --> CE_UI_SlackPresenceCard
    NL_Dashboard --> CE_UI_SlackAttachCard
```

### Agent Presence Attach & Reach Grant Decision Flow

```mermaid
sequenceDiagram
    participant User as User (Dashboard)
    participant Dashboard as Dashboard UI
    participant API as API Server (agent-channels.ts)
    participant AgentChanSvc as AgentChannelService
    participant ReachSvc as AgentReachService
    participant Database as Postgres DB
    participant Slack as Slack (External)

    User->>Dashboard: Click "Attach Slack Presence"
    Dashboard->>API: POST /agents/:id/channels/slack {transport}
    API->>AgentChanSvc: createPresence()
    AgentChanSvc->>Database: Insert presence (pending_setup)
    AgentChanSvc->>Slack: Create Slack app or generate install URL
    AgentChanSvc->>API: Response with installUrl/settingsUrl
    API->>Dashboard: Send install URLs

    Note right of User: User completes OAuth or enters tokens

    User->>Dashboard: POST /agents/:id/channels/slack/complete {tokens}
    Dashboard->>API: completePresence()
    API->>AgentChanSvc: activatePresence()
    AgentChanSvc->>Database: Update presence with credentials + status "active"
    AgentChanSvc->>AgentChanSvc: mint approvals service key

    Slack->>API: Slack events (mentions, invites)
    API->>ReachSvc: create or update reach grants (space or external_user)
    ReachSvc->>Database: Upsert grants as "pending"
    ReachSvc->>API: Compose and send reach cards to workspace owner DM

    User->>Dashboard: Click decision on reach card (approve/members_only/blocked)
    Dashboard->>API: PUT /agents/:id/channels/slack/reach/... {state}
    API->>ReachSvc: setReachState()
    ReachSvc->>Database: Update reach grant with new state and decidedAt timestamp

    API->>Dashboard: Confirm decision update

    Note right of Slack: Subsequent messages check reach grants before forwarding to agent
```

---

## Sources

- `packages/api/src/services/channels/agent-channel-service.ts:1-182`  
- `packages/api/src/services/channels/agent-reach-service.ts:1-174`  
- `packages/api/src/routes/agent-channels.ts:1-207`  
- `apps/web/src/hooks/use-channels.ts:1-196`  
- `apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-presence-card.tsx:1-166`  
- `apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/slack-attach-card.tsx:1-170`  
- `apps/web/src/lib/api/channels.ts:1-180`

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/actions/app-config.ts](apps/web/src/lib/actions/app-config.ts)
- [packages/api/src/app.ts](packages/api/src/app.ts)
- [packages/api/src/index.ts](packages/api/src/index.ts)
- [packages/api/src/lib/dashboard-url.test.ts](packages/api/src/lib/dashboard-url.test.ts)
- [packages/api/src/lib/dashboard-url.ts](packages/api/src/lib/dashboard-url.ts)
- [packages/api/src/middleware/auth.ts](packages/api/src/middleware/auth.ts)
- [packages/api/src/providers/index.ts](packages/api/src/providers/index.ts)
- [packages/api/src/providers/types.ts](packages/api/src/providers/types.ts)
- [packages/api/src/routes/apps.test.ts](packages/api/src/routes/apps.test.ts)
- [packages/api/src/routes/auth-session.ts](packages/api/src/routes/auth-session.ts)

</details>



This document provides a high-level technical reference for OneCLI's internal APIs, which are the backbone for integrations, UI interactions, and infrastructure automation. These APIs empower the Rust proxy gateway, the SDK (`@onecli-sh/sdk`), and the Next.js dashboard UI.

These references focus on understanding the available HTTP routes, Next.js server actions, and telemetry surfaces. For deep dives into route groups, server actions, and telemetry instrumentation, please refer to their respective child pages.

---

## API Overview and Architecture

OneCLI's API stack is composed chiefly of:

- **HTTP REST Endpoints**  
  Implemented with the Hono framework inside `createApiApp()` [packages/api/src/app.ts:122-160](), these endpoints cover all route domains such as agents, workspaces, secrets, grants, policy, runners, channels, authentication, and health.

- **Next.js Server Actions**  
  Server-side RPC-style functions encoded as Next.js server actions provide a rich interface for dashboard interactions and UI-driven workflows, enabling typed access to secrets, agents, API keys, and app configuration.

- **Telemetry and Audit Surfaces**   
  APIs surface detailed request logs, audit histories, and telemetry hooks enabling rich dashboards and operational monitoring of system health and policy enforcement.

The following diagram illustrates how the API maps from natural language clients and UI to implementation abstractions:

```mermaid
flowchart TB
    subgraph "API Consumers (Natural Language Space)"
        SDK["@onecli-sh/sdk"]
        Proxy["Rust Proxy (onecli-gateway)"]
        UI["Dashboard UI (Next.js React Components)"]
    end

    subgraph "Code Entity Space (Hono Routes, Providers, Server Actions)"
        ApiApp["createApiApp()"]
        Routes["Domain Route Modules"]
        ServerActions["Next.js Server Actions"]
        Telemetry["Telemetry and Audit Surfaces"]
    end

    subgraph "Internal Logic (Providers, Middleware, Services)"
        SessionProv["SessionProvider — initSession()"]
        RoleRes["RoleResolver — initRoleResolver()"]
        PolicyVal["PolicyValidator — initPolicyValidator()"]
        Crypto["CryptoService — initCrypto()"]
        RuleGate["RuleActionGate — initRuleActionGate()"]
    end

    SDK -->|Bearer Tokens, API Keys| ApiApp
    Proxy -->|Agent Tokens| ApiApp
    UI -->|Session Cookies & Server Actions| ApiApp & ServerActions

    ApiApp --> Routes
    Routes --> SessionProv & RoleRes & PolicyVal & Crypto & RuleGate
    ServerActions --> SessionProv & RoleRes & Crypto

    Telemetry -.-> ApiApp
    Telemetry -.-> RoleRes
```

This mapping reflects the core entry points to the API server, and how providers and middleware implement security, policy, and encryption logic.

**Sources:** [packages/api/src/app.ts:122-160](), [packages/api/src/providers/index.ts:1-65](), [apps/web/src/lib/actions/app-config.ts:1-35]()

---

## HTTP Routes

The OneCLI HTTP API consists of grouped route modules mounted under the base path `/v1`. These routes cover diverse domains, including but not limited to:

- Agents and Agent Images
- Workspaces and Organizations
- Secrets and Grants
- Policy and Rules
- Runners and Sandboxes
- Channels (e.g. Slack)
- CLI Authentication and Sessions
- Health and Instance Metadata
- OAuth and Vault Connections

The routes enforce authentication and authorization consistently through middleware that integrates the `SessionProvider` and `RoleResolver` abstractions [packages/api/src/middleware/auth.ts:1-173]().

A typical route setup in `createApiApp()` mounts these domain routes:

```ts
app.route("/agents", agentRoutes());
app.route("/secrets", secretRoutes());
app.route("/workspaces", workspaceRoutes());
app.route("/org", orgRoutes());
app.route("/policy", orgPolicyRoutes());
app.route("/auth/session", authSessionRoutes());
app.route("/cli-auth", cliAuthRoutes());
app.route("/health", healthRoutes());
```

Each route group enforces RBAC and adheres to membership scopes, with exceptions for some public routes (e.g. agent images) that provide unguessable public access.

For a comprehensive exploration of the route catalog, their auth requirements, and domain responsibilities, see the child page [Route Catalog](#13.1).

**Sources:** [packages/api/src/app.ts:122-160](), [packages/api/src/middleware/auth.ts:1-173]()

---

## Server Actions and Client API

OneCLI's Next.js dashboard relies heavily on **server actions** — special server-side functions that:

- Enable direct mutation and query operations scoped to the logged-in user's context.
- Integrate transparent authentication context resolution via `resolveWorkspaceContext()` and `resolveOrgContext()`.
- Wrap operations with audit logging and error handling for governance.

For example, app configuration reads use server actions defined in `apps/web/src/lib/actions/app-config.ts` that fallback on org-level config when workspace-level config is absent [apps/web/src/lib/actions/app-config.ts:1-35]().

The client-side API layer in React uses a typed API client exporting query keys and hooks that map to these server actions, thus maintaining strong type safety and UI integration.

For detailed information on the implementation patterns, context resolution, audit integration, and the API client interfaces, see [Web Server Actions & API Client](#13.2).

**Sources:** [apps/web/src/lib/actions/app-config.ts:1-35](), [packages/api/src/app.ts:122-134]()

---

## Activity, Audit & Telemetry

OneCLI incorporates extensive telemetry and request logging surfaces to support operational visibility and compliance. These include:

- **Request Log Service** capturing gateway and API activity.
- **LLM Host Classification** to categorize external calls.
- **Audit Log Model & Recorded Actions** capturing changes and accesses with user context.
- **Dashboard Instrumentation** exposing aggregates, counts, and policy reflection for visualization.

Telemetry routes such as `policyReflectRoutes` and `countsRoutes` provide the backend foundation for dashboard activity pages that monitor system health, policy enforcement, and user actions.

For operational usage scenarios, and the telemetry pipeline design, see [Activity, Audit & Telemetry](#13.3).

**Sources:** [packages/api/src/app.ts:28-50](), [apps/web/src/lib/actions/app-config.ts:1-35]()

---

## Authentication and Authorization

OneCLI supports multiple auth methods across different API clients and contexts:

| Client Type | Authentication Mechanism          | Token Example        | Header/Method                      |
|-------------|---------------------------------|---------------------|----------------------------------|
| SDK / CLI   | Workspace or Org API Key         | `oc_...` or `oc_org_...` | `Authorization: Bearer <token>`  |
| Dashboard UI| JWT Session Cookie               | Session Cookie      | Automatic via Next.js cookie     |
| Rust Proxy  | Agent Access Token              | `at_...`            | `Proxy-Authorization: Basic x:<token>` |

Authentication flow uses a layered approach inside middleware (`auth`) that attempts API key auth first and falls back to session auth. RBAC role checks enforce minimum roles on sensitive routes [packages/api/src/middleware/auth.ts:48-173]().

The API also provides "query param to header bridging" for OAuth popup scenarios, enabling smooth authorization flows from browser redirects without custom headers.

The providers architecture defines pluggable interfaces to configure session retrieval (`SessionProvider`), role resolution (`RoleResolver`), policy checking (`PolicyValidator`), and cryptography (`CryptoService`) [packages/api/src/providers/types.ts:1-187]().

---

## Error Handling and Deprecated Routes

The API surface includes robust error handling middleware to communicate consistent error formats and codes:

- 401 Unauthorized for invalid or missing tokens.
- 403 Forbidden for insufficient permissions.
- 404 Not Found for invalid endpoints.
- 410 Gone for explicitly removed legacy routes.
- 503 Service Unavailable when essential resources (e.g., CA certificates) are unavailable on startup.

Removed legacy routes are provisioned with explicit 410 responses to signal client upgrades [packages/api/src/app.ts:36-43](), [packages/api/src/routes/removed-routes.ts]().

---

## Summary and Child Page References

This page serves as a parent overview of OneCLI's API reference material.

| Area                          | Description                                              | Link            |
|-------------------------------|----------------------------------------------------------|-----------------|
| Route Catalog                 | Comprehensive tour of all HTTP route domains and auth   | [Route Catalog](#13.1)  |
| Web Server Actions & API Client | Next.js server actions for secret/agent management and typed client hooks | [Web Server Actions & API Client](#13.2) |
| Activity, Audit & Telemetry   | Request logs, audit model, telemetry instrumentation      | [Activity, Audit & Telemetry](#13.3) |

Use these child pages for detailed code-level and functional explorations.

---

# Appendix: Selected Code References

| Concept                          | File & Lines                                  |
|---------------------------------|-----------------------------------------------|
| API app creation & routing       | `packages/api/src/app.ts:122-160`             |
| Authentication middleware        | `packages/api/src/middleware/auth.ts:1-173`  |
| Session hooks and auth session   | `packages/api/src/routes/auth-session.ts:1-177`|
| Server action example (app config)| `apps/web/src/lib/actions/app-config.ts:1-36`|
| Providers types and interfaces   | `packages/api/src/providers/types.ts:1-188`  |

---

# API Consumers to Code Entities Mapping (Bridge Diagram)

```mermaid
flowchart LR
    %% Natural Language Space: API clients
    SDK["SDK (@onecli-sh/sdk)"]
    Proxy["Rust Proxy (onecli-gateway)"]
    UI["Dashboard UI (React Components + Server Actions)"]

    %% Code Entity Space: HTTP routes and server actions
    ApiApp["createApiApp(): packages/api/src/app.ts"]
    Routes["Route modules (agents, secrets, org, grants, policy, etc.)"]
    ServerActions["Next.js Server Actions (apps/web/src/lib/actions)"]
    Telemetry["Telemetry & Audit routes"]

    %% Providers
    SessionProv["SessionProvider (initSession)"]
    RoleRes["RoleResolver (initRoleResolver)"]
    PolicyVal["PolicyValidator (initPolicyValidator)"]
    Crypto["CryptoService (initCrypto)"]

    %% Connections
    SDK -->|"Bearer token (oc_*)" ApiApp
    Proxy -->|"Agent token (at_*)" ApiApp
    UI -->|"Session cookie & RPC" ServerActions

    ApiApp --> Routes
    Routes --> SessionProv & RoleRes & PolicyVal & Crypto
    ServerActions --> SessionProv & RoleRes & Crypto
    Telemetry -.-> ApiApp
    Telemetry -.-> RoleRes
```

This diagram maps external client concepts and tokens directly to code symbols and files, enabling traceability from user-facing terms to code entities.

**Sources:** [packages/api/src/app.ts:122-160](), [packages/api/src/middleware/auth.ts:1-173](), [apps/web/src/lib/actions/app-config.ts:1-35](), [packages/api/src/providers/types.ts:1-187]()

---

# References

- `packages/api/src/app.ts:122-160`  
- `packages/api/src/middleware/auth.ts:1-173`  
- `packages/api/src/routes/auth-session.ts:1-177`  
- `apps/web/src/lib/actions/app-config.ts:1-36`  
- `packages/api/src/providers/types.ts:1-188`  
- `packages/api/src/providers/index.ts:1-65`

---

# Page: Route Catalog

# Route Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-agents.ts](apps/web/src/hooks/use-agents.ts)
- [packages/api/src/lib/app-origin.test.ts](packages/api/src/lib/app-origin.test.ts)
- [packages/api/src/lib/app-origin.ts](packages/api/src/lib/app-origin.ts)
- [packages/api/src/lib/request-origin.ts](packages/api/src/lib/request-origin.ts)
- [packages/api/src/routes/agents.ts](packages/api/src/routes/agents.ts)
- [packages/api/src/routes/apps-callback-origin.test.ts](packages/api/src/routes/apps-callback-origin.test.ts)
- [packages/api/src/routes/apps.ts](packages/api/src/routes/apps.ts)
- [packages/api/src/routes/container-config.ts](packages/api/src/routes/container-config.ts)
- [packages/api/src/routes/gateway.ts](packages/api/src/routes/gateway.ts)
- [packages/api/src/routes/runner.ts](packages/api/src/routes/runner.ts)
- [packages/api/src/services/agent-service.ts](packages/api/src/services/agent-service.ts)
- [packages/api/src/services/watch-fire-service.test.ts](packages/api/src/services/watch-fire-service.test.ts)
- [packages/api/src/services/watch-fire-service.ts](packages/api/src/services/watch-fire-service.ts)
- [packages/api/src/validations/agent.ts](packages/api/src/validations/agent.ts)

</details>



This page provides a comprehensive, domain-grouped tour of the OneCLI API HTTP route implementations housed in `packages/api/src/routes`. It covers the principal route modules by domain: agents, workspaces, organizations (org), secrets, grants, policy, runner, instance, channels, cli-auth, and health. The catalog includes detailed explanations of the key routes, data flow, involved services and classes, and the authentication requirements that guard each route domain.

---

## Purpose and Scope

The OneCLI API uses a Hono-based HTTP server for routing in the control plane (`api-server`). This Route Catalog documents the main route modules implemented under `packages/api/src/routes`. Each route module corresponds to a domain (e.g., agents, policy) and exposes RESTful endpoints whose request handlers often call into layered services to perform data access and business logic. Routes enforce authentication and authorization using a shared middleware stack.

This leaf page provides:

- A map of route modules to their domain responsibilities.
- The hierarchical organization of routes grouped by authentication needs.
- Detailed walkthroughs of key route modules, illustrating important routes, middleware usage, and underlying service calls.
- Mermaid diagrams mapping natural language concepts (e.g., "Agent", "Grant") to concrete code entities (e.g., route handler functions, service modules).
- Explanations of data flow from request to database and back.
- Auth requirements per route group, showing how multi-tenancy and role-based access are enforced.

---

# Overview of Route Modules by Domain

The OneCLI API routes are organized primarily as independent route modules under `packages/api/src/routes/`, grouped by functional areas:

| Domain        | Route Module           | Auth Requirements                                         | Summary                                                        |
|---------------|-----------------------|-----------------------------------------------------------|----------------------------------------------------------------|
| Agents        | `agents.ts`             | `authMiddleware`, requires workspace context              | Management of Agent entities: CRUD, tokens, images, details.  |
| Workspaces    | (not fully shown)       | `authMiddleware`                                          | Workspace user bindings, metadata                            |
| Organization  | (not fully shown)       | `authMiddleware`                                          | Org-level metadata and config                                |
| Secrets       | (not fully shown)       | `authMiddleware`                                          | Secret CRUD, encryption, injection config                    |
| Grants        | (not fully shown)       | `authMiddleware`                                          | Per-agent credential grants                                   |
| Policy        | (not fully shown)       | `authMiddleware`                                          | Policy rules, rate limits, block/ask actions                 |
| Runner        | `runner.ts`              | `runnerAuth` (runner token, no user API keys)              | Runner daemon API for work polling, events, heartbeats       |
| Instance      | (not fully shown)       | Instance-level middleware                                 | Platform instance metadata, tokens                           |
| Channels      | (not fully shown)       | `authMiddleware`                                          | Channel integrations (Slack, etc.), message ingestion        |
| CLI Auth      | (not fully shown)       | CLI auth session handshake                                 | CI/CD, CLI auth sessions                                     |
| Health        | (not shown)             | Usually open, health checks                               | Simple health monitoring endpoints                           |
| Apps          | `apps.ts`                | `authMiddleware`                                          | App registry and connection management                       |
| Container Config | `container-config.ts`  | `authMiddleware`, requires workspace context              | Container environment config for agents, proxy variables     |
| Gateway       | `gateway.ts`             | Generally public discovery routes                         | Gateway discovery (CA cert, proxy URL)                       |

These routes use middleware functions such as `authMiddleware`, `runnerAuth`, and `requireWorkspaceId` to enforce authentication and multitenancy. User auth leverages API keys or session cookies scoped to organizations and workspaces, enabling fine-grained resource isolation.

---

# Agents Routes (`agents.ts`)

The `agentRoutes` export implements the `/v1/agents` API surface for managing Agents and their properties. Agents represent sandboxed AI performers in OneCLI.

### Key Routes and Implementation

- `GET /agents`: Lists all agents in a workspace. Supports the optional query parameter `include=grants-summary` to include attach-list chips. Authenticated via `authMiddleware`. Invokes `listAgents` service for data.  
- `POST /agents`: Creates a new Agent after validating input with `createAgentSchema`. Checks for existing identifiers to guard quotas. Calls `createAgent` service passing the organization and user context to record grants.  
- `GET /agents/:agentId`: Retrieves detailed info on a single Agent. Calls `getAgentDetail` service.  
- `PATCH /agents/:agentId`: Updates Agent properties (name, hosted instructions, model override). Uses `updateAgentSchema` to validate.  
- `PUT /agents/:agentId/image`: Uploads and sets agent avatar binary data, restricting size and validating formats.  
- Several deprecated or removed routes return HTTP 410 with explanations.  

### Auth and Middleware

- All `/agents` routes require `authMiddleware` for authorized organization and workspace context, identified via bearer API token or session cookie.  
- Workspace ID resolution is mandatory, enforcing multi-tenant separation.

### Service Layer Calls

The route handlers call into the `agent-service.ts` module for the main persistence and validation logic. This service internally uses Prisma to query or modify the `Agent` table and related entities such as channels. It also manages agent activity status (`lastSeenAt`) and background work flags.

### Data Flow Diagram: Agents Request Processing

```mermaid
sequenceDiagram
  participant Client as "API Client (CLI/Web)"
  participant AgentRoute as "routes/agents.ts"
  participant AuthMW as "authMiddleware"
  participant AgentService as "services/agent-service.ts"
  participant DB as "@onecli/db (Prisma)"

  Client->>AgentRoute: HTTP Request /v1/agents (various methods)
  AgentRoute->>AuthMW: Check auth & workspace context
  AuthMW-->>AgentRoute: Authenticated with workspaceId
  AgentRoute->>AgentService: e.g. listAgents(workspaceId) or createAgent()
  AgentService->>DB: Prisma queries/updates
  DB-->>AgentService: Query results or write confirmation
  AgentService-->>AgentRoute: Domain object or error
  AgentRoute-->>Client: JSON response with agent data or error
```

**Sources:** [packages/api/src/routes/agents.ts:40-175](), [packages/api/src/services/agent-service.ts:40-158](), [packages/api/src/validations/agent.ts:33-84]()

---

# Container Config Routes (`container-config.ts`)

The Container Config API serves `/v1/container-config` and is the key endpoint that agent hosts query to get all environment and proxy configurations required to securely run their container sandboxes under OneCLI.

### Purpose

- Provides container runtime with fully composed environment variables including proxy URLs with attached tokens.  
- Supplies the CA certificate for gateway TLS interception packaging.  
- Controls injection points for secrets used by the gateway proxy.

### Authentication and Agent Resolution

- Secured by `authMiddleware` that requires a user session and workspace.  
- Uses the `resolveContainerConfigAgent` service to determine which Agent's configuration to generate.  
- Supports legacy workspace deployments with a "default" agent; otherwise requires explicit `agent` query parameter.  
- Returns actionable 404 errors if:
  - Agent identifier is not found (`AGENT_NOT_FOUND`).  
  - Agent parameter is missing with no legacy default, and there are agents (`AGENT_REQUIRED`).  
  - Workspace has zero agents (`NO_AGENTS`).

### Main Route Implementation

- `GET /container-config`: Authenticates user, resolves the agent, then calls `buildContainerConfig` service to assemble environment vars and CA cert.  
- Errors in loading CA cert respond with 503.  
- Unhandled errors respond with 500 and log server-side.

### Container Config Data Flow Diagram

```mermaid
sequenceDiagram
  participant SDK as "Agent SDK"
  participant Route as "routes/container-config.ts"
  participant AuthMW as "authMiddleware"
  participant ResolveAgent as "resolveContainerConfigAgent()"
  participant BuildConfig as "buildContainerConfig()"
  participant DB as "@onecli/db"

  SDK->>Route: GET /v1/container-config?agent=xyz
  Route->>AuthMW: Validate token/session
  AuthMW-->>Route: Provide workspaceId & userId
  Route->>ResolveAgent: resolveContainerConfigAgent(workspaceId, "xyz")
  ResolveAgent->>DB: agent.findFirst({identifier: "xyz"})
  DB-->>ResolveAgent: Agent entity or null
  ResolveAgent-->>Route: Resolution Result
  Route->>BuildConfig: buildContainerConfig(agent, workspaceId, ...)
  BuildConfig->>DB: Query injectable secrets, grants, etc.
  BuildConfig->>CAStore: Load CA certificate content
  BuildConfig-->>Route: Configuration object
  Route-->>SDK: 200 OK + JSON config
```

### Env Variables Included

- `HTTP_PROXY` and `HTTPS_PROXY` headers include the agent's access token for authenticated proxying.  
- `NODE_EXTRA_CA_CERTS` points to mounted CA cert location in the container.  
- `GIT_HTTP_PROXY_AUTHMETHOD` sets proxy auth method for Git tooling compatibility.  
- Placeholders for secrets environment variables (e.g., Anthropic keys) instruct the proxy to inject credentials.

**Sources:** [packages/api/src/routes/container-config.ts:23-135](), [packages/api/src/services/container-config-service.ts:1-114](), [packages/api/src/services/agent-service.ts:26-27]()

---

# Apps Routes (`apps.ts`)

The `appRoutes` module covers `/v1/apps` and related paths, handling the app registry and OAuth connections for external integration providers.

### Highlights

- `GET /apps`: Lists all apps and their connection status scoped to the workspace. Combines org-level and workspace-level app config data.  
- `GET /apps/connections`: Lists all OAuth app connections for the workspace/org.  
- `GET /apps/connections/:provider`: Lists connections filtered by provider.  
- `DELETE /apps/connections/:connectionId`: Disconnects an app connection. Supports legacy compatibility.

### Auth Requirements

All routes use `authMiddleware` and require workspace context to ensure per-tenant access control.

### Implementation Summary

The route handlers query the database, the app registry, and connection services. They merge workspace and organization scoped app configs and connections to provide a unified view. OAuth state management and callback origins are managed with helpers imported from `lib/oauth-state` and `lib/request-origin`.

**Sources:** [packages/api/src/routes/apps.ts:78-199]()

---

# Gateway Routes (`gateway.ts`)

The gateway routes provide the basic public discovery interface for clients looking for the Gateway's proxy URL and CA certificate.

- `GET /gateway`: Returns the deployment's gateway proxy URL. No authentication required.  
- `GET /gateway/ca`: Returns the PEM-encoded CA certificate file. Returns 503 if not yet generated.

This route is essential during client bootstrap, before authentication or workspace context is established.

**Sources:** [packages/api/src/routes/gateway.ts:1-44]()

---

# Runner Routes (`runner.ts`)

The runner routes implement the outbound-only API surface used by the Runner daemon (agent execution plane) to:

- Register itself (`POST /runner/register`, unauthenticated but token-checked).  
- Long-poll for work (`POST /runner/work`).  
- Submit events, heartbeats, tooling calls, and memory writes.

### Authentication

Uses specialized `runnerAuth` middleware that accepts only runner tokens (`rnr_` prefix). User API keys and sessions are not allowed here.

### Implementation Highlights

- The long poll endpoint for claiming due work (`POST /runner/work`) uses atomic claiming and dispatch patterns from the `due-work` service.  
- Handler calls into multiple services: sandboxes, turns, crons, attachments, SSH sessions.  
- Designed for high throughput and low latency polling cycles.

**Sources:** [packages/api/src/routes/runner.ts:126-180]()

---

# Authentication Requirements Summary Table

| Domain         | Auth Middleware | Access Scope                                        |
|----------------|-----------------|---------------------------------------------------|
| Agents         | `authMiddleware`| User session or API key scoped to workspace/org   |
| Container Config| `authMiddleware`| Workspace user session required                    |
| Apps           | `authMiddleware`| Workspace user session required                    |
| Runner         | `runnerAuth`    | Runner token only, no user API keys                |
| Gateway        | None            | Public discovery endpoints                          |
| Secrets/Grants | `authMiddleware`| Workspace scoped                                   |
| Policy         | `authMiddleware`| Workspace scoped                                   |
| Channels       | `authMiddleware`| Workspace scoped                                   |
| CLI Auth       | Varies          | Session handshake for CLI auth                      |

---

# Code Entities to Domain Mapping Diagrams

### 1. Natural Language Domains to Route Modules

```mermaid
graph LR
  AgentsDomain["Agents"] --> agentsTS["packages/api/src/routes/agents.ts"]
  ContainerConfigDomain["Container Config"] --> containerConfigTS["packages/api/src/routes/container-config.ts"]
  AppsDomain["Apps / OAuth Connections"] --> appsTS["packages/api/src/routes/apps.ts"]
  RunnerDomain["Runner Daemon API"] --> runnerTS["packages/api/src/routes/runner.ts"]
  GatewayDomain["Gateway Discovery"] --> gatewayTS["packages/api/src/routes/gateway.ts"]

  AgentsDomain -.-> AgentService["services/agent-service.ts"]
  ContainerConfigDomain -.-> ContainerConfigService["services/container-config-service.ts"]
  AppsDomain -.-> ConnectionService["services/connection-service.ts"]
  RunnerDomain -.-> DueWorkService["services/due-work.ts"]

  classDef domainFill fill:#eee,stroke:#333,stroke-width:1px;
  class AgentsDomain,ContainerConfigDomain,AppsDomain,RunnerDomain,GatewayDomain domainFill;
```

### 2. Agents Request Data Flow

```mermaid
sequenceDiagram
  participant Client as "HTTP Client"
  participant AgentsRoute as "routes/agents.ts"
  participant AuthMW as "authMiddleware"
  participant AgentSvc as "services/agent-service.ts"
  participant DB as "@onecli/db"

  Client->>AgentsRoute: Request /v1/agents
  AgentsRoute->>AuthMW: Validate session/API key
  AuthMW-->>AgentsRoute: WorkspaceId, OrgId validated
  AgentsRoute->>AgentSvc: listAgents(workspaceId)
  AgentSvc->>DB: Query Agent & Channels
  DB-->>AgentSvc: Results
  AgentSvc-->>AgentsRoute: Agent list enriched
  AgentsRoute-->>Client: JSON response
```

---

# Summary

This Route Catalog maps the major route modules in the OneCLI API control plane by domain, detailing their responsibilities, key routes, authentication requirements, and data flow. The key files inside `packages/api/src/routes` encapsulate distinct functionality, such as agent lifecycle management, container configuration provisioning, OAuth app handling, runner daemon communication, and gateway discovery.

Authentication is enforced per domain mostly via `authMiddleware` to require authorized workspace and organization context, except for the runner-specific surface, which uses runner-token-only `runnerAuth`. The catalog diagrams help bridge conceptual entities (Agent, Grant, Runner) to their actual code representations (route files, service functions). This guide aims to help developers rapidly understand where and how OneCLI’s HTTP API surfaces handle multi-tenant and agent management tasks with corresponding security controls.

**Sources:**  
- [packages/api/src/routes/agents.ts:1-175](),  
- [packages/api/src/services/agent-service.ts:1-170](),  
- [packages/api/src/routes/container-config.ts:1-137](),  
- [packages/api/src/services/container-config-service.ts:1-114](),  
- [packages/api/src/routes/apps.ts:1-199](),  
- [packages/api/src/routes/gateway.ts:1-44](),  
- [packages/api/src/routes/runner.ts:1-180]()

---

# Page: Web Server Actions & API Client

# Web Server Actions & API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-invalidate-cache.ts](apps/web/src/hooks/use-invalidate-cache.ts)
- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [apps/web/src/lib/api/attachments.ts](apps/web/src/lib/api/attachments.ts)
- [apps/web/src/lib/api/client.test.ts](apps/web/src/lib/api/client.test.ts)
- [apps/web/src/lib/api/client.ts](apps/web/src/lib/api/client.ts)
- [apps/web/src/lib/api/keys.ts](apps/web/src/lib/api/keys.ts)
- [apps/web/src/lib/api/types.ts](apps/web/src/lib/api/types.ts)
- [apps/web/src/lib/auth/use-post-auth-redirect.ts](apps/web/src/lib/auth/use-post-auth-redirect.ts)
- [apps/web/src/lib/cli-auth/api.test.ts](apps/web/src/lib/cli-auth/api.test.ts)
- [apps/web/src/lib/cli-auth/api.ts](apps/web/src/lib/cli-auth/api.ts)

</details>



This page documents the implementation of the Next.js server actions for managing secrets, agents, API keys, and app configuration within OneCLI's web dashboard. It further explains how context resolution and audit logging are integrated into these server actions. Finally, it details the browser-side typed API client, query keys for caching and state synchronization, and React hooks used by UI components.

---

## Purpose and Scope

OneCLI uses Next.js server actions as the primary interface for client-server interaction inside the web dashboard application. Server actions provide secure, scoped, and audited operations on core resources such as secrets, agents, and API keys. The browser-side API client complements this with strongly typed calls, error handling, and query key management to synchronize frontend state with backend data.

This page covers:
- Server action modules: secrets, agents, API keys, and context resolution.
- Audit wrapping of state-changing operations.
- Validation logic embedded in server actions.
- The API client layer: request methods, error handling, and workspace scoping.
- Query key schema used for caching in client hooks.
- Integration of the CLI authentication confirm endpoint.
  
All server actions rely on context resolution functions that authenticate users, enforce permissions, and scope workspace access, maintaining security and consistency throughout applications.

---

## 1. Server Actions Modules

Server actions are placed inside `apps/web/src/lib/actions/` and marked `"use server"`. They execute exclusively on the server, ensuring sensitive logic does not leak into client bundles.

### 1.1 Secrets Actions

Located in `secrets.ts`, this module manages workspace secrets, including listing, creating, updating, and deleting secrets. It also provides functions to validate third-party keys and retrieve installation info.

- **Context Resolution:** Each action calls `resolveWorkspaceContext()` to get `userId`, `userEmail`, and `workspaceId` scoped to the authorized workspace.
- **Audit Wrapping:** Mutations use `withAudit()` to record each action's metadata to audit logs.
- **Key Validation:** `validateAnthropicKey` and `validateOpenaiKey` perform external live API calls to verify keys' validity.
- **Install Info:** `getInstallInfo` ensures an API key exists for the workspace and returns URLs for app and API origins.

Key APIs include `getSecrets()`, `createSecret(input)`, `updateSecret(id, input)`, and `deleteSecret(id)`.

**Example of creation with audit:**

```typescript
export const createSecret = async (
  input: CreateSecretInput,
  options?: ResolveOptions,
) => {
  const { userId, userEmail, workspaceId } = await resolveWorkspaceContext(options);
  return withAudit(
    () => createSecretService({ workspaceId }, input, userId),
    (secret) => ({
      workspaceId,
      userId,
      userEmail,
      action: AUDIT_ACTIONS.CREATE,
      service: AUDIT_SERVICES.SECRET,
      metadata: { secretId: secret.id, name: input.name, type: input.type },
    }),
  );
};
```

---

### 1.2 Agents Actions

The `agents.ts` module handles agents lifecycle operations like listing agents, renaming, deleting, and token regeneration.

- **Listing:** `getAgents()` retrieves all agents for the current workspace.
- **Mutations:** `renameAgent()`, `deleteAgent()`, and `regenerateAgentToken()` wrap service calls with `withAudit()` for secure logging.
- **Consistent Context:** These actions use `resolveWorkspaceContext()` to ensure appropriate workspace membership and authorization.

---

### 1.3 API Key Actions

Located in `api-key.ts`, this module manages user API keys for workspace authentication.

- `getApiKey()` ensures an API key is available and records creation events.
- `regenerateApiKey()` invalidates the current and generates a new workspace API key with audit logging.

These actions also rely on `resolveWorkspaceContext()` for scoping.

---

## 2. Context Resolution and Authorization

Central to all server actions is `resolveWorkspaceContext()` in `resolve-user.ts`, which authenticates the user and determines the workspace within which actions execute.

### Workflow Overview:

```mermaid
graph LR
  A["getServerSession()"] --> B["Find user by externalAuthId"]
  B --> C{"User found?"}
  C -- Yes --> D["Enforce SSO session"]
  D --> E["Check x-workspace-id header"]
  E --> F{"Workspace access?"}
  F -- Allowed --> G["Return UserContext { userId, userEmail, orgId, workspaceId }"]
  F -- Denied --> H["Error: Access denied"]
  C -- No --> I["Sync or Upsert user by email"]
  I --> D
  H -.-> J["Throw authentication/authorization Error"]
```

- **User Lookup:** Based on external SSO or internal auth ID.
- **Identity Conflict Resolution:** For email clashes, tries to resolve gracefully.
- **SSO Enforcement:** Enforces enterprise SSO requirements.
- **Workspace Access:** Validates the user’s access bindings or admin role for the requested workspace.
- **Fallback:** Optionally falls back to default workspace if no header is present.

This ensures that each subsequent service call operates with correct tenancy and permission boundaries.

Sources: [apps/web/src/lib/actions/resolve-user.ts:54-129](), [apps/web/src/lib/actions/resolve-user.ts:155-216]()

---

## 3. Audit Service Wrapping

The `withAudit()` function (from `@onecli/api/services/audit-service`) wraps state-changing server actions to record detailed logs of user actions for governance and traceability.

Example pattern:

```typescript
return withAudit(
  () => serviceMethod(...),
  () => ({
    workspaceId,
    userId,
    userEmail,
    action: AUDIT_ACTIONS.DELETE,
    service: AUDIT_SERVICES.AGENT,
    metadata: { agentId },
  }),
);
```

This function triggers the underlying service and then logs an audit event with all relevant context, including user identity, workspace, and action metadata.

Sources: [apps/web/src/lib/actions/agents.ts:21-33](), [apps/web/src/lib/actions/secrets.ts:47-59](), [apps/web/src/lib/actions/api-key.ts:33-45]()

---

## 4. Browser-side Typed API Client

The client API layer, located in `apps/web/src/lib/api/client.ts`, wraps fetch calls to OneCLI API with typed helpers and consistent error handling.

### Features:

- **Explicit Workspace Scoping:** Headers optionally add `X-Workspace-Id` for requests without URL-scoped workspace.
- **JSON Verbs:** `apiGet<T>`, `apiPost<T>`, `apiPatch<T>`, `apiPut<T>`, and `apiDelete()` wrap `apiFetch` with JSON handling.
- **Error Handling:** `refusal()` and `refusalMessage()` parse API error responses, extracting meaningful messages or defaulting to HTTP status text.
- **ApiError Exception Class:** Allows catching and handling API errors explicitly based on HTTP status code.

Example use:

```typescript
const data = await apiGet<MyType>("/v1/agents");
```

This pattern simplifies front-end data fetching with consistent authorization and error semantics.

Sources: [apps/web/src/lib/api/client.ts:1-126]()

---

### 4.1 CLI Authentication API Client

Special handling exists for CLI authentication in `cli-auth/api.ts`. The confirmation endpoint sends a device auth code and workspace ID as a header.

- Uses raw `apiFetch` to set custom header: `X-Workspace-Id`.
- Parses refusal bodies using `refusalMessage()` to provide user-friendly error messages.
- Demonstrated correct header usage and error propagation in Vitest tests.

Sources: [apps/web/src/lib/cli-auth/api.ts:1-45](), [apps/web/src/lib/cli-auth/api.test.ts:1-52]()

---

## 5. Query Keys and React Hooks for Caching

The API client’s query keys are defined in `apps/web/src/lib/api/keys.ts`. These keys structure cache namespaces for React query integrations.

### Key Structure Example:

```typescript
export const queryKeys = {
  agents: {
    root: () => ["agents"] as const,
    all: () => [...queryKeys.agents.root(), getOrgId(), getWorkspaceId()] as const,
    list: () => [...queryKeys.agents.all(), "list"] as const,
    detail: (agentId: string) => [...queryKeys.agents.all(), "detail", agentId] as const,
    // Workspace-targeted keys outside URL scope:
    forWorkspace: (workspaceId: string) =>
      [...queryKeys.agents.root(), "for-workspace", workspaceId] as const,
  },
  secrets: {
    all: () => ["secrets", getOrgId(), getWorkspaceId()] as const,
    list: () => [...queryKeys.secrets.all(), "list"] as const,
  },
  apiKey: {
    // (Not fully shown, but follows similar scoped pattern)
  },
  // Other domains: conversations, attachments, policy, workspaces, etc.
};
```

These ensure cache invalidation and synchronization respect organizational and workspace scoping.

---

### Diagram: Client UI to Server Actions Mapping

```mermaid
graph TB
  subgraph "Client Components (NL Space)"
    AgentsUI["AgentsContent<br/>(agents-content.tsx)"]
    SecretsUI["SecretsList<br/>(secrets-list.tsx)"]
    ApiKeyUI["ApiKeyCard<br/>(api-key-card.tsx)"]
  end

  subgraph "Server Actions Layer (Code Entity Space)"
    AgentsActions["getAgents(), renameAgent(), deleteAgent()<br/>@/lib/actions/agents"]
    SecretsActions["getSecrets(), createSecret(), updateSecret()<br/>@/lib/actions/secrets"]
    ApiKeyActions["getApiKey(), regenerateApiKey()<br/>@/lib/actions/api-key"]
    ResolveContext["resolveWorkspaceContext()<br/>@/lib/actions/resolve-user"]
    AuditWrap["withAudit()"]
  end

  AgentsUI -->|calls| AgentsActions
  SecretsUI -->|calls| SecretsActions
  ApiKeyUI -->|calls| ApiKeyActions

  AgentsActions --> ResolveContext
  SecretsActions --> ResolveContext
  ApiKeyActions --> ResolveContext

  AgentsActions --> AuditWrap
  SecretsActions --> AuditWrap
  ApiKeyActions --> AuditWrap
```

---

### Diagram: API Client to API Server Request Flow

```mermaid
sequenceDiagram
  participant UI as React Component (Browser)
  participant APIClient as apiGet/apiPost/... (api/client.ts)
  participant APIServer as OneCLI API Server

  UI->>APIClient: Calls typed fetch method (e.g. apiGet("/v1/secrets"))
  APIClient->>APIServer: Fetch HTTP request with X-Workspace-Id header
  APIServer->>APIClient: JSON response or error
  APIClient->>UI: Return typed data or throw ApiError
```

---

## Summary

- Next.js **server actions** implement scoped, audited workspace operations for secrets, agents, and API keys in the web dashboard.
- **Context resolution** tightly binds actions to authenticated users with validated workspace access.
- The **audit service** logs all changes consistently.
- A strongly typed **API client** abstracts fetch calls with error handling and workspace scoping.
- The **query keys** schema organizes client cache keys for React hooks.
- CLI authentication uses a specialized API client with custom headers and error parsing.

Together, these layers provide a secure, consistent, and developer-friendly interface between the OneCLI web dashboard UI and backend data and services.

---

## References and Sources

- `apps/web/src/lib/actions/secrets.ts:1-200`  
- `apps/web/src/lib/actions/agents.ts:1-68`  
- `apps/web/src/lib/actions/api-key.ts:1-46`  
- `apps/web/src/lib/actions/resolve-user.ts:1-206`  
- `apps/web/src/lib/api/client.ts:1-127`  
- `apps/web/src/lib/api/keys.ts:1-154`  
- `apps/web/src/lib/cli-auth/api.ts:1-46`  
- `apps/web/src/lib/cli-auth/api.test.ts:1-53`

---

# Page: Activity, Audit & Telemetry

# Activity, Audit & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/instrumentation.ts](apps/web/src/instrumentation.ts)
- [packages/api/src/lib/llm-hosts.ts](packages/api/src/lib/llm-hosts.ts)
- [packages/api/src/middleware/auth/api-key.ts](packages/api/src/middleware/auth/api-key.ts)
- [packages/api/src/middleware/auth/resolve.ts](packages/api/src/middleware/auth/resolve.ts)
- [packages/api/src/routes/user.ts](packages/api/src/routes/user.ts)
- [packages/api/src/services/api-key-service.ts](packages/api/src/services/api-key-service.ts)
- [packages/api/src/services/audit-service.ts](packages/api/src/services/audit-service.ts)
- [packages/api/src/services/request-log-service.test.ts](packages/api/src/services/request-log-service.test.ts)
- [packages/api/src/services/request-log-service.ts](packages/api/src/services/request-log-service.ts)

</details>



This page documents the technical implementation of OneCLI's Activity, Audit, and Telemetry systems. These systems collectively provide request logging, LLM host classification, audit event modeling, and instrumentation that powers dashboards and activity views in the web UI. The service supports fine-grained, multi-tenant visibility for observability, compliance, and troubleshooting.

---

## Purpose and Scope

The "Activity, Audit & Telemetry" components are designed to capture detailed metadata about all operations, including inbound requests proxied by the gateway, policy decisions, LLM traffic classification, user actions, and state changes across the platform. This data enables:

- Real-time and historical activity inspection in the dashboard.
- Security audit trails and compliance records.
- Policy enforcement feedback loops.
- Human-in-the-loop approval workflows.
- System-wide instrumentation for monitoring and debugging.

These components span from the Rust gateway capturing request events asynchronously, through the API services linking telemetry to persistent audit logs, to front-end views that consume these records with appropriate security-driven redaction.

---

## 1. Request Log Service and LLM Host Classification

OneCLI's request logging captures proxy and agent outbound request metadata at scale without blocking request handling. A classification system identifies known LLM provider hosts to separate AI traffic from general usage for analysis and filtering.

### 1.1. Request Log Schema and Classification

- **Schema:** Request logs record essential request data such as HTTP method, host, path, status, latency, credential injection count, and matched policy rule IDs. The shape is defined by `RequestLogEntry` in `packages/api/src/services/request-log-service.ts` [lines 6-25]().

- **LLM Host Classification:** The system determines if a request targets a known LLM provider based on hostname fragment matching against the list in `LLM_HOST_FRAGMENTS` (e.g., `"anthropic.com"`, `"openai.com"`). This list is maintained in `packages/api/src/lib/llm-hosts.ts` and coordinated with gateway-side Rust code to stay consistent [lines 3-18]().

### 1.2. Key Helper Functions

The request log service provides granular predicate helpers to characterize request outcomes and approval statuses:

- `isBlockedRequest()`, `isRateLimitedRequest()` check policy decision outcomes.
- `isApprovalPending()`, `isApprovalApproved()`, `isApprovalDenied()` interpret approval state from stored metadata.
- `getMatchedRuleName()` and `getMatchedRuleScope()` extract policy rule details for display, normalizing legacy scope names like `"project"` to `"workspace"` [lines 31-151]().

These helpers parse `extraData`, a flexible JSON blob containing raw decision data stored by gateway instrumentation.

### 1.3. Filtering Logic for Dashboards

The service supports server-side filters for dashboard queries in `buildActivityWhere()` tested in `request-log-service.test.ts`. For example:

- `"all"`: returns all request logs.
- `"blocked"`: filters to status codes >= 400.
- `"hide-llm"`: excludes all known LLM hosts to filter out AI-provider traffic for clearer user activity views.

This filtering uses chained Prisma where clauses combining workspace tenancy scope and host exclusion based on `LLM_HOST_FRAGMENTS` [lines 46-97]().

---

## 2. Audit Log Model and Recorded Actions

Audit logs capture deliberate user and system state changes for permanent record keeping. They serve compliance and forensic needs distinct from gateway request logs.

### 2.1. Audit Action and Service Types

Audit events are recorded with an enumerated action type (`create`, `update`, `delete`, etc.) and a service domain (`agent`, `secret`, `policy`, `grant`, `api-key`, etc.) to categorize audit rows (see `AUDIT_ACTIONS` and `AUDIT_SERVICES` in `packages/api/src/services/audit-service.ts`) [lines 10-107]().

Common audit actions include:

- `CREATE`, `UPDATE`, `DELETE` for resource lifecycle.
- `APPROVE` / `DENY` to log human approval decisions.
- `INVITE` / `ACCEPT` for team membership changes.
- `MINT` for SSH certificate issuance.

Audit sources identify event provenance: user app, API, or specialized identities like SSO JIT joins.

### 2.2. Audit Event Recording Function

The core function `recordAuditEvent()` expects parameters including userId, userEmail, action, service, status, optional metadata, and organization/workspace scope. It writes a new row to the `auditLog` table, attaching safe JSON metadata and performing related cache invalidation if necessary [lines 152-225]().

The audit service logs all sensitive changes throughout OneCLI, enabling detailed trails for all critical operations.

---

## 3. Instrumentation for Dashboards and Activity Views

Instrumentation stitches telemetry and audit data into actionable views in dashboards.

### 3.1. Next.js Instrumentation Hook

In the Next.js web app (`apps/web/src/instrumentation.ts`), startup instrumentation includes:

- A production-only patch that routes all `console.*` calls through a `pino` structured JSON logger with timestamp and log-level formatting.
- Reporting configured external origins for diagnostic visibility.
- Edition feature initialization that ensures platform role resolver and service hooks are available for consistent authorization enforcement.

In development mode, console methods remain pristine for readability [lines 3-59]().

### 3.2. Activity Dashboard Integration

The dashboard leverages the API-layer request log service to expose filters and detail views. It respects strict multi-tenant security requirements:

- Organization-level matched policy rules are redacted from logs unless the viewer is an org admin or owner.
- Rule names and logical IDs linked to request logs are visible only to authorized viewers.
- Legacy data uses on-the-fly scope normalization (`project` → `workspace`) to avoid costly migrations.

These redactions and filtering allow safe exposure of policy decisions while preserving user privacy and minimizing information leakage [packages/api/src/services/request-log-service.ts:158-170]().

---

## 4. Human-in-the-Loop Approval Workflow

The telemetry system tightly integrates with the approval mechanism:

- Requests held for approval record a `RequestDecision::ApprovalPending` state when first logged.
- Approved or denied requests emit a follow-up event, tracking user action with timestamps.
- Helpers like `getApprovalDecision()` parse these states from requests logs' `extraData`.
- The audit log separately records explicit approval or denial actions for accountability.

This coupled audit and telemetry model enables rich observability for sensitive or rate-limited calls requiring human intervention [apps/gateway/src/telemetry_core.rs:17-45](), [packages/api/src/services/request-log-service.ts:67-79]().

---

## 5. Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    NL["Natural Language Entities"]

    NL -->|Represents| GatewayReq["Gateway Request & Telemetry"]
    NL -->|Represents| AuditEvent["Audit Event / User Action"]
    NL -->|Represents| Dashboard["Dashboard Activity View"]

    subgraph Gateway Proxy (Rust)
      GW_TELEMETRY["telemetry_core::RequestEvent"]
      GW_DISPATCH["telemetry_core::on_request()"]
      GW_MPSC["SENDER (mpsc channel)"]
      GW_BATCH["collect_batch()"]
    end

    subgraph API Layer (Node.js / TypeScript)
      API_REQLOG["request-log-service: RequestLogEntry"]
      API_AUDIT["audit-service: recordAuditEvent()"]
      DB_AUDITLOG["Prisma: auditLog table"]
      DB_REQLOG["Prisma: requestLog table"]
      ROLE_RESOLVER["RoleResolver (getRoleResolver())"]
      LLM_HOSTS["LLM_HOST_FRAGMENTS"]
      API_FILTER["buildActivityWhere()"]
    end

    subgraph Web Dashboard
      NEXT_INSTR["web/src/instrumentation.ts"]
      DASHBOARD_VIEW["Activity Dashboard Views"]
    end

    GatewayReq --> GW_TELEMETRY
    GW_TELEMETRY --> GW_DISPATCH
    GW_DISPATCH --> GW_MPSC
    GW_MPSC --> GW_BATCH
    GW_BATCH --> DB_REQLOG

    AuditEvent --> API_AUDIT
    API_AUDIT --> DB_AUDITLOG

    API_REQLOG -- Stored logs --> DB_REQLOG
    API_REQLOG -- Uses--> LLM_HOSTS
    API_REQLOG -- Role checks --> ROLE_RESOLVER

    Dashboard --> API_REQLOG
    NEXT_INSTR --> Dashboard

    subgraph Notes
      style LLM_HOSTS fill:none,stroke-dasharray: 5 5
      style ROLE_RESOLVER fill:none,stroke-dasharray: 5 5
    end
```

*This diagram shows how natural language concepts of requests, audit events, and dashboards map to key code entities across Rust gateway instrumentation, API-layer services, database storage, and web dashboard components.*

---

## 6. Code Entities to Natural Language Mapping

```mermaid
graph TD
    Gateway["apps/gateway"]
    ApiServices["packages/api/src/services"]
    Dashboard["apps/web"]

    Gateway -->|emits event| RequestEvent["RequestEvent struct"]
    RequestEvent -->|sent async| mpscSender["SENDER mpsc channel"]

    ApiServices -->|logs requests| RequestLogEntry["RequestLogEntry"]
    ApiServices -->|records audit| AuditService["recordAuditEvent()"]
    ApiServices -->|classifies hosts| LLMHosts["LLM_HOST_FRAGMENTS"]
    ApiServices -->|filters logs| ActivityFilter["buildActivityWhere()"]

    Dashboard -->|instrumentation| InstrumentationHook["web/src/instrumentation.ts"]
    Dashboard -->|queries| RequestLogSvc["request-log-service.ts"]

    RequestEvent --- RequestLogEntry 
    AuditService --- AuditNaturalLang["Audit Log Model"]
    LLMHosts --- NaturalLang["LLM Host Classification"]
```

*This diagram links implementation modules and key classes/functions back into natural language descriptions of what they realize, emphasizing gateway-to-API to UI telemetry flow.*

---

## References and Further Details

- The `request-log-service.ts` is the primary typescript module defining the request log shape, filtering, and multi-tenant redaction rules [packages/api/src/services/request-log-service.ts:1-175]().

- The audit service constants and recording are defined in `audit-service.ts`, where comprehensive action and service codes are enumerated [packages/api/src/services/audit-service.ts:10-224]().

- Gateway Rust telemetry code asynchronously sends structured `RequestEvent`s into a bounded channel to avoid blocking, facilitating eventual batch persistence [apps/gateway/src/telemetry_core.rs:13-132]().

- The LLM host classification resides in `lib/llm-hosts.ts` providing a trusted source of truth for known AI model provider hostnames [packages/api/src/lib/llm-hosts.ts:1-18]().

- Next.js server instrumentation patches console logging to pino JSON format for production observability in `apps/web/src/instrumentation.ts` [lines 3-59]().

---

# Summary

The Activity, Audit & Telemetry system is a structured, multi-layered logging and event system integrated from gateway through API to dashboard. It holistically captures:

- Detailed request metadata including policy decisions and injection counts.
- LLM provider classification to isolate AI traffic.
- Robust audit trails covering critical user and system state changes.
- Multi-tenant-aware redaction and filtering ensuring data privacy.
- Instrumentation hooks producing well-structured logs consumable by observability tools.

These components provide essential observability and compliance capabilities for secure, accountable management of AI-powered sandboxed agents in OneCLI.

---

### Sources:

- `packages/api/src/services/request-log-service.ts:1-175`  
- `packages/api/src/services/audit-service.ts:10-225`  
- `packages/api/src/lib/llm-hosts.ts:1-18`  
- `apps/web/src/instrumentation.ts:3-59`  
- `apps/gateway/src/telemetry_core.rs:13-132`  
- `packages/api/src/services/request-log-service.test.ts:46-97`

---

# Page: Enterprise Features

# 14. Enterprise Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap](packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/licensing/ee-boundary.ts](packages/api/src/licensing/ee-boundary.ts)

</details>



This section provides a high-level overview of the licensed enterprise capabilities in OneCLI, organized under the `ee/` directory. These features are gated behind the OneCLI Enterprise License, which defines clear boundaries between free and commercial editions. Here, we outline the enterprise concepts, the licensing enforcement within the codebase, and how the enterprise capabilities fit into the overall OneCLI platform. For detailed technical deep-dives, this page links to dedicated child pages covering key enterprise sub-domains.

---

## 14.1. Introduction to Enterprise Features and Licensing

OneCLI has a dual licensing model:

- **Apache 2.0 License** for the majority of the codebase, allowing open-source use and self-hosting in production without restrictions.
- **OneCLI Enterprise License** specific to the `ee/` directories which contain features for enterprise customers. These features require a valid enterprise subscription for production usage.

The enterprise licensed code resides exclusively under these subpaths:

- `apps/web/src/ee/`
- `packages/api/src/ee/`
- `apps/gateway/crates/ee/`

Each `ee/` directory contains notices pointing to the `LICENSE-ENTERPRISE` at the repo root, which enumerates the rights and restrictions.

The licensing boundary is strongly enforced in the codebase via automated tests to prevent accidental dependency violations. The rules are:

1. Only enterprise (or hosted) code lives under the licensed roots.
2. Shared code must never import licensed code, except at declared seams.
3. Licensed code can import shared code freely.

Special allowances called **seams** are explicitly declared junctions where selected files in shared code import enterprise modules. These seams are pinned and reviewed manually to carefully control coupling between free and enterprise code.

This architecture ensures that the free/self-hosted edition remains fully open source with no embedded enterprise code, while enabling a clean separation of advanced features available only in the commercial edition.

```mermaid
flowchart TD
  subgraph "Licenses"
    Apache["Apache 2.0 Licensed Code (Free Edition)"]
    Enterprise["Enterprise Licensed Code (ee/)"]
  end
  
  subgraph "Repo Structure"
    WEB_EE["apps/web/src/ee/"]
    API_EE["packages/api/src/ee/"]
    GATEWAY_EE["apps/gateway/crates/ee/"]
  end
  
  Apache -->|Imports allowed| WEB_EE
  Apache -.->|Only at seams| Enterprise
  WEB_EE --> Enterprise
  API_EE --> Enterprise
  GATEWAY_EE --> Enterprise

  classDef enterprise fill:#f9f,stroke:#333,stroke-width:2px
  class Enterprise,WEB_EE,API_EE,GATEWAY_EE enterprise
```

Sources:  
- `packages/api/src/licensing/ee-boundary.ts:1-108`  
- `packages/api/src/licensing/ee-boundary.test.ts:1-130`  
- `LICENSE-ENTERPRISE:1-78`  
- `apps/web/src/ee/LICENSE:1-16`  
- `packages/api/src/ee/LICENSE:1-16`

---

## 14.2. Enterprise Capabilities Overview

The enterprise features add advanced capabilities essential for large organizations:

- **Enterprise Identity & Access Management**: Integration with corporate Identity Providers for SSO, Just-In-Time (JIT) user provisioning, and SCIM token management. They enable group-based workspace access control and session enforcement.

- **Granular Access Control**: Fine-tuned Role-Based Access Control (RBAC) and policies that allow granular permissioning within workspaces and agents, essential for enterprise compliance.

- **Billing & Subscription Management**: Support for Stripe billing and AWS Marketplace subscription flows. This includes routes for marketplace registration and fulfillment, control plane edition gates that restrict feature usage based on subscription, and enforcement of budgets and quotas.

Enterprise capabilities enforce these product distinctions throughout the user experience, API routes, and internal services, seamlessly gating access depending on edition and active subscriptions.

For comprehensive technical details and implementation, these topics are covered in dedicated child pages:

- [SSO, SCIM & Granular Access](#14.1) — Enterprise identity and access controls including SSO, JIT provisioning, SCIM integration, group-based workspace authorization, and session enforcement.
- [Billing & AWS Marketplace](#14.2) — Subscription flows, Stripe and AWS Marketplace integration, marketplace routes, edition gate logic, and enforcement of subscription budgets.

---

## 14.3. Enterprise Licensing Enforcement in the Codebase

The enforcement of the enterprise boundary is implemented as follows:

- The enterprise code is physically located only under the `ee/` directories listed in the `LICENSE-ENTERPRISE` file.
- Shared code **never imports** enterprise code at runtime, except at unique junctions called **seams** which are explicitly declared in the file `packages/api/src/licensing/ee-boundary.ts`.
- These seams are pinned to an exact count and reason, so any addition or removal triggers strict review.
- A suite of tests in `packages/api/src/licensing/ee-boundary.test.ts` runs on every push to ensure no new imports violate the license boundary rules.
- Dynamic `import()` or `next/dynamic` calls to enterprise code are also enumerated and pinned to controlled dynamic seam declarations.
- Mirrors of enterprise logic into free code (rare cases) must include explicit license notices linking back to the enterprise terms.

This architecture prevents accidental leakage of commercial code into the open-source free edition and enables precise gating of enterprise functionality.

```mermaid
graph LR
  API_AppTS["packages/api/src/app.ts"]
  WEB_AppRoutes["apps/web/src/app/** files"]
  API_ServerSrc["apps/api-server/src/**"]
  GATEWAY_Main["apps/gateway/crates/onecli-gateway/**"]
  GATEWAY_Proxy["apps/gateway/crates/proxy/**"]
  GATEWAY_Policy["apps/gateway/crates/policy-engine/**"]
  GATEWAY_Server["apps/gateway/crates/server/**"]

  API_AppTS -->|Mounts licensed org routes| "packages/api/src/ee/org_routes.rs"
  WEB_AppRoutes -->|Re-export licensed pages| "apps/web/src/ee/*"
  API_ServerSrc -->|Mounts SCIM app, billing jobs| "packages/api/src/ee/billing/*"
  GATEWAY_Main -->|Wires licensed backend| "apps/gateway/crates/ee/*"
  GATEWAY_Proxy -->|Calls licensed features| "apps/gateway/crates/ee/*"
  GATEWAY_Policy -->|Reads licensed policy scopes| "apps/gateway/crates/ee/*"
  GATEWAY_Server -->|Mounts org-scoped routes| "apps/gateway/crates/ee/org_routes.rs"
```

Sources:  
- `packages/api/src/licensing/ee-boundary.ts:49-108`  
- `packages/api/src/licensing/ee-boundary.test.ts:67-130`  

---

## 14.4. How Enterprise Features Integrate into the Platform

The enterprise features integrate deeply into the key platform components:

- **API Control Plane**  
  Enterprise routes under `packages/api/src/ee` provide extended APIs for SSO connections, SCIM tokens, subscription management, billing info, and policy enforcement. These are mounted conditionally by the API server.

- **Web Dashboard**  
  The web UI under `apps/web/src/ee` includes pages and components gated by license and subscription status. It supports enterprise admin functions such as org-level SSO setup, group management, billing overview, quota warnings, and workspace granular access.

- **Gateway**  
  The Rust gateway injects enterprise-aware logic during request processing, including granular access enforcement, budget tracking, and filtering based on subscription. This code lives inside the `ee` crate (`apps/gateway/crates/ee`).

- **Billing System**  
  Billing integrates tightly with subscription status and edition gating, optionally tied to AWS Marketplace registration and Stripe billing flows. Quotas and budgets are enforced at the gateway and control plane layers.

These components work together to provide a unified enterprise experience where SSO, access policies, subscription gating, and compliance monitoring occur transparently to the end user.

```mermaid
flowchart LR
  subgraph Platform Components
    Web[Web Dashboard<br/>`apps/web/src/ee`]
    API[API Control Plane<br/>`packages/api/src/ee`]
    GW[Gateway (Rust)<br/>`apps/gateway/crates/ee`]
    Billing[Billing Module<br/>Integrated in API & Web]
  end

  Web -- Uses APIs for enterprise data --> API
  API -- Applies edition gates and policies --> GW
  Billing -- Tracks & enforces subscription --> API & GW
  GW -- Enforces granular access & budget --> (Outbounds via Proxy)

  classDef enterprise fill:#f9f,stroke:#333,stroke-width:2px
  class Web,API,GW,Billing enterprise
```

Sources:  
- `README.md:26-129`  
- `packages/api/src/licensing/ee-boundary.ts:59-108`  
- `packages/api/src/ee/LICENSE:1-16`  
- `apps/web/src/ee/LICENSE:1-16`

---

## 14.5. Summary and Child Pages

The OneCLI enterprise features provide critical capabilities for organizations requiring enterprise-grade identity integration, fine-grained access control, and subscription management. They are cleanly separated into `ee/` folders protected by the OneCLI Enterprise License and enforced by robust automation in the code.

The key subdomains within enterprise features are covered in these child pages, which contain the detailed technical and usage documentation:

- **[SSO, SCIM & Granular Access](#14.1)**  
  Covers identity provider integrations (SSO, JIT provisioning), SCIM token management, group-based workspace access controls, and enforcement of session policies.

- **[Billing & AWS Marketplace](#14.2)**  
  Details the billing workflows with Stripe and AWS Marketplace, edition gating in API routes, marketplace registration and fulfillment, and budget enforcement mechanisms.

For those maintaining or extending OneCLI, these pages provide the implementation specifics and usage instructions to leverage enterprise features effectively.

---

# References and Further Reading

- OneCLI Enterprise License Terms: `LICENSE-ENTERPRISE`  
- Enterprise licensing boundary enforcement: `packages/api/src/licensing/ee-boundary.ts`  
- Boundary enforcement tests: `packages/api/src/licensing/ee-boundary.test.ts`  
- Enterprise code notices in `ee/` folders:  
  - `apps/web/src/ee/LICENSE`  
  - `packages/api/src/ee/LICENSE`  
- Official repository README: `README.md` (lines 1-130)  

---

*End of "Enterprise Features" section.*

---

# Page: SSO, SCIM & Granular Access

# 14.1 SSO, SCIM & Granular Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/actions/agents.ts](apps/web/src/lib/actions/agents.ts)
- [apps/web/src/lib/actions/api-key.ts](apps/web/src/lib/actions/api-key.ts)
- [apps/web/src/lib/actions/resolve-user.ts](apps/web/src/lib/actions/resolve-user.ts)
- [apps/web/src/lib/actions/secrets.ts](apps/web/src/lib/actions/secrets.ts)
- [apps/web/src/lib/auth/login-content.tsx](apps/web/src/lib/auth/login-content.tsx)
- [apps/web/src/lib/auth/types.ts](apps/web/src/lib/auth/types.ts)
- [packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap](packages/api/src/licensing/__snapshots__/ee-boundary.test.ts.snap)
- [packages/api/src/licensing/ee-boundary.ts](packages/api/src/licensing/ee-boundary.ts)
- [packages/db/prisma/migrations/20260322200000_add_resend_bad_emails_and_resend_webhooks/migration.sql](packages/db/prisma/migrations/20260322200000_add_resend_bad_emails_and_resend_webhooks/migration.sql)
- [packages/db/prisma/migrations/20260322210000_pluralize_table_names/migration.sql](packages/db/prisma/migrations/20260322210000_pluralize_table_names/migration.sql)

</details>



This page documents the enterprise identity features implemented in OneCLI, focusing on Single Sign-On (SSO) connections and Just-In-Time (JIT) provisioning, SCIM token management, group-based workspace access controls, and session enforcement mechanisms. These capabilities enable authorized identity federation, automated user and group synchronization, and fine-grained access management tailored for enterprise-grade security and compliance requirements.

---

## Purpose and Scope

OneCLI's enterprise identity system provides seamless integration with external identity providers via SSO protocols, enabling users to authenticate using their corporate credentials. It enforces workspace-specific access permissions based on group memberships synchronized via SCIM (System for Cross-domain Identity Management), allowing organizations to centrally govern who can access which workspace resources and with what roles.

This system also implements session enforcement to ensure that sessions comply with organizational SSO policies (e.g., forcing reauthentication or blocking access if SSO requirements fail). The core functionalities include:

- SSO connections setup and metadata management
- JIT user provisioning with identity conflict resolution
- SCIM token issuance and management for group synchronization
- Enforcement of workspace access based on group membership and role mappings
- Session enforcement and denial handling based on SSO status

---

## Key Concepts and Components

### 1. SSO Connections and JIT Provisioning

SSO integration in OneCLI is built around the following mechanisms:

- **ExternalAuthId linkage**: Users are linked to their SSO identities via a unique `externalAuthId` field stored in the user database. This linkage allows recognition of federated users on subsequent logins.

- **Identity Conflict Resolution**: When a federated user logs in, and a local user already exists with the same email but a different `externalAuthId`, OneCLI resolves potential identity conflicts by invoking `resolveIdentityConflict`. This function determines if the login attempt should be rejected or accepted, preventing account overlap or takeover.

- **Just-In-Time (JIT) Provisioning**: If a user authenticated by SSO is not yet provisioned in OneCLI, the system creates a user record and associates them with an organization and a default workspace automatically. This provisioning step happens transparently during login.

- **Session Enforcement**: Upon authentication, the session undergoes SSO enforcement checks via `enforceSsoSession`, which may deny access if the SSO session is invalid, expired, or does not meet policy requirements.

These mechanisms are implemented in the user context resolution code, primarily inside the `resolveAuthenticatedUser` function in `apps/web/src/lib/actions/resolve-user.ts`. It calls the `ensureSsoJitMembership` service to perform JIT provisioning after identity conflict resolution succeeds.

---

### 2. Workspace and Group-Based Access

OneCLI organizes user access on two hierarchical levels:

- **Organizations**: Represent a company or team entity.
- **Workspaces**: Sub-divisions within an organization representing project scopes.

Users must have an active membership in an organization and a workspace access binding to perform actions within a workspace.

Access to workspaces is controlled by:

- **Workspace Access Bindings**: Direct or group-based bindings grant users permissions for given workspaces.
- **Group Membership & SCIM Sync**: Groups synchronized via SCIM tokens map to workspace access bindings enabling enterprise admins to manage workspace roles through their identity provider.

The function `resolveWorkspaceContext` in `apps/web/src/lib/actions/resolve-user.ts` verifies workspace access based on:

- The `x-workspace-id` header for targeted workspace context resolution.
- Permissions granted via workspace bindings or organization-wide admin roles.

---

### 3. SCIM Token Management

SCIM allows external identity providers to synchronize group memberships with OneCLI. Tokens used for SCIM API authorization are managed securely and independently of user sessions.

---

### 4. Session Enforcement and Denial

During user context resolution, session enforcement is applied:

- The function `enforceSsoSession` validates that the SSO session aligns with organizational requirements.
- If enforcement fails, an error with denial details is thrown, preventing unauthorized access.
- This enforcement ensures compliance with enterprise SSO mandates.

---

## Data Flow and Implementation Details

### User Login and Context Resolution Flow

```mermaid
flowchart TD
  subgraph Web Server
    A[Receive User Session] --> B[resolveAuthenticatedUser()]
    B -->|Check externalAuthId| C{User Found?}
    C -->|No| D[Check user email collision]
    D --> E[resolveIdentityConflict()]
    E -->|Reject| F[Throw Identity Conflict Error]
    E -->|Accept| G[Upsert user with externalAuthId]
    G --> H[ensureSsoJitMembership()]    
    H --> I[Create org & workspace if none present]
    C -->|Yes| J[enforceSsoSession()]
    J -->|Deny| K[Throw Session Denial Error]
    J -->|Allow| L[resolveWorkspaceContext()]
    L --> M{Workspace Access?}
    M -->|Yes| N[Return UserContext: userId, orgId, workspaceId]
    M -->|No| O[Throw Access Denied]
  end
```

- On login, the session's external identity is checked and linked to a user account.
- Conflicts are resolved, or new users are provisioned JIT.
- The system enforces SSO session validity.
- Workspace context is resolved via header or default workspace with access binding verified.
- User context including org and workspace info is returned for secured API/server actions.

### SSO, JIT Provisioning, Workspace Access - Code Mappings

```mermaid
graph TB
  subgraph Actions Layer
    resolveWorkspaceContext["resolveWorkspaceContext()"]
    resolveAuthenticatedUser["resolveAuthenticatedUser()"]
    enforceSsoSession["enforceSsoSession()"]
    ensureSsoJitMembership["ensureSsoJitMembership()"]
    hasWorkspaceAccessBinding["hasWorkspaceAccessBinding(userId, workspaceId)"]
  end
  subgraph API Layer
    authorizationService["authorization-service.ts"]
    identityConflict["identity-conflict.ts"]
    ssoJitService["jit-service.ts"]
    ssoEnforcement["sso-enforcement.ts"]
  end
  resolveWorkspaceContext --> enforceSsoSession
  enforceSsoSession --> ssoEnforcement
  resolveAuthenticatedUser --> ensureSsoJitMembership
  ensureSsoJitMembership --> ssoJitService
  resolveWorkspaceContext --> hasWorkspaceAccessBinding
  hasWorkspaceAccessBinding --> authorizationService
  resolveAuthenticatedUser --> identityConflict
```

This diagram shows function calls and their corresponding service module origins within the codebase for core enterprise identity logic.

---

## Code Highlights

- **resolveAuthenticatedUser()** performs:
  - Session validation with `getServerSession()`
  - User lookup by `externalAuthId`
  - Email collision check with conflict resolution (`resolveIdentityConflict`)
  - JIT provisioning (`ensureSsoJitMembership`)
  - SSO session enforcement (`enforceSsoSession`)

- **resolveWorkspaceContext()** uses:
  - Header `x-workspace-id` to select a workspace in user's organizations
  - Checks whether the user has direct or group-based access (`hasWorkspaceAccessBinding`), or if the user role permits management of all workspaces (`canManageAllWorkspaces`)

- Both functions ensure strict checks aligned with enterprise identity and access policies before granting access to actions in the control plane or UI.

---

## Summary Table of Enterprise Identity Services

| Feature                        | Implemented By                                      | Code Module Location                             |
|-------------------------------|----------------------------------------------------|-------------------------------------------------|
| User Identity Resolution       | `resolveAuthenticatedUser()`                        | `apps/web/src/lib/actions/resolve-user.ts:54-129`  |
| Identity Conflict Resolution   | `resolveIdentityConflict()`                         | `packages/api/src/lib/identity-conflict.ts`     |
| Just-In-Time Provisioning      | `ensureSsoJitMembership()`                          | `packages/api/src/ee/sso/jit-service.ts`       |
| SSO Session Enforcement        | `enforceSsoSession()`                               | `packages/api/src/ee/sso/sso-enforcement.ts`   |
| Workspace Access Binding Check | `hasWorkspaceAccessBinding()` & `canManageAllWorkspaces()` | `packages/api/src/ee/services/authorization-service.ts` |
| Workspace Context Resolution   | `resolveWorkspaceContext()`                         | `apps/web/src/lib/actions/resolve-user.ts:131-197` |

---

## Notes on Licensing and Enterprise Boundary

The enterprise identity features are gated behind the OneCLI Enterprise license. Files implementing these features live under licensed folders such as `apps/web/src/ee` and `packages/api/src/ee`, ensuring clear separation between open source and enterprise-only code [packages/api/src/licensing/ee-boundary.ts:1-108]().

---

# Conclusion

The OneCLI enterprise identity system integrates robust SSO federation with JIT user provisioning, SCIM group sync, granular workspace access control, and rigorous session enforcement. This design supports enterprise security policies and smooth user experience for corporate environments by automating user/group synchronization and authorizing access at multiple levels.

---

## Sources

- `apps/web/src/lib/actions/resolve-user.ts:1-206`  
- `packages/api/src/lib/identity-conflict.ts` (referenced concept)  
- `packages/api/src/ee/sso/jit-service.ts` (conceptual usage)  
- `packages/api/src/ee/sso/sso-enforcement.ts` (conceptual usage)  
- `packages/api/src/ee/services/authorization-service.ts` (conceptual usage)  
- `packages/api/src/licensing/ee-boundary.ts:1-108`

---

# Page: Billing & AWS Marketplace

# Billing & AWS Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [apps/api-server/src/index.ts](apps/api-server/src/index.ts)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/person-reach-row.test.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/person-reach-row.test.tsx)
- [apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/person-reach-row.tsx](apps/web/src/app/(dashboard)/w/[workspaceId]/agents/[agentId]/channels/_components/person-reach-row.tsx)
- [apps/web/src/app/aws-marketplace/edition-gate.cloud.test.ts](apps/web/src/app/aws-marketplace/edition-gate.cloud.test.ts)
- [apps/web/src/app/aws-marketplace/edition-gate.onprem.test.ts](apps/web/src/app/aws-marketplace/edition-gate.onprem.test.ts)
- [apps/web/src/app/aws-marketplace/edition-gate.test.ts](apps/web/src/app/aws-marketplace/edition-gate.test.ts)
- [apps/web/src/app/aws-marketplace/fulfill/route.ts](apps/web/src/app/aws-marketplace/fulfill/route.ts)
- [apps/web/src/app/aws-marketplace/register/page.tsx](apps/web/src/app/aws-marketplace/register/page.tsx)
- [apps/web/src/app/aws-marketplace/register/register-form.tsx](apps/web/src/app/aws-marketplace/register/register-form.tsx)
- [apps/web/src/ee/billing/actions.ts](apps/web/src/ee/billing/actions.ts)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [turbo.json](turbo.json)

</details>



This section (14.2) covers the billing architecture and AWS Marketplace integration in OneCLI's cloud edition. It details the subscription management flows using Stripe and AWS Marketplace, the specialized HTTP routes for marketplace registration and fulfillment, the edition gating mechanisms to restrict these features to hosted cloud deployments, and the budget enforcement system that controls spending limits at the organization level.

---

## 1. Purpose and Scope

OneCLI supports subscription billing for cloud organizations primarily via Stripe and, optionally, through the AWS Marketplace for customers who purchase OneCLI via AWS. This page documents:

- How subscription states are represented and managed.
- The interplay of AWS Marketplace registration and fulfillment routes.
- Stripe subscription reconciliation logic.
- Edition gates that restrict billing flows and UI to cloud-only deployments.
- Budget enforcement to control agent spending within subscription limits.

All these features live primarily in the cloud/enterprise edition (`EDITION=cloud`) and are inert or disabled in the OSS self-hosted edition.

---

## 2. Subscription State & Stripe Integration

### Organization Model & Billing Data

In the Prisma schema (`packages/db/prisma/schema.prisma`), the `Organization` model holds key billing-related fields:

- `stripeCustomerId`: unique Stripe customer linked to the organization.
- `subscriptionStatus`: status state stored as a string, e.g. `"free"`, `"aws-marketplace"`, `"enterprise"`.
- `maxAgentsOverride` / `maxMembersOverride`: Cloud-only overrides for agent and user seat caps.
- AWS Marketplace fields embedded when applicable.

[packages/db/prisma/schema.prisma:16-83]()

### Stripe Subscription Status Retrieval

The function `getSubscriptionStatus` in `apps/web/src/ee/billing/actions.ts` is the entry point to fetch an organization's billing subscription state. It performs:

1. Organization context resolution to get `organizationId`.
2. Reads the organization from DB for Stripe customer and subscription status.
3. For Stripe-billed orgs:
   - Calls `findOrgLiveSubscription` to find the current live subscription by looking up the Stripe metadata optimized for the org.
   - If Stripe returns an active subscription:
     - Updates the org's `stripeCustomerId` if it has drifted.
     - Resolves the subscription plan via `resolveSubscriptionPlan`.
     - Updates `subscriptionStatus` on the org if it differs.
     - Returns detailed subscription info including period end, billing interval, cancellation state, and sales-managed flags.
4. For AWS Marketplace-billed orgs (with `subscriptionStatus === "aws-marketplace"`), returns fixed parameters indicating sales-managed status.
5. Otherwise, returns a default “free” plan state.

This logic ensures local database fields stay in sync with Stripe’s subscription records and handles unusual edge cases like billing plan switching and sales-managed enterprise overrides.

[apps/web/src/ee/billing/actions.ts:27-143]()

### Stripe Price IDs & Sales-Managed Flag

The code checks for certain special Stripe price IDs (listed in `SALES_MANAGED_PRICE_IDS`) to gate features for sales-managed enterprise customers. This allows OneCLI to distinguish between self-serve and enterprise plans from Stripe’s price metadata.

---

## 3. AWS Marketplace Integration

### Data Models for AWS Marketplace Billing

The Prisma schema includes dedicated tables for AWS Marketplace integration:

- `AwsMarketplaceSubscription` links an Organization to an AWS Marketplace buyer account identified by AWS Account ID. It tracks subscription status (`pending`, `subscribed`, `unsubscribed`), entitled agent count, and contract expiration.
- `AwsMarketplaceLicense` tracks individual licenses under a subscription, holding entitlement counts and raw entitlement data.

These tables underpin the AWS Marketplace metered billing and subscription lifecycle.

[packages/db/prisma/schema.prisma:85-130]()

### Marketplace Registration and Fulfillment Routes

Hosts behind the OneCLI cloud deployment expose HTTP routes that enable AWS marketplace subscription flows:

- **`/aws-marketplace/fulfill` route**:
  - Accepts **POST** requests from AWS Marketplace containing the registration token (`x-amzn-marketplace-token`).
  - Parks the token in an HTTP-only cookie and redirects the user to the registration page.
  - Also supports **GET** requests that simply redirect to the registration page if token is already parked.
  - Enforces `IS_CLOUD` gating to refuse requests on self-host deployments.
- **`/aws-marketplace/register` page**:
  - Reads the parked token and prompts the org admin to link it to the organization.
  - On confirmation, calls `completeMarketplaceRegistration` server action to finalize registration.
  - This page also only exists in the cloud edition.

These routes and UI ensure a seamless link between AWS Marketplace purchase and OneCLI subscription activation.

[apps/web/src/app/aws-marketplace/fulfill/route.ts (partially cited)]()
[apps/web/src/app/aws-marketplace/register/page.tsx:1-45]()
[apps/web/src/app/aws-marketplace/register/register-form.tsx:1-77]()

### Marketplace Server Actions

#### `hasPendingMarketplaceToken`

- Returns whether a token is currently parked in the user's cookies.
- Returns `false` on non-cloud editions immediately.

#### `completeMarketplaceRegistration`

- Links the parked AWS token to the current organization.
- Communicates with backend services (`registerMarketplaceCustomer`) to confirm subscription.
- Returns result status including subscription state and entitled agent count.
- Rejects execution if not running on cloud edition (`IS_CLOUD`).
  
These actions form the core interaction points between the frontend UI and backend AWS Marketplace subscription management.

[apps/web/src/ee/billing/actions.ts (partial)]()
[apps/web/src/app/aws-marketplace/register/register-form.tsx:9-12,14-77]()

---

## 4. Edition Gating

OneCLI enforces strict edition gating to prevent cloud-only billing and AWS Marketplace flows from appearing or activating on self-hosted installs.

- `IS_CLOUD` flag (see `lib/env.ts`) derived at process start determines edition (cloud vs onprem).
- Marketplace routes check `IS_CLOUD` early and respond with HTTP 404 (`notFound()`) or empty responses on self-host.
- Cloud-only UI pages refuse to render and redirect unauthenticated users to login.
- Server actions like `completeMarketplaceRegistration` check edition and reject client calls on self-host with an error message.
  
This gating preserves the enterprise licensing model and prevents accidental usage of cloud-only resources.

[apps/web/src/app/aws-marketplace/edition-gate.test.ts:1-53]()
[apps/web/src/app/aws-marketplace/edition-gate.cloud.test.ts:1-108]()
[apps/web/src/lib/env.ts:30-46]()

---

## 5. Budget Enforcement

Within organizations, OneCLI supports configuring budgets to limit spend on secrets or agents. The organization model links to `Budget` entities (not detailed here).

- Budgets in the database record spend ceilings.
- Enforcement logic throttles or blocks operations that would exceed these budgets.
- Budget enforcement is cloud-only and only applies when the organization is subscribed on a paid plan.

Budget enforcement ties into the subscription plan's capabilities, especially for organizations with metered billing (AWS Marketplace or Stripe usage-based plans).

[packages/db/prisma/schema.prisma:16-83 (budgets relation)]()

---

## 6. Data Flow Summary & Key Interactions

```mermaid
flowchart TD
  subgraph Web_UI["Web UI (apps/web)"]
    RegisterForm["RegisterForm Component"]
    RegisterPage["AWS Marketplace Register Page"]
  end

  subgraph API["API Server (api-server)"]
    CompleteRegistration["completeMarketplaceRegistration Action"]
    HasToken["hasPendingMarketplaceToken Action"]
    StripeIntegration["Stripe Integration\n(findOrgLiveSubscription, resolveSubscriptionPlan)"]
    OrgDB["Organization DB (Prisma)"]
    AWSMarketplaceService["AWS Marketplace Service"]
    EditionGate["EditionGate Checks (IS_CLOUD)"]
  end

  subgraph DB["PostgreSQL DB"]
    Organization("Organization Model")
    AwsMarketplaceSubscription("AwsMarketplaceSubscription Model")
    AwsMarketplaceLicense("AwsMarketplaceLicense Model")
    Budgets("Budgets")
  end

  Web_UI -->|uses| RegisterPage
  RegisterPage -->|calls| HasToken
  RegisterPage -->|calls| CompleteRegistration
  CompleteRegistration -->|checks| EditionGate
  CompleteRegistration -->|reads/writes| Organization
  CompleteRegistration -->|calls| AWSMarketplaceService
  CompleteRegistration -->|updates| AwsMarketplaceSubscription
  CompleteRegistration -->|reads/writes| Budgets
  HasToken -->|checks| EditionGate
  StripeIntegration -->|syncs| Organization
  Organization -.-> DB
  AwsMarketplaceSubscription -.-> DB
  AwsMarketplaceLicense -.-> DB
  Budgets -.-> DB
```

This diagram shows the layered interaction between frontend components, the API server, and the underlying database entities involving billing and AWS Marketplace subscription flows.

Sources:  
- [apps/web/src/app/aws-marketplace/register/register-form.tsx:1-77]()  
- [apps/web/src/app/aws-marketplace/register/page.tsx:1-45]()  
- [apps/web/src/ee/billing/actions.ts:15-143]()  
- [packages/db/prisma/schema.prisma:16-130]()  
- [apps/web/src/lib/env.ts:30-46]()  

---

## 7. Key Code Entities & Roles

| Code Entity                                   | Description                                                                 |
|-----------------------------------------------|-----------------------------------------------------------------------------|
| `Organization` (Prisma model)                  | Central org entity holding billing info and subscription state.             |
| `AwsMarketplaceSubscription`                   | DB model linking org to AWS Marketplace accounts and license states.        |
| `getSubscriptionStatus` (action)               | Resolves current Stripe or AWS Marketplace subscription state for an org.   |
| `completeMarketplaceRegistration` (server action) | Finalizes registration from parked AWS Marketplace token for an org.        |
| `hasPendingMarketplaceToken` (server action)  | Reads if the session has parked AWS Marketplace registration token.          |
| `/aws-marketplace/fulfill` route (API)         | Handles AWS token parking and redirects to registration UI.                  |
| `/aws-marketplace/register` page (UI)           | Prompts org admin to link AWS token and activate subscription.               |
| `IS_CLOUD` flag (`lib/env.ts`)                  | Edition gate environment flag indicating a cloud deployment.                |

Sources:  
- [apps/web/src/ee/billing/actions.ts:15-143]()  
- [apps/web/src/app/aws-marketplace/fulfill/route.ts]()  
- [apps/web/src/app/aws-marketplace/register/page.tsx]()  
- [apps/web/src/lib/env.ts:30-46]()  
- [packages/db/prisma/schema.prisma:16-130]()  

---

## 8. AWS Marketplace Publish Plane & Metering Job

The API server (`apps/api-server/src/index.ts`) initializes the AWS Marketplace overage metering job on startup by `startAwsMarketplaceMeteringJob()`. This process:

- Monitors AWS SNS notifications for usage.
- Updates metered billing records linked to `AwsMarketplaceMeteredRecord` entities.
- Links usage back into the organization’s budget enforcement.
  
This background job is no-op unless the AWS Marketplace listing environment variables are configured, underpinning the continuous metered billing reconciliation.

[apps/api-server/src/index.ts:1-33]()

---

## 9. Summary

OneCLI's billing and AWS Marketplace integration provides a robust system for managing subscription states from Stripe and AWS Marketplace concurrently. It carefully synchronizes backend purchase data with the organization's plans, enforces cloud-only edition gates to separate hosted from self-host functionality, and integrates metered billing enforcement via budgets.

These components together enable scalable enterprise subscription management that supports both direct Stripe sales and large-scale AWS Marketplace buyers.

---

# Appendix: AWS Marketplace Registration Flow Sequence Diagram

```mermaid
sequenceDiagram
  participant Browser
  participant WebUI as RegisterForm (React)
  participant API as completeMarketplaceRegistration
  participant DB as Organization Table + AWS Marketplace Tables
  participant AWSService as AWS Marketplace Service

  Browser->>WebUI: Navigate to /aws-marketplace/register (with parked token)
  WebUI->>API: hasPendingMarketplaceToken() -> true
  Browser->>WebUI: User clicks "Activate subscription"
  WebUI->>API: completeMarketplaceRegistration()
  API->>DB: Read organization by user session
  API->>AWSService: registerMarketplaceCustomer(token, org)
  AWSService-->>API: subscription status, entitled agents
  API->>DB: Update AwsMarketplaceSubscription and Org subscription status
  API-->>WebUI: Return registration result (ok, status)
  WebUI-->>Browser: Show activation success page
```

---

# Appendix: Edition Gate Control Flow in Marketplace Routes

```mermaid
graph TD
  IS_CLOUD_FLAG["IS_CLOUD Environment Flag"]:::cloud
  FulfillRoute["/aws-marketplace/fulfill Route\n(POST & GET)"]
  RegisterPage["/aws-marketplace/register Page"]

  FulfillRoute -->|Checks `IS_CLOUD`| IS_CLOUD_FLAG
  RegisterPage -->|Checks `IS_CLOUD`| IS_CLOUD_FLAG

  classDef cloud fill:#fff,stroke:#000,stroke-width:2px;
```

In both the fulfill route and the registration page, the environment variable `IS_CLOUD` gates access to the marketplace subscription flows, ensuring they are only available in the hosted cloud environment.

---

# References and Source Files

- `packages/db/prisma/schema.prisma:16-130`  
- `apps/web/src/ee/billing/actions.ts:15-143`  
- `apps/web/src/app/aws-marketplace/register/page.tsx:1-45`  
- `apps/web/src/app/aws-marketplace/register/register-form.tsx:1-77`  
- `apps/web/src/app/aws-marketplace/fulfill/route.ts` (full file not shown)  
- `apps/web/src/lib/env.ts:30-46`  
- `apps/api-server/src/index.ts:1-34`  
- `apps/web/src/app/aws-marketplace/edition-gate.test.ts`  
- `apps/web/src/app/aws-marketplace/edition-gate.cloud.test.ts`  

---

This concludes the detailed technical reference for OneCLI's billing and AWS Marketplace integration flows.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/app/auth/login/_components/login-content.tsx](apps/web/src/app/auth/login/_components/login-content.tsx)
- [apps/web/src/app/auth/login/page.tsx](apps/web/src/app/auth/login/page.tsx)
- [apps/web/src/app/setup-error/page.tsx](apps/web/src/app/setup-error/page.tsx)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [apps/web/src/lib/auth/auth-provider.tsx](apps/web/src/lib/auth/auth-provider.tsx)
- [apps/web/src/lib/navigation.test.ts](apps/web/src/lib/navigation.test.ts)
- [apps/web/src/lib/navigation.ts](apps/web/src/lib/navigation.ts)
- [apps/web/src/proxy.ts](apps/web/src/proxy.ts)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)

</details>



This page provides a high-level overview of common failure modes encountered in OneCLI across setup validation, origin configuration, gateway-side requests, and channel connectivity. It serves as the parent node linking to detailed child pages addressing specific problem domains.

OneCLI’s distributed architecture involves tightly coordinated components:
- The Next.js web dashboard, which performs early setup validation and hosts UI flows,
- The API control plane (`api-server`), serving requests and enforcing CORS and session policies,
- The Rust-based gateway proxy that intercepts and injects credentials into outbound requests, and
- Hosted sandboxes orchestrated by the runner and channel adapter processes.

Failures in any layer typically manifest as:
- Setup validation errors detected by the dashboard before allowing login,
- Origin and URL misconfigurations causing CORS or OAuth redirect failures,
- Gateway credential injection misses or TLS trust issues with upstream services,
- Errors starting, parking, or communicating with sandboxes for hosted agents.

This page introduces these common issues and points to dedicated child pages with full diagnostic and remediation instructions.

---

## Setup & Origin Configuration Errors

OneCLI validates critical setup parameters at dashboard startup through a specialized middleware proxy (`apps/web/src/proxy.ts`). This logic ensures required environment secrets like `BETTER_AUTH_SECRET` (for session signing) and `SECRET_ENCRYPTION_KEY` (for secret encryption) are present before the user may interact with the dashboard UI.

If setup validation fails, users are redirected to a descriptive error page (`/setup-error`) which provides guidance tailored for each fault:

```mermaid
flowchart TD
    A["User HTTP Request"]
    B["Dashboard Middleware: proxy(request)"]
    C["Evaluate getSetupError()"]
    D{"IS_CLOUD?"}
    E{"Better Auth Secret Missing?"}
    F{"Encryption Key Missing?"}
    G["Redirect to /setup-error?code=<error_code>"]
    H["Allow Request Through"]

    A --> B --> C --> D
    D -- Yes --> H
    D -- No --> E
    E -- Yes --> G
    E -- No --> F
    F -- Yes --> G
    F -- No --> H
```

The two most common setup errors are:
- **Missing Authentication Secret (`missing-auth-secret`)**: Blocks session signing, preventing login. Requires generating a 32-byte base64 secret and setting `BETTER_AUTH_SECRET`.
- **Missing Encryption Key (`missing-encryption-key`)**: Prevents secret encryption at rest. Requires generating a 32-byte base64 key and setting `SECRET_ENCRYPTION_KEY`.

Both errors are surfaced early in the startup sequence to avoid confounding failures downstream [apps/web/src/proxy.ts:16-33](), [apps/web/src/app/setup-error/page.tsx:9-103]().

Origin misconfiguration issues — such as incorrect `ONECLI_EXTERNAL_URL`, mismatched OAuth redirect URIs, or improper CORS origin allowances — can cause cross-origin resource failures and blocked authentication redirects. OneCLI resolves and validates deployment URL settings during startup to prevent these errors. Misconfigured external, API, or gateway URLs may lead to failed OAuth handshakes or blocked API calls, especially in proxy vs ports networking mode [packages/api/src/lib/public-origins.ts:1-170]().

For full guidance on setup validation, environment variables, CORS policy, and origin URL diagnosis, see the child page **[Setup & Origin Errors](#15.1)**.

---

## Gateway & Sandbox Operational Issues

The gateway proxy (`apps/gateway/`) plays a central role by intercepting outbound requests from hosted agent sandboxes and injecting credentials as configured by attached grants and secrets. Failures here include:

- **Credential Injection Misses**: Where the gateway fails to attach required headers or tokens due to misconfiguration or missing policy grants.
- **TLS CA Trust Failures**: If client certificates or CA certificates are missing or invalid, upstream HTTPS connections fail.
- **Timeouts and Upstream Errors**: Unresponsive or slow upstream services cause gateway timeouts.
- **Licensing Enforcement Responses**: The gateway may return blocking responses for unlicensed features.
- **Sandbox Start/Park Failures**: Problems starting or gracefully stopping hosted sandboxes for agents.

Diagnosing these errors often involves inspecting gateway logs, verifying policy correctness, ensuring CA bundles are trusted, and checking sandbox lifecycle events recorded by the runner.

For detailed troubleshooting steps and diagnostic commands related to gateway request flow, sandbox lifecycle, and credential injection, see the child page **[Gateway & Sandbox Issues](#15.2)**.

---

## How Setup, Origins, Gateway, and Channels Interrelate

The system’s components depend on correct setup and origin resolution to function smoothly:

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["End User"]
        Agent["Hosted AI Agent"]
        Browser["Web Browser"]
        ChannelClient["Channel Client (Slack, etc.)"]
    end

    subgraph "Code Entity Space"
        Dashboard["apps/web (Next.js Dashboard)"]
        ProxyMW["proxy() Middleware"]
        ApiServer["apps/api-server (Hono API server)"]
        Gateway["apps/gateway (Rust Gateway)"]
        Runner["apps/runner (Agent Sandboxes)"]
        ChannelAdapter["apps/channel-adapter"]
    end

    User -->|Browser Request| Browser
    Browser -->|HTTP / WebSocket| Dashboard
    Dashboard -->|Setup Validation| ProxyMW
    ProxyMW -->|API Requests| ApiServer
    ApiServer -->|Credential & Policy Logic| Gateway
    Gateway -->|Credential Injection & Proxy| Runner
    Runner -->|Executes| Agent

    ChannelClient -->|Inbound Messages| ChannelAdapter
    ChannelAdapter -->|Event Streams| ApiServer
    ApiServer -->|Controls & Commands| Runner

    style Natural Language Space fill:none,stroke-dashed,stroke-width:1px
    style Code Entity Space fill:none,stroke,stroke-width:1px
```

- The **dashboard** enforces setup correctness early (via the proxy middleware) to allow safe access.
- The **API server** enforces policy and origin trust, responding only to allowed CORS origins.
- The **gateway** performs credential injection into upstream calls on behalf of agents.
- The **runner** manages sandbox lifecycle and user-agent turn execution.
- The **channel adapter** integrates messaging platforms to reach agents via channels.

Failures in setup or origin configuration often cascade, causing gateway injection or sandbox failures. Proper environment variable configuration and deployment topology awareness prevent many common issues.

---

## Child Pages for Detailed Troubleshooting

- **[Setup & Origin Errors](#15.1)** — Deep dive into setup validation failures: missing secrets, migration errors, misconfigured URLs, CORS errors, OAuth redirect mismatches, and best practices to fix them.
- **[Gateway & Sandbox Issues](#15.2)** — Step-by-step methods to debug gateway credential injection problems, TLS trust and certificate issues, upstream connectivity failures, unlicensed gateway enforcement, and sandbox lifecycle errors.

---

## Summary Table of Common Symptoms and Their High-Level Causes

| Symptom                            | Likely Cause                              | Diagnostic Starting Point                      | Child Page              |
|----------------------------------|------------------------------------------|-----------------------------------------------|------------------------|
| Redirect to `/setup-error`        | Missing `BETTER_AUTH_SECRET` or `SECRET_ENCRYPTION_KEY` | `apps/web/src/proxy.ts:getSetupError()`       | 15.1 Setup & Origin Errors |
| API calls fail with CORS errors   | Origin config mismatch or untrusted origin | `apps/api-server/src/app.ts` CORS config      | 15.1 Setup & Origin Errors |
| OAuth login fails or loops        | Incorrect OAuth redirect URI or URL config | OAuth client config in dashboard + API logs   | 15.1 Setup & Origin Errors |
| Gateway requests missing headers  | Missing or incorrect grant/policy rules | Gateway logs and policy cache inspection      | 15.2 Gateway & Sandbox Issues |
| Gateway TLS connection refused    | Missing CA or client certificate trust  | Gateway TLS config and sandbox trust setup    | 15.2 Gateway & Sandbox Issues |
| Sandboxes fail to start or stop   | Runner or sandbox supervisor errors      | Runner service logs and sandbox events        | 15.2 Gateway & Sandbox Issues |
| Channel messages not delivered    | Channel adapter or credential rotation faults | Channel adapter logs and connection resets    | 15.2 Gateway & Sandbox Issues |

For comprehensive diagnostics and fixes, explore the relevant child pages.

---

# References

- Setup validation middleware and error page: [apps/web/src/proxy.ts:1-138](), [apps/web/src/app/setup-error/page.tsx:1-109]()
- Origin and URL environment resolution: [packages/api/src/lib/public-origins.ts:1-170]()
- API server CORS configuration: [apps/api-server/src/app.ts:1-107]()
- Authentication mode dispatch: [apps/web/src/lib/auth/auth-provider.tsx:1-35](), [apps/web/src/app/auth/login/page.tsx:1-51]()
- Docker container setup and environment secrets: [docs/self-hosting.md:1-153]()

---

# End of Section 15: Troubleshooting

---

# Page: Setup & Origin Errors

# Setup & Origin Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api-server/src/app.ts](apps/api-server/src/app.ts)
- [apps/web/src/app/auth/login/_components/login-content.tsx](apps/web/src/app/auth/login/_components/login-content.tsx)
- [apps/web/src/app/auth/login/page.tsx](apps/web/src/app/auth/login/page.tsx)
- [apps/web/src/app/setup-error/page.tsx](apps/web/src/app/setup-error/page.tsx)
- [apps/web/src/lib/api-fetch.ts](apps/web/src/lib/api-fetch.ts)
- [apps/web/src/lib/auth/auth-provider.tsx](apps/web/src/lib/auth/auth-provider.tsx)
- [apps/web/src/lib/navigation.test.ts](apps/web/src/lib/navigation.test.ts)
- [apps/web/src/lib/navigation.ts](apps/web/src/lib/navigation.ts)
- [apps/web/src/proxy.ts](apps/web/src/proxy.ts)
- [docs/self-hosting.md](docs/self-hosting.md)
- [packages/api/src/lib/cors-contract.test.ts](packages/api/src/lib/cors-contract.test.ts)
- [packages/api/src/lib/oauth-state.test.ts](packages/api/src/lib/oauth-state.test.ts)
- [packages/api/src/lib/public-origins.test.ts](packages/api/src/lib/public-origins.test.ts)
- [packages/api/src/lib/public-origins.ts](packages/api/src/lib/public-origins.ts)
- [packages/api/src/lib/request-origin.test.ts](packages/api/src/lib/request-origin.test.ts)

</details>



This page (Section 15.1) serves as a technical guide to diagnosing and understanding common setup validation errors and origin-related configuration issues in OneCLI. It covers detection, handling, and resolution of missing encryption keys, misconfigured external/API/gateway URLs, CORS failures, OAuth redirect mismatches, and database migration errors.

---

## Purpose and Scope

OneCLI's setup and origin error checks ensure the platform runs in a consistent and secure state. These checks focus on:

- Validating the presence of critical secrets: session signing secrets (`BETTER_AUTH_SECRET`) and encryption keys (`SECRET_ENCRYPTION_KEY`).
- Confirming correct external, API, and gateway URL configurations for network origin trust, CORS, and OAuth.
- Diagnosing failures during database migration at upgrade time.

This validation primarily targets self-hosted and local development deployments. Cloud-hosted editions rely on externally managed configuration and thus bypass many of these checks.

The consequence of these checks is to detect configuration faults early and present actionable error messages or block invalid requests before they cause runtime failures.

**Sources:**  
[apps/web/src/proxy.ts:10-32](), [apps/web/src/app/setup-error/page.tsx:8-58](), [packages/api/src/lib/public-origins.ts:1-170](), [apps/api-server/src/app.ts:39-67](), [docs/self-hosting.md:1-153]()

---

## 1. Setup Validation Architecture

OneCLI implements setup validation logic primarily in the Next.js middleware function named `proxy` ([apps/web/src/proxy.ts:66-138]()). This middleware inspects every incoming request to the web application, checking for critical configuration errors before allowing any user interface pages to load.

### Validation Logic

The `getSetupError` function encapsulates the core validation and returns one of the following or `null` if all checks pass:

- `"missing-auth-secret"`: When the session signing secret is missing.
- `"missing-encryption-key"`: When the secret encryption key for stored credentials is missing.

This function skips validation for cloud editions (`IS_CLOUD` is true), assuming external config management.

```typescript
const getSetupError = (): SetupErrorCode | null => {
  if (IS_CLOUD) return null;

  if (isMissingSessionSecret()) {
    return "missing-auth-secret";
  }

  if (!SECRET_ENCRYPTION_KEY) {
    return "missing-encryption-key";
  }

  return null;
};
```

The middleware then either:

- Redirects to `/setup-error?code={error}` to show a human-readable error page.
- Allows the request to continue with modified headers.
- Redirects from `/setup-error` to `/auth/login` if no error is present.

### Middleware Decision Flow

```mermaid
flowchart TD
    Request["Incoming Request"]
    Proxy["proxy(request)<br>[apps/web/src/proxy.ts]"]
    Validate["getSetupError()"]
    IsCloud{"IS_CLOUD?"}
    IsMissingSessionSecret{"isMissingSessionSecret()?"}
    IsMissingEncryptionKey{"SECRET_ENCRYPTION_KEY missing?"}
    NoError["No Error"]
    AuthSecretError["'missing-auth-secret'"]
    EncryptionKeyError["'missing-encryption-key'"]
    OnSetupErrorPath{ "Request path starts with<br> /setup-error?" }
    RedirectSetupError["Redirect to /setup-error?code={error}"]
    RedirectLogin["Redirect to /auth/login"]
    Continue["NextResponse.next()"]

    Request --> Proxy
    Proxy --> Validate
    Validate --> IsCloud
    IsCloud -- Yes --> NoError
    IsCloud -- No --> IsMissingSessionSecret
    IsMissingSessionSecret -- Yes --> AuthSecretError
    IsMissingSessionSecret -- No --> IsMissingEncryptionKey
    IsMissingEncryptionKey -- Yes --> EncryptionKeyError
    IsMissingEncryptionKey -- No --> NoError

    NoError --> OnSetupErrorPath
    AuthSecretError --> OnSetupErrorPath
    EncryptionKeyError --> OnSetupErrorPath

    OnSetupErrorPath -- Yes --> |Error exists?| RedirectLogin
    OnSetupErrorPath -- No --> |Error exists?| RedirectSetupError

    RedirectSetupError --> Continue
    RedirectLogin --> Continue
    NoError --> Continue
```

This middleware runs before Next.js page routing and API rewrites triggered by `next.config.js`, so errors surface early and consistently for all web UI routes.

**Sources:**  
[apps/web/src/proxy.ts:10-32,65-138]()  

---

## 2. Setup Error Types and User Guidance

Only two setup errors are explicitly detected by default:

| Error Code               | Description                                      | Validation Trigger                                  |
|--------------------------|------------------------------------------------|----------------------------------------------------|
| `missing-auth-secret`    | Authentication secret (BETTER_AUTH_SECRET) missing, sessions cannot be signed | `isMissingSessionSecret()` returns true            |
| `missing-encryption-key` | Encryption key (SECRET_ENCRYPTION_KEY) missing, secrets cannot be encrypted  | `!SECRET_ENCRYPTION_KEY`                            |

### Setup Error Page Component

The `/setup-error` page consumes the query parameter `code` to render a friendly error message with instructions.

```mermaid
graph TB
    SetupErrorPage["SetupErrorPage<br>[apps/web/src/app/setup-error/page.tsx]"]
    CodeParam["Query param 'code'"]
    ErrorsDict["errors mapping object"]
    RedirectLogin["redirect('/auth/login')"]
    ErrorContent["Error display card with:<br>- Title<br>- Description<br>- OneCLI logo<br>- Alert icon"]

    SetupErrorPage --> CodeParam
    CodeParam --> ErrorsDict
    ErrorsDict -- code found --> ErrorContent
    ErrorsDict -- code not found --> RedirectLogin
```

The instructions differ based on environment (`NODE_ENV = development` or production) and provide shell commands to generate the missing secrets.

### 2.1 Auth Secret Missing

- **Trigger:** `BETTER_AUTH_SECRET` is missing or empty.
- **Effect:** The identity/session layer cannot initialize; no user logins are possible.
- **Resolution:** Generate a 32-byte base64 secret and set it in environment variables.

Generate command example (shown on error page):

```bash
openssl rand -base64 32
```

If upgrading from a pre-2.0 release, rename `NEXTAUTH_SECRET` to `BETTER_AUTH_SECRET` instead of generating a new value.

### 2.2 Encryption Key Missing

- **Trigger:** `SECRET_ENCRYPTION_KEY` is missing or empty.
- **Effect:** User secrets (e.g., credential secrets) cannot be encrypted securely; the system refuses to start.
- **Resolution (Dev environment):**

```bash
echo "SECRET_ENCRYPTION_KEY=$(node -p \"require('crypto').randomBytes(32).toString('base64')\")" >> .env
```

- **Resolution (Prod environment):**

```bash
node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"
```

This key must be kept secret and stable; changing it after secrets have been stored will cause loss of access.

---

## 3. Origin and URL Configuration

Proper origin URLs are critical for:

- CORS (Cross-Origin Resource Sharing) protection.
- OAuth redirect URI validation and security.
- Multi-host deployments (split frontend, API, gateway).
- Gateway credential injections and proxying.

Misconfiguration often leads to CORS failures, OAuth redirect mismatches, or gateway errors.

### 3.1 Origin Resolution

The `@onecli/api` package offers an elaborate origin resolver in `public-origins.ts` ([packages/api/src/lib/public-origins.ts:1-170]()) which reads environment variables and computes a consistent set of origins:

- `external` (canonical public-facing URL) — e.g., https://onecli.acme.com
- `app` (web dashboard origin)
- `api` (API control plane origin)
- `gateway` (Rust gateway proxy origin)
- `agentProxyAddress` (scheme-less host:port for agent sandbox container proxying)

Derivation rules distinguish:

- **Ports mode:** HTTP with different ports for app (default 10254), gateway (10255), API (10256).
- **Proxy mode:** HTTPS single origin, gateway proxied under `/gw`.

Overrides include `ONECLI_EXTERNAL_URL`, `API_URL`, `GATEWAY_API_URL`, and aliases like `APP_URL` or `NEXT_PUBLIC_APP_URL`.

### 3.2 Validations

- The origin URLs are normalized and validated, rejecting malformed URLs or ill-formed hosts.
- Trailing slashes are stripped for consistency.
- Warnings are logged for conflicting environment variables.
- Legacy fallbacks exist for compatibility.

### 3.3 CORS Configuration

The api-server applies the CORS middleware ([apps/api-server/src/app.ts:50-67]()) with origin allow-list composed dynamically:

- In cloud: A fixed origin (dashboard public URL).
- In self-host: A trusted origin resolver function (`trustedBrowserOrigin()`), which only allows the configured dashboard origin(s), loopback addresses, and explicit trusted origins (`ONECLI_TRUSTED_ORIGINS`).

Unauthorized origins get no Allow-Origin header and thus fail credentialed CORS requests.

### 3.4 OAuth Redirect Origin Matching

OAuth redirect URI validation relies on consistent API callback origins. The getter `getApiCallbackOrigin` consults prioritized env vars (`API_URL`, `NEXT_PUBLIC_API_URL`) or falls back to request headers.

Misconfigured origins can cause OAuth redirect URI mismatches, which break login flows for SSO and external OAuth app integrations.

---

## 4. Database Migrations Errors

During installation or upgrade, OneCLI runs a one-shot `migrations` container ([docs/self-hosting.md:105-112]()) which applies Prisma schema migrations to the backing database.

- If migrations fail, the stack refuses to start and logs an error.
- A failed migration requires manual troubleshooting and fix before retrying.
- Stale or incompatible migrations could cause persistent startup failures.

---

## Dataflow Summary Between Natural Language Setup Concepts and Code Entities

### Diagram: Setup Validation Flow Mapping

```mermaid
flowchart LR
    subgraph NaturalLanguage
      UIUser[User visits OneCLI dashboard]
      EnvConfig[Environment Variables:<br>- BETTER_AUTH_SECRET<br>- SECRET_ENCRYPTION_KEY]
      OnPremSetup[Self-hosted deployment context]
      CloudSetup[Cloud managed context]
      SetupErrorPage["Setup Error Page\n(/setup-error)"]
      LoginPage["Login Page\n(/auth/login)"]
    end

    subgraph CodeEntities
      ProxyMiddleware["proxy(request)\n[apps/web/src/proxy.ts:66-138]"]
      GetSetupError["getSetupError()\n[apps/web/src/proxy.ts:17-32]"]
      IsMissingSessionSecret["isMissingSessionSecret()\n[apps/web/src/proxy.ts:3]"]
      SetupErrorCodes["SetupErrorCode Type\n[apps/web/src/proxy.ts:7]"]
      ErrorMessages["errors Object\n[apps/web/src/app/setup-error/page.tsx:8-58]"]
      SetupErrorComponent["SetupErrorPage Component\n[apps/web/src/app/setup-error/page.tsx:60-103]"]
    end

    UIUser -->|requests| ProxyMiddleware
    ProxyMiddleware --> GetSetupError
    GetSetupError -->|checks| IsMissingSessionSecret
    GetSetupError -->|returns| SetupErrorCodes
    SetupErrorCodes --> ProxyMiddleware
    ProxyMiddleware -->|error? redirect| SetupErrorPage
    SetupErrorPage -->|displays| SetupErrorComponent
    SetupErrorComponent -->|uses| ErrorMessages
    ProxyMiddleware -->|no error| LoginPage
    OnPremSetup -.-> ProxyMiddleware
    CloudSetup -.-> ProxyMiddleware
    EnvConfig -.-> GetSetupError
```

### Diagram: Origin Configuration Data Flow

```mermaid
flowchart LR
    subgraph NaturalLanguage
      Admin[Admin configures env vars:<br>- ONECLI_EXTERNAL_URL<br>- API_URL<br>- GATEWAY_API_URL]
      UserBrowser[User Browser with Origin Header]
      OAuthFlow[OAuth Login Flow]
    end

    subgraph CodeEntities
      ResolveOrigins["resolvePublicOrigins()\n[packages/api/src/lib/public-origins.ts]"]
      TrustedOrigins["trustedBrowserOrigin()\n[packages/api/src/lib/public-origins.ts]"]
      ApiServerCors["api-server CORS Middleware\n[apps/api-server/src/app.ts:50-67]"]
      GetApiCallbackOrigin["getApiCallbackOrigin()\n[packages/api/src/lib/request-origin.ts]"]
      OAuthRedirects["OAuth Redirect URI Check\n(applicable routes in api-server)"]
    end

    Admin --> ResolveOrigins
    ResolveOrigins --> TrustedOrigins
    UserBrowser --> ApiServerCors
    UserBrowser -->|Origin HTTP header| TrustedOrigins
    ResolveOrigins --> ApiServerCors
    OAuthFlow --> GetApiCallbackOrigin
    GetApiCallbackOrigin --> OAuthRedirects
```

---

## Summary & Troubleshooting Tips

- Always set `BETTER_AUTH_SECRET` or the legacy `NEXTAUTH_SECRET` for session support.
- Always set `SECRET_ENCRYPTION_KEY` for secret encryption. Loss means data loss.
- Confirm that URLs in `ONECLI_EXTERNAL_URL`, `API_URL`, `GATEWAY_API_URL` are valid HTTP/HTTPS origins with correct scheme and port.
- Use `ONECLI_TRUSTED_ORIGINS` to add trusted origins if frontends are served from alternative hosts.
- Check API server logs for CORS errors or unauthorized origin rejections.
- On upgrade, watch `migrations` container logs for failures; fix database schema issues before restarting.
- Misconfigured OAuth redirect URIs generally result from mismatched API origin URLs.
- When developing locally, prefer ports mode (`http://localhost:10254` etc.); in production use proxy mode (`https://onecli.example.com`).

---

## Code Entity Reference Summary

| Entity / Functionality             | Location (file and lines)             | Role in Setup & Origin Errors                                              |
|----------------------------------|-------------------------------------|--------------------------------------------------------------------------|
| `getSetupError`                   | [apps/web/src/proxy.ts:17-32]()     | Core validation logic for setup errors                                   |
| `proxy` middleware                | [apps/web/src/proxy.ts:66-138]()    | Middleware that enforces setup validation and redirects                  |
| `SetupErrorPage` React component | [apps/web/src/app/setup-error/page.tsx:60-103]() | Displays human-readable error messages and recovery instructions        |
| `errors` object                  | [apps/web/src/app/setup-error/page.tsx:8-58]()    | Maps error codes to UI text                                             |
| `isMissingSessionSecret`          | [apps/web/src/proxy.ts:3]()          | Checks session auth secret presence                                      |
| `SECRET_ENCRYPTION_KEY` constant  | [packages/api/src/lib/env.ts:64]()   | Env var accessor for encryption key                                     |
| `BETTER_AUTH_SECRET` constant     | [packages/api/src/lib/env.ts:55]()   | Env var accessor for session auth secret                                |
| Origin resolution and validation  | [packages/api/src/lib/public-origins.ts:1-170]() | Normalize, validate, and derive canonical public origins                |
| CORS middleware setup             | [apps/api-server/src/app.ts:50-67]() | Secure CORS policy enforcing allowed origins                            |
| OAuth redirect origin resolver    | [packages/api/src/lib/request-origin.ts] | Determines valid OAuth callback redirect origin                         |
| Migrations container & logs       | [docs/self-hosting.md:105-112]()     | Handles database upgrade and related failures                           |

---

# Appendix: Sample Environment Variables for Setup

```bash
# Required secrets for self-hosted installations
BETTER_AUTH_SECRET=<32-byte-base64-secret>
SECRET_ENCRYPTION_KEY=<32-byte-base64-key-for-secrets>

# URLs (proxy mode example for production)
ONECLI_EXTERNAL_URL=https://onecli.example.com
API_URL=https://api.onecli.example.com
GATEWAY_API_URL=https://onecli.example.com/gw

# Trusted additional origins (comma-separated)
ONECLI_TRUSTED_ORIGINS=https://dashboard.onecli.example.com,https://other-trusted-host

# For ports mode (local/dev)
ONECLI_EXTERNAL_URL=http://localhost:10254
```

---

# Summary

This documentation conveys the technical patterns and code components in OneCLI related to setup validation errors and origin URL configuration issues. The core Next.js middleware performs early validation, redirecting users to informative error pages if critical secrets or URLs are missing or invalid. Proper environment configuration for secrets and URLs is required for OneCLI to function securely and correctly, especially in self-hosted contexts. Origin URL resolution and CORS policy enforcement prevent cross-site request forgery and OAuth redirect abuse. Finally, database migrations must complete successfully at startup or upgrades, or the deployment will refuse to start.

**Sources Summary:**  
- Setup validation and error pages: [apps/web/src/proxy.ts](), [apps/web/src/app/setup-error/page.tsx]()  
- Origin resolution and CORS: [packages/api/src/lib/public-origins.ts](), [apps/api-server/src/app.ts]()  
- OAuth redirect and request origins: [packages/api/src/lib/request-origin.ts]()  
- Self-host install and migrations docs: [docs/self-hosting.md]()

---

# Page: Gateway & Sandbox Issues

# 15.2 Gateway & Sandbox Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/channel-adapter/src/adapter.test.ts](apps/channel-adapter/src/adapter.test.ts)
- [apps/gateway-e2e/tests/approval.test.ts](apps/gateway-e2e/tests/approval.test.ts)
- [apps/gateway-e2e/tests/upstream-timeout.test.ts](apps/gateway-e2e/tests/upstream-timeout.test.ts)
- [apps/gateway/crates/proxy/src/forward.rs](apps/gateway/crates/proxy/src/forward.rs)
- [apps/gateway/crates/proxy/src/response.rs](apps/gateway/crates/proxy/src/response.rs)
- [apps/gateway/crates/server/src/lib.rs](apps/gateway/crates/server/src/lib.rs)
- [apps/hosted-e2e/src/v1.ts](apps/hosted-e2e/src/v1.ts)
- [apps/hosted-e2e/tests/browser-trust.test.ts](apps/hosted-e2e/tests/browser-trust.test.ts)
- [apps/hosted-e2e/tests/cron.test.ts](apps/hosted-e2e/tests/cron.test.ts)
- [apps/hosted-e2e/tests/live-swarm-wake.test.ts](apps/hosted-e2e/tests/live-swarm-wake.test.ts)
- [apps/hosted-e2e/tests/wake-delivery.test.ts](apps/hosted-e2e/tests/wake-delivery.test.ts)
- [apps/sandbox-supervisor/src/capabilities/crons.test.ts](apps/sandbox-supervisor/src/capabilities/crons.test.ts)
- [apps/sandbox-supervisor/src/capabilities/crons.ts](apps/sandbox-supervisor/src/capabilities/crons.ts)
- [apps/sandbox-supervisor/src/capabilities/machine.test.ts](apps/sandbox-supervisor/src/capabilities/machine.test.ts)
- [apps/sandbox-supervisor/src/capabilities/machine.ts](apps/sandbox-supervisor/src/capabilities/machine.ts)
- [apps/sandbox-supervisor/src/harness/background-merge.test.ts](apps/sandbox-supervisor/src/harness/background-merge.test.ts)
- [apps/sandbox-supervisor/src/harness/background-merge.ts](apps/sandbox-supervisor/src/harness/background-merge.ts)
- [apps/sandbox-supervisor/src/harness/jcode-background.ts](apps/sandbox-supervisor/src/harness/jcode-background.ts)
- [apps/sandbox-supervisor/src/harness/jcode.pin.test.ts](apps/sandbox-supervisor/src/harness/jcode.pin.test.ts)

</details>



This page provides an in-depth technical guide to debugging common failure modes in the OneCLI platform related to the Rust gateway and sandbox environment. It covers symptoms, implementation details, data flows, and key code components involved in credential injection misses, CA trust failures, upstream timeouts, unlicensed gateway responses, and sandbox start/park problems.

---

## 1. Overview

OneCLI’s gateway (`apps/gateway`) acts as a credential-injecting HTTP/S proxy for AI agents running in sandboxed containers (`apps/sandbox-supervisor`). The gateway forwards agent requests upstream while injecting secrets and enforcing policy, using a combination of MITM interception and conventional HTTP proxying.

Failures in this pathway can cause:

- Missed credential injections (leading to auth errors).
- Upstream TLS trust failures due to CA certificate problems.
- Hanging or delayed upstream responses causing timeouts.
- Misleading or denied responses from the gateway when licensing or access is invalid.
- Issues starting or parking sandbox containers leading to erratic agent execution.

This document explains the relevant code flow and structures for troubleshooting these failure modes.

---

## 2. Credential Injection Misses

### Conceptual Background

When an agent sends a request via the OneCLI gateway, the gateway matches the request's host and path against registered credential injection rules, applies any policy interceptions (e.g., approval requirements), and injects appropriate authentication headers or secrets. Misses occur when:

- No matching injection rule is found.
- Registered credentials are absent or improperly configured.
- The injection logic fails.

### Key Implementation

- **Forwarding and Injection:** The forwarding logic resides in `apps/gateway/crates/proxy/src/forward.rs`. The main function `forward_request` applies policy rules and injections before forwarding upstream.

- **Request Header Filtering:** The function `is_forwarded_request_header` filters out hop-by-hop headers or headers that should not be forwarded (`host`, `content-length`, `x-onecli-connection-id`) [apps/gateway/crates/proxy/src/forward.rs:30-65]().

- **Injection Calls & Policies:** Methods extensions on `PolicyEngine` are used to evaluate which credentials to inject and how to handle policy decisions [apps/gateway/crates/proxy/src/forward.rs:17-28]().

- **Responses on Miss:** If no credential injection was applied and upstream returns 401/403, the gateway generates a JSON error with instructions. This is done in `app_not_connected` function in `apps/gateway/crates/proxy/src/response.rs`, which builds a detailed error pointing to the dashboard’s connections page for remedy [apps/gateway/crates/proxy/src/response.rs:103-131]().

```mermaid
flowchart LR
  A[Agent Request] --> B["Gateway: forward_request()"]
  B --> C[PolicyEngine.match_injection_rules()]
  C -->|no match or no creds| D["forward_request() lets upstream respond 401/403"]
  D --> E["Response intercepted"]
  E --> F["response::app_not_connected() builds JSON error"]
  F --> G[Client (Agent/UI) informed of missing creds]
  C -->|success| H["Inject credentials into headers"]
  H --> I["Send upstream"]
```

### Debug Tips

- Check if the host/path patterns in injection config cover the intended request.
- Confirm secrets or app connections exist in DB and are attached to the requesting agent.
- Inspect gateway logs for interception and injection debug traces.

---

## 3. CA Trust Failures

### Problem Summary

Agent sandboxes and browsers inside them rely on trusting the gateway's CA certificate, which the runner daemon generates and distributes. Failures manifest as TLS handshake errors or browser rejections.

### Relevant Code and Data Flow

- The gateway uses a custom MITM CA for transparent interception.

- The supervisor container imports the CA into the sandbox environment at `/tmp/onecli-gateway-ca.pem`, then installs it into both:

  1. Node.js and CLI tools trust stores via `NODE_EXTRA_CA_CERTS` environment variable.
  2. Chromium's NSS database (`~/.pki/nssdb`) for browser trust.

- The `sandbox-supervisor` manages this trust-import on sandbox start.

- Tests such as the `chromium trusts the gateway CA` scenario in `apps/hosted-e2e/tests/browser-trust.test.ts` verify this import and idempotency of CA installation on park and wake cycles [apps/hosted-e2e/tests/browser-trust.test.ts:13-98]().

### Key Classes

- `GatewayServer` builds the TLS config with options to accept invalid certs for explicitly exempted hosts, implemented with `AcceptAnyServerCert` verifier [apps/gateway/crates/server/src/lib.rs:36-145](). This ensures parity between HTTP and WebSocket proxy access.

- The CA key and cert are managed by the CA package and injected into the sandbox supervised by `sandbox-supervisor`.

```mermaid
flowchart LR
  A[Gateway CA] --> B[Runner / Sandbox Supervisor]
  B --> C[Inject PEM to sandbox /tmp/onecli-gateway-ca.pem]
  C --> D[Install in Node/NSS Trust Stores]
  D --> E[Agents & Chromium inside sandbox trust proxies]
  E --> F[TLS Handshake succeeds on MITM requests]
```

### Troubleshooting

- Inspect NSS DB entries inside sandbox containers (`certutil -d sql:$HOME/.pki/nssdb -L`) to confirm gateway CA presence.

- Check sandbox supervisor logs for CA injection errors or skipped installs.

- Validate environment variables in sandbox startup (`NODE_EXTRA_CA_CERTS` etc.).

---

## 4. Upstream Response Timeout Handling

### Symptoms

Agent requests sent through the gateway hang indefinitely if the upstream server accepts the TCP connection but never sends response headers. This degrades platform reliability.

### Implementation Fix and Details

- Gateway now implements a **response-header timeout** for upstream requests. This only limits how long it will wait for the upstream server to send HTTP response headers.

- The logic is implemented in the proxy forwarding code pipeline (`forward_request`) which includes a timeout when awaiting response headers from upstream.

- If the timeout expires, the gateway returns a sanitized **504 Gateway Timeout** JSON error with `x-should-retry: false` indicating no client retry.

- Body streaming remains unbounded once headers are received, preserving Server-Sent Events (SSE) and long downloads.

### Tests

- `apps/gateway-e2e/tests/upstream-timeout.test.ts` describes two key scenarios:

  1. **Silent Upstream**: test server accepts connection but sends no headers. Gateway responds with 504 after configured timeout (e.g. 2 seconds).

  2. **Slow Body Upstream**: test server sends headers immediately then dribbles body chunks. Gateway lets body stream continue uninterrupted (no premature abort).

```mermaid
sequenceDiagram
  participant Client
  participant Gateway
  participant Upstream

  Client->>Gateway: Sends request
  Gateway->>Upstream: Forwards request
  Upstream-->>Gateway: Connection accepted but no headers
  Gateway->>Gateway: Waits up to HEADER_TIMEOUT_SECS (e.g. 2s)
  alt timeout exceeded
    Gateway-->>Client: 504 Gateway Timeout (x-should-retry=false)
  else headers received
    Upstream-->>Gateway: Headers + streaming body
    Gateway-->>Client: Streams response body as it arrives
  end
```

_Sources: apps/gateway-e2e/tests/upstream-timeout.test.ts, apps/gateway/crates/proxy/src/forward.rs, apps/gateway/crates/server/src/lib.rs_

---

## 5. Unlicensed Gateway Responses

### Problem

The gateway must respond appropriately when requests come from unauthorized or unlicensed agents or workspaces, e.g., in Enterprise edition or plan enforcement scenarios.

### Response Handling

- `apps/gateway/crates/proxy/src/response.rs` contains pre-built JSON response functions for various gateway error conditions.

- For unlicensed or denied access, the gateway returns JSON errors with non-retryable status codes (403, 409).

- For example, `app_not_connected` and `multiple_connections_axum` provide specific user guidance JSON payloads with links to the dashboard for connection setup.

- These JSON responses include headers like `"x-should-retry": "false"` to instruct clients not to retry.

```mermaid
flowchart LR
  A[Agent request] --> B[Gateway license check]
  B -->|Unlicensed or denied| C["response::app_not_connected() or error response"]
  C --> D[400/403/407 JSON error with no-retry header]
  D --> E[Agent/client shows message with dashboard connect URL]
```

This tight coupling between license state, agent identity, and response ensures agents get immediate actionable feedback preventing confusing gateway behavior.

---

## 6. Sandbox Start and Park Issues

### Functional Context

The sandbox supervisor (`apps/sandbox-supervisor`) controls container lifecycle for agent execution environments. It handles starting, parking (stopping container without deletion), and cleanup.

Failures or misbehaviors here cause:

- Agents failing to start or restart properly.
- CA trust or environment variables missing after restart.
- Orphaned containers not releasing resources.

### Key Code Areas

- The `sandbox-supervisor` contains logic to import CA certs, inject environment variables, and maintain the persistent `/workspace` volume as the durable home of agents. This is verified by the **machine capability** teaching fragment in `apps/sandbox-supervisor/src/capabilities/machine.ts` which is pinned to maintain consistent durable state expectations [apps/sandbox-supervisor/src/capabilities/machine.ts:1-76]().

- The supervisor also cleans up updater state (like for the `jcode` runtime) to ensure pinned runtime and avoid drift. Functions such as `cleanJcodeUpdaterState` safely remove updater artifacts without disturbing user session data [apps/sandbox-supervisor/src/harness/jcode.ts:30-160]() are critical for consistent behavior.

- Parking and waking sandboxes re-import the MITM CA into the NSS store, preserving TLS trust between runs (proven in hosted e2e tests) [apps/hosted-e2e/tests/browser-trust.test.ts:13-98]().

### Data Flow Diagram of Sandbox Lifecycle and CA Injection

```mermaid
flowchart TD
  subgraph Supervisor Container
    A[Start Sandbox] --> B[Inject MITM CA PEM into /tmp/]
    B --> C[Install CA into Node env vars & NSS DB]
    C --> D[Run Agent inside Container]
    D --> E[Park Sandbox: stop container]
    E --> F[Wake Sandbox: restart container]
    F --> B
  end
  D -->|Agent sends HTTP requests via gateway| G[Gateway & Runner]
```

### Troubleshooting Sandbox Issues

- Inspect supervisor logs for CA injection or mount failures.

- Verify that pinned binaries (`jcode`) are resolved correctly to avoid execution failures [apps/sandbox-supervisor/src/harness/jcode.ts:50-90]().

- Confirm persistent volumes contain expected data (`/workspace`, `.home`).

- When sandbox errors occur on wake, ensure environment re-imports the CA and that TLS handshake failures do not originate there.

---

## 7. Summary Table of Failure Modes and Remedies

| Issue                               | Affected Component(s)                   | Key Functions/Classes          | Diagnostic Steps                                           |
|-----------------------------------|---------------------------------------|-------------------------------|------------------------------------------------------------|
| Credential injection miss          | Gateway proxy forwarding              | `forward_request()` (proxy)   | Check injection rules; verify secrets and policy evaluation |
| Upstream TLS CA trust failure     | Sandbox supervisor, Gateway TLS config | CA injection code, `AcceptAnyServerCert` verifier | Verify CA installed in NSS & env vars; test TLS handshakes  |
| Upstream timeout hang             | Gateway proxy forwarding              | Upstream timeout in forwarding | Observe timeout logs; test silent upstream behavior         |
| Unlicensed gateway response       | Gateway response builder              | `response::app_not_connected` | Check license state; verify agent tokens and grants         |
| Sandbox start/park issues         | Sandbox supervisor, container runtime| CA injection, environment setup | Inspect sandbox logs; verify volume persistence and CA setup|

---

## 8. Natural Language to Code Entity Mapping

### Diagram: Gateway Request Flow and Credential Injection Points

```mermaid
flowchart LR
  Agent["Agent request"]
  GatewayProxy["Gateway Proxy Module\n`forward_request` in `proxy/src/forward.rs`"]
  PolicyEngine["Policy Engine\n`PolicyEngine` trait extensions"]
  Injection["Credential Injection\n`inject` module"]
  Upstream["Upstream HTTP server"]
  GatewayResponse["Gateway response helpers\n`response.rs`"]

  Agent --> GatewayProxy
  GatewayProxy --> PolicyEngine
  PolicyEngine --> Injection
  Injection --> GatewayProxy
  GatewayProxy --> Upstream
  Upstream --> GatewayProxy
  GatewayProxy --> GatewayResponse
  GatewayResponse --> Agent
```

### Diagram: Sandbox Supervisor Lifecycle and CA Trust

```mermaid
flowchart LR
  Supervisor["Sandbox Supervisor\n`apps/sandbox-supervisor`"]
  JcodePin["Jcode Binary Pin\nresolveJcodeBinary() in `harness/jcode.ts`"]
  CAInjection["CA Injection\ninject CA into sandbox\nNSS DB & env vars"]
  ContainerLifecycle["Container Start/Park\nContainer runtime APIs"]
  AgentRuntime["Agent Runtime\nRuns in Sandbox"]

  Supervisor --> JcodePin
  Supervisor --> CAInjection
  CAInjection --> ContainerLifecycle
  ContainerLifecycle --> AgentRuntime
  AgentRuntime --> Supervisor
```

---

## 9. Conclusion

This page outlined the main failure points and debugging paths for OneCLI’s gateway and sandbox environment. It covered the gateway’s credential injection and policy enforcement mechanisms, upstream TLS trust via CA injection, robust upstream timeout handling, gateway error response patterns for unlicensed requests, and sandbox lifecycle management including persistent state contracts and runtime binary pins.

Understanding these intertwined components helps development and operations teams quickly diagnose common faults and tune OneCLI deployments for reliability and correctness.

---

### Sources

- `apps/gateway/crates/proxy/src/forward.rs:1-169`, `apps/gateway/crates/proxy/src/response.rs:1-170`
- `apps/gateway-e2e/tests/upstream-timeout.test.ts:1-156`
- `apps/gateway/crates/server/src/lib.rs:1-162`
- `apps/sandbox-supervisor/src/capabilities/machine.ts:1-77`
- `apps/sandbox-supervisor/src/harness/jcode.pin.test.ts:1-160`
- `apps/hosted-e2e/tests/browser-trust.test.ts:1-98`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [package.json](package.json)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/lib/env.ts](packages/api/src/lib/env.ts)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/services/channels/channel-ingestion-service.ts](packages/api/src/services/channels/channel-ingestion-service.ts)
- [packages/api/src/services/channels/channels.pg.test.ts](packages/api/src/services/channels/channels.pg.test.ts)
- [packages/api/src/services/channels/providers/slack/dispatch.ts](packages/api/src/services/channels/providers/slack/dispatch.ts)
- [packages/api/src/services/channels/providers/slack/provider.ts](packages/api/src/services/channels/providers/slack/provider.ts)
- [packages/api/src/services/channels/providers/slack/reach-card.ts](packages/api/src/services/channels/providers/slack/reach-card.ts)
- [packages/api/src/services/channels/reach-facet-contract.test.ts](packages/api/src/services/channels/reach-facet-contract.test.ts)
- [packages/api/src/services/channels/turn-receipt-service.ts](packages/api/src/services/channels/turn-receipt-service.ts)
- [packages/api/src/services/channels/types.ts](packages/api/src/services/channels/types.ts)
- [packages/api/src/testing/hermetic-env.ts](packages/api/src/testing/hermetic-env.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/prisma/schema.prisma](packages/db/prisma/schema.prisma)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [turbo.json](turbo.json)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used within the OneCLI codebase. It serves as a bridge between high-level functional requirements and the underlying implementation to help developers navigate the code and understand the system.

---

## Core Concepts

### Gateway (Proxy)
The **Gateway** is a Rust-based transparent HTTP/HTTPS MITM proxy that intercepts outbound requests from agent sandboxes. It authenticates requests via the `Proxy-Authorization` header (which carries agent tokens prefixed with `aoc_`), applies credential injection and policy, and then forwards requests upstream.

- **Implementation Details:**
  - Built as a hyper-based HTTP server (`GatewayServer` in `src/gateway.rs`).
  - Implements dynamic TLS MITM (man-in-the-middle) interception using its CA.
  - Uses a policy engine (`PolicyEngine`) to determine which credentials (secrets, app connections) to inject into outbound requests.
  - Injects credentials as headers or query parameters based on matching secret host/path patterns.
  - Manages credential rotation and caches for efficiency.

- **Key Code Entities:**
  - `GatewayServer` ([apps/gateway/src/gateway.rs:103-106]())
  - MITM logic (`mitm::mitm`) ([apps/gateway/src/gateway/mitm.rs:47-60]())
  - Forwarding requests (`forward_request`) ([apps/gateway/src/gateway/forward.rs:144-156]())
  - Injection rules and application logic (`apply_injections`) ([apps/gateway/src/inject.rs:78-132]())
  - Agent identification (`find_agent_by_token`) ([apps/gateway/src/db.rs:24-31]())

---

### Sandbox
A **Sandbox** is an isolated execution environment — a lightweight VM or container (typically Docker) that hosts an individual agent's runtime. Each sandbox has:

- Its own filesystem and isolated process space.
- A supervisor (`sandbox-supervisor`) that mediates turn execution and sidecar capabilities.
- Network egress proxied through the Gateway, enforcing injected credentials and policies.

- **Key Code Entities:**
  - Runner daemon (`runner`) manages starting/parking/reaping sandboxes ([apps/runner/src](), configuration in [.env.example:108-131]()).
  - Sandbox Supervisor (`sandbox-supervisor`): implements the harness interface and turn lifecycle ([apps/sandbox-supervisor/src]()).
  - Installation fingerprint logic, sandbox lifecycle hooks.

---

### Presence
**Presence** represents an agent's connectivity or attachment state to an external messaging platform (initially Slack). It reflects an agent's active bot user and its state within that platform.

- Presence entries track the bot user id, status flags, and transport connection type (events or socket).
- They enable inbound event reception and dispatch for that agent from the platform.
- The presence's state controls whether an agent can receive or send messages in the messaging channel.

- **Key Code Entities:**
  - Presence models and states: [packages/api/src/services/channels/types.ts:52-58]()
  - Slack presence credentials parsing: [packages/api/src/services/channels/providers/slack/types.ts]()
  - Presence status lifecycle managed in the channels control plane ([packages/api/src/services/channels/channel-ingestion-service.ts]()).

---

### Reach Grant
A **Reach Grant** is a permission that allows an agent to receive messages from or send messages to a specific external identity or conversation space (e.g., a Slack channel or user DM).

- Grants specify scopes like "approved", "members_only", or "blocked".
- Represented by rows associating an agent with a target space or user on the messaging platform.
- Reach grants control inbound routing and ensure privacy through deterministic human-in-the-loop approvals.

- **Key Code Entities:**
  - Reach grant model and service: [packages/api/src/services/channels/agent-reach-service.ts]()
  - Slack-specific rendering in reach cards: [packages/api/src/services/channels/providers/slack/reach-card.ts]()

---

### Ingestion Door
An **Ingestion Door** is the HTTP endpoint in the channels control plane that ingests inbound events (messages, invites) from external messaging platforms.

- Validates and normalizes incoming events into a provider-neutral internal vocabulary.
- Includes security fencings like idempotency, org membership validation, and anti-replay.
- Dispatches normalized events for further processing by adapter daemons or agent message handlers.

- **Key Code Entities:**
  - Channel adapter routes handling ingestion: [packages/api/src/routes/channel-adapter.ts]()
  - Channel ingestion service: [packages/api/src/services/channels/channel-ingestion-service.ts]()

---

### Rotate-on-Use
**Rotate-on-Use** is a rotation policy for integration credentials (such as OAuth tokens) that triggers credential rotation every time they are used.

- Enables continuous automatic refreshing of short-lived credentials.
- Used primarily in Slack channel integrations to avoid stale tokens.
- Rotation implemented by calls to the provider’s token refresh endpoints on every API call.
  
- **Key Code Entities:**
  - Rotation logic in Slack provider: `rotateConfigToken` in [packages/api/src/services/channels/providers/slack/provider.ts:33-70]()
  - OAuth token rotation handled in the `channel-integration-service`.

---

### Seam
A **Seam** is an abstraction boundary in the codebase between open-core and enterprise directories or between distinct packages and runtime layers.

- Enforced by compile-time and test-time contracts.
- Cross-seam dependencies are minimized; crossing debt is carefully managed.
- Examples include boundaries between `apps/` (services) and `packages/` (libraries), or between open-source and licensed features in `ee/`.

- **Key Code Entities:** 
  - Boundary enforcement tests in [packages/api/src/licensing/ee-boundary.test.ts]()
  - Import guards and runtime feature flag gating.

---

### Crossing Debt
**Crossing Debt** refers to violations or compromises made in maintaining seams, where one package or module leaks implementation details or dependencies into another, typically across licensed boundaries.

- Managed by reviewing import paths and test enforcement.
- Crossings outside authorized seams require licensing checks.

- **Key Code Entities:**
  - Enforcement tests and logging in [packages/api/src/licensing/ee-boundary.test.ts]()

---

### Edition
**Edition** is the deployment flavor configuration, primarily distinguishing "cloud" vs "onprem" (self-hosted) builds.

- Governed by environment variables `EDITION` and `NEXT_PUBLIC_EDITION`.
- The code branches and enables feature flags based on edition + entitlement state.
- Licensing gates enforce which features can run in each edition.

- **Key Code Entities:**
  - Edition parse and capabilities (`parseEdition`, `capabilitiesFor`) in [packages/api/src/lib/env.ts:33-46]()
  - Enforcement by `CAPS` flags used throughout the API and gateway code.

---

### BYOC
**BYOC** ("Bring Your Own Credentials") refers to the model where customers use their own OAuth client IDs, secrets, or tokens for third-party app integrations rather than the platform's managed credentials.

- Allows orgs to independently manage and rotate their external credentials.
- Supported for OAuth app connections in the API and gateway.
- Differentiated in org models, e.g., `Organization.byoEnabled` flag in the DB.

- **Key Code Entities:**
  - BYOC flags in `Organization` model ([packages/db/prisma/schema.prisma:16-83]())
  - OAuth app flow and app connection service ([packages/api/src/services/oauth-app-connections.ts]())

---

### Turn
A **Turn** represents one iteration or step in an ongoing conversation with an agent.

- Turn model records requests, agent actions, responses, and timestamps.
- Enables live turn replay and transcript rendering in the dashboard.
- Turn lifecycle supports cancellations, ceiling timeouts, and heartbeat liveness.

- **Key Code Entities:**
  - Prisma `Turn` model ([packages/db/prisma/schema.prisma:859-910]())
  - Turn processing in the sandbox supervisor and runner ([apps/sandbox-supervisor/src/turn.rs]())
  - Agent API routes handling turns ([packages/api/src/routes/turn.ts]())

---

### Due Work
**Due Work** refers to scheduled agent tasks or turns that are ready to run and awaiting execution.

- Managed in the control plane's work queue, polled by runners.
- Runs inside sandboxes during their lifecycle, coordinated by the sandbox supervisor.
- Includes crons, scheduled agent behavior, and immediate turn execution.

- **Key Code Entities:**
  - Runner polling and task fetching ([apps/runner/src/main.rs](), `poll_due_work`)
  - Work dispatch in API control plane ([packages/api/src/services/runner-service.ts]())

---

### Installation Fingerprint
An **Installation Fingerprint** is a unique identifier representing the installation state of an agent's dependencies and runtime environment.

- Used to decide whether sandbox environment upgrades or reinstalls are needed.
- Generated based on installed package versions and agent configuration.
- Cached and checked during runner orchestration.

- **Key Code Entities:**
  - Installation fingerprint computation in runner and sandbox supervisor ([apps/runner/src/fingerprint.rs]())
  - Used within sandbox lifecycle management ([apps/runner/src/main.rs]())

---

### Harness
A **Harness** is the runtime adapter that mediates how conversation turns are executed inside the sandbox.

- Supports standardized instructions to the isolated agent runtime.
- Implements turn start, progress steering, and termination signaling.
- Supports multiple provider adapters; `jcode` is the primary one currently.

- **Key Code Entities:**
  - Harness interface defined in the agent protocol package ([packages/agent-protocol/src/harness.ts]())
  - Implemented in sandbox supervisor ([apps/sandbox-supervisor/src/harness.rs]())

---

### jcode
**jcode** is the primary harness adapter runtime inside the sandbox supervisor.

- Maps tools to skill invocations.
- Constructs prompts and manages background merging/self-wake.
- Tested via mock providers for unit and integration tests.

- **Key Code Entities:**
  - `jcode` harness adapter ([apps/sandbox-supervisor/src/harness/jcode.rs]())
  - See `jcode Harness Adapter` section in the changelog [CHANGELOG.md:8]()

---

### KMS Envelope
The **KMS Envelope** is the cloud key management contract used for secret encryption/decryption.

- Secrets are encrypted with AES-256-GCM locally.
- The KMS Envelope protocol wraps these secrets for remote KMS-based key management.
- Shared and verified between TypeScript and Rust implementations.

- **Key Code Entities:**
  - KMS envelope contract in encryption libraries ([packages/api/src/lib/kms-envelope.ts]())
  - Secret encryption in the gateway and API layers ([apps/gateway/src/inject.rs:50-120]())

---

### Hermetic Env
A **Hermetic Environment** is an isolated, deterministic test environment that resets environment variables, disables ambient side effects, and pins feature flags for reliable testing.

- Critical for reproducing behavior independently of developer shell environment leaks.
- Used in Vitest tests to freeze edition flags, DB connection strings, and external integrations.
  
- **Key Code Entities:**
  - `hermetic-env.ts` setup ([packages/api/src/testing/hermetic-env.ts]())
  - Setup wired in `vitest.config.ts` to run before test files.

---

## Architecture Diagram: Natural Language Terms to Code Entities

```mermaid
graph TD
  NLAgent["Agent"] -->|Token| DBAgent["Agent (Prisma Model)"]
  NLAgent -->|Auth Lookup| GatewayDB["find_agent_by_token()"]
  GatewayDB --> GatewaySrv["GatewayServer::run"]
  GatewaySrv --> Injection["apply_injections()"]
  Injection --> SecretPool["SecretPool / InjectionRule"]
  
  NLGateway["Gateway (Proxy)"] --> GatewaySrv
  NLGateway --> MITM["mitm::mitm()"]
  GatewaySrv --> Forward["forward_request()"]
  
  NLRunner["Runner"] --> RunnerDaemon["Runner Daemon"]
  RunnerDaemon --> Sandbox["Sandbox / Container"]
  Sandbox --> Supervisor["Sandbox Supervisor"]
  Supervisor --> Harness["Harness Interface"]
  Harness --> JCode["jcode Harness Adapter"]
```

---

## Architecture Diagram: Channel Concepts to Code

```mermaid
graph TD
  ChannelPresence["Presence"] --> PresenceModel["channels/types.ts: PresenceStatus"]
  PresenceModel --> SlackTypes["slack/types.ts: SlackPresenceCredentials"]
  SlackTypes --> SlackProvider["slack/provider.ts"]
  
  ChannelReachGrant["Reach Grant"] --> ReachService["agent-reach-service.ts"]
  ReachService --> SlackReachCard["slack/reach-card.ts"]
  
  ChannelIngestionDoor["Ingestion Door (Inbound Events)"] --> IngestionSvc["channel-ingestion-service.ts"]
  IngestionSvc --> AdapterRoutes["routes/channel-adapter.ts"]
  AdapterRoutes --> SlackDispatch["slack/dispatch.ts"]
  
  RotateOnUse["Rotate-on-Use"] --> SlackProvider
```

---

# Summary Table of Terms and Code References

| Term                   | Definition Summary                                                        | Representative Code Location(s)                                        |
| ---------------------- | -------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Gateway                | Rust HTTPS MITM proxy for agent requests with credential injection        | [apps/gateway/src/gateway.rs:103-106](), [apps/gateway/src/inject.rs]() |
| Sandbox                | Containerized isolated agent runtime with supervisor and harness          | Runner: [apps/runner/src], Supervisor: [apps/sandbox-supervisor/src]  |
| Presence               | Agent's identity and connection state on messaging platforms (Slack)      | [packages/api/src/services/channels/types.ts](), [slack/provider.ts]() |
| Reach Grant            | Permission allowing agent communication with external spaces or people    | [packages/api/src/services/channels/agent-reach-service.ts]()         |
| Ingestion Door         | API entrypoint for inbound messaging events                               | [packages/api/src/routes/channel-adapter.ts](), [channel-ingestion-service.ts]() |
| Rotate-on-Use          | Auto-rotate API tokens on each usage                                      | [packages/api/src/services/channels/providers/slack/provider.ts:33-70]() |
| Seam                   | Codebase boundary enforcing modularity and license separation              | [packages/api/src/licensing/ee-boundary.test.ts]()                    |
| Crossing Debt          | Violation of seam boundaries                                             | [packages/api/src/licensing/ee-boundary.test.ts]()                    |
| Edition                | Deployment flavor: cloud or self-host                                    | [packages/api/src/lib/env.ts:33-46]()                                 |
| BYOC                   | Bring Your Own Credentials for OAuth app integration                      | [packages/db/prisma/schema.prisma:16-83](), OAuth service files       |
| Turn                   | One conversational interaction step between user and agent               | [packages/db/prisma/schema.prisma:859-910](), [sandbox-supervisor/src/turn.rs]() |
| Due Work               | Agent work scheduled and ready to run                                    | [apps/runner/src/main.rs](), [packages/api/src/services/runner-service.ts]() |
| Installation Fingerprint| Unique hash representing agent env installed state                       | [apps/runner/src/fingerprint.rs]()                                    |
| Harness                | Runtime adapter interface handling turn execution                         | [packages/agent-protocol/src/harness.ts](), [sandbox-supervisor/src/harness.rs]() |
| jcode                  | The default harness runtime adapter inside sandbox                        | [apps/sandbox-supervisor/src/harness/jcode.rs](), [CHANGELOG.md:8]()  |
| KMS Envelope           | Envelope encryption contract for cloud KMS integration                    | [packages/api/src/lib/kms-envelope.ts]()                              |
| Hermetic Env           | Deterministic, isolated test environment setup                            | [packages/api/src/testing/hermetic-env.ts]()                          |

---

**Sources:**  
- [apps/gateway/src/gateway.rs]()  
- [apps/gateway/src/gateway/mitm.rs]()  
- [apps/gateway/src/connect.rs]()  
- [apps/gateway/src/inject.rs]()  
- [apps/gateway/src/forward.rs]()  
- [apps/gateway/src/apps.rs]()  
- [packages/db/prisma/schema.prisma]()  
- [.env.example]()  
- [packages/api/src/lib/env.ts]()  
- [packages/api/src/testing/hermetic-env.ts]()  
- [packages/api/src/services/channels/types.ts]()  
- [packages/api/src/services/channels/providers/slack/provider.ts]()  
- [packages/api/src/services/channels/providers/slack/reach-card.ts]()  
- [packages/api/src/services/channels/channel-ingestion-service.ts]()  
- [apps/runner/src]()  
- [apps/sandbox-supervisor/src]()  
- [packages/agent-protocol/src/harness.ts]()  
- [CHANGELOG.md]()