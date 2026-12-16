<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL_FOR_AGENTS.md](INSTALL_FOR_AGENTS.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [TODOS.md](TODOS.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md)
- [docs/architecture/KEY_FILES.md](docs/architecture/KEY_FILES.md)
- [docs/mcp/DEPLOY.md](docs/mcp/DEPLOY.md)
- [docs/tutorials/company-brain.md](docs/tutorials/company-brain.md)
- [docs/tutorials/personal-brain.md](docs/tutorials/personal-brain.md)
- [src/cli.ts](src/cli.ts)
- [src/cli/cli-error.ts](src/cli/cli-error.ts)
- [src/cli/command-table.ts](src/cli/command-table.ts)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/commands/thin-client-routing.ts](src/commands/thin-client-routing.ts)
- [src/core/engine.ts](src/core/engine.ts)
- [src/core/migrate.ts](src/core/migrate.ts)
- [src/core/operation-manifest.generated.ts](src/core/operation-manifest.generated.ts)
- [src/core/operations-descriptions.ts](src/core/operations-descriptions.ts)
- [src/core/operations.ts](src/core/operations.ts)
- [src/core/ops/get-page-projection.ts](src/core/ops/get-page-projection.ts)
- [src/core/ops/pages.ts](src/core/ops/pages.ts)
- [src/core/pglite-engine.ts](src/core/pglite-engine.ts)
- [src/core/pglite-lock.ts](src/core/pglite-lock.ts)
- [src/core/pglite-schema.ts](src/core/pglite-schema.ts)
- [src/core/postgres-engine.ts](src/core/postgres-engine.ts)
- [test/cli-dispatch-phase.test.ts](test/cli-dispatch-phase.test.ts)
- [test/cli-thin-client-refusal-matrix.test.ts](test/cli-thin-client-refusal-matrix.test.ts)
- [test/doctor.test.ts](test/doctor.test.ts)
- [test/fixtures/goldens/cli/dispatch-phase.json](test/fixtures/goldens/cli/dispatch-phase.json)
- [test/fixtures/goldens/cli/help-and-errors.json](test/fixtures/goldens/cli/help-and-errors.json)
- [test/fixtures/goldens/cli/literal-imports.json](test/fixtures/goldens/cli/literal-imports.json)
- [test/fixtures/goldens/cli/membership-sets.json](test/fixtures/goldens/cli/membership-sets.json)
- [test/fixtures/goldens/cli/thin-client-cases.json](test/fixtures/goldens/cli/thin-client-cases.json)
- [test/fixtures/goldens/cli/thin-client-routing.json](test/fixtures/goldens/cli/thin-client-routing.json)
- [test/fixtures/goldens/cli/tools-json.json](test/fixtures/goldens/cli/tools-json.json)
- [test/list-pages-truncation.test.ts](test/list-pages-truncation.test.ts)
- [test/migrate.test.ts](test/migrate.test.ts)
- [test/pglite-init-classifier.test.ts](test/pglite-init-classifier.test.ts)
- [test/pglite-lock.test.ts](test/pglite-lock.test.ts)
- [test/recall-budget-policy-thin-cli.test.ts](test/recall-budget-policy-thin-cli.test.ts)
- [test/thin-client-routing.test.ts](test/thin-client-routing.test.ts)

</details>



Overview of the contract-first design, the `BrainEngine` interface, and how the CLI, MCP server, and operations layer fit together. This is a parent page providing a high-level overview of GBrain's core subsystems; detailed subsystem documentation is maintained in the child pages.

GBrain uses a contract-first architecture designed to ensure strict parity between human-facing interfaces (CLI) and machine-facing interfaces (Model Context Protocol). The system abstracts storage logic through a pluggable `BrainEngine` interface, allowing the operations layer to remain agnostic of whether the underlying database is an embedded PGLite instance or a managed Postgres cluster [src/core/engine.ts:29-41](), [src/core/postgres-engine.ts:28-41]().

## System Overview

The architecture is organized into three primary layers: the **Interface Layer** (`src/cli.ts`, `src/mcp/server.ts`), the **Operations Layer** (`src/core/operations.ts`, `src/core/ops/contract.ts`), and the **Storage Layer** (`src/core/postgres-engine.ts`, `src/core/pglite-engine.ts`).

