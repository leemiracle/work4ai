<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 3 Core Architecture · fetched 2026-11-16 -->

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

