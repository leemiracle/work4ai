<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 3 Data, Contracts and Sync · fetched 2026-11-19 -->

# Data, Contracts and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md](.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md)
- [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md](.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md)

</details>



## Purpose and Scope

This section provides a high-level overview of how data flows from Postgres to clients across the HumanLayer (RIPTIDE) monorepo, and how typed contracts bind the various backend services, desktop shells, and frontend applications together. 

For deep technical details, implementations, and workflows, refer to the dedicated child pages:
- Database Schema and Migrations: See [Database Schema and Migrations](#3.1)
- oRPC and Effect RPC Contracts: See [oRPC and Effect RPC Contracts](#3.2)
- Electric SQL Sync and the Electric Proxy: See [Electric SQL Sync and the Electric Proxy](#3.3)
- Durable Streams and Collaborative Editing: See [Durable Streams and Collaborative Editing](#3.4)
- Shared Schemas and Session SDK Packages: See [Shared Schemas and Session SDK Packages](#3.5)

---

## End-to-End Data Flow Architecture

Data synchronization and RPC communication bridge the backend persistence layer with user interfaces and daemon hosts. The pipeline integrates Postgres, Electric SQL shapes, type-safe contracts, and reactive client state.

**Data Flow Architecture**

```mermaid
graph TB
    subgraph "Persistence Layer"
        Postgres["Postgres DB<br/>packages/db"]
        Drizzle["Drizzle Migrations<br/>packages/db/drizzle"]
    end
    
    subgraph "Sync & Proxy Layer"
        Proxy["Electric Proxy<br/>apps/riptide-electric-proxy"]
        SyncPkg["Sync Utilities<br/>packages/sync"]
    end
    
    subgraph "Contract & RPC Layer"
        ApiContract["API Contracts<br/>contracts/riptide-api-contract"]
        ElectronRpc["Electron RPC<br/>contracts/riptide-electron-rpc"]
    end
    
    subgraph "Client Applications"
        Daemon["Riptide Daemon<br/>apps/riptide-daemon"]
        UI["Riptide UI<br/>apps/riptide-ui"]
    end

    Postgres -->|replication| Proxy
    Proxy -->|shape subscription| SyncPkg
    SyncPkg -->|TanStack DB collections| UI
    ApiContract -->|oRPC / OpenAPI| UI
    ApiContract -->|oRPC / OpenAPI| Daemon
    ElectronRpc -->|Effect RPC| UI
    Drizzle --> Postgres

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:1-25](), [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md:1-30]()

---

## 3.1 Database Schema and Migrations

Persistence in the RIPTIDE monorepo is managed via `packages/db`, defining Drizzle ORM schemas, Effect schemas, and Zod schemas that are used isomorphically across the backend and client packages. 

- **Schema Definition:** Tables, relations, and types are defined using Drizzle and mirrored with Effect schemas to parse untrusted values at boundaries [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:1-15]().
- **Migrations & Rebase Workflow:** The `drizzle/` directory holds migration scripts, and a rebase workflow handles schema evolution across staging and production environments.

For details, see [Database Schema and Migrations](#3.1).

---

## 3.2 oRPC and Effect RPC Contracts

Typed contracts ensure end-to-end type safety between servers, daemons, and clients without manual payload casting.

**Contracts and RPC Code Mapping**

```mermaid
graph LR
    subgraph "Contracts Package"
        ApiContract["riptide-api-contract<br/>contracts/riptide-api-contract"]
        ElectronRpc["riptide-electron-rpc<br/>contracts/riptide-electron-rpc"]
    end
    
    subgraph "Consumers"
        ApiServer["Riptide API<br/>apps/riptide-api"]
        ElectronMain["Electron Main<br/>apps/riptide-electron"]
        Renderer["UI Renderer<br/>apps/riptide-ui"]
    end

    ApiContract -->|oRPC Router Hierarchies| ApiServer
    ApiContract -->|OpenAPI Generation| Renderer
    ElectronRpc -->|Effect RPC Bridge| ElectronMain
    ElectronRpc -->|Effect RPC Bridge| Renderer

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

- **API-Side and Daemon-Side Hierarchies:** `contracts/riptide-api-contract` defines dual router hierarchies for cloud APIs and local daemons, supporting automatic OpenAPI generation.
- **Electron RPC:** `contracts/riptide-electron-rpc` implements Effect RPC communication channels between the Electron main process and renderer views.

For details, see [oRPC and Effect RPC Contracts](#3.2).

Sources: [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md:1-20]()

---

## 3.3 Electric SQL Sync and the Electric Proxy

Real-time synchronization relies on Electric SQL to stream Postgres data shapes directly to clients.

- **Authorization Proxy:** `apps/riptide-electric-proxy` intercepts sync requests and evaluates shape authorization rules.
- **Client Collections:** `packages/sync` provides TanStack DB collection utilities and client-side collection patterns for reactive state management.

For details, see [Electric SQL Sync and the Electric Proxy](#3.3).

---

## 3.4 Durable Streams and Collaborative Editing

Collaborative editing and session streaming are handled by specialized stream infrastructure packages.

- **Packages:** `packages/streams` and `packages/y-durable-streams` implement core streaming primitives and Y.js bindings.
- **Server Infrastructure:** `docker/durable-streams-server` hosts the backend services enabling Y.js-over-durable-streams synchronization for shared documents and sessions.

For details, see [Durable Streams and Collaborative Editing](#3.4).

---

## 3.5 Shared Schemas and Session SDK Packages

Common domain models, agent parameters, and session SDKs are isolated in reusable packages to prevent code duplication across plugins and agents.

- **Schemas:** `packages/schemas` houses coding-agent configurations and model-provider schemas.
- **Session SDK Family:** The `session-sdk-*` collection (including base, sessions, tools, diffs, artifacts, and auth packages) provides standardized tooling consumed by agents and plugins.

For details, see [Shared Schemas and Session SDK Packages](#3.5).

---