Title: "System Component Flow"
```mermaid
%% Diagram: GBrain Component Architecture bridging Natural Language Space to Code Entity Space
graph TD
    subgraph "InterfaceLayer"
        CLI["src/cli.ts"]
        MCP["src/mcp/server.ts"]
    end

    subgraph "OperationsLayer"
        Ops["src/core/operations.ts::operations[]"]
        Contract["src/core/ops/contract.ts::OperationContext"]
    end

    subgraph "LogicAndServices"
        Import["src/core/import-file.ts::importFromFile"]
        Hybrid["src/core/search/hybrid.ts::hybridSearch"]
        Embed["src/core/embedding.ts::embed"]
        Expand["src/core/search/expansion.ts::expandQuery"]
    end

    subgraph "StorageLayer"
        Factory["src/core/engine-factory.ts::connectEngine"]
        PGEngine["src/core/postgres-engine.ts::PostgresEngine"]
        PGLite["src/core/pglite-engine.ts::PGLiteEngine"]
        DB[("Postgres / PGLite Database")]
    end

    CLI --> Ops
    MCP --> Ops
    Ops --> Contract
    Contract --> Factory
    Factory --> PGEngine
    Factory --> PGLite
    Ops --> Import
    Ops --> Hybrid
    Hybrid --> Expand
    Import --> PGEngine
    Import --> Embed
    PGEngine --> DB
    PGLite --> DB
```

Sources: [src/core/operations.ts:1-4](), [src/core/postgres-engine.ts:28-41](), [src/core/pglite-engine.ts:47-59](), [src/cli.ts:36-41]()

---

## 2.1 BrainEngine Interface & PostgresEngine

The `BrainEngine` interface defines the core contract for knowledge graph storage and retrieval APIs [src/core/engine.ts:29-41](). It abstracts database operations such as page CRUD, chunk management, link graphs, timelines, and fact storage.

There are two primary engine implementations:
- **PostgresEngine** — Connects to a managed or self-hosted Postgres server, implementing transactional safety, connection pooling, and advanced vector indexes [src/core/postgres-engine.ts:1-115]().
- **PGliteEngine** — An embedded Postgres variant powered by WASM for zero-configuration local usage and testing [src/core/pglite-engine.ts:1-115]().

For details, see [BrainEngine Interface & PostgresEngine](#2.1).

Sources: [src/core/engine.ts:29-41](), [src/core/postgres-engine.ts:1-115](), [src/core/pglite-engine.ts:1-115]()

---

## 2.2 Database Schema & Migrations

GBrain’s persistent store is centered around a Postgres schema that defines tables for pages, sources, links, chunks, and files. It supports HNSW vector indexes, GIN indexes for full-text search, and RLS security policies [TODOS.md:3-6]().

Schema migrations are managed via a versioned migration framework (`src/core/migrate.ts`) that applies idempotent DDL updates and verifies engine states.

For details, see [Database Schema & Migrations](#2.2).

Sources: [TODOS.md:3-6]()

---

## 2.3 Operations Contract (CLI & MCP Parity)

The operations layer (`src/core/operations.ts`) aggregates typed domain operations. Each operation includes JSON schemas, validation logic, and shared error codes [src/core/operations.ts:1-142](). These operations are auto-exposed to both the CLI and the MCP server [CLAUDE.md:41-42](). The `OPERATION_MANIFEST` [src/core/operation-manifest.generated.ts:12-190]() is generated from `src/core/operations.ts` and used by the MCP server and CLI dispatcher.

Title: "Operations Contract Mapping"
```mermaid
%% Diagram: Contract Operations Mapping to Engine and Logic Code Entities
graph LR
    subgraph "OperationDefinition"
        OP_REMEMBER["src/core/operation-manifest.generated.ts::remember"]
        OP_ENTITY["src/core/operation-manifest.generated.ts::entity"]
        OP_SYNTHESIZE["src/core/operation-manifest.generated.ts::synthesize"]
    end

    subgraph "EngineInterface"
        FN_ADD_FACTS["src/core/engine.ts::addFacts"]
        FN_GET_PAGE["src/core/engine.ts::getPage"]
        FN_THINK["src/core/engine.ts::think"]
    end

    subgraph "LogicLayer"
        FN_HYBRID_SEARCH["src/core/search/hybrid.ts::hybridSearch"]
        FN_EXPAND_QUERY["src/core/search/expansion.ts::expandQuery"]
    end

    OP_REMEMBER --> FN_ADD_FACTS
    OP_ENTITY --> FN_GET_PAGE
    OP_SYNTHESIZE --> FN_THINK
    FN_THINK --> FN_HYBRID_SEARCH
    FN_HYBRID_SEARCH --> FN_EXPAND_QUERY
```

For details, see [Operations Contract (CLI & MCP Parity)](#2.3).

Sources: [src/core/operations.ts:1-142](), [src/core/operation-manifest.generated.ts:12-190](), [CLAUDE.md:41-42](), [src/core/engine.ts:34-39]()

---

## 2.4 Knowledge Runtime & Output Layer

The Knowledge Runtime layer transforms raw content and search results into structured, scored knowledge representations. It includes the Resolver SDK, enrichment orchestrator, scheduler, and `BrainWriter` for durable write-through updates. The `gbrain dream` command orchestrates background tasks for enrichment and consolidation [README.md:35]().

For details, see [Knowledge Runtime & Output Layer](#2.4).

Sources: [README.md:35]()

---

## 2.5 Schema Packs, Sources & Scoping

GBrain uses versioned schema packs (e.g., `gbrain-base-v2`) to declare type taxonomies and pack validations. The source model (`SourceRow` [src/core/engine.ts:56-62]()) establishes logical namespaces, supporting federated queries and drift detection [CLAUDE.md:26-32]().

For details, see [Schema Packs, Sources & Scoping](#2.5).

Sources: [src/core/engine.ts:56-62](), [CLAUDE.md:26-32]()

---

## 2.6 Managed Persistence & Durable Writer

The managed persistence layer (`src/core/persistence`) coordinates durable write operations, page preparations, and maintenance transactions. It manages concurrency locks and projection drains to ensure consistency across writes [docs/architecture/KEY_FILES.md:48]().

For details, see [Managed Persistence & Durable Writer](#2.6).

Sources: [docs/architecture/KEY_FILES.md:48]()

---

## 2.7 Trust Channels, Write Gate & Security Boundaries

The trust layer governs communication channels, proposal ingestion, supersession gates, and owner actions. The write gate enforces security boundaries, secret-scanning patterns, and think sanitization rules. `OperationContext.remote` [CLAUDE.md:46-50]() distinguishes trusted local CLI callers from untrusted agent-facing callers, tightening filesystem confinement for remote operations.

For details, see [Trust Channels, Write Gate & Security Boundaries](#2.7).

Sources: [CLAUDE.md:46-50]()

---

## Subsystem Quick Links

- **[BrainEngine Interface & PostgresEngine](#2.1)** — Pluggable BrainEngine interface, PostgresEngine, PGLiteEngine, connection management, locking, schema initialization, and transactions.
- **[Database Schema & Migrations](#2.2)** — Postgres tables, index types (HNSW/GIN/tsvector), RLS policies, and the automated migration framework.
- **[Operations Contract (CLI & MCP Parity)](#2.3)** — Contract-first operations pattern, OperationContext, error handling, security boundaries, and source scoping.
- **[Knowledge Runtime & Output Layer](#2.4)** — Knowledge runtime SDK, enrichment orchestrators, scheduler, BrainWriter, and write-through durability.
- **[Schema Packs, Sources & Scoping](#2.5)** — Versioned schema packs, type taxonomies, source federation, isolated sources, and multi-source drift management.
- **[Managed Persistence & Durable Writer](#2.6)** — Managed-writer coordinator, prepared maintenance, projections drain, and revision conflict handling.
- **[Trust Channels, Write Gate & Security Boundaries](#2.7)** — Trust layer channels, write gate patterns, secret-scanning, and canonical-writer rules.

---

Sources summary:
[CLAUDE.md:26-32](), [CLAUDE.md:41-42](), [CLAUDE.md:46-50](), [docs/architecture/KEY_FILES.md:48](), [src/cli.ts:36-41](), [src/core/engine.ts:29-41](), [src/core/engine.ts:34-39](), [src/core/engine.ts:56-62](), [src/core/operation-manifest.generated.ts:12-190](), [src/core/operations.ts:1-4](), [src/core/operations.ts:1-142](), [src/core/pglite-engine.ts:1-115](), [src/core/pglite-engine.ts:47-59](), [src/core/postgres-engine.ts:1-115](), [src/core/postgres-engine.ts:28-41](), [README.md:35](), [TODOS.md:3-6]()

---

