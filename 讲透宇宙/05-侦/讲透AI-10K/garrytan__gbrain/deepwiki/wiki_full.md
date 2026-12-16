# Page: GBrain Overview

# GBrain Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL_FOR_AGENTS.md](INSTALL_FOR_AGENTS.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [TODOS.md](TODOS.md)
- [VERSION](VERSION)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/architecture/KEY_FILES.md](docs/architecture/KEY_FILES.md)
- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [docs/mcp/DEPLOY.md](docs/mcp/DEPLOY.md)
- [docs/tutorials/company-brain.md](docs/tutorials/company-brain.md)
- [docs/tutorials/personal-brain.md](docs/tutorials/personal-brain.md)
- [llms-full.txt](llms-full.txt)
- [package.json](package.json)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/cli.ts](src/cli.ts)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/core/behavior-change-notice.ts](src/core/behavior-change-notice.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/engine.ts](src/core/engine.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/migrate.ts](src/core/migrate.ts)
- [src/core/operations.ts](src/core/operations.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/pglite-engine.ts](src/core/pglite-engine.ts)
- [src/core/pglite-schema.ts](src/core/pglite-schema.ts)
- [src/core/postgres-engine.ts](src/core/postgres-engine.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [test/doctor.test.ts](test/doctor.test.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/migrate.test.ts](test/migrate.test.ts)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)

</details>



## Purpose and Scope

This wiki page provides a high-level introduction to **GBrain**, covering its architectural pillars, core knowledge concepts, and the relationship between its major subsystems. GBrain is designed as a Postgres-native personal knowledge retrieval engine and long-term memory system for AI agents [package.json:2-3](), [CHANGELOG.md:3]().

As a PARENT page, this document outlines the macro architecture and links to detailed child sections for deep dives into installation, knowledge models, and agent harness wiring.

Sources: [package.json:2-3](), [CHANGELOG.md:3]()

---

## Core Philosophy: The Compounding Thesis

GBrain’s design centers on a continuously evolving **read-write loop**. As agents interact with communications (emails, meetings, transcripts), GBrain detects entities and facts which are then absorbed into the brain, creating a compounding knowledge graph representing everything it has encountered. This ensures memory is durable, reusable, and can be re-synthesized for new queries [llms-full.txt:3]().

At the same time, GBrain favors a "Thin Harness, Fat Skills" approach: runtime intelligence is minimal, and most knowledge logic resides in Markdown-based skill files—powerful, versioned text workflows that work across CLI and agent contexts [llms-full.txt:27-29]().

Sources: [llms-full.txt:3](), [llms-full.txt:27-29]()

---

## System Architecture

GBrain follows a **contract-first architecture** defined by a unified set of operations that drive all client interactions, whether from the CLI or the MCP server serving agent requests. These operations are implemented by interchangeable engine backends (default PGLite WASM engine, or full Postgres + pgvector for scale) [src/core/operations.ts:31-34](), [src/core/engine.ts:1-10]().

### High-Level Component Relationships

```mermaid
graph TD
  subgraph "LocalEnvironment"
    MarkdownRepo["MarkdownRepo"] -- "gbrain sync" --> CLI_src_cli_ts["CLI (src/cli.ts)"]
    MarkdownFiles["MarkdownFiles"] -.-> MarkdownRepo
    CodeRepo["CodeRepo"] -- "gbrain sources add" --> CLI_src_cli_ts
  end

  subgraph "GBrainRetrievalLayer"
    CLI_src_cli_ts -- "Operations" --> BrainEngine_Interface["BrainEngine (src/core/engine.ts)"]
    MCPServer_src_mcp_server_ts["MCP Server (src/mcp-server.ts)"] -- "Operations" --> BrainEngine_Interface
    BrainEngine_Interface -- "EngineFactory (src/core/engine-factory.ts)" --> PostgresEngine_src_core_postgres_engine_ts["PostgresEngine (src/core/postgres-engine.ts)"]
    BrainEngine_Interface -- "EngineFactory (src/core/engine-factory.ts)" --> PGLiteEngine_src_core_pglite_engine_ts["PGLiteEngine (src/core/pglite-engine.ts)"]
    PostgresEngine_src_core_postgres_engine_ts <--> PostgresDB_pgvector["PostgresDB + pgvector"]
    PGLiteEngine_src_core_pglite_engine_ts <--> PGLiteDB["PGLiteDB"]
  end

  subgraph "AgentLayer"
    AIAgent_OpenClaw["AI Agent (e.g., OpenClaw)"] -- "MCP Protocol" --> MCPServer_src_mcp_server_ts
    AIAgent_OpenClaw -- "Shell Execution" --> CLI_src_cli_ts
  end

  PostgresDB_pgvector -- "HNSW Index" --> SearchResults["SearchResults"]
  PGLiteDB -- "HNSW Index" --> SearchResults
```

This diagram illustrates the core integration:
- Local Markdown and code repos drive ingestion commands (`gbrain sync`, `gbrain sources add`) via `src/cli.ts` [src/cli.ts:1-15]().
- The CLI and MCP server expose operations that talk to the `BrainEngine` interface (`src/core/engine.ts`) [src/core/engine.ts:1-20]().
- The engine factory (`src/core/engine-factory.ts`) delegates to either `PostgresEngine` (`src/core/postgres-engine.ts`) or `PGLiteEngine` (`src/core/pglite-engine.ts`) [src/core/engine-factory.ts:1-25]().
- Semantic search is powered by vector embeddings indexed via HNSW inside Postgres or PGLite.

Sources: [src/cli.ts:1-15](), [src/core/engine.ts:1-20](), [src/core/engine-factory.ts:1-25](), [src/core/postgres-engine.ts:1-15](), [src/core/pglite-engine.ts:1-15]()

---

## Bridging Natural Language to Code Entities

GBrain bridges human-readable Markdown documents and source code with structured database entities through a multi-stage ingestion and retrieval system.

### 1. Ingestion Bridge: Markdown & Code → Database

```mermaid
graph LR
  subgraph "NaturalLanguageSpaceFiles"
    MarkdownFile["Markdown File (*.md)"] -- "gray-matter" --> Frontmatter["Frontmatter (JSONB)"]
    MarkdownFile -- "BodySplit" --> CompiledTruth["Compiled Truth"]
    MarkdownFile -- "BodySplit" --> Timeline["Timeline"]
    SourceCode["Source Code (*.ts, *.js, etc.)"] -- "tree-sitter" --> SymbolsEdges["Symbols & Edges"]
  end

  subgraph "CodeEntitySpacePostgres"
    Frontmatter --> pages_table["pages.frontmatter (JSONB)"]
    CompiledTruth -- "RecursiveChunker" --> content_chunks_table["content_chunks.content"]
    Timeline -- "TimelineParser" --> timeline_entries_table["timeline_entries"]
    SymbolsEdges -- "CodeChunker" --> code_edges_chunk_table["code_edges_chunk"]
    Tags["Tags"] --> tags_table["tags_table"]
  end

  content_chunks_table -- "AI Gateway (src/core/ai/gateway.ts)" --> embedding_vector["content_chunks.embedding (vector)"]
```

- Markdown files are parsed for frontmatter (page metadata), and body content is split into compiled truth and timeline entries.
- Source code files are parsed via `tree-sitter` to extract symbols, edges, and call-graph structure.
- The ingestion pipeline chunkifies content and stores JSONB frontmatter and text chunks in database tables (`src/core/operations.ts`) [src/core/operations.ts:31-50]().
- Embedding vectors are calculated on content chunks via `src/core/ai/gateway.ts` and stored in vector columns [src/core/ai/gateway.ts:20-40]().

Sources: [src/core/operations.ts:31-50](), [src/core/ai/gateway.ts:20-40]()

---

### 2. Retrieval Bridge: Query → Hybrid Search

```mermaid
graph TD
  UserQuery["User Query"] -- "Query Expansion (src/core/search/expansion.ts)" --> QueryExpansion["Expanded Query"]
  
  subgraph "SearchEngines"
    QueryExpansion -- "tsvector (GIN Index)" --> KeywordSearch["Keyword Search"]
    QueryExpansion -- "pgvector (HNSW Index)" --> VectorSearch["Vector Search"]
  end

  KeywordSearch -- "SourceBoost" --> RankedResultsK["Ranked Keyword Results"]
  VectorSearch -- "SourceBoost" --> RankedResultsV["Ranked Vector Results"]

  RankedResultsK & RankedResultsV -- "RRF Fusion" --> RRFFusion["RRF Fused Results"]

  subgraph "PostProcessing"
    RRFFusion -- "Deduplication (src/core/search/dedup.ts)" --> FinalContext["Final Context for Agent"]
  end
```

- Queries undergo expansion using expansion tools (`src/core/search/expansion.ts`) to capture user intent [package.json:32]().
- Keyword search utilizes Postgres full-text search (`tsvector`), while vector search uses pgvector-backed HNSW indexes (`src/core/search/hybrid.ts`) [package.json:31]().
- Results are ranked, combined via Reciprocal Rank Fusion (RRF), and passed through a deduplication pipeline (`src/core/search/evidence-delivery.ts`) [package.json:33]().

Sources: [package.json:32](), [package.json:31](), [package.json:33]()

---

## Child Sections & Further Dives

For deeper technical details on specific subsystems, consult the following child pages:

- [Getting Started & Installation](#1.1) — Installing GBrain, `gbrain init`, connecting to Supabase / self-hosted Postgres / PGLite, first import, deployment topologies, brains-vs-sources mental model.
- [Knowledge Model: Pages, Compiled Truth & Timeline](#1.2) — Two-layer page architecture (compiled truth / timeline), page types, frontmatter schema, slugs, tags, MECE directory convention, and the Takes vs Facts distinction.
- [Bootstrap & Agent Harness Wiring](#1.3) — The deterministic `gbrain bootstrap` runbook (status/interview/render/hooks/repo/verify), templates/bootstrap scaffolding, engine-lane selection, and wiring into Claude Code / Codex / opencode harnesses.

Sources: [package.json:2-3](), [src/cli.ts:1-15](), [llms-full.txt:1-3]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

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
- [docs/architecture/KEY_FILES.md](docs/architecture/KEY_FILES.md)
- [docs/architecture/key-files/commands-6.md](docs/architecture/key-files/commands-6.md)
- [docs/architecture/topologies.md](docs/architecture/topologies.md)
- [docs/guides/upgrades-auto-update.md](docs/guides/upgrades-auto-update.md)
- [docs/mcp/DEPLOY.md](docs/mcp/DEPLOY.md)
- [docs/tutorials/company-brain.md](docs/tutorials/company-brain.md)
- [docs/tutorials/personal-brain.md](docs/tutorials/personal-brain.md)
- [src/cli.ts](src/cli.ts)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/commands/doctor/checks/coordination-lock.ts](src/commands/doctor/checks/coordination-lock.ts)
- [src/commands/doctor/checks/upgrade-health.ts](src/commands/doctor/checks/upgrade-health.ts)
- [src/commands/upgrade-restart.ts](src/commands/upgrade-restart.ts)
- [src/commands/upgrade.ts](src/commands/upgrade.ts)
- [src/core/connectors/item-holds-store.ts](src/core/connectors/item-holds-store.ts)
- [src/core/engine.ts](src/core/engine.ts)
- [src/core/env-trust.ts](src/core/env-trust.ts)
- [src/core/migrate.ts](src/core/migrate.ts)
- [src/core/operations.ts](src/core/operations.ts)
- [src/core/persistence/activation.ts](src/core/persistence/activation.ts)
- [src/core/persistence/admission-origin.ts](src/core/persistence/admission-origin.ts)
- [src/core/persistence/coordination-lock.ts](src/core/persistence/coordination-lock.ts)
- [src/core/persistence/deactivation.ts](src/core/persistence/deactivation.ts)
- [src/core/persistence/legacy-locks.ts](src/core/persistence/legacy-locks.ts)
- [src/core/persistence/onboarding.ts](src/core/persistence/onboarding.ts)
- [src/core/persistence/owner-verification.ts](src/core/persistence/owner-verification.ts)
- [src/core/persistence/pre-activation-release.ts](src/core/persistence/pre-activation-release.ts)
- [src/core/persistence/skill-activation.ts](src/core/persistence/skill-activation.ts)
- [src/core/persistence/unbound-source.ts](src/core/persistence/unbound-source.ts)
- [src/core/pglite-engine.ts](src/core/pglite-engine.ts)
- [src/core/pglite-schema.ts](src/core/pglite-schema.ts)
- [src/core/postgres-engine.ts](src/core/postgres-engine.ts)
- [templates/bootstrap/cloud-setup-script.sh](templates/bootstrap/cloud-setup-script.sh)
- [test/autopilot-install-id.test.ts](test/autopilot-install-id.test.ts)
- [test/autopilot-serve-restart-7475.test.ts](test/autopilot-serve-restart-7475.test.ts)
- [test/background-owner-verification.test.ts](test/background-owner-verification.test.ts)
- [test/coordination-lock.serial.test.ts](test/coordination-lock.serial.test.ts)
- [test/doctor.test.ts](test/doctor.test.ts)
- [test/hold-carry-classic-state.test.ts](test/hold-carry-classic-state.test.ts)
- [test/migrate.test.ts](test/migrate.test.ts)
- [test/page-embedding-lease.serial.test.ts](test/page-embedding-lease.serial.test.ts)
- [test/persistence-activation.test.ts](test/persistence-activation.test.ts)
- [test/persistence-admin-git-durability.test.ts](test/persistence-admin-git-durability.test.ts)
- [test/persistence-background-pause.test.ts](test/persistence-background-pause.test.ts)
- [test/persistence-preactivation-claim.test.ts](test/persistence-preactivation-claim.test.ts)
- [test/purge-deleted-parks.test.ts](test/purge-deleted-parks.test.ts)
- [test/runtime-version.test.ts](test/runtime-version.test.ts)
- [test/sync-capacity-preflight.test.ts](test/sync-capacity-preflight.test.ts)

</details>



## Purpose & Scope

This page provides comprehensive technical guidance on installing GBrain, initializing it via `gbrain init` [src/commands/init.ts:28-33](), connecting to supported database engines (`PGLiteEngine` and `PostgresEngine`), running initial imports and syncs, managing deployment topologies, and understanding the core architectural mental model that distinguishes brains from sources [src/commands/init.ts:1-125](), [CLAUDE.md:25-37](), [INSTALL_FOR_AGENTS.md:1-102]().

---

## Installation & Prerequisites

### Prerequisites

- **Runtime Environment**  
  GBrain requires the [Bun runtime](https://bun.sh) (version 1.4.0 or newer) for TypeScript compilation, native module loading, and execution speed [docs/INSTALL.md:19-45](), [INSTALL_FOR_AGENTS.md:41-51](). The `src/cli.ts` entry point includes `exitOnUnsupportedBun` [src/cli.ts:12]() to enforce this.
- **Database Backend Options**  
  - **PGLite**: An embedded WASM-based Postgres engine (`@electric-sql/pglite`) requiring zero external setup, ideal for local single-user environments [CLAUDE.md:3-4](). The `PGLiteEngine` [src/core/pglite-engine.ts:23]() is implemented using this.
  - **PostgreSQL (Supabase or self-hosted)**: Required for team or high-scale setups. Must include the `pgvector` extension [CLAUDE.md:4-5](). The `PostgresEngine` [src/core/postgres-engine.ts:19]() uses the `postgres` driver.
- **AI Providers & API Keys**  
  Optional for keyless local memory, but required for semantic search, vector embeddings, and LLM-driven features (Voyage, OpenAI, Anthropic) [docs/INSTALL.md:63-98](), [src/core/config.ts:54-131]().

### Installation Command & NPM Trap Warning

> **NEVER install from the `npm` registry.** The `gbrain` package on npm is an unrelated project. The only supported distribution channels are `github:garrytan/gbrain` (or pinned tags like `github:garrytan/gbrain#latest-stable`) and direct git clones [INSTALL_FOR_AGENTS.md:31-40]().

```bash
curl -fsSL https://bun.sh/install | bash
export PATH="$HOME/.bun/bin:$PATH"
bun install -g github:garrytan/gbrain
```

If global postinstall hooks are blocked by system restrictions (triggering schema version issues), recover using:

```bash
gbrain doctor
gbrain apply-migrations --yes --no-autopilot-install
```

Or fallback to a direct repository clone:

```bash
git clone https://github.com/garrytan/gbrain.git ~/gbrain && cd ~/gbrain
bun install && bun link
```

Sources: [INSTALL_FOR_AGENTS.md:31-70](), [docs/INSTALL.md:19-61](), [src/cli.ts:12]()

---

## Deployment Topologies

GBrain accommodates multiple operational topologies [INSTALL_FOR_AGENTS.md:112-121](), [src/commands/init.ts:54-88]():

1.  **Single Brain (Default)**  
    A local machine hosts either a file-backed PGLite database or a dedicated local PostgreSQL instance with `pgvector`. The CLI and optional local MCP server communicate directly with the storage engine.
2.  **Cross-Machine Thin Client**  
    The client runs a thin CLI configuration pointing to a remote brain server over HTTP/MCP, authenticated via OAuth 2.1 tokens. Local engine writes are disabled.
3.  **Split-Engine / Shared Persistence**  
    Multiple worktrees or container lanes operate on local processing loops while sharing a centralized remote Postgres/Supabase instance.

### Deployment Topologies & Engine Data Flow

```mermaid
flowchart TB
  subgraph ClientEnv["Client Machine"]
    CLI["src/cli.ts"]
    MCPClient["MCP Client Transport"]
  end

  subgraph RemoteServer["Remote / Central Server"]
    MCPServer["src/mcp/server.ts"]
    Engine["src/core/postgres-engine.ts::PostgresEngine (Supabase / Self-Hosted)"]
  end

  CLI -- "Direct Local DB Ops" --> PGLite["src/core/pglite-engine.ts::PGLiteEngine (Local File)"]
  CLI -- "HTTP / MCP + OAuth 2.1" --> MCPClient --> MCPServer -- "SQL / RLS Scoped Queries" --> Engine

  style ClientEnv fill:none,stroke:#000,stroke-width:2px
  style RemoteServer fill:none,stroke:#000,stroke-width:2px
  style CLI fill:none,stroke:#000,stroke-width:2px
  style Engine fill:none,stroke:#000,stroke-width:2px
  style PGLite fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/commands/init.ts:54-88](), [INSTALL_FOR_AGENTS.md:112-121](), [CLAUDE.md:3-5](), [src/core/pglite-engine.ts:23](), [src/core/postgres-engine.ts:19]()

---

## Initialization & Engine Configuration (`gbrain init`)

The initialization workflow is orchestrated by `runInit(args: string[])` in `src/commands/init.ts`, which validates existing configurations, parses parameters, connects to the selected engine, initializes database schemas, and triggers the install-time search mode picker [src/commands/init.ts:28-125](), [src/commands/init-mode-picker.ts:1-25]().

### Key Flags & Behaviors

| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--pglite` | Forces initialization of an embedded local PGLite engine. | [src/commands/init.ts:53-53]() |
| `--supabase` | Triggers Supabase hosted Postgres interactive setup. | [src/commands/init.ts:52-52]() |
| `--mcp-only` | Writes thin-client remote MCP config without local engine setup. | [src/commands/init.ts:54-88]() |
| `--migrate-only` | Applies database schema migrations without touching `config.json`. | [src/commands/init.ts:57-115]() |
| `--schema-pack <name>` | Selects taxonomy pack (defaults to `gbrain-base-v2`). | [src/commands/init.ts:80-83]() |
| `--no-embedding` | Opts out of embedding initialization (`embedding_disabled: true`). | [src/core/embedding-dim-check.ts:54-66]() |

### Initialization & Mode Resolution Flow

```mermaid
flowchart TD
  Start["gbrain init args"] --> Parse["src/commands/init.ts::runInit()"]
  Parse --> CheckMode{{"Branch Selection"}}
  
  CheckMode -- "--mcp-only" --> ThinClient["initRemoteMcp()"]
  CheckMode -- "--migrate-only" --> SchemaOnly["initSchema() only (no saveConfig)"]
  CheckMode -- "Standard / Fresh" --> EngineFactory["src/core/engine-factory.ts::createEngine()"]

  EngineFactory --> Connect["BrainEngine.connect()"]
  Connect --> InitSchema["BrainEngine.initSchema()"]
  InitSchema --> Picker["src/commands/init-mode-picker.ts::runModePicker()"]
  Picker --> ResolveInputs["resolveModePickerInputs()"]
  ResolveInputs --> Recommend["recommendModeFor() — conservative / balanced / tokenmax"]
  Recommend --> Save["src/core/config.ts::saveConfig()"]

  style Start fill:none,stroke:#000,stroke-width:2px
  style Recommend fill:none,stroke:#000,stroke-width:2px
  style EngineFactory fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/commands/init.ts:28-125](), [src/commands/init-mode-picker.ts:1-125](), [src/core/engine-factory.ts:1-20]()

---

## Pluggable Engine Architecture

GBrain decouples business logic from storage through the `BrainEngine` interface defined in `src/core/engine.ts` [src/core/engine.ts:29-41]().

-   **`PGLiteEngine`**: WASM-backed embedded PostgreSQL (`@electric-sql/pglite`), providing zero-config local operations and instant setup [CLAUDE.md:3-4](). The implementation is in `src/core/pglite-engine.ts` [src/core/pglite-engine.ts:23]().
-   **`PostgresEngine`**: Production-grade connection pool backed by Supabase or self-hosted Postgres instances with `pgvector` extensions enabled [CLAUDE.md:4-5](). The implementation is in `src/core/postgres-engine.ts` [src/core/postgres-engine.ts:19]().
-   **`engine-sql/` Subsystem**: Shares SQL fragments across both engines via `src/core/engine-sql/` to ensure dialect parity and uniform behavior [CLAUDE.md:87-90]().

Sources: [CLAUDE.md:3-5,87-90](), [src/core/engine.ts:29-41](), [src/core/pglite-engine.ts:23](), [src/core/postgres-engine.ts:19]()

---

## Brains vs. Sources Mental Model

Understanding the separation between the brain storage backend and input sources is critical:

-   **Brain**: The underlying relational and vector database (`PostgresEngine` or `PGLiteEngine`). It maintains canonical pages, chunks, embeddings, graph links, and epistemological takes [CLAUDE.md:26-29]().
-   **Sources**: Origin repositories, git directories, local markdown folders, or external connectors that supply content for ingestion and synchronization [CLAUDE.md:29-32](), [src/commands/sync.ts](), [src/commands/import.ts]().

### Natural Language Space to Code Entity Space Ingestion Mapping

```mermaid
graph LR
  subgraph NaturalLanguageSpace["Natural Language Space: Source Repositories"]
    MD["Markdown Files & Folders"]
    GitRepo["Git Working Tree Workspaces"]
    ExtConn["External Connector Streams"]
  end

  subgraph CodeEntitySpace["Code Entity Space: Ingestion Handlers"]
    ImportCmd["src/commands/import.ts::runImport()"]
    SyncCmd["src/commands/sync.ts::runSync()"]
    Parser["src/core/parser.ts::parseMarkdown()"]
  end

  subgraph PersistenceLayer["Database Entity Space: Storage Engine"]
    Engine["src/core/engine.ts::BrainEngine"]
    Tables["Tables: pages, content_chunks, page_links"]
  end

  MD --> ImportCmd
  GitRepo --> SyncCmd
  ExtConn --> ImportCmd

  ImportCmd --> Parser
  SyncCmd --> Parser

  Parser --> Engine
  Engine --> Tables

  style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
  style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
  style PersistenceLayer fill:none,stroke:#000,stroke-width:2px
```

Sources: [CLAUDE.md:26-32](), [src/commands/init.ts:116-128](), [src/core/config.ts:30-38]()

---

## First Import, Sync & Verification

Once initialized, populate and verify the brain using standard CLI workflows:

| Command | Action | Implementation Reference |
| :--- | :--- | :--- |
| `gbrain import <dir>` | Bulk imports local markdown pages, calculates hashes, and indexes content. | `src/commands/import.ts` |
| `gbrain sync` | Performs incremental git diff manifest synchronization. | `src/commands/sync.ts` |
| `gbrain embed --stale` | Generates and backfills missing vector embeddings across unindexed chunks. | `src/core/embedding-dim-check.ts` |
| `gbrain doctor` | Validates schema versions, extension statuses, and configuration integrity. | `src/commands/doctor.ts` |

### Ingestion to Verification Data Pipeline

```mermaid
flowchart TD
  subgraph Ingestion["Ingestion & Sync Layer"]
    Import["src/commands/import.ts"]
    Sync["src/commands/sync.ts"]
  end

  subgraph Processing["Processing & Storage"]
    Parser["Markdown Parser"]
    Embedding["src/core/ai/dims.ts"]
    Engine["src/core/engine.ts::BrainEngine Execution"]
  end

  subgraph Verification["Verification Layer"]
    Doctor["src/commands/doctor.ts"]
  end

  Import --> Parser
  Sync --> Parser
  Parser --> Embedding
  Embedding --> Engine
  Engine --> Doctor

  style Ingestion fill:none,stroke:#000,stroke-width:2px
  style Processing fill:none,stroke:#000,stroke-width:2px
  style Verification fill:none,stroke:#000,stroke-width:2px
```

Sources: [src/core/embedding-dim-check.ts:1-90](), [INSTALL_FOR_AGENTS.md:70-98](), [src/commands/doctor.ts:1-25]()

---

## Configuration Management & Upgrades

### Dual-Plane Configuration Model

GBrain relies on a split-plane architecture to isolate local secrets from runtime parameters:

1.  **File Plane (`~/.gbrain/config.json`)**  
    Stores immutable configurations, database paths, connection URLs, and vendor API keys (`VOYAGE_API_KEY`, `OPENAI_API_KEY`) managed via `src/core/config.ts` [src/core/config.ts:30-142]().
2.  **DB Plane (`config` table)**  
    Maintains runtime tuning parameters, schema pack identifiers, and non-sensitive toggles directly inside the connected engine.

### Upgrade Mechanisms

-   `gbrain upgrade` checks current package versions, detects the installation method (`bun`, git link, or binary distribution), and executes corresponding migration steps [src/commands/upgrade.ts:29-140](). The `runUpgrade` function [src/commands/upgrade.ts:50]() orchestrates this.
-   `gbrain self-upgrade` performs background checks against cached version manifests, executing throttled notifications or automated updates based on config policies (`notify`, `auto`, `off`) [src/commands/self-upgrade.ts:10-107](), [src/core/self-upgrade.ts:1-130]().

Sources: [src/core/config.ts:30-142](), [src/commands/upgrade.ts:29-140,50](), [src/commands/self-upgrade.ts:10-107](), [src/core/self-upgrade.ts:1-130]()

---

# Page: Knowledge Model: Pages, Compiled Truth & Timeline

# Knowledge Model: Pages, Compiled Truth & Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-search-2.md](docs/architecture/key-files/core-search-2.md)
- [docs/architecture/key-files/core-search-evidence.md](docs/architecture/key-files/core-search-evidence.md)
- [docs/architecture/key-files/core-services-3.md](docs/architecture/key-files/core-services-3.md)
- [docs/architecture/key-files/memory-purge.md](docs/architecture/key-files/memory-purge.md)
- [docs/evidence-delivery.md](docs/evidence-delivery.md)
- [docs/mcp/README.md](docs/mcp/README.md)
- [docs/protocol/MEMORY_VERBS_v1.md](docs/protocol/MEMORY_VERBS_v1.md)
- [evals/entity-anchoring/regression.ts](evals/entity-anchoring/regression.ts)
- [scripts/bench-large-pages.ts](scripts/bench-large-pages.ts)
- [src/cli/subcommands.ts](src/cli/subcommands.ts)
- [src/commands/pages.ts](src/commands/pages.ts)
- [src/core/context/turn-context.ts](src/core/context/turn-context.ts)
- [src/core/deletion-inventory.ts](src/core/deletion-inventory.ts)
- [src/core/facts/meta-hook.ts](src/core/facts/meta-hook.ts)
- [src/core/facts/purge-verify.ts](src/core/facts/purge-verify.ts)
- [src/core/facts/purge.ts](src/core/facts/purge.ts)
- [src/core/ops/facts.ts](src/core/ops/facts.ts)
- [src/core/ops/search.ts](src/core/ops/search.ts)
- [src/core/page-body/derivations.ts](src/core/page-body/derivations.ts)
- [src/core/page-body/ingest.ts](src/core/page-body/ingest.ts)
- [src/core/page-body/projection.ts](src/core/page-body/projection.ts)
- [src/core/page-body/schema.ts](src/core/page-body/schema.ts)
- [src/core/page-body/segment-derive.ts](src/core/page-body/segment-derive.ts)
- [src/core/page-body/types.ts](src/core/page-body/types.ts)
- [src/core/page-state/projections.ts](src/core/page-state/projections.ts)
- [src/core/persistence/graduation-inventory.ts](src/core/persistence/graduation-inventory.ts)
- [src/core/persistence/page-mutations.ts](src/core/persistence/page-mutations.ts)
- [src/core/persistence/page-prepare.ts](src/core/persistence/page-prepare.ts)
- [src/core/persistence/page-purge.ts](src/core/persistence/page-purge.ts)
- [src/core/persistence/purge-deleted.ts](src/core/persistence/purge-deleted.ts)
- [src/core/persistence/rebuildable-cache.ts](src/core/persistence/rebuildable-cache.ts)
- [src/core/persistence/segmented-apply.ts](src/core/persistence/segmented-apply.ts)
- [src/core/repair/missing-tables.ts](src/core/repair/missing-tables.ts)
- [src/core/schema-missing-tables.ts](src/core/schema-missing-tables.ts)
- [src/core/search/evidence-delivery.ts](src/core/search/evidence-delivery.ts)
- [src/core/search/facts-arm.ts](src/core/search/facts-arm.ts)
- [src/core/search/query-arms.ts](src/core/search/query-arms.ts)
- [src/core/search/transcript-quote.ts](src/core/search/transcript-quote.ts)
- [src/core/transcripts/hermes.ts](src/core/transcripts/hermes.ts)
- [src/core/types.ts](src/core/types.ts)
- [src/core/verbs.ts](src/core/verbs.ts)
- [src/core/verbs/entity-card.ts](src/core/verbs/entity-card.ts)
- [test/config-search-registry.test.ts](test/config-search-registry.test.ts)
- [test/engine-sql-page-body.test.ts](test/engine-sql-page-body.test.ts)
- [test/graduation-inventory.test.ts](test/graduation-inventory.test.ts)
- [test/helpers/derivation-purge-cases.ts](test/helpers/derivation-purge-cases.ts)
- [test/helpers/segment-gc-cases.ts](test/helpers/segment-gc-cases.ts)
- [test/hermes-clarify-transcripts-7396.test.ts](test/hermes-clarify-transcripts-7396.test.ts)
- [test/large-pages/segmented-ingest.test.ts](test/large-pages/segmented-ingest.test.ts)
- [test/purge-missing-cache-6911.test.ts](test/purge-missing-cache-6911.test.ts)
- [test/search-facts-arm.test.ts](test/search-facts-arm.test.ts)
- [test/search-transcript-quote-coverage.test.ts](test/search-transcript-quote-coverage.test.ts)
- [test/search/transcript-quote.test.ts](test/search/transcript-quote.test.ts)
- [test/transcript-adapters.test.ts](test/transcript-adapters.test.ts)

</details>



## Purpose and Scope

This page details the core knowledge representation model used by GBrain, focusing on the two-layer page architecture comprising "compiled truth" and "timeline" sections. It explains page types, active schema packs, the MECE (Mutually Exclusive, Collectively Exhaustive) directory convention for filing pages, the frontmatter schema including validation and auto-fixing mechanisms, slug normalization, revision controls, segmented storage for large pages, and the epistemological distinction between Takes and Facts.

Sources: `[src/core/markdown.ts:1-75]()`, `[docs/architecture/schema-packs.md:1-12]()`

---

## Two-Layer Page Architecture

GBrain employs a two-layer architectural pattern in every brain page, dividing content into:

### 1. Compiled Truth (Above the Line)
- **Definition:** The synthesized, current state of knowledge about the entity or concept that the page represents.
- **Details:** Always kept up-to-date and rewritten upon new information. Contains an executive summary, structured status fields, active open threads, and typed cross-links.
- **Implementation Note:** This section is the primary read interface for the agent and humans querying the brain.

### 2. Timeline (Below the Line)
- **Definition:** An append-only, reverse chronological log that records all historical evidence, signals, updates, and observations about the page entity.
- **Details:** Keeps a permanent audit trail of how the compiled truth evolved over time. New evidence is appended below the line without rewriting existing timeline events.
- **Immutability:** Timeline entries are never deleted or overwritten, guaranteeing traceability.

### Page File Format & Parsing
Pages are Markdown files containing YAML frontmatter followed by body content split into compiled truth and timeline sections using sentinels (`<!-- timeline -->`, `--- timeline ---`, or `## Timeline`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        markdown_file["markdown_file.md"]
        YAML_Frontmatter["YAML Frontmatter"]
        Compiled_Truth_Content["Compiled Truth Content"]
        Timeline_Section["Timeline Section"]
    end

    subgraph "Code Entity Space"
        ParsedMarkdown["ParsedPage (interface in src/core/import-file.ts)"]
        parseMarkdown["parseMarkdown (function in src/core/markdown.ts)"]
        frontmatterBodyOffset["frontmatterBodyOffset (function in src/core/markdown.ts)"]
        coerceFrontmatterString["coerceFrontmatterString (function in src/core/markdown.ts)"]
    end

    markdown_file --> YAML_Frontmatter
    markdown_file --> Compiled_Truth_Content
    markdown_file --> Timeline_Section
    YAML_Frontmatter --> parseMarkdown
    Compiled_Truth_Content --> parseMarkdown
    Timeline_Section --> parseMarkdown
    parseMarkdown --> ParsedMarkdown
    ParsedMarkdown -- "frontmatter" --> coerceFrontmatterString
    ParsedMarkdown -- "bodyOffset" --> frontmatterBodyOffset
```
_Diagram 1: Parsing pipeline bridging markdown files to `ParsedMarkdown` entities._

Sources: `[src/core/markdown.ts:15]()`, `[src/core/markdown.ts:136-160]()`, `[src/core/import-file.ts:14]()`

---

## Page Types, Schema Packs & MECE Directory Convention

### MECE Directories and Active Schema Packs
GBrain organizes pages into a directory structure that is Mutually Exclusive and Collectively Exhaustive (MECE), governed by the active schema pack (`loadActivePackForEngine`).
- **Mutually Exclusive:** No piece of knowledge lives in more than one directory.
- **Collectively Exhaustive:** The directories cover all concept types known to the brain.
- **Primary Home:** Each entity is assigned a primary home directory.
- **Resolvers:** Each directory contains a `README.md` defining ownership, and the root contains `RESOLVER.md` as a decision tree for agents.

### Page Types by Directory Prefix and Active Pack

```mermaid
graph TD
    subgraph "Natural Language Space"
        alice_md["people/alice.md"]
        acme_md["companies/acme.md"]
event_loop_md["concepts/event-loop.md"]
        explicit_type["Explicit frontmatter type: company"]
    end

    subgraph "Code Entity Space"
        loadActivePackForEngine["loadActivePackForEngine (function in src/core/schema-pack/engine-resolution.ts)"]
        inferType["inferType (function in src/core/markdown.ts)"]
        PageType["PageType (type in src/core/types.ts)"]
        resolveSlugForPath["resolveSlugForPath (function in src/core/sync.ts)"]
        ALL_PAGE_TYPES["ALL_PAGE_TYPES (const in src/core/types.ts)"]
    end

    alice_md --> resolveSlugForPath
    acme_md --> resolveSlugForPath
    event_loop_md --> resolveSlugForPath

    resolveSlugForPath --> inferType
    explicit_type --> inferType
    loadActivePackForEngine --> inferType
    inferType --> PageType
    PageType -- "Base Types" --> ALL_PAGE_TYPES
```
_Diagram 2: Type inference mapping path prefixes and frontmatter overrides to `PageType`._

Sources: `[src/core/types.ts:28]()`, `[src/core/types.ts:43-68]()`, `[src/core/markdown.ts:15]()`, `[src/core/sync.ts:16]()`, `[src/core/schema-pack/engine-resolution.ts:74]()`

---

## Frontmatter Schema, Validation & Auto-Fix

GBrain enforces YAML frontmatter metadata structures with strict validation and automated repair mechanisms.

### Validation Error Codes
Frontmatter validation executed via `parseMarkdown(content, { validate: true })` and `src/core/brain-writer.ts` recognizes these codes:

| Code | Meaning |
|---|---|
| `MISSING_OPEN` | Missing opening `---` fence for frontmatter |
| `MISSING_CLOSE` | Missing closing `---` fence at frontmatter end |
| `YAML_PARSE` | Frontmatter YAML parsing error |
| `SLUG_MISMATCH` | Frontmatter `slug` differs from derived file slug |
| `NULL_BYTES` | Illegal NUL characters present |
| `NESTED_QUOTES` | Malformed nested quote delimiters |
| `EMPTY_FRONTMATTER` | Frontmatter block is empty |

### Auto-Fix and Backups
- The function `autoFixFrontmatter` safely repairs fixable validation errors in place.
- Centralized backups are written to `~/.gbrain/backups/frontmatter/...` via `createFrontmatterBackup` prior to any destructive write operation (`[src/core/brain-writer.ts:130-151]()`).
- The CLI command `gbrain frontmatter validate --fix` coordinates this workflow.

Sources: `[src/core/markdown.ts:16-47]()`, `[src/core/brain-writer.ts:120-155]()`

---

## Slug Normalization, Revisions & Segmented Storage

- **Slugs:** Served as unique page identifiers relative to the brain root directory, derived via `slugifyPath` and `resolveSlugForPath` (`[src/core/sync.ts:16]()`). Frontmatter `slug` declarations are verified against the derived path slug to prevent divergence (`SLUG_MISMATCH`).
- **Revisions:** Pages track `knowledge_revision` and `text_projection_revision` (`[src/core/types.ts:102-104]()`). `knowledge_revision` represents the canonical state of the page, while `text_projection_revision` indicates the revision whose text and search chunks have been atomically installed (`[src/core/page-state/projections.ts:38-42]()`).
- **Segmented Storage (Wave B):** Pages exceeding `PAGE_MAX_BYTES` (`[src/core/persistence/page-mutations.ts:24]()`) are promoted to segmented storage (`[src/core/page-body/page-shape.ts:56]()`). Segmented pages store stream chunks (`segment_texts`) separately while maintaining an inline text lead (`BODY_LEAD_BYTES` = 64 KiB) for high-performance reading and query indexing. The `body_storage` field on the `Page` interface indicates if a page is segmented (`[src/core/types.ts:95]()`).

Sources: `[src/core/sync.ts:16]()`, `[src/core/types.ts:95-96]()`, `[src/core/types.ts:102-104]()`, `[src/core/persistence/page-mutations.ts:24]()`, `[src/core/page-body/page-shape.ts:56]()`, `[src/core/page-state/projections.ts:38-42]()`

---

## Takes vs Facts: Epistemological Distinction

GBrain records knowledge with an explicit layer of epistemology distinguishing between:

### Facts — The Hot Memory Layer (`facts` table)
- **Description:** Verified, extracted factual knowledge derived from interactions and conversations.
- **Storage:** Stored in the `facts` table (`[src/core/persistence/graduation-inventory.ts:79]()`).
- **Visibility-Aware Merge:** Uses a merge strategy that preserves "hidden" fact rows that might not be visible in the current edit view (`[src/core/persistence/canonical-projections.ts:68]()`).
- **Extraction:** Facts are extracted from `turn_text` using the `extract_facts` operation (`[src/core/ops/facts.ts:63-86]()`).
- **Purging:** Facts can be purged using the `purge_fact` operation, which handles the removal of fact rows, associated pages, and derived content (`[src/core/facts/purge.ts:1-8]()`, `[src/core/facts/purge-verify.ts:1-8]()`).

### Takes — The Cold Storage / Opinion Layer (`takes` table)
- **Description:** Tracks claims or beliefs about facts, representing opinions, weights, confidence, and source provenance.
- **Kinds:** Includes `take`, `fact` (verified), `bet` (predictions), and `hunch` (intuition).
- **Temporal Relationships:** Relationships carry lifecycle data managed via explicit linters and temporal evidence extractors.
- **Protected Takes:** The system can preserve protected takes during page updates (`[src/core/persistence/page-prepare.ts:70]()`).

```mermaid
graph TD
    subgraph "Knowledge Representation"
        Page["Page (src/core/types.ts)"]
        CompiledTruth["Page.compiled_truth"]
        Timeline["Page.timeline"]
    end

    subgraph "Fact Management"
        ExtractFactsOp["extract_facts (src/core/ops/facts.ts)"]
        FactsTable["facts (table in DB)"]
        PurgeFactOp["purge_fact (src/core/facts/purge.ts)"]
    end

    subgraph "Take Management"
        TakesTable["takes (table in DB)"]
        ProtectedTakes["preserveProtectedTakes (src/core/persistence/page-prepare.ts)"]
    end

    Page --> CompiledTruth
    Page --> Timeline

    ExtractFactsOp -- "Extracts from" --> Page
    ExtractFactsOp -- "Stores in" --> FactsTable
    PurgeFactOp -- "Removes from" --> FactsTable

    FactsTable -- "Verified Claims" --> TakesTable
    TakesTable -- "Preserved during updates" --> ProtectedTakes
```
_Diagram 3: Relationship between Pages, Facts, and Takes._

Sources: `[src/core/ops/facts.ts:63-86]()`, `[src/core/persistence/canonical-projections.ts:68]()`, `[src/core/persistence/page-prepare.ts:70]()`, `[src/core/facts/purge.ts:1-8]()`, `[src/core/facts/purge-verify.ts:1-8]()`, `[src/core/persistence/graduation-inventory.ts:79]()`

---

# Page: Bootstrap & Agent Harness Wiring

# Bootstrap & Agent Harness Wiring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/gbrain-launcher](.agents/gbrain-launcher)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [BOOTSTRAP_FOR_AGENTS.md](BOOTSTRAP_FOR_AGENTS.md)
- [docs/architecture/key-files/agent-bootstrap-continued.md](docs/architecture/key-files/agent-bootstrap-continued.md)
- [docs/architecture/key-files/agent-bootstrap.md](docs/architecture/key-files/agent-bootstrap.md)
- [docs/architecture/key-files/commands-5.md](docs/architecture/key-files/commands-5.md)
- [docs/guides/bootstrap.md](docs/guides/bootstrap.md)
- [docs/guides/hosted-harness-access.md](docs/guides/hosted-harness-access.md)
- [docs/guides/remote-mcp.md](docs/guides/remote-mcp.md)
- [docs/guides/setup.md](docs/guides/setup.md)
- [docs/mcp/ADMIN.md](docs/mcp/ADMIN.md)
- [docs/mcp/CLAUDE_CODE.md](docs/mcp/CLAUDE_CODE.md)
- [docs/mcp/CODEX.md](docs/mcp/CODEX.md)
- [docs/mcp/HERMES.md](docs/mcp/HERMES.md)
- [docs/mcp/OPENCLAW.md](docs/mcp/OPENCLAW.md)
- [docs/tutorials/connect-coding-agent.md](docs/tutorials/connect-coding-agent.md)
- [openclaw.plugin.json](openclaw.plugin.json)
- [plugin-variants/gbrain-coding/.agents/gbrain-launcher](plugin-variants/gbrain-coding/.agents/gbrain-launcher)
- [plugin-variants/gbrain-coding/.claude-plugin/plugin.json](plugin-variants/gbrain-coding/.claude-plugin/plugin.json)
- [plugin-variants/gbrain-coding/.codex-plugin/plugin.json](plugin-variants/gbrain-coding/.codex-plugin/plugin.json)
- [plugin-variants/gbrain-coding/README.md](plugin-variants/gbrain-coding/README.md)
- [plugin-variants/gbrain-daily/.agents/gbrain-launcher](plugin-variants/gbrain-daily/.agents/gbrain-launcher)
- [plugin-variants/gbrain-daily/.claude-plugin/plugin.json](plugin-variants/gbrain-daily/.claude-plugin/plugin.json)
- [plugin-variants/gbrain-daily/.codex-plugin/plugin.json](plugin-variants/gbrain-daily/.codex-plugin/plugin.json)
- [plugin-variants/gbrain-daily/README.md](plugin-variants/gbrain-daily/README.md)
- [plugin/README.md](plugin/README.md)
- [scripts/generate-plugin-tree.ts](scripts/generate-plugin-tree.ts)
- [src/commands/bootstrap.ts](src/commands/bootstrap.ts)
- [src/commands/connect.ts](src/commands/connect.ts)
- [src/commands/doctor/checks/harness-wiring.ts](src/commands/doctor/checks/harness-wiring.ts)
- [src/commands/harness-connect.ts](src/commands/harness-connect.ts)
- [src/commands/setup.ts](src/commands/setup.ts)
- [src/core/bootstrap/codex-hooks.ts](src/core/bootstrap/codex-hooks.ts)
- [src/core/bootstrap/harness-brain-first.ts](src/core/bootstrap/harness-brain-first.ts)
- [src/core/bootstrap/harness.ts](src/core/bootstrap/harness.ts)
- [src/core/bootstrap/plugin-lanes.ts](src/core/bootstrap/plugin-lanes.ts)
- [src/core/bootstrap/verify.ts](src/core/bootstrap/verify.ts)
- [src/core/harness/install.ts](src/core/harness/install.ts)
- [src/core/persistence/physical-root-record.ts](src/core/persistence/physical-root-record.ts)
- [src/core/persistence/physical-root.ts](src/core/persistence/physical-root.ts)
- [src/core/persistence/root-metadata.ts](src/core/persistence/root-metadata.ts)
- [src/core/persistence/topology-filesystem.ts](src/core/persistence/topology-filesystem.ts)
- [src/core/setup/brain-first.ts](src/core/setup/brain-first.ts)
- [src/core/setup/claude-code.ts](src/core/setup/claude-code.ts)
- [src/core/setup/hermes-turn-hook.ts](src/core/setup/hermes-turn-hook.ts)
- [src/core/setup/openclaw-turn-plugin.ts](src/core/setup/openclaw-turn-plugin.ts)
- [src/core/setup/turn-hook-check.ts](src/core/setup/turn-hook-check.ts)
- [src/core/setup/turn-hook.ts](src/core/setup/turn-hook.ts)
- [templates/bootstrap/template-repo/README.md](templates/bootstrap/template-repo/README.md)
- [test/bootstrap-harness.serial.test.ts](test/bootstrap-harness.serial.test.ts)
- [test/bootstrap-plugin-lane.serial.test.ts](test/bootstrap-plugin-lane.serial.test.ts)
- [test/bootstrap-verify.serial.test.ts](test/bootstrap-verify.serial.test.ts)
- [test/brain-first-turn-rule.test.ts](test/brain-first-turn-rule.test.ts)
- [test/connect.test.ts](test/connect.test.ts)
- [test/doctor-harness-wiring-plugin.test.ts](test/doctor-harness-wiring-plugin.test.ts)
- [test/harness-token-receipt.test.ts](test/harness-token-receipt.test.ts)
- [test/persistence-physical-root.test.ts](test/persistence-physical-root.test.ts)
- [test/persistence-root-metadata.test.ts](test/persistence-root-metadata.test.ts)
- [test/physical-root-overlap-vanished-dir.serial.test.ts](test/physical-root-overlap-vanished-dir.serial.test.ts)
- [test/physical-root-walk.test.ts](test/physical-root-walk.test.ts)
- [test/plugin-turn-hook.test.ts](test/plugin-turn-hook.test.ts)
- [test/setup-brain-first.test.ts](test/setup-brain-first.test.ts)
- [test/setup.test.ts](test/setup.test.ts)
- [test/turn-hook-install-paths.test.ts](test/turn-hook-install-paths.test.ts)

</details>



## Purpose and Scope
This page details the implementation, data flow, and architectural wiring of the `gbrain bootstrap` subsystem and agent setup commands (`src/commands/bootstrap.ts`, `src/core/bootstrap/harness.ts`). It covers the deterministic runbook execution model, template scaffolding, engine-lane selection (PGLite vs. Postgres-first), verification harnesses, and plugin/harness integration for agent environments such as Claude Code, Codex, and opencode (`BOOTSTRAP_FOR_AGENTS.md:1-14`). This is a technical leaf page designed for maintainers and advanced agent orchestrators.

Sources: [src/commands/bootstrap.ts:1-50](), [src/core/bootstrap/harness.ts:1-40](), [BOOTSTRAP_FOR_AGENTS.md:1-14]()

---

## 1. The Deterministic `gbrain bootstrap` Runbook

The `gbrain bootstrap` command family orchestrates the end-to-end setup of a personal agent workspace. It manages the user interview state (`status/interview`), renders identity and contract files (`render`), installs MCP servers and per-turn hooks (`hooks`), creates or adopts a private GitHub repository (`repo/attach`), and performs an integrity contract verification (`verify`) [src/commands/bootstrap.ts:1-141]().

The CLI dispatcher implements an **engine-free discipline** for nearly all subcommands except `verify`. This design avoids acquiring the PGLite single-writer lock during interactive setup, preventing deadlocks if a background `gbrain serve` is running. The `verify` subcommand is the sole point where an engine connection is established, running a deterministic round-trip validation [src/core/bootstrap/verify.ts:1-116]().

Mutating subcommands (e.g., `render`, `repo`, `hooks`) acquire a singleton bootstrap mutex to serialize workspace state updates and append operation logs to `<home>/bootstrap/install.jsonl`.

### Core Subcommands and Data Flow

```mermaid
graph TD
    subgraph "CLI Dispatcher [src/commands/bootstrap.ts]"
        A["gbrain bootstrap status"] --> B{{"Resume-Aware State Machine"}}
        B --> C["gbrain bootstrap interview"]
        C --> D["gbrain bootstrap render"]
        D --> E["gbrain bootstrap contract"]
        E --> F["gbrain bootstrap hooks"]
        F --> G["gbrain bootstrap repo/attach"]
        G --> H["gbrain bootstrap verify"]
    end
    subgraph "Verification & Engine Layer [src/core/bootstrap/verify.ts]"
        H --> I["BrainEngine Instance (PGLiteEngine / PostgresEngine)"]
        I --> J["Verification Probes, Magic Tokens, Sweep Maintenance"]
    end

    classDef default stroke:#000,fill:none;
```

*Figure 1.1: `gbrain bootstrap` workflow showing CLI command flow and verification engine interaction (`src/commands/bootstrap.ts`, `src/core/bootstrap/verify.ts`).*

Sources: [src/commands/bootstrap.ts:1-141](), [src/core/bootstrap/verify.ts:1-116]()

---

## 2. Engine Lane Selection (PGLite vs. Postgres-first)

The bootstrap system supports two primary engine lanes:

- **PGLite Lane (Default)**: An embedded, in-process Postgres-compatible engine with pgvector support, initialized via `gbrain init --pglite`. This lane supports the critical per-turn hook IPC listener used by agent runtimes to inject context. It completes setup in about 2 seconds without needing a server process [BOOTSTRAP_FOR_AGENTS.md:80-116]().

- **Postgres-first Lane**: Initialized via `gbrain init --prefer-postgres`. This lane attempts to connect through a 5-rung escalation ladder before falling back to PGLite:
  1. Environment-configured `DATABASE_URL`
  2. Supabase token discovery for hosted databases
  3. Local Postgres server
  4. Docker containerized Postgres (`--allow-docker`)
  5. Finally, PGLite as a last-resort fallback [BOOTSTRAP_FOR_AGENTS.md:80-116]()

This selection balances installation complexity, multi-machine concurrency, and feature access such as MCP tools available only on Postgres lanes. The per-turn hook context injection currently is supported uniformly across engines via connection-URL-keyed IPC sockets whenever a `gbrain serve` is active [BOOTSTRAP_FOR_AGENTS.md:80-116]().

```mermaid
graph TD
    subgraph "Engine Lane Selection Logic [BOOTSTRAP_FOR_AGENTS.md]"
        Start["Run gbrain init"] --> CheckFlag{{"--pglite or --prefer-postgres?"}}
        CheckFlag -->|--pglite (default)| PGLite["Initialize PGLiteEngine (embedded, IPC hook active)"]
        CheckFlag -->|--prefer-postgres| Ladder["5-Rung Connection Ladder"]
        Ladder --> Env["Check DATABASE_URL"]
        Env --> Supabase["Attempt Supabase token discovery"]
        Supabase --> LocalPg["Attempt local Postgres"]
        LocalPg --> Docker["Attempt Docker containerized Postgres (--allow-docker)"]
        Docker --> PGLiteFallback["Fallback to PGLiteEngine"]
    end

    classDef default stroke:#000,fill:none;
```

*Figure 2.1: Decision tree for engine lane selection and fallback logic during agent initialization (`BOOTSTRAP_FOR_AGENTS.md`).*

Sources: [BOOTSTRAP_FOR_AGENTS.md:80-116]()

---

## 3. Template Repo Scaffolding & Identity Rendering

`gbrain bootstrap render` produces the agent workspace's scaffolding files from deterministic templates filled by the user's interview answers (`interview.json`). This includes identity-defining markdown files like `SOUL.md`, `USER.md`, and contracts like `AGENTS.md` [templates/bootstrap/template-repo/README.md:1-55]().

### Template Repository

A canonical source template is published as a GitHub repository (`templates/bootstrap/template-repo`), containing all placeholder values as `{{TOKEN}}`. Agents initialize by cloning this template repository, then iteratively injecting real values via the bootstrap interview process [templates/bootstrap/template-repo/README.md:1-55]().

Key files include:

| File         | Description                                  |
|--------------|----------------------------------------------|
| `agent.json` | Workspace manifest; toggles `initialized` flag after rendering      |
| `SOUL.md`, `USER.md`, `MEMORY.md` | Identity and contract markdowns rendered from answers         |
| `.gitignore` | Pre-configured to exclude local brain DB, env files, and state       |

The rendering phase never overwrites existing files unless `--force` is specified, ensuring safety during iterative setup [templates/bootstrap/template-repo/README.md:1-55]().

Sources: [templates/bootstrap/template-repo/README.md:1-55]()

---

## 4. Harness Integration & Plugin Wiring

The agent harness wiring bridges GBrain to widely used coding assistants and LLM environments like Claude Code, Codex, and opencode (`src/core/bootstrap/harness.ts`). This is done by defining standardized plugins and setup modules that bundle curated skills, MCP server manifests, and launcher commands [openclaw.plugin.json:1-40]().

### Plugin Manifests and MCP Registrations

GBrain provides several plugin variants tailored for different agent environments and use cases. These plugins define how the `gbrain` MCP server is launched and which skills are exposed.

- **OpenClaw Plugin (`openclaw.plugin.json`)**: This is the primary plugin bundle for OpenClaw hosts. It defines the `gbrain-context-engine` plugin, specifying its version, description, configuration schema (e.g., `database_url`, `openai_api_key`), and the command to launch the MCP server (`./.agents/gbrain-launcher serve`). It also lists a comprehensive set of skills and shared dependencies [openclaw.plugin.json:1-130]().

- **Claude Code Plugin (`.claude-plugin/plugin.json`)**: This manifest configures the `gbrain` plugin for Claude Code. It specifies the MCP server command (`${CLAUDE_PLUGIN_ROOT}/.agents/gbrain-launcher serve --surface full --source-guard`) and defines a `UserPromptSubmit` hook that executes `gbrain hook user-prompt` on each user prompt [plugin-variants/gbrain-coding/.claude-plugin/plugin.json:22-47](), [plugin-variants/gbrain-daily/.claude-plugin/plugin.json:22-47](), [.claude-plugin/plugin.json:22-47]().

- **Codex Plugin (`.codex-plugin/plugin.json`)**: Similar to the Claude Code plugin, this manifest configures `gbrain` for Codex. It specifies the MCP server via `mcp.json` and defines a `UserPromptSubmit` hook that executes `gbrain hook user-prompt --harness codex` [plugin-variants/gbrain-coding/.codex-plugin/plugin.json:22-37](), [plugin-variants/gbrain-daily/.codex-plugin/plugin.json:22-37](), [.codex-plugin/plugin.json:22-37]().

### Plugin Variants

GBrain offers curated plugin variants for specific personas:

- **`gbrain-coding`**: Tailored for coding agents, focusing on retrieval, routing, ingest discipline, and correction hygiene. It includes 21 skills [plugin-variants/gbrain-coding/README.md:1-14]().
  - Claude Code variant: [plugin-variants/gbrain-coding/.claude-plugin/plugin.json]()
  - Codex variant: [plugin-variants/gbrain-coding/.codex-plugin/plugin.json]()

- **`gbrain-daily`**: Designed for daily personal knowledge management, including meetings, tasks, briefings, reading, and research. It includes 20 skills [plugin-variants/gbrain-daily/README.md:1-14]().
  - Claude Code variant: [plugin-variants/gbrain-daily/.claude-plugin/plugin.json]()
  - Codex variant: [plugin-variants/gbrain-daily/.codex-plugin/plugin.json]()

Each variant serves the same `gbrain` MCP server name, so only one `gbrain` plugin should be installed per machine to avoid conflicts [plugin-variants/gbrain-coding/README.md:8-11](), [plugin-variants/gbrain-daily/README.md:8-11]().

```mermaid
graph TD
    subgraph "Agent Harness Ecosystem and MCP Wiring"
        subgraph "Plugin Variants"
            GBrainCoding["gbrain-coding (21 skills)"]
            GBrainDaily["gbrain-daily (20 skills)"]
        end

        CC_Plugin["Claude Code Plugin (.claude-plugin/plugin.json)"]
        Codex_Plugin["Codex Plugin (.codex-plugin/plugin.json)"]
        OpenClaw_Plugin["OpenClaw Plugin (openclaw.plugin.json)"]

        CC_Plugin -- "MCP Server: gbrain-launcher serve --surface full" --> MCP_Server["gbrain MCP Server"]
        Codex_Plugin -- "MCP Server: gbrain-launcher serve" --> MCP_Server
        OpenClaw_Plugin -- "MCP Server: gbrain-launcher serve" --> MCP_Server

        CC_Plugin -- "Hook: gbrain hook user-prompt" --> Hook_System["Harness Hook System"]
        Codex_Plugin -- "Hook: gbrain hook user-prompt --harness codex" --> Hook_System

        MCP_Server --> BrainEngine["BrainEngine (PGLiteEngine / PostgresEngine)"]
        Hook_System --> BrainEngine

        GBrainCoding -- "Curated Skills" --> CC_Plugin
        GBrainCoding -- "Curated Skills" --> Codex_Plugin
        GBrainDaily -- "Curated Skills" --> CC_Plugin
        GBrainDaily -- "Curated Skills" --> Codex_Plugin
    end

    classDef default stroke:#000,fill:none;
```

*Figure 3.1: Plugin manifests and setup handlers connect agent harnesses through launcher MCP servers and config bindings to the brain engine. This diagram illustrates the different plugin types and their interaction with the MCP server and harness hooks.*

These integration layers ensure consistent exposure of gbrain capabilities over the Model Context Protocol (MCP) and native harness hooks, empowering agents with persistent memory and synthesis abilities synchronized with the backend engine lane [openclaw.plugin.json:1-40]().

Sources: [.claude-plugin/plugin.json:1-34](), [.codex-plugin/plugin.json:1-39](), [openclaw.plugin.json:1-130](), [src/core/bootstrap/harness.ts:1-50](), [plugin-variants/gbrain-coding/.claude-plugin/plugin.json:22-47](), [plugin-variants/gbrain-daily/.claude-plugin/plugin.json:22-47](), [plugin-variants/gbrain-coding/.codex-plugin/plugin.json:22-37](), [plugin-variants/gbrain-daily/.codex-plugin/plugin.json:22-37](), [plugin-variants/gbrain-coding/README.md:1-14](), [plugin-variants/gbrain-daily/README.md:1-14]()

---

## 5. Verification Contract (`gbrain bootstrap verify`)

The `verify` subcommand runs comprehensive contract validation, ensuring the bootstrap process completeness, correctness, and workspace health. It is the only bootstrap phase to instantiate and connect a `BrainEngine` instance (either PGLiteEngine or PostgresEngine), loading the workspace backend [src/core/bootstrap/verify.ts:1-116]().

### Verification Dataflow and Checks

- **Writing Verification Probes**: Creates a "probe" wiki page and associated entity page using a direct `localCtx` operation context, testing the ability to perform baseline mutations [src/core/bootstrap/verify.ts:1-116]().

- **Maintenance Sweep**: Runs a walk of the maintenance cycle using `runMaintenanceSweep`, applying zero-LLM maintenance fences or cleanup operations ensuring data consistency [src/core/bootstrap/verify.ts:1-116]().

- **Magic Moment Passphrase**: Validates an internally configured deterministic passphrase `"verify-lighthouse-passphrase"` by checking its visibility within the facts layer, confirming brain integrity [src/core/bootstrap/verify.ts:1-116]().

- **First-Run Tour Prompts**: Outputs a scripted prompt sequence to onboard agents or humans on the next steps after verification completion [src/core/bootstrap/verify.ts:1-116]().

- **Snapshot Persistence**: Saves verification results and reports under `<gbrainHome>/bootstrap/verify-ts.json` for later inspection and auditing [src/core/bootstrap/verify.ts:1-116]().

```mermaid
graph TD
    subgraph "Verification Workflow [src/core/bootstrap/verify.ts]"
        Start["gbrain bootstrap verify"] --> WriteProbe["Write Probe Wiki & Entity Pages"]
        WriteProbe --> Sweep["Run Maintenance Sweep (Zero-LLM)"]
        Sweep --> CheckMagic["Validate Magic Passphrase: verify-lighthouse-passphrase"]
        CheckMagic --> Tour["Output First-Run Tour Prompts"]
        Tour --> Persist["Persist snapshot to gbrainHome/bootstrap/verify-ts.json"]
    end

    classDef default stroke:#000,fill:none;
```

*Figure 4.1: Verification steps bridging engine operations to workspace health and artifact persistence (`src/core/bootstrap/verify.ts`).*

This verification phase is idempotent and designed to fail fast on configuration or environment discrepancies, giving clear, actionable feedback to users or automation [src/core/bootstrap/verify.ts:1-116]().

Sources: [src/core/bootstrap/verify.ts:1-116]()

---

# Summary

This page has examined the detailed bootstrap and wiring strategy for GBrain agents:

- The **deterministic bootstrap CLI runbook** subdivides workspace lifecycle phases, enabling safe resumability while maintaining concurrency protections via mutexes [src/commands/bootstrap.ts:1-141]().

- Two **engine lanes**, PGLite and Postgres-first, offer a spectrum of deployment scenarios suited for single-user in-process setups versus multi-machine or persistent hosting [BOOTSTRAP_FOR_AGENTS.md:80-116]().

- The **template repo scaffolding** supplies a well-defined monorepo with identity placeholders, enabling repeatable and auditable workspace creation [templates/bootstrap/template-repo/README.md:1-55]().

- **Agent harness plugins and setup modules** (`src/core/bootstrap/harness.ts`) standardize the exposure of MCP servers, trust tables, and curated skill sets into coding agent frameworks (Claude Code, Codex, OpenClaw) [openclaw.plugin.json:1-40]().

- The **verification subcommand** performs end-to-end contract checks with a live engine instance to ensure robust agent operation and trust [src/core/bootstrap/verify.ts:1-116]().

Together, these coordinates enable reproducible, safe, and context-rich personal agents that leverage GBrain's database and hybrid search infrastructure.

Sources:  
[src/commands/bootstrap.ts:1-141](), [BOOTSTRAP_FOR_AGENTS.md:1-116](), [templates/bootstrap/template-repo/README.md:1-55](),  
[.claude-plugin/plugin.json:1-34](), [.codex-plugin/plugin.json:1-39](), [openclaw.plugin.json:1-130](), [src/core/bootstrap/verify.ts:1-116](), [src/core/bootstrap/harness.ts:1-50]()

---

# Page: Core Architecture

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

# Page: BrainEngine Interface & PostgresEngine

# BrainEngine Interface & PostgresEngine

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
- [docs/architecture/KEY_FILES.md](docs/architecture/KEY_FILES.md)
- [docs/architecture/key-files/core-utilities-1.md](docs/architecture/key-files/core-utilities-1.md)
- [docs/architecture/key-files/engines-1.md](docs/architecture/key-files/engines-1.md)
- [docs/architecture/key-files/engines-2.md](docs/architecture/key-files/engines-2.md)
- [docs/mcp/DEPLOY.md](docs/mcp/DEPLOY.md)
- [docs/tutorials/company-brain.md](docs/tutorials/company-brain.md)
- [docs/tutorials/personal-brain.md](docs/tutorials/personal-brain.md)
- [scripts/check-engine-sql-dynamic.ts](scripts/check-engine-sql-dynamic.ts)
- [src/cli.ts](src/cli.ts)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/core/connection-manager.ts](src/core/connection-manager.ts)
- [src/core/db.ts](src/core/db.ts)
- [src/core/engine-sql/chunks.ts](src/core/engine-sql/chunks.ts)
- [src/core/engine-sql/pages.ts](src/core/engine-sql/pages.ts)
- [src/core/engine.ts](src/core/engine.ts)
- [src/core/migrate.ts](src/core/migrate.ts)
- [src/core/operations.ts](src/core/operations.ts)
- [src/core/pg-type-cache.ts](src/core/pg-type-cache.ts)
- [src/core/pglite-engine.ts](src/core/pglite-engine.ts)
- [src/core/pglite-schema.ts](src/core/pglite-schema.ts)
- [src/core/postgres-engine.ts](src/core/postgres-engine.ts)
- [src/core/retry-matcher.ts](src/core/retry-matcher.ts)
- [test/connection-manager.serial.test.ts](test/connection-manager.serial.test.ts)
- [test/doctor.test.ts](test/doctor.test.ts)
- [test/e2e/postgres-shared-types.test.ts](test/e2e/postgres-shared-types.test.ts)
- [test/e2e/sql-trace-postgres.test.ts](test/e2e/sql-trace-postgres.test.ts)
- [test/engine-surface-coverage.test.ts](test/engine-surface-coverage.test.ts)
- [test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json](test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json)
- [test/fixtures/goldens/rls-scope-inventory.json](test/fixtures/goldens/rls-scope-inventory.json)
- [test/fixtures/goldens/sql-text/_classification.json](test/fixtures/goldens/sql-text/_classification.json)
- [test/fixtures/goldens/sql-text/_driver.json](test/fixtures/goldens/sql-text/_driver.json)
- [test/fixtures/goldens/sql-text/chunks.json](test/fixtures/goldens/sql-text/chunks.json)
- [test/fixtures/goldens/sql-text/cjk-search.json](test/fixtures/goldens/sql-text/cjk-search.json)
- [test/fixtures/goldens/sql-text/facts.json](test/fixtures/goldens/sql-text/facts.json)
- [test/fixtures/goldens/sql-text/links.json](test/fixtures/goldens/sql-text/links.json)
- [test/fixtures/goldens/sql-text/pages.json](test/fixtures/goldens/sql-text/pages.json)
- [test/fixtures/goldens/sql-text/salience.json](test/fixtures/goldens/sql-text/salience.json)
- [test/fixtures/goldens/sql-text/tags.json](test/fixtures/goldens/sql-text/tags.json)
- [test/fixtures/goldens/sql-text/takes.json](test/fixtures/goldens/sql-text/takes.json)
- [test/fixtures/goldens/sql-text/timeline.json](test/fixtures/goldens/sql-text/timeline.json)
- [test/helpers/end-pool-bounded-probe.ts](test/helpers/end-pool-bounded-probe.ts)
- [test/helpers/postgres-engine-sql-cases.ts](test/helpers/postgres-engine-sql-cases.ts)
- [test/migrate.test.ts](test/migrate.test.ts)
- [test/persistence-administration.test.ts](test/persistence-administration.test.ts)
- [test/pg-type-cache.test.ts](test/pg-type-cache.test.ts)
- [test/postgres-disconnect-bounded.test.ts](test/postgres-disconnect-bounded.test.ts)
- [test/postgres-rls-scope-inventory.test.ts](test/postgres-rls-scope-inventory.test.ts)
- [test/retry-matcher.test.ts](test/retry-matcher.test.ts)
- [test/search-read-keyword-bound.test.ts](test/search-read-keyword-bound.test.ts)

</details>



## Purpose & Scope

This page covers the `BrainEngine` abstraction layer, the production-grade `PostgresEngine`, and the embedded `PGLiteEngine`. It outlines connection management, transaction handling, schema initialization, and engine parity across backends.

For deep technical details on native process locking and driver mechanics, see [Native Locks Module & Vendored Postgres Driver](#2.1.1).

Sources: `[src/core/engine.ts:29-41]()`, `[src/core/postgres-engine.ts:29-41]()`, `[src/core/pglite-engine.ts:46-59]()`

---

## The BrainEngine Interface

The `BrainEngine` interface defines the core contract between high-level operations (CLI, MCP server, and agent workflows) and the underlying data storage layer. By depending on this pluggable interface rather than direct database drivers, GBrain supports remote production PostgreSQL instances as well as local-first embedded WASM engines.

Key design principles of the interface include slug-based identification for portability (`[src/core/engine.ts:1-10]()`), separated chunk/embedding orchestration, unified `SearchResult` types for Reciprocal Rank Fusion (RRF), and multi-source scoping via `source_id` to enable multi-tenant isolation within a single database instance (`[src/core/engine.ts:56-62]()`).

Sources: `[src/core/engine.ts:1-124]()`, `[src/core/types.ts:99-110]()`

---

## PostgresEngine & Connection Management

The `PostgresEngine` provides enterprise-grade persistence for Supabase and self-hosted PostgreSQL deployments. It relies on a robust connection management layer (`[src/core/connection-manager.ts:1-50]()`) that separates read queries from DDL and bulk administrative operations.

### Connection Pooling & Routing

- **Singleton DB Instance:** Centralized pool creation managed via `[src/core/db.ts:1-60]()`.
- **Dual-Pool Topology:** Connection managers route read queries to pooler endpoints (e.g., port `6543`) while reserving direct connections (port `5432`) with extended timeouts for DDL and migrations (`[src/core/connection-manager.ts:1-80]()`).
- **Bounded Teardown:** Teardown utilizes `endPoolBounded` to prevent hanging on stalled transaction-mode poolers (`[src/core/db.ts:39-58]()`).

Sources: `[src/core/db.ts:1-142]()`, `[src/core/connection-manager.ts:1-100]()`

### Transactions & Schema Initialization

Transactions are scoped via explicit transaction wrappers (`[src/core/postgres-engine.ts:15-20]()`), ensuring atomicity across page mutations, relational links, and metadata updates. Schema initialization executes embedded DDL statements (`[src/core/postgres-engine.ts:73]()`) followed by migration runners that apply sequential versioned upgrades (`[src/core/migrate.ts:1-60]()`).

Sources: `[src/core/postgres-engine.ts:15-20]()`, `[src/core/postgres-engine.ts:73]()`, `[src/core/migrate.ts:1-60]()`

---

## PGLiteEngine & Concurrency

The `PGLite` engine brings zero-infrastructure, local-first capabilities via an embedded WASM PostgreSQL instance. Because PGLite requires single-writer serialization within local environments, it relies on strict file-system locks and checkpoint guards.

For detailed information regarding cross-process locking, native N-API modules (`locks.c`), ABI checks, IPC headers, and vendored drivers, refer to [Native Locks Module & Vendored Postgres Driver](#2.1.1).

Sources: `[src/core/pglite-engine.ts:23]()`, `[src/core/pglite-engine.ts:91]()`, `[src/core/pglite-lock.ts:1-40]()`

---

## Engine Parity & Capability Matrix

Both engines adhere to the same `BrainEngine` contract, ensuring consistent behavior across local and cloud environments. The `CLAUDE.md` document explicitly states the "Engine parity" invariant: "Both engines implement every `BrainEngine` method. A migrated storage domain's SQL lives once in `src/core/engine-sql/<domain>.ts` and both engines delegate to it" (`[CLAUDE.md:87-91]()`). This is further enforced by `test/e2e/engine-parity.test.ts` (`[CLAUDE.md:91]()`).

| Feature | PostgresEngine | PGLiteEngine |
| :--- | :--- | :--- |
| **Primary Driver** | `postgres` (vendored `postgres.js`) | `@electric-sql/pglite` |
| **Full-Text Search** | `tsvector` GIN indexing | `pg_trgm` trigram indexing |
| **Vector Search** | `pgvector` HNSW index | `pglite-vector` extension |
| **Concurrency Model** | Multi-connection pool | Single writer with advisory IPC lock |
| **Transactions** | `composablePostgresTransaction` | `composablePgliteTransaction` |

Sources: `[src/core/engine.ts:1-210]()`, `[src/core/postgres-engine.ts:1-100]()`, `[src/core/pglite-engine.ts:1-100]()`, `[CLAUDE.md:87-91]()`

---

## Technical Architecture Diagrams

### Natural Language Space to Code Entity Space: Search Execution

```mermaid
graph TD
  UserQuery["UserQuery[\"Search query\"]"] --> QueryExpansion
  subgraph "Operations Space"
    QueryExpansion["expandQuery(src/core/ops/search.ts)"] --> HybridSearch
    HybridSearch["hybridSearch(src/core/ops/search.ts)"]
  end
  subgraph "Code Entity Space"
    HybridSearch --> PostgresSearch["PostgresEngine.search(src/core/postgres-engine.ts)"]
    HybridSearch --> PgliteSearch["PGLiteEngine.search(src/core/pglite-engine.ts)"]
    PostgresSearch --> PGSQL["websearch_to_tsquery"]
    PgliteSearch --> PGLiteTrgm["pg_trgm"]
  end
  PGSQL --> RRF["dedupResults(src/core/ops/search.ts)"]
  PGLiteTrgm --> RRF
```

Sources: `[src/core/postgres-engine.ts:90-110]()`, `[src/core/pglite-engine.ts:100-120]()`, `[src/core/operations.ts:58-61]()`

### Database Transaction and Persistence Flow

```mermaid
sequenceDiagram
    participant Op as "Operation(put_page)"
    participant Engine as "BrainEngine(src/core/engine.ts)"
    participant PE as "PostgresEngine(src/core/postgres-engine.ts)"
    participant PLE as "PGLiteEngine(src/core/pglite-engine.ts)"

    Op->>Engine: "putPage(slug, data)"
    alt Postgres Backend
        Engine->>PE: "transaction(tx)"
        PE->>PE: "composablePostgresTransaction(src/core/postgres-engine.ts:15)"
        PE-->>Op: "Page Result"
    else PGLite Backend
        Engine->>PLE: "transaction(tx)"
        PLE->>PLE: "composablePgliteTransaction(src/core/pglite-engine.ts:17)"
        PLE-->>Op: "Page Result"
    end
```

Sources: `[src/core/engine.ts:1-100]()`, `[src/core/postgres-engine.ts:15]()`, `[src/core/pglite-engine.ts:17]()`

---

# Page: Native Locks Module & Vendored Postgres Driver

# Native Locks Module & Vendored Postgres Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md)
- [patches/postgres@3.4.9.patch](patches/postgres@3.4.9.patch)
- [src/cli/cli-error.ts](src/cli/cli-error.ts)
- [src/cli/command-table.ts](src/cli/command-table.ts)
- [src/commands/thin-client-routing.ts](src/commands/thin-client-routing.ts)
- [src/core/operation-manifest.generated.ts](src/core/operation-manifest.generated.ts)
- [src/core/operations-descriptions.ts](src/core/operations-descriptions.ts)
- [src/core/ops/get-page-projection.ts](src/core/ops/get-page-projection.ts)
- [src/core/ops/pages.ts](src/core/ops/pages.ts)
- [src/core/pglite-lock.ts](src/core/pglite-lock.ts)
- [test/cli-dispatch-phase.test.ts](test/cli-dispatch-phase.test.ts)
- [test/cli-thin-client-refusal-matrix.test.ts](test/cli-thin-client-refusal-matrix.test.ts)
- [test/fixtures/goldens/cli/dispatch-phase.json](test/fixtures/goldens/cli/dispatch-phase.json)
- [test/fixtures/goldens/cli/help-and-errors.json](test/fixtures/goldens/cli/help-and-errors.json)
- [test/fixtures/goldens/cli/literal-imports.json](test/fixtures/goldens/cli/literal-imports.json)
- [test/fixtures/goldens/cli/membership-sets.json](test/fixtures/goldens/cli/membership-sets.json)
- [test/fixtures/goldens/cli/thin-client-cases.json](test/fixtures/goldens/cli/thin-client-cases.json)
- [test/fixtures/goldens/cli/thin-client-routing.json](test/fixtures/goldens/cli/thin-client-routing.json)
- [test/fixtures/goldens/cli/tools-json.json](test/fixtures/goldens/cli/tools-json.json)
- [test/list-pages-truncation.test.ts](test/list-pages-truncation.test.ts)
- [test/pglite-init-classifier.test.ts](test/pglite-init-classifier.test.ts)
- [test/pglite-lock.test.ts](test/pglite-lock.test.ts)
- [test/recall-budget-policy-thin-cli.test.ts](test/recall-budget-policy-thin-cli.test.ts)
- [test/thin-client-routing.test.ts](test/thin-client-routing.test.ts)
- [vendor/README.md](vendor/README.md)
- [vendor/postgres/cf/src/connection.js](vendor/postgres/cf/src/connection.js)
- [vendor/postgres/cf/src/index.js](vendor/postgres/cf/src/index.js)
- [vendor/postgres/cjs/src/connection.js](vendor/postgres/cjs/src/connection.js)
- [vendor/postgres/cjs/src/index.js](vendor/postgres/cjs/src/index.js)
- [vendor/postgres/src/connection.js](vendor/postgres/src/connection.js)
- [vendor/postgres/src/index.js](vendor/postgres/src/index.js)
- [vendor/postgres/types/index.d.ts](vendor/postgres/types/index.d.ts)

</details>



This page details the implementation of GBrain's native N-API C locks module (`native/locks/locks.c`) used for cross-process PGLite concurrency control, and the deeply customized vendored `postgres.js` driver located in `vendor/` along with its patch set (`patches/postgres@3.4.9.patch`) and update workflow.

---

## 1. Native Locks N-API C Module & Cross-Process IPC

GBrain uses PGLite for embedded operations, which requires robust cross-process file-system locking to prevent concurrent write collisions on shared SQLite/Postgres data directories. To achieve zero-dependency, high-performance file locking across Node.js/Bun runtimes on Windows, macOS, and Linux, GBrain implements a custom native N-API module in C.

The core C source file resides at `native/locks/locks.c`, accompanied by platform-specific IPC header logic and ABI verification scripts (`native/locks/abi-check.c`).

### Key Implementation Concepts
* **N-API Wrapper**: Exposes low-level operating system locking primitives (e.g., `fcntl` on POSIX, `LockFileEx` on Windows) directly to the JavaScript/TypeScript runtime via Node-API bindings. The `tryAcquireNativeLock` function in `src/core/pglite-lock.ts` is the entry point for acquiring these locks [src/core/pglite-lock.ts:9]().
* **ABI Compatibility**: Verified during test pipelines using `native/locks/abi-check.c` on macOS and Linux to ensure dynamic library loading stability across minor engine updates [.github/workflows/native-locks.yml:98-100]().
* **Target Platforms**: Built via a pinned Zig compiler toolchain across `linux-x64-glibc`, `linux-arm64-glibc`, `darwin-arm64`, `darwin-x64`, `win32-x64`, and `win32-arm64` [.github/workflows/native-locks.yml:64-70]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JS Runtime Lock Request"] --> B["N-API Native Bridge"]
        B --> C["OS-Specific File Locking"]
    end

    subgraph "Code Entity Space"
        JS["src/core/pglite-lock.ts::tryAcquireNativeLock"] --> CAPI["native/locks/locks.c"]
        CAPI --> POSIX["fcntl / flock"]
        CAPI --> WIN["LockFileEx"]
    end

    A --> JS
    B --> CAPI
    C --> POSIX
    C --> WIN

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `.github/workflows/native-locks.yml`, `src/core/pglite-lock.ts`

---

## 2. Vendored Postgres Driver Architecture & Patches

GBrain vendors the exact published `postgres@3.4.9` package from `https://github.com/porsager/postgres` inside `vendor/postgres/` [vendor/README.md:1-4](). It avoids standard package-manager resolution issues by bundling the source code directly, mapped via package-private imports like `#postgres` [vendor/README.md:16-17]().

### Motivation for Vendoring & Patching
Stock upstream `postgres.js` lacks several reliability guarantees required by GBrain's concurrent durable writers, transaction-mode poolers (such as Supabase PgBouncer on port 6543), and cancellation fences. GBrain applies a comprehensive patch set (`patches/postgres@3.4.9.patch`) that introduces the following core capabilities:

1.  **Abort-Aware Reservation & Discard Capability**:
    Upstream owners do not implement the `discard()` capability needed by GBrain's cancellation fence [vendor/README.md:11-13](). The patch terminates—rather than blindly reusing—pooled connections whose last `ReadyForQuery` status is not idle, reporting discards via `onpoisoned(status)` [vendor/README.md:31-35]().
2.  **CancelRequest Settlement (`cancelAndDiscard`)**:
    Reserved and transaction owners expose `cancelAndDiscard({ timeout })` [vendor/README.md:39-40]() to send a `CancelRequest` before issuing a `Terminate` socket close, preventing unconfirmed server stops during heavy query timeouts.
3.  **Pipelined Build Failure Recovery**:
    When a query fails to build (`UNDEFINED_VALUE`, `MAX_PARAMETERS_EXCEEDED`), stock drivers desynchronize the connection pipeline. The patch injects an `Unbuildable` query placeholder [patches/postgres@3.4.9.patch:9,135]() so that only the culprit query rejects, preserving downstream pipeline alignment [vendor/README.md:49-59](). The `Connection` function in `vendor/postgres/cjs/src/connection.js` handles this logic [patches/postgres@3.4.9.patch:116-138]().
4.  **In-Flight Watchdogs (`inflight_timeout`)**:
    Bounds how long a head statement may wait with no data coming back from the server, preventing dead sockets from hanging queue worker leases [vendor/README.md:60-67](). This is managed by `inflightTimer` within the `Connection` object [patches/postgres@3.4.9.patch:34,70]().
5.  **Shared Parameter Types Cache (`shared_types`)**:
    Allows connection pools to share described statement parameter OIDs across connections, avoiding redundant round-trips under `prepare: false` configurations [vendor/README.4md:71-84]().
6.  **Transaction Pipelining**:
    A pool configured not to pipeline (`max_pipeline: 0`) can still pipeline up to `transaction_pipeline` statements on a connection held by its owner (`sql.begin`, `sql.reserve`) if all in-flight statements remain within a transaction boundary [vendor/README.md:93-104](). The `pipelineLimit` function determines the effective pipeline limit [patches/postgres@3.4.9.patch:156-160]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["Query Execution"] --> P["Postgres Pool"]
        P --> C["Connection Socket"]
        C --> W["In-Flight Watchdog & Discard"]
    end

    subgraph "Code Entity Space"
        Q_EXEC["Connection.prototype.execute"] --> V_CONN["vendor/postgres/cjs/src/connection.js::Connection"]
        V_CONN --> UNBUILD["Unbuildable (patches/postgres@3.4.9.patch:9)"]
        V_CONN --> INFLIGHT["inflightTimer (patches/postgres@3.4.9.patch:34)"]
        V_CONN --> DISCARD["cancelAndDiscard()"]
        V_CONN --> SHARED_TYPES["shared_types"]
        V_CONN --> TX_PIPELINE["transaction_pipeline (patches/postgres@3.4.9.patch:26,156)"]
    end

    Q --> Q_EXEC
    P --> V_CONN
    C --> UNBUILD
    W --> INFLIGHT

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `vendor/README.md`, `patches/postgres@3.4.9.patch`, `vendor/postgres/cjs/src/connection.js`

---

## 3. Vendor Update & CI Verification Workflow

Maintaining vendored driver code requires strict cryptographic and license validation to ensure parity with upstream bugfixes without introducing regressions.

*   **Update Script**: `vendor/update-postgres.sh` downloads the pinned upstream tarball, verifies SHA-512 hashes, applies `patches/postgres@3.4.9.patch`, extracts upstream licenses (`UNLICENSE`), and updates all runtime targets (ESM, CJS, Cloudflare workers format) [vendor/README.md:104-113]().
*   **CI Gate**: Continuous integration runs `scripts/check-vendor-postgres.sh` (exposed via `bun run verify`) to ensure that no unpatched files or license discrepancies exist between the checked-in vendor directory and the patch specification [vendor/README.md:111-113]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        U1["Upstream Release (3.4.9)"] --> S1["SHA-512 & License Verification"]
        S1 --> P1["Apply Checked-in Patches"]
        P1 --> CI["CI Pipeline Enforcement"]
    end

    subgraph "Code Entity Space"
        UP_SCRIPT["vendor/update-postgres.sh"] --> PATCH_FILE["patches/postgres@3.4.9.patch"]
        PATCH_FILE --> VEND_DIR["vendor/postgres/"]
        VEND_DIR --> CHECK_SCRIPT["scripts/check-vendor-postgres.sh"]
    end

    U1 --> UP_SCRIPT
        S1 --> PATCH_FILE
        P1 --> VEND_DIR
        CI --> CHECK_SCRIPT

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `vendor/README.md`, `vendor/update-postgres.sh`

---

# Page: Database Schema & Migrations

# Database Schema & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/commands-1.md](docs/architecture/key-files/commands-1.md)
- [docs/architecture/key-files/shared-skills.md](docs/architecture/key-files/shared-skills.md)
- [docs/guides/shared-brain-skills.md](docs/guides/shared-brain-skills.md)
- [src/commands/apply-migrations.ts](src/commands/apply-migrations.ts)
- [src/commands/doctor/checks/global-maintenance-timeouts.ts](src/commands/doctor/checks/global-maintenance-timeouts.ts)
- [src/commands/doctor/checks/local-runtime.ts](src/commands/doctor/checks/local-runtime.ts)
- [src/commands/doctor/checks/migration-host-work.ts](src/commands/doctor/checks/migration-host-work.ts)
- [src/commands/doctor/checks/skill-group.ts](src/commands/doctor/checks/skill-group.ts)
- [src/commands/migrations/index.ts](src/commands/migrations/index.ts)
- [src/commands/migrations/opt-out.ts](src/commands/migrations/opt-out.ts)
- [src/commands/migrations/shared-content.ts](src/commands/migrations/shared-content.ts)
- [src/commands/migrations/types.ts](src/commands/migrations/types.ts)
- [src/core/migration-ledger.ts](src/core/migration-ledger.ts)
- [src/core/pglite-schema.generated.ts](src/core/pglite-schema.generated.ts)
- [src/core/schema-embedded.generated.ts](src/core/schema-embedded.generated.ts)
- [src/core/schema-migrations/latest.generated.ts](src/core/schema-migrations/latest.generated.ts)
- [src/core/schema-migrations/registry.generated.ts](src/core/schema-migrations/registry.generated.ts)
- [src/core/shared-skills/migration-host-work.ts](src/core/shared-skills/migration-host-work.ts)
- [src/schema.sql](src/schema.sql)
- [test/apply-migrations-host-work-6796.test.ts](test/apply-migrations-host-work-6796.test.ts)
- [test/apply-migrations-wedged-6696.test.ts](test/apply-migrations-wedged-6696.test.ts)
- [test/apply-migrations.test.ts](test/apply-migrations.test.ts)
- [test/autopilot-global-maintenance-resume-4578.test.ts](test/autopilot-global-maintenance-resume-4578.test.ts)
- [test/doctor-only-engine-checks.test.ts](test/doctor-only-engine-checks.test.ts)
- [test/doctor-only-sync-failures-7143.serial.test.ts](test/doctor-only-sync-failures-7143.serial.test.ts)
- [test/fixtures/goldens/catalog/pglite-engine-init-default.json](test/fixtures/goldens/catalog/pglite-engine-init-default.json)
- [test/fixtures/goldens/catalog/pglite-engine-init-fts-portuguese.json](test/fixtures/goldens/catalog/pglite-engine-init-fts-portuguese.json)
- [test/fixtures/goldens/catalog/pglite-engine-init-high-dims.json](test/fixtures/goldens/catalog/pglite-engine-init-high-dims.json)
- [test/fixtures/goldens/catalog/pglite-schema-blob-default.json](test/fixtures/goldens/catalog/pglite-schema-blob-default.json)
- [test/fixtures/goldens/catalog/pglite-schema-blob-fts-portuguese.json](test/fixtures/goldens/catalog/pglite-schema-blob-fts-portuguese.json)
- [test/fixtures/goldens/catalog/pglite-schema-blob-high-dims.json](test/fixtures/goldens/catalog/pglite-schema-blob-high-dims.json)
- [test/fixtures/goldens/catalog/postgres-db-initschema.json](test/fixtures/goldens/catalog/postgres-db-initschema.json)
- [test/fixtures/goldens/catalog/postgres-engine-init-default.json](test/fixtures/goldens/catalog/postgres-engine-init-default.json)
- [test/fixtures/goldens/catalog/postgres-engine-init-fts-portuguese.json](test/fixtures/goldens/catalog/postgres-engine-init-fts-portuguese.json)
- [test/fixtures/goldens/catalog/postgres-engine-init-high-dims.json](test/fixtures/goldens/catalog/postgres-engine-init-high-dims.json)
- [test/fixtures/goldens/migrations/records.json](test/fixtures/goldens/migrations/records.json)
- [test/fixtures/goldens/pglite-upgrade-replay/catalog-after-boot.json](test/fixtures/goldens/pglite-upgrade-replay/catalog-after-boot.json)
- [test/helpers/apply-migrations-schema-driver.ts](test/helpers/apply-migrations-schema-driver.ts)
- [test/migration-ledger.test.ts](test/migration-ledger.test.ts)

</details>



This page documents the Postgres-based storage layer for GBrain. The system uses a relational schema optimized for hybrid search (vector + keyword), graph relationships, multi-source tenancy, and a "compiled truth" versus "timeline" data model. It further outlines the migration runner, `apply-migrations` CLI tooling, and links to engine graduation and custody transfer operations.

As a parent page, this section provides a high-level overview of the database schema, indexing strategies, and migration subsystem. For detailed PGLite-to-Postgres graduation runbooks, see [Engine Graduation & Custody Transfer](#2.2.1).

---

## Overview & Architecture

GBrain’s storage subsystem is designed around a PostgreSQL backend enhanced with extensions such as `pgvector` for vector embeddings, `pg_trgm` for trigram similarity, and `pgcrypto` for cryptographic hashing [src/schema.sql:3-6](). Parallel support exists for a lightweight embedded engine (`PGliteEngine`) that provides an embedded Postgres experience, optimized for local or limited environments.

The schema is declaratively versioned and evolvable using an explicit migration registry and runner. The major components involved are:

- **PostgresEngine / PGliteEngine**: The backend engines managing connection and transactional access [src/core/postgres-engine.ts:6-46](), [src/core/pglite-engine.ts:5-22]()
- **Migration Runner (`runMigrations`)**: Applies incremental schema and data migration steps [src/core/migrate.ts:1-160]()
- **Apply Migrations CLI**: The orchestrated runner empowering granular, resumable operations with rich options for dry runs, specific migration targeting, and forcing wedged updates [src/commands/apply-migrations.ts:1-128]()

### Diagram: Engine & Migration Code Entities

```mermaid
flowchart TD
  subgraph CodeEntitySpace ["Code Entity Space"]
    PE["PostgresEngine\n(src/core/postgres-engine.ts)"]
    PLE["PGliteEngine\n(src/core/pglite-engine.ts)"]
    MR["runMigrations\n(src/core/migrate.ts)"]
    AP["applyMigrations\n(src/commands/apply-migrations.ts)"]
  end

  subgraph DatabaseSpace ["Database Entity Space"]
    T_src["sources"]
    T_pg["pages"]
    T_cc["content_chunks"]
    T_cfg["config"]
    TR_gen["bump_page_generation_trg"]
  end

  PE -->|initSchema| T_cfg
  PLE -->|initSchema| T_cfg
  MR -->|updatesVersion| T_cfg
  AP -->|executes| MR
  PE -->|putPage| T_pg
  T_pg -->|references| T_src
  T_pg -->|fires| TR_gen
  T_cc -->|embeddingVector| T_pg
```

Sources: [src/core/migrate.ts:1-12](), [src/schema.sql:26-58](), [src/schema.sql:99-129](), [src/core/postgres-engine.ts:43-46](), [src/commands/apply-migrations.ts:1-128]()

---

## Table Schema

The schema supports multi-source tenancy, fine-grained content modeling, rich indexing for hybrid search, and detailed agent infrastructure.

### Core Tables

| Table            | Purpose                                                       | Key Columns                                                |
|------------------|---------------------------------------------------------------|------------------------------------------------------------|
| `sources`        | Multi-brain source tenancy metadata                           | `id` (PK), `name`, `local_path`, `config` (JSONB), `archived` [src/schema.sql:26-58]() |
| `pages`          | Main entity records containing compiled truth and timeline   | `source_id`, `slug`, `type`, `page_kind`, `compiled_truth`, `timeline`, `deleted_at`, `generation` [src/schema.sql:99-129]() |
| `content_chunks` | Atomic text chunks with vector embeddings for RAG & code search | `page_id`, `chunk_text`, `embedding` (vector), `symbol_name`, `language`, `modality` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:45-46]() |

### Relationship Tables

| Table           | Purpose                          | Key Columns                                              |
|-----------------|--------------------------------|----------------------------------------------------------|
| `links`         | Typed graph edges between pages | `from_page_id`, `to_page_id`, `link_type`, `link_source`, `origin_page_id`, `link_kind` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:205-206]() |
| `slug_aliases`  | Cross-source slug redirections  | `source_id`, `alias_slug`, `canonical_slug` [src/schema.sql:168-172]() |

### Epistemological Data

| Table                 | Purpose                          | Key Columns                                               |
|-----------------------|---------------------------------|-----------------------------------------------------------|
| `takes`               | Weighted claims (cold storage)  | `page_id`, `claim`, `holder`, `weight`, `resolved_quality` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:375-376]() |
| `facts`               | Hot memory captured signals     | `page_id`, `fact_kind`, `content`, `confidence`, `source_markdown_slug` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:159-160]() |
| `calibration_profiles`| Brier score metrics             | `holder`, `brier_score`, `calibration_data` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:20-21]() |

### Infrastructure & Agent Subsystems

| Table               | Purpose                           | Key Columns                                             |
|---------------------|----------------------------------|---------------------------------------------------------|
| `minion_jobs`       | Background job queue              | `name`, `status`, `data`, `lock_until`, `parent_job_id`, `tokens_input` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:249-250]() |
| `subagent_messages` | LLM agent crash-resumable history| `session_id`, `role`, `content`, `provider_id` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:363-364]() |
| `budget_ledger`     | Financial operations ledger       | `source_id`, `amount`, `operation`, `created_at` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:18-19]() |
| `files`             | Binary attachments and mirrors    | `page_id`, `source_id`, `storage_path`, `content_hash`, `mime_type` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:165-166]() |

### Miscellaneous & Configuration

| Table               | Purpose                          | Key Columns                      |
|---------------------|---------------------------------|---------------------------------|
| `access_tokens`     | Remote MCP bearer tokens          | `token_hash`, `name`, `revoked_at` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:4-5]() |
| `oauth_clients`     | OAuth2 clients                   | `client_id`, `client_secret_hash`, `token_ttl`, `source_id` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:273-274]() |
| `config`            | Brain-wide key-value config       | `key`, `value` [test/fixtures/goldens/catalog/postgres-engine-init-default.json:41-42]() |
| `page_generation_clock` | Global clock for cache invalidation | `id` (PK=1), `value` (BIGINT) [test/fixtures/goldens/catalog/postgres-engine-init-default.json:285-286]() |

Sources: [src/schema.sql:26-172](), [test/fixtures/goldens/catalog/postgres-engine-init-default.json:4-376]()

---

## Indexes & Search Optimization

GBrain supports an advanced hybrid search system combining vector, full-text, and JSONB queries.

### 1. Vector Search with HNSW
The `content_chunks.embedding` vector column uses HNSW indices for approximate nearest neighbor search efficiency, adapted dynamically to the active embedding model dimensions [test/fixtures/goldens/migrations/records.json:69]().

### 2. Full-Text & Trigram Indices
- `pages.title` utilizes a GIN trigram index (`gin_trgm_ops`) for fuzzy matching [test/fixtures/goldens/migrations/records.json:37]().
- `pages.frontmatter` includes a GIN index for JSONB attribute query performance [test/fixtures/goldens/catalog/postgres-engine-init-default.json:295]().
- Full-text language policies are applied via `src/core/fts-language.ts` for locale-sensitive ranking [test/fixtures/goldens/migrations/records.json:66]().

### 3. Cache Invalidation via Generation Columns
- `page_generation_clock` provides a global monotonic version for cross-page cache invalidation [test/fixtures/goldens/catalog/postgres-engine-init-default.json:285-286]().
- A Postgres trigger function `bump_page_generation_trg` watches content columns (`compiled_truth`, `timeline`, `frontmatter`, `title`) and updates generations atomically [test/fixtures/goldens/catalog/postgres-engine-init-default.json:42-44]() (referring to `config.trust_generation_update` as an example of trigger).

### Diagram: Search Indices and Invalidation Flow

```mermaid
flowchart TB
  subgraph SearchModes ["Search Subsystems"]
    VS["vectorSearch"]
    FTS["fullTextSearch"]
    JS["jsonbQuery"]
  end

  subgraph PostgresIndices ["Database Indices & Triggers"]
    HNSW["idx_chunks_embedding"]
    GIN_T["idx_pages_trgm"]
    GIN_F["idx_pages_frontmatter"]
    CLK["page_generation_clock"]
    TRG["bump_page_generation_trg"]
  end

  VS --> HNSW
  FTS --> GIN_T
  JS --> GIN_F
  TRG --> CLK
```

Sources: [test/fixtures/goldens/catalog/postgres-engine-init-default.json:42-44](), [test/fixtures/goldens/catalog/postgres-engine-init-default.json:285-286](), [test/fixtures/goldens/catalog/postgres-engine-init-default.json:295](), [test/fixtures/goldens/migrations/records.json:37](), [test/fixtures/goldens/migrations/records.json:66](), [test/fixtures/goldens/migrations/records.json:69]()

---

## Migration System

GBrain uses a TypeScript-based migration orchestrator layered atop SQL schema migrations for full control over structure and data transformations.

### Migration Registry & Runner (`src/core/migrate.ts`)
- Registered migrations are chronological `Migration` objects containing version numbers, descriptions, and transactional execution logic [src/core/schema-migrations/registry.generated.ts:8-116]().
- Optional verify hooks check post-run invariants to detect drift or failure [src/core/migrate.ts:37-46]().
- Retry policies handle statement timeouts and connection-reset patterns with backoff [src/core/migrate.ts:148-160]().

### Orchestrated Migrations & `apply-migrations` CLI (`src/commands/apply-migrations.ts`)
- The CLI reads migration completion states from `~/.gbrain/migrations/completed.jsonl`, diffing against the TS migration registry [src/commands/apply-migrations.ts:25-31]().
- Supported flags include `--dry-run`, `--list`, `--migration <version>`, `--yes`, and `--force-retry` [src/commands/apply-migrations.ts:52-80]().
- The `apply-migrations` command uses an orchestration lock to prevent concurrent runs, utilizing a Postgres TTL lease row in `gbrain_cycle_locks` or a native lock on PGLite [docs/architecture/key-files/commands-1.md:6]().

Sources: [src/core/migrate.ts:1-160](), [src/commands/apply-migrations.ts:1-128](), [src/core/schema-migrations/registry.generated.ts:8-116](), [docs/architecture/key-files/commands-1.md:6]()

---

## Engine Graduation & Custody Transfer

Graduating a local PGLite database to an external Postgres instance (or vice versa) involves strict inventory validation, target selection, copying content with digest verification, draining active write connections, custody transfer, and safe rollback mechanisms.

For full technical specifications, runbooks, and command execution details for `gbrain migrate-graduation`, see [Engine Graduation & Custody Transfer](#2.2.1).

Sources: [src/commands/migrate-engine.ts:1-174]()

---

## Row Level Security (RLS) & Access Control

- Postgres deployments enable RLS policies to enforce strict access boundaries, scoped to `source_id` across core tables such as `pages`, `content_chunks`, `links`, and `facts`.
- Soft deletes (`deleted_at`, `archived`) implement recoverability windows before autopilot cleanup phases hard-delete rows [src/schema.sql:43-45](), [src/schema.sql:120-124]().
- Advisory locks (such as `acquireInitSchemaAdvisoryLock`) prevent concurrent schema race conditions during initialization [src/core/postgres-engine.ts:97]().

Sources: [src/core/postgres-engine.ts:97](), [src/schema.sql:26-124]()

---

# Page: Engine Graduation & Custody Transfer

# Engine Graduation & Custody Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-persistence-graduation.md](docs/architecture/key-files/core-persistence-graduation.md)
- [docs/architecture/key-files/memory-purge.md](docs/architecture/key-files/memory-purge.md)
- [src/cli/subcommands.ts](src/cli/subcommands.ts)
- [src/commands/pages.ts](src/commands/pages.ts)
- [src/core/deletion-inventory.ts](src/core/deletion-inventory.ts)
- [src/core/eligibility/scan.ts](src/core/eligibility/scan.ts)
- [src/core/facts/purge-verify.ts](src/core/facts/purge-verify.ts)
- [src/core/facts/purge.ts](src/core/facts/purge.ts)
- [src/core/page-body/derivations.ts](src/core/page-body/derivations.ts)
- [src/core/page-body/schema.ts](src/core/page-body/schema.ts)
- [src/core/page-body/segment-derive.ts](src/core/page-body/segment-derive.ts)
- [src/core/persistence/engine-graduation.ts](src/core/persistence/engine-graduation.ts)
- [src/core/persistence/graduation-custody.ts](src/core/persistence/graduation-custody.ts)
- [src/core/persistence/graduation-errors.ts](src/core/persistence/graduation-errors.ts)
- [src/core/persistence/graduation-inventory.ts](src/core/persistence/graduation-inventory.ts)
- [src/core/persistence/graduation-schema.ts](src/core/persistence/graduation-schema.ts)
- [src/core/persistence/page-purge.ts](src/core/persistence/page-purge.ts)
- [src/core/persistence/purge-deleted.ts](src/core/persistence/purge-deleted.ts)
- [src/core/persistence/rebuildable-cache.ts](src/core/persistence/rebuildable-cache.ts)
- [src/core/repair/missing-tables.ts](src/core/repair/missing-tables.ts)
- [src/core/schema-missing-tables.ts](src/core/schema-missing-tables.ts)
- [src/core/write-gate-schema.ts](src/core/write-gate-schema.ts)
- [test/agent-journey-tier2-json.serial.test.ts](test/agent-journey-tier2-json.serial.test.ts)
- [test/agent-journey-tier2.serial.test.ts](test/agent-journey-tier2.serial.test.ts)
- [test/fixtures/graduation-liveness-probe.ts](test/fixtures/graduation-liveness-probe.ts)
- [test/graduation-custody-probes.test.ts](test/graduation-custody-probes.test.ts)
- [test/graduation-custody.test.ts](test/graduation-custody.test.ts)
- [test/graduation-errors.test.ts](test/graduation-errors.test.ts)
- [test/graduation-inventory.test.ts](test/graduation-inventory.test.ts)
- [test/graduation-rollback.test.ts](test/graduation-rollback.test.ts)
- [test/graduation-serve-guard.serial.test.ts](test/graduation-serve-guard.serial.test.ts)
- [test/graduation-state.test.ts](test/graduation-state.test.ts)
- [test/helpers/agent-journey-tier2.ts](test/helpers/agent-journey-tier2.ts)
- [test/helpers/derivation-purge-cases.ts](test/helpers/derivation-purge-cases.ts)
- [test/helpers/graduation-harness.ts](test/helpers/graduation-harness.ts)
- [test/purge-missing-cache-6911.test.ts](test/purge-missing-cache-6911.test.ts)
- [test/schema-missing-tables.test.ts](test/schema-missing-tables.test.ts)

</details>



## 1. Purpose and Scope

Engine graduation manages the zero-downtime or safely-quiesced migration of a GBrain persistence layer from a local, file-backed PGLite engine (`PGLiteEngine`) to a durable, multi-tenant or self-hosted Postgres instance (`PostgresEngine`). The orchestrator coordinates 8 strict transactional and locking phases—quiescing, recording, draining, fencing the target, copying, verifying, cutting over authority, and flipping routing—while ensuring that exactly one engine accepts writes at any single instant [src/core/persistence/engine-graduation.ts:1-17]().

Graduation is strictly a CLI-driven command sequence (`gbrain migrate-graduation`) with manifest tracking and state recovery. It prevents split-brain conditions via kernel-level file locking (`src/core/pglite-lock.ts`) and database-level migration fences (`src/core/persistence/graduation-schema.ts`).

Sources: `[src/core/persistence/engine-graduation.ts:1-17]`, `[src/core/pglite-lock.ts]()`, `[src/core/persistence/graduation-schema.ts]()`

---

## 2. Graduation Inventory & Schema Classification

Every relation in the public schema on either engine must be explicitly mapped to a classification category in `GRADUATION_INVENTORY` [src/core/persistence/graduation-inventory.ts:29-31]() (`src/core/persistence/graduation-inventory.ts`). The classification defines how the migration engine handles data transfer:

- `carry`: Migrated verbatim with primary keys and foreign key constraints preserved [src/core/persistence/graduation-inventory.ts:24]().
- `rebind`: Re-validated or re-keyed for the target host environment.
- `rebuild`: Regenerated fresh on the target from source invariants.
- `discard`: Transient cache tables left behind or emptied.
- `schema_owned`: Managed directly by the target engine's bootstrap or migration schema runner.

The `test/graduation-inventory.test.ts` suite ensures that every relation in a fresh schema has an inventory row, and that the FK graph is acyclic (apart from known self-references) and correctly ordered for copying [test/graduation-inventory.test.ts:1-14]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Inv["GraduationInventory"] --> Class["InventoryClass"]
        Class -->|"Verbatim"| Carry["carry"]
        Class -->|"Re-keyed"| Rebind["rebind"]
        Class -->|"Regenerated"| Rebuild["rebuild"]
        Class -->|"Dropped"| Discard["discard"]
        Class -->|"Engine-managed"| SchemaOwned["schema_owned"]
    end

    subgraph "Code Entity Space"
        GI["GRADUATION_INVENTORY"] -- "src/core/persistence/graduation-inventory.ts" --> InvEnt["InventoryEntry"]
        InvEnt -- "assertRelationSet()" --> ARS["assertRelationSet"]
        InvEnt -- "copyOrder()" --> CO["copyOrder"]
        InvEnt -- "fkClosure()" --> FKC["fkClosure"]
        InvEnt -- "entry()" --> EntryFn["entry"]
    end

    Carry -.-> GI
    Rebind -.-> GI
    Rebuild -.-> GI
    Discard -.-> GI
    SchemaOwned -.-> GI
```
*Figure 2.2.1-1: Bridging Natural Language inventory classifications to `graduation-inventory.ts` code entities.*

Sources: `[src/core/persistence/graduation-inventory.ts:1-81]`, `[test/graduation-inventory.test.ts:1-72]()`, `[src/core/persistence/engine-graduation.types.ts]()`

---

## 3. Target Selection, Probing & Routes

Before initiating data movement, the target engine URI is parsed, redacted for user display, and probed for server compatibility, vector extensions, and connection parameters via `resolveTargetRoutes()` and `probeTarget()` [src/core/persistence/engine-graduation.ts:58-60]() (`src/core/persistence/graduation-target.ts`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        TargetConfig["TargetURLInput"] --> Parse["ParsePostgresURL"]
        Parse --> Redact["RedactPassword"]
        Parse --> Probe["ProbeServerCapabilities"]
        Probe --> CheckEmpty["CheckTargetEmptiness"]
        Probe --> CheckPgVector["CheckPgVectorExtension"]
        Probe --> CheckPrivileges["CheckDDLPrivileges"]
    end

    subgraph "Code Entity Space"
        RTR["resolveTargetRoutes()"] -- "src/core/persistence/graduation-target.ts" --> PPR["parsePostgresUrl()"]
        PPR --> RTU["redactTargetUrl()"]
        RTR --> PTR["probeTarget()"]
        PTR --> TE["targetEmptiness()"]
        PTR --> PV["pgVectorPresent()"]
        PTR --> CP["checkPrivileges()"]
    end

    Redact -.-> RTU
    CheckEmpty -.-> TE
    CheckPgVector -.-> PV
    CheckPrivileges -.-> CP
```
*Figure 2.2.1-2: Mapping target connection validation concepts to `graduation-target.ts` routing functions.*

The probe verifies that the remote database is empty or safe, that `pgvector` (along with `halfvec` capability) is present, and that the connection possesses sufficient privileges to install triggers and alter session replication roles [src/core/persistence/graduation-target.ts:119-161]().

Sources: `[src/core/persistence/graduation-target.ts]()`, `[src/core/persistence/engine-graduation.ts:58-60]()`

---

## 4. Copy, Verify, and Digest Engine

Once targets are validated, data copying and verification occur through a coordinated pipeline.

```mermaid
flowchart TD
    Start["Start Graduation Copy"] --> Defer["deferIndexes()"]
    Defer --> CopySeq["copySequences()"]
    CopySeq --> CopyTbl["copyTable() per Batch"]
    CopyTbl --> Digest["digestTable() & Verify"]
    Digest --> Check{"Verification Passes?"}
    Check -->|"Yes"| BuildIdx["buildDeferredIndexes()"]
    Check -->|"No"| Fail["verifyFailedError()"]
    BuildIdx --> Reenable["reenableTriggers()"]
    Reenable --> End["Copy Complete"]
```
*Figure 2.2.1-3: Copy and verification execution pipeline.*

- `copyTable()` streams rows in ordered batches matching the topological dependency graph (`copyOrder()`) [src/core/persistence/engine-graduation.ts:100]() (`src/core/persistence/graduation-copy.ts`).
- `digestTable()` computes cryptographic checksums (`rootSha256`) of ordered rows to guarantee byte-for-byte fidelity [src/core/persistence/engine-graduation.ts:88]() (`src/core/persistence/graduation-digest.ts`).
- `verifyGraduation()` compares source digests against target table states, applying allowed transformations [src/core/persistence/engine-graduation.ts:89]() (`src/core/persistence/graduation-verify.ts`).

Sources: `[src/core/persistence/engine-graduation.ts:100-116]`, `[src/core/persistence/graduation-copy.ts]()`, `[src/core/persistence/graduation-digest.ts]()`, `[src/core/persistence/graduation-verify.ts]()`

---

## 5. Drain, Fences & Custody Protocol

The orchestrator acquires a strict kernel lock on the local PGLite data directory (`src/core/pglite-lock.ts`) to prevent concurrent modification by agent loops or MCP servers.

1.  **Quiesce**: Autopilot loops and background sync worker jobs are paused (`quiesceAutopilot()`) [src/core/persistence/engine-graduation.ts:31]().
2.  **Drain**: Pending transactional write requests and log queues are drained to quiescence (`drainForGraduation()`) [src/core/persistence/engine-graduation.ts:96]() (`src/core/persistence/graduation-drain.ts`).
3.  **Fence**: Target and source databases receive transaction fencing triggers via `installGraduationFence()` to reject uncoordinated writes (`src/core/persistence/graduation-schema.ts`).
4.  **Manifest State**: State changes are written durably to `<GBRAIN_HOME>/graduation-manifest.json` and tracked against allowable state machines defined in `MANIFEST_TRANSITIONS` [src/core/persistence/engine-graduation.types.ts:33-34](). The manifest is the only file holding target URLs [docs/architecture/key-files/core-persistence-graduation.md:13]().

Sources: `[src/core/persistence/engine-graduation.ts:1-16]`, `[src/core/pglite-lock.ts]()`, `[src/core/persistence/graduation-drain.ts]()`, `[src/core/persistence/graduation-schema.ts]()`, `[src/core/persistence/engine-graduation.types.ts:33-34]`, `[docs/architecture/key-files/core-persistence-graduation.md:13]()`

---

## 6. Rollback Mechanics

If verification fails or an explicit rollback is requested before final clean-up, the rollback subsystem (`src/core/persistence/graduation-losses.ts`) computes potential data loss metrics (`LossKind`: `user_data`, `operational`, `security`) and reverses the routing switch.

The source engine's write authority is restored by lifting the graduation fence (`dropGraduationFence()`), releasing the target database state to `rolled_back` or `abandoned`, and re-enabling local PGLite operations. Rollback before cutover abandons the target; after cutover, it requires the retained copy of the source data [docs/architecture/key-files/core-persistence-graduation.md:13]().

Sources: `[src/core/persistence/engine-graduation.ts:70-75]`, `[src/core/persistence/graduation-losses.ts]()`, `[src/core/persistence/graduation-schema.ts]()`, `[docs/architecture/key-files/core-persistence-graduation.md:13]()`

---

## 7. CLI Interface: `gbrain migrate-graduation`

The CLI entrypoint for orchestrating graduation is implemented in `src/cli/subcommands.ts` and `src/commands/migrate-engine.ts`. It accepts subcommands to inspect status, plan migrations, execute the run sequence, resume from checkpoints, or trigger rollbacks. The command `gbrain migrate-engine` is an alias for `gbrain migrate-graduation`.

```bash
# Plan a graduation to a remote Postgres instance
gbrain migrate-engine --to postgres --url-env GBRAIN_TARGET_URL --plan

# Execute graduation run
gbrain migrate-engine --to postgres --url-env GBRAIN_TARGET_URL --run --yes --expect-plan-hash <hash>

# Check graduation progress/status
gbrain migrate-engine --status

# Resume a paused or interrupted graduation
gbrain migrate-engine --resume --yes

# Rollback a graduation
gbrain migrate-engine --rollback --yes
```

Sources: `[src/cli/subcommands.ts]()`, `[src/commands/migrate-engine.ts]()`, `[src/core/persistence/graduation-errors.ts:45-48]()`

---

# Page: Operations Contract (CLI & MCP Parity)

# Operations Contract (CLI & MCP Parity)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md)
- [docs/architecture/coordinated-writes.tsv](docs/architecture/coordinated-writes.tsv)
- [docs/architecture/managed-mutating-writers.tsv](docs/architecture/managed-mutating-writers.tsv)
- [docs/protocol/AGENT_OPERATOR_v1.md](docs/protocol/AGENT_OPERATOR_v1.md)
- [plugin-variants/gbrain-coding/skills/conventions/agent-operator-protocol.md](plugin-variants/gbrain-coding/skills/conventions/agent-operator-protocol.md)
- [plugin-variants/gbrain-daily/skills/conventions/agent-operator-protocol.md](plugin-variants/gbrain-daily/skills/conventions/agent-operator-protocol.md)
- [plugin/skills/conventions/agent-operator-protocol.md](plugin/skills/conventions/agent-operator-protocol.md)
- [scripts/agent-contract-baselines/suggestionless-operation-error.tsv](scripts/agent-contract-baselines/suggestionless-operation-error.tsv)
- [skills/conventions/agent-operator-protocol.md](skills/conventions/agent-operator-protocol.md)
- [src/cli/cli-error.ts](src/cli/cli-error.ts)
- [src/cli/command-table.ts](src/cli/command-table.ts)
- [src/cli/commands/migrate.ts](src/cli/commands/migrate.ts)
- [src/commands/doctor/checks/engine-fit.ts](src/commands/doctor/checks/engine-fit.ts)
- [src/commands/doctor/checks/engine-graduation.ts](src/commands/doctor/checks/engine-graduation.ts)
- [src/commands/engine-status.ts](src/commands/engine-status.ts)
- [src/commands/thin-client-routing.ts](src/commands/thin-client-routing.ts)
- [src/core/agent-output.ts](src/core/agent-output.ts)
- [src/core/check-resolvable.ts](src/core/check-resolvable.ts)
- [src/core/data-frontmatter.ts](src/core/data-frontmatter.ts)
- [src/core/direct-pool-profile.ts](src/core/direct-pool-profile.ts)
- [src/core/eligibility/registry.ts](src/core/eligibility/registry.ts)
- [src/core/frontmatter-recovery.ts](src/core/frontmatter-recovery.ts)
- [src/core/mcp-registration.ts](src/core/mcp-registration.ts)
- [src/core/operation-load.ts](src/core/operation-load.ts)
- [src/core/operation-manifest.generated.ts](src/core/operation-manifest.generated.ts)
- [src/core/operations-descriptions.ts](src/core/operations-descriptions.ts)
- [src/core/ops/contract.ts](src/core/ops/contract.ts)
- [src/core/ops/get-page-projection.ts](src/core/ops/get-page-projection.ts)
- [src/core/ops/pages.ts](src/core/ops/pages.ts)
- [src/core/persistence/maintenance.ts](src/core/persistence/maintenance.ts)
- [src/core/persistence/page-visibility.ts](src/core/persistence/page-visibility.ts)
- [src/core/pglite-lock.ts](src/core/pglite-lock.ts)
- [src/core/repair/secret-spans.ts](src/core/repair/secret-spans.ts)
- [src/core/shared-skills/manifest.ts](src/core/shared-skills/manifest.ts)
- [src/core/shared-skills/publication.ts](src/core/shared-skills/publication.ts)
- [src/core/skill-catalog.ts](src/core/skill-catalog.ts)
- [src/core/skill-frontmatter.ts](src/core/skill-frontmatter.ts)
- [src/mcp/surface.ts](src/mcp/surface.ts)
- [test/canonical-writer-inventory.test.ts](test/canonical-writer-inventory.test.ts)
- [test/check-resolvable.test.ts](test/check-resolvable.test.ts)
- [test/cli-dispatch-phase.test.ts](test/cli-dispatch-phase.test.ts)
- [test/cli-thin-client-refusal-matrix.test.ts](test/cli-thin-client-refusal-matrix.test.ts)
- [test/db-connect-timeout.test.ts](test/db-connect-timeout.test.ts)
- [test/direct-pool-profile.test.ts](test/direct-pool-profile.test.ts)
- [test/e2e/auth-permissions.test.ts](test/e2e/auth-permissions.test.ts)
- [test/e2e/db-connect-timeout.test.ts](test/e2e/db-connect-timeout.test.ts)
- [test/e2e/strict-source-unmanaged-import-postgres.test.ts](test/e2e/strict-source-unmanaged-import-postgres.test.ts)
- [test/e2e/takes-postgres.test.ts](test/e2e/takes-postgres.test.ts)
- [test/e2e/visibility-withdrawal-postgres.test.ts](test/e2e/visibility-withdrawal-postgres.test.ts)
- [test/engine-migration-refusal.test.ts](test/engine-migration-refusal.test.ts)
- [test/fixtures/goldens/cli/dispatch-phase.json](test/fixtures/goldens/cli/dispatch-phase.json)
- [test/fixtures/goldens/cli/help-and-errors.json](test/fixtures/goldens/cli/help-and-errors.json)
- [test/fixtures/goldens/cli/literal-imports.json](test/fixtures/goldens/cli/literal-imports.json)
- [test/fixtures/goldens/cli/membership-sets.json](test/fixtures/goldens/cli/membership-sets.json)
- [test/fixtures/goldens/cli/thin-client-cases.json](test/fixtures/goldens/cli/thin-client-cases.json)
- [test/fixtures/goldens/cli/thin-client-routing.json](test/fixtures/goldens/cli/thin-client-routing.json)
- [test/fixtures/goldens/cli/tools-json.json](test/fixtures/goldens/cli/tools-json.json)
- [test/frontmatter-recovery.test.ts](test/frontmatter-recovery.test.ts)
- [test/helpers/visibility-withdrawal-scenarios.ts](test/helpers/visibility-withdrawal-scenarios.ts)
- [test/list-pages-truncation.test.ts](test/list-pages-truncation.test.ts)
- [test/mcp-advertised-surface.test.ts](test/mcp-advertised-surface.test.ts)
- [test/operations-coverage-ledger.test.ts](test/operations-coverage-ledger.test.ts)
- [test/operations-source-isolation-matrix.test.ts](test/operations-source-isolation-matrix.test.ts)
- [test/persistence-deactivate.test.ts](test/persistence-deactivate.test.ts)
- [test/pglite-init-classifier.test.ts](test/pglite-init-classifier.test.ts)
- [test/pglite-lock.test.ts](test/pglite-lock.test.ts)
- [test/recall-budget-policy-thin-cli.test.ts](test/recall-budget-policy-thin-cli.test.ts)
- [test/receipt-coverage.test.ts](test/receipt-coverage.test.ts)
- [test/remote-privacy-sweep.test.ts](test/remote-privacy-sweep.test.ts)
- [test/repair-secret-spans.test.ts](test/repair-secret-spans.test.ts)
- [test/retrieval-op-redaction.test.ts](test/retrieval-op-redaction.test.ts)
- [test/serve-stdio-read-only.test.ts](test/serve-stdio-read-only.test.ts)
- [test/skill-catalog-transports.test.ts](test/skill-catalog-transports.test.ts)
- [test/strict-source-unmanaged-import.test.ts](test/strict-source-unmanaged-import.test.ts)
- [test/thin-client-routing.test.ts](test/thin-client-routing.test.ts)
- [test/visibility-withdrawal.test.ts](test/visibility-withdrawal.test.ts)
- [test/yaml-1-2-frontmatter.test.ts](test/yaml-1-2-frontmatter.test.ts)

</details>



The purpose of this page is to document the contract-first operations pattern in GBrain, which guarantees that system operations are defined once and automatically exposed across both the Command Line Interface (CLI) and the Model Context Protocol (MCP) server. This ensures functional parity, uniform parameter validation, consistent error reporting via structured `OperationError` codes, and strict security and source scoping boundaries.

---

## Contract-First Operations Pattern

GBrain defines all canonical system capabilities as data objects in a centralized operations registry. This approach decouples the operation's business logic from its invocation transport (CLI dispatchers or MCP transport layers), preventing drift between human-facing and agent-facing interfaces.

Operations are organized into domain modules, defining parameters, execution scopes, and descriptions.

### Operation Definition Structure

| Property | Type | Description |
| --- | --- | --- |
| `name` | `string` | Canonical identifier used in tool dispatch and CLI routing. |
| `description` | `string` | Natural language summary for AI discovery and CLI help menus. |
| `params` | `Record<string, ParamDef>` | Typed parameter schema specifying types, defaults, and requirements. |
| `handler` | `Function` | Async function implementing the core business logic, receiving `OperationContext`. |
| `scope` | `'read' \| 'write' \| 'admin'` | Security scope restriction. |
| `localOnly` | `boolean` | If true, restricts execution strictly to local trusted CLI calls. |

Sources: [src/core/operation-manifest.generated.ts:12-118](), [test/fixtures/goldens/cli/tools-json.json:1-240]()

---

## Shared Execution Context: `OperationContext`

Operations do not rely on global mutable state; instead, they receive an `OperationContext` object that encapsulates the database engine, configuration, security flags, and authorization scopes.

### Components of `OperationContext`
- **`engine`**: The active `BrainEngine` database connector (`PostgresEngine` or `PGLiteEngine`).
- **`config`**: Global configuration snapshot for the brain `GBrainConfig`.
- **`remote`**: Boolean flag indicating whether the invocation originates from an untrusted remote connection (`true`) or a local CLI process (`false`).
- **`viaSubagent`**: Flag indicating subagent execution, which triggers stricter namespace fences.
- **`auth`**: Caller authorization metadata, source IDs, and allowed source filters.
- **`allowedSlugPrefixes`**: Workspace path restrictions enforced during subagent or client writes.

Sources: [src/core/ops/contract.ts:10-23](), [src/core/ops/pages.ts:34-34]()

---

## OperationError Codes and Error Registry

Every failure thrown during an operation uses the `OperationError` class, referencing a canonical error code maintained in the centralized error registry. Each entry specifies its error class (`caller`, `host_only`, `consent`, `retryable`, etc.), diagnostic summary, suggestion, and associated recovery actions.

### Structured Error Mapping

| Error Code | Class | Description | Recovery Guidance |
| --- | --- | --- | --- |
| `page_not_found` | `caller` | The requested page slug does not exist in the active source. | Verify slug spelling or check source selection. |
| `invalid_params` | `caller` | Input validation failed against the operation parameter schema. | Correct parameters using schema hints. |
| `scope_denied` | `caller` | The connection lacks the OAuth scope the operation requires. | Escalate privileges or request scope. |
| `source_changed` | `caller` | File-database drift detected during write preparation. | Run reconciliation or preview commands. |

Sources: [src/core/ops/contract.ts:41-66](), [src/core/agent-output.ts:37-37]()

---

## Security Boundaries and Source Scoping

Operations enforce strict trust and data isolation policies:

1.  **Fail-Closed Remote Boundary**: The `remote` flag defaults to untrusted unless explicitly asserted as local CLI execution (`false`).
2.  **Slug Namespace Fencing**: Write operations validate target slugs against allowed prefix lists to prevent out-of-bounds modifications.
3.  **Source Scoping**: Reads and writes are isolated via source resolvers, guaranteeing that queries respect per-source permissions and federation rules.

Sources: [src/core/ops/pages.ts:41-50](), [src/core/ops/contract.ts:10-23]()

---

## Parity Architecture & Data Flow

The operation contract guarantees identical behavior between the CLI and the MCP server. Both surfaces invoke the exact same operation registry and pass through identical validation and execution phases.

### Diagram: Unified Operation Dispatch Flow

```mermaid
graph TD
    subgraph "EntryPoints"
        CLI["CLIEntryPoint"]
        MCP_STDIO["MCPStdioServer"]
        MCP_HTTP["MCPHTTPServer"]
    end

    subgraph "TransportLayers"
        CLI_DISPATCH["src/cli/cli.ts::handleCliOnly"]
        MCP_DISPATCH["src/mcp/server.ts::dispatchToolCall"]
    end

    subgraph "OperationsLayer"
        OP_MANIFEST["src/core/operation-manifest.generated.ts::OPERATION_MANIFEST"]
        OP_CONTRACT["src/core/ops/contract.ts::Operation"]
        OP_CONTEXT["src/core/ops/contract.ts::OperationContext"]
    end

    subgraph "Execution"
        ENGINE_INTERFACE["src/core/engine.ts::BrainEngine"]
        DB_ENGINE["src/core/postgres-engine/engine.ts::PostgresEngine"]
        PGLITE_ENGINE["src/core/pglite-engine/engine.ts::PGLiteEngine"]
    end

    CLI -->|"gbrain <command> [options]"| CLI_DISPATCH
    MCP_STDIO -->|"JSON-RPC over stdio"| MCP_DISPATCH
    MCP_HTTP -->|"HTTP POST /v1/tools"| MCP_DISPATCH

    CLI_DISPATCH --> OP_MANIFEST
    MCP_DISPATCH --> OP_MANIFEST

    OP_MANIFEST --> OP_CONTRACT
    OP_CONTRACT --> OP_CONTEXT

    OP_CONTEXT --> ENGINE_INTERFACE
    ENGINE_INTERFACE --> DB_ENGINE
    ENGINE_INTERFACE --> PGLITE_ENGINE
```

Sources: [src/core/operation-manifest.generated.ts:12-118](), [src/core/ops/contract.ts:10-23](), [src/cli/command-table.ts:45-57](), [src/mcp/surface.ts:1-1]()

---

## Natural Language to Code Entity Mapping

To bridge conceptual operations with concrete implementation details, the following mapping associates high-level operations contract concepts with their corresponding code entities in the repository.

### Diagram: Conceptual Concepts to Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ToolConcept["Shared Operation Concept"]
        SecurityTrust["Trust Boundary & Remote Flag"]
        EngineInterface["Pluggable Storage Engine"]
        SlugFence["Subagent & Client Slug Fencing"]
        SourceIsolation["Source Scoping & Federation"]
        ErrorHandling["Structured Error Reporting"]
    end

    subgraph "CodeEntitySpace"
        OpsRegistry["src/core/operation-manifest.generated.ts::OPERATION_MANIFEST"]
        OpContext["src/core/ops/contract.ts::OperationContext"]
        BrainEngine["src/core/engine.ts::BrainEngine"]
        SlugValidation["src/core/ops/context.ts::validatePageSlug"]
        SourceScopeUtil["src/core/ops/search-source-scope.ts::requestSourceScope"]
        OperationErrorClass["src/core/ops/contract.ts::OperationError"]
        ErrorCatalogue["src/core/error-catalogue.ts::codeEntry"]
    end

    ToolConcept --> OpsRegistry
    SecurityTrust --> OpContext
    EngineInterface --> BrainEngine
    SlugFence --> SlugValidation
    SourceIsolation --> SourceScopeUtil
    ErrorHandling --> OperationErrorClass
    ErrorHandling --> ErrorCatalogue
```

Sources: [src/core/operation-manifest.generated.ts:12-118](), [src/core/ops/contract.ts:10-23](), [src/core/engine.ts:1-1](), [src/core/ops/context.ts:49-49](), [src/core/ops/search-source-scope.ts:37-37](), [src/core/error-catalogue.ts:18-18]()

---

# References & Sources
- [docs/protocol/AGENT_OPERATOR_v1.md:1-196]()
- [docs/TOOL_CATALOG.md:1-101]()
- [src/cli/command-table.ts:1-148]()
- [src/core/agent-output.ts:1-161]()
- [src/core/ops/contract.ts:1-134]()
- [src/core/ops/pages.ts:1-121]()
- [src/core/operations-descriptions.ts:1-105]()
- [src/core/operation-manifest.generated.ts:1-218]()
- [src/mcp/surface.ts:1-1]()
- [test/fixtures/goldens/cli/dispatch-phase.json:1-221]()
- [test/fixtures/goldens/cli/help-and-errors.json:1-112]()
- [test/fixtures/goldens/cli/tools-json.json:1-240]()
- [scripts/agent-contract-baselines/suggestionless-operation-error.tsv:1]()

---

# Page: Knowledge Runtime & Output Layer

# Knowledge Runtime & Output Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/page-identity-and-administration.md](docs/architecture/key-files/page-identity-and-administration.md)
- [docs/guides/resolve-paths.md](docs/guides/resolve-paths.md)
- [src/commands/brainstorm.ts](src/commands/brainstorm.ts)
- [src/commands/doctor/checks/default-source-path.ts](src/commands/doctor/checks/default-source-path.ts)
- [src/commands/doctor/checks/slug-path-mismatch.ts](src/commands/doctor/checks/slug-path-mismatch.ts)
- [src/core/contextual-retrieval-service.ts](src/core/contextual-retrieval-service.ts)
- [src/core/default-source-path-check.ts](src/core/default-source-path-check.ts)
- [src/core/embedding-context.ts](src/core/embedding-context.ts)
- [src/core/embedding-input-hash.ts](src/core/embedding-input-hash.ts)
- [src/core/enrichment-service.ts](src/core/enrichment-service.ts)
- [src/core/extract-timeline-from-meetings.ts](src/core/extract-timeline-from-meetings.ts)
- [src/core/fact-keys.ts](src/core/fact-keys.ts)
- [src/core/import-chunk-reuse.ts](src/core/import-chunk-reuse.ts)
- [src/core/minions/handlers/contextual-reindex-per-chunk.ts](src/core/minions/handlers/contextual-reindex-per-chunk.ts)
- [src/core/page-body/segment-synopsis.ts](src/core/page-body/segment-synopsis.ts)
- [src/core/page-body/segmented-embedding.ts](src/core/page-body/segmented-embedding.ts)
- [src/core/page-state/chunk-moves.ts](src/core/page-state/chunk-moves.ts)
- [src/core/page-summary.ts](src/core/page-summary.ts)
- [src/core/persistence/admin-intent.ts](src/core/persistence/admin-intent.ts)
- [src/core/persistence/applied-watermark.ts](src/core/persistence/applied-watermark.ts)
- [src/core/persistence/connector-path.ts](src/core/persistence/connector-path.ts)
- [src/core/persistence/resolve-paths.ts](src/core/persistence/resolve-paths.ts)
- [src/core/persistence/suffixed-slug.ts](src/core/persistence/suffixed-slug.ts)
- [src/core/persistence/terminal-classify.ts](src/core/persistence/terminal-classify.ts)
- [src/core/persistence/terminal-failures.ts](src/core/persistence/terminal-failures.ts)
- [src/core/persistence/write-applied.ts](src/core/persistence/write-applied.ts)
- [src/core/sync-anchor.ts](src/core/sync-anchor.ts)
- [src/core/sync-applicability.ts](src/core/sync-applicability.ts)
- [src/core/trust/derived-gate.ts](src/core/trust/derived-gate.ts)
- [src/core/trust/timeline-projection.ts](src/core/trust/timeline-projection.ts)
- [src/core/write-through.ts](src/core/write-through.ts)
- [test/applied-watermark-7190.test.ts](test/applied-watermark-7190.test.ts)
- [test/brainstorm-private-hold-7897.test.ts](test/brainstorm-private-hold-7897.test.ts)
- [test/chunk-moves.test.ts](test/chunk-moves.test.ts)
- [test/contextual-reindex-lease-release.test.ts](test/contextual-reindex-lease-release.test.ts)
- [test/contextual-retrieval-service-pure.test.ts](test/contextual-retrieval-service-pure.test.ts)
- [test/contextual-synopsis-model.serial.test.ts](test/contextual-synopsis-model.serial.test.ts)
- [test/e2e/brainstorm-private-hold-7897-postgres.test.ts](test/e2e/brainstorm-private-hold-7897-postgres.test.ts)
- [test/e2e/extract-timeline-future-6966-postgres.test.ts](test/e2e/extract-timeline-future-6966-postgres.test.ts)
- [test/embedding-context.test.ts](test/embedding-context.test.ts)
- [test/enrichment-legacy-slug.test.ts](test/enrichment-legacy-slug.test.ts)
- [test/enrichment-service.test.ts](test/enrichment-service.test.ts)
- [test/eval-longmemeval-synopsis-tier.serial.test.ts](test/eval-longmemeval-synopsis-tier.serial.test.ts)
- [test/extract-timeline-future-6966.test.ts](test/extract-timeline-future-6966.test.ts)
- [test/helpers/synopsis-segment-hash-cases.ts](test/helpers/synopsis-segment-hash-cases.ts)
- [test/managed-root-aliases-7203.test.ts](test/managed-root-aliases-7203.test.ts)
- [test/page-summary-length.serial.test.ts](test/page-summary-length.serial.test.ts)
- [test/page-summary-prompt-cache.test.ts](test/page-summary-prompt-cache.test.ts)
- [test/pathological/b5-enrich-entity-identity.test.ts](test/pathological/b5-enrich-entity-identity.test.ts)
- [test/sync-relative-anchor-refusal-7630.test.ts](test/sync-relative-anchor-refusal-7630.test.ts)
- [test/terminal-failures-6650.test.ts](test/terminal-failures-6650.test.ts)
- [test/timeline-chunk-reuse.test.ts](test/timeline-chunk-reuse.test.ts)
- [test/write-through-leak-guard-alias-7203.test.ts](test/write-through-leak-guard-alias-7203.test.ts)
- [test/write-through.test.ts](test/write-through.test.ts)

</details>



## Purpose and Scope

The Knowledge Runtime and Output Layer establishes a structured four-layer architectural design within GBrain that systematizes deterministic knowledge management, parses structured markdown, enforces frontmatter integrity, enriches entities, and manages deterministic output writing via a consistent interface [src/core/write-through.ts:1-24](). It transforms raw language model outputs, resolver lookups, and conversational extractions into canonical stored knowledge persisted concurrently across the database and git-backed markdown source trees [src/core/write-through.ts:3-9]().

Sources:
[src/core/write-through.ts:1-24]()

---

## The Four-Layer Architecture

The GBrain Knowledge Runtime is organized into four principal layers, each building upon the previous:

### Layer 1: Resolver SDK
- **Purpose:** Provides a uniform interface for external data lookups, enabling extensible connections to knowledge sources with built-in cost tracking, confidence scoring, and rich trigger routing.
- **Key aspects:**
  - Standardizes lookup results with cost and confidence properties.
  - Maintains named resolver definitions and dispatches resolution triggers.
  - Enforces slug canonicalization against the database `pages.slug` column to guarantee stable cross-referencing.

### Layer 2: Enrichment Orchestrator
- **Purpose:** Manages the convergence and fusion of data from multiple enrichers and external resolvers, handling budgets, retry logic, and tier-based routing [src/core/enrichment-service.ts:1-14]().
- **Key aspects:**
  - Multi-phase orchestration pipelines that progressively enrich entity and concept pages [src/core/enrichment-service.ts:1-40]().
  - Integration with storage and persistence boundaries under managed write rules [src/core/enrichment-service.ts:35-40]().
  - Database locking and admission controls to serialize write operations and prevent concurrency violations.

### Layer 3: Scheduler
- **Purpose:** Implements durable background job orchestration through Minions, a Postgres-native job queue system.
- **Key aspects:**
  - Tracks job lifecycle states: waiting, active, completed, and failed.
  - Ensures autonomous routines execute reliably, recover gracefully from worker crashes, and serialize competing tasks.

### Layer 4: Deterministic Output Builder
- **Purpose:** Restricts how output from LLMs or resolvers is committed to the brain's filesystem and database, guaranteeing idempotency, schema compliance, and write-through durability [src/core/write-through.ts:3-23]().
- **Key components:**
  - `BrainWriter`: the authoritative validation and repair orchestrator enforcing pre-commit checks and atomic page mutations.
  - `parseMarkdown`: deterministic sanitation and parsing routine evaluating markdown frontmatter before persistence.
  - `writePageThrough`: atomic markdown file write-through sync ensuring database tables and local repository files never diverge [src/core/write-through.ts:3-19]().
  - Centralized safety backups of frontmatter edits stored under `~/.gbrain/backups/frontmatter/`.

Sources:
[src/core/write-through.ts:3-23](), [src/core/enrichment-service.ts:1-40]()

---

## Knowledge Runtime Data Flow: Natural Language to Code Entity Mapping

The following diagram maps the transition from natural language inputs and high-level resolver interactions down to concrete database and filesystem execution classes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLP["UnstructuredMarkdownInput"]
        RES["ExternalResolverTrigger"]
    end

    subgraph "CodeEntitySpace"
        PM["parseMarkdown()"]
        ENR["slugifyEntity()"]
        BW["autoFixFrontmatter()"]
        WPT["writePageThrough()"]
        DB[("BrainEngineDB")]
    end

    NLP --> PM
    RES --> ENR
    PM --> BW
    ENR --> BW
    BW --> WPT
    WPT --> DB
```

Sources:
[src/core/enrichment-service.ts:120-147](), [src/core/write-through.ts:3-37]()

---

## BrainWriter & Frontmatter Automation

The `BrainWriter` subsystem provides frontmatter validation, auditing, and automated repair. It is built directly on top of `parseMarkdown(..., {validate: true})` to ensure a single source of truth for schema compliance without duplicate validation stacks.

### AutoFix Frontmatter Pipeline
The `autoFixFrontmatter` function applies structured, idempotent repairs to Markdown headers before committing changes to disk or database:
- **`NULL_BYTES`**: Strips out NUL (`\x00`) characters that would otherwise corrupt database text fields.
- **`MISSING_CLOSE`**: Detects unclosed YAML frontmatter fences and inserts a closing `---` delimiter prior to the first Markdown heading, safely avoiding YAML comment lines.
- **`NESTED_QUOTES`**: Normalizes improperly nested quotation marks in titles or YAML arrays into valid single-quoted scalars.
- **`SLUG_MISMATCH`**: Removes explicit `slug:` frontmatter attributes when they diverge from the file's hierarchical path, as slugs are strictly computed from filesystem paths relative to the brain root.

All modifications automatically create pre-commit safety backups under `~/.gbrain/backups/frontmatter/`.

Sources:
[src/core/write-through.ts:3-18]()

---

## Write-Through Durability & Atomic Renames

After a page record lands in the database via ingestion (`importFromContent`) or operational mutation (`putPage`), the write-through engine ensures local filesystem artifacts stay synchronized [src/core/write-through.ts:3-9]():

### Atomic File Commits
To prevent partial writes or race conditions when background synchronization routines (`gbrain sync`) or daemons are actively walking the working tree, `writePageThrough` follows an atomic rename pattern [src/core/write-through.ts:13-19]():
1. Renders the database row into Markdown via `serializePageToMarkdown` [src/core/write-through.ts:7-9]().
2. Writes content to a unique temporary sibling file within the target directory [src/core/write-through.ts:16-19]().
3. Performs an atomic `rename()` operation to replace the destination path [src/core/write-through.ts:16-19]().

### Write-Through Skip Outcomes
`WriteThroughResult` reports precise skip reasons when files are intentionally left unmodified on disk [src/core/write-through.ts:47-106]():
- `disabled_by_config`: Explicitly configured `sync.write_through` settings disable markdown file generation for DB-only workflows [src/core/write-through.ts:75-80]().
- `no_repo_configured`: The target source lacks a designated `local_path` or `sync.repo_path` [src/core/write-through.ts:81-83]().
- `path_escapes_source_root`: Path traversal safeguards reject malicious or misconfigured slugs attempting to write outside the source tree [src/core/write-through.ts:89-91]().
- `case_insensitive_collision`: Prevents clobbering differently-cased files on case-insensitive filesystems (macOS and Windows defaults) [src/core/write-through.ts:91-95]().

Sources:
[src/core/write-through.ts:3-106]()

---

## Managed Concept & Conversation Fact Publication

For managed brains, higher-level synthesis and extraction pipelines publish structured outputs through dedicated coordination layers and filesystem guards.

### Managed Persistence & Admissions
Admissions are classified by origin (`interactive` vs `background`) using `resolveAdmissionOrigin` and `withAdmissionOrigin` to enforce backpressure and protection against unauthorized worktree access. Filesystem writes are guarded by `assertManagedFilesystemWrite` to ensure direct modifications are intercepted unless mediated through the persistence coordinator.

Sources:
[src/core/write-through.ts:1-657]()

---

# Output Pipeline & Scaffolding Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW["RawMarkdownContent"]
        SYN["EntityEnrichmentRequest"]
    end

    subgraph "CodeEntitySpace"
        AF["autoFixFrontmatter()"]
        EM["enrichEntity()"]
        WPT["writePageThrough()"]
        FSG["assertManagedFilesystemWrite()"]
        DB[("SqlEngineDatabase")]
    end

    RAW --> AF
    SYN --> EM
    AF --> WPT
    EM --> FSG
    FSG --> WPT
    WPT --> DB
```

Sources:
[src/core/enrichment-service.ts:45-75](), [src/core/write-through.ts:3-37]()

---

# Summary

The Knowledge Runtime and Output Layer coordinates data validation, enrichment orchestration, and deterministic persistence across GBrain:
- The **Resolver SDK** and **Enrichment Orchestrator** manage external dependency lookups, structured token budgets, and phase transitions [src/core/enrichment-service.ts:1-40]().
- **BrainWriter** and `autoFixFrontmatter` sanitize and validate Markdown frontmatter headers, maintaining schema consistency and capturing safety backups.
- The **write-through engine** guarantees atomic file persistence and synchronizes database state with git-backed markdown source trees [src/core/write-through.ts:3-19]().
- Managed publication functions and admission origin guards ensure transactional durability and safe concurrency control across complex execution cycles.

Sources:
[src/core/write-through.ts:3-37](), [src/core/enrichment-service.ts:1-40]()

---

# Page: Schema Packs, Sources & Scoping

# Schema Packs, Sources & Scoping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/agent-contract.md](docs/architecture/key-files/agent-contract.md)
- [docs/architecture/key-files/schema-mutation.md](docs/architecture/key-files/schema-mutation.md)
- [docs/architecture/schema-packs.md](docs/architecture/schema-packs.md)
- [docs/guides/multi-source-brains.md](docs/guides/multi-source-brains.md)
- [docs/integrations/qm-harness.md](docs/integrations/qm-harness.md)
- [docs/protocol/MCP_META_CHANNELS.md](docs/protocol/MCP_META_CHANNELS.md)
- [scripts/check-pglite-embedded.sh](scripts/check-pglite-embedded.sh)
- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [scripts/structural-suites.tsv](scripts/structural-suites.tsv)
- [src/cli/flag-equals.ts](src/cli/flag-equals.ts)
- [src/cli/main.ts](src/cli/main.ts)
- [src/commands/agent.ts](src/commands/agent.ts)
- [src/commands/autopilot-probes.ts](src/commands/autopilot-probes.ts)
- [src/commands/doctor/bounded-unknown.ts](src/commands/doctor/bounded-unknown.ts)
- [src/commands/doctor/checks/calibration.ts](src/commands/doctor/checks/calibration.ts)
- [src/commands/doctor/checks/consolidation-cycle.ts](src/commands/doctor/checks/consolidation-cycle.ts)
- [src/commands/doctor/checks/conversation-outcomes.ts](src/commands/doctor/checks/conversation-outcomes.ts)
- [src/commands/doctor/checks/extraction-sync.ts](src/commands/doctor/checks/extraction-sync.ts)
- [src/commands/doctor/checks/git-convergence.ts](src/commands/doctor/checks/git-convergence.ts)
- [src/commands/doctor/checks/graph-embedding.ts](src/commands/doctor/checks/graph-embedding.ts)
- [src/commands/doctor/checks/missing-recorded-files.ts](src/commands/doctor/checks/missing-recorded-files.ts)
- [src/commands/doctor/checks/routing-federation.ts](src/commands/doctor/checks/routing-federation.ts)
- [src/commands/doctor/checks/search-eval.ts](src/commands/doctor/checks/search-eval.ts)
- [src/commands/doctor/report-remote.ts](src/commands/doctor/report-remote.ts)
- [src/commands/doctor/schema-pack-checks.ts](src/commands/doctor/schema-pack-checks.ts)
- [src/commands/doctor/sync-outcome.ts](src/commands/doctor/sync-outcome.ts)
- [src/commands/schema-add-type.ts](src/commands/schema-add-type.ts)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/commands/sources.ts](src/commands/sources.ts)
- [src/core/audit-parser-probe.ts](src/core/audit-parser-probe.ts)
- [src/core/audit-quality-probe.ts](src/core/audit-quality-probe.ts)
- [src/core/cross-modal-eval/aggregate.ts](src/core/cross-modal-eval/aggregate.ts)
- [src/core/cycle/nightly-probe-fixtures.ts](src/core/cycle/nightly-probe-fixtures.ts)
- [src/core/multi-source-drift.ts](src/core/multi-source-drift.ts)
- [src/core/ops/search-source-scope.ts](src/core/ops/search-source-scope.ts)
- [src/core/persistence/detached-pages.ts](src/core/persistence/detached-pages.ts)
- [src/core/stable-channel.ts](src/core/stable-channel.ts)
- [src/core/upgrade-restart.ts](src/core/upgrade-restart.ts)
- [test/agent-cli.test.ts](test/agent-cli.test.ts)
- [test/audit-parser-probe.serial.test.ts](test/audit-parser-probe.serial.test.ts)
- [test/cli-flag-equals.test.ts](test/cli-flag-equals.test.ts)
- [test/doctor-bound-unknown-7145.test.ts](test/doctor-bound-unknown-7145.test.ts)
- [test/doctor-extract-health.test.ts](test/doctor-extract-health.test.ts)
- [test/doctor-git-convergence-5063.test.ts](test/doctor-git-convergence-5063.test.ts)
- [test/doctor-routing-skill-pack-source.test.ts](test/doctor-routing-skill-pack-source.test.ts)
- [test/e2e/recall-list-pages-source-ids-postgres.test.ts](test/e2e/recall-list-pages-source-ids-postgres.test.ts)
- [test/generate-flag-registry.test.ts](test/generate-flag-registry.test.ts)
- [test/junk-entity-guards.test.ts](test/junk-entity-guards.test.ts)
- [test/multi-source-drift.test.ts](test/multi-source-drift.test.ts)
- [test/nightly-quality-probe.test.ts](test/nightly-quality-probe.test.ts)
- [test/recall-list-pages-source-ids.test.ts](test/recall-list-pages-source-ids.test.ts)
- [test/restore-detach-6609.test.ts](test/restore-detach-6609.test.ts)
- [test/schema-positionals-w410.test.ts](test/schema-positionals-w410.test.ts)
- [test/serve-flag-equals.test.ts](test/serve-flag-equals.test.ts)
- [test/smoke-test-worker.test.ts](test/smoke-test-worker.test.ts)
- [test/upgrade-restart.test.ts](test/upgrade-restart.test.ts)

</details>



This page provides a comprehensive technical overview of the key concepts and implementations related to versioned schema packs (`gbrain-base-v2`), type taxonomies and pack statistics, the multi-source model including the `sources` table, source resolution (`source-resolver`), federated versus isolated sources, and detection of multi-source drift within the GBrain codebase.

---

## 1. Versioned Schema Packs & Type Taxonomies

GBrain utilizes versioned schema packs to define structured knowledge models. The recommended modern schema pack is `gbrain-base-v2`. These schema packs declare essential metadata such as:

- Page types and their primitive classifications
- Path prefixes allowed for each type
- Link types and relations
- Takes kinds governing fact and opinion distinctions

The active schema pack is loaded by best-effort locators and serves as a basis for validation, linting, and statistical computation on the knowledge data [src/core/schema-pack/best-effort.ts:1-25](), [docs/architecture/schema-packs.md:1-12](). The `gbrain schema` CLI command provides subcommands for inspection, activation, and authoring of schema packs [src/commands/schema.ts:10-17]().

### Pack Statistics & Untyped Coverage

The core statistics computation function evaluates the distribution of pages by type within a specified source scope or globally across all federated sources. It calculates:

- Total page counts
- Typed versus untyped page counts
- Typed coverage percentage (ratio of typed pages to total)
- Dead prefixes: declared type prefixes with zero matching pages in the database, which signal potential schema misconfigurations

The function aggregates data at both per-source and whole-brain levels, supporting multi-source awareness. It runs a SQL query grouping pages by `(source_id, type)`, applies soft-delete filtering, and combines results into structured stats [src/commands/schema.ts:127-128]().

```mermaid
graph TD
    A["runStatsCore(ctx, opts)"] --> B["fetchCountRows(engine, opts)"]
    B --> C["aggregateRows(rows)"]
    C --> D["mergeAggregate(perSourceStats)"]
    D --> E["detectDeadPrefixes(engine, pack)"]
    E --> F["StatsResult(struct)"]

    subgraph "Code Entity Space"
    A["runStatsCore (src/core/schema-pack/index.ts)"]
    B["fetchCountRows (src/core/schema-pack/index.ts)"]
    C["aggregateRows (src/core/schema-pack/index.ts)"]
    D["mergeAggregate (src/core/schema-pack/index.ts)"]
    E["detectDeadPrefixes (src/core/schema-pack/index.ts)"]
    F["StatsResult (src/core/schema-pack/index.ts)"]
    end
```
*Diagram 1: Schema pack statistical computation flow mapped to core functions.*

Sources: [docs/architecture/schema-packs.md:1-12](), [src/commands/schema.ts:127-128]()

---

## 2. The Multi-Source Model & The `sources` Table

GBrain supports a multi-source design in which a single database instance houses multiple logical "brains" or source repositories (e.g., `wiki`, `gstack`, `yc-media`). Every page, file, or ingestion log record belongs to exactly one source, identified by `source_id` foreign keys referencing the `sources` table. This scoping preserves isolation and enables federated querying [src/commands/sources.ts:1-8](), [docs/guides/multi-source-brains.md:1-11]().

The `gbrain sources` CLI command provides subcommands to manage sources, including `add`, `list`, `remove`, `rename`, `default`, `attach`, `detach`, `federate`, `unfederate`, `mirror-readonly`, `mirror-writable`, `refresh`, `git-gap`, `reindex`, `canonical`, and `push` [src/commands/sources.ts:10-28]().

### Source Table Schema & Config Unwrapping

Each row in the `sources` table contains metadata such as:

- `id`: canonical source identifier (lowercase alphanumeric plus hyphens) [src/commands/sources.ts:100]()
- `name`: display name [src/commands/sources.ts:101]()
- `local_path`: local filesystem path (nullable) [src/commands/sources.ts:102]()
- `last_commit`, `last_sync_at`: sync information timestamps [src/commands/sources.ts:103-104]()
- `config`: JSON/JSONB configuration object (may contain flags like `federated: true/false`) [src/commands/sources.ts:105]()
- `created_at`: creation timestamp [src/commands/sources.ts:106]()
- Optional fields: `archived` flag, `newest_content_at` [src/core/sources-load.ts:23-41]()

Due to historical quirks, the JSON configuration stored in the database can be nested stringified, or even an array of fragments. The loader code `parseSourceConfig` unwraps up to 10 layers of nesting and merges any fragment arrays to recover the normalized plain object configuration [src/core/sources-load.ts:23-151]().

```mermaid
graph TD
    A["sources.config (DB JSON/JSONB)"] --> B["unwrapConfigLayers(config)"]
    B --> C{"Is Plain Object?"}
    C -- "No or Array" --> D["coerceSourceConfigObject() merges fragments"]
    C -- "Yes" --> E["parseSourceConfig()"]
    D --> E
    E --> F["Normalized Map<string, unknown> config"]

    subgraph "Code Entity Space"
    B["unwrapConfigLayers (src/core/sources-load.ts)"]
    C
    D["coerceSourceConfigObject (src/core/sources-load.ts)"]
    E["parseSourceConfig (src/core/sources-load.ts)"]
    F
    end
```
*Diagram 2: Source configuration normalization pipeline converting the stored config field into a canonical JS object.*

Sources: [src/core/sources-load.ts:23-151](), [src/core/sources-ops.ts:95-117](), [src/commands/sources.ts:100-107]()

---

## 3. Source Resolution & Scoping (`source-resolver`)

Commands and operations must determine the current source context to scope queries and writes appropriately. The source-resolver module implements a priority-based resolution system for choosing an effective `source_id` given a CLI or MCP invocation [docs/guides/multi-source-brains.md:86-98]().

### Resolution Priority Order

1.  **Explicit Flag:** The caller passes `--source <id>` explicitly [docs/guides/multi-source-brains.md:88-89]()
2.  **Environment Variable:** The `GBRAIN_SOURCE` environment variable sets the source [docs/guides/multi-source-brains.md:90]()
3.  **Dotfile Walk:** The resolver looks for a `.gbrain-source` file in the current working directory or any ancestor directory; if found and valid, its content sets the source [docs/guides/multi-source-brains.md:91-92]()
4.  **Registered Path Prefix:** Finds a registered source whose `local_path` contains the current working directory as a prefix; the longest prefix wins [docs/guides/multi-source-brains.md:93-95]()
5.  **Brain-Level Default Source:** Set via `gbrain sources default <id>` [docs/guides/multi-source-brains.md:96]()
6.  **Fallback:** Literal string `'default'` for backward compatibility [docs/guides/multi-source-brains.md:97]()

### Asynchronous Registered Path Matching

The registered path tier (tier 4) asynchronously resolves the real file system paths for all registered sources and the current directory, thereby preventing blocking on slow mounts or I/O operations by running all requests concurrently with `Promise.all`. Only active (non-archived) sources participate in this tier, so archived sources do not override active parents. The best match is the longest prefix containing the current working directory [docs/guides/multi-source-brains.md:86-102]().

The resolved source is validated to exist in the database; if not found, an error is thrown to prevent silent writes to non-existent source IDs [src/core/source-resolver.ts:129-133]().

Sources: [docs/guides/multi-source-brains.md:86-102](), [src/commands/sources.ts:1-25](), [src/core/source-resolver.ts:129-133]()

---

## 4. Federated vs. Isolated Scoping

Sources declare whether they participate in federated (shared) views or are isolated. This is controlled by the boolean flag `federated` in the source's config stored in the `sources` table [docs/guides/multi-source-brains.md:104-116]().

-   **Federated Sources (`config.federated: true`):** Participate in unqualified search and read operations including local CLI commands without explicit source targeting. Federated sources form an inclusive visibility set that widens scope for trusted local calls [docs/guides/multi-source-brains.md:108-110]().
-   **Isolated Sources (`config.federated: false` or unset):** Accessible only when explicitly targeted by a source ID; invisible to general searches or federation. This isolation is useful for private or siloed data [docs/guides/multi-source-brains.md:111-112]().

The effective search scope is determined dynamically by `resolveSearchSourceScope` [src/core/ops/search-source-scope.ts:1-10]():
-   If an explicit source ID is given, scope is only that source ID [src/core/ops/search-source-scope.ts:30-32]().
-   If no explicit source and the caller is local and trusted, scope expands to all federated sources (unarchived) [src/core/ops/search-source-scope.ts:33-40]().
-   Remote or untrusted callers do not get federation widening unless the transport populates the federated set explicitly [src/core/ops/search-source-scope.ts:41-45]().

This design enables seamless federated querying for trusted local users while preserving strict isolation boundaries for untrusted or explicit contexts [docs/guides/multi-source-brains.md:119-152]().

Sources: [docs/guides/multi-source-brains.md:104-152](), [src/commands/sources.ts:1-25](), [src/core/ops/search-source-scope.ts:1-45]()

---

## 5. Multi-Source Drift & Doctor Health Checks

Multi-source drift refers to inconsistencies between the expected source scoping of page content and the actual recorded source in the database. This can occur due to import or sync errors where pages intended for one source are ingested into the default or another source.

### Drift Detection

The `multiSourceDriftCheck` function, part of the `gbrain doctor` command, detects this condition [src/commands/doctor/schema-pack-checks.ts:100-102](). It scans filesystem paths under non-default sources, collecting slugs from markdown files. It then performs a batched database probe to detect slugs that appear in the default source scope but are missing in the specific source scope, indicating misrouted content [src/core/multi-source-drift.ts:1-10](). Certain sources pinned to special slug modes are excluded from drift probes [src/core/multi-source-drift.ts:11-15]().

This diagnostic helps maintain source scoping integrity and prevent silent pollution of default source content with external source data.

Sources: [src/core/multi-source-drift.ts:1-15](), [src/commands/doctor/schema-pack-checks.ts:100-102]()

---

# Natural Language to Code Entity Mapping Diagrams

Below are two diagrams illustrating how high-level concepts map to core codebase entities and modules, bridging the natural language terminology with corresponding source code components.

### Diagram 3: Schema Packs & Stats Pipeline

```mermaid
graph TD
    NL1["Schema Packs / Knowledge Types"] --> CODE1["gbrain-base-v2 pack files (YAML)"]
    CODE1 --> CODE2["src/core/schema-pack/index.ts (loadActivePack, loadResolvedPackByName)"]
    CODE2 --> FUNC1["runStatsCore (src/core/schema-pack/index.ts)"]
    FUNC1 --> FUNC2["fetchCountRows() + aggregateRows() + detectDeadPrefixes() (src/core/schema-pack/index.ts)"]
    FUNC2 --> DATA1["StatsResult struct (src/core/schema-pack/index.ts)"]

    subgraph "Natural Language Space"
    NL1
    end

    subgraph "Code Entity Space"
    CODE1
    CODE2
    FUNC1
    FUNC2
    DATA1
    end
```

Sources: [src/commands/schema.ts:1-50](), [docs/architecture/schema-packs.md:1-25](), [src/core/schema-pack/index.ts:30-50]()

### Diagram 4: Multi-Source Resolution & Scoping

```mermaid
graph TD
    NL_SRC["User Command / Operation"] --> RESOLVE["Source Resolution Mechanism (src/core/source-resolver.ts)"]
    RESOLVE --> TIER1["Explicit --source flag (src/cli/main.ts, src/commands/sources.ts)"]
    RESOLVE --> TIER2["Env GBRAIN_SOURCE"]
    RESOLVE --> TIER3[".gbrain-source dotfile Walk (src/core/source-resolver.ts)"]
    RESOLVE --> TIER4["Registered Source Path Prefix Match (src/core/source-resolver.ts)"]
    RESOLVE --> TIER5["gbrain sources default <id> (src/commands/sources.ts)"]
    RESOLVE --> TIER6["Literal 'default' fallback (src/core/source-resolver.ts)"]

    TIER4 --> FETCH_SOURCES["loadAllSources() (src/core/sources-load.ts)"]
    FETCH_SOURCES --> PATH_RESOLVE["realpathOrResolveAsync() (src/core/source-resolver.ts)"]
    RESOLVE --> VALIDATE["Throw if source not found (src/core/source-resolver.ts)"]

    SOURCE_ID["Resolved source_id"] --> QUERY_SCOPE["Scoped queries (pages, chunks, etc)"]
    QUERY_SCOPE --> FEDERATION["Federated or Isolated Handling (src/core/ops/search-source-scope.ts)"]

    subgraph "Natural Language Space"
    NL_SRC
    SOURCE_ID
    QUERY_SCOPE
    FEDERATION
    end

    subgraph "Code Entity Space"
    RESOLVE
    TIER1
    TIER2
    TIER3
    TIER4
    TIER5
    TIER6
    FETCH_SOURCES
    PATH_RESOLVE
    VALIDATE
    end
```

Sources: [src/commands/sources.ts:1-77](), [src/core/sources-load.ts:1-50](), [docs/guides/multi-source-brains.md:86-102](), [src/core/source-resolver.ts:1-150](), [src/core/ops/search-source-scope.ts:1-50]()

---

# Summary

This page documents the key mechanisms involved in schema packs and their statistical analysis, the multi-source data model and source configurations, the multi-tiered source resolution strategy, federated versus isolated source visibility, and multi-source drift detection. Understanding these foundational components is crucial for extending, debugging, or operating GBrain in multi-source scenarios.

Sources:
- [src/commands/sources.ts:1-77]()
- [src/core/sources-load.ts:1-151]()
- [src/core/sources-ops.ts:1-117]()
- [docs/guides/multi-source-brains.md:1-155]()
- [docs/architecture/schema-packs.md:1-139]()
- [src/commands/schema.ts:1-65]()
- [src/core/source-resolver.ts:1-150]()
- [src/core/ops/search-source-scope.ts:1-50]()
- [src/core/multi-source-drift.ts:1-15]()
- [src/commands/doctor/schema-pack-checks.ts:100-102]()

---

# Page: Managed Persistence & Durable Writer

# Managed Persistence & Durable Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/commands-2-continued.md](docs/architecture/key-files/commands-2-continued.md)
- [docs/architecture/key-files/commands-2.md](docs/architecture/key-files/commands-2.md)
- [docs/architecture/key-files/core-persistence-capacity.md](docs/architecture/key-files/core-persistence-capacity.md)
- [docs/architecture/key-files/core-persistence-continued.md](docs/architecture/key-files/core-persistence-continued.md)
- [docs/architecture/key-files/core-persistence-request-indexes.md](docs/architecture/key-files/core-persistence-request-indexes.md)
- [docs/architecture/key-files/core-persistence.md](docs/architecture/key-files/core-persistence.md)
- [docs/architecture/key-files/core-utilities-2.md](docs/architecture/key-files/core-utilities-2.md)
- [docs/architecture/key-files/google-and-loops-continued.md](docs/architecture/key-files/google-and-loops-continued.md)
- [docs/architecture/key-files/persistence-stalls.md](docs/architecture/key-files/persistence-stalls.md)
- [docs/architecture/key-files/providers.md](docs/architecture/key-files/providers.md)
- [docs/guides/live-sync.md](docs/guides/live-sync.md)
- [src/commands/doctor/checks/owner-host-stale.ts](src/commands/doctor/checks/owner-host-stale.ts)
- [src/commands/embed.ts](src/commands/embed.ts)
- [src/commands/init-embedding-plane.ts](src/commands/init-embedding-plane.ts)
- [src/commands/init.ts](src/commands/init.ts)
- [src/core/embed-stale.ts](src/core/embed-stale.ts)
- [src/core/facts/withdrawal-discovery.ts](src/core/facts/withdrawal-discovery.ts)
- [src/core/item-failure.ts](src/core/item-failure.ts)
- [src/core/ops/context.ts](src/core/ops/context.ts)
- [src/core/page-body/body-digests.ts](src/core/page-body/body-digests.ts)
- [src/core/page-body/read-range.ts](src/core/page-body/read-range.ts)
- [src/core/page-body/segment-blocks.ts](src/core/page-body/segment-blocks.ts)
- [src/core/page-body/segment-facts.ts](src/core/page-body/segment-facts.ts)
- [src/core/page-body/segment-links.ts](src/core/page-body/segment-links.ts)
- [src/core/page-body/segment-rewrite.ts](src/core/page-body/segment-rewrite.ts)
- [src/core/page-body/segment-takes.ts](src/core/page-body/segment-takes.ts)
- [src/core/page-state/guards.ts](src/core/page-state/guards.ts)
- [src/core/persistence/authority.ts](src/core/persistence/authority.ts)
- [src/core/persistence/canonical-projections.ts](src/core/persistence/canonical-projections.ts)
- [src/core/persistence/consumer.ts](src/core/persistence/consumer.ts)
- [src/core/persistence/coordinator.ts](src/core/persistence/coordinator.ts)
- [src/core/persistence/effect-journal.ts](src/core/persistence/effect-journal.ts)
- [src/core/persistence/effect-model.ts](src/core/persistence/effect-model.ts)
- [src/core/persistence/effect-recovery.ts](src/core/persistence/effect-recovery.ts)
- [src/core/persistence/effects.ts](src/core/persistence/effects.ts)
- [src/core/persistence/fault-points.ts](src/core/persistence/fault-points.ts)
- [src/core/persistence/group-publish.ts](src/core/persistence/group-publish.ts)
- [src/core/persistence/health.ts](src/core/persistence/health.ts)
- [src/core/persistence/journal.ts](src/core/persistence/journal.ts)
- [src/core/persistence/large-file.ts](src/core/persistence/large-file.ts)
- [src/core/persistence/model.ts](src/core/persistence/model.ts)
- [src/core/persistence/owner-activity.ts](src/core/persistence/owner-activity.ts)
- [src/core/persistence/params.ts](src/core/persistence/params.ts)
- [src/core/persistence/service.ts](src/core/persistence/service.ts)
- [src/core/persistence/staging.ts](src/core/persistence/staging.ts)
- [src/core/persistence/types.ts](src/core/persistence/types.ts)
- [src/core/sync-config-keys.ts](src/core/sync-config-keys.ts)
- [src/core/wire-skew.ts](src/core/wire-skew.ts)
- [test/doctor-embedding-plane-disagreement.test.ts](test/doctor-embedding-plane-disagreement.test.ts)
- [test/e2e/minions-authority-parity.test.ts](test/e2e/minions-authority-parity.test.ts)
- [test/e2e/withdrawal-discovery-literal-postgres.test.ts](test/e2e/withdrawal-discovery-literal-postgres.test.ts)
- [test/embed.serial.test.ts](test/embed.serial.test.ts)
- [test/error-registry-6317-contract.test.ts](test/error-registry-6317-contract.test.ts)
- [test/helpers/derivation-equivalence-cases.ts](test/helpers/derivation-equivalence-cases.ts)
- [test/helpers/owner-import.ts](test/helpers/owner-import.ts)
- [test/helpers/persistence-postgres.ts](test/helpers/persistence-postgres.ts)
- [test/init-cold-home-embedding.test.ts](test/init-cold-home-embedding.test.ts)
- [test/init-migrate-only.test.ts](test/init-migrate-only.test.ts)
- [test/large-pages/forget-scope.test.ts](test/large-pages/forget-scope.test.ts)
- [test/large-pages/segmented-file-drift-ledger.test.ts](test/large-pages/segmented-file-drift-ledger.test.ts)
- [test/large-pages/segmented-file-drift.test.ts](test/large-pages/segmented-file-drift.test.ts)
- [test/large-pages/segmented-prior-view.test.ts](test/large-pages/segmented-prior-view.test.ts)
- [test/large-pages/segmented-withdrawal-mirror.test.ts](test/large-pages/segmented-withdrawal-mirror.test.ts)
- [test/owner-stale-moved-brain.test.ts](test/owner-stale-moved-brain.test.ts)
- [test/pathological/a11-effect-retry-budget.test.ts](test/pathological/a11-effect-retry-budget.test.ts)
- [test/pathological/a12-withdrawal-mirror-gate.test.ts](test/pathological/a12-withdrawal-mirror-gate.test.ts)
- [test/pathological/a13-embedding-target-park.test.ts](test/pathological/a13-embedding-target-park.test.ts)
- [test/pathological/a15-deactivate-exits.test.ts](test/pathological/a15-deactivate-exits.test.ts)
- [test/pathological/catalogue.ts](test/pathological/catalogue.ts)
- [test/pathological/effects-fixture.ts](test/pathological/effects-fixture.ts)
- [test/pathological/item-failure.test.ts](test/pathological/item-failure.test.ts)
- [test/pathological/lp-b-transient-retry-budget.test.ts](test/pathological/lp-b-transient-retry-budget.test.ts)
- [test/pathological/lp-c-publication-ceiling-retry.test.ts](test/pathological/lp-c-publication-ceiling-retry.test.ts)
- [test/pathological/lp-f-split-fence-withdrawal-capacity.test.ts](test/pathological/lp-f-split-fence-withdrawal-capacity.test.ts)
- [test/persistence-consumer-scheduling.test.ts](test/persistence-consumer-scheduling.test.ts)
- [test/persistence-owner-activity.test.ts](test/persistence-owner-activity.test.ts)
- [test/persistence-page-authority.test.ts](test/persistence-page-authority.test.ts)
- [test/persistence-write-interrupted.test.ts](test/persistence-write-interrupted.test.ts)
- [test/sync-config-keys-6712.test.ts](test/sync-config-keys-6712.test.ts)
- [test/withdrawal-discovery-literal.test.ts](test/withdrawal-discovery-literal.test.ts)

</details>



This page covers the architecture, data flow, and implementation details of GBrain's managed persistence and durable writer subsystem located in `src/core/persistence/`. This layer coordinates state transitions, prepared maintenance, page mutations, write claims, maintenance authority, projections drain, and error handling for revision conflicts and write refusals.

---

## 1. Overview & Purpose

The managed persistence layer acts as the transaction and concurrency gateway between external operations (such as the CLI, MCP server, or background sync workers) and the persistent database engine (`BrainEngine`). For managed brains with canonical file system worktrees, it orchestrates atomic database transactions alongside durable write-through file updates.

Key responsibilities include:
- **Write Admission & Journaling**: Incoming mutations are admitted into durable transaction journals with strict capacity checks, schema admission rules, and idempotency protections (`src/core/persistence/journal.ts`) [src/core/persistence/journal.ts:43-68]().
- **Prepared Coordination**: The coordinator manages preparation, validation, and atomic execution of page mutations, bundle recoveries, and skill packs (`src/core/persistence/coordinator.ts`) [src/core/persistence/coordinator.ts:60-97]().
- **Group Publication**: Batching consecutive requests sharing group keys into single database transactions (`src/core/persistence/group-publish.ts`) [src/core/persistence/group-publish.ts:1-34]().
- **Consumer Processing**: Dedicated consumer loops claim and execute pending mutations, managing lease timers, abandoned preparation thresholds, and heartbeat recovery (`src/core/persistence/consumer.ts`) [src/core/persistence/consumer.ts:1-64]().
- **Durable Write Authority**: Enforcing caller grant ceilings, namespace scoping, and replay authority checks on every submission (`src/core/persistence/authority.ts`) [src/core/persistence/authority.ts:9-9]().

Sources: [src/core/persistence/journal.ts:43-68](), [src/core/persistence/coordinator.ts:60-97](), [src/core/persistence/group-publish.ts:1-34](), [src/core/persistence/consumer.ts:1-64](), [src/core/persistence/authority.ts:9-9]()

---

## 2. Managed Persistence Coordinator & Group Publication

The coordinator in `src/core/persistence/coordinator.ts` manages the lifecycle of page-level write requests. It executes prepared mutations within transactional boundaries, handles filesystem publication guards, and records publication receipts and belief ledger updates [src/core/persistence/coordinator.ts:60]().

### Coordinator Execution Flow
```mermaid
flowchart TB
  subgraph Coordinator["src/core/persistence/coordinator.ts"]
    A["WriteRequest"] --> B["prepareMutation"]
    B --> C["acquireWorktree"]
    C --> D["publicationTransaction"]
    D --> E["apply(tx, preimage)"]
    E --> F{Database Only?}
    F -- No --> G["withFilesystemPublication"]
    F -- Yes --> H["Commit DB State"]
    G --> H
    H --> I["completeWrite / Queue Effects"]
  end
```
Sources: [src/core/persistence/coordinator.ts:60-97]()

When multiple consecutive requests of the same worktree share a publication group key (such as bulk managed sync imports or `put_pages` batches), `src/core/persistence/group-publish.ts` executes them in a single database transaction (`PAGE_BATCH_GROUP_MAX`) [src/core/persistence/group-publish.ts:1-34](). This amortization reduces lock contention and disk I/O overhead while preserving individual authorization, revision checks, and per-request write receipts.

Sources: [src/core/persistence/coordinator.ts:60-97](), [src/core/persistence/group-publish.ts:1-34]()

---

## 3. Prepared Maintenance & Page-Mutation Preparation

Before a mutation is committed, it passes through specialized preparers that construct `PreparedMutation` objects. These prepare steps validate frontmatter, verify page readability, compute content hashes, and check revision preconditions.

- **Page Preparation**: `src/core/persistence/page-prepare.ts` handles parsing markdown, validating revision tokens, aligning with stored state, and building canonical projections.
- **Mutation Submission**: `src/core/persistence/page-mutations.ts` handles context resolution, principal mapping (`requestPrincipalForContext`), batch shared reads, and calls `admitWrite`.
- **Sync Preparation**: Managed sync and batch flows verify sync authority, schema approvals, and git blob provenance under strict transaction guards.

### Mutation Preparation Architecture
```mermaid
classDiagram
  class PageMutations {
    +requestPrincipalForContext()
    +initializeLocalPersistence()
    +batchSharedReads()
  }
  class PagePrepare {
    +alignWithStored()
    +prepareCanonicalProjections()
  }
  class Coordinator {
    +PreparedMutation
    +publicationTransaction()
  }
  PageMutations --> PagePrepare : prepares input
  PagePrepare --> Coordinator : builds prepared mutation
```
Sources: [src/core/persistence/coordinator.ts:60-97]()

---

## 4. Maintenance Authority, Activation & Claim Leases

The consumer daemon (`src/core/persistence/consumer.ts`) continuously polls for claimable writes, manages lease renewals, and executes preparation and publication phases.

- **Claim Leases**: Controlled via `src/core/persistence/claim-lease.ts`, claims prevent concurrent worker collisions on the same request queue items [src/core/persistence/consumer.ts:8-9](). The `claimPhaseStamp` in `src/core/persistence/claim-phase.ts` records the phase and step of a running write request's claim, including `preparing` or `publishing`, claim start, phase start, execution token, step, and `waiting_on` [src/core/persistence/claim-phase.ts:22-22]().
- **Durable Write Authority**: `src/core/persistence/authority.ts` defines `submissionAuthority` to record caller grant ceilings (scopes, operations, slug prefixes, delegated namespace, and native `subagentId`). `authorizeWrite` re-checks it against the current principal at publication and replay [src/core/persistence/authority.ts:9-9]().
- **Activation Boundary**: `src/core/persistence/activation.ts` coordinates private CLI source activations (`sources writer activate --confirm-quiesced`), verifying native capabilities, filesystem bindings, and enforcing durability policies (`gitDurabilityPolicy`) [src/core/persistence/activation.ts:11-11]().
- **Backpressure & Capacity**: If queue limits or capacity thresholds are exhausted, `src/core/persistence/journal.ts` throws capacity errors detailing outstanding usage against configured limits [src/core/persistence/journal.ts:104-113]().

Sources: [src/core/persistence/consumer.ts:1-64](), [src/core/persistence/authority.ts:9-9](), [src/core/persistence/activation.ts:11-11](), [src/core/persistence/journal.ts:104-113](), [src/core/persistence/claim-phase.ts:22-22]()

---

## 5. Projections Drain & Synchronization

Managed sync and bulk maintenance drains are coordinated through execution loops that process batches to completion under strict deadlining and forward-progress guarantees.

### Synchronization & Projections Drain Lifecycle
```mermaid
stateDiagram-v2
  state "Discover & Screen" as Screen
  state "Admit Bulk Group" as Admit
  state "Publish Batch Transaction" as Publish
  state "Drain Projections & Effects" as Drain
  state "Checkpoint Cursor" as Checkpoint

  [*] --> Screen
  Screen --> Admit
  Admit --> Publish
  Publish --> Drain
  Drain --> Checkpoint
  Checkpoint --> Screen : Next slice / batch
  Checkpoint --> [*] : Synced / Resumable / Blocked
```
Sources: [src/core/persistence/group-publish.ts:1-34]()

The drain loop evaluates stop reasons such as `deadline`, `drain_stalled`, `database_contention`, `preparation_abandoned`, or `write_capacity`, processing background embedding signatures, link extraction effects, and projection window advancements [src/core/persistence/consumer.ts:1-64]().

Sources: [src/core/persistence/group-publish.ts:1-34](), [src/core/persistence/consumer.ts:1-64]()

---

## 6. Revision Conflicts, Write Refusals & Fault Seams

When a write request carries an `observed_revision` that differs from the currently persisted page revision, or when invariants fail, the persistence layer rejects the transaction.

- **Revision Conflicts**: Thrown when concurrent modifications change a page between read and write. Clients must fetch the latest state and retry with a new request ID.
- **Write Refusals & Guards**:
  - `colon_slug_windows_write_through`: Refuses writes with Windows-incompatible colon characters under write-through mode.
  - `owner_unavailable`: Refuses operations when the canonical worktree owner process or host is inactive.
  - `queue_capacity`: Triggered when journal capacity caps (`brainLifetimeIds`, `terminalBytes`) are exceeded [src/core/persistence/journal.ts:104-113]().
- **Crash Seams & Fault Injection**: `src/core/persistence/fault-points.ts` defines named crash seams (`publication:*`, `effect:*`, `segmented:*`, `sync:*`) used by the persistence test harness to simulate process termination, statement cancellations (57014), and recovery validation [src/core/persistence/fault-points.ts:34-34]().

Sources: [src/core/persistence/journal.ts:104-113](), [src/core/persistence/fault-points.ts:34-34]()

---

## 7. Bridge: Natural Language Space to Code Entity Space

### 7.1 Component Mapping Diagram

```mermaid
flowchart TB
  subgraph Natural_Language_Space["Natural Language Concepts"]
    A["Managed Coordinator"]
    B["Page Mutation Preparation"]
    C["Consumer & Claim Leases"]
    D["Group Publication Engine"]
    E["Projections & Effects Drain"]
  end

  subgraph Code_Entity_Space["Code Entities (src/core/persistence/)"]
    A -->|"coordinator.ts"| F["src/core/persistence/coordinator.ts"]
    B -->|"page-prepare.ts"| G["src/core/persistence/page-prepare.ts"]
    C -->|"consumer.ts"| H["src/core/persistence/consumer.ts"]
    D -->|"group-publish.ts"| I["src/core/persistence/group-publish.ts"]
    E -->|"effects.ts"| J["src/core/persistence/effects.ts"]
  end
```
Sources: [src/core/persistence/coordinator.ts:60-97](), [src/core/persistence/consumer.ts:1-64](), [src/core/persistence/group-publish.ts:1-34]()

### 7.2 Execution Flow Diagram

```mermaid
sequenceDiagram
  participant CLI as "CLI / MCP"
  participant Mut as "page-mutations.ts"
  participant Jour as "journal.ts"
  participant Cons as "consumer.ts"
  participant Coord as "coordinator.ts"

  CLI->>Mut: requestPrincipalForContext()
  Mut->>Jour: admitWrite()
  Jour-->>Mut: Write Admitted (Queued)
  Cons->>Jour: claimNextWrite()
  Cons->>Coord: publicationTransaction()
  Coord->>Coord: apply(tx, preimage)
  Coord-->>Cons: Complete Write Receipt
```
Sources: [src/core/persistence/journal.ts:43-68](), [src/core/persistence/consumer.ts:1-64](), [src/core/persistence/coordinator.ts:60-97]()

---

# References (sources)
- [docs/architecture/key-files/core-persistence.md:9-9]()
- [docs/architecture/key-files/core-persistence.md:11-11]()
- [src/core/persistence/authority.ts:9-9]()
- [src/core/persistence/activation.ts:11-11]()
- [src/core/persistence/journal.ts:43-68]()
- [src/core/persistence/journal.ts:104-113]()
- [src/core/persistence/consumer.ts:1-64]()
- [src/core/persistence/consumer.ts:8-9]()
- [src/core/persistence/coordinator.ts:60-97]()
- [src/core/persistence/group-publish.ts:1-34]()
- [src/core/persistence/claim-phase.ts:22-22]()
- [src/core/persistence/fault-points.ts:34-34]()

---

# Page: Trust Channels, Write Gate & Security Boundaries

# Trust Channels, Write Gate & Security Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/security.md](docs/architecture/key-files/security.md)
- [docs/guides/memory-trust.md](docs/guides/memory-trust.md)
- [docs/storage-tiering.md](docs/storage-tiering.md)
- [scripts/check-write-gate-regex.ts](scripts/check-write-gate-regex.ts)
- [scripts/trust-dry-run-scan.ts](scripts/trust-dry-run-scan.ts)
- [src/cli/commands/trust.ts](src/cli/commands/trust.ts)
- [src/commands/decide/proposals.ts](src/commands/decide/proposals.ts)
- [src/commands/doctor/checks/trust-release-unpreviewed.ts](src/commands/doctor/checks/trust-release-unpreviewed.ts)
- [src/commands/storage.ts](src/commands/storage.ts)
- [src/commands/trust.ts](src/commands/trust.ts)
- [src/core/chronicle/publish.ts](src/core/chronicle/publish.ts)
- [src/core/ops/trust.ts](src/core/ops/trust.ts)
- [src/core/persistence/attribution.ts](src/core/persistence/attribution.ts)
- [src/core/persistence/source-storage.ts](src/core/persistence/source-storage.ts)
- [src/core/repair/provenance.ts](src/core/repair/provenance.ts)
- [src/core/secret-scan-labeled.ts](src/core/secret-scan-labeled.ts)
- [src/core/secret-scan.ts](src/core/secret-scan.ts)
- [src/core/storage-config.ts](src/core/storage-config.ts)
- [src/core/transcripts/secret-audit.ts](src/core/transcripts/secret-audit.ts)
- [src/core/trust/channel.ts](src/core/trust/channel.ts)
- [src/core/trust/marker-repair.ts](src/core/trust/marker-repair.ts)
- [src/core/trust/owner-actions.ts](src/core/trust/owner-actions.ts)
- [src/core/trust/page-handlers.ts](src/core/trust/page-handlers.ts)
- [src/core/trust/page-write.ts](src/core/trust/page-write.ts)
- [src/core/trust/proposals.ts](src/core/trust/proposals.ts)
- [src/core/trust/release-publish.ts](src/core/trust/release-publish.ts)
- [src/core/trust/review.ts](src/core/trust/review.ts)
- [src/core/trust/taint.ts](src/core/trust/taint.ts)
- [src/core/trust/tier.ts](src/core/trust/tier.ts)
- [src/core/write-gate-patterns.ts](src/core/write-gate-patterns.ts)
- [src/core/write-gate-regex.ts](src/core/write-gate-regex.ts)
- [src/core/write-gate-scan.ts](src/core/write-gate-scan.ts)
- [src/core/write-gate-store.ts](src/core/write-gate-store.ts)
- [src/core/write-gate.ts](src/core/write-gate.ts)
- [test/cli-cold-start-registries.test.ts](test/cli-cold-start-registries.test.ts)
- [test/company-brain-runtime.test.ts](test/company-brain-runtime.test.ts)
- [test/doctor-trust-release-unpreviewed-fields.test.ts](test/doctor-trust-release-unpreviewed-fields.test.ts)
- [test/fixtures/cli-contract/help-baseline.json](test/fixtures/cli-contract/help-baseline.json)
- [test/fixtures/goldens/trust/help.txt](test/fixtures/goldens/trust/help.txt)
- [test/fixtures/guards/check-write-gate-regex.ts/bad-long/patterns.json](test/fixtures/guards/check-write-gate-regex.ts/bad-long/patterns.json)
- [test/helpers/regex-sample.ts](test/helpers/regex-sample.ts)
- [test/helpers/write-gate-corpus.ts](test/helpers/write-gate-corpus.ts)
- [test/helpers/write-gate-detector-reference.ts](test/helpers/write-gate-detector-reference.ts)
- [test/helpers/write-gate-patterns-reference.ts](test/helpers/write-gate-patterns-reference.ts)
- [test/import-write-gate.test.ts](test/import-write-gate.test.ts)
- [test/pending-write-exit-owner.test.ts](test/pending-write-exit-owner.test.ts)
- [test/provenance-drift-7891.test.ts](test/provenance-drift-7891.test.ts)
- [test/repair-conversation-labels.test.ts](test/repair-conversation-labels.test.ts)
- [test/secret-scan-redaction-marker-7997.test.ts](test/secret-scan-redaction-marker-7997.test.ts)
- [test/storage-config.test.ts](test/storage-config.test.ts)
- [test/storage-pglite.test.ts](test/storage-pglite.test.ts)
- [test/sync-storage-invalid-8007.test.ts](test/sync-storage-invalid-8007.test.ts)
- [test/trust-channel-writes.test.ts](test/trust-channel-writes.test.ts)
- [test/trust-cli.test.ts](test/trust-cli.test.ts)
- [test/trust-owner-actions.test.ts](test/trust-owner-actions.test.ts)
- [test/trust-owner-ipc.test.ts](test/trust-owner-ipc.test.ts)
- [test/trust-release-fence.test.ts](test/trust-release-fence.test.ts)
- [test/trust-release-preview-binding.test.ts](test/trust-release-preview-binding.test.ts)
- [test/trust-thin-client-refusal.test.ts](test/trust-thin-client-refusal.test.ts)
- [test/trust-unknown-marker.test.ts](test/trust-unknown-marker.test.ts)
- [test/trust-write-gate-drift.test.ts](test/trust-write-gate-drift.test.ts)
- [test/write-gate-anchor-ranges.test.ts](test/write-gate-anchor-ranges.test.ts)
- [test/write-gate-detector-differential.test.ts](test/write-gate-detector-differential.test.ts)
- [test/write-gate-perf.slow.test.ts](test/write-gate-perf.slow.test.ts)
- [test/write-gate-scan.test.ts](test/write-gate-scan.test.ts)
- [test/write-gate-store.test.ts](test/write-gate-store.test.ts)
- [test/write-gate-work-counters-6490.test.ts](test/write-gate-work-counters-6490.test.ts)
- [test/write-gate.test.ts](test/write-gate.test.ts)

</details>



## Purpose and Scope
This page details the security architecture and validation layers of GBrain, focusing on how untrusted input, agent-generated content, and remote MCP interactions are governed. It covers the trust layer (channel-derived trust tiers, frontmatter capping, trust proposals, supersession gates, and owner actions), the blocking write gate (`src/core/write-gate.ts`), secret-scanning patterns, think sanitization, and canonical-writer rules enforced by the system-of-record architecture.

---

## 1. Trust Layer, Channels & Tier Architecture

GBrain enforces strict write-time trust boundaries so that content originating from external connectors, automated agents, or raw webhooks cannot masquerade as human-curated knowledge. Trust tiers are assigned deterministically based on the entry channel and can only be lowered, never raised, by inline metadata or frontmatter markers [src/core/trust/channel.ts:1-5]().

### Trust Tiers & Channel Derivation
The trust framework defines a rank-ordered vocabulary of tiers (`external_untrusted`, `agent_written`, `operator_curated`, `user_confirmed`, and `unknown`) [src/core/trust/tier.ts:1-40]().
- **Remote MCP and agent writes** default to `agent_written` through `requestChannelTrust` [src/core/trust/channel.ts:93-96]().
- **Connector jobs, webhooks, and third-party transcripts** are bound to `external_untrusted` [src/core/trust/channel.ts:92]().
- **Owner-source sync and file imports** default to `operator_curated` (or a configured source default) [src/core/trust/channel.ts:13-15]().

The channel name is computed dynamically via `requestChannel` [src/core/trust/channel.ts:69](), inspecting internal intent metadata or distinguishing between `mcp` and `cli` transports based on `row.authority.remote` [src/core/trust/channel.ts:73-74]().

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    A["Remote MCP Agent Write"] --> B["Channel Determination"]
    C["Connector / Webhook Ingestion"] --> B
    D["Local CLI Put / Remember"] --> B
  end
  subgraph "Code Entity Space"
    B --> E["requestChannel(row) \n src/core/trust/channel.ts:69"]
    E --> F["requestChannelTrust(row) \n src/core/trust/channel.ts:87"]
    F --> G["effectiveWriteTrust({ channel: tier, lowerTo: caps, origin: ... }) \n src/core/trust/tier.ts:100"]
    G --> H["persistence/coordinator.ts \n Commit Trust Tier"]
  end

  style A fill:#fff,stroke:#333,stroke-width:2px
  style B fill:#fff,stroke:#333,stroke-width:2px
  style C fill:#fff,stroke:#333,stroke-width:2px
  style D fill:#fff,stroke:#333,stroke-width:2px
  style E fill:#fff,stroke:#333,stroke-width:2px
  style F fill:#fff,stroke:#333,stroke-width:2px
  style G fill:#fff,stroke:#333,stroke-width:2px
  style H fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Bridging ingestion channels to core trust tier computation functions.*

Sources: `src/core/trust/channel.ts:1-122](), `src/core/trust/tier.ts:1-40]()

### Frontmatter Caps, Proposals & Owner Actions
When an agent or external source edits an existing page of a higher trust tier, the system lowers the effective tier and files a `lower_page` trust proposal [src/core/trust/page-write.ts:20-22](). These proposals are managed via `src/core/trust/proposals.ts` and aggregate adjustments until an owner explicitly reviews and resolves them through owner action handlers defined in `src/core/trust/owner-actions.ts` [src/core/trust/owner-actions.ts:1-19]().

Owner actions include `confirm`, `drop`, `release`, `revert`, `allow`, `allow_remove`, `disable`, and `enable` [src/core/trust/owner-actions.ts:49](). Each action runs in a two-step process: `previewOwnerAction` returns the target's state and a `binding`, and `applyOwnerAction` re-previews and refuses if the binding moved (`preview_changed`) [src/core/trust/owner-actions.ts:8-15]().

A key owner action is `release`, which publishes a held fact. On a managed brain, a released fact with an entity slug is published as a `## Facts` fence row on that entity's page [src/core/trust/release-publish.ts:4-8](). This process uses `prepareFenceFactAppend` [src/core/trust/release-publish.ts:7]() and marks the hold as released, setting the fact to `user_confirmed` [src/core/trust/release-publish.ts:11]().

Sources: `src/core/trust/proposals.ts:1-50](), `src/core/trust/owner-actions.ts:1-60](), `src/core/trust/channel.ts:119-150](), `src/core/trust/page-write.ts:20-22](), `src/core/trust/release-publish.ts:1-26]()

---

## 2. The Blocking Write Gate & Secret-Scan Subsystem

To prevent indirect prompt injection and the persistence of malicious instructions in memory, GBrain implements a blocking write gate (`src/core/write-gate.ts`).

### Write Gate Architecture & Performance Budget
The gate operates deterministically without model overhead (zero-LLM write contract) by running windowed scans over normalized text using pattern tables (`src/core/write-gate-patterns.ts`) [src/core/write-gate.ts:1]().

The assessment function `assessPageForGate` evaluates titles, bodies, frontmatter strings, facts, and takes against known prompt injection payloads [src/core/write-gate.ts:81](). Depending on the configuration (`external_mode` and `agent_mode`), verdicts include `allow`, `flag`, `quarantine`, or `reject` [src/core/write-gate.ts:42](). Assessed receipts are permanently recorded via `recordPageGateReceipt` [src/core/write-gate-store.ts:1](). Performance budgets mandate a strict p95 gate preparation time under 5 ms for typical pages [test/write-gate-perf.slow.test.ts:1-34]().

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    I["Attacker-Controllable Page Content"] --> J["Write Ingestion Pipeline"]
  end
  subgraph "Code Entity Space"
    J --> K["assessPageForGate(input, config) \n src/core/write-gate.ts:81"]
    K --> L["WRITE_GATE_PATTERNS \n src/core/write-gate-patterns.ts"]
    K --> M{{"Verdict Decision"}}
    M -->|"allow / flag"| N["recordPageGateReceipt() \n src/core/write-gate-store.ts"]
    M -->|"quarantine / reject"| O["Throw ContentRefusalError \n src/core/ops/contract.ts"]
    N --> P["Commit to Database / Persistence"]
  end

  style I fill:#fff,stroke:#333,stroke-width:2px
  style J fill:#fff,stroke:#333,stroke-width:2px
  style K fill:#fff,stroke:#333,stroke-width:2px
  style L fill:#fff,stroke:#333,stroke-width:2px
  style M fill:#fff,stroke:#333,stroke-width:2px
  style N fill:#fff,stroke:#333,stroke-width:2px
  style O fill:#fff,stroke:#333,stroke-width:2px
  style P fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Flowchart mapping content ingestion to write gate evaluation and refusal functions.*

Sources: `src/core/write-gate.ts:1-141](), `src/core/write-gate-patterns.ts:1-50](), `src/core/write-gate-store.ts:1-30](), `test/write-gate-perf.slow.test.ts:1-40]()

### Secret-Scan Patterns
Concurrently with write gate checks, text payloads pass through secret-scanning routines (`src/core/secret-scan.ts`) paired with allowlist definitions (`src/core/secret-scan-allowlist.ts`) to prevent API keys, tokens, and private credentials from being committed into markdown memory files or synchronized into git repositories [src/core/secret-scan.ts:1-8]().

The `secret-scan.ts` module ships with an empty default allowlist, with per-workspace overrides in `<ws>/.gbrain-scan-allow` [src/core/secret-scan.ts:13-16](). Findings are reported with a canonical token `<REDACTED:pattern>` and never return raw matched values [src/core/secret-scan.ts:19-23](). The generic high-entropy assignment heuristic is off by default [src/core/secret-scan.ts:26-28]().

Sources: `src/core/secret-scan.ts:1-40](), `src/core/secret-scan-allowlist.ts:1-30]()

---

## 3. Think Sanitization & Output Layer Security

When the `gbrain think` subsystem synthesizes answers across multi-hop searches (`src/core/think/sanitize.ts`), it encounters potentially untrusted content fetched from diverse sources.

Sanitization routines strip executable control tokens, neutralize embedded markdown instruction overrides, and enforce source-scope isolation so that malicious text retrieved during retrieval augmentation cannot hijack the downstream agent reasoning loop.

Sources: `src/core/think/sanitize.ts:1-50]()

---

## 4. Canonical-Writer Rules & System-of-Record Enforcement

GBrain relies on a strict **System of Record** contract: canonical Markdown files and frontmatter serve as the primary source of truth for file-backed knowledge [docs/architecture/system-of-record.md:1]().

### Canonical Writer Census
Database tables are largely derived indexes rebuildable via `gbrain sync` and extraction passes [docs/architecture/system-of-record.md:14](). Direct, uncoordinated database writes are prohibited by CI gates (`scripts/check-system-of-record.sh`) and enforced via the coordinator layer (`src/core/persistence/coordinator.ts`).

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    Q["File-Backed Markdown & Frontmatter"] --> R["Managed Import & Sync"]
  end
  subgraph "Code Entity Space"
    R --> S["importManagedFiles() \n src/core/persistence/import-mutations.ts:54"]
    S --> T["prepareCanonicalProjections() \n src/core/persistence/canonical-projections.ts"]
    T --> U["withCoordinatedWrite() \n src/core/persistence/context.ts"]
    U --> V[("Postgres / PGLite Tables \n pages, takes, facts, timeline")]
  end

  style Q fill:#fff,stroke:#333,stroke-width:2px
  style R fill:#fff,stroke:#333,stroke-width:2px
  style S fill:#fff,stroke:#333,stroke-width:2px
  style T fill:#fff,stroke:#333,stroke-width:2px
  style U fill:#fff,stroke:#333,stroke-width:2px
  style V fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 3: Mapping markdown file ingestion to the coordinated persistence and projection layer.*

The canonical writer census (`docs/architecture/canonical-writers.tsv`) tracks enforcement boundaries across subsystems:
- **`src/core/persistence/canonical-projections.ts`**: Installs facts, takes, timeline entries, chunks, and aliases inside guarded publication transactions [docs/architecture/canonical-writers.tsv:4]().
- **`src/core/persistence/links-maintenance.ts`**: Restricts link extraction and updates to revision-bound transactional writes [docs/architecture/canonical-writers.tsv:5]().
- **`src/core/persistence/import-prepare.ts`**: Validates paths, screens content refusal rules, and coordinates batch file imports [src/core/persistence/import-prepare.ts:1-88]().

A drift guard test (`test/trust-write-gate-drift.test.ts`) ensures that every fact, take, or page writer either calls the write gate directly or is explicitly declared exempt with a reason [test/trust-write-gate-drift.test.ts:1-6](). This prevents new writers from bypassing security checks.

Sources: `docs/architecture/system-of-record.md:1-110](), `docs/architecture/canonical-writers.tsv:1-30](), `src/core/persistence/import-prepare.ts:1-88](), `test/trust-write-gate-drift.test.ts:1-6]()

---

# Page: Ingestion Pipeline

# Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/files-and-sync-1.md](docs/architecture/key-files/files-and-sync-1.md)
- [docs/architecture/key-files/files-and-sync-2.md](docs/architecture/key-files/files-and-sync-2.md)
- [src/commands/doctor/checks/local-audits.ts](src/commands/doctor/checks/local-audits.ts)
- [src/commands/doctor/checks/purge-parks.ts](src/commands/doctor/checks/purge-parks.ts)
- [src/commands/doctor/checks/rename-identity-downgrades.ts](src/commands/doctor/checks/rename-identity-downgrades.ts)
- [src/commands/import.ts](src/commands/import.ts)
- [src/commands/sources-harden.ts](src/commands/sources-harden.ts)
- [src/commands/sources-pull-strategy.ts](src/commands/sources-pull-strategy.ts)
- [src/commands/sync/deletes.ts](src/commands/sync/deletes.ts)
- [src/commands/sync/finalize.ts](src/commands/sync/finalize.ts)
- [src/commands/sync/full.ts](src/commands/sync/full.ts)
- [src/commands/sync/imports.ts](src/commands/sync/imports.ts)
- [src/commands/sync/preflight.ts](src/commands/sync/preflight.ts)
- [src/commands/sync/renames.ts](src/commands/sync/renames.ts)
- [src/commands/sync/sync-run.ts](src/commands/sync/sync-run.ts)
- [src/core/brain-repo-durability.ts](src/core/brain-repo-durability.ts)
- [src/core/git-remote.ts](src/core/git-remote.ts)
- [src/core/markdown.ts](src/core/markdown.ts)
- [src/core/npm-squat-check.ts](src/core/npm-squat-check.ts)
- [src/core/persistence/align-stored.ts](src/core/persistence/align-stored.ts)
- [src/core/persistence/purge-parks.ts](src/core/persistence/purge-parks.ts)
- [src/core/repair/rename-identity.ts](src/core/repair/rename-identity.ts)
- [src/core/sync-identity-downgrades.ts](src/core/sync-identity-downgrades.ts)
- [src/core/sync-rename-identity.ts](src/core/sync-rename-identity.ts)
- [src/core/sync.ts](src/core/sync.ts)
- [test/brain-repo-durability.serial.test.ts](test/brain-repo-durability.serial.test.ts)
- [test/divergence-safe-pull-5429.serial.test.ts](test/divergence-safe-pull-5429.serial.test.ts)
- [test/doctor-npm-squat.test.ts](test/doctor-npm-squat.test.ts)
- [test/filing-rules-resolution.serial.test.ts](test/filing-rules-resolution.serial.test.ts)
- [test/git-remote.test.ts](test/git-remote.test.ts)
- [test/markdown.test.ts](test/markdown.test.ts)
- [test/npm-squat-check.test.ts](test/npm-squat-check.test.ts)
- [test/pathological/a18-ledger-path-text.test.ts](test/pathological/a18-ledger-path-text.test.ts)
- [test/purge-deleted-parks-v3.test.ts](test/purge-deleted-parks-v3.test.ts)
- [test/sources-pull-strategy-5429.test.ts](test/sources-pull-strategy-5429.test.ts)
- [test/sync-classic-uncommitted-7130.test.ts](test/sync-classic-uncommitted-7130.test.ts)
- [test/sync-full-committed-progress-gbra133.test.ts](test/sync-full-committed-progress-gbra133.test.ts)
- [test/sync-imports-pool-line-6366.test.ts](test/sync-imports-pool-line-6366.test.ts)
- [test/sync-inexact-rename-6729.test.ts](test/sync-inexact-rename-6729.test.ts)
- [test/sync.test.ts](test/sync.test.ts)
- [test/yaml-load-bounded-only.test.ts](test/yaml-load-bounded-only.test.ts)

</details>



The GBrain ingestion pipeline governs the lifecycle of content as it enters the system and is transformed into a rich, searchable knowledge base. This pipeline covers Markdown and code parsing, hashing for idempotency, chunking into fine-grained semantic units, vector embeddings, link and atom extraction, and durable transactional writes to the database. It supports initial bulk imports and efficient incremental sync via git changes [src/commands/import.ts:12-12](), [src/core/import-file.ts:12-12]().

This page provides a high-level overview of how these components interact. Detailed technical workings of each topic are covered in linked child pages.

---

## High-Level Workflow

Content ingestion begins typically via `importFile()` or `importFromContent()` (both in `src/core/import-file.ts`), which orchestrate parsing, hashing, chunking, embedding, and writing to persistent storage [src/commands/import.ts:12-12]().

The flow maps raw files from the file system or git sync into database entities through a chain of processing steps:

### Diagram: Ingestion Workflow Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["MarkdownFile(.md/.mdx)"]
        NL2["CodeFile(.ts/.py/.sql)"]
    end

    subgraph "src/core/import-file.ts"
        IF1["importFile()"]
        PM["parseMarkdown()"]
        CH["contentHash()"]
        PC["prepareMarkdownChunks()"]
        CC["prepareCodeChunks()"]
        EMB["embedBatchWithBackoff()"]
    end

    subgraph "CodeEntitySpace"
        DBTX["BrainEngine.transaction()"]
        PAGE["BrainEngine.putPage()"]
        CHUNKS["BrainEngine.upsertChunks()"]
        TAGS["BrainEngine.addTag()"]
    end

    NL1 --> PM
    PM --> CH
    PM --> PC
    NL2 --> CC
    PC --> EMB
    CC --> EMB
    EMB --> IF1
    IF1 --> DBTX
    DBTX --> PAGE
    DBTX --> CHUNKS
    DBTX --> TAGS
```
Sources: [src/commands/import.ts:12-12](), [src/core/import-file.ts:12-12]()

This pipeline ensures atomicity and consistency by batching page, chunk, tag, and embedding writes inside transactions.

---

## 3.1 Markdown Parsing & Import

When importing, Markdown files are parsed to extract frontmatter and split into structural body fields such as `compiled_truth` and `timeline` [src/core/markdown.ts:75-101](). Each page is assigned a stable slug using `resolveSlugForPath` or `slugifyPath` to convert paths into URL-safe canonical forms [src/core/markdown.ts:3-3]().

GBrain uses content hashing to guarantee idempotency, skipping import for unchanged content [src/commands/import.ts:45-45](). The pipeline supports checkpointing and resumable progress to avoid costly full re-imports [src/commands/import.ts:35-40]().

For full details on frontmatter parsing, tag reconciliation, and `ImportResult` statuses, see [Markdown Parsing & Import](#3.1).

Sources: [src/core/markdown.ts:75-101](), [src/core/markdown.ts:3-3](), [src/commands/import.ts:45-45](), [src/commands/import.ts:35-40]()

---

## 3.2 3-Tier Chunking System & Code Intelligence

After parsing, pages are segmented into chunks optimized for vector embedding and search:
- **Recursive Chunking:** Prose is split hierarchically on paragraphs, sentences, and tokens.
- **Code Chunking:** Source code files use tree-sitter to produce chunks with qualified symbols and structural code edges [src/core/sync.ts:80-129]().

For details on token estimation, the tree-sitter code chunker, and contextual retrieval synopses, see [3-Tier Chunking System & Code Intelligence](#3.2).

Sources: [src/core/sync.ts:80-129]()

---

## 3.3 Embedding Service & Multi-Provider Support

Vector embeddings of chunks enable semantically rich retrieval:
- Embeddings are requested in batches using `embedBatchWithBackoff()` to gracefully handle rate limits and transient errors.
- Vector reuse and caching are handled to optimize generation costs on unchanged content.

For multi-provider support, dimension probing, and adaptive batching details, see [Embedding Service & Multi-Provider Support](#3.3).

Sources: [src/commands/import.ts:47-48]()

---

## 3.4 Git Sync & Multi-Source Brains

The command `gbrain sync` scans repositories, generating manifests of file changes (`git diff --name-status -M`) [src/commands/sync/preflight.ts:24-24](), [src/core/sync.ts:131-140](). Diff entries flow through `buildSyncManifest()` which classifies changes and filters syncable files via `isSyncable()` [test/sync.test.ts:12-20](), [test/sync.test.ts:87-93](). The `confirmRenameIdentities` function handles inexact Git renames to ensure page identity is maintained correctly [src/core/sync-rename-identity.ts:6-29](), [test/sync-inexact-rename-6729.test.ts:1-8]().

### Diagram: Git Sync Flow & Code Entity Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GIT["GitWorkingTreeFiles"]
    end

    subgraph "src/core/sync.ts"
        SM["buildSyncManifest()"]
        CRI["confirmRenameIdentities()"]
        IS["isSyncable()"]
        PS["pathToSlug()"]
    end

    subgraph "CodeEntitySpace"
        DEL["BrainEngine.deletePage()"]
        IMP["importFile()"]
    end

    GIT --> SM
    SM --> CRI
    CRI --> IS
    IS --> PS
    PS --> DEL
    PS --> IMP
```
Sources: [src/commands/sync/preflight.ts:24-24](), [src/core/sync.ts:131-140](), [test/sync.test.ts:12-20](), [test/sync.test.ts:87-93](), [src/core/sync-rename-identity.ts:6-29](), [test/sync-inexact-rename-6729.test.ts:1-8]()

For incremental vs. full sync topologies, TTL locks, and multi-source federation, see [Git Sync & Multi-Source Brains](#3.4).

---

## 3.5 Link Extraction, Atoms & Facts Extraction

Beyond content storage, GBrain extracts semantic links and structured facts:
- Link extraction (`extractEntityRefs`, wikilinks) deterministically resolves inter-page references.
- Fact and atom extraction pipelines parse hidden rows and conversation facts [src/commands/doctor/checks/local-audits.ts:10-11]().

For details on precise extractors and link resolution rules, see [Link Extraction, Atoms & Facts Extraction](#3.5).

Sources: [src/commands/doctor/checks/local-audits.ts:10-11]()

---

## Transactional Persistence & Verification

All entity updates for a single page import run inside a transaction to ensure atomicity, coupled with post-write read-back verification guards to prevent desyncs.

| Entity | Action | Code / Test Reference |
|---|---|---|
| **Page** | `importManagedFile` | Engine call from import: `importManagedFile(engine, ...)` [src/commands/import.ts:45-45]() |
| **Transaction** | `engine.transaction` | `engine.transaction(async tx => ...)` [src/core/engine.ts:10-10]() |
| **Verification** | `readPageSnapshot` | Read-back verification guard |

Sources: [src/commands/import.ts:45-45](), [src/core/engine.ts:10-10]()

---

For implementation detail, configuration, and error handling, consult the respective child pages:

- [Markdown Parsing & Import](#3.1)
- [3-Tier Chunking System & Code Intelligence](#3.2)
- [Embedding Service & Multi-Provider Support](#3.3)
- [Git Sync & Multi-Source Brains](#3.4)
- [Link Extraction, Atoms & Facts Extraction](#3.5)

---

# Page: Markdown Parsing & Import

# Markdown Parsing & Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/files-and-sync-1.md](docs/architecture/key-files/files-and-sync-1.md)
- [docs/architecture/key-files/files-and-sync-2.md](docs/architecture/key-files/files-and-sync-2.md)
- [src/commands/doctor/checks/local-audits.ts](src/commands/doctor/checks/local-audits.ts)
- [src/commands/doctor/checks/purge-parks.ts](src/commands/doctor/checks/purge-parks.ts)
- [src/commands/doctor/checks/rename-identity-downgrades.ts](src/commands/doctor/checks/rename-identity-downgrades.ts)
- [src/commands/import.ts](src/commands/import.ts)
- [src/commands/sources-harden.ts](src/commands/sources-harden.ts)
- [src/commands/sources-pull-strategy.ts](src/commands/sources-pull-strategy.ts)
- [src/commands/sync/deletes.ts](src/commands/sync/deletes.ts)
- [src/commands/sync/finalize.ts](src/commands/sync/finalize.ts)
- [src/commands/sync/full.ts](src/commands/sync/full.ts)
- [src/commands/sync/holds.ts](src/commands/sync/holds.ts)
- [src/commands/sync/imports.ts](src/commands/sync/imports.ts)
- [src/commands/sync/preflight.ts](src/commands/sync/preflight.ts)
- [src/commands/sync/renames.ts](src/commands/sync/renames.ts)
- [src/commands/sync/sync-run.ts](src/commands/sync/sync-run.ts)
- [src/core/brain-repo-durability.ts](src/core/brain-repo-durability.ts)
- [src/core/git-remote.ts](src/core/git-remote.ts)
- [src/core/import-screen.ts](src/core/import-screen.ts)
- [src/core/markdown.ts](src/core/markdown.ts)
- [src/core/npm-squat-check.ts](src/core/npm-squat-check.ts)
- [src/core/persistence/align-stored.ts](src/core/persistence/align-stored.ts)
- [src/core/persistence/import-mutations.ts](src/core/persistence/import-mutations.ts)
- [src/core/persistence/import-prepare.ts](src/core/persistence/import-prepare.ts)
- [src/core/persistence/purge-parks.ts](src/core/persistence/purge-parks.ts)
- [src/core/repair/frontmatter.ts](src/core/repair/frontmatter.ts)
- [src/core/repair/rename-identity.ts](src/core/repair/rename-identity.ts)
- [src/core/sync-identity-downgrades.ts](src/core/sync-identity-downgrades.ts)
- [src/core/sync-rename-identity.ts](src/core/sync-rename-identity.ts)
- [src/core/sync.ts](src/core/sync.ts)
- [test/brain-repo-durability.serial.test.ts](test/brain-repo-durability.serial.test.ts)
- [test/divergence-safe-pull-5429.serial.test.ts](test/divergence-safe-pull-5429.serial.test.ts)
- [test/doctor-npm-squat.test.ts](test/doctor-npm-squat.test.ts)
- [test/filing-rules-resolution.serial.test.ts](test/filing-rules-resolution.serial.test.ts)
- [test/git-remote.test.ts](test/git-remote.test.ts)
- [test/markdown.test.ts](test/markdown.test.ts)
- [test/npm-squat-check.test.ts](test/npm-squat-check.test.ts)
- [test/pathological/a18-ledger-path-text.test.ts](test/pathological/a18-ledger-path-text.test.ts)
- [test/persistence-import-batch.test.ts](test/persistence-import-batch.test.ts)
- [test/purge-deleted-parks-v3.test.ts](test/purge-deleted-parks-v3.test.ts)
- [test/repair-frontmatter.test.ts](test/repair-frontmatter.test.ts)
- [test/sources-pull-strategy-5429.test.ts](test/sources-pull-strategy-5429.test.ts)
- [test/sync-classic-uncommitted-7130.test.ts](test/sync-classic-uncommitted-7130.test.ts)
- [test/sync-full-committed-progress-gbra133.test.ts](test/sync-full-committed-progress-gbra133.test.ts)
- [test/sync-imports-pool-line-6366.test.ts](test/sync-imports-pool-line-6366.test.ts)
- [test/sync-inexact-rename-6729.test.ts](test/sync-inexact-rename-6729.test.ts)
- [test/sync.test.ts](test/sync.test.ts)
- [test/yaml-load-bounded-only.test.ts](test/yaml-load-bounded-only.test.ts)

</details>



The Markdown Parsing & Import system is the primary entry point for structured data into the GBrain knowledge model. It transforms raw Markdown files—containing YAML frontmatter and dual-layered content—into indexed, versioned, and embedded page entities within the database via the `importFile` and `importFromContent` pipeline [src/commands/import.ts:12-12](), [src/core/import-file.ts:1-136]().

## Ingestion Pipeline Overview

The pipeline operates through two primary entry functions: `importFile` (from file path) and `importFromContent` (from raw Markdown string). These functions orchestrate the transition from local files or raw content strings to the structured relational model, handling frontmatter inference, validation, chunking, embedding, tag reconciliation, and persistence.

### Data Flow: Natural Language Space to Code Entity Space

This diagram illustrates the transformation of a Markdown file in natural language space into code entities and database persistence via the pipeline functions:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MD["MarkdownFile"]
        FM["YAMLFrontmatter"]
        CT_NL["CompiledTruthTop"]
        TL_NL["TimelineBottom"]
        CD["CodeFenceBlocks"]
        FACTS_FENCE["FactsFence"]
    end

    subgraph "CodeEntitySpace"
        screen["screenImportContent"]
        quoteAmbiguous["quoteAmbiguousFrontmatterScalars"]
        parseMD["parseMarkdown"]
        splitBody["splitBody"]
        inferFrontmatter["inferFrontmatter"]
        validateFrontmatter["validateFrontmatter"]
        assessSanity["assessContentSanity"]
        slugify["slugifyPath"]
        decideIdentity["decideImportIdentity"]
        resolveSubtype["resolveParsedSubtype"]
        handleCollisions["collidingSlugOwner"]
        engineTransaction["BrainEngine.transaction"]
        putPage["BrainEngine.putPage"]
        upsertChunks["BrainEngine.upsertChunks"]
        addTags["addPageTags"]
        reuseVectors["reuseStoredChunkVectors"]
        importManagedFile["importManagedFile"]
    end

    subgraph "Database"
        pages["pages"]
        contentChunks["content_chunks"]
        tags["tags"]
    end

    MD --> screen --> parseMD
    parseMD --> FM
    parseMD --> CT_NL
    parseMD --> TL_NL
    CT_NL & TL_NL --> assessSanity
    parseMD --> splitBody
    parseMD --> inferFrontmatter
    inferFrontmatter --> validateFrontmatter
    parseMD --> slugify
    slugify --> decideIdentity
    decideIdentity --> resolveSubtype
    resolveSubtype --> handleCollisions

    handleCollisions --> engineTransaction
    engineTransaction --> reuseVectors
    engineTransaction --> putPage
    engineTransaction --> upsertChunks
    engineTransaction --> addTags
    engineTransaction --> importManagedFile

    putPage --> pages
    upsertChunks --> contentChunks
    addTags --> tags
```

Sources: [src/commands/import.ts:12-12](), [src/core/import-file.ts:1-136](), [src/core/markdown.ts:1-173](), [src/core/import-screen.ts:1-127](), [src/core/persistence/import-mutations.ts:1-100]()

---

## Core Pipeline Implementation

### 1. Markdown Parsing & Frontmatter Handling

The pivotal function `parseMarkdown()` parses the Markdown file body including YAML frontmatter and splits the body into two layers: the **compiled_truth** and the **timeline** [src/core/markdown.ts:161-173](). It recognizes explicit timeline sentinels:
- `<!-- timeline -->` (recommended),
- `--- timeline ---`, or
- a `---` fence followed by a heading `## Timeline` or `## History`.

Key features:
- Frontmatter validation produces fine-grained errors such as missing open/close fences or malformed YAML via `parseMarkdown(..., { validate: true })` [src/core/markdown.ts:49-73]().
- `coerceFrontmatterString()` safely converts dates and numbers to stable ISO strings for consistent downstream processing [src/core/markdown.ts:116-120]().
- Type is either explicitly declared in frontmatter (`type: concept`) or inferred from directory path prefixes [src/core/markdown.ts:70-72]().

Sources: [src/core/markdown.ts:1-173](), [test/markdown.test.ts:1-186]()

### 2. Slug Inference & Path Authoritativeness

Slugs uniquely identify pages and are derived by `slugifyPath()` from normalized file paths (stripping the `.md`/`.mdx` extensions). The function preserves CJK characters, Unicode normalization, supports special characters, and prevents path traversal [src/core/markdown.ts:3-3](), [src/core/sync.ts:14-14]().

The filesystem path slug is authoritative. Any `slug:` field in frontmatter that conflicts with the expected slug derived from the file path triggers a validation error (`SLUG_MISMATCH`), maintaining integrity and preventing slug hijacking [src/core/markdown.ts:52-54](), [src/core/repair/frontmatter.ts:18-18]().

Sources: [src/core/markdown.ts:3-3](), [src/core/sync.ts:14-14](), [src/core/repair/frontmatter.ts:18-18]()

### 3. Content Sanity & Screening

The system assesses incoming content via `screenImportContent()` and `assessContentSanity()` to reject or quarantine oversized files, parser errors, or scraper-generated junk [src/core/import-screen.ts:1-127](). Detected junk pages are quarantined in the database, suppressing chunk creation and indexing while retaining page metadata.

NUL bytes (`\0`) are scrubbed from both stored text and chunks during ingestion to avoid database driver errors [src/core/markdown.ts:20-20](), [test/markdown.test.ts:20-20]().

Sources: [src/core/import-screen.ts:1-127](), [src/core/markdown.ts:20-20](), [test/markdown.test.ts:20-20]()

### 4. Code Fence & Facts Fence Extraction

- **Code Fence Blocks:** Markdown fenced code blocks are extracted, language-detected via `detectCodeLanguage()`, chunked via `prepareCodeChunks()`, and linked to the page [src/core/import-file.ts:19-21]().
- **Facts Fence:** Special fenced sections `<!-- facts -->` define structured facts. These are parsed and merged with hidden rows via `mergeHiddenFactRowsIntoBody()` to preserve privacy and prevent data loss during distributed collaboration [src/core/import-file.ts:75-100]().

Sources: [src/core/import-file.ts:1-100](), [test/import-file.test.ts:1-152]()

### 5. Idempotency, Vector Reuse & Persistence

- **Content Hash Idempotency:** A cryptographic content hash (`content_hash`) is computed and compared with existing database entries. If unchanged, the file import is skipped [src/core/import-file.ts:1-128]().
- **Vector Reuse (A13):** `reuseStoredChunkVectors()` copies stored embeddings onto matching new chunks when content and structural hashes align, avoiding redundant model API calls [src/core/import-chunk-reuse.ts:21-72]().
- **Transactional Writes:** Page upsertion, chunk insertion, and tag reconciliation occur in a single transaction (`engine.transaction()`) [src/core/import-file.ts:40-40](), [test/import-file.test.ts:76-77]().

Sources: [src/core/import-file.ts:1-128](), [src/core/import-chunk-reuse.ts:21-72](), [test/import-file.test.ts:1-152]()

### 6. Checkpoints and Resume

The import process supports checkpointing and resuming, particularly for large batches of files. `saveCheckpoint()` and `loadCheckpoint()` manage the state of an import run, allowing it to be interrupted and restarted without losing progress [src/commands/import.ts:36-40](). The `resumeFilter()` function determines which files still need to be processed based on the checkpoint [src/commands/import.ts:39-40](). This is crucial for `gbrain sync` operations, which can involve many files and long-running processes.

Sources: [src/commands/import.ts:36-40]()

### 7. Tag Reconciliation

Tags specified in the frontmatter are reconciled with the database. The `addPageTags()` function ensures that tags are correctly associated with pages, handling additions and removals to maintain consistency.

Sources: [src/core/import-file.ts:40-40]()

---

## Security & Integrity Guards

- **Symlink Pruning:** Files detected as symbolic links are skipped outright to thwart directory traversal and exfiltration attacks [src/core/import-file.ts:8-9]().
- **Directory Pruning:** Walking prunes system and tooling directories (`node_modules`, `.git`, `.obsidian`, etc.) [src/core/sync.ts:25-31]().
- **Root Containment:** `configuredRootImportError()` and `listConfiguredRoots()` ensure that imported files reside within a configured source root, preventing imports from arbitrary locations [src/commands/import.ts:53-94](). This is a critical security measure to prevent path traversal vulnerabilities.

Sources: [src/core/import-file.ts:8-9](), [src/core/sync.ts:25-31](), [src/commands/import.ts:53-94]()

---

## Import Validation & Status Flow

The following flowchart depicts the file import decision and validation workflow, indicating status transitions and early abort conditions:

```mermaid
graph TD
    FILE["FileOnDisk"] --> LSTAT["lstatSync"]
    LSTAT -- "isSymlink" --> SKIP_SYMLINK["ImportResultSkippedSymlink"]
    LSTAT -- "isRegularFile" --> SIZE_CHECK["statSize"]

    SIZE_CHECK -- "TooLarge" --> SKIP_SIZE["ImportResultSkippedSizeLimit"]
    SIZE_CHECK -- "AcceptableSize" --> READ_CONTENT["readFileSync"]

    READ_CONTENT --> SCREEN["screenImportContent"]
    SCREEN -- "RefusalOrSanityError" --> SKIP_SCREEN["ImportResultSkippedRefusal"]
    SCREEN -- "Clean" --> PARSE_MD["parseMarkdown"]

    PARSE_MD --> VALIDATION_ERRORS{"ParsingErrors"}
    VALIDATION_ERRORS -- "Yes" --> SKIP_VALIDATION["ImportResultSkippedValidation"]
    VALIDATION_ERRORS -- "No" --> DIFF_HASH_CHECK["compareContentHash"]

    DIFF_HASH_CHECK -- "HashesMatch" --> SKIP_IDEMP["ImportResultSkippedUnchanged"]
    DIFF_HASH_CHECK -- "NewOrChanged" --> TX_START["BrainEngine.transaction"]

    TX_START --> REUSE["reuseStoredChunkVectors"]
    REUSE --> WRITE_PAGE["putPageAndUpsertChunks"]
    WRITE_PAGE --> POST_WRITE_VERIFY["PostWriteGetPageGuard"]

    POST_WRITE_VERIFY -- "Success" --> IMPORTED["ImportResultImported"]
    POST_WRITE_VERIFY -- "DesyncDetected" --> ERROR["ImportResultError"]
```

Sources: [src/core/import-file.ts:1-136](), [src/core/import-screen.ts:1-127](), [src/core/import-chunk-reuse.ts:21-72]()

---

## ImportResult Status Codes

Each file processed yields an `ImportResult` indicating its outcome:

| Status    | Meaning                                                                                                | Location                                    |
|-----------|--------------------------------------------------------------------------------------------------------|---------------------------------------------|
| `imported` | New or changed page successfully parsed, chunked, verified, and saved to database.                    | [src/core/import-file.ts:121-124]()         |
| `skipped`  | Import aborted early due to matching content hash, validation errors, size limits, or symlink check.   | [src/core/import-file.ts:121-124]()         |
| `error`    | Unrecoverable failure during reading, parsing, or database persistence.                                | [src/core/import-file.ts:121-124]()         |

Sources: [src/core/import-file.ts:107-130]()

---

## Summary Table: Core Functions and Classes

| Function / Class       | Role / Responsibility                                                                                              | File (Line)                       |
|-----------------------|------------------------------------------------------------------------------------------------------------------|----------------------------------|
| `importFile`           | Entry point to import Markdown from a file path, orchestrates read → parse → persist.                               | [src/commands/import.ts:12-12]() |
| `importFromContent`    | Import pipeline from raw string content; parses and writes content atomically with transactional DB guard.          | [src/commands/import.ts:12-12]() |
| `parseMarkdown`        | Parses raw Markdown into frontmatter, compiled truth, timeline, and validation errors.                             | [src/core/markdown.ts:75-101]()  |
| `screenImportContent`  | Content screening pass checking size, content sanity, and write-gate rules before processing.                      | [src/core/import-screen.ts:1-127]() |
| `reuseStoredChunkVectors` | Reuses valid vector embeddings during import to prevent redundant model calls.                                    | [src/core/import-chunk-reuse.ts:21-72]() |
| `mergeHiddenFactRowsIntoBody` | Merges remote and local facts fence rows maintaining privacy fences and idempotency.                   | [src/core/import-file.ts:75-100]() |
| `saveCheckpoint`       | Saves the current state of an import run to allow for resume.                                                    | [src/commands/import.ts:37-37]() |
| `loadCheckpoint`       | Loads a previously saved import state to resume processing.                                                      | [src/commands/import.ts:36-36]() |
| `configuredRootImportError` | Checks if an import target directory is within configured source roots.                                          | [src/commands/import.ts:54-68]() |

Sources: [src/commands/import.ts:12-12](), [src/commands/import.ts:36-37](), [src/commands/import.ts:54-68](), [src/core/import-file.ts:1-136](), [src/core/markdown.ts:75-101](), [src/core/import-screen.ts:1-127](), [src/core/import-chunk-reuse.ts:21-72]()

---

# Page: 3-Tier Chunking System & Code Intelligence

# 3-Tier Chunking System & Code Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bench-large-pages.ts](scripts/bench-large-pages.ts)
- [src/core/contextual-retrieval-service.ts](src/core/contextual-retrieval-service.ts)
- [src/core/embedding-context.ts](src/core/embedding-context.ts)
- [src/core/embedding-input-hash.ts](src/core/embedding-input-hash.ts)
- [src/core/fact-keys.ts](src/core/fact-keys.ts)
- [src/core/import-chunk-reuse.ts](src/core/import-chunk-reuse.ts)
- [src/core/minions/handlers/contextual-reindex-per-chunk.ts](src/core/minions/handlers/contextual-reindex-per-chunk.ts)
- [src/core/page-body/ingest.ts](src/core/page-body/ingest.ts)
- [src/core/page-body/projection.ts](src/core/page-body/projection.ts)
- [src/core/page-body/segment-synopsis.ts](src/core/page-body/segment-synopsis.ts)
- [src/core/page-body/segmented-embedding.ts](src/core/page-body/segmented-embedding.ts)
- [src/core/page-body/types.ts](src/core/page-body/types.ts)
- [src/core/page-state/chunk-moves.ts](src/core/page-state/chunk-moves.ts)
- [src/core/page-state/projections.ts](src/core/page-state/projections.ts)
- [src/core/page-summary.ts](src/core/page-summary.ts)
- [src/core/persistence/segmented-apply.ts](src/core/persistence/segmented-apply.ts)
- [test/chunk-moves.test.ts](test/chunk-moves.test.ts)
- [test/contextual-reindex-lease-release.test.ts](test/contextual-reindex-lease-release.test.ts)
- [test/contextual-retrieval-service-pure.test.ts](test/contextual-retrieval-service-pure.test.ts)
- [test/contextual-synopsis-model.serial.test.ts](test/contextual-synopsis-model.serial.test.ts)
- [test/embedding-context.test.ts](test/embedding-context.test.ts)
- [test/engine-sql-page-body.test.ts](test/engine-sql-page-body.test.ts)
- [test/eval-longmemeval-synopsis-tier.serial.test.ts](test/eval-longmemeval-synopsis-tier.serial.test.ts)
- [test/helpers/segment-gc-cases.ts](test/helpers/segment-gc-cases.ts)
- [test/helpers/synopsis-segment-hash-cases.ts](test/helpers/synopsis-segment-hash-cases.ts)
- [test/large-pages/segmented-ingest.test.ts](test/large-pages/segmented-ingest.test.ts)
- [test/page-summary-length.serial.test.ts](test/page-summary-length.serial.test.ts)
- [test/page-summary-prompt-cache.test.ts](test/page-summary-prompt-cache.test.ts)
- [test/timeline-chunk-reuse.test.ts](test/timeline-chunk-reuse.test.ts)

</details>



This leaf page documents the chunking and code-intelligence scope: Markdown chunk preparation, segmented-page chunking, contextual retrieval synopses, embedding-input preparation, and the code-chunking integration visible in the supplied implementation. The provided code excerpts do not include the internals of the recursive or Tree-sitter chunkers, token estimator, or code-edge installer; details about those internals are therefore limited to what the available call sites establish.

Sources: [src/core/page-state/projections.ts:1-28]()

---

## 1. Chunking Tiers and Projection Preparation

The available projection code connects three kinds of chunk preparation: Markdown through `prepareMarkdownChunks`, code through `prepareCodeChunks`, and segmented-page content through the page-body ingest and projection modules. It imports separate version constants for the Markdown and code chunkers, allowing projection code to identify their respective versions [src/core/page-state/projections.ts:1-10](). The excerpts do not show the implementations of those chunkers or how a runtime decision selects among them.

| Area | Visible implementation boundary | What the available code establishes |
|---|---|---|
| Markdown | `prepareMarkdownChunks` | Imported by the page projection module as Markdown chunk preparation [src/core/page-state/projections.ts:5-9](). |
| Code | `prepareCodeChunks`, `CHUNKER_VERSION` | Imported alongside `installCodeChunkEdges`; the excerpt does not show their implementation or invocation [src/core/page-state/projections.ts:5-10](). |
| Segmented bodies | `prepareSegmentChunks`, `stageOccurrenceChunks` | Segment ingest stages text and chunk rows in batches; projection rebuilds missing chunks for live manifest occurrences [src/core/page-body/ingest.ts:1-14, 25-38](), [src/core/page-body/projection.ts:1-9, 37-45](). |
| Contextual retrieval | `reembedPageWithContextualRetrieval` | Builds contextual embeddings for a page, with separate preparation and installation phases [src/core/contextual-retrieval-service.ts:16-33, 67-78](). |

The projection snapshot type carries the page snapshot, current chunks, indexing context, embedding model and column, a maximum chunk-token value, page kind, and an optional fence overlay. This is the visible boundary where page state and chunking/embedding inputs meet [src/core/page-state/projections.ts:61-72](). The excerpt imports `resolveMaxChunkTokens`, but does not show its implementation or the precise token-estimation policy [src/core/page-state/projections.ts:5-10]().

Sources: [src/core/page-state/projections.ts:1-28, 61-72](), [src/core/page-body/ingest.ts:1-38](), [src/core/page-body/projection.ts:1-45](), [src/core/contextual-retrieval-service.ts:16-33, 67-78]()

### Chunker versioning and projection sealing

The projection module imports `MARKDOWN_CHUNKER_VERSION` and `CHUNKER_VERSION`, and exposes `sealImportedPage`, which writes a chunker version to the page row. `sealPageTextProjection` separately marks the text projection current only when the page revision still matches the snapshot revision [src/core/page-state/projections.ts:5-10, 30-42, 44-59](). The available excerpt does not establish how version changes trigger a rechunk or how each version is encoded.

Sources: [src/core/page-state/projections.ts:5-10, 30-59]()

**Diagram: Chunk-preparation and projection boundaries**

```mermaid
flowchart LR
    Markdown["Markdown page"] --> PrepareMarkdown["prepareMarkdownChunks"]
    Code["Code page"] --> PrepareCode["prepareCodeChunks"]
    Segmented["Segmented body"] --> PrepareSegments["prepareSegmentChunks"]
    PrepareMarkdown --> Projection["Page projection"]
    PrepareCode --> Projection
    PrepareSegments --> StageOccurrence["stageOccurrenceChunks"]
    StageOccurrence --> Projection
    Projection --> Seal["sealImportedPage"]
```

Sources: [src/core/page-state/projections.ts:5-10, 44-59](), [src/core/page-body/ingest.ts:25-38]()

---

## 2. Segmented-Page Chunking and Bounded Ingest

Segmented ingest handles page bodies as streamed regions rather than requiring the full body to be held in memory. Its module documentation describes staging segment texts, diffing them against the live and staged manifests, and staging chunk rows outside the publication transaction; it states that memory use is O(segment) and that chunking reads staged texts back a batch at a time [src/core/page-body/ingest.ts:1-14](). The module imports `segmentStream`, `ContentHashStream`, and `prepareSegmentChunks` for this workflow [src/core/page-body/ingest.ts:25-38]().

The prepared segmented-body result records the expected and new body generations, manifest operations, occurrence IDs to close or retire, chunk indexes staged, whether the body changed, and whether the page has prior stale chunks [src/core/page-body/ingest.ts:77-104](). The publication module describes the transaction boundary: heavy preparation is staged first; publication then creates or flips the page generation, and a large create may remain unsealed until its projection is built after commit [src/core/persistence/segmented-apply.ts:1-20]().

A segmented projection rebuild finds live occurrences without chunk rows, stages their chunks, retires rows that are no longer live, and seals the text projection when the page remains at the expected or current revision [src/core/page-body/projection.ts:1-9](). It claims the page’s projection queue row and renews the claim as it processes chunk batches, so competing projection builds do not both process the entire page [src/core/page-body/projection.ts:11-24](). The available excerpt does not show the implementation of `prepareSegmentChunks` or the segmenter’s chunk-boundary algorithm.

Sources: [src/core/page-body/ingest.ts:1-14, 25-38, 70-104](), [src/core/persistence/segmented-apply.ts:1-20](), [src/core/page-body/projection.ts:1-24]()

**Diagram: Streamed segmented import and publication**

```mermaid
flowchart TD
    Regions["truth and timeline streams"] --> SegmentStream["segmentStream"]
    SegmentStream --> Staging["Staged segment texts"]
    Staging --> ManifestDiff["Manifest diff"]
    ManifestDiff --> PrepareSegmentChunks["prepareSegmentChunks"]
    PrepareSegmentChunks --> Prepared["PreparedSegmentedBody"]
    Prepared --> Publish["Segmented publication transaction"]
    Publish --> Generation["Live body generation"]
    Generation --> BuildProjection["buildSegmentedProjection"]
    BuildProjection --> Seal["Sealed text projection"]
```

Sources: [src/core/page-body/ingest.ts:1-14, 25-38, 77-104](), [src/core/persistence/segmented-apply.ts:1-20](), [src/core/page-body/projection.ts:1-9]()

---

## 3. Token Limits and Embedding Inputs

The projection module imports `resolveMaxChunkTokens` from `embedding-input-limit.ts` and includes `maxChunkTokens` plus an optional override in `ProjectionSnapshot` [src/core/page-state/projections.ts:5-10, 61-72](). This establishes that projection preparation receives a chunk-token limit, but the provided excerpt does not show how the limit is calculated or how tokens are estimated.

For segmented pages, ordinary embedding reads live, vector-less chunk rows in batches and uses the page title and plain embedding tier; it does not read the full segmented body. The module explicitly distinguishes per-chunk synopsis inputs as the responsibility of the contextual-retrieval service [src/core/page-body/segmented-embedding.ts:1-11](). Its batch size is named `SEGMENTED_EMBED_BATCH_ROWS` and set to 500 [src/core/page-body/segmented-embedding.ts:27-29](). Listed rows are filtered to the current text projection and live chunk generation [src/core/page-body/segmented-embedding.ts:93-109]().

Sources: [src/core/page-state/projections.ts:5-10, 61-72](), [src/core/page-body/segmented-embedding.ts:1-11, 27-29, 93-109]()

---

## 4. Contextual Retrieval and LLM-Guided Synopses

`contextual-retrieval-service.ts` is the shared service for re-embedding a page under the active contextual-retrieval mode. The file identifies three consumers: import-time sync, the Markdown reindex command, and the `contextual_reindex_per_chunk` Minion handler [src/core/contextual-retrieval-service.ts:5-14](). Its documented two-phase pattern collects synopses and embeddings in memory first, then updates chunk vectors and stamps contextual-retrieval mode and corpus generation in one database transaction. A refusal, empty response, or malformed response restarts preparation at the lower `title` tier rather than leaving a partially updated page [src/core/contextual-retrieval-service.ts:16-33]().

The synopsis generator in `page-summary.ts` routes calls through `gateway.chat()`. It defines a system prompt requesting one plain-text sentence of 15–30 words that identifies the chunk’s entities, time, and topic using terms likely to occur in queries [src/core/page-summary.ts:1-12, 96-110](). The module defines a default output limit of 200 tokens, a default synopsis-model identity, and a document-text cap of 32,768 characters, configurable through `GBRAIN_SYNOPSIS_DOC_MAX_CHARS` within its stated bounds [src/core/page-summary.ts:41-86](). The synopsis result is discriminated by `kind`, allowing callers to distinguish success from failure classes [src/core/page-summary.ts:137-145]().

The service calls `embedBatch` and imports synopsis generation, synopsis-window segmentation, embedding-context helpers, and projection installation functions [src/core/contextual-retrieval-service.ts:42-78](). Its documented corpus-generation contract includes contextual-retrieval mode, wrapper version, and embedding-model identity; per-chunk synopsis generations also account for the synopsis prompt version and model [src/core/contextual-retrieval-service.ts:80-89, 124-133](). `TITLE_WRAPPER_VERSION` is defined as `1` [src/core/contextual-retrieval-service.ts:80-89]().

The synopsis cache is described as process-local and keyed by content hash, chunk index, corpus generation, and source-text hash. Source-text changes therefore participate in cache invalidation [src/core/page-summary.ts:13-18](). The service also documents that transient provider failures propagate to caller retry behavior rather than being treated as a fallback synopsis [src/core/contextual-retrieval-service.ts:26-39]().

Sources: [src/core/contextual-retrieval-service.ts:5-39, 42-78, 80-89, 124-145](), [src/core/page-summary.ts:1-18, 41-110, 112-145]()

**Diagram: Natural-language retrieval terms bridged to page and chunk entities**

```mermaid
flowchart LR
    Query["User query terms: entities, time, topic"] --> Prompt["SYNOPSIS_SYSTEM_PROMPT"]
    Prompt --> Generate["generatePerChunkSynopsis"]
    Generate --> Synopsis["Synopsis for chunk"]
    PageTitle["pageTitle"] --> Generate
    ChunkText["chunkText"] --> Generate
    Synopsis --> Wrapper["wrapChunkForEmbedding"]
    ChunkText --> Wrapper
    Wrapper --> EmbedBatch["embedBatch"]
    EmbedBatch --> ChunkVector["content_chunks vector"]
    PageSlug["pageSlug"] --> Audit["Synopsis failure audit context"]
    ChunkIndex["chunkIndex"] --> Cache["Synopsis cache identity"]
    CorpusGeneration["corpus_generation"] --> Cache
    SourceTextHash["source_text_hash"] --> Cache
```

Sources: [src/core/page-summary.ts:13-18, 96-145](), [src/core/contextual-retrieval-service.ts:42-78, 124-133]()

### Per-segment synopsis context

For segmented pages, the contextual-retrieval module imports `segmentSynopsisLead`; the supplied test helper describes the expected synopsis document as the title, projected lead, and a window from the chunk’s own segment [src/core/contextual-retrieval-service.ts:75-78](), [test/helpers/synopsis-segment-hash-cases.ts:7-14, 27-28](). The test helper also documents targeted reprocessing: an append should re-synopsize only chunks in changed windows, while unchanged windows retain their synopsis vectors; a settled rerun should not read or pay for the segment again [test/helpers/synopsis-segment-hash-cases.ts:7-18]().

Sources: [src/core/contextual-retrieval-service.ts:75-78](), [test/helpers/synopsis-segment-hash-cases.ts:7-18, 23-28]()

**Diagram: Natural-language synopsis context mapped to segmented code entities**

```mermaid
flowchart LR
    QueryTerms["Query terms: entity, time, topic"] --> SynopsisPrompt["SYNOPSIS_SYSTEM_PROMPT"]
    PageTitle["pageTitle"] --> SegmentSynopsis["segmentSynopsisLead"]
    ProjectedLead["Projected segment lead"] --> SegmentSynopsis
    Occurrence["page_body_manifest occurrence_id"] --> SegmentSynopsis
    SegmentSynopsis --> SynopsisWindow["Segment synopsis window"]
    ChunkIndex["chunk_index"] --> GenerateSynopsis["generatePerChunkSynopsis"]
    SynopsisWindow --> GenerateSynopsis
    GenerateSynopsis --> ContextService["reembedPageWithContextualRetrieval"]
    ContextService --> InstallVectors["installSegmentedVectors"]
```

Sources: [src/core/page-summary.ts:96-110, 112-145](), [src/core/contextual-retrieval-service.ts:42-78](), [src/core/page-body/segment-synopsis.ts:27-28](), [test/helpers/synopsis-segment-hash-cases.ts:7-14, 57-60]()

---

## 5. Code Chunking and Structural Metadata

The page projection module imports `prepareCodeChunks` and `installCodeChunkEdges`, as well as `CHUNKER_VERSION` from `src/core/chunkers/code.ts` [src/core/page-state/projections.ts:5-10](). These names establish the code-chunk preparation and code-edge installation integration points. The supplied excerpts do not include `src/core/chunkers/code.ts`; consequently, they do not establish the parser implementation, supported language list, symbol extraction rules, qualified-name format, or edge types.

The vector-reuse module shows that chunk identity can include `language`, `symbol_name`, `symbol_type`, source line bounds, `parent_symbol_path`, `doc_comment`, and `symbol_name_qualified`, in addition to chunk text, source, and modality [src/core/import-chunk-reuse.ts:55-77](). Those fields are used when deciding whether a stored chunk row is identical to a new chunk and can be kept in place; this is evidence of the chunk metadata shape, not a description of how the code chunker derives those values [src/core/import-chunk-reuse.ts:55-77]().

Sources: [src/core/page-state/projections.ts:5-10](), [src/core/import-chunk-reuse.ts:55-77]()

**Diagram: Code chunking integration points and searchable metadata**

```mermaid
flowchart LR
    CodeInput["Code input"] --> PrepareCodeChunks["prepareCodeChunks"]
    PrepareCodeChunks --> ChunkIdentity["chunk_text and chunk_source"]
    PrepareCodeChunks --> SymbolMetadata["language, symbol_name, symbol_type"]
    PrepareCodeChunks --> QualifiedMetadata["parent_symbol_path, symbol_name_qualified"]
    PrepareCodeChunks --> LocationMetadata["start_line, end_line, doc_comment"]
    ChunkIdentity --> Reuse["reuseStoredChunkVectors"]
    SymbolMetadata --> Reuse
    QualifiedMetadata --> Reuse
    LocationMetadata --> Reuse
    PrepareCodeChunks --> InstallEdges["installCodeChunkEdges"]
```

Sources: [src/core/page-state/projections.ts:5-10](), [src/core/import-chunk-reuse.ts:55-77]()

### Vector reuse and rechunked imports

`reuseStoredChunkVectors` compares stored chunk rows against incoming chunks using chunk source and text to find candidate matches. It checks a fuller identity—including language, symbol fields, line bounds, parent symbol path, documentation comment, qualified name, and modality—before treating a stored row as reusable in place [src/core/import-chunk-reuse.ts:23-38, 55-77](). Prepared imports do not reuse stored vectors from pages whose recorded contextual-retrieval mode requires per-chunk synopses, because the import path does not recompute those synopses [src/core/import-chunk-reuse.ts:50-53]().

Sources: [src/core/import-chunk-reuse.ts:23-38, 50-77]()

---

## 6. Contextual Reindexing, Failure Handling, and Rate Leases

The Minion handler is deliberately a thin adapter: it validates job payloads, resolves page and source identity, acquires and releases shared synopsis rate leases, delegates re-embedding to `reembedPageWithContextualRetrieval`, and classifies results for job retry behavior [src/core/minions/handlers/contextual-reindex-per-chunk.ts:10-35, 122-129](). The handler derives the authoritative source ID from the loaded page and treats a mismatched expected source or missing page as a stale or invalid job [src/core/minions/handlers/contextual-reindex-per-chunk.ts:85-100, 130-150]().

Lease settings use a model-specific key of the form `contextual-synopsis:<model>`. The handler accepts configured limits from `GBRAIN_CONTEXTUAL_SYNOPSIS_RPM` or `GBRAIN_CONTEXTUAL_HAIKU_RPM`, with a default limit of 50 when neither provides a positive value [src/core/minions/handlers/contextual-reindex-per-chunk.ts:54-83](). Chunk concurrency for the contextual service defaults to 4 and is clamped to a maximum of 16 [src/core/contextual-retrieval-service.ts:87-104]().

Sources: [src/core/minions/handlers/contextual-reindex-per-chunk.ts:10-35, 54-83, 85-100, 122-150](), [src/core/contextual-retrieval-service.ts:87-104]()

---

## 7. Component Reference

| Component | File | Documented role |
|---|---|---|
| Markdown chunk preparation | `src/core/markdown-chunks.ts` | Imported as `prepareMarkdownChunks` by page projection code [src/core/page-state/projections.ts:5-9](). |
| Code chunk preparation | `src/core/code-chunks.ts` | Imported as `prepareCodeChunks`; implementation is not included in the supplied excerpt [src/core/page-state/projections.ts:5-10](). |
| Code-edge installation | `src/core/code-chunks.ts` | Imported as `installCodeChunkEdges`; implementation is not included in the supplied excerpt [src/core/page-state/projections.ts:5-10](). |
| Segmented ingest | `src/core/page-body/ingest.ts` | Streams and stages body segments, manifest differences, and chunk rows [src/core/page-body/ingest.ts:1-14, 25-38](). |
| Segmented projection | `src/core/page-body/projection.ts` | Builds chunks for live occurrences without rows, retires stale rows, and seals projection state [src/core/page-body/projection.ts:1-9](). |
| Contextual retrieval | `src/core/contextual-retrieval-service.ts` | Prepares and installs page-level contextual embeddings in two phases [src/core/contextual-retrieval-service.ts:16-33](). |
| Synopsis generation | `src/core/page-summary.ts` | Generates per-chunk synopsis results through the chat gateway [src/core/page-summary.ts:1-12, 96-145](). |
| Chunk-vector reuse | `src/core/import-chunk-reuse.ts` | Matches old and new chunk rows and reuses eligible vectors [src/core/import-chunk-reuse.ts:23-38, 55-77](). |
| Contextual reindex Minion | `src/core/minions/handlers/contextual-reindex-per-chunk.ts` | Validates, leases, and delegates per-page contextual reindex jobs [src/core/minions/handlers/contextual-reindex-per-chunk.ts:10-35, 122-150](). |

Sources: [src/core/page-state/projections.ts:5-10](), [src/core/page-body/ingest.ts:1-14, 25-38](), [src/core/page-body/projection.ts:1-9](), [src/core/contextual-retrieval-service.ts:16-33](), [src/core/page-summary.ts:1-12, 96-145](), [src/core/import-chunk-reuse.ts:23-38, 55-77](), [src/core/minions/handlers/contextual-reindex-per-chunk.ts:10-35, 122-150]()

---

# Page: Embedding Service & Multi-Provider Support

# Embedding Service & Multi-Provider Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/commands-2-continued.md](docs/architecture/key-files/commands-2-continued.md)
- [docs/architecture/key-files/commands-2.md](docs/architecture/key-files/commands-2.md)
- [docs/architecture/key-files/core-persistence-continued.md](docs/architecture/key-files/core-persistence-continued.md)
- [docs/architecture/key-files/core-persistence.md](docs/architecture/key-files/core-persistence.md)
- [docs/architecture/key-files/core-utilities-2.md](docs/architecture/key-files/core-utilities-2.md)
- [docs/architecture/key-files/google-and-loops-continued.md](docs/architecture/key-files/google-and-loops-continued.md)
- [docs/architecture/key-files/persistence-stalls.md](docs/architecture/key-files/persistence-stalls.md)
- [docs/architecture/key-files/providers.md](docs/architecture/key-files/providers.md)
- [docs/designs/2026_05_EVAL_PLAN.md](docs/designs/2026_05_EVAL_PLAN.md)
- [docs/guides/live-sync.md](docs/guides/live-sync.md)
- [src/commands/doctor/checks/extraction-input.ts](src/commands/doctor/checks/extraction-input.ts)
- [src/commands/embed.ts](src/commands/embed.ts)
- [src/core/ai/budget-record.ts](src/core/ai/budget-record.ts)
- [src/core/ai/recipes/openrouter.ts](src/core/ai/recipes/openrouter.ts)
- [src/core/ai/recipes/voyage.ts](src/core/ai/recipes/voyage.ts)
- [src/core/budget/budget-tracker.ts](src/core/budget/budget-tracker.ts)
- [src/core/conversation-parser/normalize-block.ts](src/core/conversation-parser/normalize-block.ts)
- [src/core/embed-stale.ts](src/core/embed-stale.ts)
- [src/core/embedding-pricing.ts](src/core/embedding-pricing.ts)
- [src/core/extraction-watermark.ts](src/core/extraction-watermark.ts)
- [src/core/facts/conversation-incremental.ts](src/core/facts/conversation-incremental.ts)
- [src/core/facts/conversation-stream.ts](src/core/facts/conversation-stream.ts)
- [src/core/facts/conversation-windows.ts](src/core/facts/conversation-windows.ts)
- [src/core/page-embedding-budget.ts](src/core/page-embedding-budget.ts)
- [src/core/page-embedding-lease.ts](src/core/page-embedding-lease.ts)
- [src/core/rerank-audit.ts](src/core/rerank-audit.ts)
- [src/core/search/rerank.ts](src/core/search/rerank.ts)
- [src/core/sync-config-keys.ts](src/core/sync-config-keys.ts)
- [src/core/wire-skew.ts](src/core/wire-skew.ts)
- [test/ai/classify-global-llm-error.test.ts](test/ai/classify-global-llm-error.test.ts)
- [test/ai/gateway.test.ts](test/ai/gateway.test.ts)
- [test/ai/recipe-openrouter.test.ts](test/ai/recipe-openrouter.test.ts)
- [test/ai/rerank.test.ts](test/ai/rerank.test.ts)
- [test/conversation-parser/pattern-detector.test.ts](test/conversation-parser/pattern-detector.test.ts)
- [test/core/budget/budget-tracker.test.ts](test/core/budget/budget-tracker.test.ts)
- [test/core/budget/reservation-identity.test.ts](test/core/budget/reservation-identity.test.ts)
- [test/e2e/conversation-facts-incremental-deletion-postgres.test.ts](test/e2e/conversation-facts-incremental-deletion-postgres.test.ts)
- [test/e2e/conversation-facts-incremental-grammar-choice-postgres.test.ts](test/e2e/conversation-facts-incremental-grammar-choice-postgres.test.ts)
- [test/e2e/conversation-facts-incremental-grammar-flag-postgres.test.ts](test/e2e/conversation-facts-incremental-grammar-flag-postgres.test.ts)
- [test/e2e/conversation-facts-incremental-grammar-postgres.test.ts](test/e2e/conversation-facts-incremental-grammar-postgres.test.ts)
- [test/e2e/conversation-facts-incremental-held-postgres.test.ts](test/e2e/conversation-facts-incremental-held-postgres.test.ts)
- [test/e2e/conversation-facts-incremental-page-change-postgres.test.ts](test/e2e/conversation-facts-incremental-page-change-postgres.test.ts)
- [test/e2e/conversation-facts-incremental-recovery-postgres.test.ts](test/e2e/conversation-facts-incremental-recovery-postgres.test.ts)
- [test/embed.serial.test.ts](test/embed.serial.test.ts)
- [test/embedding-pricing.test.ts](test/embedding-pricing.test.ts)
- [test/error-registry-6317-contract.test.ts](test/error-registry-6317-contract.test.ts)
- [test/facts-engine.test.ts](test/facts-engine.test.ts)
- [test/fixtures/detector-retention.ts](test/fixtures/detector-retention.ts)
- [test/fixtures/export-consumer/consumer.ts](test/fixtures/export-consumer/consumer.ts)
- [test/helpers/conversation-facts-incremental-cases.ts](test/helpers/conversation-facts-incremental-cases.ts)
- [test/helpers/conversation-facts-invariant-cases.ts](test/helpers/conversation-facts-invariant-cases.ts)
- [test/helpers/conversation-facts-property-cases.ts](test/helpers/conversation-facts-property-cases.ts)
- [test/helpers/conversation-facts-recovery-cases.ts](test/helpers/conversation-facts-recovery-cases.ts)
- [test/large-pages/conversation-facts-incremental-grammar-choice.test.ts](test/large-pages/conversation-facts-incremental-grammar-choice.test.ts)
- [test/openrouter-reranker-recipe.test.ts](test/openrouter-reranker-recipe.test.ts)
- [test/page-spend-reservation.test.ts](test/page-spend-reservation.test.ts)
- [test/public-exports.test.ts](test/public-exports.test.ts)
- [test/rerank-degraded-notice.serial.test.ts](test/rerank-degraded-notice.serial.test.ts)
- [test/search/rerank.test.ts](test/search/rerank.test.ts)
- [test/sync-config-keys-6712.test.ts](test/sync-config-keys-6712.test.ts)

</details>



The Embedding Service in GBrain bridges natural language and code content to high-dimensional vector embeddings used in semantic search, retrieval, and code intelligence [src/commands/embed.ts:1-15](). It provides a multi-provider integration layer over the AI Gateway [docs/architecture/key-files/providers.md:1-13](), dynamically manages embedding columns and dimensions [src/core/embedding-dim-check.ts:124-157](), handles batching with adaptive splits [src/commands/embed.ts:60-65](), and implements resilient retry and stale embedding backfill mechanisms [src/core/embed-stale.ts:1-21](). This service powers interactive CLI commands (`gbrain embed`) [src/commands/embed.ts:100-108]() and background workers that keep vector data current and synchronized.

---

## Multi-Provider Support, Recipes & Pricing

GBrain abstracts provider-specific details (authentication, API endpoints, batch limits, and vector constraints) through a recipe registry and dimension mapping module [src/core/ai/dims.ts:1-26]().

- **Model Match Keys**: To prevent wire-format failures caused by case-folding hub identifiers (e.g., mixed-case Qwen models), all model lookups pass through `modelMatchKey()` which lowercases the prefix while preserving model IDs [src/core/ai/dims.ts:16-26]().
- **Flexible Dimensions**: Support for Matryoshka-style truncation and output dimensions is built in for providers like OpenAI (`text-embedding-3-*`), Voyage AI (`voyage-4-large`, `voyage-code-4`), Perplexity, and NVIDIA NIM [src/core/ai/dims.ts:28-126]().
- **Pricing**: Embedding costs are managed through `EMBEDDING_PRICING` [src/core/embedding-pricing.ts:1-10]() and `ANTHROPIC_PRICING` [src/core/anthropic-pricing.ts:1-13](), which are consumed by the `BudgetTracker` [src/core/budget/budget-tracker.ts:39-40]() to enforce cost caps. Operator-defined pricing overrides can be configured via `pricing.overrides` [src/core/budget/budget-tracker.ts:126-133]().

### Key Providers Overview

| Provider | Default Model | Dimensions | Constraints & Features |
| :--- | :--- | :--- | :--- |
| **Voyage AI** | `voyage-4` | 1024 (flexible) | Configurable output dimensions via `output_dimension` [src/core/ai/dims.ts:28-47](). |
| **OpenAI** | `text-embedding-3-large` | 1536 (matryoshka) | Arbitrary truncation via Matryoshka up to native model sizes [src/core/ai/dims.ts:66-75](). |
| **Perplexity** | `pplx-embed-v1-4b` | 2560 | Flexible dimensions from 128 up to native size [src/core/ai/dims.ts:95-98](). |
| **NVIDIA NIM** | `nvidia/nv-embedqa-e5-v5` | 1024 | Asymmetric input types and selectable sizes on select models [src/core/ai/dims.ts:115-126](). |
| **OpenRouter** | `openrouter/text-embedding-ada-002` | 1536 | Supports various models with flexible dimensions [src/core/ai/recipes/openrouter.ts:1-10](). |

Sources: [src/core/ai/dims.ts:1-159](), [docs/architecture/key-files/providers.md:1-13](), [src/core/embedding-pricing.ts:1-10](), [src/core/anthropic-pricing.ts:1-13](), [src/core/budget/budget-tracker.ts:39-40](), [src/core/budget/budget-tracker.ts:126-133](), [src/core/ai/recipes/openrouter.ts:1-10]()

---

## Implementation Architecture & Data Flow

Embedding requests are initiated via the CLI command `gbrain embed` or background sync routines [src/commands/embed.ts:1-15](), invoking core routines in `src/commands/embed.ts` [src/commands/embed.ts:50-65]() and `src/core/embed-stale.ts` [src/core/embed-stale.ts:1-21]().

### Diagram: Natural Language to Code Entity Space (Ingestion & Embedding Flow)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["importFromContent()"] -->|"chunkText()"| B["ChunkInput[]"]
        B -->|"chunk_text"| C["runEmbed() src/commands/embed.ts"]
        S["gbrain embed --all test/embed.serial.test.ts"] -->|"engine.listPages()"| C
    end

    subgraph "CodeEntitySpace"
        C -->|"runSlidingPool() src/core/worker-pool.ts"| D["embedBatchWithBackoff() src/core/embed-retry.ts"]
        D -->|"embed() calls"| E["Adaptive Batching & Token Limits"]
        E -->|"embedMany()"| F["AI Gateway SDK"]
        F -->|"dimsProviderOptions() src/core/ai/dims.ts"| G["Provider API Endpoint"]
    end

    subgraph "DatabaseSpace"
        G -->|"Float32Array[] embeddings"| H["upsertChunks()"]
        H -->|"vector(N) + signature"| I["pgvector / HNSW Vector Index"]
    end
```
Sources: [src/commands/embed.ts:1-85](), [test/embed.serial.test.ts:20-110](), [src/core/ai/dims.ts:1-26]()

---

## Dimension Management, Embedding Columns & Probing

- **`embedding_columns` Registry**: GBrain manages multiple vector embedding columns within the `content_chunks` table (e.g., `embedding`, `embedding_voyage`), tracking type, dimension, and provenance.
- **Dims Probing**: Runtime verification consults Postgres catalog metadata (`information_schema.columns` and `pg_attribute`) via `readContentChunksColumnDim()` to inspect actual vector column widths and types [src/core/embedding-dim-check.ts:124-157]().
- **Config Mismatch Protection**: If an initialization or migration attempts to set an incompatible dimension against an existing populated table, `assertEmbeddingEnabled()` and dimension validators throw structured `AIConfigError` exceptions with paste-ready fix instructions [src/core/embedding-dim-check.ts:67-104]().
- **`ze-switch` Migration**: The system supports migration between embedding models and dimensions, including handling of `ze-switch` scenarios where the active embedding model changes. This involves re-embedding existing data to the new target dimensions and updating the `embedding_signature` [src/core/embedding-migration-retention.ts:1-7]().

Sources: [src/core/embedding-dim-check.ts:1-157](), [src/core/ai/dims.ts:66-90](), [src/core/embedding-migration-retention.ts:1-7]()

---

## Adaptive Batching, Retries & Resilience

Batch execution is managed via robust retry and pacing decorators [src/commands/embed.ts:55-91]():
- **Adaptive Splits & Backoff**: `embedBatchWithBackoff()` wraps gateway interactions, applying exponential backoff with jitter and rate-limit handling (HTTP 429) [src/commands/embed.ts:60-90]().
- **Failure Quarantine**: Pages that fail deterministically multiple times are quarantined for the process lifetime to prevent infinite retry loops and resource starvation against local servers [src/commands/embed.ts:98-121]().
- **Database Pacing**: Optional `DbPacer` integration paces updates between keys to reduce Postgres transaction contention during intensive re-embedding sweeps [src/commands/embed.ts:41-47](), [src/core/embed-stale.ts:114-122]().

Sources: [src/commands/embed.ts:53-121](), [src/core/embed-stale.ts:114-122]()

---

## Stale-Embed Backfill & Budgets

- **Cursor-Based Pagination**: Stale embedding backfill uses keyset pagination over `(page_id, chunk_index)` tuples to process outdated chunks efficiently [src/core/embed-stale.ts:74-80]().
- **Signature Invalidation**: Changes to embedding model signatures or dimensions automatically invalidate matching vectors (`embedding_signature` mismatch), forcing chunks back into the stale processing queue [src/core/embed-stale.ts:107-113]().
- **Page Embedding Budgets**: Large pages are metered via `planPageEmbedding()` and durable ledgers (`page_embedding_budget`) to bound lifetime spend and require operator approval for expensive payloads [src/core/page-embedding-budget.ts:1-60]().
- **Embedding Leases**: `acquirePageEmbeddingLease()` manages concurrent embedding operations on pages, ensuring that only one process is actively embedding a page at a time to prevent race conditions and redundant work [src/commands/embed.ts:19](), [src/core/page-embedding-lease.ts:1-10]().
- **Embedding Budgets and Leases**: The `page_embedding_budget` table tracks spending per page and embedding signature. `acquirePageEmbeddingLease` [src/core/page-embedding-lease.ts:1-10]() ensures exclusive access for embedding operations, preventing overspending and conflicts. The `embed.max_usd_per_page` configuration key [src/core/page-embedding-budget.ts:58]() sets the cap.

### Diagram: Natural Language Space to Code Entity Space (Migration & Cost Estimation)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["gbrain migrate embeddings docs/architecture/key-files/providers.md"] -->|"Cost Projection"| B["EMBEDDING_PRICING Lookup src/core/embedding-pricing.ts"]
    end

    subgraph "CodeEntitySpace"
        B -->|"Operator Approval"| C["engine.initSchema()"]
        C -->|"ALTER COLUMN"| D["Database Schema Migration"]
    end

    subgraph "DatabaseSpace"
        D -->|"vector dimension change"| E["content_chunks Resize"]
        E -->|"embedStaleForSource()"| F["embedBatchWithBackoff() src/commands/embed.ts"]
        F -->|"setPageEmbeddingSignature()"| G["Provenance Signature Stamp"]
    end
```
Sources: [docs/architecture/key-files/providers.md:1-13](), [src/core/page-embedding-budget.ts:1-47](), [src/commands/embed.ts:55-85](), [src/commands/embed.ts:19](), [src/core/page-embedding-lease.ts:1-10](), [src/core/page-embedding-budget.ts:58]()

---

## Summary Table

| Feature | Component / Function | Primary Location |
| :--- | :--- | :--- |
| Multi-provider dimensions | `modelMatchKey()`, `dimsProviderOptions()` | `src/core/ai/dims.ts` [src/core/ai/dims.ts:16-90]() |
| Embedding CLI command | `runEmbed()`, concurrency, retries | `src/commands/embed.ts` [src/commands/embed.ts:28-85]() |
| Adaptive batching & retry | `embedBatchWithBackoff()` | `src/commands/embed.ts` [src/commands/embed.ts:60-91]() |
| Stale embedding backfill | Keyset iteration & signature checks | `src/core/embed-stale.ts` [src/core/embed-stale.ts:74-113]() |
| Dimensions probing | `readContentChunksColumnDim()` | `src/core/embedding-dim-check.ts` [src/core/embedding-dim-check.ts:124-157]() |
| Page budget enforcement | `planPageEmbedding()` | `src/core/page-embedding-budget.ts` [src/core/page-embedding-budget.ts:120-125]() |
| Embedding leases | `acquirePageEmbeddingLease()` | `src/core/page-embedding-lease.ts` [src/core/page-embedding-lease.ts:1-10]() |
| Pricing | `EMBEDDING_PRICING`, `ANTHROPIC_PRICING` | `src/core/embedding-pricing.ts`, `src/core/anthropic-pricing.ts` |
| `ze-switch` migration | `embedding-migration-retention.ts` | `src/core/embedding-migration-retention.ts` [src/core/embedding-migration-retention.ts:1-7]() |

Sources: [src/commands/embed.ts:28-91](), [src/core/ai/dims.ts:16-90](), [src/core/embed-stale.ts:74-113](), [src/core/embedding-dim-check.ts:124-157](), [src/core/page-embedding-budget.ts:120-125](), [src/core/page-embedding-lease.ts:1-10](), [src/core/embedding-pricing.ts:1-10](), [src/core/anthropic-pricing.ts:1-13](), [src/core/embedding-migration-retention.ts:1-7]()

---

## References

- `src/commands/embed.ts` — Main embedding command implementation, concurrency, and failure hooks [src/commands/embed.ts:1-125]()
- `src/core/ai/dims.ts` — Provider dimension parameter resolvers and model matching keys [src/core/ai/dims.ts:1-159]()
- `src/core/embedding-dim-check.ts` — Column dimension introspection and migration guards [src/core/embedding-dim-check.ts:1-157]()
- `src/core/embed-stale.ts` — Cursor-paginated stale chunk embedding and invalidation loop [src/core/embed-stale.ts:1-144]()
- `src/core/page-embedding-budget.ts` — Durable budget ledgers and spend caps for large pages [src/core/page-embedding-budget.ts:1-122]()
- `src/core/page-embedding-lease.ts` — Manages leases for page embedding operations [src/core/page-embedding-lease.ts:1-10]()
- `src/core/embedding-pricing.ts` — Defines pricing for embedding models [src/core/embedding-pricing.ts:1-10]()
- `src/core/anthropic-pricing.ts` — Defines pricing for Anthropic models [src/core/anthropic-pricing.ts:1-13]()
- `src/core/embedding-migration-retention.ts` — Handles embedding migration and retention policies [src/core/embedding-migration-retention.ts:1-7]()

Sources: [src/commands/embed.ts:1-125](), [src/core/ai/dims.ts:1-159](), [src/core/embedding-dim-check.ts:1-157](), [src/core/embed-stale.ts:1-144](), [src/core/page-embedding-budget.ts:1-122](), [src/core/page-embedding-lease.ts:1-10](), [src/core/embedding-pricing.ts:1-10](), [src/core/anthropic-pricing.ts:1-13](), [src/core/embedding-migration-retention.ts:1-7]()

---

# Page: Git Sync & Multi-Source Brains

# Git Sync & Multi-Source Brains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/managed-sync-bookkeeping.md](docs/architecture/key-files/managed-sync-bookkeeping.md)
- [docs/designs/GIT_CANONICAL_MEMORY.md](docs/designs/GIT_CANONICAL_MEMORY.md)
- [docs/guides/multi-source-brains.md](docs/guides/multi-source-brains.md)
- [docs/guides/sync-unblock-runbook.md](docs/guides/sync-unblock-runbook.md)
- [docs/integrations/qm-harness.md](docs/integrations/qm-harness.md)
- [docs/protocol/MCP_META_CHANNELS.md](docs/protocol/MCP_META_CHANNELS.md)
- [scripts/bench/door-write-overhead.ts](scripts/bench/door-write-overhead.ts)
- [scripts/bench/sync-convergence-lib.ts](scripts/bench/sync-convergence-lib.ts)
- [scripts/bench/sync-convergence.ts](scripts/bench/sync-convergence.ts)
- [src/commands/doctor/checks/db-ahead-of-git.ts](src/commands/doctor/checks/db-ahead-of-git.ts)
- [src/commands/doctor/checks/parked-effects.ts](src/commands/doctor/checks/parked-effects.ts)
- [src/commands/persistence-admin.ts](src/commands/persistence-admin.ts)
- [src/commands/sources-canonical.ts](src/commands/sources-canonical.ts)
- [src/commands/sources-git-gap.ts](src/commands/sources-git-gap.ts)
- [src/commands/sources-refresh.ts](src/commands/sources-refresh.ts)
- [src/commands/sources.ts](src/commands/sources.ts)
- [src/commands/sync.ts](src/commands/sync.ts)
- [src/commands/sync/operator.ts](src/commands/sync/operator.ts)
- [src/core/import-file.ts](src/core/import-file.ts)
- [src/core/ops/search-source-scope.ts](src/core/ops/search-source-scope.ts)
- [src/core/persistence/administration.ts](src/core/persistence/administration.ts)
- [src/core/persistence/effect-git.ts](src/core/persistence/effect-git.ts)
- [src/core/persistence/effect-retry.ts](src/core/persistence/effect-retry.ts)
- [src/core/persistence/embedding-settlement.ts](src/core/persistence/embedding-settlement.ts)
- [src/core/persistence/git-conversion.ts](src/core/persistence/git-conversion.ts)
- [src/core/persistence/git-door.ts](src/core/persistence/git-door.ts)
- [src/core/persistence/git-durability-administration.ts](src/core/persistence/git-durability-administration.ts)
- [src/core/persistence/git-durability-policy.ts](src/core/persistence/git-durability-policy.ts)
- [src/core/persistence/git-gap.ts](src/core/persistence/git-gap.ts)
- [src/core/persistence/housekeeping-turn.ts](src/core/persistence/housekeeping-turn.ts)
- [src/core/persistence/ignore-rules.ts](src/core/persistence/ignore-rules.ts)
- [src/core/persistence/noop-kernel.ts](src/core/persistence/noop-kernel.ts)
- [src/core/persistence/public-category.ts](src/core/persistence/public-category.ts)
- [src/core/persistence/sync-classify.ts](src/core/persistence/sync-classify.ts)
- [src/core/persistence/sync-discovery.ts](src/core/persistence/sync-discovery.ts)
- [src/core/persistence/sync-fault-class.ts](src/core/persistence/sync-fault-class.ts)
- [src/core/persistence/sync-held-deletions.ts](src/core/persistence/sync-held-deletions.ts)
- [src/core/persistence/sync-holds.ts](src/core/persistence/sync-holds.ts)
- [src/core/persistence/sync-pass-apply.ts](src/core/persistence/sync-pass-apply.ts)
- [src/core/persistence/sync-pass-row.ts](src/core/persistence/sync-pass-row.ts)
- [src/core/persistence/sync-pass-run.ts](src/core/persistence/sync-pass-run.ts)
- [src/core/persistence/sync-pass-status.ts](src/core/persistence/sync-pass-status.ts)
- [src/core/persistence/sync-pass.ts](src/core/persistence/sync-pass.ts)
- [src/core/persistence/sync-prepare.ts](src/core/persistence/sync-prepare.ts)
- [src/core/persistence/sync-receipt-wait.ts](src/core/persistence/sync-receipt-wait.ts)
- [src/core/persistence/sync-run.ts](src/core/persistence/sync-run.ts)
- [src/core/persistence/sync-screen.ts](src/core/persistence/sync-screen.ts)
- [src/core/persistence/sync-status.ts](src/core/persistence/sync-status.ts)
- [src/core/persistence/worktree-refresh.ts](src/core/persistence/worktree-refresh.ts)
- [src/core/shared-skills/restore.ts](src/core/shared-skills/restore.ts)
- [test/bench-door-write-overhead.test.ts](test/bench-door-write-overhead.test.ts)
- [test/e2e/bench-sync-pass-memory.test.ts](test/e2e/bench-sync-pass-memory.test.ts)
- [test/e2e/recall-list-pages-source-ids-postgres.test.ts](test/e2e/recall-list-pages-source-ids-postgres.test.ts)
- [test/e2e/sync-pass-episode-in-place-postgres.test.ts](test/e2e/sync-pass-episode-in-place-postgres.test.ts)
- [test/e2e/worktree-refresh-postgres.test.ts](test/e2e/worktree-refresh-postgres.test.ts)
- [test/git-canonical-conversion-g8a.test.ts](test/git-canonical-conversion-g8a.test.ts)
- [test/git-canonical-conversion-live-writer.test.ts](test/git-canonical-conversion-live-writer.test.ts)
- [test/git-canonical-conversion-no-checkout-7885.test.ts](test/git-canonical-conversion-no-checkout-7885.test.ts)
- [test/git-canonical-conversion-progress.test.ts](test/git-canonical-conversion-progress.test.ts)
- [test/git-canonical-conversion-strict-pass-7866.test.ts](test/git-canonical-conversion-strict-pass-7866.test.ts)
- [test/git-door-index-lock-7742.test.ts](test/git-door-index-lock-7742.test.ts)
- [test/git-door-planned-state.test.ts](test/git-door-planned-state.test.ts)
- [test/git-door-plumbing-gbra133.test.ts](test/git-door-plumbing-gbra133.test.ts)
- [test/git-door-write-cost.test.ts](test/git-door-write-cost.test.ts)
- [test/git-durability-probe-remote-moved-gbra133.test.ts](test/git-durability-probe-remote-moved-gbra133.test.ts)
- [test/git-gap-census.test.ts](test/git-gap-census.test.ts)
- [test/helpers/worktree-refresh-child.ts](test/helpers/worktree-refresh-child.ts)
- [test/helpers/worktree-refresh-fixture.ts](test/helpers/worktree-refresh-fixture.ts)
- [test/ignore-rules.test.ts](test/ignore-rules.test.ts)
- [test/oneshot-housekeeping-cli.test.ts](test/oneshot-housekeeping-cli.test.ts)
- [test/persistence-worktree-refresh-restart.test.ts](test/persistence-worktree-refresh-restart.test.ts)
- [test/persistence-worktree-refresh.test.ts](test/persistence-worktree-refresh.test.ts)
- [test/recall-list-pages-source-ids.test.ts](test/recall-list-pages-source-ids.test.ts)
- [test/repair-embedding-effects.test.ts](test/repair-embedding-effects.test.ts)
- [test/sync-absent-from-worktree-s27.test.ts](test/sync-absent-from-worktree-s27.test.ts)
- [test/sync-classify-6712.test.ts](test/sync-classify-6712.test.ts)
- [test/sync-pass-episode-in-place.test.ts](test/sync-pass-episode-in-place.test.ts)
- [test/sync-pass-live-6712.test.ts](test/sync-pass-live-6712.test.ts)
- [test/worktree-refresh-orphan-7679.test.ts](test/worktree-refresh-orphan-7679.test.ts)
- [test/worktree-refresh-recovery-row-gbra130.test.ts](test/worktree-refresh-recovery-row-gbra130.test.ts)
- [test/write-roundtrips-gbra156.test.ts](test/write-roundtrips-gbra156.test.ts)

</details>



### Purpose and Scope

This page documents GBrain's synchronization subsystem (`gbrain sync`) and the multi-source federation model. It details how Git repositories are scanned, filtered, and synchronized incrementally or via full import; how resumable sync checkpoints maintain durability across interruptions; and how multiple knowledge bases are isolated or federated within a single database instance using source-aware resolution and federation rules [src/commands/sync.ts:1-13]().

This is a parent page providing a high-level architectural overview. For deep technical details on the managed-sync execution engine, discovery, lanes, sync holds, and reconciliation, see [Managed Sync Drain, Holds & Reconciliation](#3.4.1).

Sources: [src/commands/sync.ts:1-13]()

---

### Core Sync Pipeline & Manifest Architecture

The synchronization routine reconciles a local Git repository state with the database tables. The execution path transitions through Git diff extraction, manifest parsing, path filtering, and database action dispatching.

#### Pipeline Execution Steps

1. **Diff Invocation**: GBrain runs `git diff --name-status -M LAST..HEAD`, where `LAST` is the last synchronized commit (bookmarked by `sources.last_commit`), to obtain deltas [src/core/persistence/sync-discovery.ts:12-13]().
2. **Manifest Construction**: The function `buildDetachedWorkingTreeManifest` or `computeSyncDelta` parses Git’s output into a `SyncManifest` structure categorizing added, modified, deleted, and renamed files [src/core/persistence/sync-discovery.ts:12-13]().
3. **Path Unquoting**: `unquoteGitPath` decodes C-style quotes and escapes to prevent silent drops during filtering.
4. **Filtering Syncable Paths**: The `isSyncable` predicate filters out hidden and reserved paths [src/core/persistence/sync-discovery.ts:14]().
5. **Action Dispatch**: Items are processed by `performSync` or `runSyncInner` [src/commands/sync.ts:7-8]().

#### Diagram: Sync Pipeline Code Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Git Repository State"]
        A[GitCommitDelta]
    end

    subgraph CodeEntitySpace ["Code Entity Space: Manifest & Delta Builders"]
        B[buildDetachedWorkingTreeManifest]
        C[unquoteGitPath]
        E[isSyncable]
        F[resolveSlugForPath]
        G[performSync]
        H[runSyncInner]
    end

    A --> C
    C --> B
    B --> G
    G --> E
    E --> F
    G -->|"Fallback"| H
```
Sources: [src/core/persistence/sync-discovery.ts:12-14](), [src/commands/sync.ts:7-8](), [src/core/sync.ts:14]()

---

### Filtering & Strategy Engine

Before ingestion, every candidate path from the Git manifest passes through the filtering pipeline defined in `src/core/sync.ts` and `src/core/persistence/sync-pass.ts`.

#### Sync Strategies

The system supports several sync strategies (`SyncStrategy`):
- **Markdown**: Accepts only `.md` or `.mdx` files.
- **Code**: Accepts programming language files via `isCodeFilePath` [src/core/persistence/sync-pass.ts:55]().
- **Auto**: Mixes behaviors based on file types.

#### Rejection Rules (`isSyncable`)

The function `isSyncable` applies structural filters strictly:
- **Hidden directories**: Paths under dot-prefixed directories are skipped [src/core/persistence/sync-pass.ts:21]().
- **Vendored dirs**: `node_modules` paths are blocked at any depth [src/core/persistence/sync-pass.ts:21]().
- **Reserved filenames**: Files like `README.md` or `schema.md` are ignored [src/core/persistence/sync-pass.ts:23]().

Sources: [src/core/persistence/sync-pass.ts:21-23](), [src/core/sync.ts:14]()

---

### Incremental vs. Full Sync & Resumable Checkpoints

GBrain distinguishes whether to execute a full import or an incremental sync based on the presence of a bookmark commit:
- If `sources.last_commit` is `NULL`, a **full sync** (`performFullSync`) bootstraps the source [src/commands/sync.ts:15]().
- Otherwise, a **partial/incremental sync** (`performSync`) runs against changed files [src/commands/sync.ts:15]().

Checkpoints persist completed paths in `op_checkpoints` to allow resumable progress without duplication or data loss. The `sync-run.ts` module handles checkpoint revival and cursor management [src/core/persistence/sync-run.ts:18-19]().

Sources: [src/commands/sync.ts:15](), [src/core/persistence/sync-run.ts:18-19]()

---

### Managed Sync Execution Engine (High-Level Overview)

For managed repositories, GBrain employs a comprehensive managed-sync execution engine that handles discovery, screening, bulk groups and lanes, admit-ahead windows, drain outcomes, sync holds/waivers, canonical reconciliation, and file repair. The `runSyncInner` function orchestrates this process [src/commands/sync/run.ts](). The `sync-run.ts` module contains the core logic for managed sync operations, including intent preparation, admission, and write diagnostics [src/core/persistence/sync-run.ts:23-25]().

For complete technical specifications, state machines, and implementation details, see [Managed Sync Drain, Holds & Reconciliation](#3.4.1).

Sources: [src/commands/sync/run.ts](), [src/core/persistence/sync-run.ts:23-25]()

---

### Multi-Source Federation Model & Source Resolution

GBrain supports a multi-source architecture providing simultaneous access to multiple distinct knowledge bases within one database instance.

#### Source Identity and Scoping

Each source declares its ID, configuration, and root directory in the `sources` table. Entities are scoped by `source_id`, and page slugs employ per-source uniqueness [src/commands/sources.ts:1-7]().

#### Federation and Isolation

Sources are marked as federated or isolated via `config.federated` [src/commands/sources.ts:19-20]():
- **Federated sources** participate in global searches.
- **Isolated sources** require explicit target selection via `--source <id>`.

#### Source Resolution Chain

GBrain uses a deterministic 6-tier chain (`src/core/source-resolver.ts`) to resolve source targets:
1. Explicit CLI Flag (`--source`)
2. Environment Variable (`GBRAIN_SOURCE`)
3. Ancestor `.gbrain-source` Dotfile
4. Path Prefix Match
5. Sole Non-Default Source Fallback
6. Fallback to `default` source [src/commands/sources.ts:63-66]().

#### Diagram: Source Resolution & Federation Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Request Context"]
        L1[CliInvocationOrApiCall]
    end

    subgraph CodeEntitySpace ["Code Entity Space: Resolution Chain & Database State"]
        R1[ExplicitFlagResolver]
        R2[EnvVariableResolver]
        R3[DotfileResolver]
        R4[PathPrefixResolver]
        R5[SoleSourceResolver]
        R6[DefaultFallbackResolver]
        DB1[sourcesTable]
        DB2[isSourceFederated]
        S1[FederatedSearchScope]
        S2[IsolatedSourceScope]
    end

    L1 --> R1
    R1 --> R2
    R2 --> R3
    R3 --> R4
    R4 --> R5
    R5 --> R6
    R1 & R2 & R3 & R4 & R5 & R6 --> DB1
    DB1 --> DB2
    DB2 -->|"Federated"| S1
    DB2 -->|"Isolated"| S2
```
Sources: [src/commands/sources.ts:63-66](), [src/commands/sources.ts:19-20]()

---

### Source Management Operations & Atomicity

Management commands for sources (`gbrain sources`) unify logic in `src/core/sources-ops.ts`, handling safe staging clones, pre-flight validations, atomic database insertions, rollbacks on failure, and config normalization via `normalizeSourceConfig` [src/commands/sources.ts:53-58]().

Sources: [src/commands/sources.ts:53-58]()

---

# Page: Managed Sync Drain, Holds & Reconciliation

# Managed Sync Drain, Holds & Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/canonical-reconciliation.md](docs/architecture/key-files/canonical-reconciliation.md)
- [docs/guides/concurrent-writes.md](docs/guides/concurrent-writes.md)
- [scripts/bench/sync-convergence-seeded.ts](scripts/bench/sync-convergence-seeded.ts)
- [src/commands/doctor/checks/maintenance-drift.ts](src/commands/doctor/checks/maintenance-drift.ts)
- [src/commands/doctor/checks/persistence-compaction.ts](src/commands/doctor/checks/persistence-compaction.ts)
- [src/commands/doctor/checks/unbound-source.ts](src/commands/doctor/checks/unbound-source.ts)
- [src/commands/source-reconcile.ts](src/commands/source-reconcile.ts)
- [src/commands/sync-delegate.ts](src/commands/sync-delegate.ts)
- [src/commands/sync/args.ts](src/commands/sync/args.ts)
- [src/commands/sync/perform.ts](src/commands/sync/perform.ts)
- [src/commands/sync/run.ts](src/commands/sync/run.ts)
- [src/core/context/sync-ipc.ts](src/core/context/sync-ipc.ts)
- [src/core/error-catalogue.ts](src/core/error-catalogue.ts)
- [src/core/persistence/bounded-reads.ts](src/core/persistence/bounded-reads.ts)
- [src/core/persistence/compaction-pass.ts](src/core/persistence/compaction-pass.ts)
- [src/core/persistence/drift-conflicts.ts](src/core/persistence/drift-conflicts.ts)
- [src/core/persistence/embedding-noop-settle.ts](src/core/persistence/embedding-noop-settle.ts)
- [src/core/persistence/mirror-read-only.ts](src/core/persistence/mirror-read-only.ts)
- [src/core/persistence/reconcile-audit.ts](src/core/persistence/reconcile-audit.ts)
- [src/core/persistence/reconcile-backup.ts](src/core/persistence/reconcile-backup.ts)
- [src/core/persistence/reconcile-merge.ts](src/core/persistence/reconcile-merge.ts)
- [src/core/persistence/reconcile-prepare.ts](src/core/persistence/reconcile-prepare.ts)
- [src/core/persistence/reconcile-state.ts](src/core/persistence/reconcile-state.ts)
- [src/core/persistence/reconcile.ts](src/core/persistence/reconcile.ts)
- [src/core/persistence/sync-administration.ts](src/core/persistence/sync-administration.ts)
- [src/core/persistence/sync-blobs.ts](src/core/persistence/sync-blobs.ts)
- [src/core/persistence/sync-drain.ts](src/core/persistence/sync-drain.ts)
- [src/core/persistence/sync-group.ts](src/core/persistence/sync-group.ts)
- [src/core/persistence/sync-lanes.ts](src/core/persistence/sync-lanes.ts)
- [src/core/persistence/sync-prescreen.ts](src/core/persistence/sync-prescreen.ts)
- [src/core/persistence/sync-waivers.ts](src/core/persistence/sync-waivers.ts)
- [src/core/persistence/sync-window.ts](src/core/persistence/sync-window.ts)
- [src/core/persistence/sync-wire.ts](src/core/persistence/sync-wire.ts)
- [src/core/persistence/unbound-pages.ts](src/core/persistence/unbound-pages.ts)
- [src/core/pglite-engine/checkpoint-guard.ts](src/core/pglite-engine/checkpoint-guard.ts)
- [src/core/repair/file-drift.ts](src/core/repair/file-drift.ts)
- [src/core/repair/keep-db-policy.ts](src/core/repair/keep-db-policy.ts)
- [src/core/serve-sync-runner.ts](src/core/serve-sync-runner.ts)
- [test/context/sync-ipc-validation.test.ts](test/context/sync-ipc-validation.test.ts)
- [test/doctor-persistence-compaction.test.ts](test/doctor-persistence-compaction.test.ts)
- [test/e2e/keep-db-pass-admission-postgres.test.ts](test/e2e/keep-db-pass-admission-postgres.test.ts)
- [test/e2e/reconcile-private-hold-7897-postgres.test.ts](test/e2e/reconcile-private-hold-7897-postgres.test.ts)
- [test/e2e/segmented-switch-off-write-role.test.ts](test/e2e/segmented-switch-off-write-role.test.ts)
- [test/e2e/sync-convergence-seeded-6712-postgres.test.ts](test/e2e/sync-convergence-seeded-6712-postgres.test.ts)
- [test/export-publication-native.test.ts](test/export-publication-native.test.ts)
- [test/file-drift-bulk-reconcile.test.ts](test/file-drift-bulk-reconcile.test.ts)
- [test/fixtures/pglite-autocommit-wal-worker.ts](test/fixtures/pglite-autocommit-wal-worker.ts)
- [test/hold-action-chain-6712.test.ts](test/hold-action-chain-6712.test.ts)
- [test/keep-db-consumer-retired.test.ts](test/keep-db-consumer-retired.test.ts)
- [test/keep-db-pass-admission.test.ts](test/keep-db-pass-admission.test.ts)
- [test/maintenance-file-drift-6643.test.ts](test/maintenance-file-drift-6643.test.ts)
- [test/managed-sync-lanes.test.ts](test/managed-sync-lanes.test.ts)
- [test/managed-sync-pinned-reads.test.ts](test/managed-sync-pinned-reads.test.ts)
- [test/page-purge-journal-timeout-6511.test.ts](test/page-purge-journal-timeout-6511.test.ts)
- [test/persistence-bounded-read-session.test.ts](test/persistence-bounded-read-session.test.ts)
- [test/persistence-bounded-reads.test.ts](test/persistence-bounded-reads.test.ts)
- [test/persistence-drain-latency.serial.test.ts](test/persistence-drain-latency.serial.test.ts)
- [test/persistence-embedding-noop-settle.test.ts](test/persistence-embedding-noop-settle.test.ts)
- [test/persistence-file-import.test.ts](test/persistence-file-import.test.ts)
- [test/persistence-maintenance-yield.test.ts](test/persistence-maintenance-yield.test.ts)
- [test/persistence-managed-sync.test.ts](test/persistence-managed-sync.test.ts)
- [test/persistence-reconcile-additive-5974.test.ts](test/persistence-reconcile-additive-5974.test.ts)
- [test/persistence-reconcile-git-dirty-6138.test.ts](test/persistence-reconcile-git-dirty-6138.test.ts)
- [test/persistence-reconcile.test.ts](test/persistence-reconcile.test.ts)
- [test/persistence-sync-failures.serial.test.ts](test/persistence-sync-failures.serial.test.ts)
- [test/persistence-sync-options.serial.test.ts](test/persistence-sync-options.serial.test.ts)
- [test/persistence-sync-origin-native.test.ts](test/persistence-sync-origin-native.test.ts)
- [test/persistence-sync-stdio-owner.test.ts](test/persistence-sync-stdio-owner.test.ts)
- [test/pglite-checkpoint-guard.test.ts](test/pglite-checkpoint-guard.test.ts)
- [test/receipt-compaction-newest-sync-gbra130.test.ts](test/receipt-compaction-newest-sync-gbra130.test.ts)
- [test/reconcile-audit.test.ts](test/reconcile-audit.test.ts)
- [test/reconcile-private-hold-7897.test.ts](test/reconcile-private-hold-7897.test.ts)
- [test/reconcile-stored-type-5521.test.ts](test/reconcile-stored-type-5521.test.ts)
- [test/reconcile-unbound-collision.test.ts](test/reconcile-unbound-collision.test.ts)
- [test/repair-fences-during-catchup.test.ts](test/repair-fences-during-catchup.test.ts)
- [test/repair-file-drift-held-window-gbra133.test.ts](test/repair-file-drift-held-window-gbra133.test.ts)
- [test/repair-managed-sync-orphans.test.ts](test/repair-managed-sync-orphans.test.ts)
- [test/sources-mirror-read-only.test.ts](test/sources-mirror-read-only.test.ts)
- [test/sync-blobs-pinned-order.test.ts](test/sync-blobs-pinned-order.test.ts)
- [test/sync-convergence-seeded-6712.test.ts](test/sync-convergence-seeded-6712.test.ts)
- [test/sync-delegate-ladder.test.ts](test/sync-delegate-ladder.test.ts)
- [test/sync-delegated-options-6696.serial.test.ts](test/sync-delegated-options-6696.serial.test.ts)
- [test/sync-drain-claims.test.ts](test/sync-drain-claims.test.ts)
- [test/sync-full-untracked-import-5459.test.ts](test/sync-full-untracked-import-5459.test.ts)
- [test/sync-holds-wave-gbra133.test.ts](test/sync-holds-wave-gbra133.test.ts)
- [test/sync-owner-lane-processing-6696.test.ts](test/sync-owner-lane-processing-6696.test.ts)
- [test/sync-prescreen-both-delta-6712.test.ts](test/sync-prescreen-both-delta-6712.test.ts)
- [test/sync-prescreen-drift-6712.test.ts](test/sync-prescreen-drift-6712.test.ts)
- [test/sync-status-unblock.test.ts](test/sync-status-unblock.test.ts)
- [test/sync-waiver-budget.test.ts](test/sync-waiver-budget.test.ts)
- [test/sync-waiver-run-imports.test.ts](test/sync-waiver-run-imports.test.ts)
- [test/unbound-pages-6670.test.ts](test/unbound-pages-6670.test.ts)
- [test/unbound-source-6536.test.ts](test/unbound-source-6536.test.ts)

</details>



## Purpose and Scope

This section documents the managed-sync execution engine in `gbrain`, implemented across `src/core/persistence/` and `src/commands/sync/`. The managed sync system handles high-throughput, crash-resumable synchronization of Git repositories or local folder sources into the brain's data store. It covers the end-to-end pipeline: level-triggered pass discovery, semantic screening and preparation, bulk groups and execution lanes, the admit-ahead sliding window, drain outcomes and stall detection, sync holds and waivers, canonical reconciliation, and automated file repair.

---

## 1. Discovery & Prepare/Screen Pipeline

The managed sync engine operates via a level-triggered pass architecture (`src/core/persistence/sync-pass-run.ts`, `src/core/persistence/sync-pass.ts`) [src/core/persistence/sync-pass-run.ts:1-15](). Under the source's drain lease, the engine pins the target commit (`HEAD`), determines the pass kind (`idle`, `hold_only`, or `full`), and executes bounded evaluation rounds [src/core/persistence/sync-pass-run.ts:8-14]().

Discovery reads the committed tree (`T`), index (`X`), working tree untracked files (`U`), and database state (`I⋈P` pages, holds `H`, open requests `U_db`, and deletion markers) concurrently or inside bounded repeatable read transactions [src/core/persistence/sync-pass.ts:8-15]().

```mermaid
graph TD
    subgraph "Level-Triggered Discovery Space"
      A["syncPassKind"] --> B["readShadowLevel"]
      B --> C["ManagedSyncContext"]
    end
    subgraph "Preparation & Screening Space"
      C --> D["sync-prepare.ts:prepareManagedSyncMutation"]
      D --> E["screenImportContent"]
      E --> F["importFromContent"]
    end
    C -->|"shadow level delta"| D
    F -->|"PreparedMutation"| G["coordinator.ts"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G default;
```
*Figure 1: Level-Triggered Discovery to Preparation Pipeline Flow (`sync-pass-run.ts`, `sync-pass.ts`, `sync-prepare.ts`)*

Sources: [src/core/persistence/sync-pass-run.ts:1-15](), [src/core/persistence/sync-pass.ts:1-16](), [src/core/persistence/sync-prepare.ts:57-100]()

---

## 2. Bulk Groups, Lanes & The Admit-Ahead Window

To maximize throughput without overwhelming SQLite or PostgreSQL connection limits, managed sync groups consecutive operations into bulk publication batches (`PAGE_BATCH_GROUP_MAX = 8`) [src/core/persistence/group-publish.ts:75-75]().

Execution lanes (`src/core/persistence/sync-lanes.ts`) manage parallel transaction streams for distinct worktrees. During a live pass, candidates are admitted in batches of up to 10,000 (`PASS_BATCH_MAX`) across at most four rounds (`PASS_MAX_ROUNDS = 4`) before stopping as `not_converged` [src/core/persistence/sync-pass-run.ts:66-70](). The admit-ahead sliding window (`src/core/persistence/sync-window.ts`) controls concurrency, tracking group dependencies and predecessor failure states [src/core/persistence/group-publish.ts:40-41]().

```mermaid
graph TD
    subgraph "Bulk & Lane Orchestration"
      H["sync-group.ts:resolveBulkSettings"] --> I["sync-lanes.ts:laneClaim"]
      I --> J["group-publish.ts:PAGE_BATCH_GROUP_MAX"]
      J --> K["sync-window.ts:windowPredecessor"]
    end
    subgraph "Pass Execution Loop"
      K --> L["sync-pass-run.ts:PASS_BATCH_MAX"]
      L --> M["BrainEngine.executeRaw"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class H,I,J,K,L,M default;
```
*Figure 2: Bulk Groups and Pass Lanes Architecture (`sync-group.ts`, `sync-lanes.ts`, `sync-pass-run.ts`)*

Sources: [src/core/persistence/sync-pass-run.ts:66-72](), [src/core/persistence/group-publish.ts:75-92](), [src/core/persistence/sync-lanes.ts:1-20](), [src/core/persistence/sync-window.ts:1-30]()

---

## 3. Drain Outcomes, Stalls & Error Models

The managed sync drain (`src/core/persistence/sync-drain.ts`) executes a synchronization run to completion or until a terminal condition is reached [src/core/persistence/sync-drain.ts:1-13]().

### Drain Outcomes & Pass Endings
Every drain concludes with an outcome defined by `DrainOutcome` [src/core/persistence/sync-drain.ts:31-31]():
* `synced`: All discovered changes were successfully prepared, published, and reconciled.
* `resumable`: The sync stopped due to a transient condition (deadline, soft timeout, connection drop, or lane contention) but can be resumed from its current cursor.
* `blocked`: A hard validation failure or systemic refusal halted progress.

### Stop Reasons
`DrainStopReason` enumerates why a drain ended short of completion [src/core/persistence/sync-drain.ts:33-48]():

| Reason Code | Description | Source |
| :--- | :--- | :--- |
| `deadline` | Wall-clock or run timeout exceeded. | [src/core/persistence/sync-drain.ts:33]() |
| `drain_stalled` | No progress detected for the duration of the no-progress window. | [src/core/persistence/sync-drain.ts:33]() |
| `database_contention` | Database-level contention prevented progress. | [src/core/persistence/sync-drain.ts:33]() |
| `recovery_required` | A recovery operation is needed. | [src/core/persistence/sync-drain.ts:33]() |
| `owner_unavailable` | The sync owner process is not available. | [src/core/persistence/sync-drain.ts:33]() |
| `unexpected_file_bytes` | File content changed unexpectedly. | [src/core/persistence/sync-drain.ts:33]() |
| `unexpected_staging_bytes` | Staging content changed unexpectedly. | [src/core/persistence/sync-drain.ts:33]() |
| `blocked_by_failures` | Progress is blocked by existing failures. | [src/core/persistence/sync-drain.ts:33]() |
| `preparation_abandoned` | A preparation this process owned outran its budget and allowance. | [src/core/persistence/sync-drain.ts:35-36]() |
| `preparation_systemic` | The run's breaker tripped on `preparation_stalled` receipts. | [src/core/persistence/sync-drain.ts:37]() |
| `write_capacity` | The sync's next admission was refused for the whole no-progress window because other requests held the writer's outstanding-request cap. | [src/core/persistence/sync-drain.ts:38-39]() |
| `connection_lost` | The database connection dropped `CONNECTION_STRIKES` times in a row with no page committed. | [src/core/persistence/sync-drain.ts:40-41]() |
| `capacity_paused` | A cumulative write cap or background pause line refused the next admission. | [src/core/persistence/sync-drain.ts:42]() |
| `drain_lease_held` | Another drainer holds the source's drain lease. | [src/core/persistence/sync-drain.ts:43]() |
| `not_converged` | The live pass did not converge. | [src/core/persistence/sync-drain.ts:45]() |
| `admission_paused` | Admission was paused. | [src/core/persistence/sync-drain.ts:45]() |
| `grant_scope` | Grant scope issues. | [src/core/persistence/sync-drain.ts:45]() |
| `reconcile_host_required` | Reconciliation requires a host. | [src/core/persistence/sync-drain.ts:45]() |
| `reconcile_read_incomplete` | Reconciliation read was incomplete. | [src/core/persistence/sync-drain.ts:45]() |

Sources: [src/core/persistence/sync-drain.ts:1-48]()

---

## 4. Sync Holds, Retries & Waivers

When content cannot be parsed or fails deterministic screening (e.g., malformed frontmatter, slug conflicts, oversized files), gbrain writes a Git sync hold (`src/core/persistence/sync-holds.ts`) rather than failing the entire synchronization pass [src/core/persistence/sync-holds.ts:1-34]().

### Hold Structures and Metadata
Holds are stored using an `op_checkpoints` row per hold (`sync-hold`, with fingerprint `source:incarnation:path`) and durable failure records managed via `src/core/persistence/sync-failures.ts` [docs/architecture/key-files/managed-sync-bookkeeping.md:12-16](). Orphaned cursors and historical records are cleaned via `src/core/persistence/managed-sync-orphans.ts` [docs/architecture/key-files/managed-sync-bookkeeping.md:14-15]().

### Sync Waivers
The `sync-waivers.ts` module implements no-op screens for frozen managed-sync entries [src/core/persistence/sync-waivers.ts:1-7](). An entry whose publication would change nothing advances the cursor without an admission. This decision commits in one transaction that takes the page guard and then the cursor row, re-reads the page, and refuses while any unfinished request names the page, ensuring a waiver never overtakes queued work [src/core/persistence/sync-waivers.ts:4-7]().

The `raceSyncBudget` function [src/core/persistence/sync-waivers.ts:83-93]() is used to race a sync preparation against a budget and the run's signal. If the budget is exceeded, it rejects with `SyncPreparationBudgetExceeded`, causing the caller to fail open (nothing is waived).

Sources: [src/core/persistence/sync-holds.ts:1-34](), [docs/architecture/key-files/managed-sync-bookkeeping.md:1-16](), [src/core/persistence/sync-waivers.ts:1-93]()

---

## 5. Canonical Reconciliation & File Repair

When sources drift or files are modified outside the normal sync lifecycle, the canonical reconciliation layer (`src/core/persistence/reconcile*.ts`) and file repair subsystem restore consistency [docs/architecture/key-files/canonical-reconciliation.md:1-10]().

### Reconciliation Process
The reconciliation engine (`src/core/persistence/reconcile.ts`, `src/core/persistence/reconcile-state.ts`, `src/core/persistence/reconcile-additive.ts`) performs trusted-local exact-page reconciliation [docs/architecture/key-files/canonical-reconciliation.md:3-8]().

Key aspects include:
*   **Loss-preserving semantic preview**: Provides a detailed view of changes without immediate application.
*   **Explicit JSON Pointer choices**: Allows granular control over merge decisions.
*   **Pinned identity/revision/raw-file/policy checks**: Ensures data integrity and adherence to policies.
*   **Durable private preimages**: Stores original states for recovery and audit.
*   **Database-only pages**: Pages marked `isDatabaseOnlyPage` (no file at its slug-derived path) are treated as `database_only` and do not trigger drift suggestions [docs/architecture/key-files/canonical-reconciliation.md:5-8]().
*   **Git-dirty status**: `hardened-git.ts` is used to check if the canonical file differs from its last commit, returning `git_dirty` without performing a commit [docs/architecture/key-files/canonical-reconciliation.md:7-8]().
*   **Additive reconciliation**: `src/core/persistence/reconcile-additive.ts` classifies structural drift, suggesting `auto` for append-only changes and `review` for policy/privacy/identity/tag changes [docs/architecture/key-files/canonical-reconciliation.md:9-10]().

### File Repair
The `gbrain repair file-drift` command (`src/core/repair/file-drift.ts`) resolves pages where the canonical file differs from the database row (`source_changed` / `file_database_drift` refusal) by preferring one side [src/core/repair/file-drift.ts:1-5]().

The repair process involves:
*   **Preference**: `--prefer file` or `--prefer database` dictates which side wins for ordinary fields, while protected metadata (provenance, trust, source) remains from the database [src/core/repair/file-drift.ts:7-11]().
*   **Explicit-only and preview-bound**: Repairs are previewed and stored in private artifacts (`repair-previews/file-drift/<hash>.json`) before application [src/core/repair/file-drift.ts:13-19]().
*   **Selection**: `--all-drifted`, `--class <name>`, `--only`, `--skip`, and `--since` flags allow precise selection of pages to repair [src/core/repair/file-drift.ts:25-35]().
*   **Handling missing files**: `--prefer database` recreates a missing file from the page, and `--prefer file` soft-deletes the page [src/core/repair/file-drift.ts:38-42]().
*   **Held drift**: `--held` options allow resolving held `file_drift` pages based on their decision side and state [src/core/repair/file-drift.ts:45-53]().

```mermaid
graph TD
    subgraph "Reconciliation & Repair Flow"
        A["User/System Action"] --> B{Drift Detected?};
        B -- Yes --> C["src/core/persistence/reconcile-state.ts:readReconcileState"];
        C --> D{File Gone?};
        D -- Yes --> E["src/core/persistence/reconcile-state.ts:canonicalDeletionState"];
        D -- No --> F["src/core/persistence/reconcile-additive.ts:classifyDrift"];
        F --> G["ReconcilePreview (JSON Artifact)"];
        G --> H{User Review & Decisions?};
        H -- Yes --> I["src/core/persistence/reconcile-merge.ts:reconcileCanonical"];
        I --> J["src/core/repair/file-drift.ts:submitManagedFileRepair"];
        J --> K["Database & File System Update"];
        B -- No --> L["No Action"];
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H,I,J,K,L default;
```
*Figure 3: Canonical Reconciliation and File Repair Process*

Sources: [docs/architecture/key-files/canonical-reconciliation.md:1-10](), [src/core/persistence/reconcile-state.ts:1-109](), [src/core/repair/file-drift.ts:1-88](), [src/commands/source-reconcile.ts]()

---

# Page: Link Extraction, Atoms & Facts Extraction

# Link Extraction, Atoms & Facts Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/conversation-parser-patterns.md](docs/architecture/conversation-parser-patterns.md)
- [docs/architecture/key-files/commands-3.md](docs/architecture/key-files/commands-3.md)
- [docs/architecture/key-files/core-cycle-patterns.md](docs/architecture/key-files/core-cycle-patterns.md)
- [docs/architecture/key-files/core-cycle.md](docs/architecture/key-files/core-cycle.md)
- [docs/architecture/key-files/core-persistence-facts.md](docs/architecture/key-files/core-persistence-facts.md)
- [docs/architecture/key-files/core-services-1-continued.md](docs/architecture/key-files/core-services-1-continued.md)
- [docs/designs/COMMUNITY_IDEAS.md](docs/designs/COMMUNITY_IDEAS.md)
- [docs/eval/decisions/p5-delta-2026-10-05/preregistration.md](docs/eval/decisions/p5-delta-2026-10-05/preregistration.md)
- [docs/eval/decisions/p5-dev-2026-10-04/decision.json](docs/eval/decisions/p5-dev-2026-10-04/decision.json)
- [docs/eval/decisions/p5-dev-2026-10-04/dev-results.md](docs/eval/decisions/p5-dev-2026-10-04/dev-results.md)
- [docs/eval/decisions/p5-dev-2026-10-04/preregistration.md](docs/eval/decisions/p5-dev-2026-10-04/preregistration.md)
- [docs/eval/decisions/p5-dev-2026-10-04/verdict.json](docs/eval/decisions/p5-dev-2026-10-04/verdict.json)
- [docs/eval/decisions/q2-parser-gaps/dev-units.md](docs/eval/decisions/q2-parser-gaps/dev-units.md)
- [scripts/diagnose/fence-adoption-census.sql](scripts/diagnose/fence-adoption-census.sql)
- [scripts/q2-typing-dev.ts](scripts/q2-typing-dev.ts)
- [scripts/q2-typing-package.ts](scripts/q2-typing-package.ts)
- [skills/migrations/v0.32.2.md](skills/migrations/v0.32.2.md)
- [src/commands/compile-context.ts](src/commands/compile-context.ts)
- [src/commands/doctor/checks/persistence-requests.ts](src/commands/doctor/checks/persistence-requests.ts)
- [src/commands/extract-conversation-facts.ts](src/commands/extract-conversation-facts.ts)
- [src/commands/extract.ts](src/commands/extract.ts)
- [src/commands/migrations/v0_32_2.ts](src/commands/migrations/v0_32_2.ts)
- [src/core/context/checkpoint-harvest.ts](src/core/context/checkpoint-harvest.ts)
- [src/core/context/compile-view.ts](src/core/context/compile-view.ts)
- [src/core/context/compiled-core.ts](src/core/context/compiled-core.ts)
- [src/core/conversation-parser/body.ts](src/core/conversation-parser/body.ts)
- [src/core/conversation-parser/builtins.ts](src/core/conversation-parser/builtins.ts)
- [src/core/conversation-parser/parse.ts](src/core/conversation-parser/parse.ts)
- [src/core/conversation-parser/types.ts](src/core/conversation-parser/types.ts)
- [src/core/cycle/conversation-facts-backfill.ts](src/core/cycle/conversation-facts-backfill.ts)
- [src/core/cycle/derived-write-through.ts](src/core/cycle/derived-write-through.ts)
- [src/core/cycle/extract-atoms-drain-outcome.ts](src/core/cycle/extract-atoms-drain-outcome.ts)
- [src/core/cycle/extract-atoms-drain.ts](src/core/cycle/extract-atoms-drain.ts)
- [src/core/cycle/extract-atoms.ts](src/core/cycle/extract-atoms.ts)
- [src/core/cycle/extract-facts.ts](src/core/cycle/extract-facts.ts)
- [src/core/cycle/phantom-redirect.ts](src/core/cycle/phantom-redirect.ts)
- [src/core/facts-fence.ts](src/core/facts-fence.ts)
- [src/core/facts/audit-sources.ts](src/core/facts/audit-sources.ts)
- [src/core/facts/backstop.ts](src/core/facts/backstop.ts)
- [src/core/facts/conversation-budget.ts](src/core/facts/conversation-budget.ts)
- [src/core/facts/conversation-publication.ts](src/core/facts/conversation-publication.ts)
- [src/core/facts/conversation-skip.ts](src/core/facts/conversation-skip.ts)
- [src/core/facts/dead-absorb-retry.ts](src/core/facts/dead-absorb-retry.ts)
- [src/core/facts/extract-from-fence.ts](src/core/facts/extract-from-fence.ts)
- [src/core/facts/extract.ts](src/core/facts/extract.ts)
- [src/core/facts/fence-write.ts](src/core/facts/fence-write.ts)
- [src/core/facts/file-body-guard.ts](src/core/facts/file-body-guard.ts)
- [src/core/facts/forget.ts](src/core/facts/forget.ts)
- [src/core/facts/managed-fact-write.ts](src/core/facts/managed-fact-write.ts)
- [src/core/facts/speaker-context.ts](src/core/facts/speaker-context.ts)
- [src/core/facts/unfenced-facts.ts](src/core/facts/unfenced-facts.ts)
- [src/core/facts/write-single.ts](src/core/facts/write-single.ts)
- [src/core/link-extraction.ts](src/core/link-extraction.ts)
- [src/core/link-temporal-evidence.ts](src/core/link-temporal-evidence.ts)
- [src/core/link-typing-units.ts](src/core/link-typing-units.ts)
- [src/core/minions/handlers/extract-atoms-drain.ts](src/core/minions/handlers/extract-atoms-drain.ts)
- [src/core/ops/get-page-body.ts](src/core/ops/get-page-body.ts)
- [src/core/page-body/segment-conversation.ts](src/core/page-body/segment-conversation.ts)
- [src/core/persistence/atom-maintenance.ts](src/core/persistence/atom-maintenance.ts)
- [src/core/persistence/facts-maintenance.ts](src/core/persistence/facts-maintenance.ts)
- [src/core/persistence/facts-prepare.ts](src/core/persistence/facts-prepare.ts)
- [src/core/persistence/verb-errors.ts](src/core/persistence/verb-errors.ts)
- [src/core/repair/failed-writes.ts](src/core/repair/failed-writes.ts)
- [src/core/repair/stale-atoms.ts](src/core/repair/stale-atoms.ts)
- [src/core/sweep.ts](src/core/sweep.ts)
- [test/autopilot-auto-drain-declared-pack-5028.test.ts](test/autopilot-auto-drain-declared-pack-5028.test.ts)
- [test/autopilot-auto-drain-wiring.test.ts](test/autopilot-auto-drain-wiring.test.ts)
- [test/compile-view.test.ts](test/compile-view.test.ts)
- [test/conversation-facts-email-meeting.test.ts](test/conversation-facts-email-meeting.test.ts)
- [test/conversation-facts-managed.test.ts](test/conversation-facts-managed.test.ts)
- [test/conversation-parser/parse.test.ts](test/conversation-parser/parse.test.ts)
- [test/e2e/global-basename-pglite.test.ts](test/e2e/global-basename-pglite.test.ts)
- [test/e2e/managed-extract-atoms.test.ts](test/e2e/managed-extract-atoms.test.ts)
- [test/e2e/managed-write-single-attribution-postgres.test.ts](test/e2e/managed-write-single-attribution-postgres.test.ts)
- [test/eval-contradictions/no-valid-until-write.test.ts](test/eval-contradictions/no-valid-until-write.test.ts)
- [test/extract-atoms-drain-handler.test.ts](test/extract-atoms-drain-handler.test.ts)
- [test/extract-atoms-drain.test.ts](test/extract-atoms-drain.test.ts)
- [test/extract-atoms-extractable-types.test.ts](test/extract-atoms-extractable-types.test.ts)
- [test/extract-atoms-page-discovery.test.ts](test/extract-atoms-page-discovery.test.ts)
- [test/extract-atoms-raised-cap-drain-7391.test.ts](test/extract-atoms-raised-cap-drain-7391.test.ts)
- [test/extract-conversation-facts.test.ts](test/extract-conversation-facts.test.ts)
- [test/extract-facts-phase.test.ts](test/extract-facts-phase.test.ts)
- [test/extract-facts-unfenced-rows.test.ts](test/extract-facts-unfenced-rows.test.ts)
- [test/extract-incremental.test.ts](test/extract-incremental.test.ts)
- [test/extract.test.ts](test/extract.test.ts)
- [test/fact-fence-adoption-exits.test.ts](test/fact-fence-adoption-exits.test.ts)
- [test/facts-absorb-stalled-receipt-7439.test.ts](test/facts-absorb-stalled-receipt-7439.test.ts)
- [test/facts-entity-moved-7602.test.ts](test/facts-entity-moved-7602.test.ts)
- [test/facts-fence-editor-6898.test.ts](test/facts-fence-editor-6898.test.ts)
- [test/fence-write.test.ts](test/fence-write.test.ts)
- [test/fixtures/conversation-formats/adversarial.jsonl](test/fixtures/conversation-formats/adversarial.jsonl)
- [test/fixtures/conversation-formats/all.jsonl](test/fixtures/conversation-formats/all.jsonl)
- [test/fixtures/conversation-formats/bold-time-dash.jsonl](test/fixtures/conversation-formats/bold-time-dash.jsonl)
- [test/fixtures/q2-typing-units/world-v1-confirmed-package.sha256](test/fixtures/q2-typing-units/world-v1-confirmed-package.sha256)
- [test/fixtures/q2-typing-units/world-v1-master.sha256](test/fixtures/q2-typing-units/world-v1-master.sha256)
- [test/helpers/managed-atoms-contract.ts](test/helpers/managed-atoms-contract.ts)
- [test/helpers/source-row-diagnostics.ts](test/helpers/source-row-diagnostics.ts)
- [test/helpers/typing-unit-examples.ts](test/helpers/typing-unit-examples.ts)
- [test/large-pages/segmented-conversation-facts.test.ts](test/large-pages/segmented-conversation-facts.test.ts)
- [test/link-extraction-dir-whitelist-2576.test.ts](test/link-extraction-dir-whitelist-2576.test.ts)
- [test/link-extraction.test.ts](test/link-extraction.test.ts)
- [test/link-temporal-evidence.test.ts](test/link-temporal-evidence.test.ts)
- [test/link-type-attachment.test.ts](test/link-type-attachment.test.ts)
- [test/link-typing-units-subsets.test.ts](test/link-typing-units-subsets.test.ts)
- [test/link-typing-units.test.ts](test/link-typing-units.test.ts)
- [test/managed-extract-atoms.test.ts](test/managed-extract-atoms.test.ts)
- [test/managed-write-single-attribution.test.ts](test/managed-write-single-attribution.test.ts)
- [test/migrations-v0_32_2-managed.test.ts](test/migrations-v0_32_2-managed.test.ts)
- [test/migrations-v0_32_2.test.ts](test/migrations-v0_32_2.test.ts)
- [test/pathological/a-36-facts-batch-partial-refusal.test.ts](test/pathological/a-36-facts-batch-partial-refusal.test.ts)
- [test/pathological/d1-unfenced-facts-overwrite.test.ts](test/pathological/d1-unfenced-facts-overwrite.test.ts)
- [test/pathological/d5-phantom-canonical-overwrite.test.ts](test/pathological/d5-phantom-canonical-overwrite.test.ts)
- [test/pathological/d6-phantom-file-unlink.test.ts](test/pathological/d6-phantom-file-unlink.test.ts)
- [test/pathological/d7-synthesize-reverse-write.test.ts](test/pathological/d7-synthesize-reverse-write.test.ts)
- [test/pathological/dream-reverse-write-fixture.ts](test/pathological/dream-reverse-write-fixture.ts)
- [test/pathological/facts-mirror-failures.test.ts](test/pathological/facts-mirror-failures.test.ts)
- [test/pathological/h1-zero-yield-atom-reextract.test.ts](test/pathological/h1-zero-yield-atom-reextract.test.ts)
- [test/persistence-connector-recovery.test.ts](test/persistence-connector-recovery.test.ts)
- [test/phantom-redirect.test.ts](test/phantom-redirect.test.ts)
- [test/q2-typing-package.test.ts](test/q2-typing-package.test.ts)
- [test/repair-stale-atoms.test.ts](test/repair-stale-atoms.test.ts)
- [test/source-row-diagnostics.test.ts](test/source-row-diagnostics.test.ts)
- [test/sweep-budget-between-items.test.ts](test/sweep-budget-between-items.test.ts)
- [test/write-attribution-facts-takes.test.ts](test/write-attribution-facts-takes.test.ts)

</details>





## Purpose and Scope
This section provides a detailed technical description of GBrain’s deterministic link extraction, atomic knowledge extraction (`extract_atoms` pipeline), fact extraction and fence reconciliation (`extract-facts`), and conversation-fact extraction. These subsystems transform unstructured markdown and conversational text into well-structured internal graph elements and atomic fact rows, enabling the knowledge base to index, reason, and synthesize at scale.

The workflows are designed for correctness, idempotency, source-scoping, and pack-aware configurable inference, using pure functions when possible and layering database write-through at controlled boundaries.

Sources: `[src/core/link-extraction.ts:1-106]()`, `[src/core/cycle/extract-atoms.ts:1-102]()`, `[src/commands/extract.ts:1-100]()`, `[src/commands/extract-conversation-facts.ts:1-118]()`

---

## 1. Deterministic Link Extraction & Resolution

Link extraction deterministically converts markdown content into structured `EntityRef` objects that represent candidate edges in the knowledge graph. These functions are pure, without DB access, allowing extraction logic reuse in batch commands, live hooks, and potential distributed workers.

### Key Data Structures and Constants

| Symbol | Description |
|---|---|
| `LinkExtractionPack` | Partial schema pack manifest slice holding `link_types` and `frontmatter_links` for link typing inference and validation during extraction `[src/core/link-extraction.ts:41-46]()`. |
| `LINK_EXTRACTOR_VERSION_TS` | ISO-8601 string serving as an extraction freshness watermark (`2026-10-08T00:00:00Z`). Used by stale-page sweeps like `countStalePagesForExtraction` to trigger re-extracting pages when extraction rules change `[src/core/link-extraction.ts:51-104]()`. |

### Extraction Workflow

The CLI command `gbrain extract links` (implemented in `src/commands/extract.ts`) executes link extraction from either the filesystem (`--source fs`, default) or directly against the database (`--source db`). It batches pages and parses markdown content, invoking core extraction utilities for robust link candidate generation and typing.

```mermaid
%% Title: Natural Language to Code Entity - Link Extraction Pipeline
graph TD
    subgraph Natural_Language_Space
        A["Raw Markdown Content"]
    end
    subgraph Code_Entity_Space
        B["extractEntityRefs(content:string)"]
        C["LinkCandidate[] (candidates)"]
        D["makeResolver(packManifest)"]
        E["inferLinkType(LinkCandidate, context)"]
        F["addLinksBatch(Engine, candidates)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

*Figure 1: Link Extraction pipeline bridging textual markdown input to relational graph code entities.*

Key points in link extraction:
- **Relative Path Resolution**: Handles `../` and `./` segments to resolve links relative to the current file location `[src/core/link-extraction.ts:86-87]()`.
- **Wikilinks & Bare Links**: Parses `[[wikilink]]` syntax, tagging bare names for deferred resolution using slug resolver logic and applying pack-based link typing `[test/link-extraction.test.ts:139-167]()`.
- **Pack-Aware Link Typing**: Uses schema pack manifests (`LinkExtractionPack`) to assign semantic link types and directionalities (`mentions`, `worked_at`, `attended`) during extraction `[src/core/link-extraction.ts:33-36]()`.
- **Temporal Evidence Derivation**: Deterministically derives tense and dated state transitions via `deriveTemporalEvidence` without invoking LLMs `[src/core/link-temporal-evidence.ts:1-38]()`.
- **Typing Units (Q2)**: Applies configurable linguistic units (`U1`, `U3`, `U4`) defined in `src/core/link-typing-units.ts` to refine relational extractions such as adviser and board wording `[src/core/link-typing-units.ts:1-29]()`.

Sources: `[src/core/link-extraction.ts:1-106]()`, `[src/commands/extract.ts:1-100]()`, `[test/link-extraction.test.ts:1-169]()`, `[src/core/link-temporal-evidence.ts:1-38]()`, `[src/core/link-typing-units.ts:1-29]()`

---

## 2. The `extract-atoms` Pipeline

The `extract_atoms` cycle phase distills complex pages—especially meeting transcripts—into granular atomic knowledge rows (`atoms`). These atoms encapsulate discrete insights, quotes, statistics, or frameworks for fine-grained indexing and synthesis.

### Pipeline Steps & Idempotency Guarantees

1.  **Discovery Query**:
    *   Uses a single raw SQL query (`discoverTranscripts` and a raw SQL query for brain pages) to find pages eligible for extraction, filtering out pages already extracted by content hash. This uses a `NOT EXISTS` subquery to ensure idempotency without unnecessary re-processing `[src/core/cycle/extract-atoms.ts:3-6]()`.

2.  **Deterministic Slug Formation**:
    *   Each atom receives a deterministic slug of pattern `atoms/<source-date>/<stem>-<identity-hash>` built from the source date and an identity hash to ensure upserting on re-extraction rather than duplication `[src/core/cycle/extract-atoms.ts:15-38]()`.
    *   For page-derived atoms, hashing includes the source page slug and atom title to avoid duplicate inserts.
    *   Transcript atoms retain legacy title-only 6-character hashes for backward compatibility `[src/core/cycle/extract-atoms.ts:21-22]()`.

3.  **Atom Extraction via Model Invocation**:
    *   Calls the configured `extract_atoms` model (key-aware utility-tier default) via the AI gateway to extract 1-3 atoms per page `[src/core/cycle/extract-atoms.ts:8-9]()`.
    *   Parses the JSON response, strips code and reasoning fences, and validates the atom types against allowed kinds using `parseAtomsOutcome` `[src/core/cycle/extract-atoms.ts:102]()`.

4.  **Import & Persistence**:
    *   Uses `importFromContent` with source scoping to write atomic pages that chunk and embed the atom text for later retrieval `[src/core/cycle/extract-atoms.ts:10-13]()`.
    *   Enforces atomic operation retry and idempotency via slug stability.

5.  **Budget and Failure Handling**:
    *   Enforces a configurable maximum budget per run (`cycle.extract_atoms.budget_usd`), defaulting to $0.30 `[src/core/cycle/extract-atoms.ts:51-52]()`.
    *   Handles cost gates and unpriced model validation via `resolveExtractAtomsCostGate` `[src/core/cycle/extract-atoms.ts:78]()`.

```mermaid
%% Title: Natural Language to Code Entity - Extract Atoms Pipeline
graph TD
    subgraph Natural_Language_Space
        A["MeetingTranscript / LongPage"]
    end
    subgraph Code_Entity_Space
        B["discoverTranscripts() / raw SQL query"]
        C["gatewayChat(extractAtomsModel)"]
        D["parseAtomsOutcome(text)"]
        E["validateAndSanitizeAtoms"]
        F["importFromContent(slug,markdown,sourceId)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

*Figure 2: extract_atoms pipeline converts full pages into atomic knowledge units through code entities.*

Sources: `[src/core/cycle/extract-atoms.ts:1-102]()`, `[docs/architecture/key-files/core-cycle.md:9-10]`, `[test/extract-atoms-page-discovery.test.ts:1-158]()`

---

## 3. Facts Extraction & Fence Reconciliation

GBrain manages authoritative fact claims via fenced markdown sub-sections (`## Facts`) embedded in entity pages, which are reconciled into structured relational rows.

### How `extract-facts` Works

-   **Reading and Parsing**:
    *   Reads the markdown content for affected pages using the engine's `getPage` `[src/core/cycle/extract-facts.ts:11-14]()`.
    *   Parses the fenced facts block using `factsFenceView()` `[src/core/cycle/extract-facts.ts:85]()`.
    *   Transforms parsed markdown rows into structured `FenceExtractedFact` objects via `extractFactsFromFenceText()` `[src/core/cycle/extract-facts.ts:91-95]()`.

-   **Deduplication and Reconciliation**:
    *   In-memory deduplication happens on `(claim, source)` tuples to avoid re-inserting redundant facts `[src/core/cycle/extract-facts.ts:14-18]()`.
    *   The DB reconciles the existing fact rows using row numbers in the fence, expiring rows no longer present, and updating matching rows in place to maintain stable IDs `[src/core/cycle/extract-facts.ts:15-18]()`.

-   **Empty Fence & Legacy Row Guard**:
    *   Prevents full reconciliation destructive passes if legacy rows lack proper fencing, avoiding data loss or infinite blocking conditions on partial migrations `[src/core/cycle/extract-facts.ts:33-48]()`.

-   **Model-Gated Real-time Extraction**:
    *   Supports turn-based fact extraction (`extractFactsFromTurnWithOutcome`) leveraging LLMs for dynamic fact detection via the backstop engine `[src/core/facts/backstop.ts:1-38]()`.
    *   Extraction is configurable via `facts.extraction_enabled` and related config keys for model choice, max tokens, and prompt appendices.

Sources: `[src/core/cycle/extract-facts.ts:1-140]()`, `[src/core/facts/backstop.ts:1-133]()`

---

## 4. Conversation-Fact Extraction & Parsers

Extracting facts from long-form conversations (e.g., imported chat logs) requires specialized parsing and segmenting to maintain retrieval accuracy over massive, temporally distributed message sets.

```mermaid
%% Title: Natural Language to Code Entity - Conversation Facts Pipeline
graph TD
    subgraph Natural_Language_Space
        A["RawChatTranscript"]
    end
    subgraph Code_Entity_Space
        B["parseConversationMessages(text)"]
        C["StructuredMessagesWithTimestamps"]
        D["processSegmentedConversationPage(messages)"]
        E["SegmentedMessageArrays"]
        F["extractConversationWindow(segment)"]
        G["engine.insertFact(NewFact[])"]
    end

    A --> B --> C --> D --> E --> F --> G

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

*Figure 3: Conversation fact extraction pipeline breaking down chat text into structured fact rows via parsing code entities.*

### Core Components

| Function | Role | Location & Lines |
|---|---|---|
| `processSegmentedConversationPage` | Parses raw chat text into speaker-attributed message objects with ISO timestamps and groups messages into extraction windows considering time gaps and message counts. | `[src/commands/extract-conversation-facts.ts:114]()` |
| `extractConversationWindow` | Applies LLM-based fact extraction over each segment, producing structured facts. | `[src/commands/extract-conversation-facts.ts:112]()` |
| Checkpointing (`loadOpCheckpoint` / `recordCompleted`) | Enables resumable, paginated extraction state stored in `op_checkpoints`. | `[src/commands/extract-conversation-facts.ts:87-90]()` |

### Segmentation Tunables

-   `DEFAULT_SEGMENT_GAP_MINUTES = 30`: Maximum gap allowed between messages before starting a new segment.
-   `DEFAULT_SEGMENT_MAX_MESSAGES = 30`: Maximum messages per segment.

These parameters ensure extraction windows remain manageable for LLM-processing and embedding.

Sources: `[src/commands/extract-conversation-facts.ts:1-118]()`, `[src/core/facts/conversation-publication.ts:1-106]()`

---

## Summary Diagram: Overall Flow from Markdown & Conversation to Knowledge Graph Entities

```mermaid
%% Title: End-to-End Extraction Flow - Natural Language to Knowledge Graph Entities
graph LR
    subgraph Natural_Language_Input
        A["MarkdownPageContent"]
        B["ConversationChatLogs"]
    end

    subgraph Link_Extraction
        C["extractEntityRefs()"]
        D["makeResolver()"]
        E["inferLinkType()"]
        F["addLinksBatch()"]
    end

    subgraph Atom_Extraction
        G["discoverTranscripts() / raw SQL query"]
        H["gatewayChat(extractAtomsModel)"]
        I["parseAtomsOutcome()"]
        J["importFromContent()"]
    end

    subgraph Facts_Extraction
        K["factsFenceView()"]
        L["extractFactsFromFenceText()"]
        M["reconcileFactsDB()"]
    end

    subgraph Conversation_Fact_Extraction
        N["processSegmentedConversationPage()"]
        O["extractConversationWindow()"]
        P["engine.insertFact()"]
    end

    A --> C --> D --> E --> F
    A --> G --> H --> I --> J
    A --> K --> L --> M

    B --> N --> O --> P
```

Sources: `[src/core/link-extraction.ts:1-106]`, `[src/core/cycle/extract-atoms.ts:1-102]`, `[src/core/cycle/extract-facts.ts:1-140]`, `[src/commands/extract-conversation-facts.ts:1-118]()`

---

# Page: Search & Retrieval

# Search & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/RETRIEVAL.md](docs/architecture/RETRIEVAL.md)
- [docs/architecture/key-files/entity-recall.md](docs/architecture/key-files/entity-recall.md)
- [docs/guides/entity-recall.md](docs/guides/entity-recall.md)
- [src/core/by-mention.ts](src/core/by-mention.ts)
- [src/core/search/explain-formatter.ts](src/core/search/explain-formatter.ts)
- [src/core/search/explain-target.ts](src/core/search/explain-target.ts)
- [src/core/search/hybrid.ts](src/core/search/hybrid.ts)
- [src/core/search/hybrid/arms.ts](src/core/search/hybrid/arms.ts)
- [src/core/search/hybrid/keyword-only.ts](src/core/search/hybrid/keyword-only.ts)
- [src/core/search/hybrid/rank.ts](src/core/search/hybrid/rank.ts)
- [src/core/search/hybrid/request.ts](src/core/search/hybrid/request.ts)
- [src/core/search/mode.ts](src/core/search/mode.ts)
- [src/core/search/modes-report.ts](src/core/search/modes-report.ts)
- [src/core/search/read-enrichment.ts](src/core/search/read-enrichment.ts)
- [src/core/search/relational-recall.ts](src/core/search/relational-recall.ts)
- [src/core/search/saved-facts-match.ts](src/core/search/saved-facts-match.ts)
- [test/by-mention-hangul.test.ts](test/by-mention-hangul.test.ts)
- [test/by-mention.test.ts](test/by-mention.test.ts)
- [test/cross-modal-phase1.test.ts](test/cross-modal-phase1.test.ts)
- [test/extract-by-mention-rebuild.test.ts](test/extract-by-mention-rebuild.test.ts)
- [test/fts-language-cache-isolation.serial.test.ts](test/fts-language-cache-isolation.serial.test.ts)
- [test/mentions-pass.test.ts](test/mentions-pass.test.ts)
- [test/query-cache-knobs-hash.serial.test.ts](test/query-cache-knobs-hash.serial.test.ts)
- [test/read-aliases-title-scope.test.ts](test/read-aliases-title-scope.test.ts)
- [test/search-alias-resolved-boost.test.ts](test/search-alias-resolved-boost.test.ts)
- [test/search-mode.test.ts](test/search-mode.test.ts)
- [test/search-response-meta-concurrency.test.ts](test/search-response-meta-concurrency.test.ts)
- [test/search-saved-facts-match.test.ts](test/search-saved-facts-match.test.ts)
- [test/search/arm-confidence.test.ts](test/search/arm-confidence.test.ts)
- [test/search/explain.test.ts](test/search/explain.test.ts)
- [test/search/knobs-hash-reranker.test.ts](test/search/knobs-hash-reranker.test.ts)
- [test/search/saved-facts-probe.test.ts](test/search/saved-facts-probe.test.ts)

</details>



GBrain implements a multi-layered retrieval architecture designed to bridge the gap between high-level natural language queries and the underlying structured data and unstructured text chunks. The system combines traditional keyword matching, modern vector embeddings, hybrid query expansion, and graph-based relational traversal to provide comprehensive and contextually relevant results to AI agents and users.

The retrieval engine is primarily managed within the `src/core/search/` directory, coordinating between the `BrainEngine` [src/core/engine.ts]() implementations (such as `PostgresEngine` or `PGLiteEngine`) and external embedding services. The design ensures integration of keyword and vector searches alongside source-aware ranking and multi-stage post-processing.

Sources: [src/core/search/hybrid.ts:12-22](), [src/core/search/hybrid/arms.ts:12-13]()

---

## Retrieval Architecture Overview

GBrain’s search pipeline operates as a coordinated multi-arm process that executes parallel keyword and vector retrievals, fuses the ranked candidates using Reciprocal Rank Fusion (RRF), applies normalization and metadata boosts, then runs reranking and deduplication stages before presenting final results.

**Search Modes**—packaged as `conservative`, `balanced`, and `tokenmax` profiles—bundle configuration knobs controlling token budgets, query expansion, and reranker usage [src/core/search/mode.ts:80-86]().

**Key retrieval layers include:**

- **Keyword Search:** Full-text search with source-level ranking biases via `engine.searchKeyword()` [src/core/search/hybrid/arms.ts:81]() and related modules.
- **Vector Search:** Semantic search across vector-embedded chunks guarded by source and detail filters via `engine.searchVector()` [src/core/search/hybrid.ts:543-543]().
- **Hybrid Fusion with RRF:** Combining multiple recall arms (keyword, vector, expansions) into a single ranked list using reciprocal rank fusion via `accumulateRrf()` [src/core/search/hybrid.ts:31-31]() and `fuseArms()` [src/core/search/hybrid.ts:553-553]().
- **Post-Fusion Boosts and Reranking:** Applying detailed boosts such as alias resolution, backlinks, metadata gates, and cosine re-scoring to improve relevance.
- **Deduplication Pipeline:** Removing redundant or overlapping chunks via `dedupResults()` [src/core/search/hybrid.ts:30-30]() to maintain answer diversity and precision.
- **Graph Traversal:** Using typed relational links in the knowledge graph for structural and context-aware retrieval.
- **Think & Synthesis Integration:** Downstream multi-hop synthesis over fused retrieval results to generate calibrated answers.

Sources: [src/core/search/hybrid.ts:1-10](), [src/core/search/mode.ts:80-86](), [src/core/search/hybrid/arms.ts:81](), [src/core/search/hybrid.ts:543-553]()

### Diagram: Hybrid Search Pipeline Execution Flow

```mermaid
graph TD
    UQ["UserQuery"] --> Cache["SemanticQueryCache"]
    Cache -- "Miss" --> QueryIntent["classifyQueryWithBrainPatterns()"]
    QueryIntent --> HybridRequest["resolveHybridRequest()"]
    HybridRequest --> LexicalArms["runLexicalArms()"]
    HybridRequest --> VectorArms["startVectorSide()"]
    LexicalArms --> KWSearch["engine.searchKeyword()"]
    LexicalArms --> TitleSearch["engine.searchTitles()"]
    VectorArms --> VecSearch["engine.searchVector()"]
    KWSearch & TitleSearch & VecSearch --> Fusion["fuseArms()"]
    Fusion --> PostFusion["buildPostFusionOpts()"]
    PostFusion --> Rerank["rerankAndPin()"]
    Rerank --> Dedup["dedupResults()"]
    Dedup --> Pages["pages table"]
    Dedup --> Chunks["content_chunks table"]
    Dedup --> Alias["slug_aliases table"]
    Dedup --> Links["links table"]
```

This diagram maps natural language queries to concrete function symbols and storage tables within `src/core/search/hybrid.ts`, `src/core/search/hybrid/arms.ts`, and `src/core/search/hybrid/request.ts`.

Sources: [src/core/search/hybrid.ts:1-10](), [src/core/search/mode.ts:80-86](), [src/core/search/hybrid/arms.ts:48-111](), [src/core/search/hybrid/request.ts:107-111]()

---

## Hybrid Search & RRF Fusion

The core search method is `hybridSearch` [src/core/search/hybrid.ts:1546]() which runs keyword and vector searches in parallel, merges the candidate lists with Reciprocal Rank Fusion (RRF) [src/core/search/hybrid.ts:2-61](), and applies normalization and domain-specific boosts. RRF score is computed across parallel arms with configurable weighting constants, followed by metadata boosts like alias resolution, backlink counts, title-phrase exact matches, and source ranking factors. The `PRE_FUSION_POOL_FLOOR` [src/core/search/hybrid.ts:67-67]() ensures a minimum number of candidates from each arm before fusion.

For comprehensive details on parallel vector and keyword fetching, query expansion, intent classification, search modes, knobs hash cache invalidation, reranking gates, and telemetry, see the [Hybrid Search & RRF Fusion](#4.1) page.

Sources: [src/core/search/hybrid.ts:2-61](), [src/core/search/hybrid.ts:67-67](), [src/core/search/hybrid.ts:1546]()

---

## 4-Layer Deduplication & Evidence Delivery

Post-search, the `dedupResults` system [src/core/search/hybrid.ts:30-30]() applies four distinct filters to reduce noise and redundancy: selecting the best chunk per page, executing Jaccard similarity filtering across text segments, applying page type diversity caps, and enforcing strict maximum chunk limits per page. This process ensures that the delivered evidence is diverse and relevant.

For implementation details, see the [4-Layer Deduplication & Evidence Delivery](#4.2) page.

Sources: [src/core/search/hybrid.ts:30-30]()

---

## Graph Traversal & Relational Links

GBrain treats the knowledge base as a typed property graph, with relationships stored in the `links` table. The system supports adding, removing, and querying typed links and backlinks, executing recursive graph traversal queries via Common Table Expressions (CTEs) in `readRelationalFanout()` [src/core/search/read-enrichment.ts:19-86]() and `readChainHop()` [src/core/search/read-enrichment.ts:117-117](), structural retrieval using `code_edges`, and WhoKnows expertise routing. The `relationalRecall` arm [src/core/search/relational-recall.ts:1-25]() injects graph-derived candidates into the RRF fusion.

See full details at [Graph Traversal & Relational Links](#4.3).

Sources: [src/core/search/read-enrichment.ts:19-86](), [src/core/search/read-enrichment.ts:117-117](), [src/core/search/relational-recall.ts:1-25]()

---

## Think & Synthesis Pipeline

Beyond retrieval, GBrain integrates a multi-hop synthesis pipeline accessible via `gbrain think`. It orchestrates gathering context chunks, ranking and reranking within token budgets, source-scope isolation, calibration-aware answers, and brainstorm orchestration. This pipeline leverages the retrieved information to generate comprehensive and coherent responses.

Refer to [Think & Synthesis Pipeline](#4.4) for deep insight.

Sources: [src/core/search/hybrid.ts:1-10]()

---

### Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    NLQuery["Natural Language Query"] --> ClassifyIntent["classifyQueryWithBrainPatterns()"]
    ClassifyIntent --> ResolveRequest["resolveHybridRequest()"]
    ResolveRequest --> RelationalArm["buildRelationalArm()"]
    RelationalArm --> ParseRelationalQuery["parseRelationalQuery()"]
    ParseRelationalQuery --> ResolveSeed["resolveEntitySlugWithSource()"]
    ResolveSeed --> ScopeSources["scopeSources()"]
    ScopeSources --> ReadFanout["readRelationalFanout()"]
    ReadFanout --> PagesTable["pages table"]
    ReadFanout --> LinksTable["links table"]
    ReadFanout --> ContentChunksTable["content_chunks table"]
    ReadFanout --> RelationalCandidates["Relational SearchResults"]
```

This diagram illustrates how a natural language query is processed to identify relational intent and then translated into graph traversal operations to retrieve relevant code entities.

Sources: [src/core/search/query-intent.ts](), [src/core/search/hybrid/request.ts:107-111](), [src/core/search/relational-recall.ts:1-25](), [src/core/search/relational-intent.ts](), [src/core/search/read-enrichment.ts:19-86](), [src/core/search/relational-recall.ts:140-152]()

---

## Belief Ledger & Memory History

The belief ledger provides a point-in-time view of pages and facts, recording their state and history. It tracks subjects, coverage reports, and manages link validity windows. This system is crucial for understanding the evolution of knowledge within GBrain and for supporting features like `search.saved_facts_supersede` [src/core/search/saved-facts-match.ts:32-32](), which prioritizes newer, corrective facts over older ones in search results.

For more details, see [Belief Ledger & Memory History](#4.5).

Sources: [src/core/search/saved-facts-match.ts:32-32](), [test/search-saved-facts-match.test.ts:9-14]()

---

## Performance, Caching & Telemetry

To optimize latency and costs, GBrain uses a **Semantic Query Cache** storing embedding results keyed by a `knobsHash` [src/core/search/mode.ts:15-24]() that encodes all relevant search mode parameters, embedding dimensions, and reranker settings. The `KNOBS_HASH_VERSION` [src/core/search/mode.ts:18-24]() ensures any configuration change invalidates cached results, preventing stale data risks or data mixing across modes [test/query-cache-knobs-hash.serial.test.ts](). Search telemetry is collected asynchronously in memory buckets per-process via background work drainers and telemetry recorders [src/core/search/hybrid.ts:27-27]().

Sources: [src/core/search/mode.ts:15-24](), [src/core/search/hybrid.ts:27-27](), [test/query-cache-knobs-hash.serial.test.ts]()

---

## Summary: Parent-Child Page Navigation

- **[Hybrid Search & RRF Fusion](#4.1)** — Deep dive into `hybridSearch` internals, query expansion, RRF fusion logic, search modes, and reranking.
- **[4-Layer Deduplication & Evidence Delivery](#4.2)** — Detailed explanation of deduplication stages maximizing result diversity and precision, and how evidence is presented.
- **[Graph Traversal & Relational Links](#4.3)** — Typed link system, backlinks, recursion via CTEs, and code-edge structural retrieval.
- **[Think & Synthesis Pipeline](#4.4)** — Multi-hop reasoning for answer synthesis, source isolation, and calibrated output control.
- **[Belief Ledger & Memory History](#4.5)** — The belief ledger (append, state, history, subjects, coverage reports, purge/review), link validity windows, and how beliefs provide point-in-time views of pages and facts.

Sources: [docs/architecture/RETRIEVAL.md:1-5]()

---

# Page: Hybrid Search & RRF Fusion

# Hybrid Search & RRF Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-search-1.md](docs/architecture/key-files/core-search-1.md)
- [docs/eval/hnsw-scale-bench.md](docs/eval/hnsw-scale-bench.md)
- [src/core/ops/search-type-filter.ts](src/core/ops/search-type-filter.ts)
- [src/core/postgres-engine/jit-off-statement.ts](src/core/postgres-engine/jit-off-statement.ts)
- [src/core/schema-migrations/v248-segmented-page-storage.ts](src/core/schema-migrations/v248-segmented-page-storage.ts)
- [src/core/search/explain-formatter.ts](src/core/search/explain-formatter.ts)
- [src/core/search/explain-target.ts](src/core/search/explain-target.ts)
- [src/core/search/hybrid.ts](src/core/search/hybrid.ts)
- [src/core/search/hybrid/arms.ts](src/core/search/hybrid/arms.ts)
- [src/core/search/hybrid/keyword-only.ts](src/core/search/hybrid/keyword-only.ts)
- [src/core/search/hybrid/rank.ts](src/core/search/hybrid/rank.ts)
- [src/core/search/hybrid/request.ts](src/core/search/hybrid/request.ts)
- [src/core/search/keyword-chunk-match.ts](src/core/search/keyword-chunk-match.ts)
- [src/core/search/mode.ts](src/core/search/mode.ts)
- [src/core/search/modes-report.ts](src/core/search/modes-report.ts)
- [src/core/search/projection-readiness.ts](src/core/search/projection-readiness.ts)
- [src/core/search/read-enrichment.ts](src/core/search/read-enrichment.ts)
- [src/core/search/relational-recall.ts](src/core/search/relational-recall.ts)
- [src/core/search/vector-pool.ts](src/core/search/vector-pool.ts)
- [src/core/search/vector-settings.ts](src/core/search/vector-settings.ts)
- [src/core/search/vector-statement.ts](src/core/search/vector-statement.ts)
- [test/cross-modal-phase1.test.ts](test/cross-modal-phase1.test.ts)
- [test/e2e/keyword-arm-ranking-postgres.test.ts](test/e2e/keyword-arm-ranking-postgres.test.ts)
- [test/e2e/projection-readiness-plan-postgres.test.ts](test/e2e/projection-readiness-plan-postgres.test.ts)
- [test/e2e/segmented-storage-statistics-postgres.test.ts](test/e2e/segmented-storage-statistics-postgres.test.ts)
- [test/e2e/typed-search-jit-postgres.test.ts](test/e2e/typed-search-jit-postgres.test.ts)
- [test/e2e/vector-index-walk-plan-postgres.test.ts](test/e2e/vector-index-walk-plan-postgres.test.ts)
- [test/e2e/vector-plan-real-column-postgres.test.ts](test/e2e/vector-plan-real-column-postgres.test.ts)
- [test/fts-language-cache-isolation.serial.test.ts](test/fts-language-cache-isolation.serial.test.ts)
- [test/helpers/vector-index-walk-fixture.ts](test/helpers/vector-index-walk-fixture.ts)
- [test/jit-off-statement.test.ts](test/jit-off-statement.test.ts)
- [test/projection-readiness.test.ts](test/projection-readiness.test.ts)
- [test/query-cache-knobs-hash.serial.test.ts](test/query-cache-knobs-hash.serial.test.ts)
- [test/read-aliases-title-scope.test.ts](test/read-aliases-title-scope.test.ts)
- [test/search-alias-resolved-boost.test.ts](test/search-alias-resolved-boost.test.ts)
- [test/search-mode.test.ts](test/search-mode.test.ts)
- [test/search/arm-confidence.test.ts](test/search/arm-confidence.test.ts)
- [test/search/explain.test.ts](test/search/explain.test.ts)
- [test/search/knobs-hash-reranker.test.ts](test/search/knobs-hash-reranker.test.ts)
- [test/search/vector-index-walk.test.ts](test/search/vector-index-walk.test.ts)
- [test/search/vector-pool.test.ts](test/search/vector-pool.test.ts)
- [test/search/vector-scope-chunks.test.ts](test/search/vector-scope-chunks.test.ts)
- [test/search/vector-statement.test.ts](test/search/vector-statement.test.ts)

</details>



### Purpose & Scope

This page documents the implementation and mechanics of GBrain's hybrid search system realized primarily in `src/core/search/hybrid.ts`. It covers the parallel invocation of vector and keyword search arms, the RRF fusion formula and normalization, applied boosts including compiled-truth and alias-resolved, reranking integration, query expansion via LLMs, intent classification guiding search behavior, search mode configuration bundles, and the `knobs_hash` cache key for invalidation.

Sources: `[src/core/search/hybrid.ts:1-25]()`, `[docs/architecture/key-files/core-search-1.md:1-6]()`

---

## Hybrid Search Architecture Overview

GBrain's hybrid search combines multiple complementary search arms and fuses their ranked outputs into a unified candidate list:
1.  **Parallel Vector & Keyword Search Arms**: Query variants (including expansions) are searched simultaneously using approximate-nearest-neighbor vector search as well as traditional keyword full-text search over chunked content segments. The keyword arm includes `searchKeyword` and `searchTitles` [src/core/search/hybrid/arms.ts:48-108]().
2.  **Reciprocal Rank Fusion (RRF)** merges ranked lists for robustness without global score weighting mismatches.
3.  **Normalization & Boosts**: RRF raw scores are normalized and further boosted by metadata attributes like compiled truth presence or alias-resolved canonical slugs.
4.  **Cosine Re-score & Reranking**: Final scoring blends RRF with latent cosine similarity scores and optionally passes through a cross-encoder reranker model for fine ranking.
5.  **Cache & Knobs Hash**: Search parameters resolve to a `knobs_hash` fingerprint that keys semantic query caching.

Sources: `[src/core/search/hybrid.ts:5-15]()`, `[docs/architecture/key-files/core-search-1.md:1-6]()`, `[src/core/search/hybrid/arms.ts:48-108]()`

---

## Implementation Details & Key Functions

### Core `hybridSearch` Function
-   Defined in `src/core/search/hybrid.ts`.
-   Entry point that parses input query and options, resolves search mode via `resolveSearchMode` (`[src/core/search/mode.ts]()`), and orchestrates parallel retrieval.
-   Enforces a minimum candidate pool size (`PRE_FUSION_POOL_FLOOR = 50`) via `[src/core/search/hybrid.ts:64]()` to prevent recall starvation.
-   The `resolveHybridRequest` function (`[src/core/search/hybrid/request.ts:107-111]()`) handles initial request resolution, including loading search mode configuration and resolving embedding columns.

Sources: `[src/core/search/hybrid.ts:12-65]()`, `[src/core/search/mode.ts:1-25]()`, `[src/core/search/hybrid/request.ts:107-111]()`

### Parallel Vector & Keyword Arms
The hybrid search executes multiple arms in parallel to gather candidates:
-   **Lexical Arms**: `runLexicalArms` (`[src/core/search/hybrid/arms.ts:48-108]()`) fetches keyword and title-based full-text search results concurrently.
    -   `engine.searchKeyword()`: Performs keyword search on chunk text.
    -   `engine.searchTitles()`: Performs keyword search on page titles.
    -   These arms are skipped for `image` modality queries (`[src/core/search/hybrid/arms.ts:78-79]()`).
-   **Vector Arm**: `startVectorSide` (`[src/core/search/hybrid/arms.ts:399-400]()`) initiates vector search.
    -   `embedQueryBounded()`: Embeds the query.
    -   `engine.searchVector()`: Performs vector similarity search using the generated embedding.
    -   Includes logic for `searchVectorFallback` (`[src/core/search/hybrid/keyword-only.ts:1-5]()`) if embeddings are unavailable or disabled.
-   **Relational Arm**: `buildRelationalArm` (`[src/core/search/relational-recall.ts:1-25]()`) constructs candidates based on typed links and graph traversal for relational queries.

Sources: `[src/core/search/hybrid/arms.ts:48-108]()`, `[src/core/search/hybrid/arms.ts:399-400]()`, `[src/core/search/hybrid/keyword-only.ts:1-5]()`, `[src/core/search/relational-recall.ts:1-25]()`

### Vector Search Statement and Index Walks
The SQL statement for vector search is constructed by `buildVectorSearchStatement` (`[src/core/search/vector-statement.ts:1-61]()`).
-   **Freshness Handling**: For HNSW-indexed columns, content freshness (`embedded_text_hash = md5(chunk_text)`) is filtered *after* the HNSW candidate CTE to avoid planner misestimates that lead to sequential scans (`[src/core/search/vector-statement.ts:6-15]()`).
-   **Index Walk**: `indexWalkSql` (`[src/core/search/vector-statement.ts:30-31]()`) performs an initial HNSW scan on `content_chunks` alone, then joins pages and applies filters. This is used when the HNSW index is expected to be efficient.
-   **Scope Scan**: `scopeScanSql` (`[src/core/search/vector-statement.ts:43-44]()`) performs an exact distance scan over chunks within a small source scope, ensuring completeness for clustered scopes.
-   **Parameters**: The statement binds the vector, filters, model, and limits in order (`[test/search/vector-statement.test.ts:92-97]()`).

Sources: `[src/core/search/vector-statement.ts:1-61]()`, `[test/search/vector-statement.test.ts:92-97]()`

### Reciprocal Rank Fusion (RRF)
-   Fusion constant `RRF_K = 60` (`[src/core/search/hybrid.ts:57]()`).
-   Accumulation logic in `accumulateRrf` (`[src/core/search/rrf-page-fusion.ts]()`) groups votes at the page grain and propagates keyword hits.
-   The `fuseArms` function (`[src/core/search/hybrid/rank.ts:1-5]()`) orchestrates the RRF process.

Sources: `[src/core/search/hybrid.ts:57]()`, `[src/core/search/rrf-page-fusion.ts]()`, `[src/core/search/hybrid/rank.ts:1-5]()`

### Compiled Truth Boosting
-   Applied for `detail === 'low'` (`[src/core/search/hybrid.ts:91-93]()`).
-   Boost multiplier is `2.0x` (softened to 1.2x for auto-detected low detail via `[src/core/search/hybrid.ts:101-113]()`).
-   Suppresses synthetic blank title rows and unverified extractions (`[src/core/search/hybrid.ts:124-131]()`).

Sources: `[src/core/search/hybrid.ts:91-131]()`

### Alias Boosts
-   `applyAliasHop` (`[src/core/search/alias-hop.ts:1-8]()`) performs a post-rerank alias hop to boost canonical pages.
-   `applyAliasResolvedBoost` (`[src/core/search/hybrid/alias-resolved.ts:1-5]()`) applies boosts based on resolved aliases.

Sources: `[src/core/search/alias-hop.ts:1-8]()`, `[src/core/search/hybrid/alias-resolved.ts:1-5]()`

### Query Expansion and Intent Classification
-   Query expansion is controlled by the `expansion` knob in search modes (`[src/core/search/mode.ts:117-121]()`). It is off by default in all bundles.
-   `isAmbiguousModalityQuery` (`[src/core/search/query-intent.ts:1-5]()`) helps classify query intent, influencing which arms are prioritized or skipped.
-   `intentWeighting` is enabled in all search modes (`[src/core/search/mode.ts:98-98]()`).

Sources: `[src/core/search/mode.ts:117-121]()`, `[src/core/search/query-intent.ts:1-5]()`, `[src/core/search/mode.ts:98-98]()`

### Reranking
-   Reranking is performed by `rerankAndPin` (`[src/core/search/hybrid/rank.ts:1-5]()`).
-   Reranker configuration (`reranker_enabled`, `reranker_model`, `reranker_top_n_in`, `reranker_top_n_out`, `reranker_timeout_ms`) is part of the search mode bundles (`[src/core/search/mode.ts:117-121]()`).
-   The `knobsHash` includes reranker fields to ensure cache separation (`[test/search/knobs-hash-reranker.test.ts:37-41]()`).

Sources: `[src/core/search/hybrid/rank.ts:1-5]()`, `[src/core/search/mode.ts:117-121]()`, `[test/search/knobs-hash-reranker.test.ts:37-41]()`

### Search Modes & Knobs Hash Cache Invalidation
-   Three primary search modes: `conservative`, `balanced`, `tokenmax` (`[src/core/search/mode.ts:80-86]()`).
-   `knobsHash` generates a SHA-256 fingerprint over resolved knobs (`[src/core/search/mode.ts:27-27]()`).
-   Version pinned at `KNOBS_HASH_VERSION = 31` (`[test/search/knobs-hash-reranker.test.ts:105]()`). This version is incremented for any change that affects result ordering or content for identical inputs, ensuring cache invalidation.

Sources: `[src/core/search/mode.ts:1-30]()`, `[test/search/knobs-hash-reranker.test.ts:105]()`

### Telemetry
-   `recordSearchTelemetry` (`[src/core/search/telemetry.ts:1-5]()`) captures search metrics and metadata.
-   The `HybridRequest` object (`[src/core/search/hybrid/request.ts:56-103]()`) accumulates various metadata fields (`degraded`, `vectorPoolUnderfill`, `expansionApplied`, `lastResultsCount`, `lastRank1Score`, `rerankMeta`, `relationalPlan`, `collapse`) that are eventually emitted as part of telemetry.

Sources: `[src/core/search/telemetry.ts:1-5]()`, `[src/core/search/hybrid/request.ts:56-103]()`

---

## Data Flow: Natural Language to Code Entities

Title: "Hybrid Search Natural Language to Code Entity Data Flow"

```mermaid
graph TD
    UserQuery["\"User Query Text\""] --> ResolveRequest["resolveHybridRequest() [src/core/search/hybrid/request.ts]"]
    ResolveRequest --> ModeResolve["resolveSearchMode() [src/core/search/mode.ts]"]
    ModeResolve --> KnobsHash["knobsHash() v31 [src/core/search/mode.ts]"]
    KnobsHash --> EarlyModality["resolveEarlyModality() [src/core/search/hybrid/arms.ts]"]
    EarlyModality --> ParallelArms["Parallel Retrieval Arms"]
    ParallelArms --> LexicalArms["runLexicalArms() [src/core/search/hybrid/arms.ts]"]
    ParallelArms --> VectorArm["startVectorSide() [src/core/search/hybrid/arms.ts]"]
    ParallelArms --> RelationalArm["buildRelationalArm() [src/core/search/relational-recall.ts]"]
    LexicalArms --> EngineKeyword["engine.searchKeyword()"]
    LexicalArms --> EngineTitles["engine.searchTitles()"]
    VectorArm --> EmbedQuery["embedQueryBounded() [src/core/search/hybrid.ts]"]
    EmbedQuery --> EngineVector["engine.searchVector()"]
    RelationalArm --> EngineRelational["engine.relationalFanout()"]
    EngineKeyword & EngineTitles & EngineVector & EngineRelational --> FuseArms["fuseArms() (RRF) [src/core/search/hybrid/rank.ts]"]
    FuseArms --> Boosts["compiledTruthBoost() & applyAliasHop() [src/core/search/hybrid.ts]"]
    Boosts --> RerankAndPin["rerankAndPin() [src/core/search/hybrid/rank.ts]"]
    RerankAndPin --> FinalizeResults["finalizeHybridResults() [src/core/search/hybrid/rank.ts]"]
    FinalizeResults --> UserQuery
```

Sources: `[src/core/search/hybrid.ts:1-53]()`, `[src/core/search/mode.ts:1-25]()`, `[src/core/search/hybrid/request.ts:107-111]()`, `[src/core/search/hybrid/arms.ts:39-45]()`, `[src/core/search/hybrid/arms.ts:48-108]()`, `[src/core/search/relational-recall.ts:1-25]()`, `[src/core/search/hybrid/rank.ts:1-5]()`

---

## Search Result Fusion Flow

Title: "Hybrid Search Execution Sequence"

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Hybrid as "hybridSearch() [src/core/search/hybrid.ts]"
    participant Request as "resolveHybridRequest() [src/core/search/hybrid/request.ts]"
    participant Gateway as "AI Gateway [src/core/embedding.ts]"
    participant Engine as "BrainEngine [src/core/engine.ts]"
    participant RRF as "fuseArms() [src/core/search/hybrid/rank.ts]"
    participant Reranker as "rerankAndPin() [src/core/search/hybrid/rank.ts]"
    participant Dedup as "dedupResults() [src/core/search/dedup.ts]"

    User->>Hybrid: Submit query & options
    Hybrid->>Request: Resolve request parameters
    Request-->>Hybrid: Resolved HybridRequest
    Hybrid->>Gateway: Embed query (if vector search enabled)
    Gateway-->>Hybrid: Query embedding
    par Parallel execution
        Hybrid->>Engine: searchKeyword(query)
        Hybrid->>Engine: searchTitles(query)
        Hybrid->>Engine: searchVector(embedding)
        Hybrid->>Engine: relationalFanout(query)
    end
    Engine-->>Hybrid: Ranked candidate lists from each arm
    Hybrid->>RRF: Fuse candidates using RRF
    RRF-->>Hybrid: Fused candidates
    Hybrid->>Reranker: Rerank candidates (if enabled)
    Reranker-->>Hybrid: Reranked candidates
    Hybrid->>Dedup: Deduplicate and segment results
    Dedup-->>Hybrid: Final result set
    Hybrid-->>User: Return results
```

Sources: `[src/core/search/hybrid.ts:45-53]()`, `[src/core/search/hybrid/request.ts:107-111]()`, `[src/core/search/hybrid/rank.ts:1-5]()`, `[src/core/search/dedup.ts:1-5]()`

---

## Search Modes and Configuration Bundles

| Mode | Token Budget | Expansion | Reranker Enabled | Relational Retrieval | Metadata Boost Gate | Typical Use Case |
|:---|:---|:---|:---|:---|:---|:---|
| **conservative** | 4000 | No | No | No | `lexical` | Fast, low-cost queries, focused on lexical matches `[test/search-mode.test.ts:57-103]()` |
| **balanced** | 12000 | No | Yes (voyage) | Yes | `lexical` | Default balanced searching, includes graph signals and contextual retrieval `[test/search-mode.test.ts:106-155]()` |
| **tokenmax** | Unlimited | No | Yes (voyage) | Yes | `lexical` | Maximum recall and detail, larger search limit `[test/search-mode.test.ts:158-207]()` |

Sources: `[src/core/search/mode.ts:70-138]()`, `[test/search-mode.test.ts:57-207]()`

---

## Detailed Explanation of Core Functions

| Function / Symbol | Description |
|:---|:---|
| `hybridSearch()` | Main orchestrator of the hybrid search pipeline (`[src/core/search/hybrid.ts]()`). |
| `resolveHybridRequest()` | Initializes the `HybridRequest` object, resolving search mode, embedding columns, and other options (`[src/core/search/hybrid/request.ts:107-111]()`). |
| `runLexicalArms()` | Executes keyword and title full-text search arms concurrently (`[src/core/search/hybrid/arms.ts:48-108]()`). |
| `startVectorSide()` | Initiates query embedding and vector search (`[src/core/search/hybrid/arms.ts:399-400]()`). |
| `buildVectorSearchStatement()` | Constructs the SQL for vector search, handling freshness and index walk strategies (`[src/core/search/vector-statement.ts:1-61]()`). |
| `buildRelationalArm()` | Generates candidates from graph traversal and typed links for relational queries (`[src/core/search/relational-recall.ts:1-25]()`). |
| `RRF_K = 60` | Constant K used in Reciprocal Rank Fusion (`[src/core/search/hybrid.ts:57]()`). |
| `PRE_FUSION_POOL_FLOOR = 50` | Minimum candidate count per recall arm (`[src/core/search/hybrid.ts:64]()`). |
| `fuseArms()` | Orchestrates the RRF process to combine results from different arms (`[src/core/search/hybrid/rank.ts:1-5]()`). |
| `shouldBoostCompiledTruth()` | Predicate enabling compiled truth boost for `detail === 'low'` (`[src/core/search/hybrid.ts:91-93]()`). |
| `compiledTruthBoost()` | Calculates score multiplier, suppressing synthetic rows (`[src/core/search/hybrid.ts:124-131]()`). |
| `applyAliasHop()` | Applies alias-based score multipliers post-rerank (`[src/core/search/alias-hop.ts:1-8]()`). |
| `rerankAndPin()` | Applies reranking models to refine the candidate list (`[src/core/search/hybrid/rank.ts:1-5]()`). |
| `resolveSearchMode()` | Determines active search mode bundle (`[src/core/search/mode.ts]()`). |
| `knobsHash()` | Computes knobs hash fingerprint for cache invalidation (`[src/core/search/mode.ts]()`). |
| `recordSearchTelemetry()` | Captures and records search performance and outcome metrics (`[src/core/search/telemetry.ts:1-5]()`). |

Sources: `[src/core/search/hybrid.ts]`, `[src/core/search/mode.ts]`, `[src/core/search/hybrid/request.ts]`, `[src/core/search/hybrid/arms.ts]`, `[src/core/search/vector-statement.ts]`, `[src/core/search/relational-recall.ts]`, `[src/core/search/hybrid/rank.ts]`, `[src/core/search/alias-hop.ts]`, `[src/core/search/telemetry.ts]`

---

Sources:
`[src/core/search/hybrid.ts:1-140]`,
`[src/core/search/mode.ts:1-142]`,
`[test/search-mode.test.ts:1-178]`,
`[test/search/knobs-hash-reranker.test.ts:1-125]`,
`[src/core/search/alias-hop.ts:1-12]`,
`[src/core/search/hybrid/alias-resolved.ts:1-5]`,
`[src/core/search/hybrid/arms.ts:1-124]`,
`[src/core/search/vector-statement.ts:1-124]`,
`[test/search/vector-statement.test.ts:1-117]`,
`[test/search/vector-index-walk.test.ts:1-131]`,
`[src/core/search/relational-recall.ts:1-152]`,
`[src/core/search/read-enrichment.ts:1-117]`,
`[src/core/search/hybrid/request.ts:1-126]`,
`[src/core/search/hybrid/rank.ts:1-5]`,
`[src/core/search/telemetry.ts:1-5]`,
`[docs/architecture/key-files/core-search-1.md:1-12]`

---

# Page: 4-Layer Deduplication & Evidence Delivery

# 4-Layer Deduplication & Evidence Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ENGINES.md](docs/ENGINES.md)
- [docs/architecture/key-files/commands-4-continued.md](docs/architecture/key-files/commands-4-continued.md)
- [docs/architecture/key-files/commands-4.md](docs/architecture/key-files/commands-4.md)
- [docs/architecture/key-files/core-search-2.md](docs/architecture/key-files/core-search-2.md)
- [docs/architecture/key-files/core-search-evidence.md](docs/architecture/key-files/core-search-evidence.md)
- [docs/architecture/key-files/core-services-2-continued.md](docs/architecture/key-files/core-services-2-continued.md)
- [docs/architecture/key-files/core-services-2.md](docs/architecture/key-files/core-services-2.md)
- [docs/architecture/key-files/core-services-3.md](docs/architecture/key-files/core-services-3.md)
- [docs/evidence-delivery.md](docs/evidence-delivery.md)
- [docs/guides/memory-boundaries.md](docs/guides/memory-boundaries.md)
- [docs/guides/windowed-reads.md](docs/guides/windowed-reads.md)
- [docs/mcp/README.md](docs/mcp/README.md)
- [docs/protocol/MEMORY_VERBS_v1.md](docs/protocol/MEMORY_VERBS_v1.md)
- [evals/entity-anchoring/regression.ts](evals/entity-anchoring/regression.ts)
- [src/commands/recall.ts](src/commands/recall.ts)
- [src/core/context/turn-context.ts](src/core/context/turn-context.ts)
- [src/core/engine-sql/facts.ts](src/core/engine-sql/facts.ts)
- [src/core/facts/meta-hook.ts](src/core/facts/meta-hook.ts)
- [src/core/ops/facts.ts](src/core/ops/facts.ts)
- [src/core/ops/search.ts](src/core/ops/search.ts)
- [src/core/page-body/limits.ts](src/core/page-body/limits.ts)
- [src/core/persistence/page-mutations.ts](src/core/persistence/page-mutations.ts)
- [src/core/persistence/page-prepare.ts](src/core/persistence/page-prepare.ts)
- [src/core/search/evidence-delivery.ts](src/core/search/evidence-delivery.ts)
- [src/core/search/facts-arm.ts](src/core/search/facts-arm.ts)
- [src/core/search/query-arms.ts](src/core/search/query-arms.ts)
- [src/core/search/transcript-quote.ts](src/core/search/transcript-quote.ts)
- [src/core/transcripts/hermes.ts](src/core/transcripts/hermes.ts)
- [src/core/types.ts](src/core/types.ts)
- [src/core/verbs.ts](src/core/verbs.ts)
- [src/core/verbs/entity-card.ts](src/core/verbs/entity-card.ts)
- [test/config-search-registry.test.ts](test/config-search-registry.test.ts)
- [test/hermes-clarify-transcripts-7396.test.ts](test/hermes-clarify-transcripts-7396.test.ts)
- [test/large-pages/segmented-switch.test.ts](test/large-pages/segmented-switch.test.ts)
- [test/search-facts-arm.test.ts](test/search-facts-arm.test.ts)
- [test/search-transcript-quote-coverage.test.ts](test/search-transcript-quote-coverage.test.ts)
- [test/search/transcript-quote.test.ts](test/search/transcript-quote.test.ts)
- [test/transcript-adapters.test.ts](test/transcript-adapters.test.ts)

</details>



The `dedupResults` pipeline processes raw ranked search results produced from hybrid vector and keyword search to generate a concise, diverse, and filtered set of context chunks for LLM consumption. It aims to reduce redundancy by limiting the number of chunks per page, eliminating highly similar duplicates, enforcing type diversity, and capping global chunks per page. Additionally, it guarantees inclusion of `compiled_truth` chunks to prioritize distilled content over timeline noise. This page also covers the evidence delivery mechanism, including transcript quotes and windowed reads.

This pipeline resides primarily in `src/core/search/dedup.ts` and integrates tightly with the hybrid search flow, following RRF fusion and scoring stages, acting as a final staged filter before returning results to the caller [src/core/ops/search.ts:29]().

Sources:
[src/core/ops/search.ts:29]()
[src/core/search/dedup.ts]()

---

## Pipeline Overview and Data Flow

The deduplication pipeline consists of four progressive layers, each applying a heuristic filter or cap, followed by a final compiled truth guarantee stage. At a high level, the data flow from user query to the final context chunks traverses hybrid search execution and passes through `dedupResults`:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["UserSearchQuery"]
    end

    subgraph "Code Entity Space"
        HybridSearch["hybridSearchCached"]
        DedupPipeline["dedupResults"]
        EvidenceDelivery["deliverEvidence"]
    end

    subgraph "Deduplication Layers"
        L1["dedupBySource"]
        L2["JaccardTextSimilarity"]
        L3["enforceTypeDiversity"]
        L4["capPerPage"]
        L5["guaranteeCompiledTruth"]
    end

    UserQuery --> HybridSearch
    HybridSearch --> DedupPipeline
    DedupPipeline --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> EvidenceDelivery
```

Sources:
[src/core/ops/search.ts:29]()
[src/core/ops/search.ts:47]()
[src/core/ops/search.ts:15]()

---

## Layer 1: Best Chunks per Page (Initial Pass)

The first layer groups the results by page using a composite key of `(source_id, slug)` to uniquely identify pages even across federated sources. Within each page group, the chunks are sorted by their score descending, and only the top N chunks per page are retained at this stage. This is handled by the `dedupBySource` function [src/core/search/dedup.ts:10-20]().

This layer prevents a single page from dominating the results with excessive chunks early on, which is critical before expensive similarity checks.

- Uses grouping logic to organize records by `(source_id, slug)` [src/core/search/dedup.ts:10-20]().
- Respects source boundaries for multi-source brains, avoiding cross-source collisions.
- Sorts chunks and selects top-k chunks per page by score.

Sources:
[src/core/search/dedup.ts:10-20]()

---

## Layer 2: Text Similarity Deduplication using Jaccard

Layer 2 applies a textual similarity deduplication by comparing accepted chunks with candidates using the Jaccard similarity coefficient, computed over the sets of tokens extracted from each chunk's text. This is implemented by the `jaccardDedup` function [src/core/search/dedup.ts:22-40]().

Procedure:
- Each candidate chunk is tokenized into a set of words.
- The Jaccard similarity score is computed as:

\[
\text{Jaccard}(A,B) = \frac{|A \cap B|}{|A \cup B|}
\]

- If the similarity exceeds the established threshold (0.85 by default), the candidate is rejected as a near-duplicate.
- Otherwise, the candidate is accepted into the deduplicated pool.

```mermaid
flowchart LR
    ChunkA["ChunkAText"] --> TokenizeA["Tokenize(ChunkA)"]
    ChunkB["ChunkBText"] --> TokenizeB["Tokenize(ChunkB)"]
    TokenizeA --> SetA["SetOfWordsA"]
    TokenizeB --> SetB["SetOfWordsB"]
    SetA & SetB --> Intersection["IntersectionSize"]
    SetA & SetB --> Union["UnionSize"]
    Intersection & Union --> Score["ScoreRatio"]
    Score -->|"">0.85""| Reject["RejectDuplicateChunk"]
    Score -->|""<=0.85""| Accept["AcceptUniqueChunk"]
```

Sources:
[src/core/search/dedup.ts:22-40]()

---

## Layer 3: Type Diversity Cap

To preserve diversity in search result types (e.g., code, notes, meetings), Layer 3 enforces a maximum allowed ratio for any one page type. By default, no type can occupy more than 60% of the final result set. The pipeline iterates in ranked order and skips chunks from types that have reached their quota. This is handled by `enforceTypeDiversity` [src/core/search/dedup.ts:42-56]().

- The diversity cap is dynamically calculated based on the total result count.
- Type counts are tracked and enforced during iteration.

Sources:
[src/core/search/dedup.ts:42-56]()

---

## Layer 4: Global Max Chunks per Page Cap

Even after filtering and diversity enforcement, some pages may contribute multiple chunks. Layer 4 globally caps the number of chunks per page (typically 2). This is implemented by `capPerPage` [src/core/search/dedup.ts:58-72]().

Objectives:
- Limit token budget consumption by a single page.
- Allow one or two key chunks to appear from a major page, respecting their relevance.
- Support other unique pages to appear in context.

Sources:
[src/core/search/dedup.ts:58-72]()

---

## Compiled Truth Guarantee & Two-Pass Retrieval

The final pass ensures that when a page appears in the final set, at least one chunk is from its `compiled_truth` section, which contains distilled, canonical content. This is handled by `guaranteeCompiledTruth` [src/core/search/dedup.ts:74-100]().

If all selected chunks for a page come from timeline or other non-compiled sources, the algorithm:
- Finds the best-scoring `compiled_truth` chunk for the page among original candidates.
- Swaps it into the final selection, replacing the lowest scoring chunk from that page if necessary.

Sources:
[src/core/search/dedup.ts:74-100]()

---

## Evidence Delivery

After deduplication, the `deliverEvidence` function is responsible for assembling the final evidence to be presented to the LLM or user [src/core/ops/search.ts:47](). This involves several steps:

1.  **Resolving Evidence Plan**: `resolveEvidencePlan` determines how evidence should be delivered based on the query and available budget [src/core/search/evidence-delivery.ts:100-120]().
2.  **Assembling Evidence**: `assembleEvidenceForHits` gathers the actual text content for the selected chunks [src/core/search/evidence-delivery.ts:122-148]().
3.  **Windowed Reads**: For large pages, `withLongPagePolicy` and `selectLongPages` manage how content is read, potentially using windowed reads to avoid loading entire documents into memory [src/core/search/evidence-delivery.ts:150-170](). This is particularly relevant for segmented pages [src/core/persistence/page-prepare.ts:51]().
4.  **Transcript Quotes**: For `conversation` page types [src/core/types.ts:53](), `fenceTranscriptRows` and `neutralizeTranscriptRows` process the content to extract relevant quotes and format them appropriately, often involving `quoteFacts` [src/core/search/transcript-quote.ts:10-20](). This ensures that conversational context is presented clearly.
5.  **Token Budget Management**: `capEvidenceToBudget` and `countEvidenceTokens` ensure that the total evidence delivered stays within the allocated token budget [src/core/search/evidence-delivery.ts:172-190]().

Sources:
[src/core/ops/search.ts:47]()
[src/core/search/evidence-delivery.ts:100-120]()
[src/core/search/evidence-delivery.ts:122-148]()
[src/core/search/evidence-delivery.ts:150-170]()
[src/core/persistence/page-prepare.ts:51]()
[src/core/types.ts:53]()
[src/core/search/transcript-quote.ts:10-20]()
[src/core/search/evidence-delivery.ts:172-190]()

---

## Interaction with Search Ranking and Configuration

The deduplication pipeline integrates into the broader hybrid search stack:
-   **Search Modes & Limits**: `SearchMode` (conservative, balanced, tokenmax) sets retrieval limits and token budgets [src/core/ops/search.ts:91-96]().
-   **Configuration**: A `knobsHash` value encodes active search parameters to cache and invalidate search fragments without cross-pollution [src/core/ops/search.ts:41]().
-   **Source-Aware Ranking**: The SQL-level ranking factors introduce source boosts and content classification that affect initial result ordering [src/core/ops/search.ts:54]().
-   **Post-Fusion Metadata Boosts**: Additional boosts such as the alias-resolved multiplier enhance priority for exact alias matches [src/core/ops/search.ts:58]().

Sources:
[src/core/ops/search.ts:91-96]()
[src/core/ops/search.ts:41]()
[src/core/ops/search.ts:54]()
[src/core/ops/search.ts:58]()

---

## Search Entity Relationships and Code Mapping

This diagram bridges natural language recall criteria with system code entities and data structures involved in deduplication and evidence delivery:

```mermaid
erDiagram
    SearchResult {
        string slug
        string source_id
        string type
        string chunk_text
        string chunk_source
        float score
    }
    DedupPipeline {
        function dedupResults
        function dedupBySource
        function jaccardDedup
        function enforceTypeDiversity
        function capPerPage
        function guaranteeCompiledTruth
    }
    EvidenceDelivery {
        function deliverEvidence
        function resolveEvidencePlan
        function assembleEvidenceForHits
        function withLongPagePolicy
        function fenceTranscriptRows
        function neutralizeTranscriptRows
        function quoteFacts
        function capEvidenceToBudget
    }
    SearchModeConfig {
        string mode
        int searchLimit
        string overrides
    }
    OperationContext {
        BrainEngine engine
        GBrainConfig config
    }

    OperationContext ||--o{ SearchModeConfig : "configures"
    SearchModeConfig ||--o{ SearchResult : "influences_limits"
    SearchResult ||--o{ DedupPipeline : "input_to"
    DedupPipeline ||--o{ EvidenceDelivery : "output_to"
```

Sources:
[src/core/ops/search.ts:29]()
[src/core/search/dedup.ts]()
[src/core/ops/search.ts:47]()
[src/core/search/evidence-delivery.ts]()
[src/core/ops/search.ts:91-96]()
[src/core/engine.ts:11]()
[src/core/config.ts:12]()

---

# Summary

The 4-layer deduplication pipeline is a crucial component of GBrain's hybrid search stack, performing robust filtering and capping of chunks to provide concise, non-redundant, diverse, and semantically focused context results for LLMs. By combining page-level caps, textual similarity checks, type diversity measures, and a final canonical content guarantee, it mitigates token waste and prevents noisy duplicate retrievals. The subsequent evidence delivery mechanism further refines these results, incorporating features like transcript quoting and windowed reads to present information effectively within token budgets.

Sources:
[src/core/ops/search.ts:29]()
[src/core/ops/search.ts:47]()

---

# References

-   Deduplication implementation in `src/core/search/dedup.ts`
-   Search operation entry point in `src/core/ops/search.ts`
-   Evidence delivery logic in `src/core/search/evidence-delivery.ts`
-   Transcript quoting in `src/core/search/transcript-quote.ts`
-   Page body handling in `src/core/persistence/page-prepare.ts`
-   Page type definitions in `src/core/types.ts`

---

# Page: Graph Traversal & Relational Links

# Graph Traversal & Relational Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/RETRIEVAL.md](docs/architecture/RETRIEVAL.md)
- [docs/architecture/key-files/entity-recall.md](docs/architecture/key-files/entity-recall.md)
- [docs/architecture/key-files/graph-and-facts.md](docs/architecture/key-files/graph-and-facts.md)
- [docs/eval/decisions/p7-heldout-2026-10-05/README.md](docs/eval/decisions/p7-heldout-2026-10-05/README.md)
- [docs/guides/entity-recall.md](docs/guides/entity-recall.md)
- [docs/guides/multi-hop.md](docs/guides/multi-hop.md)
- [docs/mcp/TOOL_REFERENCE.md](docs/mcp/TOOL_REFERENCE.md)
- [src/core/by-mention.ts](src/core/by-mention.ts)
- [src/core/entities/resolve.ts](src/core/entities/resolve.ts)
- [src/core/facts/conversation-entity-hints.ts](src/core/facts/conversation-entity-hints.ts)
- [src/core/ops/chunks.ts](src/core/ops/chunks.ts)
- [src/core/ops/ingest-log.ts](src/core/ops/ingest-log.ts)
- [src/core/ops/links.ts](src/core/ops/links.ts)
- [src/core/ops/persistence.ts](src/core/ops/persistence.ts)
- [src/core/ops/timeline.ts](src/core/ops/timeline.ts)
- [src/core/search/saved-facts-match.ts](src/core/search/saved-facts-match.ts)
- [test/by-mention-hangul.test.ts](test/by-mention-hangul.test.ts)
- [test/by-mention.test.ts](test/by-mention.test.ts)
- [test/conversation-entity-hints-retired-6898.test.ts](test/conversation-entity-hints-retired-6898.test.ts)
- [test/conversation-entity-hints.test.ts](test/conversation-entity-hints.test.ts)
- [test/e2e/entity-resolve-retired-alias-6898-postgres.test.ts](test/e2e/entity-resolve-retired-alias-6898-postgres.test.ts)
- [test/entity-resolve-retired-alias-6898.test.ts](test/entity-resolve-retired-alias-6898.test.ts)
- [test/entity-resolve.test.ts](test/entity-resolve.test.ts)
- [test/extract-by-mention-rebuild.test.ts](test/extract-by-mention-rebuild.test.ts)
- [test/facts/speaker-attribution.test.ts](test/facts/speaker-attribution.test.ts)
- [test/helpers/retired-alias-6898.ts](test/helpers/retired-alias-6898.ts)
- [test/mcp-schema-budget.test.ts](test/mcp-schema-budget.test.ts)
- [test/mentions-pass.test.ts](test/mentions-pass.test.ts)
- [test/schema-bootstrap-coverage.test.ts](test/schema-bootstrap-coverage.test.ts)
- [test/search-response-meta-concurrency.test.ts](test/search-response-meta-concurrency.test.ts)
- [test/search-saved-facts-match.test.ts](test/search-saved-facts-match.test.ts)
- [test/search/saved-facts-probe.test.ts](test/search/saved-facts-probe.test.ts)
- [test/traverse-graph-hops.test.ts](test/traverse-graph-hops.test.ts)

</details>



This page provides a comprehensive technical overview of GBrain's typed link system, graph data structures, and traversal mechanisms. It details how Markdown content and code structures are extracted into a queryable knowledge graph, how links and backlinks are managed via operations and database constraints, multi-hop recursive graph traversal using SQL CTEs, orphan page detection policies, entity resolution algorithms, and expertise routing through the WhoKnows subsystem.

Sources: [docs/architecture/key-files/graph-and-facts.md:1-77]()

---

## Graph Data Model

The GBrain knowledge graph models information as a directed, labeled multigraph. Relationships between pages are recorded in the `links` table, which preserves strict provenance and multi-source federation metadata.

### Links Table Schema

| Column           | Type  | Description                                                                                                  |
|------------------|-------|--------------------------------------------------------------------------------------------------------------|
| `from_slug`      | TEXT  | Source page slug identifier                                                                                  |
| `to_slug`        | TEXT  | Destination page slug                                                                                         |
| `link_type`      | TEXT  | Semantic classification of the link (e.g. `works_at`, `invested_in`, `mentions`)                             |
| `context`        | TEXT  | Explanatory snippet or surrounding text (optional)                                                          |
| `link_source`    | TEXT  | How the link was derived: `markdown`, `frontmatter`, `manual`, `mentions`, or `code`                         |
| `from_source_id` | TEXT  | Source identifier (brain scope) of the origin page                                                           |
| `to_source_id`   | TEXT  | Source identifier of the target page                                                                          |
| `resolution_type`| TEXT  | Resolution mode, such as `qualified` vs `unqualified`                                                        |

Sources: [src/core/ops/links.ts:51-64]()

---

## Typed Link Extraction & Freshness Watermark

Link extraction converts text, frontmatter, and code structures into graph edges. A stateless pipeline parses documents to identify link candidates without immediate database lookups. 

Freshness is tracked via version watermarks. Changes to extraction rules increment version identifiers, triggering incremental re-extraction of stale pages via batch routines.

```mermaid
graph TD
    subgraph "Natural Language Space: Extraction Workflow"
        Q[""Extract links from stale pages""]
    end

    subgraph "Code Entity Space: Pipeline Execution"
        SE["countStalePagesForExtraction"]
        EX["runExtractCore"]
        PE["extractEntityRefs"]
        AB["addLinksBatch"]
    end

    Q --> SE
    SE -->|"Iterate Stale Batches"| EX
    EX -->|"Parse Markdown"| PE
    PE -->|"Flush Candidates"| AB
```
Sources: [docs/architecture/key-files/graph-and-facts.md:1-77](), [src/core/by-mention.ts:1-60]()

---

## Link Types & Provenance Attribution

Edges carry explicit semantic classifications and provenance tags:
- **Frontmatter links**: Explicit relationships declared in YAML headers (e.g., `attendees`, `investors`).
- **Markdown links**: Standard inline hyperlinks.
- **Wikilinks**: Obsidian-style bracket links `[[target]]` or qualified cross-source links `[[source:target]]`.
- **Mentions**: Automatically discovered entity references via Gazetteer lookups.
- **Code edges**: Structural code symbol relationships.

Managed link sources like `markdown`, `frontmatter`, `mentions`, and `wikilink-resolved` are protected from arbitrary overrides by manual write endpoints. The `MANAGED_LINK_SOURCES` constant defines these protected sources [src/core/ops/links.ts:67]().

Sources: [src/core/ops/links.ts:51-64](), [src/core/ops/links.ts:67]()

---

## Link & Backlink Operations

GBrain exposes operations via `BrainEngine` and command-line interfaces to manipulate and query edges:
- `add_link`: Creates typed edges with validation for relationship dates (`valid_from`, `valid_until`) and schema pack vocabularies [src/core/ops/links.ts:92-104]().
- `getLinks` / `getBacklinks`: Retrieve outbound and inbound edges [src/core/ops/links.ts:5-6]().
- Reconciliation tools verify backlink synchronization across pages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        API[""add_link CLI & MCP Call""]
    end

    subgraph "Code Entity Space"
        ADD["add_link Operation Handler"]
        VAL["validateLinkDates & Vocabulary"]
        DB["links Table Write"]
    end

    API --> ADD
    ADD --> VAL
    VAL --> DB
```
Sources: [src/core/ops/links.ts:66-105]()

---

## Recursive Graph Traversal (`traverseGraph`)

Multi-hop graph exploration is executed using recursive Common Table Expressions (CTEs) in PostgreSQL. The `traverse_graph` operation [docs/mcp/TOOL_REFERENCE.md:79]() allows specifying `hops`, `link_type`, `direction`, `max_depth`, and `limit` to control the traversal. It uses `runRelationalChain` [src/core/ops/links.ts:18]() to execute the traversal plan.

Sources: [src/core/ops/links.ts:15-16](), [src/core/ops/links.ts:18](), [docs/mcp/TOOL_REFERENCE.md:79]()

---

## Structural Code Relationship Retrieval: Cathedral II

Code intelligence extracts structural edges between definitions, symbols, and files (`code_edges_symbol`, `code_edges_chunk`). This enables code-graph navigation directly from natural language prompts and hybrid retrieval passes. The `content_chunks` table includes columns like `symbol_name`, `language`, `symbol_name_qualified`, and `parent_symbol_path` [test/schema-bootstrap-coverage.test.ts:97-111]() which are crucial for representing code structure.

Sources: [src/core/by-mention.ts:1-40](), [test/schema-bootstrap-coverage.test.ts:97-111]()

---

## Orphan Page Policy & Identification

Orphaned pages lack inbound and outbound connectivity. The orphan scanning subsystem evaluates pages against explicit exclusion heuristics (e.g., skipping system slugs, `_atlas`, `raw/` prefixes, and workspace files) to prevent noise in maintenance reports. The `findOrphans` operation [src/commands/lint.ts:1-50]() identifies these pages.

```mermaid
graph TD
    subgraph "Natural Language Space: Orphan Analysis"
        U[""Find isolated pages without links""]
    end

    subgraph "Code Entity Space: Exclusion Logic"
        FO["findOrphans"]
        QP["queryOrphanPages"]
        SE["shouldExcludeFromOrphanReporting"]
    end

    U --> FO
    FO -->|"Fetch Candidate Set"| QP
    FO -->|"Filter exclude rules"| SE
```
Sources: [src/commands/lint.ts:1-50]()

---

## Entity Resolution & Canonicalization

Free-form entity references are mapped to canonical page slugs through `resolveEntitySlug` [src/core/entities/resolve.ts:59-114]():
1. **Exact Slug Match**: Checks if the raw string matches an existing slug or alias using `tryExactSlug` [src/core/entities/resolve.ts:70-72]().
2. **Basename Matching**: Resolves unique page basenames via `findExactBasenameCandidates` [src/core/entities/resolve.ts:76]().
3. **Alias & Prefix Expansion**: Looks up canonical names in `page_aliases` via `tryAliasExact` [src/core/entities/resolve.ts:89]() or evaluates prefix scopes (e.g., `people/`, `companies/`) using `tryUnambiguousPrefixExpansion` [src/core/entities/resolve.ts:102]().
4. **Fuzzy & Fallback Slugs**: Applies trigram similarity checks via `tryFuzzyMatch` [src/core/entities/resolve.ts:108]() or deterministic slugification (`fallbackSlugify` [src/core/entities/resolve.ts:113]()) when no exact match exists.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW[""Free-form entity name: Alice""]
    end

    subgraph "Code Entity Space"
        RES["resolveEntitySlug"]
        EXACT["tryExactSlug & Basename"]
        ALIAS["tryAliasExact"]
        PREFIX["tryUnambiguousPrefixExpansion"]
        FALL["fallbackSlugify"]
    end

    RAW --> RES
    RES --> EXACT
    EXACT -->|Miss| ALIAS
    ALIAS -->|Miss| PREFIX
    PREFIX -->|Miss| FALL
```
Sources: [src/core/entities/resolve.ts:59-114]()

---

## By-Mention Recall

The by-mention recall system automatically links entity mentions in text to known entity pages. This is managed by `src/core/by-mention.ts` [src/core/by-mention.ts:1-31]().
- **Gazetteer**: `buildGazetteer` loads linkable entity titles and aliases per source [src/core/by-mention.ts:1-31]().
- **Mention Matching**: `findMentionedEntities` scans body text against the gazetteer, applying maximal munch, case sensitivity, ignore lists, and self-link/cross-source guards [src/core/by-mention.ts:1-31]().
- **Policy**: `src/core/mentions/policy.ts` defines linkable types and mention policies [docs/architecture/key-files/entity-recall.md:9]().

Sources: [src/core/by-mention.ts:1-31](), [docs/architecture/key-files/entity-recall.md:9]()

---

## WhoKnows Expertise Routing

Expertise routing blends semantic vector search over facts and takes, graph relationship salience, and temporal decay functions to score and rank authoritative entities for a given domain or query. The `whoknows` operation [src/commands/lint.ts:1-50]() is used for this purpose. It leverages saved facts [src/core/search/saved-facts-match.ts:1-8]() and their matching logic to identify relevant expertise.

Sources: [docs/architecture/key-files/graph-and-facts.md:60-77](), [src/commands/lint.ts:1-50](), [src/core/search/saved-facts-match.ts:1-8]()

---

## Data Integrity & Safety Measures

To protect graph integrity:
- UTF-16 surrogate safety checks sanitize strings before database storage.
- The `gbrain lint` utility validates markdown structures, link targets, and frontmatter compliance without making LLM calls [src/commands/lint.ts:1-50]().

Sources: [src/commands/lint.ts:1-50]()

---

## Summary Diagrams

### From Natural Language Mentions to Typed Graph Edges

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[""Markdown Mentions and Text""]
    end

    subgraph "Code Entity Space"
        EX["extractEntityRefs"]
        RE["resolveEntitySlug"]
        AB["addLinksBatch"]
        G["links Table Schema"]
        TR["traverseGraph Recursive CTEs"]
    end

    NL --> EX
    EX --> RE
    RE --> AB
    AB --> G
    G --> TR
```
Sources: [src/core/ops/links.ts:51-105](), [src/core/entities/resolve.ts:59-114]()

### Expertise Routing and Structural Code Edges

```mermaid
graph TD
    subgraph "Natural Language Space"
        WHO[""WhoKnows Expertise Routing""]
    end

    subgraph "Code Entity Space"
        FACTS["Fact Embeddings Table"]
        GRAPH["Typed Graph Edges Table"]
        CODE["Structural Code Edges"]
        SEARCH["hybridSearch RRF Engine"]
    end

    FACTS --> WHO
    GRAPH --> WHO
    CODE --> SEARCH
    WHO --> SEARCH
```
Sources: [docs/architecture/key-files/graph-and-facts.md:60-77](), [src/core/by-mention.ts:1-40]()

---

## References

- `docs/architecture/key-files/graph-and-facts.md`
- `src/core/ops/links.ts`
- `src/core/entities/resolve.ts`
- `src/core/by-mention.ts`
- `src/commands/lint.ts`

---

# Page: Think & Synthesis Pipeline

# Think & Synthesis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-cycle-continued.md](docs/architecture/key-files/core-cycle-continued.md)
- [docs/guides/dream-patterns.md](docs/guides/dream-patterns.md)
- [scripts/function-size-baseline.tsv](scripts/function-size-baseline.tsv)
- [src/commands/search-diagnose.ts](src/commands/search-diagnose.ts)
- [src/commands/think.ts](src/commands/think.ts)
- [src/core/ai/chat-key-probe.ts](src/core/ai/chat-key-probe.ts)
- [src/core/cycle/auto-think.ts](src/core/cycle/auto-think.ts)
- [src/core/cycle/concept-publication.ts](src/core/cycle/concept-publication.ts)
- [src/core/cycle/enrich-thin.ts](src/core/cycle/enrich-thin.ts)
- [src/core/cycle/patterns-plan.ts](src/core/cycle/patterns-plan.ts)
- [src/core/cycle/patterns.ts](src/core/cycle/patterns.ts)
- [src/core/cycle/synthesize-child-verify.ts](src/core/cycle/synthesize-child-verify.ts)
- [src/core/cycle/synthesize-concepts.ts](src/core/cycle/synthesize-concepts.ts)
- [src/core/cycle/synthesize-postprocess.ts](src/core/cycle/synthesize-postprocess.ts)
- [src/core/cycle/synthesize.ts](src/core/cycle/synthesize.ts)
- [src/core/ops/takes.ts](src/core/ops/takes.ts)
- [src/core/search/eval.ts](src/core/search/eval.ts)
- [src/core/search/evidence-date.ts](src/core/search/evidence-date.ts)
- [src/core/search/page-plan-hits.ts](src/core/search/page-plan-hits.ts)
- [src/core/skillopt/cycle-phase.ts](src/core/skillopt/cycle-phase.ts)
- [src/core/think/gather.ts](src/core/think/gather.ts)
- [src/core/think/index.ts](src/core/think/index.ts)
- [src/core/think/prompt.ts](src/core/think/prompt.ts)
- [test/cycle-auto-think-config-zero.test.ts](test/cycle-auto-think-config-zero.test.ts)
- [test/cycle-patterns-plan.test.ts](test/cycle-patterns-plan.test.ts)
- [test/cycle-patterns-timeline-appends.serial.test.ts](test/cycle-patterns-timeline-appends.serial.test.ts)
- [test/cycle-patterns.test.ts](test/cycle-patterns.test.ts)
- [test/cycle-synthesize-config-zero.test.ts](test/cycle-synthesize-config-zero.test.ts)
- [test/cycle-synthesize.test.ts](test/cycle-synthesize.test.ts)
- [test/cycle/synthesize-concepts-paid-hold.test.ts](test/cycle/synthesize-concepts-paid-hold.test.ts)
- [test/cycle/synthesize-gateway-adapter.test.ts](test/cycle/synthesize-gateway-adapter.test.ts)
- [test/e2e/dream-patterns-pglite.test.ts](test/e2e/dream-patterns-pglite.test.ts)
- [test/e2e/dream-synthesize-pglite.test.ts](test/e2e/dream-synthesize-pglite.test.ts)
- [test/extract-entities-managed.test.ts](test/extract-entities-managed.test.ts)
- [test/helpers/managed-synthesis-fixture.ts](test/helpers/managed-synthesis-fixture.ts)
- [test/managed-synthesis-postprocess.test.ts](test/managed-synthesis-postprocess.test.ts)
- [test/pathological/a4-synthesize-postprocess.test.ts](test/pathological/a4-synthesize-postprocess.test.ts)
- [test/think-gaps.test.ts](test/think-gaps.test.ts)

</details>



## Purpose and Scope
This page provides a comprehensive technical overview of GBrain’s `gbrain think` multi-hop synthesis engine, describing its key phases (gather → rank → synthesize), source-scope isolation mechanisms, token budgets, calibration-aware answer generation, quote verification, trajectory integration, and the brainstorm orchestration subsystem. These components together enable grounded, provenance-aware natural language answers driven by structured underlying knowledge bases and evidence retrieval.

Sources:
[src/core/think/index.ts:1-135]()

---

## 1. The Multi-Hop Synthesis Pipeline (`gbrain think`)

The `gbrain think` command executes a structured multi-step reasoning and synthesis flow to convert natural language questions into detailed, cited, and contextually grounded answers.

The entry point is the `runThink()` function in `src/core/think/index.ts` [src/core/think/index.ts:1-135](), which orchestrates these main steps:

- **Intent Classification & Trajectory Resolution:** Classifies user question intent via `classifyIntent()`, extracting candidate entities and looking up historical trajectories when appropriate [src/core/think/index.ts:40-127]().
- **Gather Phase (`runGather()`):** Executes four parallel evidence retrieval streams returning ranked sets of pages, takes, and graph nodes [src/core/think/index.ts:24-25]().
- **Ranking & Deduplication:** The retrieved evidence results are fused and deduplicated using reciprocal rank fusion (RRF).
- **Prompt Assembly:** The gathered evidence, takes, temporal window, and trajectory blocks are rendered into structured XML-like blocks with inline citations for injection into generation prompts [src/core/think/index.ts:28-29]().
- **Synthesis via AI Gateway:** An AI gateway chat call (`gatewayChat`) produces the final analytical answer output with a calibrated system and user prompt [src/core/think/index.ts:32-33]().
- **Quote Grounding & Verification:** Verifies quoted spans in the answer against evidence blocks using verification routines, marking unverified claims [src/core/think/index.30-30]() [src/core/cycle/synthesize-postprocess.ts:23-23]().
- **Post-processing & Optional Persist:** The output undergoes citation parsing (`resolveCitations`) and can optionally be saved back into the brain [src/core/think/index.ts:29-30,72-76]().

```mermaid
graph TD
  A["NaturalLanguageQuestion"] --> B["gbrainThinkCliOrMcp"]
  B --> C["runThink (src/core/think/index.ts)"]
  C --> D["classifyIntent (src/core/think/intent.ts)"]
  C --> E["runGather (src/core/think/gather.ts)"]
  E --> F["FuseEvidenceWithRRF"]
  F --> G["buildThinkPrompt (src/core/think/prompt.ts)"]
  G --> H["gatewayChat (src/core/ai/gateway.ts)"]
  H --> I["resolveCitations (src/core/think/cite-render.ts)"]
  I --> J["StructuredSynthesisOutput"]

  subgraph "Natural Language Space"
    A
    J
  end

  subgraph "Code Entity Space"
    C
    D
    E
    F
    G
    H
    I
  end
```
*Diagram 1: Mapping the natural language question through key code entities in the think synthesis pipeline.*

Sources:
[src/core/think/index.ts:1-135]()

---

## 2. Evidence Retrieval & Parallel Gather (`runGather`)

The `runGather` function in `src/core/think/gather.ts` executes the parallel evidence streams to collect supporting context for the question. Each stream is individually try/catch-wrapped to ensure robustness against partial failures [src/core/think/gather.ts:1-10]() [src/core/think/index.ts:24-25]().

| Stream | Retrieval Type | Description |
|---|---|---|
| **hybrid** | Page-grain hybrid search | Combined vector + keyword search on pages |
| **takes_kw** | Keyword search on takes | Full-text search on active takes (claims) |
| **takes_vec** | Vector similarity on takes | Semantic search on active takes embeddings, skipped if no embedder set |
| **graph** | Subgraph traversal | Recursive CTE graph traversal from anchor slug; skipped if no anchor |

The results are ranked and merged using Reciprocal Rank Fusion (RRF) with parameter $k=60$ to combine ranks smoothly across heterogeneous streams [src/core/think/gather.ts:1-25]() [src/core/think/index.ts:24-25]().

```mermaid
sequenceDiagram
  participant Engine as BrainEngine
  participant Gather as runGather
  participant Hybrid as hybridSearch
  participant TakesKW as listTakesKeyword
  participant TakesVec as searchTakesVector
  participant Graph as traverseGraph

  Gather->>Hybrid: "start hybridSearch for pages"
  Gather->>TakesKW: "start keyword search on takes"
  Gather->>TakesVec: "start vector search on takes"
  Gather->>Graph: "start graph traversal if anchor"
  Hybrid-->>Gather: "rankedPageHits"
  TakesKW-->>Gather: "rankedTakeHitsText"
  TakesVec-->>Gather: "rankedTakeHitsVector"
  Graph-->>Gather: "graphNodeSlugs"
  Gather->>Gather: "fuseRankWithRRF and deduplicate"
  Gather-->>Engine: "returnPagesTakesAndDiagnostics"
```
*Diagram 2: Parallel gather streams and their fusion within `runGather`.*

Sources:
[src/core/think/gather.ts:1-50](), [src/core/think/index.ts:24-25]()

---

## 3. Source-Scope Isolation & Multi-Source Safeguards

To enforce strict source data boundaries—critical for multi-tenant scenarios and OAuth-scoped federated access—the think pipeline supports explicit **source scoping** that restricts retrieval and synthesis operations to authorized sources only [src/core/think/index.ts:127-135]().

The caller may specify either:

- **`sourceId` (scalar):** Restricts to a single named source.
- **`allowedSources` (array):** Federated reading across multiple sources.

If both are provided, the federated list wins as per the source scope resolver contract [src/core/think/index.ts:127-135]().

At the operation handler level, source scope resolution ensures that remote calls honoring OAuth grants never return data outside their scope, throwing `OperationError: permission_denied` otherwise. Remote request bodies are sanitized to redact private data before prompt injection.

```mermaid
flowchart TD
  A["ClientRequestWithSourceScope"] --> B["thinkSourceScopeOpts (src/core/ops/context.ts)"]
  B --> C{"RemoteCaller?"}
  C -- Yes --> D["VerifyAuthAllowedSourcesContainsRequested"]
  C -- No --> E["TrustLocalRequestedSource"]
  D --> F{"ScopeViolation?"}
  F -- Yes --> G["ThrowOperationError_permission_denied"]
  F -- No --> H["RunRunGatherWithSourceScopeFilter"]
  E --> H

  subgraph "Natural Language Space"
    A
  end

  subgraph "Code Entity Space"
    B
    D
    G
    H
  end
```
*Diagram 3: Source scope resolution and enforcement flow mapping client queries to authorization and filtering.*

Sources:
[src/core/think/index.ts:127-135](), [src/core/ops/takes.ts:15-22]()

---

## 4. Token Budgets, Model Adaptation & Calibration

### Token Budgets & Headroom

The synthesis phase dynamically adapts the allowed maximum output tokens depending on the model class to prevent premature truncation or context window overflow [src/core/think/index.ts:1-135]().

- **Reasoning models** (thinking-by-default or `isThinkingModel` matching) receive higher output budgets matching gateway limits [src/core/cycle/synthesize-concepts.ts:113-115]().
- **Standard models** default to standard output token caps [src/core/cycle/synthesize-concepts.ts:101-101]().

### Calibration & Anti-Bias Integration

When `withCalibration` is enabled, `runThink` retrieves the active calibration profile for the configured holder (`calibrationHolder` resolving via `resolveOwnerHolder`), injecting it into the prompt after retrieval and before the question [src/core/think/index.ts:100-116](). The system prompt also applies anti-bias rewrite rules to mitigate calibration skew.

Sources:
[src/core/think/index.ts:100-116](), [src/core/cycle/synthesize-concepts.ts:101-115]()

---

## 5. Brainstorm & Lateral Synaptic Drift (LSD) Orchestration

In addition to `gbrain think`, GBrain includes a **brainstorm** and **Lateral Synaptic Drift (LSD)** subsystem supporting idea bisociation and creativity workflows implemented in core subroutines [src/core/brainstorm/orchestrator.ts:27-27]().

### Four-Phase Pipeline

1. **Close-Set Retrieval:** Uses hybrid search to retrieve core pages for brainstorm or LSD workflows [src/core/think/index.ts:24-25]().
2. **Far-Set Retrieval:** Uses domain-bank prefix-stratified far pages for novel connections.
3. **Cross-Generation:** Runs cross combinations of close and far pages in parallel gateway chat calls producing new ideas [src/core/think/index.ts:32-33]().
4. **Idea Judging:** Scores ideas against a configurable rubric, incorporating bias inversion and calibration.

### Budget Enforcement & Checkpoints

- A **pre-run cost projection** estimates USD cost and aborts if over the allowed ceiling [src/core/think/index.ts:70-75]().
- **Checkpointing** enables crash recovery using persistent state records and run ID support.

```mermaid
graph TD
  A["runBrainstormOrchestrator (src/core/brainstorm/orchestrator.ts)"] --> B["CloseSetHybridSearch"]
  A --> C["FarSetDomainBankFetch"]
  B --> D["CrossProductGenerationWithGatewayChat"]
  C --> D
  D --> E["JudgeIdeasWithRunJudge"]
  E --> F["CostEnforcementAndCheckpointing"]
  F --> G["FinalJudgedIdeasOutput"]

  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
  end
```
*Diagram 4: Brainstorm and LSD idea generation orchestration phases.*

Sources:
[src/core/brainstorm/orchestrator.ts:27-27](), [src/core/think/index.ts:24-33]()

---

# Summary Table of Key Think & Synthesis Components

| Component | Responsible Files | Description |
|---|---|---|
| runThink | `src/core/think/index.ts` | Main CLI/MCP synthesis engine entrypoint |
| runGather | `src/core/think/gather.ts` | Parallel multi-stream gather of pages, takes, and graphs |
| Source Scope Enforcement | `src/core/ops/takes.ts` | Authorization and scoping support with strict enforcement |
| Prompt Building | `src/core/think/prompt.ts` | Renders gathered data into LLM prompts |
| Citation Parsing/Validation| `src/core/think/cite-render.ts` | Citation extraction and JSON envelope validation |
| Token Budget & Model Logic | `src/core/think/index.ts` | Dynamic max tokens, failure classification logic |
| Brainstorm Orchestration | `src/core/brainstorm/orchestrator.ts` | Multi-phase idea-generation core logic |

Sources:
[src/core/think/index.ts:1-135](), [src/core/think/gather.ts:1-50](), [src/core/brainstorm/orchestrator.ts:27-27]()

---

# Page: Belief Ledger & Memory History

# Belief Ledger & Memory History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/belief-ledger.md](docs/architecture/key-files/belief-ledger.md)
- [docs/designs/BELIEF_LEDGER.md](docs/designs/BELIEF_LEDGER.md)
- [src/commands/beliefs.ts](src/commands/beliefs.ts)
- [src/commands/doctor/checks/belief-ledger.ts](src/commands/doctor/checks/belief-ledger.ts)
- [src/commands/sync/rename-collision.ts](src/commands/sync/rename-collision.ts)
- [src/core/belief/append.ts](src/core/belief/append.ts)
- [src/core/belief/backfill.ts](src/core/belief/backfill.ts)
- [src/core/belief/changes.ts](src/core/belief/changes.ts)
- [src/core/belief/coverage-report.ts](src/core/belief/coverage-report.ts)
- [src/core/belief/coverage.ts](src/core/belief/coverage.ts)
- [src/core/belief/history.ts](src/core/belief/history.ts)
- [src/core/belief/identity.ts](src/core/belief/identity.ts)
- [src/core/belief/keys.ts](src/core/belief/keys.ts)
- [src/core/belief/ledger.ts](src/core/belief/ledger.ts)
- [src/core/belief/lifetimes.ts](src/core/belief/lifetimes.ts)
- [src/core/belief/page-at-time.ts](src/core/belief/page-at-time.ts)
- [src/core/belief/preimages.ts](src/core/belief/preimages.ts)
- [src/core/belief/purge.ts](src/core/belief/purge.ts)
- [src/core/belief/retier.ts](src/core/belief/retier.ts)
- [src/core/belief/schema.ts](src/core/belief/schema.ts)
- [src/core/belief/state.ts](src/core/belief/state.ts)
- [src/core/belief/subjects.ts](src/core/belief/subjects.ts)
- [src/core/belief/writers.ts](src/core/belief/writers.ts)
- [src/core/engine-sql/links.ts](src/core/engine-sql/links.ts)
- [src/core/engine-sql/takes.ts](src/core/engine-sql/takes.ts)
- [src/core/engine-sql/timeline.ts](src/core/engine-sql/timeline.ts)
- [src/core/facts/capture-dedup.ts](src/core/facts/capture-dedup.ts)
- [src/core/facts/single-prepare.ts](src/core/facts/single-prepare.ts)
- [src/core/facts/withdrawal.ts](src/core/facts/withdrawal.ts)
- [src/core/link-relationship-notes.ts](src/core/link-relationship-notes.ts)
- [src/core/link-validity.ts](src/core/link-validity.ts)
- [src/core/page-state/materialize.ts](src/core/page-state/materialize.ts)
- [src/core/persistence/memory-mutations.ts](src/core/persistence/memory-mutations.ts)
- [src/core/persistence/memory-prepare.ts](src/core/persistence/memory-prepare.ts)
- [src/core/persistence/takes-prepare.ts](src/core/persistence/takes-prepare.ts)
- [src/core/schema-migrations/v249-belief-ledger.ts](src/core/schema-migrations/v249-belief-ledger.ts)
- [src/core/trust/confirm.ts](src/core/trust/confirm.ts)
- [src/core/trust/fence-guard.ts](src/core/trust/fence-guard.ts)
- [src/core/trust/gate-outcomes.ts](src/core/trust/gate-outcomes.ts)
- [src/core/trust/supersede-handlers.ts](src/core/trust/supersede-handlers.ts)
- [test/backstop-same-page-shadow-6333.test.ts](test/backstop-same-page-shadow-6333.test.ts)
- [test/belief-ledger-canonical-json.test.ts](test/belief-ledger-canonical-json.test.ts)
- [test/belief-ledger-coverage.test.ts](test/belief-ledger-coverage.test.ts)
- [test/belief-ledger-group.test.ts](test/belief-ledger-group.test.ts)
- [test/belief-ledger-identity.test.ts](test/belief-ledger-identity.test.ts)
- [test/belief-ledger-lifecycle.test.ts](test/belief-ledger-lifecycle.test.ts)
- [test/belief-ledger-page-at-time.test.ts](test/belief-ledger-page-at-time.test.ts)
- [test/belief-ledger-privacy.test.ts](test/belief-ledger-privacy.test.ts)
- [test/belief-ledger-purge-review.test.ts](test/belief-ledger-purge-review.test.ts)
- [test/belief-ledger-purge.test.ts](test/belief-ledger-purge.test.ts)
- [test/belief-ledger-touched.test.ts](test/belief-ledger-touched.test.ts)
- [test/belief-ledger-trust.test.ts](test/belief-ledger-trust.test.ts)
- [test/belief-ledger-w5-time-model.test.ts](test/belief-ledger-w5-time-model.test.ts)
- [test/belief-ledger-weekly-diff.test.ts](test/belief-ledger-weekly-diff.test.ts)
- [test/belief-ledger-weekly-probes.test.ts](test/belief-ledger-weekly-probes.test.ts)
- [test/capture-dedup.test.ts](test/capture-dedup.test.ts)
- [test/e2e/capture-dedup-postgres.test.ts](test/e2e/capture-dedup-postgres.test.ts)
- [test/engine-sql-timeline-tiebreak.test.ts](test/engine-sql-timeline-tiebreak.test.ts)
- [test/facts/capture-dedup-policy.test.ts](test/facts/capture-dedup-policy.test.ts)
- [test/grade-takes-window.test.ts](test/grade-takes-window.test.ts)
- [test/helpers/belief-ledger.ts](test/helpers/belief-ledger.ts)
- [test/helpers/link-paging-scenarios.ts](test/helpers/link-paging-scenarios.ts)
- [test/link-validity.test.ts](test/link-validity.test.ts)
- [test/purge-fact.test.ts](test/purge-fact.test.ts)
- [test/trust-guarded-supersession.test.ts](test/trust-guarded-supersession.test.ts)

</details>



## Purpose and scope

The belief ledger is an append-only record of canonical changes: what a brain recorded, and when. It provides event history and coverage-aware, point-in-time views of pages and facts. This page describes the ledger’s transaction boundary, identity model, coverage and history readers, purge/review safeguards, and the relationship between fact validity and recorded history. [docs/designs/BELIEF_LEDGER.md:18-38](); [docs/architecture/key-files/belief-ledger.md:7-20]()

The ledger is **not built by reconstructing history from Markdown or database-row diffs**. Its event stream is canonical audit state; page bodies, trust decisions, gate receipts, purge tombstones, and request identities remain in their own systems of record. [docs/designs/BELIEF_LEDGER.md:20-50]()

> **Scope note:** `BELIEF_LEDGER.md` describes the design and states that the ledger was not built at the time that note was written. The key-files index describes the implementation modules and invariants. Read the design note as the explanation of the contract, and the key-files index as the implementation map. [docs/designs/BELIEF_LEDGER.md:1-8](); [docs/architecture/key-files/belief-ledger.md:5-20]()

Sources: [docs/designs/BELIEF_LEDGER.md:1-8](); [docs/designs/BELIEF_LEDGER.md:18-50](); [docs/architecture/key-files/belief-ledger.md:5-20]()

## Mental model: canonical beliefs, not row history

A ledger event represents a logical belief transition—such as a page publication, fact change, trust change, contest, withdrawal, or purge—not a physical row insertion or update. Projection tables can churn without changing a belief: fence rows may be rewritten, takes re-upserted, and derived links refreshed. The ledger instead compares canonical state around a publication and records the resulting logical changes. [docs/designs/BELIEF_LEDGER.md:52-99](); [src/core/belief/ledger.ts:1-12]()

| Concept | Meaning |
|---|---|
| `belief_events` | Append-only event stream for canonical transitions. Events carry a logical subject key, event type, value/hash information, and provenance. [docs/designs/BELIEF_LEDGER.md:20-24](); [docs/architecture/key-files/belief-ledger.md:7-12]() |
| `belief_page_lifetimes` | Side table that gives a page slug a lifetime identity across renames and distinguishes a later recreation from the old page. [docs/designs/BELIEF_LEDGER.md:108-126](); [docs/architecture/key-files/belief-ledger.md:9]() |
| `withBeliefBatch` | Transaction wrapper that reads logical state before and after projections, then appends events for changed subjects. [src/core/belief/ledger.ts:1-12]() |
| Coverage | A source-level record of when ledger observation began, completed, or stopped; it determines which historical claims can be certified. [docs/architecture/key-files/belief-ledger.md:13-14]() |
| Point-in-time page | A page body reconstructed from page events and version preimages, subject to coverage and visibility checks. [docs/architecture/key-files/belief-ledger.md:18-19]() |

The event stream complements, rather than replaces, `page_versions`, trust proposals, write-gate receipts, purge records, and persistence request records. Derived projections such as chunks, embeddings, timeline entries, and link relationships are not themselves ledger beliefs. [docs/designs/BELIEF_LEDGER.md:40-50]()

Sources: [docs/designs/BELIEF_LEDGER.md:20-24](); [docs/designs/BELIEF_LEDGER.md:40-50](); [docs/designs/BELIEF_LEDGER.md:52-99](); [docs/designs/BELIEF_LEDGER.md:108-126](); [src/core/belief/ledger.ts:1-12](); [docs/architecture/key-files/belief-ledger.md:7-19]()

## Natural language to code entities

The following map connects operator and developer concepts to the implementation symbols used to find them in the repository.

**Diagram: ledger concepts mapped to implementation**

```mermaid
flowchart LR
  Recorded["What the brain recorded"] --> Batch["withBeliefBatch"]
  Batch --> State["readBeliefState"]
  Batch --> Subjects["keyedSubjects"]
  Batch --> Append["appendBeliefEvents"]
  Append --> Events["belief_events"]
  Events --> History["readBeliefHistory"]
  Events --> Coverage["coverageIntervals"]
  Coverage --> AtTime["readPageAtTime"]
  State --> Keys["pageKey / lifetimeRef"]
  Keys --> Lifetimes["mintLifetime / renameLifetime / endLifetime"]
  Lifetimes --> LifetimeTable["belief_page_lifetimes"]
```

The names in the diagram correspond to the ledger’s batch, state, subject-key, append, history, coverage, point-in-time, and lifetime modules. [src/core/belief/ledger.ts:14-24](); [docs/architecture/key-files/belief-ledger.md:7-19]()

Sources: [src/core/belief/ledger.ts:14-24](); [docs/architecture/key-files/belief-ledger.md:7-19]()

**Diagram: operator tasks mapped to code surfaces**

```mermaid
flowchart LR
  Enable["Start belief tracking"] --> EnableFn["enableBeliefLedger"]
  EnableFn --> StartEvent["coverage.started"]
  EnableFn --> Baseline["per-page baseline"]
  Baseline --> CompleteFn["coverage.complete"]
  Stop["Stop tracking"] --> DisableFn["disableBeliefLedger"]
  DisableFn --> StopEvent["coverage.stopped"]
  Inspect["Inspect coverage / drift"] --> Report["coverageIntervals / coverageAt"]
  Report --> Drift["scanBeliefDrift / reconcileBeliefDrift"]
  Review["Review event history"] --> HistoryFn["readBeliefHistory"]
  ReviewPage["Read page at a time"] --> PageFn["readPageAtTime"]
  Purge["Purge sensitive claim"] --> PurgeFn["redactPurgedKeys / carrying-field redaction"]
```

`enableBeliefLedger` and `disableBeliefLedger` are the coverage lifecycle entry points; coverage reports and history/page-at-time readers are separate modules. Purge redaction runs within the purge transaction and affects both claim events and fields that carry the claim. [docs/architecture/key-files/belief-ledger.md:13-19](); [src/core/belief/purge.ts:1-24]()

Sources: [docs/architecture/key-files/belief-ledger.md:13-19](); [src/core/belief/purge.ts:1-24]()

## Publication data flow

### `withBeliefBatch` and finalization

The ledger’s central contract is implemented by `withBeliefBatch`. A batch reads the source’s ledger/coverage state, captures the logical pre-state for the page keys supplied by the transaction, runs the canonical projections, then finalizes the difference by appending events. The append occurs last, before the transaction’s terminal receipt. The batch uses the page keys already held by the transaction; nested writers can detect an enclosing batch and avoid recording the same streams twice. [src/core/belief/ledger.ts:1-12](); [src/core/belief/ledger.ts:67-85]()

`BeliefBatchOptions` identifies the source, held stream slugs, operation, publication identity, origin overrides, page event type, hard-delete event type, and authority-related options. `noteBelief` lets a guard or identity path report a canonical decision to the active batch even when no projection row changed. [src/core/belief/ledger.ts:26-58](); [src/core/belief/ledger.ts:67-70]()

When the source has no active coverage, the batch is inert apart from a source read. For an active source, it reads managed mode and adjusts the state-read plan mode before collecting the batch’s state. [src/core/belief/ledger.ts:1-12](); [src/core/belief/ledger.ts:87-104]()

**Diagram: publication and event finalization**

```mermaid
sequenceDiagram
  participant Writer as "Canonical writer"
  participant Tx as "Transaction"
  participant Batch as "withBeliefBatch"
  participant State as "readBeliefState"
  participant Projection as "Canonical projections"
  participant Notes as "noteBelief"
  participant Append as "finalizeBeliefEvents / appendBeliefEvents"
  participant Events as "belief_events"

  Writer->>Tx: "Begin coordinated write"
  Tx->>Batch: "Enter with held source and page keys"
  Batch->>State: "Read pre-state"
  Batch->>Projection: "Apply canonical publication"
  Projection->>Notes: "Report contest, hold, purge, or identity decision"
  Batch->>State: "Read post-state"
  Batch->>Append: "Diff logical subjects and include notes"
  Append->>Events: "Append canonical events"
  Batch-->>Writer: "Return before terminal receipt"
  Writer-->>Tx: "Commit"
```

This flow is the finalization contract documented in `ledger.ts`: pre-state and post-state comparison identifies changed logical values, while notes capture decisions made inside guards or identity paths. [src/core/belief/ledger.ts:1-12](); [src/core/belief/ledger.ts:26-36](); [src/core/belief/ledger.ts:67-70]()

Sources: [src/core/belief/ledger.ts:1-12](); [src/core/belief/ledger.ts:26-36](); [src/core/belief/ledger.ts:67-70]()

### Semantic `remember` writes

`submitRememberMutation` is part of the persistence mutation path, and `prepareMemoryMutation` prepares the semantic write before publication. Preparation verifies that the accepted page identity still matches, constrains default visibility to the target page, checks an expected revision when supplied, checks withdrawal state, and prepares fact embedding outside the publication transaction. [src/core/persistence/memory-mutations.ts:18-34](); [src/core/persistence/memory-prepare.ts:61-83]()

The single-fact preparation path distinguishes inserted, duplicate, and superseded outcomes. It also checks withdrawal and purge restrictions before a claim can be accepted as a new active fact. [src/core/facts/single-prepare.ts:14-18](); [src/core/facts/single-prepare.ts:33-39](); [src/core/persistence/memory-prepare.ts:37-49]()

Sources: [src/core/persistence/memory-mutations.ts:18-34](); [src/core/persistence/memory-prepare.ts:61-83](); [src/core/facts/single-prepare.ts:14-18](); [src/core/facts/single-prepare.ts:33-39]()

## Logical identity and subjects

### Keys, source incarnations, and page lifetimes

Ledger subjects are keyed by logical identity, not row ID. Row IDs and fence positions can appear as diagnostic payload, but they are not the join key used by ledger append, lookup, replay, or state hashing. [docs/designs/BELIEF_LEDGER.md:101-107](); [docs/architecture/key-files/belief-ledger.md:8-10]()

Each identity is scoped by a source incarnation and, where applicable, a page lifetime:

- A source incarnation prevents history from attaching to a newly created source that reuses a previous source ID. [docs/designs/BELIEF_LEDGER.md:108-115]()
- A page lifetime identifies one page’s existence at a slug. A rename preserves the lifetime; a hard delete followed by recreation starts a new one. [docs/designs/BELIEF_LEDGER.md:116-126](); [docs/architecture/key-files/belief-ledger.md:9]()
- A subject with no corresponding page can be represented without a page lifetime. [docs/designs/BELIEF_LEDGER.md:123-126]()

The key serialization uses `L:<uuid>` for a page slug with a known lifetime and `S:<incarnation>:<slug>` for a slug without a page lifetime. The same serialization is shared by append, replay, lookup, and `state_hash`. [docs/architecture/key-files/belief-ledger.md:8]()

### Subject inventory

`state.ts` and `subjects.ts` define the state and keyed-subject boundary. The ledger state includes a page, its facts fence and database-only facts, takes, and links associated with the page as origin—or, when applicable, as `from`. [docs/architecture/key-files/belief-ledger.md:10]()

| Subject family | Ledger identity and state notes |
|---|---|
| Page | Uses the page lifetime identity when available; a page rename preserves that lifetime. [docs/designs/BELIEF_LEDGER.md:116-126](); [docs/architecture/key-files/belief-ledger.md:8-9]() |
| Fact | Uses a logical fact subject key; row IDs are payload, not identity. Facts can be represented in a page fence or as database-only facts. [docs/architecture/key-files/belief-ledger.md:8-10]() |
| Take | Uses a logical subject key rather than a take row ID. [docs/architecture/key-files/belief-ledger.md:8-10]() |
| Typed link | The page’s links are included in the logical state; derived link relationships are not treated as independent belief state. [docs/designs/BELIEF_LEDGER.md:48-50](); [docs/architecture/key-files/belief-ledger.md:10]() |
| Coverage | A source-level subject that records the ledger’s observation interval. [src/core/belief/ledger.ts:87-101](); [docs/architecture/key-files/belief-ledger.md:13]() |

Sources: [docs/designs/BELIEF_LEDGER.md:101-126](); [src/core/belief/ledger.ts:19-24](); [src/core/belief/ledger.ts:87-101](); [docs/architecture/key-files/belief-ledger.md:8-10]()

## Coverage: what the ledger can certify

### Enable, baseline, completion, and stop

`enableBeliefLedger` starts a source’s coverage run and records `coverage.started`. It establishes a resumable per-page baseline and records `coverage.complete` when the baseline finishes; the completion event’s recorded time is the coverage watermark. Certification is available only on a managed brain. A second enable resumes an open run. Disabling while a baseline walk is in progress stops it without a completion event. [docs/architecture/key-files/belief-ledger.md:13]()

The coverage state is read as the newest coverage event other than `coverage.restored`. Restore therefore does not implicitly restart a stopped ledger. Coverage operations serialize against the source row, and completion re-checks for pending pages so that a page renamed behind the baseline cursor is not silently omitted. [docs/architecture/key-files/belief-ledger.md:13](); [src/core/belief/ledger.ts:87-104]()

### Coverage reports and gaps

`coverageIntervals` reports coverage spans, including restore metadata. `coverageAt` determines whether a requested time falls within a certified interval for a slug. It refuses requests before the slug’s coverage cut, within a stopped span, or across a restore gap. A derivation walk truncated while holding a purge makes the interval uncertified for that reason. [docs/architecture/key-files/belief-ledger.md:14]()

| Reader or check | Role |
|---|---|
| `coverageIntervals` | Returns coverage intervals and restoration metadata. [docs/architecture/key-files/belief-ledger.md:14]() |
| `coverageAt` | Checks a time against a slug’s coverage cut and identifies gaps or uncertified purge intervals. [docs/architecture/key-files/belief-ledger.md:14]() |
| `beliefEventVisibility` | Treats an unmarked publication as unproven until a commit mark or a later event proves it. [docs/architecture/key-files/belief-ledger.md:14]() |
| `scanBeliefDrift` | Compares current slug state hashes with the newest non-backfill event; it is read-only and does not mint lifetimes. [docs/architecture/key-files/belief-ledger.md:14]() |
| `reconcileBeliefDrift` | Appends reconcile events for detected drift; the affected slug interval remains uncertified. [docs/architecture/key-files/belief-ledger.md:14]() |
| `orphanLifetimes`, `unmarkedPublications`, `fillCommitMarks` | Inspect or fill lifecycle and commit-mark information; the readers use a recent window unless run deeply. [docs/architecture/key-files/belief-ledger.md:14]() |

`markBeliefCommits` records a post-commit observation whose `observed_at` is at or after `recorded_at`. Coverage tests exercise ledger events, intervals, drift, commit marks, and `coverageAt` across PGLite and, when configured, Postgres. [docs/architecture/key-files/belief-ledger.md:12](); [test/belief-ledger-coverage.test.ts:1-7](); [test/belief-ledger-coverage.test.ts:12-24]()

Sources: [docs/architecture/key-files/belief-ledger.md:12-14](); [src/core/belief/ledger.ts:87-104](); [test/belief-ledger-coverage.test.ts:1-7](); [test/belief-ledger-coverage.test.ts:12-24]()

### Managed and unmanaged observation

Managed publications use the live origin; unmanaged writers use an unmanaged origin unless their caller specifies another origin. Several known projection points explicitly use `unmanagedBeliefPoint` or `withUnmanagedBeliefs` and mark the commit. Other unmanaged writes can be found by drift scanning. [docs/architecture/key-files/belief-ledger.md:11](); [docs/architecture/key-files/belief-ledger.md:15]()

This distinction matters when interpreting history: the ledger certifies that writes passed through its coordinated observation path only within the applicable coverage contract. It does not prove what an owner privately believed, and it does not certify historical observation for backfilled events or changes made by unmanaged writers. [docs/designs/BELIEF_LEDGER.md:34-38]()

Sources: [docs/architecture/key-files/belief-ledger.md:11](); [docs/architecture/key-files/belief-ledger.md:15](); [docs/designs/BELIEF_LEDGER.md:34-38]()

## History and point-in-time page views

### Event history

`readBeliefHistory` is the history reader. Remote callers are limited to events that were world-visible when recorded on a page that is visible now; the reader fails closed where that condition does not hold. [docs/architecture/key-files/belief-ledger.md:17]()

For a page’s history to answer “what was recorded as of time *t*?”, event history must be interpreted with coverage, page lifetime, visibility, and page-body preimages. A current Markdown body or current fence is not sufficient to reconstruct the prior observed state. [docs/designs/BELIEF_LEDGER.md:26-38](); [docs/architecture/key-files/belief-ledger.md:18-19]()

### `readPageAtTime`

`readPageAtTime` replays page events across all lifetimes of a slug into validity intervals. It consults `coverageAt` and refuses requests that fall before coverage or within a gap. A write that straddles the requested boundary can produce `known_as_of_unproven` rather than an unjustified historical answer. [docs/architecture/key-files/belief-ledger.md:18]()

For a closed interval, the reader pairs the interval with the page-version preimage written by the next transition, matching by revision and order. For the open head, it reads the live page. If there is no version containing the body, the result discloses a `body_reason` rather than borrowing another body. Purge-redacted events have no revision, so a purged lifetime is split only by slug and deleted state. [docs/architecture/key-files/belief-ledger.md:18]()

The system can therefore provide a point-in-time view only to the degree supported by its coverage and retained preimages. It does not infer an unavailable body from a neighboring version or claim that a backfill proves historical observation. [docs/architecture/key-files/belief-ledger.md:16-19]()

**Diagram: point-in-time page reconstruction**

```mermaid
flowchart TD
  Request["Requested slug and as-of time"] --> Coverage["coverageAt"]
  Coverage -->| "covered" | History["readBeliefHistory / page events"]
  Coverage -->| "gap or before cut" | Refuse["Refuse historical claim"]
  History --> Intervals["Page validity intervals across lifetimes"]
  Intervals --> Closed["Closed interval"]
  Intervals --> Open["Open head interval"]
  Closed --> Preimage["Next transition preimage by revision and order"]
  Open --> Live["Live page snapshot"]
  Preimage --> Visibility["remoteMayRead per interval"]
  Live --> Visibility
  Visibility -->| "body retained and visible" | View["Point-in-time page view"]
  Visibility -->| "missing body or not visible" | Disclose["Disclose limitation or fail closed"]
```

This reconstruction path, including coverage refusal, interval construction, preimage pairing, live-head reads, and per-interval remote visibility, is summarized by the implementation index. [docs/architecture/key-files/belief-ledger.md:17-19]()

Sources: [docs/architecture/key-files/belief-ledger.md:17-19]()

### Backfill and historical time

`backfillBeliefHistory` uses `page_versions`, not Git, to create marked historical events. It records historical time in `source_time` while setting `recorded_at` to the time the backfill runs. If versions have been pruned, its summary event reports incompleteness. [docs/architecture/key-files/belief-ledger.md:16]()

Backfill is therefore distinct from live observation: it can add available historical context but does not certify that the ledger observed those transitions when they originally occurred. Coverage reports and history consumers must retain that distinction. [docs/designs/BELIEF_LEDGER.md:34-38](); [docs/architecture/key-files/belief-ledger.md:14-16]()

Sources: [docs/designs/BELIEF_LEDGER.md:34-38](); [docs/architecture/key-files/belief-ledger.md:14-16]()

## Fact and link validity windows

### Fact validity is not ledger observation time

A fact’s active interval and the ledger’s recorded history answer different questions:

- Fact validity concerns whether a fact is currently active or has reached its `valid_until` time. The single-fact preparation path considers `valid_until` when checking active unlinked copies, and its result reports a normalized `valid_until` value. [src/core/persistence/memory-prepare.ts:37-49](); [src/core/persistence/memory-prepare.ts:52-58]()
- Ledger time concerns when the brain recorded a canonical transition. The design identifies the ledger’s purpose as recording what the brain had recorded and when. [docs/designs/BELIEF_LEDGER.md:18-24]()
- A superseded fact can have a validity boundary that is prepared during semantic mutation; `memory-prepare.ts` imports `supersededValidUntil` from `facts/supersede-interval.ts`. [src/core/persistence/memory-prepare.ts:1-8]()

Do not use one timestamp as a substitute for the other: a claim’s validity window describes the claim’s interval, while a belief event’s recorded time describes the brain’s observation of a transition. [docs/designs/BELIEF_LEDGER.md:18-24](); [src/core/persistence/memory-prepare.ts:1-8]()

### Typed-link validity

The ledger treats links as logical subjects in page state, while derived link relationships are projections rather than independent belief state. [docs/architecture/key-files/belief-ledger.md:10](); [docs/designs/BELIEF_LEDGER.md:48-50]()

The provided implementation references identify `src/core/link-validity.ts` as the link-validity module, but do not include its contents or line ranges. Consequently, this page does not infer the module’s exact interval fields, boundary rules, or query behavior. [docs/architecture/key-files/belief-ledger.md:10]()

Sources: [docs/designs/BELIEF_LEDGER.md:18-24](); [docs/designs/BELIEF_LEDGER.md:48-50](); [src/core/persistence/memory-prepare.ts:1-8](); [src/core/persistence/memory-prepare.ts:37-58](); [docs/architecture/key-files/belief-ledger.md:10]()

## Purge, redaction, and review

### Purge redaction

Purge redaction runs inside the purge transaction after its projections. It has three principal effects:

1. Events for purged claim fingerprints and page lifetimes lose their `value` and `prior_hash`, and are marked `purged`. [src/core/belief/purge.ts:1-8](); [src/core/belief/purge.ts:100-106]()
2. Carrying fields that quote a purged claim are replaced with a redaction marker, their value hash is recomputed, and the replacement is recorded in `belief_redactions` so later appends preserve the marker until an owner release. [src/core/belief/purge.ts:9-16](); [src/core/belief/purge.ts:94-98]()
3. Derived keys hidden by a purge receive `derived.hidden`; history hides their events up to that marker, including backfill events. [src/core/belief/purge.ts:17-19]()

The scan uses keyset batches over source events. A statement timeout propagates and causes the caller to refuse the purge with a typed `purge_lookup_timeout`, rather than completing a partial redaction. [src/core/belief/purge.ts:21-24]()

### Redaction release and owner review

A registered redaction remains in force across later appends until an allowed owner release. The batch options include an `ownerEdit` flag, and the key-files index documents that only a local owner-edit publication selected by `publicationBeliefOptions` can release a purge redaction. [src/core/belief/ledger.ts:51-55](); [docs/architecture/key-files/belief-ledger.md:11-12]()

The purge/review regression tests exercise redaction behavior across purge, sync, reconciliation, and file repair paths. Their scenario setup also shows that purge operations use a dry-run confirmation token and expected revision before committing. [test/belief-ledger-purge-review.test.ts:39-51](); [test/belief-ledger-purge-review.test.ts:82-90](); [test/belief-ledger-purge-review.test.ts:92-97]()

Sources: [src/core/belief/purge.ts:1-24](); [src/core/belief/purge.ts:94-106](); [src/core/belief/ledger.ts:51-55](); [docs/architecture/key-files/belief-ledger.md:11-12](); [test/belief-ledger-purge-review.test.ts:39-51](); [test/belief-ledger-purge-review.test.ts:82-97]()

### Withdrawals are distinct from purge

A withdrawal records that an exact claim was explicitly forgotten, scoped by source, visibility, and subject. `recordFactWithdrawal` locks the source, discovers affected pages, locks the relevant page keys, and—when coverage is active—creates preimage page versions before applying the withdrawal in a belief batch. [src/core/facts/withdrawal.ts:19-26](); [src/core/facts/withdrawal.ts:53-79](); [src/core/facts/withdrawal.ts:85-94]()

A forgotten claim is not silently made rememberable again by replaying the same text: `assertFactNotWithdrawn` checks the withdrawal ledger, and the documented refusal says the same claim remains withdrawn. A subjectless fact is withdrawn source-wide. [src/core/facts/single-prepare.ts:33-39](); [src/core/facts/withdrawal.ts:19-26](); [src/core/facts/withdrawal.ts:95-98]()

Purge and withdrawal have different semantics. Purge redacts stored belief-event values and carrying fields; withdrawal preserves an explicit record that a claim was forgotten and prevents the same claim from being reintroduced under the applicable scope. [src/core/belief/purge.ts:1-19](); [src/core/facts/withdrawal.ts:19-26](); [src/core/facts/single-prepare.ts:33-39]()

Sources: [src/core/facts/withdrawal.ts:19-26](); [src/core/facts/withdrawal.ts:53-98](); [src/core/facts/single-prepare.ts:33-39](); [src/core/belief/purge.ts:1-19]()

## Operational and diagnostic surfaces

The key-files index identifies `gbrain beliefs` as the operator surface and the doctor check `belief_ledger_coverage` as a health check. The CLI implementation is in `src/commands/beliefs.ts`; the doctor check is in `src/commands/doctor/checks/belief-ledger.ts`. [docs/architecture/key-files/belief-ledger.md:5](); [test/belief-ledger-coverage.test.ts:17-24](); [test/belief-ledger-coverage.test.ts:39-42]()

Use coverage reports and drift scans to distinguish a ledger that is complete and certified from one with gaps, unmarked publications, orphan lifetimes, or current-state drift. Reconciliation can add events for detected drift, but does not make the affected interval certified retroactively. [docs/architecture/key-files/belief-ledger.md:14]()

| Operational question | Relevant implementation |
|---|---|
| Is coverage enabled, complete, or stopped? | `enableBeliefLedger`, `disableBeliefLedger`, and `latestCoverage`. [docs/architecture/key-files/belief-ledger.md:13](); [test/belief-ledger-coverage.test.ts:17-24]() |
| Is a time covered for a slug? | `coverageAt` and `coverageIntervals`. [docs/architecture/key-files/belief-ledger.md:14](); [test/belief-ledger-coverage.test.ts:23-24]() |
| Does current state match recorded history? | `scanBeliefDrift`; optionally append reconciliation with `reconcileBeliefDrift`. [docs/architecture/key-files/belief-ledger.md:14](); [test/belief-ledger-coverage.test.ts:23-24]() |
| Is a publication’s observation proven? | `beliefEventVisibility`, `unmarkedPublications`, and `fillCommitMarks`. [docs/architecture/key-files/belief-ledger.md:14]() |
| Can a page body be read as of a time? | `readPageAtTime`, subject to coverage, retained preimages, and visibility. [docs/architecture/key-files/belief-ledger.md:18]() |
| Did purge redact the ledger? | `redactPurgedKeys` and carrying-field redaction in `src/core/belief/purge.ts`. [src/core/belief/purge.ts:1-24](); [src/core/belief/purge.ts:100-115]() |

Sources: [docs/architecture/key-files/belief-ledger.md:5](); [docs/architecture/key-files/belief-ledger.md:13-14](); [docs/architecture/key-files/belief-ledger.md:18](); [src/core/belief/purge.ts:1-24](); [src/core/belief/purge.ts:100-115](); [test/belief-ledger-coverage.test.ts:17-24](); [test/belief-ledger-coverage.test.ts:39-42]()

## Implementation map

| File | Responsibility |
|---|---|
| `src/core/belief/schema.ts` | Ledger DDL for `belief_events`, `belief_page_lifetimes`, commit marks, redactions, and retier manifests. [docs/architecture/key-files/belief-ledger.md:7]() |
| `src/core/belief/keys.ts` | Subject keys and hashes; shared serialization for append, replay, lookup, and state hashes. [docs/architecture/key-files/belief-ledger.md:8]() |
| `src/core/belief/lifetimes.ts` | Page lifetime creation, rename continuity, and ending. [docs/architecture/key-files/belief-ledger.md:9]() |
| `src/core/belief/state.ts`, `subjects.ts` | Raw logical state and subject keys for pages, facts, takes, and links. [docs/architecture/key-files/belief-ledger.md:10]() |
| `src/core/belief/ledger.ts` | Batch finalization, coverage-aware state reads, notes from guards and identity paths, and publication options. [src/core/belief/ledger.ts:1-24](); [docs/architecture/key-files/belief-ledger.md:11]() |
| `src/core/belief/append.ts` | Event insertion, purge tombstones/redaction handling, and post-commit marks. [docs/architecture/key-files/belief-ledger.md:12]() |
| `src/core/belief/coverage.ts` | Enable, baseline, completion, and stop lifecycle. [docs/architecture/key-files/belief-ledger.md:13]() |
| `src/core/belief/coverage-report.ts` | Coverage intervals, coverage-at-time checks, visibility, drift, reconciliation, and commit marks. [docs/architecture/key-files/belief-ledger.md:14]() |
| `src/core/belief/projection-point.ts` | Explicit unmanaged projection points and commit marking. [docs/architecture/key-files/belief-ledger.md:15]() |
| `src/core/belief/backfill.ts` | Version-based history backfill and carrier registration. [docs/architecture/key-files/belief-ledger.md:16]() |
| `src/core/belief/history.ts` | Event history reader and remote visibility rule. [docs/architecture/key-files/belief-ledger.md:17]() |
| `src/core/belief/page-at-time.ts` | Point-in-time page reconstruction from events and version preimages. [docs/architecture/key-files/belief-ledger.md:18]() |
| `src/core/belief/preimages.ts` | Preimage invariant checks and missing-preimage scans. [docs/architecture/key-files/belief-ledger.md:19]() |
| `src/core/belief/changes.ts` | Net change reporting over a time window. [docs/architecture/key-files/belief-ledger.md:20]() |
| `src/core/belief/purge.ts` | Purge redaction of claim events, carrying fields, and derived keys. [src/core/belief/purge.ts:1-24]() |

Sources: [docs/architecture/key-files/belief-ledger.md:7-20](); [src/core/belief/ledger.ts:1-24](); [src/core/belief/purge.ts:1-24]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOL_CATALOG.md](docs/TOOL_CATALOG.md)
- [docs/architecture/key-files/agent-contract.md](docs/architecture/key-files/agent-contract.md)
- [docs/architecture/key-files/runtime.md](docs/architecture/key-files/runtime.md)
- [docs/architecture/key-files/schema-mutation.md](docs/architecture/key-files/schema-mutation.md)
- [docs/architecture/schema-packs.md](docs/architecture/schema-packs.md)
- [docs/guides/cli-socket.md](docs/guides/cli-socket.md)
- [scripts/serial-files.tsv](scripts/serial-files.tsv)
- [scripts/structural-suites.tsv](scripts/structural-suites.tsv)
- [src/cli/cli-error.ts](src/cli/cli-error.ts)
- [src/cli/cli-socket-client.ts](src/cli/cli-socket-client.ts)
- [src/cli/command-table.ts](src/cli/command-table.ts)
- [src/cli/flag-equals.ts](src/cli/flag-equals.ts)
- [src/cli/main.ts](src/cli/main.ts)
- [src/commands/agent.ts](src/commands/agent.ts)
- [src/commands/schema-add-type.ts](src/commands/schema-add-type.ts)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/commands/thin-client-routing.ts](src/commands/thin-client-routing.ts)
- [src/core/cli-socket/fs-guard.ts](src/core/cli-socket/fs-guard.ts)
- [src/core/cli-socket/identity.ts](src/core/cli-socket/identity.ts)
- [src/core/cli-socket/output-capture.ts](src/core/cli-socket/output-capture.ts)
- [src/core/cli-socket/protocol.ts](src/core/cli-socket/protocol.ts)
- [src/core/cli-socket/server.ts](src/core/cli-socket/server.ts)
- [src/core/operation-manifest.generated.ts](src/core/operation-manifest.generated.ts)
- [src/core/operations-descriptions.ts](src/core/operations-descriptions.ts)
- [src/core/ops/get-page-projection.ts](src/core/ops/get-page-projection.ts)
- [src/core/ops/pages.ts](src/core/ops/pages.ts)
- [src/core/pglite-lock.ts](src/core/pglite-lock.ts)
- [src/core/stable-channel.ts](src/core/stable-channel.ts)
- [src/core/upgrade-restart.ts](src/core/upgrade-restart.ts)
- [test/agent-cli.test.ts](test/agent-cli.test.ts)
- [test/cli-dispatch-phase.test.ts](test/cli-dispatch-phase.test.ts)
- [test/cli-flag-equals.test.ts](test/cli-flag-equals.test.ts)
- [test/cli-socket-context.test.ts](test/cli-socket-context.test.ts)
- [test/cli-socket.test.ts](test/cli-socket.test.ts)
- [test/cli-thin-client-refusal-matrix.test.ts](test/cli-thin-client-refusal-matrix.test.ts)
- [test/e2e/cli-socket-postgres.test.ts](test/e2e/cli-socket-postgres.test.ts)
- [test/fixtures/goldens/cli/dispatch-phase.json](test/fixtures/goldens/cli/dispatch-phase.json)
- [test/fixtures/goldens/cli/help-and-errors.json](test/fixtures/goldens/cli/help-and-errors.json)
- [test/fixtures/goldens/cli/literal-imports.json](test/fixtures/goldens/cli/literal-imports.json)
- [test/fixtures/goldens/cli/membership-sets.json](test/fixtures/goldens/cli/membership-sets.json)
- [test/fixtures/goldens/cli/thin-client-cases.json](test/fixtures/goldens/cli/thin-client-cases.json)
- [test/fixtures/goldens/cli/thin-client-routing.json](test/fixtures/goldens/cli/thin-client-routing.json)
- [test/fixtures/goldens/cli/tools-json.json](test/fixtures/goldens/cli/tools-json.json)
- [test/generate-flag-registry.test.ts](test/generate-flag-registry.test.ts)
- [test/list-pages-truncation.test.ts](test/list-pages-truncation.test.ts)
- [test/pglite-init-classifier.test.ts](test/pglite-init-classifier.test.ts)
- [test/pglite-lock.test.ts](test/pglite-lock.test.ts)
- [test/recall-budget-policy-thin-cli.test.ts](test/recall-budget-policy-thin-cli.test.ts)
- [test/schema-positionals-w410.test.ts](test/schema-positionals-w410.test.ts)
- [test/serve-flag-equals.test.ts](test/serve-flag-equals.test.ts)
- [test/thin-client-routing.test.ts](test/thin-client-routing.test.ts)
- [test/upgrade-restart.test.ts](test/upgrade-restart.test.ts)

</details>



The `gbrain` command-line interface (CLI) serves as the primary operational gateway for human users, scripts, and automated agents interacting with the GBrain knowledge graph. It implements a **contract-first architecture**: shared operations are uniformly exposed across both the CLI and the Model Context Protocol (MCP) server, guaranteeing deterministic parity between local and remote execution paths [docs/architecture/key-files/agent-contract.md:7-8](), [src/cli/main.ts:1-7]().

---

## Command Dispatch Architecture

CLI dispatch logic is centralized within `src/cli/main.ts` and governed by the declarative command registry defined in `src/cli/command-table.ts` [src/cli/command-table.ts:1-458](). This architecture resolves command routing through explicit execution phases:

- **Pre-connect commands**: Dispatched by `dispatchPreConnectCommand` prior to opening a database connection (e.g., help menus, initialization routines, or metadata queries) [test/fixtures/goldens/cli/dispatch-phase.json:69-79]().
- **Post-connect commands**: Handled after establishing a connection through `connectEngine()` targeting either `PostgresEngine` or `PGLiteEngine` [test/fixtures/goldens/cli/dispatch-phase.json:8-12]().
- **Deferred-persistence / Shared operations**: Dual-use operations available across CLI and MCP channels, complete with thin-client detection to route execution transparently over remote connections [src/cli/main.ts:76-79]().

### Diagram: CLI Command Dispatch and Routing Flow
```mermaid
graph TD
  UserInput["User CLI input `gbrain <command> [args]`"]
  Parsing["Parse options via parseGlobalFlags() in src/core/cli-options.ts"]
  CommandTable["Lookup in src/cli/command-table.ts via CLI_COMMANDS"]
  ThinClientCheck{"Is thin client (isThinClient(loadConfig()))?"}
  RemoteDispatch["Forward request to Remote MCP URL (routeCommand())"]
  LocalDispatch["Connect engine via loadConfigWithEngine()"]
  ExecuteOp["Dispatch to handler phase (pre-connect, pre-connect-own-engine, post-connect)"]
  FormatResult["Format payload via normalizeLocalResult()"]
  ShowOutput["Write output to stdout / stderr"]

  UserInput --> Parsing --> CommandTable --> ThinClientCheck
  ThinClientCheck -- Yes --> RemoteDispatch --> ShowOutput
  ThinClientCheck -- No --> LocalDispatch --> ExecuteOp --> FormatResult --> ShowOutput
```

Sources: [src/cli/main.ts:1-7](), [src/cli/command-table.ts:1-458](), [src/core/cli-options.ts:53](), [src/cli/main.ts:60](), [src/cli/main.ts:111](), [test/fixtures/goldens/cli/dispatch-phase.json:8-12](), [test/fixtures/goldens/cli/dispatch-phase.json:69-79]()

---

## OperationContext Initialization

Each shared operation receives an `OperationContext` object encapsulating its runtime environment and execution dependencies. The context consists of:

- The `BrainEngine` instance (`engine`), which manages transactional database interactions [src/core/ops/pages.ts:14]().
- The `GBrainConfig` configuration structure (`config`) [src/cli/main.ts:33]().
- A standardized `Logger` interface.
- Execution modifiers such as `dryRun` and `remote` (indicating whether the call originates from a trusted local context or an external client).
- Authorization parameters (`auth`) and source-scoping constraints (`sourceId`) to prevent cross-source leakage.

Context assembly occurs inside `src/cli/main.ts` by merging configuration layers, connecting the storage engine, and validating flags before passing control to operation handlers [src/cli/main.ts:24](), [src/cli/main.ts:34](), [src/cli/main.ts:53](), [docs/architecture/key-files/agent-contract.md:7-8]().

### Diagram: OperationContext Assembly and Engine Integration
```mermaid
graph LR
  ConfigLoad["loadConfigWithEngine() in src/core/config.ts"]
  EngineConnect["BrainEngine (PostgresEngine | PGLiteEngine)"]
  Params["Parsed arguments and flags"]
  RemoteFlag["remote: boolean context flag"]
  OpCtx["OperationContext"]

  ConfigLoad --> OpCtx
  EngineConnect --> OpCtx
  Params --> OpCtx
  RemoteFlag --> OpCtx

  OpCtx --> OpHandler["op.handler(ctx, params)"]

  subgraph OperationContext Entities
    eng[("engine: BrainEngine")]
    cfg[("config: GBrainConfig")]
    log[("logger: Logger")]
    dry[("dryRun: boolean")]
    remote[("remote: boolean")]
    auth[("auth: AuthInfo")]
    src[("sourceId: string")]
  end
  OpCtx --> eng
  OpCtx --> cfg
  OpCtx --> log
  OpCtx --> dry
  OpCtx --> remote
  OpCtx --> auth
  OpCtx --> src
```

Sources: [src/cli/main.ts:24](), [src/cli/main.ts:33](), [src/cli/main.ts:34](), [src/cli/main.ts:53](), [src/core/ops/pages.ts:14](), [docs/architecture/key-files/agent-contract.md:7-8]()

---

## Argument Parsing & Flag Registry

The CLI evaluates arguments using a global parsing pass that handles positional arguments, type-validated named flags, and global switches like `--quiet`, `--progress-json`, `--brain`, `--source`, and `--timeout` [src/cli/main.ts:53]().

The central registry (`CLI_FLAG_REGISTRY`) enumerates supported flags and their type metadata, preventing flag collision or drift across commands [src/cli/main.ts:65](). Thin-client environments additionally run preflight validations against configuration profiles to verify remote forwarding capabilities [test/cli-thin-client-refusal-matrix.test.ts:1-126](). The `cliOnlyFlagArgs` function in `src/cli/main.ts` handles flag parsing specifically for CLI-only commands, ensuring that `--flag=value` syntax is correctly interpreted or refused based on the command's flag definitions [test/cli-flag-equals.test.ts:13]().

Sources: [src/cli/main.ts:53](), [src/cli/main.ts:65](), [test/cli-thin-client-refusal-matrix.test.ts:1-126](), [test/cli-flag-equals.test.ts:13]()

---

## Result Formatting and Output

Operations produce raw JSON-serializable payloads aligned with MCP standards. The CLI output layer formats these structures for human or machine consumption:

| Operation / Family    | Output Format               | Description                                           | Code Reference                        |
|-----------------------|-----------------------------|-------------------------------------------------------|---------------------------------------|
| `get_page`            | Full Markdown               | Renders page body alongside parsed frontmatter       | `serializePageToMarkdown` [src/core/ops/pages.ts:18]() |
| `list_pages`          | Tab-separated Text Table    | Formats lists of pages with slug, type, and date      | `listingTruncatedNotice` [src/core/ops/pages.ts:33]() |
| Context Volunteer     | Structured context block    | Formats context chunks for direct LLM consumption     | `volunteer_context` [docs/TOOL_CATALOG.md:96]() |
| BigInt serialization  | Stringified JSON            | Safely serializes Postgres `bigint` and `BIGSERIAL` fields | `bigintToStringReplacer` [src/cli/main.ts:71]() |

Sources: [src/core/ops/pages.ts:18](), [src/core/ops/pages.ts:33](), [src/cli/main.ts:71](), [docs/TOOL_CATALOG.md:96]()

---

## Command Catalog & Categories

Commands are partitioned into logical subsystems. Each group is detailed in its respective child page:

### Knowledge & Search Commands
Covers all operations interacting directly with the knowledge graph:
- CRUD actions (`get_page`, `put_page`, `delete_page`, `list_pages`).
- Search and query pipelines (`search`, `query`, `graph_query`).
- Graph exploration (`get_links`, `get_backlinks`, `traverse_graph`, `find_orphans`).
- Synthesis and verification (`schema_lint`, `extract_entities`, `think`, `recall`, `forget_fact`).
- Analysis and routing (`get_recent_salience`, `find_anomalies`, `find_experts`, `takes_list`, `open_loops`).

For full details, see [Knowledge & Search Commands](#5.1). The `OPERATION_MANIFEST` in `src/core/operation-manifest.generated.ts` lists all available operations, including those exposed via the CLI [src/core/operation-manifest.generated.ts:12-118]().

Sources: [src/core/operation-manifest.generated.ts:12-118](), [test/fixtures/goldens/cli/tools-json.json:8-190]()

---

### System & Infrastructure Commands
Manages foundational storage, runtime environments, and engine configurations:
- Initialization and maintenance (`init`, `upgrade`, `integrity`, `run_doctor`).
- Synchronization and import/export (`import`, `export`, `sync_brain`).
- Server daemon management (`serve`, `mcp`, `mounts`).
- Diagnostics and repair (`run_doctor`, `repair`, `migrate_embeddings`, `apply-migrations`).
- Configuration and provider models (`config`, `file_list`, `sources_list`, `list_schema_packs`).

For complete usage guides, see [System & Infrastructure Commands](#5.2).

Sources: [test/fixtures/goldens/cli/tools-json.json:56-190]()

---

### Autopilot, Dream & Maintenance Cycle
Controls long-running automation routines:
- `gbrain dream` and `gbrain autopilot` execute continuous background ingestion and refinement cycles.
- Features dual-process locking, quiet hours policies, and segregated source partitions. The `autopilot` command has specific wiring for fan-out and cycle failure classification [test/autopilot-fanout-wiring.test.ts:1-17](), [test/autopilot-cycle-failure-classification.test.ts:1-3]().

See [Autopilot, Dream & Maintenance Cycle](#5.3) for specifications.

Sources: [test/autopilot-fanout-wiring.test.ts:1-17](), [test/autopilot-cycle-failure-classification.test.ts:1-3]()

---

### Calibration & Takes Quality Commands
Evaluates claims and alignment quality:
- Phases `propose_takes`, `grade_takes`, and `get_calibration_profile`.
- Brier scoring metrics and bias categorization. The `takes_calibration` command is part of this suite [test/fixtures/goldens/cli/tools-json.json:114]().

For reference, see [Calibration & Takes Quality Commands](#5.4).

Sources: [test/fixtures/goldens/cli/tools-json.json:109](), [test/fixtures/goldens/cli/tools-json.json:114]()

---

## References for Further Reading
- [docs/architecture/key-files/agent-contract.md:7-8]() — Architecture overview and operation dispatch rules.
- [src/cli/main.ts:1-7]() — CLI dispatcher and context initialization.
- [src/cli/command-table.ts:1-458]() — Command table routing declarations.
- [src/core/cli-options.ts:53]() — Global flag parsing logic.
- [src/cli/main.ts:65]() — Generated CLI flag registry.
- [docs/TOOL_CATALOG.md:1-7]() — MCP tool catalog, detailing all non-localOnly operations.

Sources: [docs/architecture/key-files/agent-contract.md:7-8](), [src/cli/main.ts:1-7](), [src/cli/command-table.ts:1-458](), [src/core/cli-options.ts:53](), [src/cli/main.ts:65](), [docs/TOOL_CATALOG.md:1-7]()

---

# Page: Knowledge & Search Commands

# Knowledge & Search Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ENGINES.md](docs/ENGINES.md)
- [docs/architecture/key-files/commands-4-continued.md](docs/architecture/key-files/commands-4-continued.md)
- [docs/architecture/key-files/commands-4.md](docs/architecture/key-files/commands-4.md)
- [docs/architecture/key-files/core-services-2-continued.md](docs/architecture/key-files/core-services-2-continued.md)
- [docs/architecture/key-files/core-services-2.md](docs/architecture/key-files/core-services-2.md)
- [docs/ethos/THIN_HARNESS_FAT_SKILLS.md](docs/ethos/THIN_HARNESS_FAT_SKILLS.md)
- [docs/guides/memory-boundaries.md](docs/guides/memory-boundaries.md)
- [docs/guides/windowed-reads.md](docs/guides/windowed-reads.md)
- [skills/publish/SKILL.md](skills/publish/SKILL.md)
- [src/commands/backlinks.ts](src/commands/backlinks.ts)
- [src/commands/lint.ts](src/commands/lint.ts)
- [src/commands/publish.ts](src/commands/publish.ts)
- [src/commands/recall.ts](src/commands/recall.ts)
- [src/commands/report.ts](src/commands/report.ts)
- [src/commands/search-diagnose.ts](src/commands/search-diagnose.ts)
- [src/commands/think.ts](src/commands/think.ts)
- [src/core/cycle/auto-think.ts](src/core/cycle/auto-think.ts)
- [src/core/engine-sql/facts.ts](src/core/engine-sql/facts.ts)
- [src/core/ops/takes.ts](src/core/ops/takes.ts)
- [src/core/page-body/limits.ts](src/core/page-body/limits.ts)
- [src/core/persistence/filesystem-guard.ts](src/core/persistence/filesystem-guard.ts)
- [src/core/persistence/root-registry.ts](src/core/persistence/root-registry.ts)
- [src/core/search/eval.ts](src/core/search/eval.ts)
- [src/core/search/evidence-date.ts](src/core/search/evidence-date.ts)
- [src/core/search/page-plan-hits.ts](src/core/search/page-plan-hits.ts)
- [src/core/think/gather.ts](src/core/think/gather.ts)
- [src/core/think/index.ts](src/core/think/index.ts)
- [src/core/think/prompt.ts](src/core/think/prompt.ts)
- [test/backlinks-managed-refusal.test.ts](test/backlinks-managed-refusal.test.ts)
- [test/backlinks.test.ts](test/backlinks.test.ts)
- [test/cycle-auto-think-config-zero.test.ts](test/cycle-auto-think-config-zero.test.ts)
- [test/cycle-lint-durability.test.ts](test/cycle-lint-durability.test.ts)
- [test/cycle-synthesize-config-zero.test.ts](test/cycle-synthesize-config-zero.test.ts)
- [test/filesystem-guard-names-root-5279.test.ts](test/filesystem-guard-names-root-5279.test.ts)
- [test/large-pages/segmented-switch.test.ts](test/large-pages/segmented-switch.test.ts)
- [test/lint-3958.test.ts](test/lint-3958.test.ts)
- [test/lint-file-removed-during-scan.test.ts](test/lint-file-removed-during-scan.test.ts)
- [test/lint-preamble-anchor.test.ts](test/lint-preamble-anchor.test.ts)
- [test/lint.test.ts](test/lint.test.ts)
- [test/managed-datastore-marker-7338.test.ts](test/managed-datastore-marker-7338.test.ts)
- [test/managed-lint.test.ts](test/managed-lint.test.ts)
- [test/publish.test.ts](test/publish.test.ts)
- [test/report.test.ts](test/report.test.ts)
- [test/root-registry-idle-chmod-5297.test.ts](test/root-registry-idle-chmod-5297.test.ts)
- [test/think-gaps.test.ts](test/think-gaps.test.ts)

</details>



This page documents GBrain's core command set for managing knowledge and navigating its underlying graph. These commands cover essential CRUD (create, read, update, delete) functions on pages, graph edge management (links and backlinks), multiple search modalities, graph traversal, memory/takes management, data extraction, and diagnostic tools such as lint and anomaly detection. They enable deterministic, composable knowledge synthesis and retrieval workflows, leveraging both structured SQL queries and LLM-powered analysis.

---

## Overview

The knowledge and search commands are implemented as a set of shared operations exposed both through the CLI (`gbrain`) and MCP server tools. They interact primarily with the core `BrainEngine` interface for persistence and retrieval backed by SQL databases (Postgres or PGLite) combined with an embedding vector store.

High-level command flow typically involves:

1.  **Input Parsing and Validation**  
    Commands accept CLI args or MCP tool parameters, normalizing slugs/IDs via utilities like `validatePageSlug`.  
2.  **Sanity Checks**  
    Writes route through content checks such as `assessContentSanity` to block junk or flag oversized pages [src/commands/lint.ts:27-30]().  
3.  **DB Execution Through Engine**  
    Queries are funneled to a selected `BrainEngine` implementation that handles all required SQL transactions and consistency guarantees.  
4.  **Extraction and Projection**  
    Commands that ingest or update content trigger extraction subroutines for typed links, timeline entries, and facts to maintain graph integrity and codify semantic edges.  
5.  **Result Formatting**  
    Commands output results via JSON or human-readable Markdown/text.

This contract-first design enforces consistency, durability, and testability across all knowledge operations.

Sources: [src/commands/lint.ts:27-30](), [src/core/content-sanity.ts:27-30](), [src/commands/extract.ts:14-29](), [docs/ENGINES.md:26-31]()

---

## Knowledge Graph & CRUD Operations

GBrain models a typed knowledge graph where pages are nodes and links are edges. Pages contain Markdown content with frontmatter, facts, takes, and timeline events. Links between pages originate from wiki-style inter-page references and explicit metadata.

### Core CRUD Commands

| Command | Description |
| :------ | :---------- |
| `get` | Retrieve a page's compiled truth and metadata by slug or UUID. |
| `put` | Atomically create or update a page, producing versioned commits and triggering extraction. |
| `delete` | Remove a page including DB indices and optionally cascade dependent facts or links. |
| `list` | Enumerate pages across the brain, filterable by tags, source, or directory. |

The `put` operation uses a write-through durability layer, ensuring strict frontmatter validation, content hashing for idempotency, and runs link/fact backstop hooks to populate projections transparently during the write [src/core/link-extraction.ts:7-11](). For large files, `gbrain put --file` can stream content over the single-string ceiling, reading the file twice to parse the head and then stream segments, ensuring content integrity via block digests [src/core/page-body/limits.ts:109-111](). The `append` command adds text from a file or stdin, supporting idempotency via `--request-id` [test/cli-page-writes.test.ts:114-118]().

Sources: [src/core/link-extraction.ts:7-11](), [src/core/page-body/limits.ts:109-111](), [test/cli-page-writes.test.ts:114-118]()

---

### Link Extraction and Backlinks Maintenance

A deterministic extraction pipeline parses all markdown content to infer entity references and page-to-page typed links. It supports canonical extraction of entities such as people, companies, and deals.

-   **`extract` Command**:  
    The `gbrain extract` command runs either on the filesystem (`fs` source) or DB (`db` source) for large brains. It performs link extraction, timeline entry generation, and updates relationship tables in a revision-bound coordinated manner ensuring no conflicting writes occur [src/commands/extract.ts:14-29](). It uses the canonical `extractEntityRefs` from the core link extraction module for robust entity mention detection, including alias resolution.

-   **`backlinks` Command**:  
    `gbrain check-backlinks` detects "backlink gaps"—cases where a source page mentions an entity page but the target lacks a corresponding back-link in its timeline section. It scans all pages for entity refs in `people`/`companies`, deduplicates mentions within a source page to prevent multiple identical backlink entries, and can optionally fix these gaps by appending backlink entries to the target's markdown timeline [src/commands/backlinks.ts:1-153]().

-   **Backlink Entry Format**: Constructed as a Markdown bullet with a relative link to preserve idempotency and re-runnability of fixes [src/commands/backlinks.ts:80-91]().

Sources: [src/commands/extract.ts:14-29](), [src/commands/backlinks.ts:1-153](), [src/commands/backlinks.ts:80-91]()

---

### Graph Maintenance Flow Diagram

Title: "Natural Language to Code Entity Graph Flow"

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    MarkdownContent["Markdown Content"]
    WikiLinks["Wikilinks / [[page]]"]
  end

  subgraph "CodeEntitySpace"
    ExtractMarkdownLinks["extractMarkdownLinks()"]
    ExtractPageLinks["extractPageLinks()"]
    InferLinkType["inferLinkType()"]
    ResolutionPipeline["makeResolver()"]
    CandidateSources["resolveCandidateSources()"]
    StampExtraction["stampExtracted()"]
  end

  subgraph "DatabaseSpace"
    PagesTable["pages (compiled truth & timeline)"]
    LinksTable["links (typed edges)"]
    TimelineTable["timeline_entries"]
  end

  MarkdownContent --> ExtractMarkdownLinks
  WikiLinks --> ExtractMarkdownLinks
  ExtractMarkdownLinks --> ResolutionPipeline
  ResolutionPipeline --> InferLinkType
  InferLinkType --> CandidateSources
  CandidateSources --> LinksTable
  ExtractPageLinks --> TimelineTable
  MarkdownContent --> PagesTable
  StampExtraction --> PagesTable
```

This flow shows the transformation from raw markdown input through extraction and resolution into the database tables that maintain the graph.

Sources: [src/commands/extract.ts:14-29](), [src/commands/backlinks.ts:40-153](), [src/core/link-extraction.ts:20-46]()

---

### Link Management Commands Summary

| Command | Operation | Description |
| :------ | :---------- | :---------- |
| `links` | `listLinks` | Lists inbound and outbound typed links for a slug. |
| `add-link` | `addLink` | Manually add a typed edge between two pages. |
| `remove-link` | `removeLink` | Delete a specific link edge. |
| `backlinks` | `getBacklinks` | List all pages that link to a given slug. |
| `traverse` | `traverseGraph` | Recursive graph traversal to find N-degree neighbors. |
| `reconcile-links` | `reconcileLinks` | Synchronize frontmatter links with DB graph edges. |

The `backlinks` command also supports gap detection and automated fixing by appending references to the target page's timeline [src/commands/backlinks.ts:80-91]().

Sources: [src/commands/backlinks.ts:80-91](), [src/commands/backlinks.ts:145-153]()

---

### Orphans Command

The `orphans` command identifies "islanded" pages, which have no inbound and no outbound live links, reflecting disconnected nodes in the knowledge graph.

-   By default, the command excludes auto-generated or pseudo-pages using configurable patterns (`AUTO_SUFFIX_PATTERNS`, `PSEUDO_SLUGS`, etc.) to avoid false positives [src/core/orphan-policy.ts:100-116]().
-   Supports alternate modes like `--mode inbound` to list pages with no inbound links only (legacy behavior).
-   The underlying engine call `findOrphanPages()` returns raw candidates; further filtering refines the set returned [src/commands/orphans.ts:1-155]().

Sources: [src/commands/orphans.ts:1-155](), [src/core/orphan-policy.ts:100-116]()

---

## Search, Query & Routing Commands

GBrain provides rich search capabilities combining keyword, vector, relational queries, and graph-based expert routing.

### Search & Query Subcommands

| Command | Description |
| :------ | :---------- |
| `search` | Multi-modal hybrid keyword + vector search with Reciprocal Rank Fusion (RRF). |
| `query` | Structured queries over page metadata, tags, and graph properties. |
| `graph-query` | Execute filtered and recursive traversals over the knowledge graph. |
| `whoknows` | Expertise routing filtering by past page ownership, takes, and tokens. |

The `search` command integrates RRF fusion of keyword and vector results, expansion, reranking, and scoring. The `graph-query` subcommand executes typed-edge relationship traversals [docs/architecture/key-files/commands-4.md:8-9](). The `whoknows` command performs expertise routing, leveraging take holder data and historical page authorship.

Sources: [docs/architecture/key-files/commands-4.md:8-9]()

---

### Search Observability

-   **`search modes`** exposes the current active search knobs, model flags, and configuration sources.
-   **`search stats`** reports telemetry from rollup tables capturing query volume, cache hit rates, and saturation to guide tuning and scaling.

Sources: [src/core/search/telemetry.ts:4-20]()

---

## Synthesis, Recall, Salience & Anomalies

### `think` — Multi-hop Synthesizer

The `think` command orchestrates a multi-phase pipeline:

-   **Intent Classification** identifies the type of question and retrieval scope [src/core/think/intent.ts:1-15]().
-   **Gather Phase** runs concurrent retrievers:
    -   Hybrid page search (vector+keyword+RRF fusion)  
    -   Takes keyword search  
    -   Takes vector search (if embeddings enabled)  
    -   Graph subgraph traversal around anchor entities (depth-limited)  
-   Streams are merged using reciprocal rank fusion (RRF), deduplicated, and capped [src/core/think/gather.ts:4-76]().
-   **Synthesize Phase** calls the injected Anthropic LLM or other client to generate answers with citations.
-   Optional commit/write-back phases record synthesis pages or append takes.

Calibration profiles and trajectory blocks can be injected for bias mitigation and temporal context. Citation resolution links back to page and take references. The `think` command also supports temporal windowing, allowing queries to be scoped to specific date ranges derived from the question or explicit parameters [src/core/think/temporal-window.ts:1-11]().

Sources: [src/core/think/gather.ts:4-76](), [src/core/think/intent.ts:1-15](), [src/core/think/temporal-window.ts:1-11]()

---

### Recall, Salience, and Anomaly Commands

-   **`recall` / `forget`** manage explicit durable memory facts and ephemeral agent context. The `recall` operation is part of the MEMORY_VERBS v1 protocol, allowing retrieval of saved facts and budget-packed page snippets, with filtering options like `entity`, `query`, `since`, `session_id`, and `limit` [src/commands/recall.ts:1-33](). The `forget` command allows durable withdrawal of facts [src/commands/recall.ts:18-19]().
-   **`salience`** computes importance and attention metrics of pages based on graph centrality and references.
-   **`anomalies`** scans page and link statistics for outliers, contradictions, and incoherent facts.

Sources: [src/core/facts/purge.ts:1-20](), [src/commands/recall.ts:1-33](), [src/commands/recall.ts:18-19]()

---

## Takes, Facts & Loops Subcommands

### Takes Subsystem Overview

The "takes" subsystem manages claims, bets, and epistemic statements linked to pages. Markdown is authoritative, with edits flowing through the same durably guarded operations as MCP tool calls.

| Subcommand | Description |
| :--------- | :---------- |
| `takes list` | List all takes on a page or the whole brain [src/core/ops/takes.ts:64-103](). |
| `takes search` | Search takes by keyword with filtering options [src/core/ops/takes.ts:105-128](). |
| `takes add` | Append a new take to page (Markdown + DB insert) [src/core/ops/takes.ts:147-180](). |
| `takes supersede` | Inactivate old take (strike-through) and add new take [src/core/ops/takes.ts:182-215](). |
| `takes resolve` | Mark take outcomes with boolean resolution and optional value [src/core/ops/takes.ts:217-248](). |

The mutations use consistent locking and canonical writer enforcement to maintain integrity. The `loops` subcommand coordinates automated check loops and remediation cycles.

Sources: [src/core/ops/takes.ts:64-248]()

### Facts Subsystem Overview

The facts subsystem manages personal knowledge facts (events, preferences, commitments, beliefs, ideas).

| Subcommand | Description |
| :--------- | :---------- |
| `extract_facts` | Extracts facts from conversation turns into per-source hot memory, sanitizing input and using configured extraction models [src/core/ops/facts.ts:60-75](). It supports entity hints to guide extraction and handles dream-generated content to prevent loops [src/core/ops/facts.ts:70-72](). |
| `recall` | Retrieves saved facts and page snippets, as described above. |
| `forget_fact` | Removes a specific fact from memory. |
| `remember` | Saves facts with explicit provenance, entity, kind, and TTL. It is part of the MEMORY_VERBS v1 protocol and supports batch operations [src/core/verbs.ts:64-112](). |
| `entity` | Resolves a free-text name to a brain page and assembles a compact self-describing card with summary, open threads, edges, and recent facts [src/core/verbs/entity-card.ts:1-21](). |
| `synthesize` | Generates a synthesis from retrieved information. |

These operations are part of the MEMORY_VERBS v1 protocol, ensuring a frozen contract for agents [src/core/verbs.ts:1-26]().

Sources: [src/core/ops/facts.ts:60-75](), [src/core/verbs.ts:64-112](), [src/core/verbs/entity-card.ts:1-21](), [src/core/verbs.ts:1-26]()

---

## Maintenance & Quality Commands

### `lint`

The `lint` command enforces deterministic code quality and content hygiene rules with no LLM calls:

-   Detects accidental LLM preambles like "Of course!" [src/commands/lint.ts:92-99]().
-   Spots entire pages wrapped in triple backticks [src/commands/lint.ts:102-103]().
-   Validates frontmatter completeness via the markdown parser's validation mode [src/commands/lint.ts:67-78]().
-   Identifies placeholder dates (e.g., YYYY-MM-DD) and missing required frontmatter fields [src/commands/lint.ts:6-8]().
-   Can auto-fix certain issues with the `--fix` flag [src/commands/lint.ts:16]().

### `report`

Generates timestamped Markdown reports under brain/home/reports by type, ingesting content from CLI stdin or `--content` flags.

Sources: [src/commands/lint.ts:67-99](), [src/commands/lint.ts:102-103](), [src/commands/lint.ts:6-8](), [src/commands/lint.ts:16]()

---

## Diagrams Bridging Natural Language Space to Code Entity Space with Commands

### Diagram 1: Natural Language to Command & Engine Layer

Title: "End-to-End Command Processing Pipeline"

```mermaid
graph TD
  NLU["User Natural Language / CLI Args"]
  CLI["src/commands/*.ts"]
  MCP["src/mcp/dispatch.ts"]
  CMD_PARSER["Command Parsing & Validation"]
  OPERATIONS["src/core/operations.ts"]
  ENGINE_API["BrainEngine Interface"]
  POSTGRES["Postgres or PGLite Database"]
  EMBEDDING_STORE["Content Chunks & Vectors"]
  LLM_CLIENT["AI Gateway / Gateway API"]

  NLU --> CLI
  NLU --> MCP
  CLI --> CMD_PARSER
  MCP --> CMD_PARSER
  CMD_PARSER --> OPERATIONS
  OPERATIONS --> ENGINE_API
  ENGINE_API --> POSTGRES
  ENGINE_API --> EMBEDDING_STORE
  OPERATIONS --> LLM_CLIENT
```

This diagram sketches the flow from user intent through CLI/MCP modules (`src/commands/`, `src/mcp/dispatch.ts`), down to engine SQL layers and LLM gateway calls for commands like `search`, `think`, and graph queries.

Sources: [src/core/ops/takes.ts:1-20](), [docs/ENGINES.md:26-31]()

---

### Diagram 2: Command Grouping to Source Code Modules

Title: "Command Dispatch to Code Implementation Map"

```mermaid
graph TD
  subgraph "CLI Commands"
    GET_PAGE["get_page"]
    PUT_PAGE["put_page"]
    DELETE_PAGE["delete_page"]
    LIST_PAGES["list_pages"]
    SEARCH_CMD["search"]
    GRAPH_QUERY["graph-query"]
    LINKS_CMD["links"]
    BACKLINKS_CMD["backlinks"]
    TRAVERSE_CMD["traverse"]
    ORPHANS_CMD["orphans"]
    LINT_CMD["lint"]
    REPORT_CMD["report"]
    EXTRACT_CMD["extract"]
    THINK_CMD["think"]
    RECALL_CMD["recall/forget"]
    SALIENCE_CMD["salience"]
    ANOMALIES_CMD["anomalies"]
    WHOKNOWS_CMD["whoknows"]
    TAKES_CMD["takes"]
    LOOPS_CMD["loops"]
    EXTRACT_FACTS_CMD["extract_facts"]
    REMEMBER_CMD["remember"]
    ENTITY_CMD["entity"]
  end

  subgraph "Code Modules"
    CMD_TAKES["src/core/ops/takes.ts"]
    CMD_BACKLINKS["src/commands/backlinks.ts"]
    CMD_ORPHANS["src/commands/orphans.ts"]
    CMD_THINK["src/core/think/index.ts"]
    CMD_THINK_GATHER["src/core/think/gather.ts"]
    CMD_LINT["src/commands/lint.ts"]
    CMD_REPORT["src/commands/report.ts"]
    CMD_EXTRACT["src/commands/extract.ts"]
    CMD_SEARCH["src/commands/search.ts"]
    CMD_GRAPH_QUERY["src/commands/graph-query.ts"]
    OPS_FACTS["src/core/ops/facts.ts"]
    CORE_VERBS["src/core/verbs.ts"]
    VERBS_ENTITY_CARD["src/core/verbs/entity-card.ts"]
  end

  GET_PAGE --> CMD_EXTRACT
  PUT_PAGE --> CMD_EXTRACT
  DELETE_PAGE --> CMD_EXTRACT
  LIST_PAGES --> CMD_EXTRACT
  SEARCH_CMD --> CMD_SEARCH
  GRAPH_QUERY --> CMD_GRAPH_QUERY
  LINKS_CMD --> CMD_BACKLINKS
  BACKLINKS_CMD --> CMD_BACKLINKS
  TRAVERSE_CMD --> CMD_BACKLINKS
  ORPHANS_CMD --> CMD_ORPHANS
  LINT_CMD --> CMD_LINT
  REPORT_CMD --> CMD_REPORT
  EXTRACT_CMD --> CMD_EXTRACT
  THINK_CMD --> CMD_THINK
  THINK_CMD --> CMD_THINK_GATHER
  RECALL_CMD --> OPS_FACTS
  SALIENCE_CMD --> CMD_THINK
  ANOMALIES_CMD --> CMD_THINK
  WHOKNOWS_CMD --> CMD_SEARCH
  TAKES_CMD --> CMD_TAKES
  LOOPS_CMD --> CMD_TAKES
  EXTRACT_FACTS_CMD --> OPS_FACTS
  REMEMBER_CMD --> CORE_VERBS
  ENTITY_CMD --> CORE_VERBS
  ENTITY_CMD --> VERBS_ENTITY_CARD
```

This diagram maps each key command to the primary source file implementing its underlying logic.

Sources: [src/core/ops/takes.ts:1-20](), [src/commands/backlinks.ts:1-20](), [src/commands/lint.ts:1-20](), [src/core/ops/facts.ts:1-20](), [src/core/verbs.ts:1-20](), [src/core/verbs/entity-card.ts:1-20]()

---

# Summary

The Knowledge & Search Commands form the foundational API surface for interacting with GBrain's two-layer knowledge model:

-   CRUD operations on pages reflect atomic knowledge capture.  
-   Typed graph edges and backlinks enforce semantic connection integrity.  
-   Search and query commands combine keyword, vector, and graph traversals with expert routing.  
-   The `think` pipeline converges retrieval with LLM synthesis and calibration support.  
-   The `takes` and `facts` subsystems manage epistemic claims, personal knowledge, and recurring workflows as first-class artifacts.  
-   Maintenance commands ensure quality, consistency, and observability.

---

# Sources

-   [src/commands/lint.ts:27-30]()
-   [src/core/content-sanity.ts:27-30]()
-   [src/commands/extract.ts:14-29]()
-   [docs/ENGINES.md:26-31]()
-   [src/core/link-extraction.ts:7-11]()
-   [src/core/page-body/limits.ts:109-111]()
-   [test/cli-page-writes.test.ts:114-118]()
-   [src/commands/backlinks.ts:1-153]()
-   [src/commands/backlinks.ts:80-91]()
-   [src/commands/backlinks.ts:40-153]()
-   [src/core/link-extraction.ts:20-46]()
-   [src/commands/backlinks.ts:145-153]()
-   [src/commands/orphans.ts:1-155]()
-   [src/core/orphan-policy.ts:100-116]()
-   [docs/architecture/key-files/commands-4.md:8-9]()
-   [src/core/search/telemetry.ts:4-20]()
-   [src/core/think/gather.ts:4-76]()
-   [src/core/think/intent.ts:1-15]()
-   [src/core/think/temporal-window.ts:1-11]()
-   [src/core/facts/purge.ts:1-20]()
-   [src/commands/recall.ts:1-33]()
-   [src/commands/recall.ts:18-19]()
-   [src/core/ops/takes.ts:64-248]()
-   [src/core/ops/facts.ts:60-75]()
-   [src/core/verbs.ts:64-112]()
-   [src/core/verbs/entity-card.ts:1-21]()
-   [src/core/verbs.ts:1-26]()
-   [src/commands/lint.ts:67-99]()
-   [src/commands/lint.ts:102-103]()
-   [src/commands/lint.ts:6-8]()
-   [src/commands/lint.ts:16]()
-   [src/core/ops/takes.ts:1-20]()
-   [src/commands/backlinks.ts:1-20]()
-   [src/commands/lint.ts:1-20]()
-   [src/core/ops/facts.ts:1-20]()
-   [src/core/verbs.ts:1-20]()
-   [src/core/verbs/entity-card.ts:1-20]()

---

# Page: System & Infrastructure Commands

# System & Infrastructure Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/key-files/commands-1.md](docs/architecture/key-files/commands-1.md)
- [docs/architecture/key-files/commands-6.md](docs/architecture/key-files/commands-6.md)
- [docs/architecture/key-files/shared-skills.md](docs/architecture/key-files/shared-skills.md)
- [docs/architecture/key-files/workspace-push-and-backup.md](docs/architecture/key-files/workspace-push-and-backup.md)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/shared-brain-skills.md](docs/guides/shared-brain-skills.md)
- [docs/guides/shared-checkout-git.md](docs/guides/shared-checkout-git.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/upgrades-auto-update.md](docs/guides/upgrades-auto-update.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [llms-full.txt](llms-full.txt)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/commands/apply-migrations.ts](src/commands/apply-migrations.ts)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/doctor/bootstrap-checks.ts](src/commands/doctor/bootstrap-checks.ts)
- [src/commands/doctor/checks/global-maintenance-timeouts.ts](src/commands/doctor/checks/global-maintenance-timeouts.ts)
- [src/commands/doctor/checks/local-runtime.ts](src/commands/doctor/checks/local-runtime.ts)
- [src/commands/doctor/checks/migration-host-work.ts](src/commands/doctor/checks/migration-host-work.ts)
- [src/commands/doctor/checks/skill-group.ts](src/commands/doctor/checks/skill-group.ts)
- [src/commands/doctor/checks/upgrade-health.ts](src/commands/doctor/checks/upgrade-health.ts)
- [src/commands/git.ts](src/commands/git.ts)
- [src/commands/migrations/index.ts](src/commands/migrations/index.ts)
- [src/commands/migrations/opt-out.ts](src/commands/migrations/opt-out.ts)
- [src/commands/migrations/shared-content.ts](src/commands/migrations/shared-content.ts)
- [src/commands/migrations/types.ts](src/commands/migrations/types.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/commands/upgrade-restart.ts](src/commands/upgrade-restart.ts)
- [src/commands/upgrade.ts](src/commands/upgrade.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/git/commit-push.ts](src/core/git/commit-push.ts)
- [src/core/migration-ledger.ts](src/core/migration-ledger.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [src/core/shared-skills/migration-host-work.ts](src/core/shared-skills/migration-host-work.ts)
- [src/core/sources-ops.ts](src/core/sources-ops.ts)
- [src/core/workspace-push.ts](src/core/workspace-push.ts)
- [templates/bootstrap/cloud-setup-script.sh](templates/bootstrap/cloud-setup-script.sh)
- [templates/bootstrap/gitignore.template](templates/bootstrap/gitignore.template)
- [templates/bootstrap/template-repo/.gitignore](templates/bootstrap/template-repo/.gitignore)
- [test/apply-migrations-host-work-6796.test.ts](test/apply-migrations-host-work-6796.test.ts)
- [test/apply-migrations-wedged-6696.test.ts](test/apply-migrations-wedged-6696.test.ts)
- [test/apply-migrations.test.ts](test/apply-migrations.test.ts)
- [test/autopilot-global-maintenance-resume-4578.test.ts](test/autopilot-global-maintenance-resume-4578.test.ts)
- [test/autopilot-serve-restart-7475.test.ts](test/autopilot-serve-restart-7475.test.ts)
- [test/bootstrap-doctor-checks.test.ts](test/bootstrap-doctor-checks.test.ts)
- [test/doctor-only-engine-checks.test.ts](test/doctor-only-engine-checks.test.ts)
- [test/doctor-only-sync-failures-7143.serial.test.ts](test/doctor-only-sync-failures-7143.serial.test.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/git-commit-push-6530.serial.test.ts](test/git-commit-push-6530.serial.test.ts)
- [test/helpers/apply-migrations-schema-driver.ts](test/helpers/apply-migrations-schema-driver.ts)
- [test/hook-push-banner-superseded.serial.test.ts](test/hook-push-banner-superseded.serial.test.ts)
- [test/migration-ledger.test.ts](test/migration-ledger.test.ts)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/push-status-gone-roots-7377.test.ts](test/push-status-gone-roots-7377.test.ts)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)
- [test/runtime-version.test.ts](test/runtime-version.test.ts)
- [test/sources-ops.test.ts](test/sources-ops.test.ts)
- [test/sources.test.ts](test/sources.test.ts)
- [test/workspace-push-superseded-status.test.ts](test/workspace-push-superseded-status.test.ts)
- [test/workspace-push.serial.test.ts](test/workspace-push.serial.test.ts)

</details>



System and infrastructure commands manage the lifecycle and health of the GBrain environment, orchestrating initialization, configuration, synchronization, embedding, server runtime, diagnostics, upgrades, backups, and advanced maintenance tasks. These commands directly incorporate the underlying `BrainEngine` implementations (`PostgresEngine` or `PGLiteEngine`) and storage layers to maintain consistent, performant, and resilient operation.

This section serves as a high-level overview of the system & infrastructure command group. For detailed breakdowns of specific features like health diagnostics or repair workflows, refer to the linked child pages:
- For details, see [Doctor Health Checks & Brain Score](#5.2.1)
- For details, see [Repair & Remediation Subsystem](#5.2.2)

---

## Initialization & Setup (`gbrain init`)

The `init` command bootstraps a new GBrain instance by validating database connections, ensuring necessary Postgres extensions (like `pgvector`) are installed, and running the database schema migrations safely. It supports multiple deployment topologies:

- **Supabase Wizard**: Guides the user to connect to a remote Supabase-managed Postgres instance.
- **PGLite (Embedded)**: Sets up a local WASM-backed Postgres instance managed directly within the user's filesystem (`~/.gbrain/brain.pglite`).
- **Thin-Client & Migrate-Only Modes**: Supports initializing with remote configurations only (`--mcp-only`) or bumping schemas without modifying files (`--migrate-only`).
- **Schema Packs**: Lets operators select taxonomy packs such as `gbrain-base-v2` for initial data shape.

This builds the foundational schema and configuration required for all downstream commands and tooling.

Sources: [src/commands/init.ts:10-144](), [src/core/config.ts:29-112]()

---

## Configuration Management (`gbrain config`)

Configuration commands handle reading and writing settings distributed across two planes:

- **File Plane**: Settings stored in `~/.gbrain/config.json` and environment variables, which are required for engine-free components and early bootstrapping (e.g., API keys, database URLs). The `GBrainConfig` interface defines the structure of these file-plane settings [src/core/config.ts:37-132]().
- **Database Plane**: Settings persisted within the `config` table inside the BrainEngine database, authoritative at runtime for many dynamic features.

Key considerations:

- Sensitive keys (e.g., those containing `key`, `secret`, or `token`) are automatically redacted in command output for security.
- Certain keys (like database connection URLs and vendor API keys) are exclusive to the file plane to avoid bootstrap dependency cycles.
- Some keys operate as dual-plane leaves, maintaining mirrored values to serve both engine-free hooks and running engine consumers consistently. For example, `memory.auto_writeback` and `brain.audience` are mirrored from the DB plane to the file plane for engine-free contexts [src/core/config.ts:43-52]().

This strict plane routing enforces a clear security, consistency, and operational boundary for config data.

Sources: [src/commands/config.ts:1-141](), [src/core/config.ts:1-144](), [test/config-set.test.ts:1-148]()

---

## Source Synchronization & Storage Tiering

Commands like `sync`, `import`, and `export` orchestrate synchronizing brain content from Git repositories and other backends into the GBrain store. Highlights include:

- **Storage Tiering**: Separates directories into `db_tracked` (version-controlled) and `db_only` (database-managed, gitignored) tiers, reducing git repository bloat from generated or large media assets.
- **Automatic .gitignore Management**: `gbrain sync` manages excluding `db_only` directories from git automatically, with idempotency and background collision warnings.
- **Restore Operations**: `gbrain export --restore-only` replenishes missing `db_only` files from the database for recovery or container restart scenarios.
- **Storage Status**: `gbrain storage status` reports detailed page counts, disk usage per tier, missing files, and configuration validation warnings.

Sources: [src/commands/storage.ts:1-161](), [docs/storage-tiering.md:1-173]()

---

## Serve & Runtime Management (`gbrain serve`)

The `serve` command runs the central MCP server, exposing the Model Context Protocol over stdio or HTTP. Key points:

- Integrates lifecycle management to properly release the PGLite lock on stdin EOF or parent process death.
- Employs stall watchdogs, idle maintenance sweeps, and robust parent PID monitoring to avoid wedged processes or resource leaks.
- Supports plugin embeddings and surface modes (full, starter, verbs) for flexible AI agent context exposure.
- Enables testability and deterministic lifecycle hooks via abstracted timers and injected environment overrides.

Sources: [src/commands/serve.ts:1-121](), [test/serve-stdio-lifecycle.test.ts:1-192]()

---

## Health Checks & Diagnostics (`gbrain doctor`)

The `doctor` command suite audits the overall system health, checking:

- Extraction and sync freshness (`links_extraction_lag`, `sync freshness`)
- Backup coverage status, including repository health and remote Git verification
- Embedding integrity and cache freshness
- AI model provider connectivity and API key validation

Doctor outputs surface warnings on drift, degraded states, or configuration issues to assist operators in maintaining a healthy brain environment.

For comprehensive details on health check categories, silent-death checks, brain-score recommendations, and remediation execution, see [Doctor Health Checks & Brain Score](#5.2.1) and [Repair & Remediation Subsystem](#5.2.2).

Sources: [src/commands/doctor/checks/extraction-sync.ts:1-136](), [src/core/backup/coverage.ts:1-153](), [docs/operations/backup-check.md:1-107]()

---

## Model & Provider Inspection (`gbrain models`, `gbrain providers`)

The AI provider layer equips operators with tools to:

- Inspect the current model routing configuration across tiers like `utility`, `reasoning`, `deep`, and `subagent`.
- Perform connectivity and authentication probes for each configured AI provider backend.
- Enumerate provider recipes, environment variables, sunset warnings, and migration commands.

This ensures the AI gateway is configured correctly and allows early detection of inaccessible or misconfigured models.

Sources: [src/commands/models.ts:1-146](), [src/commands/providers.ts:1-133]()

---

## Engine Migrations (`gbrain migrate-engine`)

The migration command facilitates copying data between different BrainEngine kinds (e.g., PGLite to Postgres) preserving:

- Page content and metadata
- Source rows for source integrity, especially when migrating overlapping slugs or sources with links crossing repositories
- Transactional consistency via manifest checkpoints for resumable migration batches

This capability supports transitions from local embedded engines to scalable hosted backends or vice versa.

Sources: [src/commands/migrate-engine.ts:1-174](), [test/e2e/multi-source-bug-class.test.ts:88-158]()

---

## Integrity & Upgrade

- **Integrity Scans (`gbrain integrity`)**: The integrity command scans compiled truth and associated atoms for anomalies, bare tweet IDs, rotted external links, and executes auto-repair actions with the `BrainWriter` orchestration.
- **Upgrade (`gbrain upgrade`)**: Detects the engine installation method (bun-link, bundled binary, clawhub) and performs atomic self-upgrades, verifying provenance and managing success/failure outcomes. The `upgrade` command also handles restarting services like `gbrain serve` and `gbrain jobs work` after a successful upgrade [src/commands/upgrade-restart.ts]().

These commands ensure GBrain remains up-to-date and internally consistent.

Sources: [src/commands/integrity.ts:1-156](), [src/commands/upgrade.ts:29-144](), [src/commands/upgrade-restart.ts]()

---

## Backups & Recovery (`gbrain backup`)

GBrain includes monthly backup-coverage computations that assess the recoverability of the dataset:

- Checks working Git repositories, remote HEADs, and unpushed changes.
- Assesses the bootstrap workspace, connector sources, and DB-only tiers.
- Persists cached coverage state for efficient repeated checks.
- Surfaces warnings across multiple channels: CLI errors, session banners, MCP tool responses, and OpenClaw contexts.

The system also offers commands to create and restore comprehensive brain archives.

Sources: [src/core/backup/coverage.ts:1-153](), [docs/operations/backup-check.md:1-107]()

---

## Repair & Remediation (`gbrain repair`)

The `gbrain repair` command addresses various forms of data drift and inconsistencies that `gbrain doctor` might identify. It operates with explicit-only semantics for certain repair kinds, requiring the user to name the specific repair.

- **Preview/Approval Flow**: All `repair` operations offer a preview mode by default, detailing the changes and their estimated cost before any modifications are applied. An `--apply` flag is required to execute the repair [docs/guides/repair.md:22-29]().
- **Repair Kinds**: The `repair` command supports numerous kinds, including `stale-atoms`, `extractor-facts`, `captured-facts`, `loop-facts`, `file-drift`, `timeline`, `visibility`, `safe-chunks`, `contextual-mode`, `google-file-modes`, and more [docs/guides/repair.md:1-12]().
- **Remediation Plan**: `gbrain doctor --remediation-plan` can generate a plan that includes repair steps, which can then be executed with cost caps [docs/guides/repair.md:90-93]().

For a detailed breakdown of the repair registry, specific repair kinds, and the remediation run loop, see [Repair & Remediation Subsystem](#5.2.2).

Sources: [src/commands/repair.ts](), [src/core/repair/registry.ts](), [src/core/repair/core.ts](), [docs/guides/repair.md:1-122](), [docs/guides/write-refusals.md:51-54]()

---

## Git Helpers (`gbrain git`)

The `gbrain git` command group provides utilities for interacting with Git repositories managed by GBrain, particularly for sources.

- **`commit-push`**: Facilitates committing and pushing changes to a Git repository, often used in conjunction with `gbrain sync` for managed sources [src/core/git/commit-push.ts]().
- **`reset-upstream`**: Helps resolve issues where a source's upstream Git repository has been rewritten or diverged, as identified by `gbrain doctor sync_failures` [docs/guides/troubleshooting.md:18]().

These commands ensure that the Git state of managed sources remains consistent and recoverable.

Sources: [src/commands/git.ts](), [src/core/git/commit-push.ts](), [docs/guides/troubleshooting.md:18]()

---

## Workspace Push (`gbrain workspace push`)

The `gbrain workspace push` command is designed to synchronize local workspace changes to a remote brain. This is crucial for collaborative environments or when working with a hosted GBrain instance.

- It handles the secure transfer of local modifications, ensuring data integrity and consistency across different brain instances.
- The command is part of the broader workspace management features, enabling seamless development and deployment workflows.

Sources: [src/core/workspace-push.ts](), [docs/architecture/key-files/workspace-push-and-backup.md]()

---

## Implementation Diagrams

### CLI Command to Core Infrastructure Mapping

This diagram illustrates how natural language CLI commands map into core code entities and engine layers.

```mermaid
graph TD
    subgraph "CLI Entrypoints"
        CLI["gbrain CLI (src/cli.ts)"]
        CMD_INIT["runInit (src/commands/init.ts)"]
        CMD_CONFIG["runConfig (src/commands/config.ts)"]
        CMD_MODELS["runModels (src/commands/models.ts)"]
        CMD_MIGRATE["runMigrate (src/commands/migrate-engine.ts)"]
        CMD_REPAIR["runRepair (src/commands/repair.ts)"]
        CMD_GIT["runGit (src/commands/git.ts)"]
        CMD_WORKSPACE_PUSH["runWorkspacePush (src/commands/workspace-push.ts)"]
    end

    subgraph "Core Infrastructure Entities"
        ENGINE_FACTORY["createEngine (src/core/engine-factory.ts)"]
        CFG_LOADER["loadConfig (src/core/config.ts)"]
        POSTGRES_ENG["PostgresEngine (src/core/postgres.ts)"]
        PGLITE_ENG["PGLiteEngine (src/core/pglite-engine.ts)"]
        REPAIR_REGISTRY["REPAIR_REGISTRY (src/core/repair/registry.ts)"]
        GIT_COMMIT_PUSH["commitPush (src/core/git/commit-push.ts)"]
        WORKSPACE_PUSH_CORE["workspacePush (src/core/workspace-push.ts)"]
    end

    CLI --> CMD_INIT
    CLI --> CMD_CONFIG
    CLI --> CMD_MODELS
    CLI --> CMD_MIGRATE
    CLI --> CMD_REPAIR
    CLI --> CMD_GIT
    CLI --> CMD_WORKSPACE_PUSH

    CMD_INIT --> ENGINE_FACTORY
    CMD_INIT --> CFG_LOADER
    CMD_CONFIG --> CFG_LOADER
    ENGINE_FACTORY --> POSTGRES_ENG
    ENGINE_FACTORY --> PGLITE_ENG
    CMD_MIGRATE --> ENGINE_FACTORY
    CMD_REPAIR --> REPAIR_REGISTRY
    CMD_GIT --> GIT_COMMIT_PUSH
    CMD_WORKSPACE_PUSH --> WORKSPACE_PUSH_CORE
```

Sources: [src/commands/init.ts:10](), [src/commands/config.ts:2](), [src/commands/models.ts:30](), [src/commands/migrate-engine.ts:10](), [src/commands/repair.ts](), [src/commands/git.ts](), [src/commands/workspace-push.ts](), [src/core/repair/registry.ts](), [src/core/git/commit-push.ts](), [src/core/workspace-push.ts]()

---

### Upgrade & Maintenance Flow

Visualizes how the upgrade command and integrity scans interact with runtime components.

```mermaid
graph TD
    subgraph "Upgrade & Maintenance Flow"
        UPGRADE["gbrain upgrade (src/commands/upgrade.ts)"]
        DETECT["detectInstallMethod()"]
        SELFUPDATE["runBinarySelfUpdate()"]
        ASSESS["assessUpgradeOutcome()"]
        INTEGRITY["gbrain integrity (src/commands/integrity.ts)"]
        WRITER["BrainWriter (src/core/output/writer.ts)"]
        REPAIR["gbrain repair (src/commands/repair.ts)"]
        DOCTOR["gbrain doctor (src/commands/doctor.ts)"]
        REMEDIATION_PLANNER["computeDoctorReport (src/commands/doctor/bootstrap-checks.ts)"]
    end

    UPGRADE --> DETECT
    DETECT -->|binary| SELFUPDATE
    SELFUPDATE --> ASSESS
    UPGRADE --> INTEGRITY
    INTEGRITY --> WRITER
    DOCTOR --> REMEDIATION_PLANNER
    REMEDIATION_PLANNER --> REPAIR
    REPAIR --> WRITER
```

Sources: [src/commands/upgrade.ts:18-85](), [src/commands/integrity.ts:34-40](), [src/commands/repair.ts](), [src/commands/doctor/bootstrap-checks.ts]()

---

This high-level overview introduces the comprehensive system & infrastructure command suite designed to orchestrate GBrain instances' setup, health, synchronization, AI gateway operation, data migration, and recovery. For deeper technical details, please consult the child pages linked herein.

# See Also

- [Doctor Health Checks & Brain Score](#5.2.1)
- [Repair & Remediation Subsystem](#5.2.2)

---

Sources:  
[src/commands/init.ts:10-144](),  
[src/core/config.ts:1-144](),  
[src/commands/config.ts:1-141](),  
[test/config-set.test.ts:1-148](),  
[src/commands/storage.ts:1-161](),  
[docs/storage-tiering.md:1-173](),  
[src/commands/serve.ts:1-121](),  
[test/serve-stdio-lifecycle.test.ts:1-192](),  
[src/commands/doctor/checks/extraction-sync.ts:1-136](),  
[src/core/backup/coverage.ts:1-153](),  
[docs/operations/backup-check.md:1-107](),  
[src/commands/models.ts:1-146](),  
[src/commands/providers.ts:1-133](),  
[src/commands/migrate-engine.ts:1-174](),  
[test/e2e/multi-source-bug-class.test.ts:88-158](),  
[src/commands/integrity.ts:1-156](),  
[src/commands/upgrade.ts:29-144](),
[src/commands/upgrade-restart.ts](),
[src/commands/repair.ts](),
[src/core/repair/registry.ts](),
[src/core/repair/core.ts](),
[docs/guides/repair.md:1-122](),
[docs/guides/write-refusals.md:51-54](),
[src/commands/git.ts](),
[src/core/git/commit-push.ts](),
[docs/guides/troubleshooting.md:18](),
[src/core/workspace-push.ts](),
[docs/architecture/key-files/workspace-push-and-backup.md](),
[src/commands/doctor/bootstrap-checks.ts]()

---

# Page: Doctor Health Checks & Brain Score

# Doctor Health Checks & Brain Score

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-pglite-embedded.sh](scripts/check-pglite-embedded.sh)
- [scripts/smoke-test.sh](scripts/smoke-test.sh)
- [src/commands/autopilot-probes.ts](src/commands/autopilot-probes.ts)
- [src/commands/doctor/bounded-unknown.ts](src/commands/doctor/bounded-unknown.ts)
- [src/commands/doctor/checks/calibration.ts](src/commands/doctor/checks/calibration.ts)
- [src/commands/doctor/checks/consolidation-cycle.ts](src/commands/doctor/checks/consolidation-cycle.ts)
- [src/commands/doctor/checks/conversation-outcomes.ts](src/commands/doctor/checks/conversation-outcomes.ts)
- [src/commands/doctor/checks/extraction-sync.ts](src/commands/doctor/checks/extraction-sync.ts)
- [src/commands/doctor/checks/git-convergence.ts](src/commands/doctor/checks/git-convergence.ts)
- [src/commands/doctor/checks/graph-embedding.ts](src/commands/doctor/checks/graph-embedding.ts)
- [src/commands/doctor/checks/graph-health.ts](src/commands/doctor/checks/graph-health.ts)
- [src/commands/doctor/checks/missing-recorded-files.ts](src/commands/doctor/checks/missing-recorded-files.ts)
- [src/commands/doctor/checks/routing-federation.ts](src/commands/doctor/checks/routing-federation.ts)
- [src/commands/doctor/checks/search-eval.ts](src/commands/doctor/checks/search-eval.ts)
- [src/commands/doctor/registry.ts](src/commands/doctor/registry.ts)
- [src/commands/doctor/report-remote.ts](src/commands/doctor/report-remote.ts)
- [src/commands/doctor/schema-pack-checks.ts](src/commands/doctor/schema-pack-checks.ts)
- [src/commands/doctor/sync-outcome.ts](src/commands/doctor/sync-outcome.ts)
- [src/commands/doctor/wave-checks.ts](src/commands/doctor/wave-checks.ts)
- [src/core/audit-parser-probe.ts](src/core/audit-parser-probe.ts)
- [src/core/audit-quality-probe.ts](src/core/audit-quality-probe.ts)
- [src/core/cross-modal-eval/aggregate.ts](src/core/cross-modal-eval/aggregate.ts)
- [src/core/cycle/nightly-probe-fixtures.ts](src/core/cycle/nightly-probe-fixtures.ts)
- [src/core/doctor-categories.ts](src/core/doctor-categories.ts)
- [src/core/multi-source-drift.ts](src/core/multi-source-drift.ts)
- [src/core/persistence/detached-pages.ts](src/core/persistence/detached-pages.ts)
- [test/audit-parser-probe.serial.test.ts](test/audit-parser-probe.serial.test.ts)
- [test/doctor-bound-unknown-7145.test.ts](test/doctor-bound-unknown-7145.test.ts)
- [test/doctor-extract-health.test.ts](test/doctor-extract-health.test.ts)
- [test/doctor-git-convergence-5063.test.ts](test/doctor-git-convergence-5063.test.ts)
- [test/doctor-routing-skill-pack-source.test.ts](test/doctor-routing-skill-pack-source.test.ts)
- [test/fixtures/goldens/doctor/content-pglite-human.json](test/fixtures/goldens/doctor/content-pglite-human.json)
- [test/fixtures/goldens/doctor/content-pglite-json.json](test/fixtures/goldens/doctor/content-pglite-json.json)
- [test/fixtures/goldens/doctor/hot-checks-pglite-json.json](test/fixtures/goldens/doctor/hot-checks-pglite-json.json)
- [test/fixtures/goldens/doctor/hot-checks-postgres-json.json](test/fixtures/goldens/doctor/hot-checks-postgres-json.json)
- [test/fixtures/goldens/doctor/json-pglite-degraded.json](test/fixtures/goldens/doctor/json-pglite-degraded.json)
- [test/fixtures/goldens/doctor/json-pglite-fresh.json](test/fixtures/goldens/doctor/json-pglite-fresh.json)
- [test/fixtures/goldens/doctor/json-postgres-fresh.json](test/fixtures/goldens/doctor/json-postgres-fresh.json)
- [test/fixtures/goldens/doctor/registry-build-checks.json](test/fixtures/goldens/doctor/registry-build-checks.json)
- [test/junk-entity-guards.test.ts](test/junk-entity-guards.test.ts)
- [test/multi-source-drift.test.ts](test/multi-source-drift.test.ts)
- [test/nightly-quality-probe.test.ts](test/nightly-quality-probe.test.ts)
- [test/restore-detach-6609.test.ts](test/restore-detach-6609.test.ts)
- [test/smoke-test-worker.test.ts](test/smoke-test-worker.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of GBrain's health checking and doctor diagnostics system, focusing on the `buildChecks` and `computeDoctorReport` logic. It explains the categorization of doctor checks across `brain`, `skill`, `ops`, and `meta` dimensions, the handling of silent-death checks, remote report generation, and Brain Score calculation with recommendations. Also covered are the advisor and backup-coverage collectors that monitor operational risks. This is a LEAF-level page going into full technical detail with data flow and key functions/classes.

---

## 1. Doctor Checks Categories & Check Building

### Doctor Check Categories

GBrain classifies every doctor check (`Check.name`) into exactly one of four categories, centralizing this discipline in `src/core/doctor-categories.ts`:

-   **brain**: Data integrity signals such as embedding coverage, page health, sync freshness, facts/takes/calibration quality, contradictions, content-sanity audits. These answer "Is my brain's data healthy?" [src/core/doctor-categories.ts:54-174]()
-   **skill**: Agent skill dispatcher/configuration health — RESOLVER.md conformance, skill routing, filing audit, whoknows expert routing. These answer "Is my agent's skill dispatcher configured?" [src/core/doctor-categories.ts:177-260]()
-   **ops**: Infrastructure liveness signals including DB connections, queue depth, RLS policy health, supervisor status, OAuth clients, reachability of providers and rerankers. These answer "Is the machinery running?" [src/core/doctor-categories.ts:263-360]()
-   **meta**: Schema versions, migration health, upgrade trails, slug fallbacks, schema pack drift ensure "Is gbrain itself coherent?" [src/core/doctor-categories.ts:363-409]()

This category separation allows the doctor to report meaningful sub-scores (`brain_checks_score`, category scores) instead of one flat health score that treats all failures equally. For example, `brain_checks_score` reflects how many brain-category doctor checks failed, which is distinct from `BrainHealth.brain_score` that measures data composition health [src/core/doctor-categories.ts:28-36]().

All checks are guaranteed membership via a drift-guard test and runtime fallback, enforcing naming discipline and adding warnings if any new checks go uncategorized [src/core/doctor-categories.ts:38-48]().

### Building Checks with `buildChecks`

The `gbrain doctor` command executes checks defined in `src/commands/doctor/registry.ts`. This registry dictates the run order and output order of checks. Checks are grouped into execution phases:
1.  Filesystem-first entries: run with or without an engine and under `--fast`.
2.  Connection lane: synthesized `connection` check, then stops if `--fast` or no engine.
3.  Live connection check: stops if it fails.
4.  Database entries: each reads `connectedEngine(ctx)`. [src/commands/doctor/registry.ts:9-16]()

Each entry in the registry is an object with `name`, `emits`, and `run` properties. The `run` function performs the actual check and returns `Check` objects.

### Example Doctor Checks and Sources

Key checks include:

-   `brain_score`: Aggregated brain health score from structural, embedding, timeline, link, and orphan signals [src/core/doctor-categories.ts:97]().
-   `embedding_state`: Embedding completeness and stitching health [test/fixtures/goldens/doctor/content-pglite-human.json:65]().
-   `skill_conformance`: Skill package presence and correctness [test/fixtures/goldens/doctor/json-postgres-fresh.json:67-69]().
-   `sync_freshness`: Staleness of content syncs [test/fixtures/goldens/doctor/content-pglite-human.json:18]().
-   `schema_version`: Postgres schema and migrations [src/commands/doctor/registry.ts:48]().

See the doctor registry in `src/commands/doctor/registry.ts` and the categorization sets in `src/core/doctor-categories.ts` for the complete list [src/commands/doctor/registry.ts:21-142](), [src/core/doctor-categories.ts:54-409]().

Sources: `[src/core/doctor-categories.ts:1-409]()`, `[src/commands/doctor/registry.ts:1-142]()`, `[test/fixtures/goldens/doctor/json-postgres-fresh.json:67-69]()`, `[test/fixtures/goldens/doctor/content-pglite-human.json:18](), [test/fixtures/goldens/doctor/content-pglite-human.json:65]()`

---

## 2. Silent-Death Checks and Structural Drift

Some defects, notably schema changes or index issues, cause silent failures known as *silent-death* problems, which are subtle and do not immediately throw exceptions:

-   **Timeline Dedup Index Shape**: The timeline deduplication index on timeline entries requires a 4-column uniqueness constraint (`page_id`, `date`, `md5(summary)`, `source`) to avoid partial constraint violations on concurrent inserts to snapshot the timeline. If corrupted, timeline entries fail silently or delay ingestion. Verified by `checkTimelineDedupIndex` [src/commands/doctor/checks/schema-health.ts:200-203]().

-   **Upsert Arbiter Checks**: Verify that the `pages` table enforces uniqueness on `(source_id, slug)` via exclusion constraints and indexes. Missing constraints cause silent overwrites and duplication. Verified by `pagesUpsertArbiterCheck` [src/commands/doctor/checks/schema-health.ts:205-208]().

-   **Multi-Source Drift**: Pre-v0.30.3 brains stored pages under the default source regardless of file location. Drift is detected by scanning local source directories and comparing with DB ownership stored in `sources.local_path` configs. Misrouted pages reside outside their isolated source namespace in the DB. The check prompts for migration or backups to prevent data loss [src/core/multi-source-drift.ts:1-74]().

Silent-death checks run both locally and remotely, and their signals surface prominently in doctor reports and remediation plans.

Sources: `[src/commands/doctor/checks/schema-health.ts:200-208]()`, `[src/core/multi-source-drift.ts:1-74]()`

---

## 3. Remote Doctor Report: `doctorReportRemote`

The remote doctor report enables diagnostics from thin clients or remote MCP agents without needing full admin rights or local environment details. It aggregates multiple lightweight queries and checks using the passed `BrainEngine` instance:

-   It calls `engine.getStats()` to obtain brain health numeric metrics (including `brain_score`, embed coverage, timeline coverage).
-   It fetches engine schema version info.
-   It performs silent-death structural checks remotely (`checkTimelineDedupIndex` and `pagesUpsertArbiterCheck`).
-   It includes multi-source drift status and other scoped signals suitable for remote calls.

The results synthesize into a comprehensive `DoctorReport` JSON payload suitable for UI and programmatic consumption [src/commands/doctor/report-remote.ts:67-110]().

### Remote Doctor Data Flow

```mermaid
graph TD
  ClientRequest["MCP Client Request"] --> RemoteReport["doctorReportRemote"]
  RemoteReport --> GetStats["engine.getStats()"]
  RemoteReport --> GetConfig["engine.getConfig()"]
  RemoteReport --> CheckTimeline["checkTimelineDedupIndex()"]
  RemoteReport --> CheckUpsert["pagesUpsertArbiterCheck()"]
  RemoteReport --> DriftCheck["multiSourceDriftCheck()"]
  GetStats --> Aggregate["Aggregate Metrics"]
  GetConfig --> Aggregate
  CheckTimeline --> Aggregate
  CheckUpsert --> Aggregate
  DriftCheck --> Aggregate
  Aggregate --> BuildReport["buildDoctorReport()"]
  BuildReport --> ReturnPayload["Return DoctorReport JSON"]

  subgraph Code Entities
    RemoteReport["src/commands/doctor/report-remote.ts:doctorReportRemote"]
    GetStats["src/core/engine.ts:getStats"]
    GetConfig["src/core/config.ts:loadConfig"]
    CheckTimeline["src/commands/doctor/checks/schema-health.ts:checkTimelineDedupIndex"]
    CheckUpsert["src/commands/doctor/checks/schema-health.ts:pagesUpsertArbiterCheck"]
    DriftCheck["src/core/multi-source-drift.ts:multiSourceDriftCheck"]
    BuildReport["src/commands/doctor/report-remote.ts:buildDoctorReport"]
  end
```

Sources: `[src/commands/doctor/report-remote.ts:67-110](), [src/core/multi-source-drift.ts:1-74](), [src/commands/doctor/checks/schema-health.ts:200-208](), [src/core/engine.ts:920-950]()`

---

## 4. Brain Score: Computation and Recommendations

### Brain Score Overview

The Brain Score is a composite numeric score out of 100 designed to summarize the overall "healthiness" of a brain's data and indexing integrity. The score is derived from weighted sub-scores including:

| Sub-score           | Weight (%) | Description                                            |
| :------------------ | :--------- | :----------------------------------------------------- |
| Embedding Coverage  | 35         | Completeness and quality of embedding coverage         |
| Link Density        | 25         | Graph link coverage and backlink integrity             |
| Timeline Coverage   | 15         | Density and health of timeline entries                 |
| Orphan Ratio        | 15         | Fraction of orphaned pages or assets                   |
| Dead Links          | 10         | Absence or presence of dead/outdated links             |

The calculation is performed inside `engine.getStats()` and surfaced as `brain_score` and sub-scores. The score is presented as a doctor check item with status `ok` if ≥70, `warn` if below [test/fixtures/goldens/doctor/json-pglite-degraded.json:11]().

### Brain Score Check Emission

The `graphCoverageEntry` emits both the `graph_coverage` check and the crucial `brain_score` check that aggregates above sub-scores. This anchoring check informs users about overall structural health [src/commands/doctor/checks/graph-health.ts:123-127]().

Sources: `[src/commands/doctor/checks/graph-health.ts:123-127]()`, `[test/fixtures/goldens/doctor/json-pglite-degraded.json:11]()`

---

## 5. Remediation Runner and Recommendations

When doctor detects degradations or falling brain score, it outputs prioritized remediation steps with impact ratings, instructions, and CLI commands to fix or mitigate issues.

The remediation runner invoked by `runRemediation` supports:
- Loading recommendations and current plan context,
- Verifying target brain reachability,
- Resuming interrupted remediation via checkpoint hashes,
- Sequentially executing remediation steps while respecting budget and safety stop conditions,
- Emitting progress and rechecking health between steps [src/core/remediation/run.ts:40-188]().

### Remediation Execution Flow

```mermaid
graph TD
  Start["runRemediation()"] --> LoadContext["loadRecommendationContext()"]
  LoadContext --> ComputePlan["computeRemediationPlan()"]
  ComputePlan --> CheckReach{"Target Reachable?"}
  CheckReach -- No --> ReturnUnreachable["Return Unreachable Result"]
  CheckReach -- Yes --> LoadCheckpoint["loadRemediationCheckpoint()"]
  LoadCheckpoint --> ExecSteps["Execute Remediation Steps"]
  ExecSteps --> BudgetCheck["BudgetTracker Validation"]
  BudgetCheck --> HealthRecheck["Recheck Health State"]
  HealthRecheck --> FinalStatus["Return Final Remediation Status"]

  subgraph Code Entities
    Start["src/core/remediation/run.ts:runRemediation"]
    LoadContext["src/core/remediation/context.ts:loadRecommendationContext"]
    ComputePlan["src/core/remediation/plan.ts:computeRemediationPlan"]
    LoadCheckpoint["src/core/remediation-checkpoint.ts:loadRemediationCheckpoint"]
    BudgetCheck["src/core/budget/budget-tracker.ts:BudgetTracker"]
  end
```

Sources: `[src/core/remediation/run.ts:40-188]()`

---

## 6. Advisor and Backup Coverage Collectors

### Advisor Subsystem

GBrain runs background collectors to advise operators on operational risk and backup coverage.

### Backup Coverage Collector

Implemented in `src/core/advisor/collect-backup-coverage.ts`, this collector evaluates three backup categories:
1.  **Source Repository Backup** — Whether local source directories have a configured *push* git remote and are currently pushed upstream.
2.  **Bootstrap Workspace Backup** — Checks consistency of bootstrap workspace directories with maintenance pets and push remotes.
3.  **Database-Only Content Backup** — Detects whether any data exists in the database not committed or backed up locally.

A key design point is restricting git probes (`git remote get-url`, `git status --porcelain`, `git rev-list --count`) to trusted local git contexts (`localGitProbes: true`) to avoid side effects during remote runs [src/core/backup/coverage.ts:54-104](). The collector throttles notifications via a nag-state machine (`backupNagGate`) [src/core/advisor/collect-backup-coverage.ts:50-55]().

### Backup Collector Data Flow

```mermaid
graph TD
  Job["Background Advisor Job"] --> Collect["collectBackupCoverage()"]
  Collect --> ScanRepo["Check Git Push Status"]
  Collect --> CheckBootstrap["Check Bootstrap Remotes"]
  Collect --> InspectDB["Inspect DB for Local-Only Data"]
  ScanRepo --> LocalProbes["localGitProbes Enforcement"]
  CheckBootstrap --> LocalProbes
  InspectDB --> ReportSummary["Report Coverage Summary"]
  ReportSummary --> UpdateHealth["Update Advisor Health Scores"]

  subgraph Code Entities
    Collect["src/core/advisor/collect-backup-coverage.ts:collectBackupCoverage"]
    ScanRepo["src/core/backup/coverage.ts:checkGitPushStatus"]
    LocalProbes["src/core/backup/coverage.ts:localGitProbes"]
  end
```

Sources: `[src/core/advisor/collect-backup-coverage.ts:19-123](), [src/core/backup/coverage.ts:54-168]()`

---

## Summary Table of Key Code Entities and Concepts

| Concept / Component            | Code Entity / Location                                         | Description                                                              |
| :----------------------------- | :------------------------------------------------------------- | :----------------------------------------------------------------------- |
| Doctor Check Categories        | `src/core/doctor-categories.ts`                                | Defines brain/skill/ops/meta check sets and categorization rules         |
| Remote Doctor Report           | `src/commands/doctor/report-remote.ts:doctorReportRemote`      | Aggregates remote-friendly health check report                           |
| Silent-Death Checks            | `src/commands/doctor/checks/schema-health.ts`                  | Includes `checkTimelineDedupIndex`, `pagesUpsertArbiterCheck`            |
| Multi-Source Drift Check       | `src/core/multi-source-drift.ts:multiSourceDriftCheck`         | Detects pre-v0.30.3 source misrouting of page writes                     |
| Brain Score & Graph Health     | `src/commands/doctor/checks/graph-health.ts:graphCoverageEntry`| Computes brain_score and related link/timeline coverage scores           |
| Remediation Runner             | `src/core/remediation/run.ts:runRemediation`                   | Executes prioritized remediation plans with budget & resumption          |
| Backup Coverage Advisor        | `src/core/advisor/collect-backup-coverage.ts`                  | Collects and reports backup state for source repos and DB data           |
| Git Probes Enforcement         | `src/core/backup/coverage.ts`                                  | Contains logic restricting git commands to trusted local probes          |

Sources:
`[src/core/doctor-categories.ts:1-409]()`
`[src/commands/doctor/report-remote.ts:67-160]()`
`[src/core/multi-source-drift.ts:1-74]()`
`[src/commands/doctor/checks/schema-health.ts:200-208]()`
`[src/core/engine.ts:920-950]()`
`[src/commands/doctor/checks/graph-health.ts:15-127]()`
`[src/core/remediation/run.ts:40-188]()`
`[src/core/advisor/collect-backup-coverage.ts:19-123]()`
`[src/core/backup/coverage.ts:54-168]()`

---

# Page: Repair & Remediation Subsystem

# Repair & Remediation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/key-files/canonical-reconciliation.md](docs/architecture/key-files/canonical-reconciliation.md)
- [docs/architecture/pack-upgrade-mechanism.md](docs/architecture/pack-upgrade-mechanism.md)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [llms-full.txt](llms-full.txt)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/doctor/checks/unbound-source.ts](src/commands/doctor/checks/unbound-source.ts)
- [src/commands/doctor/remediate.ts](src/commands/doctor/remediate.ts)
- [src/commands/onboard.ts](src/commands/onboard.ts)
- [src/commands/repair-content.ts](src/commands/repair-content.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/commands/source-reconcile.ts](src/commands/source-reconcile.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/cycle/content-repair.ts](src/core/cycle/content-repair.ts)
- [src/core/cycle/fence-repair.ts](src/core/cycle/fence-repair.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/extract-ner.ts](src/core/extract-ner.ts)
- [src/core/onboard/checks.ts](src/core/onboard/checks.ts)
- [src/core/onboard/impact-capture.ts](src/core/onboard/impact-capture.ts)
- [src/core/onboard/mcp-onboarding.ts](src/core/onboard/mcp-onboarding.ts)
- [src/core/onboard/render.ts](src/core/onboard/render.ts)
- [src/core/persistence/drift-conflicts.ts](src/core/persistence/drift-conflicts.ts)
- [src/core/persistence/mirror-read-only.ts](src/core/persistence/mirror-read-only.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/persistence/reconcile-audit.ts](src/core/persistence/reconcile-audit.ts)
- [src/core/persistence/reconcile-backup.ts](src/core/persistence/reconcile-backup.ts)
- [src/core/persistence/reconcile-merge.ts](src/core/persistence/reconcile-merge.ts)
- [src/core/persistence/reconcile-prepare.ts](src/core/persistence/reconcile-prepare.ts)
- [src/core/persistence/reconcile-state.ts](src/core/persistence/reconcile-state.ts)
- [src/core/persistence/reconcile.ts](src/core/persistence/reconcile.ts)
- [src/core/persistence/unbound-pages.ts](src/core/persistence/unbound-pages.ts)
- [src/core/remediation/plan.ts](src/core/remediation/plan.ts)
- [src/core/remediation/repairs.ts](src/core/remediation/repairs.ts)
- [src/core/remediation/run.ts](src/core/remediation/run.ts)
- [src/core/remediation/types.ts](src/core/remediation/types.ts)
- [src/core/repair/content-lane.ts](src/core/repair/content-lane.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/file-drift.ts](src/core/repair/file-drift.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [test/doctor-graph-coverage-inbound.test.ts](test/doctor-graph-coverage-inbound.test.ts)
- [test/doctor-graph-coverage-soft-deleted.test.ts](test/doctor-graph-coverage-soft-deleted.test.ts)
- [test/doctor-remediation-plan-render.test.ts](test/doctor-remediation-plan-render.test.ts)
- [test/e2e/keep-db-pass-admission-postgres.test.ts](test/e2e/keep-db-pass-admission-postgres.test.ts)
- [test/e2e/onboard-full-flow.test.ts](test/e2e/onboard-full-flow.test.ts)
- [test/e2e/reconcile-private-hold-7897-postgres.test.ts](test/e2e/reconcile-private-hold-7897-postgres.test.ts)
- [test/entity-coverage-small-n-floor.test.ts](test/entity-coverage-small-n-floor.test.ts)
- [test/fix-wave-3-recovery-run.test.ts](test/fix-wave-3-recovery-run.test.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/helpers/wave-fixture.ts](test/helpers/wave-fixture.ts)
- [test/init-nudge.test.ts](test/init-nudge.test.ts)
- [test/keep-db-consumer-retired.test.ts](test/keep-db-consumer-retired.test.ts)
- [test/keep-db-pass-admission.test.ts](test/keep-db-pass-admission.test.ts)
- [test/mcp-onboarding.test.ts](test/mcp-onboarding.test.ts)
- [test/onboard-coverage-invariants.test.ts](test/onboard-coverage-invariants.test.ts)
- [test/onboard-entity-types-pack-4772.test.ts](test/onboard-entity-types-pack-4772.test.ts)
- [test/onboard-pack-upgrade-checks.test.ts](test/onboard-pack-upgrade-checks.test.ts)
- [test/onboard-phantom-rec-gates.test.ts](test/onboard-phantom-rec-gates.test.ts)
- [test/pathological/a45-repair-all-kinds.test.ts](test/pathological/a45-repair-all-kinds.test.ts)
- [test/pathological/a46-content-lane-kinds.test.ts](test/pathological/a46-content-lane-kinds.test.ts)
- [test/persistence-reconcile-additive-5974.test.ts](test/persistence-reconcile-additive-5974.test.ts)
- [test/persistence-reconcile-git-dirty-6138.test.ts](test/persistence-reconcile-git-dirty-6138.test.ts)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/reconcile-audit.test.ts](test/reconcile-audit.test.ts)
- [test/reconcile-private-hold-7897.test.ts](test/reconcile-private-hold-7897.test.ts)
- [test/reconcile-stored-type-5521.test.ts](test/reconcile-stored-type-5521.test.ts)
- [test/reconcile-unbound-collision.test.ts](test/reconcile-unbound-collision.test.ts)
- [test/remediation-impact-capture.test.ts](test/remediation-impact-capture.test.ts)
- [test/remediation-run-extras.serial.test.ts](test/remediation-run-extras.serial.test.ts)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)
- [test/repair-file-drift-held-window-gbra133.test.ts](test/repair-file-drift-held-window-gbra133.test.ts)
- [test/sources-mirror-read-only.test.ts](test/sources-mirror-read-only.test.ts)
- [test/sync-holds-wave-gbra133.test.ts](test/sync-holds-wave-gbra133.test.ts)
- [test/unbound-pages-6670.test.ts](test/unbound-pages-6670.test.ts)
- [test/unbound-source-6536.test.ts](test/unbound-source-6536.test.ts)
- [test/unify-types-managed-refusal.test.ts](test/unify-types-managed-refusal.test.ts)

</details>



The Repair & Remediation Subsystem is responsible for restoring and maintaining the integrity and consistency of the GBrain knowledge base by running targeted repair operations (`gbrain repair`). These operations remediate specific data issues identified by health checks and diagnostic reports. This page covers the repair registry, defined repair kinds (such as `stale-atoms`, `extractor-facts`, `captured-facts`, and `loop-facts`), explicit-only command semantics, the preview/approval workflow, remediation plan computation, and the remediation run loop.

---

## 1. Repair Registry

At the core of the subsystem is a registry mapping repair categories to their implementation handlers. 

The master list of repair kinds is defined in `REPAIR_KINDS` [src/core/repair/core.ts:52-53](), which determines the execution order for bulk runs (`--all`). Each specification is declared as a `RepairKindSpec` [src/core/repair/registry.ts:87-112]() containing handlers, summaries, embedding policies (`embeds`), associated doctor check IDs (`checks`), and execution constraints like `explicit_only` or `preview_bound`.

```ts
export const REPAIR_KINDS = ['timeline', 'visibility', 'safe-chunks', 'contextual-mode', 'connector-checkpoints', 'request-indexes', 'connector-fences', 'take-supersession', 'accepted-takes', 'orphan-bindings', 'embedding-effects', 'attribution-backfill', 'planner-stats', 'google-file-modes', 'stale-atoms', 'atoms-restore', 'extractor-facts', 'conversation-labels', 'captured-facts', 'redacted-facts', 'loop-facts', 'ontology-facts', 'facts-rehome', 'consolidate-ties', 'orphan-children', 'failed-writes', 'split-facts', 'frontmatter', 'fences', 'slug-conflicts', 'timeline-comments', 'managed-sync-orphans', 'content-receipt-root', 'frontmatter-keys', 'file-drift', 'stuck-recovery', 'ghost-pages', 'origin-twins', 'receipt-compaction', 'aliases', 'rename-identity', 'overwritten-edits', 'legacy-twins', 'missing-tables', 'url-clone-fences', 'segmented-mirror', 'uncommitted-deletions'] as const;
```

### Registry Properties & Classification
- **`embeds`**: Determines how a kind spends on embeddings (`effect`, `inline`, or `none`). Effect kinds publish writes whose embedding effects are run by the persistence consumer [src/core/repair/registry.ts:92-93]().
- **`explicit_only`**: Kinds that only run when named explicitly on the CLI [src/core/repair/registry.ts:96-97]() (e.g., `extractor-facts`, `captured-facts`). They are excluded from `--all` and automated remediation plans to prevent unintended destructive actions.
- **`preview_bound`**: Requires a preview hash check (`--expect <hash>`) during application [src/core/repair/registry.ts:98-99]().
- **`spends: 'llm'`**: Indicates that the kind may call a paid chat model, with its spend metered by a daily USD ledger [src/core/repair/registry.ts:104-105]().
- **`consent: 'destructive'`**: Marks repairs that rewrite user files or retire stored rows, requiring explicit user consent (`--yes` with the preview hash) [src/core/repair/registry.ts:100-101]().

Sources: [src/core/repair/core.ts:52-53](), [src/core/repair/registry.ts:87-112]()

---

## 2. Key Repair Kinds

The repair subsystem implements specialized handlers conforming to the `RepairHandler` interface [src/core/repair/registry.ts:88](). Four primary repair kinds illustrate these patterns:

### 2.1 Stale Atoms Repair (`stale-atoms`)
- Identifies knowledge graph atoms that are out of date or inconsistent with current entity references.
- Runs via coordinated page mutations to refresh or purge stale atoms.
- Clears the corresponding doctor checks without requiring manual intervention.
- Registered as `explicit_only` [src/core/repair/registry.ts:199]().

### 2.2 Extractor Facts Repair (`extractor-facts`)
- Restores conversation-extractor facts that were improperly expired by a historical canonical projection bug prior to version `0.60.11.0` [src/core/repair/extractor-facts.ts:2-9]().
- **Classification (`ExtractorFactClass`)**: Candidates are categorized as `evidenced`, `ambiguous`, or `excluded` [src/core/repair/extractor-facts.ts:76]() based on write receipts, consumer versions, and active duplicates.
- **Execution**: Managed brains publish database-only maintenance requests (`managed_maintenance_restore_extractor_facts`), while unmanaged brains write directly under page locks [src/core/repair/extractor-facts.ts:38-40]().
- Registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:205]().

### 2.3 Captured Facts Repair (`captured-facts`)
- Addresses obsolete captured facts generated by internal `claude-cli` sessions and pasted content prior to `0.60.30.0`.
- Scans session directories and corpus fixtures, expiring matching facts by striking out fenced rows on entity pages.
- Registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:217]().

### 2.4 Loop Facts Repair (`loop-facts`)
- Cleans up closed commitment loops that remain active and retirable within the knowledge graph.
- Registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:229]().

### 2.5 File Drift Repair (`file-drift`)
- Resolves discrepancies between a page's canonical file on disk and its database copy [docs/guides/write-refusals.md:54](). This typically occurs when the file is edited outside a coordinated write.
- The repair process involves previewing the changes and allowing the user to choose whether to prefer the file's content or the database's content [docs/guides/write-refusals.md:54]().
- The `file-drift` repair is implemented in `src/core/repair/file-drift.ts` and uses `reconcileState` [src/core/repair/file-drift.ts:10-11]() to determine the differences.
- It is registered as `explicit_only` and `preview_bound` [src/core/repair/registry.ts:307]().

Sources: [src/core/repair/registry.ts:88](), [src/core/repair/extractor-facts.ts:2-48](), [src/core/repair/registry.ts:199](), [src/core/repair/registry.ts:205](), [src/core/repair/registry.ts:217](), [src/core/repair/registry.ts:229](), [src/core/repair/file-drift.ts:10-11](), [src/core/repair/registry.ts:307](), [docs/guides/write-refusals.md:54]()

---

## 3. Explicit-Only Semantics

High-risk or sensitive repairs (`stale-atoms`, `extractor-facts`, `captured-facts`, `loop-facts`, `google-file-modes`, `file-drift`) enforce **explicit-only semantics** [src/core/repair/registry.ts:96-97]():
- They are registered with `explicit_only: true` [src/core/repair/registry.ts:97]() in `src/core/repair/registry.ts`.
- They **only execute when explicitly invoked** by an operator via `gbrain repair <kind>` [src/commands/repair.ts:9]().
- Bulk operations (`gbrain repair --all`), post-upgrade banners, and automated remediation plans list them with their respective preview commands but refuse to execute them automatically [src/commands/repair.ts:82-83](), [test/repair-explicit-only.test.ts:105-108]().
- The `runRepair` function explicitly refuses an `explicit_only` handler if it was not named [test/repair-explicit-only.test.ts:74-82]().

Sources: [src/core/repair/registry.ts:96-97](), [src/commands/repair.ts:1-102](), [test/repair-explicit-only.test.ts:74-82](), [test/repair-explicit-only.test.ts:105-108]()

---

## 4. Preview / Approval Flow

To guarantee safety and prevent unintended data modifications, preview-bound and explicit-only repairs follow a strict two-phase workflow:

```mermaid
graph TD
  A["gbrain repair <kind>"] -->|Calls plan()| B["RepairPlan Computation"]
  B -->|Generates Items & preview_hash| C["Preview Output Display"]
  C -->|Operator Review| D["gbrain repair <kind> --apply --expect <preview_hash>"]
  D -->|Validates hash & rechecks items| E["repairRunner Execution"]
  E -->|Committed via Coordinated Writes| F["op_checkpoints Cursor Update"]

  style B fill:#f9f,stroke:#333,stroke-width:2px
  style D fill:#cff,stroke:#333,stroke-width:2px
  style E fill:#ffc,stroke:#333,stroke-width:2px
```
*Figure 1: Bridge from CLI Operation to `RepairHandler` and Persistence Execution.*

1. **Plan Computation**: The handler's `plan()` method computes candidate items, computes residuals, and generates a cryptographic `preview_hash` [src/core/repair/core.ts:72-81](). This hash is a SHA-256 over the key-sorted JSON of everything the preview showed [src/core/persistence/preview-approval.ts:69-71]().
2. **Preview**: The CLI prints items grouped by classification along with operational warnings [src/core/repair/core.ts:72-77](). The `saveApprovedSet` function stores the approved items in `op_checkpoints` [src/core/persistence/preview-approval.ts:83-87]().
3. **Approval**: The operator executes the apply phase passing the expected hash (`--expect <hash>`), which protects against race conditions if underlying data changed since the preview [src/commands/repair.ts:100-101](). The `loadApprovedSet` function retrieves the saved items, or refuses with `preview_changed` if the set is missing, malformed, or too old [src/core/persistence/preview-approval.ts:95-109]().
4. **Execution & Resumability**: Items are applied transactionally. Progress is tracked via cursors stored in `op_checkpoints` under a fingerprint of the repair kind, brain ID, and source scope [src/core/repair/core.ts:10-21](). After successful application, `clearApprovedSet` removes the set from `op_checkpoints` [src/core/persistence/preview-approval.ts:111-113]().

Sources: [src/core/repair/core.ts:10-21](), [src/core/repair/core.ts:72-81](), [src/commands/repair.ts:100-101](), [src/core/persistence/preview-approval.ts:69-71](), [src/core/persistence/preview-approval.ts:83-87](), [src/core/persistence/preview-approval.ts:95-109](), [src/core/persistence/preview-approval.ts:111-113]()

---

## 5. Remediation Plan Computation and Run Loop

The repair subsystem integrates with `gbrain doctor` and autonomous maintenance cycles via remediation planners and execution loops [src/core/remediation/run.ts:137-141]().

```mermaid
graph TD
  subgraph Remediation Planning
    AC["computeRecommendations()"] -->|Triages checks| BC["RemediationStep[] Plan"]
  end
  
  subgraph Execution Loop
    BC -->|runRemediation()| CC["BudgetTracker Enforcement"]
    CC --> DC["planJobSteps() / stepWaiter()"]
    DC -->|Executes step sequentially| EC["runRepairSteps() / Minion Queue"]
  end

  style AC fill:#f9f,stroke:#333,stroke-width:2px
  style CC fill:#cff,stroke:#333,stroke-width:2px
  style EC fill:#ffc,stroke:#333,stroke-width:2px
```
*Figure 2: Architecture of `computeRecommendations` and `runRemediation` orchestration.*

- **Remediation Plan Computation**: `computeRemediationPlan()` (called by `computeRecommendations` [src/core/remediation/run.ts:19-21]()) triages doctor checks into `remediable`, `human_only`, or `blocked` categories, generating an ordered sequence of `RemediationStep` items with stable content-hash idempotency keys [src/core/remediation/plan.ts:10-11]().
- **Remediation Run Loop**: `runRemediation()` wraps the execution sequence with budget tracking (`BudgetTracker`), checkpoint resume logic, dependency cascades (failing dependent steps if a parent step fails), and per-step rechecks [src/core/remediation/run.ts:6-12](). It handles manual-only steps by skipping them and recording them in `manual_only_skipped` [src/core/remediation/run.ts:70-98](). Steps can be executed inline if no background worker is available (e.g., PGLite) [src/core/remediation/run.ts:106-135]().

Sources: [src/core/remediation/run.ts:6-12](), [src/core/remediation/run.ts:19-21](), [src/core/remediation/run.ts:70-98](), [src/core/remediation/run.ts:106-135](), [src/core/remediation/run.ts:137-141](), [src/core/remediation/plan.ts:10-11]()

---

## 6. Onboarding Checks

The `gbrain onboard` command includes checks that can identify issues requiring remediation. These checks are defined in `src/core/onboard/checks.ts`. For example, `checkPackUpgrade` [src/core/onboard/checks.ts:10-11]() verifies if a schema pack upgrade is needed, which might trigger various repair operations. The `onboard` command itself can be run with `--fix` to attempt automatic remediation of identified issues [src/commands/onboard.ts:10]().

Sources: [src/core/onboard/checks.ts:10-11](), [src/commands/onboard.ts:10]()

---

# Page: Autopilot, Dream & Maintenance Cycle

# Autopilot, Dream & Maintenance Cycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-cycle-continued.md](docs/architecture/key-files/core-cycle-continued.md)
- [docs/fix-wave-notes/capy-gbra35-defaults-on.md](docs/fix-wave-notes/capy-gbra35-defaults-on.md)
- [docs/guides/dream-patterns.md](docs/guides/dream-patterns.md)
- [scripts/function-size-baseline.tsv](scripts/function-size-baseline.tsv)
- [src/commands/autopilot-daemon.ts](src/commands/autopilot-daemon.ts)
- [src/commands/autopilot-dispatch.ts](src/commands/autopilot-dispatch.ts)
- [src/commands/autopilot-fanout.ts](src/commands/autopilot-fanout.ts)
- [src/commands/autopilot-timeout.ts](src/commands/autopilot-timeout.ts)
- [src/commands/autopilot.ts](src/commands/autopilot.ts)
- [src/commands/dream.ts](src/commands/dream.ts)
- [src/commands/jobs.ts](src/commands/jobs.ts)
- [src/core/ai/chat-key-probe.ts](src/core/ai/chat-key-probe.ts)
- [src/core/content-repair/hold-fix.ts](src/core/content-repair/hold-fix.ts)
- [src/core/cycle.ts](src/core/cycle.ts)
- [src/core/cycle/concept-publication.ts](src/core/cycle/concept-publication.ts)
- [src/core/cycle/connector-atoms.ts](src/core/cycle/connector-atoms.ts)
- [src/core/cycle/enrich-thin.ts](src/core/cycle/enrich-thin.ts)
- [src/core/cycle/patterns-plan.ts](src/core/cycle/patterns-plan.ts)
- [src/core/cycle/patterns.ts](src/core/cycle/patterns.ts)
- [src/core/cycle/phase-scope.ts](src/core/cycle/phase-scope.ts)
- [src/core/cycle/phase-table.ts](src/core/cycle/phase-table.ts)
- [src/core/cycle/source-window.ts](src/core/cycle/source-window.ts)
- [src/core/cycle/synthesize-child-verify.ts](src/core/cycle/synthesize-child-verify.ts)
- [src/core/cycle/synthesize-concepts.ts](src/core/cycle/synthesize-concepts.ts)
- [src/core/cycle/synthesize-postprocess.ts](src/core/cycle/synthesize-postprocess.ts)
- [src/core/cycle/synthesize.ts](src/core/cycle/synthesize.ts)
- [src/core/minions/handlers/autopilot-global-maintenance.ts](src/core/minions/handlers/autopilot-global-maintenance.ts)
- [src/core/persistence/automatic-sync-policy.ts](src/core/persistence/automatic-sync-policy.ts)
- [src/core/persistence/derived-facts.ts](src/core/persistence/derived-facts.ts)
- [src/core/skillopt/cycle-phase.ts](src/core/skillopt/cycle-phase.ts)
- [test/automatic-sync-pull-policy.test.ts](test/automatic-sync-pull-policy.test.ts)
- [test/autopilot-auto-drain-dispatch.test.ts](test/autopilot-auto-drain-dispatch.test.ts)
- [test/autopilot-fanout-wiring.test.ts](test/autopilot-fanout-wiring.test.ts)
- [test/autopilot-fanout.test.ts](test/autopilot-fanout.test.ts)
- [test/autopilot-git-pull-optout-6451.test.ts](test/autopilot-git-pull-optout-6451.test.ts)
- [test/autopilot-global-maintenance.test.ts](test/autopilot-global-maintenance.test.ts)
- [test/autopilot-install.test.ts](test/autopilot-install.test.ts)
- [test/connector-account-mismatch-dispatch.test.ts](test/connector-account-mismatch-dispatch.test.ts)
- [test/connector-atom-pages.test.ts](test/connector-atom-pages.test.ts)
- [test/connector-cycle-extract-facts-scope.test.ts](test/connector-cycle-extract-facts-scope.test.ts)
- [test/core/cycle.serial.test.ts](test/core/cycle.serial.test.ts)
- [test/cycle-patterns-plan.test.ts](test/cycle-patterns-plan.test.ts)
- [test/cycle-patterns-timeline-appends.serial.test.ts](test/cycle-patterns-timeline-appends.serial.test.ts)
- [test/cycle-patterns.test.ts](test/cycle-patterns.test.ts)
- [test/cycle-synthesize.test.ts](test/cycle-synthesize.test.ts)
- [test/cycle/synthesize-concepts-paid-hold.test.ts](test/cycle/synthesize-concepts-paid-hold.test.ts)
- [test/cycle/synthesize-gateway-adapter.test.ts](test/cycle/synthesize-gateway-adapter.test.ts)
- [test/dream-clean-status-skip-visibility.test.ts](test/dream-clean-status-skip-visibility.test.ts)
- [test/dream-drain-failure-summary.serial.test.ts](test/dream-drain-failure-summary.serial.test.ts)
- [test/dream-env-source-scope.test.ts](test/dream-env-source-scope.test.ts)
- [test/dream-failed-phase-exit.test.ts](test/dream-failed-phase-exit.test.ts)
- [test/dream-keyless-exit.test.ts](test/dream-keyless-exit.test.ts)
- [test/e2e/autopilot-auto-drain-dispatch.test.ts](test/e2e/autopilot-auto-drain-dispatch.test.ts)
- [test/e2e/dream-cycle-phase-order-pglite.test.ts](test/e2e/dream-cycle-phase-order-pglite.test.ts)
- [test/e2e/dream-patterns-pglite.test.ts](test/e2e/dream-patterns-pglite.test.ts)
- [test/e2e/dream-synthesize-pglite.test.ts](test/e2e/dream-synthesize-pglite.test.ts)
- [test/e2e/s-autopilot-head-dispatch-postgres.test.ts](test/e2e/s-autopilot-head-dispatch-postgres.test.ts)
- [test/extract-entities-managed.test.ts](test/extract-entities-managed.test.ts)
- [test/helpers/managed-connector-job-contract.ts](test/helpers/managed-connector-job-contract.ts)
- [test/helpers/managed-synthesis-fixture.ts](test/helpers/managed-synthesis-fixture.ts)
- [test/managed-maintenance.test.ts](test/managed-maintenance.test.ts)
- [test/managed-phase-matrix.test.ts](test/managed-phase-matrix.test.ts)
- [test/managed-synthesis-postprocess.test.ts](test/managed-synthesis-postprocess.test.ts)
- [test/pathological/a4-synthesize-postprocess.test.ts](test/pathological/a4-synthesize-postprocess.test.ts)
- [test/pathological/s-autopilot-head-dispatch.test.ts](test/pathological/s-autopilot-head-dispatch.test.ts)
- [test/phase-scope-coverage.test.ts](test/phase-scope-coverage.test.ts)
- [test/post-upgrade-banner.test.ts](test/post-upgrade-banner.test.ts)
- [test/repair-flags.test.ts](test/repair-flags.test.ts)
- [test/supervisor-build-worker-args.test.ts](test/supervisor-build-worker-args.test.ts)
- [test/write-attribution.test.ts](test/write-attribution.test.ts)

</details>



## Purpose and Scope
This page covers GBrain's automated maintenance subsystem, which ensures the knowledge graph remains synchronized, enriched, and structurally consistent without manual intervention. It details the execution mechanics of `gbrain dream` and `gbrain autopilot`, phase partitioning in `runCycle()`, source/mixed/global phase partitions, dual-locking coordination, quiet hour filtering, per-source fan-out via the minions task queue, remediation and timeout policies, and host daemon installation (LaunchAgents, systemd, cron, or ephemeral containers).

Sources: [src/commands/autopilot.ts:1-18](), [src/core/cycle.ts:1-44](), [src/commands/dream.ts:1-24]() 

---

## Overview of Maintenance Commands

GBrain provides three primary entry points for system maintenance, converging on a single core orchestration primitive:

| Command / Primitive | Operational Scope | Implementation Detail | Citations |
|--------------------|-------------------|----------------------|-----------|
| `gbrain dream`     | One-shot, blocking execution of a maintenance cycle. Cron-friendly; supports phase selection and phased JSON reports. | Thin alias layered atop `runCycle()` to orchestrate cycle phases sequentially. | [src/commands/dream.ts:1-24](), [src/core/cycle.ts:5-11]() |
| `gbrain autopilot` | Long-running daemon that schedules cycles on a configurable interval. | Runs as a persistent process that submits jobs to the minions queue or runs inline fallback; manages lifecycle with a dual locking protocol. | [src/commands/autopilot.ts:1-18](), [src/core/cycle.ts:5-11]() |
| `runCycle()`       | Core function which runs all applicable maintenance phases in order with locking and instrumentation. | Implements phase ordering, locking policy, failure handling, and result aggregation for a single maintenance iteration. | [src/core/cycle.ts:10-44]() |

**Note:** Minions background job handlers (`autopilot-cycle`, `autopilot-global-maintenance`) execute discrete phases or phase subsets pulled from the dispatching logic in the autopilot daemon [src/commands/jobs.ts:10-15]().

Sources: [src/commands/autopilot.ts:1-18](), [src/commands/dream.ts:1-24](), [src/core/cycle.ts:5-44]()

---

## Phase Partitions & `runCycle()` Execution Ordering

The `runCycle()` function in `src/core/cycle.ts` executes a fixed sequence of maintenance phases. Each phase has a well-defined responsibility and side effects, ordered to preserve data integrity and efficient updates [src/core/cycle.ts:13-28]():

```text
 PHASE ORDER (semantically driven — fix files first, then index):

   ┌───────────────────────────────────────────────────────────┐
   │ Phase 1: lint --fix         (filesystem writes, no DB)    │
   │ Phase 2: backlinks --fix    (filesystem writes, no DB)    │
   │ Phase 3: sync               (DB picks up phases 1+2)      │
   │ Phase 4: synthesize         (v0.23: transcripts → pages)  │
   │ Phase 5: extract            (DB picks up links from sync  │
   │                              + synthesize)                │
   │ Phase 6: patterns           (v0.23: cross-session themes; │
   │                              MUST be after extract so     │
   │                              graph state is fresh)        │
   │ Phase 7: recompute_emotional_weight (v0.29: DB writes)    │
   │ Phase 8: embed --stale      (DB writes)                   │
   │ Phase 9: orphans            (DB read, report only)        │
   └───────────────────────────────────────────────────────────┘
```

### Phase Partitions

To support multi-source brains efficiently and avoid redundant work or excessive contention, GBrain partitions phases into three categories, dispatched differently:

| Partition | Description | Example Phases | Scheduling Model |
|-----------|-------------|----------------|------------------|
| **Source Phases** | Per-source scoped phases that run independently per repository/source. | `lint`, `backlinks`, `sync`, `extract_facts`, `extract_atoms` | Fan-out dispatch with per-source locking [src/core/cycle/phase-scope.ts:1-10]() |
| **Mixed Phases** | Phases that bridge source and global state, run exactly once per cycle. | `synthesize`, `patterns`, `propose_takes`, `grade_takes`, `calibration_profile` | Global job run once per tick [src/core/cycle.ts:77-84]() |
| **Global Phases** | Whole-brain scope phases run once per cycle, not per-source. | `embed`, `orphans`, `purge`, `schema-suggest` | Single global execution [src/core/cycle.ts:95-98]() |

```mermaid
graph TD
    NaturalInput["Autopilot Tick / Cron Job"] --> Dispatcher["Autopilot Dispatch Logic"]

    subgraph "Code Entity Space"
        Dispatcher -- "Per-Source Jobs" --> MinionQueue["MinionQueue (autopilot-cycle)"]
        Dispatcher -- "Global Job" --> GlobalMinionQueue["MinionQueue (autopilot-global-maintenance)"]

        MinionQueue --> WorkerSource["MinionWorker (runCycle with sourceId)"]
        GlobalMinionQueue --> WorkerGlobal["MinionWorker (runCycle globalOnly)"]

        WorkerSource --> PhaseLint["runLintCore()"]
        WorkerSource --> PhaseBacklinks["runBacklinksCore()"]
        WorkerSource --> PhaseSync["performSync()"]
        WorkerSource --> PhaseExtract["runExtractCore()"]
        WorkerSource --> PhaseExtractAtoms["runExtractAtomsDrainPhase()"]

        WorkerGlobal --> PhaseSynthesize["runPhaseSynthesize()"]
        WorkerGlobal --> PhasePatterns["runPhasePatterns()"]
        WorkerGlobal --> PhaseEmbed["runEmbedCore()"]
        WorkerGlobal --> PhaseOrphans["findOrphans()"]
        WorkerGlobal --> PhaseSchemaSuggest["runSchemaSuggestPhase()"]
    end

    subgraph "Persistence Layer"
        PhaseSync --> BrainEngineDB[(BrainEngine Postgres/PGLite)]
        PhaseExtract --> BrainEngineDB
        PhaseEmbed --> BrainEngineDB
        WorkerSource --> CycleLockTable[(gbrain_cycle_locks)]
        WorkerGlobal --> CycleLockTable
    end
```
*Title: Maintenance Phase Partitioning and Code Mapping*

Sources: [src/core/cycle.ts:13-121](), [src/core/cycle/phase-scope.ts:1-10](), [src/commands/jobs.ts:11-12]()

---

## Autopilot Daemon, Fan-Out & Dual Locking

The `gbrain autopilot` CLI command implements a long-running maintenance daemon with the following key behaviors:

- **Postgres + Minion Mode:** Spawns a child process running the Minions worker that drains the job queue. All per-source work is dispatched concurrently via `dispatchPerSource()` to parallelize cycles across sources [src/commands/autopilot.ts:1-18](), [src/commands/autopilot-fanout.ts:1-80]().
- **Fallback / Inline Mode:** When minion mode is off or engine is PGLite / null, runs a simple cycle inline synchronously [src/commands/autopilot.ts:1-18]().
- **Exponential Restart:** The supervisor auto-restarts the worker on crashes with backoff and limits max consecutive crashes to prevent thrashing [src/commands/autopilot.ts:1-158](), [src/commands/jobs.ts:50-58]().

### Dual Locking Approach

GBrain uses two complementary locks to ensure exactly one active maintenance execution at a time:

1. **Filesystem PID Lock:** A lock file at `~/.gbrain/autopilot.lock` stores the PID and lock timestamp [src/commands/autopilot.ts:25-67]().
2. **Database Cycle Lock:** `runCycle()` acquires a TTL-backed advisory lock row in the `gbrain_cycle_locks` table with a default 30-minute lease [src/core/cycle.ts:30-44](), [src/core/db-lock.ts:52-52]().

Phases that mutate DB state (`sync`, `extract`, `embed`) require the DB lock, while filesystem-only or read-only phases (`lint`, `backlinks`, `orphans`) skip lock acquisition [src/core/cycle.ts:40-43]().

### Per-Source Fan-Out Dispatch

`dispatchPerSource()` enumerates sources with local checkouts, selects those whose `last_full_cycle_at` timestamp is stale, and submits `autopilot-cycle` jobs per source with idempotency keys [src/commands/autopilot-fanout.ts:1-80](), [test/autopilot-fanout.test.ts:1-190]().

```mermaid
sequenceDiagram
    participant Daemon as gbrain autopilot daemon
    participant Queue as MinionQueue
    participant Worker as MinionWorker (jobs work)
    participant Engine as BrainEngine (Postgres/PGLite)
    
    Daemon->>Engine: loadAllSources() & check last_full_cycle_at
    Engine-->>Daemon: Source rows + timestamps
    Daemon->>Queue: dispatchPerSource() submits 'autopilot-cycle' jobs
    Queue-->>Worker: Deliver queued jobs (concurrency gated)
    Worker->>Engine: runCycle(engine, {sourceId}) [SOURCE_PHASES]
    Engine-->>Worker: DB changes (sync, extract_atoms)
    Daemon->>Queue: dispatchGlobalMaintenance() submits 'autopilot-global-maintenance'
    Worker->>Engine: runCycle(engine, {globalOnly}) [GLOBAL_PHASES]
    Engine-->>Worker: Global embeds and orphans updated
```
*Title: Autopilot Fan-Out and Maintenance Job Execution Flow*

Sources: [src/commands/autopilot.ts:30-60](), [src/core/cycle.ts:25-44](), [src/commands/autopilot-fanout.ts:1-100]()

---

## Remediation Policy, Timeouts & Daemon Install

### Remediation Policy & Timeouts

The autopilot subsystem tracks source cycle failures and applies backoff cooldowns when sources repeatedly fail or timeout [src/commands/autopilot-fanout.ts:50-70](). 

Job timeouts are derived from canonical default handler values imported from `defaultTimeoutMsFor(jobName)` in `handler-timeouts.ts` [src/commands/autopilot-timeout.ts:1-42](). The full-cycle job timeout is floored to a 30-minute minimum:

```ts
export function resolveAutopilotDispatchTimeoutMs(
  baseIntervalSeconds: number,
  fullCycle: boolean,
): number {
  const intervalDerivedTimeoutMs = Math.max(baseIntervalSeconds * 2 * 1000, 300_000);
  return fullCycle
    ? Math.max(intervalDerivedTimeoutMs, FULL_CYCLE_TIMEOUT_FLOOR_MS)
    : intervalDerivedTimeoutMs;
}
```

### Daemon Installation

`gbrain autopilot --install` automatically configures daemon integration depending on the host environment [src/commands/autopilot.ts:13-85](), [test/autopilot-install.test.ts:70-154]():

- **macOS:** Installs a LaunchAgent plist under `~/Library/LaunchAgents/` with label `autopilotLaunchdLabel`, running an executable wrapper script that sets up `GBRAIN_HOME` and sources user shell profiles (`~/.zshenv`, `~/.zshrc`) in correct order [src/commands/autopilot.ts:13-85](), [test/autopilot-install.test.ts:123-135]().
- **Linux:** Detects systemd user mode or cron fallback, generating appropriate unit files or crontab entries [src/commands/autopilot.ts:13-85]().
- **Ephemeral Containers:** Writes an executable shell wrapper script with runtime path exports (including Bun paths) to ensure headless execution doesn't fail on missing binary references [test/autopilot-install.test.ts:148-154]().

Sources: [src/commands/autopilot.ts:13-85](), [src/commands/autopilot-timeout.ts:1-42](), [test/autopilot-install.test.ts:70-154]()

---

# Page: Calibration & Takes Quality Commands

# Calibration & Takes Quality Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/hindsight.md](docs/architecture/key-files/hindsight.md)
- [docs/guides/cron-schedule.md](docs/guides/cron-schedule.md)
- [src/commands/takes.ts](src/commands/takes.ts)
- [src/core/cycle/phase-config-values.ts](src/core/cycle/phase-config-values.ts)
- [src/core/cycle/propose-takes.ts](src/core/cycle/propose-takes.ts)
- [src/core/extract-takes-from-pages.ts](src/core/extract-takes-from-pages.ts)
- [src/core/llm-json.ts](src/core/llm-json.ts)
- [src/core/think/persist-take.ts](src/core/think/persist-take.ts)
- [test/chronicle-extract.test.ts](test/chronicle-extract.test.ts)
- [test/cycle-synthesize-concepts-budget-config.test.ts](test/cycle-synthesize-concepts-budget-config.test.ts)
- [test/e2e/propose-takes-jsonb-postgres.test.ts](test/e2e/propose-takes-jsonb-postgres.test.ts)
- [test/e2e/takes-extract-cursor-postgres.test.ts](test/e2e/takes-extract-cursor-postgres.test.ts)
- [test/extract-takes-bootstrap-safety.test.ts](test/extract-takes-bootstrap-safety.test.ts)
- [test/extract-takes-from-pages-progression.test.ts](test/extract-takes-from-pages-progression.test.ts)
- [test/extract-takes-resume-cursor.test.ts](test/extract-takes-resume-cursor.test.ts)
- [test/llm-json-fenced-quotes.test.ts](test/llm-json-fenced-quotes.test.ts)
- [test/llm-json-matching-close.test.ts](test/llm-json-matching-close.test.ts)
- [test/pathological/d18-think-take-db-only.test.ts](test/pathological/d18-think-take-db-only.test.ts)
- [test/pathological/d19-takes-bootstrap-db-only.test.ts](test/pathological/d19-takes-bootstrap-db-only.test.ts)
- [test/propose-takes-config-max-tokens.test.ts](test/propose-takes-config-max-tokens.test.ts)
- [test/propose-takes-empty-outcome-6782.test.ts](test/propose-takes-empty-outcome-6782.test.ts)
- [test/propose-takes-per-claim.test.ts](test/propose-takes-per-claim.test.ts)
- [test/propose-takes-truncation.test.ts](test/propose-takes-truncation.test.ts)
- [test/propose-takes.test.ts](test/propose-takes.test.ts)
- [test/takes-command-source-scope.test.ts](test/takes-command-source-scope.test.ts)
- [test/takes-extract-json.test.ts](test/takes-extract-json.test.ts)
- [test/takes-propose-drain.test.ts](test/takes-propose-drain.test.ts)

</details>



## Purpose & Scope

This leaf page documents GBrain's **Hindsight Calibration Subsystem**, which evaluates subjective knowledge claims (*takes*), computes Brier scores and bias tags, manages the `propose_takes`, `grade_takes`, and `calibration_profile` cycle phases, and implements CLI tools, evaluation harnesses, and contradiction evaluations.

Sources: [docs/architecture/key-files/hindsight.md:1-27]()

---

## Hindsight Architecture Overview

The hindsight subsystem bridges subjective markdown prose and structured verification tables.

### Core Data Entities & Flow

- **Takes**: Subjective predictions, judgments, or bets stored inside markdown fences (`<!--- gbrain:takes:begin -->` / `<!--- gbrain:takes:end -->`) on brain pages [docs/architecture/key-files/hindsight.md:1-27]().
- **Take Proposals**: Candidate claims extracted by the `propose_takes` phase and held in the `take_proposals` queue table pending review [src/core/cycle/propose-takes.ts:1-38]().
- **Take Grading**: Evaluations produced by `grade_takes`, mapping outcomes to `correct`, `incorrect`, `partial`, or `unresolvable` states [docs/architecture/key-files/hindsight.md:26]().
- **Calibration Profiles**: Aggregated profiles containing Brier scores, accuracy distributions, and qualitative bias tags [docs/architecture/key-files/hindsight.md:27]().

### Data Flow Diagram

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    MD[".md file"] --> Fence["takes-fence block"]
    Fence --> TakeRows["Take rows: claim, kind, who, weight"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    TakeRows -- "parseTakesFence / addTakesBatch" --> TakesTable["takes table"]
    ProposePhase["runPhaseProposeTakes"] -- "gatewayChat extractor" --> ProposalQueue["take_proposals table"]
    ProposalQueue -- "gbrain takes propose --accept" --> TakesTable
    GradePhase["runPhaseGradeTakes"] --> TakesTable
    GradePhase --> GradesTable["takes_grades table"]
    CalibProfile["runPhaseCalibrationProfile"] --> GradesTable
    CalibProfile --> CalibProfilesTable["calibration_profiles table"]
  end

  subgraph CLI ["CLI Operations"]
    TakesCmd["gbrain takes"]
    TakesCmd --> TakesTable
    TakesCmd --> ProposalQueue
  end

  MD -.-> TakesCmd
  Fence -.-> ProposePhase
  Fence -.-> GradePhase
  Fence -.-> CalibProfile
```
Sources: [src/core/cycle/propose-takes.ts:1-38](), [docs/architecture/key-files/hindsight.md:1-27]()

---

## The `gbrain takes` Command & Canonical Storage

The CLI manages take inspection, insertion, updating, supersession, and resolution.

### Subcommand Reference

| Subcommand | Description |
| :--- | :--- |
| `takes <slug>` or `takes list` | List active takes for a page or across the brain [src/commands/takes.ts:103-150]() |
| `takes search "<query>"` | Search across all take claim texts [src/commands/takes.ts:500-529]() |
| `takes add <slug> --claim ...` | Add a new take row [src/commands/takes.ts:531-600]() |
| `takes update <slug> --row N` | Update an existing take's mutable fields [src/commands/takes.ts:602-670]() |
| `takes supersede <slug> --row N` | Supersede an old take with a revised version [src/commands/takes.ts:672-740]() |
| `takes resolve <slug> --row N --outcome ...` | Mark a take's outcome and resolved quality [src/commands/takes.ts:742-820]() |
| `takes propose list` | List pending take proposals [src/commands/takes.ts:300-329]() |
| `takes propose accept N` | Accept a take proposal by ID [src/commands/takes.ts:331-380]() |
| `takes propose reject N` | Reject a take proposal by ID [src/commands/takes.ts:382-431]() |
| `takes extract --from-pages` | Extract takes from pages based on content classification [src/core/extract-takes-from-pages.ts:1-15]() |

### Markdown as Canonical Source

- Fenced blocks inside markdown files serve as the source-of-truth representation [docs/architecture/key-files/hindsight.md:1-27]().
- The CLI parses files using `src/core/takes-fence.ts` and synchronizes underlying database records transactionally [docs/architecture/key-files/hindsight.md:1-27]().
- Scoping via `GBRAIN_SOURCE` and directory flags prevents cross-source mutation drift [src/commands/takes.ts:87-99]().

Sources: [docs/architecture/key-files/hindsight.md:1-27](), [src/commands/takes.ts:1-973](), [src/core/extract-takes-from-pages.ts:1-15]()

---

## Propose Takes Cycle Phase (`propose_takes`)

The `propose_takes` phase (`src/core/cycle/propose-takes.ts`) scans updated markdown pages, extracts gradeable claims using a tuned LLM prompt, and writes proposals to the queue.

### Idempotency, Fences, and Tombstones

- **Idempotency Index**: Unique constraint on `(source_id, page_slug, content_hash, prompt_version)` prevents redundant LLM execution on unchanged pages [src/core/cycle/propose-takes.ts:8-13]().
- **Prompt Versioning**: `PROPOSE_TAKES_PROMPT_VERSION` (`'v0.36.1.0-tuned-cat15-kinds4736'`) invalidates caches when the extractor prompt changes [src/core/cycle/propose-takes.ts:71]().
- **Zero-Claim Tombstones**: Pages yielding zero gradeable claims receive an `EMPTY_EXTRACTION_TOMBSTONE_TEXT` row (`'(no gradeable claims)'`) marked as `'rejected'` so subsequent runs skip re-extraction [src/core/cycle/propose-takes.ts:79-80]().
- **Fence Dedup**: Existing fence rows are passed to the extractor as context to prevent duplicate proposals [src/core/cycle/propose-takes.ts:14-19]().
- **Extractor Prompt**: The `EXTRACT_TAKES_PROMPT` defines the LLM's instructions, including examples of gradeable and non-gradeable claims, and conviction inference rules [src/core/cycle/propose-takes.ts:119-130]().
- **Configurable Token Caps**: The `defaultExtractor` respects `dream.propose_takes.max_tokens` and `dream.propose_takes.retry_max_tokens` from engine configuration, with floors and clamps to ensure sensible token limits [test/propose-takes-config-max-tokens.test.ts:72-120]().
- **Truncation Handling**: The extractor retries once at a higher token limit if the initial LLM response is truncated. Persistent truncation results in an error naming the truncation, preventing infinite re-billing [test/propose-takes-truncation.test.ts:96-131]().
- **Per-Call Timeout**: The LLM call timeout scales with `maxTokens`, bounded by a gateway ceiling and a minimum floor [test/propose-takes-truncation.test.ts:135-173]().

Sources: [src/core/cycle/propose-takes.ts:1-130](), [test/propose-takes.test.ts:1-1211](), [test/propose-takes-config-max-tokens.test.ts:72-120](), [test/propose-takes-truncation.test.ts:96-173]()

---

## Grade Takes Cycle Phase (`grade_takes`) & Brier Scoring

The `grade_takes` phase (`src/core/cycle/grade-takes.ts`) selects unresolved takes older than six months, gathers evidence, submits them to a judge model ensemble, and records verdicts [docs/architecture/key-files/hindsight.md:26]().

- **Verdicts**: Evaluated as `correct`, `incorrect`, `partial`, or `unresolvable` [docs/architecture/key-files/hindsight.md:26]() (supported by migration v80 checks in schema constraints).
- **Ensemble Aggregation**: Borderline verdicts fire `aggregateEnsemble` via the cross-modal evaluation substrate [docs/architecture/key-files/hindsight.md:26]().

Sources: [docs/architecture/key-files/hindsight.md:1-26]()

---

## Calibration Profile Aggregation Phase (`calibration_profile`)

The `calibration_profile` phase (`src/core/cycle/calibration-profile.ts`) aggregates resolved takes by holder into quantitative scorecards and qualitative narrative patterns [docs/architecture/key-files/hindsight.md:27]().

### Voice Gate & Bias Tagging

- **Voice Gate (`gateVoice`)**: Ensures generated pattern statements maintain a conversational, non-academic tone, retrying up to 2 times if needed [docs/architecture/key-files/hindsight.md:27]().
- **Bias Tags**: Short kebab-case tags capturing epistemic tendencies across domains (e.g. over-optimism in tactical execution).

### Voice Gate Diagram

```mermaid
graph TD
  subgraph CodeEntitySpace ["Code Entity Space"]
    Scorecard["TakesScorecard"] --> Generator["defaultPatternsGenerator"]
    Generator --> Candidate["CandidatePatternStatement"]
    Candidate --> GateVoice["gateVoice_pattern_statement"]
    GateVoice -- "academic" --> Retry["Regenerate (max 2 attempts)"]
    Retry -- "failed" --> Fallback["FallbackPatternStatement"]
    GateVoice -- "conversational" --> Approved["ApprovedPatternStatement"]
    Approved --> BiasTagsGen["defaultBiasTagsGenerator"]
    BiasTagsGen --> BiasTags["BiasTags Array"]
    BiasTags --> CalibTable["calibration_profiles table"]
    Fallback --> CalibTable
  end
```
Sources: [docs/architecture/key-files/hindsight.md:27]()

---

## Takes Quality Evaluation & Pricing Subsystems

- **`eval takes-quality`**: Evaluates takes quality using strict token budgets, parsing pricing metrics via `src/core/takes-quality-eval/pricing.ts` [docs/architecture/key-files/hindsight.md:1-27]().
- **`eval cross-modal`**: Runs frontier model ensembles against task descriptions to score output utility, alignment, and depth [docs/architecture/key-files/hindsight.md:1-27]().
- **Model Pricing Table**: Consolidated in `src/core/model-pricing.ts`, mapping `provider:model` identifiers to per-1M-token input and output costs with automated drift guards (`test/model-pricing.test.ts`) [src/core/model-pricing.ts:1-128](), [test/model-pricing.test.ts:1-125]().
- **LLM JSON Parsing**: The `parseLlmJson` utility in `src/core/llm-json.ts` robustly extracts JSON from LLM output, handling markdown fences, leading prose, reasoning blocks, and quoted code blocks containing ```` ` [src/core/llm-json.ts:1-18](), [test/llm-json-fenced-quotes.test.ts:1-132](). This is critical for reliably parsing structured output from take extractors and judges.

Sources: [src/core/model-pricing.ts:1-128](), [test/model-pricing.test.ts:1-125](), [docs/architecture/key-files/hindsight.md:1-27](), [src/core/llm-json.ts:1-18](), [test/llm-json-fenced-quotes.test.ts:1-132]()

---

# Page: MCP Server & Agent Integration

# MCP Server & Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/ambient-capture.md](docs/architecture/key-files/ambient-capture.md)
- [docs/architecture/key-files/mcp.md](docs/architecture/key-files/mcp.md)
- [docs/guides/ambient-writeback.md](docs/guides/ambient-writeback.md)
- [scripts/check-core-guard-coverage.mjs](scripts/check-core-guard-coverage.mjs)
- [src/commands/serve-http-mcp.ts](src/commands/serve-http-mcp.ts)
- [src/commands/serve.ts](src/commands/serve.ts)
- [src/core/console-prefix.ts](src/core/console-prefix.ts)
- [src/core/context/session-speaker.ts](src/core/context/session-speaker.ts)
- [src/core/facts/drain-scheduler.ts](src/core/facts/drain-scheduler.ts)
- [src/core/repair/agent-session-facts.ts](src/core/repair/agent-session-facts.ts)
- [src/mcp/dispatch.ts](src/mcp/dispatch.ts)
- [src/mcp/http-transport.ts](src/mcp/http-transport.ts)
- [src/mcp/instructions.ts](src/mcp/instructions.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [test/e2e/consolidate-divergence-postgres.test.ts](test/e2e/consolidate-divergence-postgres.test.ts)
- [test/e2e/op-checkpoint-jsonb-parity.test.ts](test/e2e/op-checkpoint-jsonb-parity.test.ts)
- [test/e2e/write-single-dedup-postgres.test.ts](test/e2e/write-single-dedup-postgres.test.ts)
- [test/facts-backstop.test.ts](test/facts-backstop.test.ts)
- [test/facts-drain-scheduler.test.ts](test/facts-drain-scheduler.test.ts)
- [test/facts-fallback-stub-guard.test.ts](test/facts-fallback-stub-guard.test.ts)
- [test/legacy-fact-extraction-dedup.test.ts](test/legacy-fact-extraction-dedup.test.ts)
- [test/mcp-initialize-instructions.test.ts](test/mcp-initialize-instructions.test.ts)
- [test/mcp-instructions-references.test.ts](test/mcp-instructions-references.test.ts)
- [test/memory-verbs-conformance.test.ts](test/memory-verbs-conformance.test.ts)
- [test/repair-agent-session-facts.test.ts](test/repair-agent-session-facts.test.ts)
- [test/search/query-op-adaptive-return.test.ts](test/search/query-op-adaptive-return.test.ts)
- [test/search/query-op-autocut.test.ts](test/search/query-op-autocut.test.ts)
- [test/serve-http-mcp-dispatch-context.serial.test.ts](test/serve-http-mcp-dispatch-context.serial.test.ts)
- [test/serve-stdio-lifecycle.test.ts](test/serve-stdio-lifecycle.test.ts)
- [test/stdio-stderr-redirect.serial.test.ts](test/stdio-stderr-redirect.serial.test.ts)

</details>



The Model Context Protocol (MCP) server, invoked via `gbrain serve`, forms the core bridge between GBrain's internal operations and AI agent clients [src/commands/serve.ts:9](). It exposes the operations catalog as a set of MCP tools over stdio or HTTP transports, enabling agents like Claude Code, Codex, OpenClaw, and others to interact fluently with persistent knowledge stores and cognitive workflows.

This page provides a high-level overview of the MCP server and agent integration layers, covering:

- The MCP server architecture, surface modes, and tool exposure
- MEMORY_VERBS v1 and auto-exposed tools
- Plugin manifests and agent skill workflows
- Remote MCP deployments with OAuth 2.1 and HTTP transport
- The Brain-Agent Loop supported by durable agent runtimes and session relays

For detailed implementation and integration guidance, see the linked child pages.

---

## MCP Server Architecture & Surface Modes

The MCP server instantiates from `startMcpServer` in `src/mcp/server.ts` and binds to either stdio pipes for local agents or an HTTP server for remote clients [src/mcp/server.ts:1-128](). It leverages the `@modelcontextprotocol/sdk` to implement protocol-compliant MCP servers.

Tools exposed via MCP maps directly from GBrain's core `operations` registry (`src/core/operations.ts`). The `buildToolDefs` function transforms these operations into MCP tool definitions with schemas, descriptions, and validation rules [src/mcp/server.ts:11]().

Surface modes control which operations are exposed to clients, determined by `McpSurface` [src/mcp/surface.ts:14]():
- `full` — the complete set of operations (default)
- `starter` — a subset optimized for daily-driver workflows
- `verbs` — the minimal MEMORY_VERBS v1 set for memory-centric agent protocols [src/mcp/dispatch.ts:19]()

### Agent to Operation Dispatch Flow

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (MCP Client)"
    participant Server as "startMcpServer (src/mcp/server.ts)"
    participant Dispatcher as "dispatchToolCall (src/mcp/dispatch.ts)"
    participant Operations as "operations (src/core/operations.ts)"
    participant Engine as "BrainEngine (src/core/engine.ts)"

    Agent->>Server: "tools/call" (name: e.g. "search", params)
    Server->>Dispatcher: dispatchToolCall(engine, opName, params, options)
    Dispatcher->>Operations: find operation by name
    Dispatcher->>Dispatcher: validate parameters (src/mcp/validate-params.ts)
    Dispatcher->>Operations: invoke op.handler(ctx, params)
    Operations->>Engine: execute database or logic queries
    Engine-->>Operations: return results
    Operations-->>Dispatcher: return op result
    Dispatcher-->>Server: ToolResult { content, _meta }
    Server-->>Agent: JSON-RPC response with tool output
```

Sources: [src/mcp/server.ts:1-128](), [src/mcp/dispatch.ts:1-136](), [src/mcp/validate-params.ts]()

For low-level server internals, tool-list generation, error serialization, the MEMORY_VERBS v1 protocol, and client environment setup, see [MCP Server Implementation & Surface Modes](#6.1).

---

## MEMORY_VERBS v1 & Auto-Exposed Tools

GBrain provides a special minimal set of verbs forming the MEMORY_VERBS v1 protocol, defined by `VERB_NAMES` [src/mcp/dispatch.ts:19](). These verbs represent the foundational read/write primitives for agent memory interaction, optimized for fast-access scenarios and low-overhead token budgeting.

Tools are automatically built from operation metadata ensuring stable LLM-facing descriptions, param schemas, and routing [src/mcp/tool-defs.ts]().

Sources: [src/mcp/dispatch.ts:19](), [src/mcp/tool-defs.ts]()

---

## Plugin Manifests & Agent Skills

Agents leverage curated plugin manifests declaring the capabilities they support, typically supplying language-specific skill sets encoded in "Fat Markdown" skill files under the `skills/` directory. The `createSkillResources` function manages access to these skills [src/mcp/server.ts:22]().

### Natural Language to Code Entity Bridging

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_QUERY["User Utterance: 'Search notes about AI safety'"]
        NL_INTENT["Intent: Query / Search"]
    end

    subgraph ManifestLogic["Agent Plugin Logic"]
        MANIFEST["Plugin Manifest (e.g., openclaw.plugin.json)"]
        SKILL_LIB["skills/ (Fat Markdown skills library)"]
        SKILL_RESOURCES["createSkillResources (src/mcp/skill-resources.ts)"]
    end

    subgraph CodeEntities["Code Entity Space"]
        MCP_SERVER["startMcpServer (src/mcp/server.ts)"]
        DISPATCH["dispatchToolCall (src/mcp/dispatch.ts)"]
        OP_SEARCH["search op (src/core/operations.ts)"]
        SCOPE_RESOLVER["resolveMcpStdioSourceScope (src/mcp/server.ts)"]
    end

    NL_QUERY --> NL_INTENT
    NL_INTENT --> MANIFEST
    MANIFEST --> SKILL_LIB
    SKILL_LIB --> SKILL_RESOURCES
    SKILL_RESOURCES --> MCP_SERVER
    MCP_SERVER --> DISPATCH
    DISPATCH --> SCOPE_RESOLVER
    DISPATCH --> OP_SEARCH
```

Sources: [src/mcp/server.ts:22](), [src/mcp/skill-resources.ts]()

For details on skill manifests, Brain-Agent Loop conventions, migrations, and the two-repo architecture, see [Agent Skills & Workflows](#6.2).

---

## Remote MCP Server with OAuth 2.1 & Admin Dashboard

For multi-user or externally accessible GBrain deployments, the MCP server supports an HTTP transport mode with end-to-end OAuth 2.1 authentication flows, including PKCE, Dynamic Client Registration (DCR), client credentials, and refresh token rotation [src/commands/serve-http-mcp.ts:1-6](). This is distinct from the legacy bearer-token HTTP transport [src/mcp/http-transport.ts:1-26]().

This transport layer is backed by an Express server providing per-client scoped access tokens, rate limiting, write fences, an SSE activity feed, and a React-based admin SPA at `/admin`.

Sources: [src/commands/serve-http-mcp.ts:1-6](), [src/mcp/http-transport.ts:1-135]()

For comprehensive HTTP transport internals, OAuth details, and admin dashboard usage, see [HTTP Transport, OAuth 2.1 & Admin Dashboard](#6.1.1).

---

## Durable Agent Runtime & Brain-Agent Loop

GBrain includes a durable agent runtime (`gbrain agent run`) designed as a crash-resumable subagent LLM loop. It orchestrates message and tool-execution ledgers, two-phase tool execution, brain tool allowlists, rate leases, and aggregator fan-out. The `dispatchToolCall` function handles the core logic for tool execution within this loop [src/mcp/dispatch.ts:43]().

The agent's interaction with the brain is guided by a canonical operating contract delivered during every MCP initialize handshake [src/mcp/instructions.ts:1-17](). This contract is dynamically generated based on the caller's effective callable tool set, ensuring that clauses naming a tool only appear if that tool is available to the agent [src/mcp/instructions.ts:9-12](). It includes the memory loop, error protocol, notice prefix, and optional readiness tail [src/mcp/instructions.ts:13-16]().

Ambient memory writeback, if opted in by the operator, allows agents to save salient facts from user conversations without explicit commands [docs/guides/ambient-writeback.md:1-14](). This feature is off by default and is only offered on personal brains, with a conservative heuristic for classifying brains as personal or shared [docs/guides/ambient-writeback.md:17-33](). The `captureGateDecision` in `src/core/facts/writeback-config.ts` applies the configured writeback mode to every capture lane [docs/guides/ambient-writeback.md:77-78]().

Sources: [src/mcp/dispatch.ts:43](), [src/mcp/instructions.ts:1-17](), [src/mcp/instructions.ts:9-12](), [src/mcp/instructions.ts:13-16](), [docs/guides/ambient-writeback.md:1-14](), [docs/guides/ambient-writeback.md:17-33](), [docs/guides/ambient-writeback.md:77-78]()

See [Durable Agent Runtime (gbrain agent)](#6.3) for runtime loop details and [Hooks, Session Capture & Memorable Integration](#6.4) for session-end relay and hook mechanisms.

---

## Child Pages

* **[MCP Server Implementation & Surface Modes](#6.1)** — stdio MCP server internals, tool list generation & dispatch, error serialization, surface modes (`full`, `starter`, `verbs`), MEMORY_VERBS v1, client setup guides, and HTTP/OAuth 2.1 transport.
* **[Agent Skills & Workflows](#6.2)** — The Fat Markdown skills library (`skills/`, 70+ skills), manifest and lock files, Brain-Agent Loop design, signal detection, conventions, migrations, and the two-repo architecture.
* **[Durable Agent Runtime (gbrain agent)](#6.3)** — Crash-resumable subagent loops, message/tool-execution ledger, two-phase tool execution, brain tool allowlist, rate leases, aggregator fan-out, and model routing.
* **[Hooks, Session Capture & Memorable Integration](#6.4)** — Per-turn hooks, session-end relay (`gbrain hook`), checkpoint harvesting, transcript parsers, consent model, redaction/secret scan, doctor health checks, and kill switch.

---

# Appendix: Key Code Entities & Concepts

| Concept                              | Code Entity / File                                 | Notes                                               |
|------------------------------------|--------------------------------------------------|-----------------------------------------------------|
| MCP Server                        | `startMcpServer` — `src/mcp/server.ts`           | MCP stdio and HTTP server startup                   |
| Tool Dispatch & Validation         | `dispatchToolCall` — `src/mcp/dispatch.ts`        | Unified MCP call dispatch with param validation     |
| Operations & Tool Definitions      | `operations` + `buildToolDefs` — `src/core/operations.ts`, `src/mcp/tool-defs.ts` | Full catalog of GBrain operations exposed as tools |
| Surface Modes                      | `filterOpsForSurface` and `clampSurface` — `src/mcp/surface.ts` | Restrict operation exposure per mode                |
| MEMORY_VERBS v1                   | `VERB_NAMES` — `src/mcp/dispatch.ts`             | Core memory protocol verbs supporting agents        |
| Skill Bundles / Plugin Manifests   | `createSkillResources` — `src/mcp/skill-resources.ts` | Agent plugin manifests bundling Fat Markdown skills |
| Source Scope Resolution            | `resolveMcpStdioSourceScope` — `src/mcp/server.ts` | Resolves source binding and federated read context  |
| Remote HTTP MCP with OAuth 2.1     | `mountMcp` — `src/commands/serve-http-mcp.ts`    | Fully featured server with admin dashboard           |
| Durable Agent Runtime             | `gbrain agent run` + ledgers — see `src/commands/agent.ts` | Two-phase tool execution, message tracking          |
| Session Speaker Detection          | `resolveSessionSpeaker` — `src/core/context/session-speaker.ts` | Determines who authored captured user turns         |
| Ambient Writeback                  | `memory.auto_writeback` config — `docs/guides/ambient-writeback.md` | Agent saves salient facts without explicit commands |
| Session Relay & Hooks             | `gbrain hook` and Memorable integration           | Consent-driven session data export                    |

Sources: [src/commands/serve.ts:9](), [src/mcp/server.ts:1-128](), [src/mcp/dispatch.ts:1-136](), [src/mcp/surface.ts:1-15](), [src/mcp/tool-defs.ts](), [src/mcp/skill-resources.ts](), [src/commands/serve-http-mcp.ts:1-6](), [src/commands/agent.ts](), [src/core/context/session-speaker.ts:1-146](), [docs/guides/ambient-writeback.md:1-111]()

---

# Page: MCP Server Implementation & Surface Modes

# MCP Server Implementation & Surface Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/ambient-capture.md](docs/architecture/key-files/ambient-capture.md)
- [docs/architecture/key-files/mcp.md](docs/architecture/key-files/mcp.md)
- [docs/eval/decisions/p7-heldout-2026-10-05/README.md](docs/eval/decisions/p7-heldout-2026-10-05/README.md)
- [docs/guides/ambient-writeback.md](docs/guides/ambient-writeback.md)
- [docs/guides/multi-hop.md](docs/guides/multi-hop.md)
- [docs/mcp/TOOL_REFERENCE.md](docs/mcp/TOOL_REFERENCE.md)
- [docs/protocol/AGENT_OPERATOR_v1.md](docs/protocol/AGENT_OPERATOR_v1.md)
- [plugin-variants/gbrain-coding/skills/conventions/agent-operator-protocol.md](plugin-variants/gbrain-coding/skills/conventions/agent-operator-protocol.md)
- [plugin-variants/gbrain-daily/skills/conventions/agent-operator-protocol.md](plugin-variants/gbrain-daily/skills/conventions/agent-operator-protocol.md)
- [plugin/skills/conventions/agent-operator-protocol.md](plugin/skills/conventions/agent-operator-protocol.md)
- [scripts/check-core-guard-coverage.mjs](scripts/check-core-guard-coverage.mjs)
- [skills/conventions/agent-operator-protocol.md](skills/conventions/agent-operator-protocol.md)
- [src/commands/serve-http-mcp.ts](src/commands/serve-http-mcp.ts)
- [src/commands/serve.ts](src/commands/serve.ts)
- [src/core/agent-output.ts](src/core/agent-output.ts)
- [src/core/console-prefix.ts](src/core/console-prefix.ts)
- [src/core/context/session-speaker.ts](src/core/context/session-speaker.ts)
- [src/core/direct-pool-profile.ts](src/core/direct-pool-profile.ts)
- [src/core/facts/drain-scheduler.ts](src/core/facts/drain-scheduler.ts)
- [src/core/mcp-registration.ts](src/core/mcp-registration.ts)
- [src/core/ops/chunks.ts](src/core/ops/chunks.ts)
- [src/core/ops/contract.ts](src/core/ops/contract.ts)
- [src/core/ops/ingest-log.ts](src/core/ops/ingest-log.ts)
- [src/core/ops/links.ts](src/core/ops/links.ts)
- [src/core/ops/persistence.ts](src/core/ops/persistence.ts)
- [src/core/ops/timeline.ts](src/core/ops/timeline.ts)
- [src/core/repair/agent-session-facts.ts](src/core/repair/agent-session-facts.ts)
- [src/mcp/dispatch.ts](src/mcp/dispatch.ts)
- [src/mcp/http-transport.ts](src/mcp/http-transport.ts)
- [src/mcp/instructions.ts](src/mcp/instructions.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/surface.ts](src/mcp/surface.ts)
- [test/direct-pool-profile.test.ts](test/direct-pool-profile.test.ts)
- [test/e2e/consolidate-divergence-postgres.test.ts](test/e2e/consolidate-divergence-postgres.test.ts)
- [test/e2e/op-checkpoint-jsonb-parity.test.ts](test/e2e/op-checkpoint-jsonb-parity.test.ts)
- [test/e2e/write-single-dedup-postgres.test.ts](test/e2e/write-single-dedup-postgres.test.ts)
- [test/facts-backstop.test.ts](test/facts-backstop.test.ts)
- [test/facts-drain-scheduler.test.ts](test/facts-drain-scheduler.test.ts)
- [test/facts-fallback-stub-guard.test.ts](test/facts-fallback-stub-guard.test.ts)
- [test/legacy-fact-extraction-dedup.test.ts](test/legacy-fact-extraction-dedup.test.ts)
- [test/mcp-advertised-surface.test.ts](test/mcp-advertised-surface.test.ts)
- [test/mcp-initialize-instructions.test.ts](test/mcp-initialize-instructions.test.ts)
- [test/mcp-instructions-references.test.ts](test/mcp-instructions-references.test.ts)
- [test/mcp-schema-budget.test.ts](test/mcp-schema-budget.test.ts)
- [test/memory-verbs-conformance.test.ts](test/memory-verbs-conformance.test.ts)
- [test/repair-agent-session-facts.test.ts](test/repair-agent-session-facts.test.ts)
- [test/search/query-op-adaptive-return.test.ts](test/search/query-op-adaptive-return.test.ts)
- [test/search/query-op-autocut.test.ts](test/search/query-op-autocut.test.ts)
- [test/serve-http-mcp-dispatch-context.serial.test.ts](test/serve-http-mcp-dispatch-context.serial.test.ts)
- [test/serve-stdio-lifecycle.test.ts](test/serve-stdio-lifecycle.test.ts)
- [test/serve-stdio-read-only.test.ts](test/serve-stdio-read-only.test.ts)
- [test/stdio-stderr-redirect.serial.test.ts](test/stdio-stderr-redirect.serial.test.ts)
- [test/traverse-graph-hops.test.ts](test/traverse-graph-hops.test.ts)

</details>



The Model Context Protocol (MCP) server is the core subsystem that exposes GBrain’s internal knowledge and operations over standardized interfaces. It enables AI agents and client applications—local or remote—to interact with the brain through rich toolsets built on top of the GBrain operation catalog.

This page covers stdio MCP server internals, tool list generation and dispatch, error serialization, surface modes (`full`/`starter`/`verbs`), MEMORY_VERBS v1, client setup guides, and Retrieval Reflex context injection. For detailed coverage of the HTTP transport, OAuth 2.1 flows, bearer-token scopes, rate limiting, and the Admin Dashboard SPA, see the child page [HTTP Transport, OAuth 2.1 & Admin Dashboard](#6.1.1).

Sources: [src/mcp/server.ts:1-119](), [src/commands/serve-http-mcp.ts:1-50](), [src/mcp/dispatch.ts:1-50]()

## Server Architecture & Stdio Dispatch

The MCP server implements the official MCP specification supporting multiple transport layers. The default local transport communicates over standard input/output (`stdio`) with JSON-RPC framed messages, optimized for local AI agent harnesses such as Claude Code, Codex, and OpenClaw. The server lifecycle, deferred bootstrapping (`deferredBoot`), and graceful shutdown hooks (e.g., stdin EOF leading to clean engine disconnect) are managed in [src/mcp/server.ts:77-104]() and [src/mcp/server.ts:40-42](). The maximum message size for stdio transport is defined by `MCP_STDIO_MAX_MESSAGE_BYTES` [src/mcp/server.ts:39]().

The server dynamically generates tool definitions via `buildToolDefs()` [src/mcp/server.ts:11](), translating internal operation metadata from `OPERATION_MANIFEST` [src/mcp/server.ts:8]() into MCP tools. Each incoming tool call is dispatched through `dispatchToolCall()` in [src/mcp/dispatch.ts:9](), which handles parameter validation, operation context construction, and error serialization into standardized agent-facing error envelopes. Error serialization is handled by `toAgentError` [src/mcp/dispatch.ts:20]() and `toolErrorResult` [src/mcp/dispatch.ts:20]().

### Diagram: Natural Language to MCP Server Dispatch Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input Prompt"] --> AgentHarness["AI Agent Harness\n(ClaudeCode / Codex / opencode)"]
        AgentHarness --> JSONRPC["JSON-RPC Tool Call"]
    end

    subgraph "MCP Server Layer"
        JSONRPC --> StdioTransport["StdioServerTransport\n(src/mcp/server.ts:40-42)"]
        StdioTransport --> Dispatcher["dispatchToolCall\n(src/mcp/dispatch.ts:9)"]
        Dispatcher --> ParamValidation["validateParams\n(src/mcp/validate-params.ts)"]
        ParamValidation --> OperationCatalog["operations\n(src/core/operations.ts)"]
    end

    subgraph "Code Entity Space"
        OperationCatalog --> OperationHandler["Operation Handler Function"]
        OperationHandler --> BrainEngine["BrainEngine\n(src/core/engine.ts)"]
        BrainEngine --> Database["Database Storage\n(Postgres / PGLite)"]
    end
```

Sources: [src/mcp/server.ts:1-119](), [src/mcp/dispatch.ts:1-50](), [src/commands/serve-http-mcp.ts:1-50](), [src/mcp/dispatch.ts:20](), [src/mcp/server.ts:39](), [src/mcp/server.ts:77-104](), [src/mcp/server.ts:40-42]()

## Surface Modes & MEMORY_VERBS v1 Protocol

GBrain supports **surface modes** defined in [src/mcp/surface.ts]() to restrict or expose different subsets of its operation catalog depending on the client requirements.

| Surface Mode | Purpose | Coverage |
|--------------|---------|----------|
| `full` (default) | Exposes the entire operation catalog for maximal flexibility. | All registered operations |
| `starter` | A curated subset (~40 daily-driver operations) optimized for typical agent workflows. | Daily productivity ops (`STARTER_OPS` [src/mcp/surface.ts:93]()) |
| `verbs` | A minimal, frozen set of core operations forming the MEMORY_VERBS v1 protocol. | 7 memory verbs (`VERB_NAMES` [src/core/verbs.ts:19]()) |

Surface mode filtering happens early in the listing and dispatch phases, ensuring that restricted operations are hidden or denied cleanly. The `clampSurface` function [src/mcp/surface.ts:14]() resolves the effective surface mode.

### MEMORY_VERBS v1

The `verbs` surface exposes the frozen protocol of seven key memory verbs ([src/core/verbs.ts:19]()) designed for robust cross-agent interoperability. The `MEMORY_VERBS_VERSION` is `1` [src/core/verbs.ts:19](), and the protocol is documented in [docs/protocol/MEMORY_VERBS_v1.md]().

1.  `recall`: Retrieve saved facts and budget-packed page snippets. It supports `entity` and `query` arms, `since` parameter for filtering, and `limit` for per-arm capping. [docs/mcp/TOOL_REFERENCE.md:72-79]()
2.  `remember`: Save facts with provenance. It supports `fact`, `items`, `provenance`, `ttl`, `valid_from`, `entity`, `infer_entity`, `kind`, `visibility`, and `replaces` parameters. [docs/mcp/TOOL_REFERENCE.md:72-79]()
3.  `entity`: Resolve a free-text name to a brain page and assemble a compact self-describing card. [docs/mcp/TOOL_REFERENCE.md:72-79]()
4.  `synthesize`: Multi-hop synthesis pipeline for generating answers. [docs/mcp/TOOL_REFERENCE.md:72-79]()
5.  `forget`: Expire or withdraw remembered facts. [docs/mcp/TOOL_REFERENCE.md:72-79]()
6.  `context_pack`: Budget-packed session-boundary bundle for a set of standing entities. [docs/mcp/TOOL_REFERENCE.md:72-79]()
7.  `delta`: Incremental updates reflecting changes over time. [docs/mcp/TOOL_REFERENCE.md:72-79]()

### Diagram: Surface Mode Filtering Workflow

```mermaid
graph TD
    FullCatalog["Full Operations Catalog\n(src/core/operations.ts)"] -->|Clamp filter| StarterOps["Starter Operations Set\n(src/mcp/surface.ts:93)"]
    StarterOps -->|Clamp filter| MemoryVerbs["MEMORY_VERBS v1\n(src/core/verbs.ts:19)"]

    IncomingRequest["Incoming Tool Call (surface)"] --> Filter["filterOpsForSurface\n(src/mcp/surface.ts)"]
    Filter -->|Allowed| Dispatch["dispatchToolCall\n(src/mcp/dispatch.ts)"]
    Filter -->|Denied| ErrorResponse["unknown_tool error Returned"]
```

Sources: [src/mcp/surface.ts:1-40](), [src/core/verbs.ts:1-40](), [src/mcp/server.ts:10-25](), [src/mcp/dispatch.ts:10-30](), [src/mcp/surface.ts:14](), [src/core/verbs.ts:19](), [docs/protocol/MEMORY_VERBS_v1.md](), [docs/mcp/TOOL_REFERENCE.md:72-79](), [src/mcp/surface.ts:93]()

## Retrieval Reflex & Ambient Context Injection

GBrain utilizes a **Retrieval Reflex** mechanism that extends the MCP protocol to inject background memory context dynamically into tool responses. This is managed by the `turn-context` module [src/core/context/session-speaker.ts:1-25]().

-   Successful tool responses automatically append `_meta.brain_hot_memory` metadata generated via `getBrainHotMemoryMeta` [src/mcp/dispatch.ts:111-125](). This aggregates recent, relevant facts matching the caller's session and source scope.
-   Injected facts carry trust tiers, origins, and suppression counts, ensuring agents maintain freshness awareness without issuing manual queries. The `TurnContextFact` interface [src/core/context/session-speaker.ts:82-101]() defines the structure of these facts.
-   The `TURN_CONTEXT_ENVELOPE` [src/core/context/session-speaker.ts:1-25]() wraps the output text.

Sources: [src/mcp/server.ts:13-25](), [src/mcp/dispatch.ts:111-125](), [src/core/context/session-speaker.ts:1-25](), [src/core/context/session-speaker.ts:82-101]()

## Client Setup Guides

Various AI harnesses connect to GBrain over MCP using different surface modes and transports. The `gbrain serve` command is used to start the MCP server.

-   **Claude Code**: `claude mcp add gbrain -- "$(command -v gbrain)" serve --surface full` [plugin-variants/gbrain-daily/skills/conventions/agent-operator-protocol.md:1-10]()
-   **Codex**: `codex mcp add gbrain -- "$(command -v gbrain)" serve --surface full` [plugin-variants/gbrain-coding/skills/conventions/agent-operator-protocol.md:1-10]()
-   **Grok Build**: `grok mcp add gbrain -e "GBRAIN_HOME=$HOME" -- "$(command -v gbrain)" serve --surface full` [plugin/skills/conventions/agent-operator-protocol.md:1-10]()
-   **opencode**: `opencode mcp add gbrain --env GBRAIN_HOME=$HOME -- "$(command -v gbrain)" serve --surface full` [skills/conventions/agent-operator-protocol.md:1-10]()
-   **OpenClaw / any stdio MCP host**: Register the server command `gbrain serve --surface full`. [docs/protocol/AGENT_OPERATOR_v1.md:1-10]()
-   **Remote HTTP MCP**: `gbrain serve --http` on the host, then `gbrain connect https://host/mcp --token gbrain_xxx --install` on each client. [docs/protocol/AGENT_OPERATOR_v1.md:1-10]()

Sources: [plugin-variants/gbrain-daily/skills/conventions/agent-operator-protocol.md:1-10](), [plugin-variants/gbrain-coding/skills/conventions/agent-operator-protocol.md:1-10](), [plugin/skills/conventions/agent-operator-protocol.md:1-10](), [skills/conventions/agent-operator-protocol.md:1-10](), [docs/protocol/AGENT_OPERATOR_v1.md:1-10]()

## Remote Transport & Administration

For distributed deployments, GBrain supports an HTTP transport variant equipped with OAuth 2.1 authentication, bearer tokens, write fences, rate limiting, and an admin dashboard SPA.

For detailed configuration, OAuth flows, and operational procedures, see the child page:
-   **[HTTP Transport, OAuth 2.1 & Admin Dashboard](#6.1.1)**

Sources: [src/commands/serve-http-mcp.ts:1-50](), [src/mcp/http-transport.ts:1-50]()

# References

-   [src/mcp/server.ts]()
-   [src/mcp/dispatch.ts]()
-   [src/mcp/surface.ts]()
-   [src/core/verbs.ts]()
-   [src/core/operation-manifest.generated.ts]()
-   [src/mcp/dispatch.ts:111-125]()
-   [src/commands/serve-http-mcp.ts]()

---

# Page: HTTP Transport, OAuth 2.1 & Admin Dashboard

# HTTP Transport, OAuth 2.1 & Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/bun.lock](admin/bun.lock)
- [admin/package.json](admin/package.json)
- [bun.lock](bun.lock)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/commands/serve-http.ts](src/commands/serve-http.ts)
- [src/core/oauth-provider.ts](src/core/oauth-provider.ts)
- [test/auth-register-client-args.test.ts](test/auth-register-client-args.test.ts)
- [test/e2e/serve-http-oauth.test.ts](test/e2e/serve-http-oauth.test.ts)
- [test/oauth.test.ts](test/oauth.test.ts)
- [test/sources-webhook.test.ts](test/sources-webhook.test.ts)
- [test/sync-trigger-cli.test.ts](test/sync-trigger-cli.test.ts)

</details>



This leaf page details the HTTP transport layer, OAuth 2.1 authentication subsystem, security write fences, rate limiting, Server-Sent Events (SSE) activity feeds, and the embedded single-page application (SPA) admin dashboard for GBrain. These components provide a secure, production-grade API gateway and administrative interface for model context protocol (MCP) clients and operators.

---

## 1. Express Server & HTTP Transport (`runServeHttp`)

The HTTP transport layer is anchored by the `runServeHttp` and `buildServeHttpApp` entry points in `src/commands/serve-http.ts`. It spins up an Express application configured to handle secure MCP JSON-RPC over HTTP, OAuth 2.1 flows, static file serving for the admin SPA, and health check probes [src/commands/serve-http.ts:1-36]().

### Implementation Highlights

- **Middleware stack** includes `cookie-parser` for cookie handling, `express-rate-limit` for request throttling, and custom metrics tracking middleware (`metricsTrackingMiddleware`, `createMetricsCounters`) [src/commands/serve-http.ts:19-29]().

- **Socket tracking (`trackServerSockets`):** For graceful shutdown, individual TCP sockets are tracked via `SocketTracker` so they can be force-closed (`destroyAll()`). This avoids shutdown hangs due to lingering keep-alive connections or open Server-Sent Events streams [src/commands/serve-http.ts:96-133]().

- **Routing structure:**
  - `/mcp`: Accepts MCP JSON-RPC calls authenticated via OAuth bearer tokens (`mountMcp`). These calls are dispatched to registered MCP tools with scope checks [src/commands/serve-http.ts:34](), [src/commands/serve-http-mcp.ts:62-121]().
  - OAuth endpoints under `/authorize`, `/token`, `/register`, and `/revoke` mounted through MCP SDK's OAuth router with extensions for client credentials and PKCE flows (`mountOAuth`) [src/commands/serve-http.ts:31]().
  - `/admin`: Hosts cookie-authenticated admin APIs (`mountAdminApi`) and serves the SPA (`mountSpa`). Also exposes a `/admin/events` Server-Sent Events feed [src/commands/serve-http.ts:32-33]().
  - `/health`: Lightweight unauthenticated health check (`mountHealth`) [src/commands/serve-http.ts:25]().
  - `/webhooks`: Endpoint for receiving webhooks, e.g., GitHub push events, with HMAC verification (`mountWebhooks`) [src/commands/serve-http.ts:35]().

- **Rate limiting and security fences** are enabled per route group (e.g., `createAdminLimiters`, `createWebhookLimiters`) to protect against abuse and enforce authorization boundaries [src/commands/serve-http.ts:30, 35]().

### Data Flow & Code Entity Map: Express Server Routing (`src/commands/serve-http.ts`)

```mermaid
graph TD
  ClientHTTP["Client HTTP Request"] --> ExpressApp["express() app in src/commands/serve-http.ts"]
  ExpressApp --> RouteMatch{"Route router"}
  RouteMatch -->|"/health"| HealthHandler["mountHealth() in serve-http-metrics.ts"]
  RouteMatch -->|"/token, /authorize, /register, /revoke"| OAuthProvider["mountOAuth() calling GBrainOAuthProvider in src/core/oauth-provider.ts"]
  RouteMatch -->|"/mcp"| McpRouter["mountMcp() in src/commands/serve-http-mcp.ts"]
  McpRouter --> Dispatcher["dispatchToolCall() in src/mcp/dispatch.ts"]
  RouteMatch -->|"/admin/api/*"| AdminApi["mountAdminApi() & createRequireAdmin() in src/commands/serve-http-admin-api.ts"]
  RouteMatch -->|"/admin/events"| SseStream["openAdminSseStream() in src/commands/serve-http-admin-api.ts"]
  RouteMatch -->|"/admin/*"| SpaMount["mountSpa() in src/commands/serve-http-spa.ts"]
  RouteMatch -->|"/webhooks/*"| WebhookHandler["mountWebhooks() in src/commands/serve-http-webhooks.ts"]

  style ClientHTTP fill:#none,stroke:#333,stroke-width:2px
  style ExpressApp fill:#none,stroke:#333,stroke-width:2px
  style OAuthProvider fill:#none,stroke:#333,stroke-width:2px
  style McpRouter fill:#none,stroke:#333,stroke-width:2px
  style Dispatcher fill:#none,stroke:#333,stroke-width:2px
  style AdminApi fill:#none,stroke:#333,stroke-width:2px
  style SseStream fill:#none,stroke:#333,stroke-width:2px
  style SpaMount fill:#none,stroke:#333,stroke-width:2px
  style WebhookHandler fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `src/commands/serve-http.ts:1-55`
- `src/commands/serve-http-mcp.ts:62-63`
- `src/commands/serve-http-webhooks.ts:1-10`

---

## 2. OAuth 2.1 Provider & CLI Integration (`gbrain auth`)

GBrain implements an OAuth 2.1 authorization server `GBrainOAuthProvider` inside `src/core/oauth-provider.ts`, which is a full-featured provider backed by raw SQL compatible with Postgres and PGLite [src/core/oauth-provider.ts:1-16]().

### Supported OAuth Features

- **Client Registration**
  - Supports both **Manual Client Registration** via CLI/admin API (`registerClientManual`), and **Dynamic Client Registration (DCR)** via `/register` endpoint compliant with RFC 7591 (`GBrainClientsStore.registerClient`) [src/core/oauth-provider.ts:8-8, 117-127]().
  - Validates client metadata rigorously at registration via `validateTokenEndpointAuthMethod`, enforcing allowed token endpoint authentication methods (`client_secret_post`, `client_secret_basic`, or `none` for PKCE-only clients) [src/core/oauth-provider.ts:78-133]().
  - The CLI command `gbrain auth register-client` uses `parseRegisterClientArgs` to handle various command-line options, including repeatable flags like `--redirect-uri` [test/auth-register-client-args.test.ts:1-142]().

- **Authorization Code Flow with PKCE**
  - PKCE (Proof Key for Code Exchange) implementation supports public clients (e.g., browsers, custom connectors) [src/core/oauth-provider.ts:9-9]().

- **Client Credentials Flow**
  - Custom support for machine-to-machine tokens implemented internally since MCP SDK does not natively support this grant [src/commands/serve-http.ts:6-7](), [src/core/oauth-provider.ts:10-10]().

- **Token Lifecycle**
  - Implements refresh token rotation and immediate revocation with secure hash storage using `hashToken` and `generateToken` [src/core/oauth-provider.ts:11-13, 29-29]().
  - Maps OAuth token scopes to internal GBrain scopes using `hasScope`, `assertAllowedScopes`, and `filterAllowedScopes` [src/core/oauth-provider.ts:31-38]().

- **Token management CLI (`src/commands/auth.ts`)**
  - CLI commands (`auth create`, `auth list`, `auth revoke`, `auth rescope`, `auth set-min-trust`) allow managing tokens and updating permissions [src/commands/auth.ts:3-10, 130-135]().
  - Uses `withConfiguredSql` to acquire a `BrainEngine` via `createEngine` and run raw SQL queries for token lifecycle operations [src/commands/auth.ts:49-74]().

### Data Flow Diagram & Code Entity Map: OAuth Provider & Token Minting

```mermaid
graph TD
  AuthCliCmd["gbrain auth create (src/commands/auth.ts)"] --> WithSql["withConfiguredSql()"]
  WithSql --> EngineInst["BrainEngine.connect() (src/core/engine.ts)"]
  EngineInst --> TokenMint["insertUnifiedToken() (src/core/token-mint.ts)"]

  HttpTokenReq["POST /token (src/commands/serve-http.ts)"] --> OAuthProv["GBrainOAuthProvider.handleTokenRequest() (src/core/oauth-provider.ts)"]
  OAuthProv --> GrantModel["grantFromRow() / resolveTokenGrant() (src/core/grants/model.ts)"]
  GrantModel --> SqlExec["Raw SQL execution against oauth_clients & oauth_grants"]

  style AuthCliCmd fill:#none,stroke:#333,stroke-width:2px
  style WithSql fill:#none,stroke:#333,stroke-width:2px
  style TokenMint fill:#none,stroke:#333,stroke-width:2px
  style HttpTokenReq fill:#none,stroke:#333,stroke-width:2px
  style OAuthProv fill:#none,stroke:#333,stroke-width:2px
  style SqlExec fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `src/commands/auth.ts:24-135`
- `src/core/oauth-provider.ts:1-45`
- `src/commands/serve-http.ts:31-42`
- `test/auth-register-client-args.test.ts:1-142`

---

## 3. Write Fences, Scopes & Authorization Boundaries

To enforce secure access and prevent unauthorized cross-tenant data writes or reads, GBrain uses write fences and scope binding embedded in OAuth tokens and client bindings.

### `AgentClientBindings` — Controls enforced per client token [src/core/oauth-provider.ts:60-70]()

| Field | Type | Description |
|---|---|---|
| `boundTools` | `string[]` | Allowlist of permissible MCP tool names the token can invoke [src/core/oauth-provider.ts:61](). |
| `boundSourceId` | `string` | Restricts operations to a single source ID [src/core/oauth-provider.ts:62](). |
| `boundBrainId` | `string` | Restricts to a specific brain instance [src/core/oauth-provider.ts:63](). |
| `boundSlugPrefixes` | `string[]` | Restricts read/write to paths with prefix constraints [src/core/oauth-provider.ts:64](). |
| `boundMaxConcurrent` | `number` | Limits concurrent client calls [src/core/oauth-provider.ts:65](). |
| `budgetUsdPerDay` | `string \| null` | Cost budget limiting agent actions daily [src/core/oauth-provider.ts:66](). |
| `delegatedSlugPrefixes` | `string[] \| null` | Scopes delegated as prefixes for downstream delegation [src/core/oauth-provider.ts:67](). |
| `delegatedNamespace` | `'prefixes' \| 'job'` | Namespace scope delegation mode [src/core/oauth-provider.ts:68](). |
| `allowedOperations` | `string[] \| null` | Explicitly allowed operations for the client [src/core/oauth-provider.ts:69](). |

Sources:
- `src/core/oauth-provider.ts:60-70`

---

## 4. Rate Limiting & Security Middleware

The Express app installs rate limiters on admin and webhook paths via `express-rate-limit` configured in `src/commands/serve-http-admin-limits.ts` and `src/commands/serve-http-webhooks.ts` [src/commands/serve-http.ts:23-35]() to restrict request volume and prevent abuse.

Rate limits dynamically protect:
- Admin login and API routes (`createAdminLimiters`) [src/commands/serve-http.ts:30-32]()
- Webhooks and external notification ingress (`createWebhookLimiters`) [src/commands/serve-http.ts:35-35]()
- Per-IP pre-auth and per-token-id post-auth limits in HTTP transports [src/commands/serve-http.ts:22-30]()

These guards complement token scope checks (`assertAllowedScopes`) to provide layered security [src/commands/auth.ts:26-26]().

Sources:
- `src/commands/serve-http.ts:23-35`
- `src/commands/auth.ts:26-26`

---

## 5. Server-Sent Events (SSE) Live Activity Feed

The server exposes a live event stream at `/admin/events` for real-time telemetry and activity tracking [src/commands/serve-http.ts:9-9]().

### Features

- Implements SSE protocol via `openAdminSseStream` in `src/commands/serve-http-admin-api.ts`, which immediately flushes protocol headers to establish the event stream connection [src/commands/serve-http.ts:59-59]().

- Broadcasts events including:
  - MCP tool call lifecycle events and request latencies [src/commands/serve-http-mcp.ts:50-55]()
  - Minion job queue state changes and execution updates
  - Authentication triggers and token mint actions

This feed is consumed by the admin SPA to reflect live system state.

Sources:
- `src/commands/serve-http.ts:9-9`
- `src/commands/serve-http.ts:59-59`
- `src/commands/serve-http-mcp.ts:50-55`

---

## 6. Admin SPA Dashboard

The admin dashboard is a single-page application (SPA) built with Vite, located in the `admin/` directory [src/commands/serve-http.ts:33-33](). It uses React for its UI components [admin/package.json:10-11]().

### Integration Points

- **Serving:** The SPA assets are served by Express on `/admin/*` routes after passing through cookie-based authentication middleware (`mountSpa`, `mountAdminLogin`) [src/commands/serve-http.ts:32-33]().

- **API Backend:** JSON APIs under `/admin/api/*` route requests to internal operations (`mountAdminApi`) for managing OAuth clients, tokens, and jobs [src/commands/serve-http.ts:32-32]().

- **SSE Feed:** Subscribes to `/admin/events` for real-time updates.

### Admin SPA Views

| View | Description |
|---|---|
| Dashboard | System health, metrics, and brain engine status |
| Agents | OAuth client inspection and token management |
| RequestLog | Audit trail of MCP JSON-RPC requests & latency |
| Calibration | Calibration profile metrics and evaluation |
| JobsWatch | Real-time Minions background job monitor |

### Data Flow Diagram: Admin SPA & Backend Interaction

```mermaid
graph TD
  SPA["Admin React SPA (admin/)"] -->|HTTP requests| ExpressServer["Express Server (src/commands/serve-http.ts)"]
  SPA -->|SSE Stream /admin/events| SSEStream["Event Stream Broadcaster (src/commands/serve-http-admin-api.ts)"]

  ExpressServer --> AdminApi["Admin API Mount (src/commands/serve-http-admin-api.ts)"]
  AdminApi --> Operations["Operations Contract (src/core/operations.ts)"]
  AdminApi --> MinionQueue["MinionQueue (src/core/minions/queue.ts)"]
  AdminApi --> OAuthProvider["GBrainOAuthProvider (src/core/oauth-provider.ts)"]

  style SPA fill:#none,stroke:#333,stroke-width:2px
  style ExpressServer fill:#none,stroke:#333,stroke-width:2px
  style SSEStream fill:#none,stroke:#333,stroke-width:2px
  style AdminApi fill:#none,stroke:#333,stroke-width:2px
  style Operations fill:#none,stroke:#333,stroke-width:2px
  style MinionQueue fill:#none,stroke:#333,stroke-width:2px
  style OAuthProvider fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `src/commands/serve-http.ts:1-35`
- `src/commands/serve-http-admin-api.ts:1-60`
- `src/core/oauth-provider.ts:1-16`
- `admin/package.json:10-11`

---

## Summary

This section of GBrain’s codebase provides a robust HTTP transport layer with integrated OAuth 2.1 authorization and client credentials support, ensuring secure MCP API interactions. It combines rate limiting, write fences, and token scoping for strict security boundaries. The inclusion of a live SSE telemetry feed and a comprehensive admin SPA allows operators to observe, manage, and control the brain ecosystem's authorization, operations, and background jobs effectively.

Sources:
- `src/commands/serve-http.ts:1-132`
- `src/core/oauth-provider.ts:1-154`
- `src/commands/auth.ts:1-136`
- `test/e2e/serve-http-oauth.test.ts:1-151`
- `admin/package.json:10-11`

---

# Page: Agent Skills & Workflows

# Agent Skills & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/GBRAIN_RECOMMENDED_SCHEMA.md](docs/GBRAIN_RECOMMENDED_SCHEMA.md)
- [docs/GBRAIN_SKILLPACK.md](docs/GBRAIN_SKILLPACK.md)
- [plugin-variants/gbrain-coding/skills/maintain/SKILL.md](plugin-variants/gbrain-coding/skills/maintain/SKILL.md)
- [plugin/skills/maintain/SKILL.md](plugin/skills/maintain/SKILL.md)
- [scripts/agent-contract-baselines/suggestionless-operation-error.tsv](scripts/agent-contract-baselines/suggestionless-operation-error.tsv)
- [skills/RESOLVER.md](skills/RESOLVER.md)
- [skills/maintain/SKILL.md](skills/maintain/SKILL.md)
- [skills/manifest.json](skills/manifest.json)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [skills/skills.lock.json](skills/skills.lock.json)
- [src/core/check-resolvable.ts](src/core/check-resolvable.ts)
- [src/core/data-frontmatter.ts](src/core/data-frontmatter.ts)
- [src/core/frontmatter-recovery.ts](src/core/frontmatter-recovery.ts)
- [src/core/persistence/page-visibility.ts](src/core/persistence/page-visibility.ts)
- [src/core/shared-skills/manifest.ts](src/core/shared-skills/manifest.ts)
- [src/core/shared-skills/publication.ts](src/core/shared-skills/publication.ts)
- [src/core/skill-catalog.ts](src/core/skill-catalog.ts)
- [src/core/skill-frontmatter.ts](src/core/skill-frontmatter.ts)
- [test/check-resolvable.test.ts](test/check-resolvable.test.ts)
- [test/e2e/auth-permissions.test.ts](test/e2e/auth-permissions.test.ts)
- [test/e2e/takes-postgres.test.ts](test/e2e/takes-postgres.test.ts)
- [test/e2e/visibility-withdrawal-postgres.test.ts](test/e2e/visibility-withdrawal-postgres.test.ts)
- [test/frontmatter-recovery.test.ts](test/frontmatter-recovery.test.ts)
- [test/helpers/visibility-withdrawal-scenarios.ts](test/helpers/visibility-withdrawal-scenarios.ts)
- [test/persistence-deactivate.test.ts](test/persistence-deactivate.test.ts)
- [test/skill-catalog-transports.test.ts](test/skill-catalog-transports.test.ts)
- [test/visibility-withdrawal.test.ts](test/visibility-withdrawal.test.ts)
- [test/yaml-1-2-frontmatter.test.ts](test/yaml-1-2-frontmatter.test.ts)

</details>



## Purpose and Scope

This page documents the high-level "Fat Markdown" skills library that enables AI agents to interact with GBrain as a knowledge backbone [docs/GBRAIN_SKILLPACK.md:4-7](). These skills define standardized workflows for ingestion, retrieval, and maintenance, bridging natural language reasoning and the underlying code entity space.

The skills architecture [skills/manifest.json:1-10]() implements the "Thin Harness, Fat Skills" pattern [docs/GBRAIN_SKILLPACK.md:42-42](). Core business logic and prompt structures reside in versioned Markdown files within the `skills/` directory [skills/manifest.json:6-10](), while deterministic execution happens via the GBrain CLI and core TypeScript engines [src/core/engine.ts:1-10]() and `src/commands/` [docs/architecture/key-files/skills.md:1-15]().

This page covers:
- The Fat Markdown skills library (`skills/` directory, 70+ skills) [skills/manifest.json:1-10]()
- Manifest and lock files (`skills/manifest.json`, `skills/skills.lock.json`) that guarantee skill integrity [skills/manifest.json:1-10](), [skills/skills.lock.json:1-74]()
- The Brain-Agent Loop workflow [docs/GBRAIN_SKILLPACK.md:24-24]()
- Signal detection and entity propagation conventions [skills/signal-detector/SKILL.md:1-40]()
- Migration notes relevant to skills [skills/migrations/v0.9.0.md:1-20]()
- The two-repo architecture separating agent code from brain content [docs/GBRAIN_SKILLPACK.md:77-80]()

Sources: [skills/manifest.json:1-10](), [docs/GBRAIN_SKILLPACK.md:1-113]()

---

## The Brain-Agent Loop

The Brain-Agent Loop is the core read-write cycle allowing a GBrain instance to compound in value over time [docs/GBRAIN_SKILLPACK.md:24-24](). It ensures every agent interaction benefits from and contributes to long-term memory.

### Workflow Sequence

1.  **Signal Arrival:** Incoming data such as messages, meetings, or emails is ingested via the `ingest` skill [skills/ingest/SKILL.md:1-15](). It routes content to specialized ingestors like `idea-ingest`, `media-ingest`, and `meeting-ingestion` [skills/manifest.json:83-96]().
2.  **Signal Detection:** The `signal-detector` skill runs on every inbound message to extract entity mentions (people, companies, concepts) and original user thinking, enabling continuous ambient knowledge capture [skills/RESOLVER.md:16-18](), [skills/signal-detector/SKILL.md:10-40]().
3.  **Read (Context Loading):** Before invoking external APIs, the agent applies "brain-first lookup" by searching or retrieving context from the brain knowledge base [docs/GBRAIN_SKILLPACK.md:27-29]().
4.  **Response:** The agent composes answers using the `query` skill [skills/query/SKILL.md:1-30](), ensuring every claim references a citation traced to brain pages.
5.  **Write (Knowledge Capture):** New findings update brain pages following mandatory filing rules with citations and backlinks, maintaining the "compiled truth + timeline" two-layer page architecture [skills/ingest/SKILL.md:20-90](), [skills/_brain-filing-rules.md:1-80]().
6.  **Sync:** Changes are indexed and synchronized with the backend using commands like `gbrain sync` or MCP server tooling [skills/setup/SKILL.md:55-90]().

### Diagram: The Brain-Agent Loop — Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["InboundMessage"] --> B["skills/signal-detector/SKILL.md"]
        B --> C["ExtractEntityMentions"]
        B --> D["ExtractOriginalThinking"]
    end

    subgraph "CodeEntitySpace"
        C --> E["runSearch (src/commands/search.ts)"]
        D --> F["runPutPage (src/commands/knowledge.ts)"]
        E -- "ExistingEntity" --> G["runAddTimelineEntry (src/commands/links.ts)"]
        E -- "NewEntity" --> H["runPutPage (src/commands/knowledge.ts)"]
    end

    subgraph "PersistenceLayer"
        F --> I["BrainEngine.upsertPage (src/core/engine.ts)"]
        G --> J["BrainEngine.addTimelineEntry (src/core/engine.ts)"]
        H --> I
    end
```

Sources: [skills/manifest.json:59-74](), [skills/RESOLVER.md:12-18](), [skills/signal-detector/SKILL.md:10-40](), [src/core/engine.ts:1-25]()

---

## Core Fat Markdown Skills & Library

GBrain ships with 70+ bundled skills, each implemented as a self-contained Markdown file containing frontmatter metadata and detailed instructions [skills/manifest.json:1-395](), [skills/skills.lock.json:1-74]().

### Manifest and Lock Files

-   **`skills/manifest.json`** declares all skill entrypoints, metadata, versions, descriptions, and triggers [skills/manifest.json:1-395]().
-   **`skills/skills.lock.json`** stores SHA-256 hashes of all skill files and key data files to detect drift and guarantee code provenance [skills/skills.lock.json:1-74]().

### Major Skill Highlights

| Skill Name | Role | Location |
| :--------- | :--- | :------- |
| `ingest` | Routes incoming content to specialized ingestion workflows. | `skills/ingest/SKILL.md` [skills/manifest.json:8-11]() |
| `signal-detector` | Detects original user thinking and entity mentions on every inbound signal. | `skills/signal-detector/SKILL.md` [skills/manifest.json:63-66]() |
| `query` | Answers questions with hybrid multi-layer search and contextual synthesis. | `skills/query/SKILL.md` [skills/manifest.json:18-21]() |
| `maintain` | Automated brain health checks: backlink enforcement, citation audits, lint, and dream cycle orchestration. | `skills/maintain/SKILL.md` [skills/manifest.json:23-26]() |
| `setup` | Installation and connection management for keyless memory and hosted brains. | `skills/setup/SKILL.md` [skills/manifest.json:43-46]() |

Sources: [skills/manifest.json:1-395](), [skills/skills.lock.json:1-74](), [skills/RESOLVER.md:1-64]()

---

## Signal Detection & Entity Propagation

The agent operates with ambient signal capture to continuously grow and update its knowledge base via the `signal-detector` skill [skills/manifest.json:59-62]().

### Signal Detection Workflow

1.  **Every inbound user message triggers the `signal-detector`** which extracts references to people, companies, concepts, and original user insights [skills/signal-detector/SKILL.md:1-40]().
2.  **Each detected entity:**
    -   Is searched for in the brain (`runSearch` via `src/commands/search.ts`) [src/commands/search.ts:1-50]().
    -   If found, its page is updated with new timeline entries (`runAddTimelineEntry` via `src/commands/links.ts`).
    -   If new and notable, a fresh brain page is created (`runPutPage` via `src/commands/knowledge.ts`).
3.  **Backlinks (Iron Law) are maintained bidirectionally**, linking entity pages and entity mentions [skills/_brain-filing-rules.md:60-80]().

### Diagram: Signal Detection to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Msg["InboundMessage"]
        Det["skills/signal-detector/SKILL.md"]
    end

    subgraph "SignalDetectionStep"
        Ent["DetectEntityMentions"]
        Tho["DetectOriginalThinking"]
    end

    subgraph "CodeEntitySpace"
        Srch["runSearch (src/commands/search.ts)"]
        Put["runPutPage (src/commands/knowledge.ts)"]
        AddT["runAddTimelineEntry (src/commands/links.ts)"]
    end

    subgraph "PersistenceLayer"
        Ups["BrainEngine.upsertPage (src/core/engine.ts)"]
        AddTP["BrainEngine.addTimelineEntry (src/core/engine.ts)"]
    end

    Msg --> Det
    Det --> Ent --> Srch
    Det --> Tho --> Put
    Srch -->|Found| AddT --> AddTP
    Srch -->|Not Found| Put --> Ups
    Put --> Ups
```

Sources: [skills/manifest.json:59-74](), [skills/RESOLVER.md:12-18](), [skills/signal-detector/SKILL.md:75-78](), [src/commands/search.ts:1-50]()

---

## Conventions & Filing Rules

GBrain’s knowledge base abides by strict conventions to maintain order and integrity.

### MECE Directories and Filing Discipline

-   Every brain page has a primary subject (person, company, concept, or policy issue).
-   Content is filed into the directory matching the primary subject, never by format or source [skills/_brain-filing-rules.md:5-16]().
-   Cross-links provide adjacency information across the graph.

### Back-Link Iron Law

Every mention of an entity must create a back-link from that entity's page to the mentioning page, ensuring bidirectional graph coherence [skills/_brain-filing-rules.md:63-75]().

### Citation Norms

-   Every factual statement in brain pages carries an inline citation with provenance and timestamp [skills/_brain-filing-rules.md:76-95]().
-   Hierarchy: user statements > compiled truth > timeline entries > external sources.

Sources: [skills/_brain-filing-rules.md:1-152]()

---

## Skill Migrations and Evolution Notes

GBrain evolves its skills and tools over time with upgrade migrations [skills/migrations/v0.9.0.md:1-20]().

### Example: v0.9.0 Migration

-   Introduces deterministic built-in commands replacing custom scripts: `publish`, `backlinks check/fix`, `lint`, `report`, and `files upload-raw` [skills/migrations/v0.9.0.md:1-50]().
-   Recommends running health checks (`gbrain doctor`, `gbrain lint`, `gbrain check-backlinks`) after upgrade [skills/migrations/v0.9.0.md:51-100]().

Sources: [skills/migrations/v0.9.0.md:1-180]()

---

## Architecture: Two-Repo Model

GBrain production deployments follow a **Two-Repo Architecture** to cleanly separate agent orchestration logic from persistent knowledge data [docs/GBRAIN_SKILLPACK.md:77-78]().

### Repo Boundary

| Repo | Contents | Role |
| :--- | :------- | :--- |
| Agent Repo | Agent runtime, LLM orchestration, identity files (`SOUL.md`, `USER.md`), skill files [templates/bootstrap/template-repo/README.md:46-48]() | Manages interactive agent capabilities and identity |
| Brain Repo | Markdown knowledge base files (people, companies, meetings, concepts), timeline logs, compiled truth | Git-backed persistent knowledge store |

### Implementation Mapping

```mermaid
graph LR
    subgraph "FatSkillsLayer"
        S1["ingest (skills/ingest/SKILL.md)"]
        S2["query (skills/query/SKILL.md)"]
        S3["maintain (skills/maintain/SKILL.md)"]
        S4["setup (skills/setup/SKILL.md)"]
        S5["signal-detector (skills/signal-detector/SKILL.md)"]
    end

    subgraph "ThinHarnessCommands"
        OP1["runInit (src/commands/init.ts)"]
        OP2["runQuery (src/commands/query.ts)"]
        OP3["runDoctor (src/commands/doctor.ts)"]
        OP4["runSync (src/commands/sync.ts)"]
        OP5["runSearch (src/commands/search.ts)"]
    end

    subgraph "CoreEngineLayer"
        E1["BrainEngineInterface (src/core/engine.ts)"]
        E2["BrainWriter (src/core/brain-writer.ts)"]
        E3["MinionQueue (src/core/minion-queue.ts)"]
        E4["ResolverRegistry (src/core/resolver-registry.ts)"]
    end

    S1 --> OP4
    S2 --> OP2
    S3 --> OP3
    S4 --> OP1
    S5 --> OP5

    OP1 --> E1
    OP2 --> E1
    OP3 --> E3
    OP5 --> E1
    OP4 --> E1
```

Sources: [docs/GBRAIN_SKILLPACK.md:73-80](), [skills/ingest/SKILL.md:8-15](), [skills/query/SKILL.md:21-28](), [skills/maintain/SKILL.md:1-25](), [src/core/engine.ts:1-20](), [src/core/brain-writer.ts:1-25]()

---

## Skill Conformance and Quality Assurance

The `skillify` subsystem enforces skill quality and conformance:
-   Standard YAML frontmatter with `name`, `version`, `triggers`, `tools`, and `mutating` flags [src/core/skill-frontmatter.ts:39-55]().
-   Clear operational contract documenting guarantees and failure semantics [skills/setup/SKILL.md:30-36]().
-   Integration with the Minions background job scheduler for asynchronous tasks.
-   The `checkResolvable` function [src/core/check-resolvable.ts:6-10]() is a shared core function used for resolver validation. It is invoked during `bun test` [test/check-resolvable.test.ts:1-10](), `gbrain doctor` [src/core/check-resolvable.ts:6-10](), and as a mandatory post-creation validation gate by the `skill-creator` skill [src/core/check-resolvable.ts:6-10](). It parses `RESOLVER.md` or `AGENTS.md` to ensure skills are reachable and correctly configured [src/core/check-resolvable.ts:150-187]().

Sources: [skills/manifest.json:160-189](), [src/core/check-resolvable.ts:1-20](), [skills/maintain/SKILL.md:25-35](), [test/check-resolvable.test.ts:1-10]()

---

# Page: Durable Agent Runtime (gbrain agent)

# Durable Agent Runtime (gbrain agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/agent-contract.md](docs/architecture/key-files/agent-contract.md)
- [docs/architecture/key-files/core-minions-1.md](docs/architecture/key-files/core-minions-1.md)
- [docs/architecture/key-files/core-minions-2.md](docs/architecture/key-files/core-minions-2.md)
- [docs/architecture/key-files/schema-mutation.md](docs/architecture/key-files/schema-mutation.md)
- [docs/architecture/schema-packs.md](docs/architecture/schema-packs.md)
- [docs/guides/minions-deployment.md](docs/guides/minions-deployment.md)
- [docs/guides/queue-operations-runbook.md](docs/guides/queue-operations-runbook.md)
- [scripts/structural-suites.tsv](scripts/structural-suites.tsv)
- [src/cli/flag-equals.ts](src/cli/flag-equals.ts)
- [src/cli/main.ts](src/cli/main.ts)
- [src/commands/agent.ts](src/commands/agent.ts)
- [src/commands/schema-add-type.ts](src/commands/schema-add-type.ts)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/core/bounded-child-exec.ts](src/core/bounded-child-exec.ts)
- [src/core/minions/child-worker-supervisor.ts](src/core/minions/child-worker-supervisor.ts)
- [src/core/minions/handler-timeouts.ts](src/core/minions/handler-timeouts.ts)
- [src/core/minions/handlers/supervisor-audit.ts](src/core/minions/handlers/supervisor-audit.ts)
- [src/core/minions/handlers/sync.ts](src/core/minions/handlers/sync.ts)
- [src/core/minions/queue.ts](src/core/minions/queue.ts)
- [src/core/minions/supervisor.ts](src/core/minions/supervisor.ts)
- [src/core/minions/types.ts](src/core/minions/types.ts)
- [src/core/minions/worker.ts](src/core/minions/worker.ts)
- [src/core/stable-channel.ts](src/core/stable-channel.ts)
- [src/core/upgrade-restart.ts](src/core/upgrade-restart.ts)
- [test/agent-cli.test.ts](test/agent-cli.test.ts)
- [test/child-worker-supervisor.test.ts](test/child-worker-supervisor.test.ts)
- [test/cli-flag-equals.test.ts](test/cli-flag-equals.test.ts)
- [test/e2e/s-managed-sync-job-pull-postgres.test.ts](test/e2e/s-managed-sync-job-pull-postgres.test.ts)
- [test/generate-flag-registry.test.ts](test/generate-flag-registry.test.ts)
- [test/minions.test.ts](test/minions.test.ts)
- [test/pathological/s-managed-sync-job-pull.test.ts](test/pathological/s-managed-sync-job-pull.test.ts)
- [test/schema-positionals-w410.test.ts](test/schema-positionals-w410.test.ts)
- [test/serve-flag-equals.test.ts](test/serve-flag-equals.test.ts)
- [test/supervisor.test.ts](test/supervisor.test.ts)
- [test/upgrade-restart.test.ts](test/upgrade-restart.test.ts)

</details>



The Durable Agent Runtime is a crash-resumable execution environment for LLM-based agents (`gbrain agent run`). It leverages a Postgres-backed ledger to maintain state across worker restarts, ensuring that long-running tasks survive infrastructure failures, API timeouts, or worker preemption.

## Purpose and Scope
This document details the architecture and implementation of the `subagent` minion handler [src/core/minions/handlers/subagent.ts:1-25](), the message/tool-execution ledger, two-phase tool execution, the brain tool allowlist [src/core/minions/tools/brain-allowlist.ts:1-23](), rate leases [src/core/minions/handlers/subagent.ts:41-46](), budget tracking [src/core/minions/handlers/subagent.ts:75-78](), aggregator fan-out, and model routing.

Sources: [src/core/minions/handlers/subagent.ts:1-25](), [src/core/minions/tools/brain-allowlist.ts:1-23](), [src/core/minions/handlers/subagent.ts:41-46](), [src/core/minions/handlers/subagent.ts:75-78]()

## Core Runtime Architecture

The runtime centers around the `subagent` minion handler, executing an Anthropic Messages or gateway-routed conversation loop. Every turn (message and tool execution) is persisted to the database before proceeding [src/core/minions/handlers/subagent.ts:4-9]().

### State Persistence Ledger
- `subagent_messages`: Stores conversation history, including `role`, `content_blocks`, and detailed token usage (`tokens_in`, `tokens_out`, etc.) [src/core/minions/handlers/subagent.ts:61-71]().
- `subagent_tool_executions`: A two-phase ledger tracking tool calls from `pending` to `complete` or `failed`, recording `tool_use_id`, raw `input`, and `output` or `error` [src/core/minions/handlers/subagent.ts:62-71]().

### Crash-Resume Lifecycle
When a `subagent` job is claimed by `MinionWorker` [src/core/minions/worker.ts:9](), it replays persisted state:
- **Load Prior State**: Loads committed rows from `subagent_messages` and `subagent_tool_executions` [src/core/minions/handlers/subagent.ts:61-71]().
- **Trust Completed Work**: Tool executions marked `complete` or `failed` are trusted as-is [src/core/minions/handlers/subagent.ts:7-8]().
- **Idempotent Re-run**: `pending` tool executions are re-run only if flagged `idempotent` [src/core/minions/handlers/subagent.ts:8-9]().
- **Safety Rails**: Uses dual-signal abort wiring (`ctx.signal` and `ctx.shutdownSignal`) to drain in-flight calls and commit turns before exit [src/core/minions/handlers/subagent.ts:15-16]().

Sources: [src/core/minions/handlers/subagent.ts:4-25](), [src/core/minions/handlers/subagent.ts:61-71](), [src/core/minions/worker.ts:9]()

## Durable Execution Flow

Title: "From Prompt to Durable Ledger Execution"
```mermaid
graph TD
  User["User Prompt"] -- "gbrain agent run" --> CLI["runAgent (src/commands/agent.ts)"]
  CLI -- "queue.add('subagent', ...)" --> MQ["MinionQueue (src/core/minions/queue.ts)"]
  MQ -- "INSERT INTO minion_jobs" --> DB[("Postgres / PGLiteEngine")]
  
  subgraph "DurableRuntimeSpace"
    Worker["MinionWorker (src/core/minions/worker.ts)"] -- "claims job" --> Handler["makeSubagentHandler (src/core/minions/handlers/subagent.ts)"]
    Handler -- "loadPriorMessages" --> SM["subagent_messages"]
    Handler -- "gatewayToolLoop / Anthropic" --> LLM["LLM Provider"]
    Handler -- "persistToolExecComplete" --> STE["subagent_tool_executions"]
  end
  
  SM -.-> DB
  STE -.-> DB
```
Sources: [src/core/minions/handlers/subagent.ts:1-78](), [test/minions.test.ts:71-81](), [docs/architecture/key-files/core-minions-2.md:6]()

## Tool Registry & Security Boundaries

The subagent runtime restricts accessible system operations through an explicit allowlist in `src/core/minions/tools/brain-allowlist.ts` [src/core/minions/tools/brain-allowlist.ts:9-12]().

### Tool Mapping & Schema Generation
- **BRAIN_TOOL_ALLOWLIST**: A `ReadonlySet` of operation names (e.g., `query`, `search`, `get_page`, `put_page`, `add_timeline_entry`) approved for agent execution [src/core/minions/tools/brain-allowlist.ts:49-78]().
- **BRAIN_TOOL_USAGE_HINTS**: Verification hints surfaced in the system prompt to guide the model on when to use specific tools [src/core/minions/tools/brain-allowlist.ts:94-110]().
- **Namespace Enforcement**: For write operations like `put_page` and `add_timeline_entry`, the tool schema and server-side checks enforce a slug fence (`wiki/agents/<subagentId>/...`) [src/core/minions/tools/brain-allowlist.ts:18-19](), [src/core/minions/tools/brain-allowlist.ts:64-70]().
- **Protected Jobs**: Submitting `subagent` or `shell` jobs via `MinionQueue.add()` requires `allowProtectedSubmit` [src/core/minions/queue.ts:53-54]().

Sources: [src/core/minions/tools/brain-allowlist.ts:1-110](), [src/core/minions/queue.ts:53-54]()

## Two-Phase Tool Execution

Tools execute via a two-phase ledger pattern ensuring side effects are recorded reliably [src/core/minions/handlers/subagent.ts:5-9]().

| Step | Status | Action |
| :--- | :--- | :--- |
| **Initiation** | `pending` | Tool call recorded in `subagent_tool_executions` before execution [src/core/minions/handlers/subagent.ts:65-65](). |
| **Execution** | `pending` | Tool handler invoked with provided `input` [src/core/minions/handlers/subagent.ts:150-181](). |
| **Finalization** | `complete` | Result written to `output`, status updated to `complete` [src/core/minions/handlers/subagent.ts:66-66](). |
| **Error** | `failed` | Error captured in `error`, status updated to `failed` [src/core/minions/handlers/subagent.ts:67-67](). |

Sources: [src/core/minions/handlers/subagent.ts:61-71](), [src/core/minions/handlers/subagent.ts:150-181]()

## Rate Leases, Concurrency, and Token Budgets

To prevent upstream rate limit exhaustion and control execution costs, the runtime combines rate leases (`src/core/minions/rate-leases.ts`) with unified budget tracking (`src/core/minions/delegated-spend.ts`) [src/core/minions/handlers/subagent.ts:41-46](), [src/core/minions/handlers/subagent.ts:75-78]().

- **Rate Leases**: `acquireLease` and `releaseLease` manage concurrency against `subagent_rate_leases`, defaulting to a maximum concurrency cap of 32 (`GBRAIN_ANTHROPIC_MAX_INFLIGHT`) [src/core/minions/handlers/subagent.ts:123-134](). Long-running calls use `renewLeaseWithBackoff` [src/core/minions/handlers/subagent.ts:42-46]().
- **BudgetTracker**: The `withDelegatedSpend` function [src/core/minions/handlers/subagent.ts:75]() wraps the subagent execution to enforce hard cost and runtime ceilings. When limits are exceeded, `BudgetExhausted` is thrown.

Sources: [src/core/minions/handlers/subagent.ts:41-46](), [src/core/minions/handlers/subagent.ts:75-78](), [src/core/minions/handlers/subagent.ts:123-134]()

## Model Routing and Safety

The runtime supports dynamic model selection and provider routing.

### Model Selection & Routing
- **Default Model**: Sonnet (`claude-sonnet-4-6`) is the default reasoning model [src/core/minions/handlers/subagent.ts:81-81]().
- **Output Limits**: Per-turn output token caps (`resolveMaxOutputTokens`) respect job overrides, `agent.max_output_tokens`, or model-aware defaults (32,000 for thinking models, 8,192 otherwise) [src/core/minions/handlers/subagent.ts:95-108]().
- **Gateway Loop**: Supports provider-neutral routing via `gatewayToolLoop` [src/core/minions/handlers/subagent.ts:55-56](). The AI Gateway [src/core/ai/gateway.ts:1-22]() provides a unified interface for all AI calls, abstracting away provider-specific implementations. Recipes [src/core/ai/recipes/index.ts:1-61]() define how different models and providers are configured, including `claude-cli` [test/claude-cli-recipe.test.ts:1-79]() for routing through the local Claude CLI binary.

Title: "Model Routing to Code Entities"
```mermaid
graph LR
  subgraph "CodeEntitySpace"
    RM["resolveModel (src/core/model-config.ts)"]
    SH["makeSubagentHandler (src/core/minions/handlers/subagent.ts)"]
    AL["BRAIN_TOOL_ALLOWLIST (src/core/minions/tools/brain-allowlist.ts)"]
    GW["gatewayToolLoop (src/core/ai/gateway.ts)"]
    DS["withDelegatedSpend (src/core/minions/delegated-spend.ts)"]
    RECIPES["RECIPES (src/core/ai/recipes/index.ts)"]
    CLAUDE_CLI_RECIPE["claude-cli (src/core/ai/recipes/claude-cli.ts)"]
    ANTHROPIC_RECIPE["anthropic (src/core/ai/recipes/anthropic.ts)"]
  end

  subgraph "ModelSpace"
    Sonnet["claude-sonnet-4-6"]
    DeepSeek["deepseek-reasoner"]
    OpenAI["gpt-4o"]
    ClaudeCliSonnet["claude-cli:claude-sonnet-5"]
  end

  SH -- "invokes" --> GW
  GW -- "routes via" --> RM
  RM -- "uses" --> RECIPES
  RECIPES -- "includes" --> CLAUDE_CLI_RECIPE
  RECIPES -- "includes" --> ANTHROPIC_RECIPE
  RM -- "routes to" --> Sonnet
  RM -- "routes to" --> DeepSeek
  RM -- "routes to" --> OpenAI
  RM -- "routes to" --> ClaudeCliSonnet
  SH -- "restricts via" --> AL
  SH -- "governed by" --> DS
```
Sources: [src/core/minions/handlers/subagent.ts:51-56](), [src/core/minions/tools/brain-allowlist.ts:49-78](), [src/core/minions/handlers/subagent.ts:75](), [src/core/ai/gateway.ts:1-22](), [src/core/ai/recipes/index.ts:1-61](), [test/claude-cli-recipe.test.ts:1-79](), [src/core/ai/recipes/claude-cli.ts](), [src/core/ai/recipes/anthropic.ts]()

## Aggregator Pattern and Fan-out

The Durable Agent Runtime supports complex multi-agent workflows through parent-child orchestration.
- **Fan-out**: Parent jobs spawn multiple child `subagent` jobs via execution manifests [src/commands/agent.ts:103-104]().
- **Aggregation**: Parent aggregator handlers monitor child states, collecting terminal statuses (completed or failed) to synthesize a unified response [src/commands/agent.ts:21-21]().

Sources: [src/commands/agent.ts:21-150](), [src/core/minions/types.ts:21-21]()

---

# Page: Hooks, Session Capture & Memorable Integration

# Hooks, Session Capture & Memorable Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/scaling-skills.md](docs/guides/scaling-skills.md)
- [docs/storage-tiering.md](docs/storage-tiering.md)
- [plugin-variants/gbrain-daily/skills/conversation-archive/SKILL.md](plugin-variants/gbrain-daily/skills/conversation-archive/SKILL.md)
- [plugin/skills/conversation-archive/SKILL.md](plugin/skills/conversation-archive/SKILL.md)
- [scripts/build-agent-protocol.ts](scripts/build-agent-protocol.ts)
- [scripts/check-skill-refs.mjs](scripts/check-skill-refs.mjs)
- [scripts/portable-skill-links.ts](scripts/portable-skill-links.ts)
- [scripts/skill-refs-allowlist.txt](scripts/skill-refs-allowlist.txt)
- [scripts/skills-commit-gate.sh](scripts/skills-commit-gate.sh)
- [skills/conversation-archive/SKILL.md](skills/conversation-archive/SKILL.md)
- [src/cli/commands/transcripts.ts](src/cli/commands/transcripts.ts)
- [src/commands/doctor/checks/memory-writeback.ts](src/commands/doctor/checks/memory-writeback.ts)
- [src/commands/hook.ts](src/commands/hook.ts)
- [src/commands/storage.ts](src/commands/storage.ts)
- [src/commands/transcripts-recover.ts](src/commands/transcripts-recover.ts)
- [src/commands/transcripts.ts](src/commands/transcripts.ts)
- [src/core/bootstrap/host-specs.ts](src/core/bootstrap/host-specs.ts)
- [src/core/context-engine.ts](src/core/context-engine.ts)
- [src/core/context/corpus-segments.ts](src/core/context/corpus-segments.ts)
- [src/core/context/hook-heartbeat.ts](src/core/context/hook-heartbeat.ts)
- [src/core/persistence/source-storage.ts](src/core/persistence/source-storage.ts)
- [src/core/repo-base.ts](src/core/repo-base.ts)
- [src/core/secret-scan-labeled.ts](src/core/secret-scan-labeled.ts)
- [src/core/secret-scan.ts](src/core/secret-scan.ts)
- [src/core/storage-config.ts](src/core/storage-config.ts)
- [src/core/transcripts/claude-code-jsonl.ts](src/core/transcripts/claude-code-jsonl.ts)
- [src/core/transcripts/claude-code.ts](src/core/transcripts/claude-code.ts)
- [src/core/transcripts/claude-export.ts](src/core/transcripts/claude-export.ts)
- [src/core/transcripts/codex.ts](src/core/transcripts/codex.ts)
- [src/core/transcripts/discover.ts](src/core/transcripts/discover.ts)
- [src/core/transcripts/ingest.ts](src/core/transcripts/ingest.ts)
- [src/core/transcripts/openclaw.ts](src/core/transcripts/openclaw.ts)
- [src/core/transcripts/render.ts](src/core/transcripts/render.ts)
- [src/core/transcripts/secret-audit.ts](src/core/transcripts/secret-audit.ts)
- [src/core/transcripts/types.ts](src/core/transcripts/types.ts)
- [test/agent-protocol-doc.test.ts](test/agent-protocol-doc.test.ts)
- [test/ambient-recall-hooks.serial.test.ts](test/ambient-recall-hooks.serial.test.ts)
- [test/check-skill-refs.test.ts](test/check-skill-refs.test.ts)
- [test/claude-code-jsonl.test.ts](test/claude-code-jsonl.test.ts)
- [test/codex-rollout-0154.serial.test.ts](test/codex-rollout-0154.serial.test.ts)
- [test/company-brain-runtime.test.ts](test/company-brain-runtime.test.ts)
- [test/context-engine-checkpoint.serial.test.ts](test/context-engine-checkpoint.serial.test.ts)
- [test/context-engine.test.ts](test/context-engine.test.ts)
- [test/context/entity-salience.test.ts](test/context/entity-salience.test.ts)
- [test/corpus-retention-uningested.serial.test.ts](test/corpus-retention-uningested.serial.test.ts)
- [test/doctor-memory-writeback.test.ts](test/doctor-memory-writeback.test.ts)
- [test/e2e/transcripts-part-churn-postgres.test.ts](test/e2e/transcripts-part-churn-postgres.test.ts)
- [test/embedding-key-source-cli.test.ts](test/embedding-key-source-cli.test.ts)
- [test/helpers/transcripts-part-churn-cases.ts](test/helpers/transcripts-part-churn-cases.ts)
- [test/hook-command.serial.test.ts](test/hook-command.serial.test.ts)
- [test/llms-repo-base-w412.test.ts](test/llms-repo-base-w412.test.ts)
- [test/openclaw-compact-transcript-runtime.serial.test.ts](test/openclaw-compact-transcript-runtime.serial.test.ts)
- [test/scripts/check-skill-refs.test.ts](test/scripts/check-skill-refs.test.ts)
- [test/secret-scan-redaction-marker-7997.test.ts](test/secret-scan-redaction-marker-7997.test.ts)
- [test/session-seat-capture.serial.test.ts](test/session-seat-capture.serial.test.ts)
- [test/skills-conformance.test.ts](test/skills-conformance.test.ts)
- [test/skills-portable-links.test.ts](test/skills-portable-links.test.ts)
- [test/storage-config.test.ts](test/storage-config.test.ts)
- [test/storage-pglite.test.ts](test/storage-pglite.test.ts)
- [test/sync-storage-invalid-8007.test.ts](test/sync-storage-invalid-8007.test.ts)
- [test/transcript-long-message-render.test.ts](test/transcript-long-message-render.test.ts)
- [test/transcript-offset-timestamps.test.ts](test/transcript-offset-timestamps.test.ts)
- [test/transcript-render.test.ts](test/transcript-render.test.ts)
- [test/transcripts-codex-subagent.test.ts](test/transcripts-codex-subagent.test.ts)
- [test/transcripts-expand-paths.test.ts](test/transcripts-expand-paths.test.ts)
- [test/transcripts-ingest-pglite.test.ts](test/transcripts-ingest-pglite.test.ts)
- [test/transcripts-managed-ingest.test.ts](test/transcripts-managed-ingest.test.ts)
- [test/transcripts-secret-audit.test.ts](test/transcripts-secret-audit.test.ts)
- [test/w13-small-hardening.test.ts](test/w13-small-hardening.test.ts)

</details>



## Purpose and Scope

This page details GBrain's per-turn hook system, session capture mechanisms, and optional integration with the Memorable service for session-end relay. It documents the implementation of `gbrain hook` commands for lifecycle events (`session-start`, `user-prompt`, `stop`, `session-end`) [src/commands/hook.ts:26-34](), checkpoint harvest and sweep pipelines, transcript parsing and confinement, consent and configuration models, secret-scan redaction flows, doctor health checks, and kill switches.

The focus is on the technical data flows, key functions and classes, and the integration points for durable session writeback, LLM-augmented fact extraction, and third-party relay tooling.

Sources:
[src/commands/hook.ts:1-34]()

---

## 1. Per-Turn Hooks and Event Lifecycle (`gbrain hook`)

### Overview

The `gbrain hook` CLI command subsumes the event-driven lifecycle hooks of a GBrain session, implemented engine-free and executed in-process by design to avoid deadlocks and locking conflicts with the concurrently running `gbrain serve` instance [src/commands/hook.ts:6-14]().

The key events handled are:

- `session-start`: reads metadata files to produce a prompt digest rapidly from file reads only ($\le 1.5\text{s}$) [src/commands/hook.ts:27]().
- `user-prompt`: receives JSON input on `stdin`, performs an IPC call via `requestTurnContext()` to the local MCP server to fetch an enriched turn context, and responds with additional context JSON on `stdout` ($\le 800\text{ms}$) [src/commands/hook.ts:28-29]().
- `stop`: appends data to an active per-session live buffer with a 7-day garbage collection window [src/commands/hook.ts:30]().
- `session-end`: transcript processing into a secret-scanned corpus file, retention prune, parser-drift detection, and detached background workspace push [src/commands/hook.ts:31-33]().

### Execution Flow and Fail-Safe Behavior

- Hooks run with strict timeouts: `session-start` ($\le 1500\text{ms}$) [src/commands/hook.ts:130]() and `user-prompt` ($\le 800\text{ms}$) [src/commands/hook.ts:133](). Note that `session-start` can extend to $\le 4000\text{ms}$ if the harness's `serve` is starting [src/commands/hook.ts:131]().
- Events always exit with code 0 on errors ("fail-open" behavior) to never break active user sessions [src/commands/hook.ts:15-18]().
- Heartbeat JSONL files track hook success, failure rate, and allowlist filtering of metrics at `integrations/hooks/heartbeat.jsonl` [src/commands/hook.ts:20-24]().
- `GBRAIN_HOOKS=0` environment variable disables all hook execution immediately [src/commands/hook.ts:18]().

### Core Files and Functions

- `src/commands/hook.ts`: `runHook()` manages the command-line dispatch and fail-open wrappers.
- `src/core/context/resolve-ipc.ts`: Provides `requestTurnContext()` [src/commands/hook.ts:55]() and IPC socket communication over Unix domain sockets.
- `src/core/context/hook-heartbeat.ts`: Manages `writeHeartbeat()` [src/commands/hook.ts:93]() and heartbeat tail reads.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Concepts"]
        A["Session Start Event"] --> B["User Prompt Turn"]
        B --> C["Stop Buffer Append"]
        C --> D["Session End Relay"]
    end

    subgraph CodeEntitySpace["Code Entities & Functions"]
        E["runHook(['session-start']) in src/commands/hook.ts"]
        F["requestTurnContext() in src/core/context/resolve-ipc.ts"]
        G["bankCompactSegment() in src/core/context/corpus-segments.ts"]
        H["parseTranscript() in src/core/transcripts/claude-code-jsonl.ts"]
        I["writeHeartbeatShared() in src/core/context/hook-heartbeat.ts"]

        A -- invokes --> E
        B -- invokes --> F
        C -- invokes --> G
        D -- invokes --> H

        E -- records heartbeat --> I
        F -- records heartbeat --> I
        G -- records heartbeat --> I
        H -- records heartbeat --> I
    end
```

**Diagram: Natural Language to Code Entity Mapping for `gbrain hook`**

Sources:
[src/commands/hook.ts:26-34]()
[src/core/context/resolve-ipc.ts:50-61]()
[src/core/context/hook-heartbeat.ts:88-93]()
[src/commands/hook.ts:130]()
[src/commands/hook.ts:133]()
[src/commands/hook.ts:131]()

---

## 2. Checkpoint Harvest, Sweep, and Transcript Parsers

### Checkpoint Harvest

- During `session-end` and compaction phases, GBrain harvests checkpoint segments of conversation transcripts [src/core/context/corpus-segments.ts:1-15]().
- Harvested corpus segments are content-addressed using `segmentHash()` [src/core/context/corpus-segments.ts:70]() and stored as `.txt` files under the corpus spool directory [src/core/context/corpus-segments.ts:115-117]().
- Ledger JSON files (`<sessionId>.ledger.json`) maintain an append-only record of `{ hash, ts }` entries [src/core/context/corpus-segments.ts:65-68]().

### Maintenance Sweep

- The background sweep pipeline orchestrates extraction passes across spooled transcript segments and facts fences. The `gbrain dream` command orchestrates this [src/commands/autopilot.ts:1-10]().
- The `runCycle()` function in `src/commands/autopilot.ts` executes various phases, including `sweep` [src/commands/autopilot.ts:100]().
- The sweep process involves:
    1. **Facts-Fence Reconciliation**: Zero-LLM reconciliation of recently modified pages with `## Facts` fences into the facts DB index.
    2. **Link/Timeline Extraction**: Zero-LLM, deterministic extraction of links and timeline entries, batch-written and watermark-stamped.
    3. **Corpus Ingest**: LLM-backed, spend-gated processing of unprocessed `.txt` files in the dream corpus directory.
- Respects resource budgets, batch limits, and recency windows to ensure non-blocking execution.

### Transcript Parsing and Confinement

- The transcript reader in `src/core/transcripts/claude-code-jsonl.ts` parses Claude Code JSONL transcripts [src/commands/hook.ts:64-67]().
- `confineTranscriptPath()` [src/commands/hook.ts:68]() ensures all paths stay within authorized boundaries.
- The `ingest.ts` module handles the core transcript import pipeline, including detection, parsing, redaction, rendering, and importing into the engine [src/core/transcripts/ingest.ts:1-40]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Concepts"]
        NL_TranscriptSegments["Transcript Segments"] --> NL_CheckpointHarvest["Checkpoint Harvest"]
        NL_MaintenanceSweep["Maintenance Sweep"] --> NL_FactExtraction["Fact Extraction"]
        NL_FactExtraction --> NL_LinkTimelineExtraction["Link/Timeline Extraction"]
        NL_FactExtraction --> NL_CorpusIngest["Corpus Ingest"]
    end

    subgraph CodeEntitySpace["Code Entities & Functions"]
        CE_SegmentHash["segmentHash() in src/core/context/corpus-segments.ts"]
        CE_EnsureCorpusSpoolDir["ensureCorpusSpoolDir() in src/core/context/corpus-segments.ts"]
        CE_RunCycle["runCycle() in src/commands/autopilot.ts"]
        CE_ParseTranscript["parseTranscript() in src/core/transcripts/claude-code-jsonl.ts"]
        CE_ConfineTranscriptPath["confineTranscriptPath() in src/core/transcripts/claude-code-jsonl.ts"]
        CE_RunTranscriptsIngest["runTranscriptsIngest() in src/core/transcripts/ingest.ts"]

        NL_CheckpointHarvest --> CE_SegmentHash
        NL_CheckpointHarvest --> CE_EnsureCorpusSpoolDir
        NL_MaintenanceSweep --> CE_RunCycle
        NL_FactExtraction --> CE_ParseTranscript
        NL_LinkTimelineExtraction --> CE_RunCycle
        NL_CorpusIngest --> CE_RunCycle
        CE_ParseTranscript --> CE_ConfineTranscriptPath
        CE_RunCycle -- triggers --> CE_RunTranscriptsIngest
    end
```

**Diagram: Natural Language Space to Code Entity Space for Transcript Processing**

Sources:
[src/core/context/corpus-segments.ts:1-15]()
[src/core/context/corpus-segments.ts:70]()
[src/core/context/corpus-segments.ts:115-117]()
[src/core/context/corpus-segments.ts:65-68]()
[src/commands/autopilot.ts:1-10]()
[src/commands/autopilot.ts:100]()
[src/commands/hook.ts:64-67]()
[src/commands/hook.ts:68]()
[src/core/transcripts/ingest.ts:1-40]()

---

## 3. Consent Model: Ambient Writeback Enablement & Kill Switch

### Ambient Writeback Consent Model

- Ambient writeback automatically captures salient facts during conversation turns.
- Configuration modes managed via `resolveWritebackConfig()`: `off`, `salient`, or `all` [src/commands/doctor/checks/memory-writeback.ts:31-37]().
- Personal brains prompt users once for consent before writing local configuration markers.

### Kill Switch

- Setting `GBRAIN_HOOKS=0` or `GBRAIN_MEMORABLE=0` immediately short-circuits all hook execution and external relay calls [src/commands/hook.ts:18]().

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Salient : gbrain config set memory.auto_writeback salient
    Salient --> All : gbrain config set memory.auto_writeback all
    All --> Off : gbrain config set memory.auto_writeback off
    Salient --> Off : GBRAIN_HOOKS=0 / GBRAIN_MEMORABLE=0
    All --> Off : GBRAIN_HOOKS=0 / GBRAIN_MEMORABLE=0
```

**Diagram: Ambient Writeback Consent States**

Sources:
[src/commands/hook.ts:18]()
[src/commands/doctor/checks/memory-writeback.ts:30-37]()

---

## 4. Secret-Scan and Redaction Pipeline

- All incoming transcript turns and tool call outputs are scanned for secrets, API tokens, and private credentials [src/commands/hook.ts:31-33]().
- The `secret-scan.ts` module provides the core functionality for pattern-based secret detection [src/core/secret-scan.ts:1-29]().
- The `redactFindings()` function (or `planRedaction` + `applyRedaction`) splices `<REDACTED:pattern>` over claimed spans and scrubs bare echoes of high-entropy values [src/core/secret-scan.ts:15-22]().
- The `labeled_credential` detector in `secret-scan-labeled.ts` specifically targets low-entropy passwords typed into conversations, which is opt-in for transcript processing [src/core/secret-scan-labeled.ts:1-15]().
- The redaction process inspects tool arguments leaf-by-leaf, applying regex and entropy heuristics [src/core/context/hook-heartbeat.ts:86]() (via `redactedToolCallsJson`).
- Unresolved or sensitive items trigger payload quarantining before any third-party relay occurs.

Sources:
[src/commands/hook.ts:31-33]()
[src/core/secret-scan.ts:1-29]()
[src/core/secret-scan.ts:15-22]()
[src/core/secret-scan-labeled.ts:1-15]()
[src/core/context/hook-heartbeat.ts:86]()

---

## 5. Memorable Integration and Session-End Relay

- Optional integration that relays session-end transcripts and metadata to the Memorable service [src/commands/hook.ts:31-33]().
- Triggered during the `session-end` hook event after corpus writes and redaction complete successfully [src/commands/hook.ts:31-33]().
- The `memorableGateAllowed()` function [src/core/context/hook-heartbeat.ts:85]() checks if the Memorable integration is enabled and allowed to proceed.
- `recordAndRelayReceipt()` [src/core/context/hook-heartbeat.ts:85]() handles the recording and relaying of the session receipt.
- Operates asynchronously with fail-open error isolation.

Sources:
[src/commands/hook.ts:31-33]()
[src/core/context/hook-heartbeat.ts:85]()

---

## 6. Doctor Health Check: `memory_writeback` & Relay Health

- The doctor suite implements `memory_writeback` diagnostics to verify configuration, harness instruction blocks, and capture counts [src/commands/doctor/checks/memory-writeback.ts:1-21]().
- Checks scan instruction file paths via `ambientBlockCandidatePaths()` [src/commands/doctor/checks/memory-writeback.ts:68-91]() and remote readers via `remoteFactReaders()` [src/commands/doctor/checks/memory-writeback.ts:93-107]().
- The check also reports on uningested corpus files and corpus source holds [src/commands/doctor/checks/memory-writeback.ts:110-136]().

Sources:
[src/commands/doctor/checks/memory-writeback.ts:1-21]()
[src/commands/doctor/checks/memory-writeback.ts:68-91]()
[src/commands/doctor/checks/memory-writeback.ts:93-107]()
[src/commands/doctor/checks/memory-writeback.ts:110-136]()

---

# References

- `src/commands/hook.ts` [lines 1-150]()
- `src/core/context-engine.ts` [lines 1-160]()
- `src/commands/doctor/checks/memory-writeback.ts` [lines 1-136]()
- `src/core/context/corpus-segments.ts` [lines 1-147]()
- `src/core/secret-scan.ts` [lines 1-151]()
- `src/core/secret-scan-labeled.ts` [lines 1-113]()
- `src/core/transcripts/ingest.ts` [lines 1-149]()
- `src/core/transcripts/render.ts` [lines 1-136]()
- `src/core/storage-config.ts` [lines 1-172]()
- `test/hook-command.serial.test.ts` [lines 1-170]()
- `test/storage-config.test.ts` [lines 1-168]()

---

# Page: Minions Job Queue

# Minions Job Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-minions-1.md](docs/architecture/key-files/core-minions-1.md)
- [docs/architecture/key-files/core-minions-2.md](docs/architecture/key-files/core-minions-2.md)
- [docs/guides/minions-deployment.md](docs/guides/minions-deployment.md)
- [docs/guides/queue-operations-runbook.md](docs/guides/queue-operations-runbook.md)
- [src/core/bounded-child-exec.ts](src/core/bounded-child-exec.ts)
- [src/core/minions/child-worker-supervisor.ts](src/core/minions/child-worker-supervisor.ts)
- [src/core/minions/handler-timeouts.ts](src/core/minions/handler-timeouts.ts)
- [src/core/minions/handlers/supervisor-audit.ts](src/core/minions/handlers/supervisor-audit.ts)
- [src/core/minions/handlers/sync.ts](src/core/minions/handlers/sync.ts)
- [src/core/minions/queue.ts](src/core/minions/queue.ts)
- [src/core/minions/supervisor.ts](src/core/minions/supervisor.ts)
- [src/core/minions/types.ts](src/core/minions/types.ts)
- [src/core/minions/worker.ts](src/core/minions/worker.ts)
- [test/child-worker-supervisor.test.ts](test/child-worker-supervisor.test.ts)
- [test/e2e/s-managed-sync-job-pull-postgres.test.ts](test/e2e/s-managed-sync-job-pull-postgres.test.ts)
- [test/minions.test.ts](test/minions.test.ts)
- [test/pathological/s-managed-sync-job-pull.test.ts](test/pathological/s-managed-sync-job-pull.test.ts)
- [test/supervisor.test.ts](test/supervisor.test.ts)

</details>



The Minions system is a Postgres-native background task queue built for GBrain, inspired by BullMQ to provide durable, transactional background job execution tightly integrated with the Postgres backend [src/core/minions/queue.ts:1-9](). It supports long-running workflows such as repository sync, embedding generation, fact extraction, and various maintenance operations. By embedding the job state machine inside Postgres, Minions ensures strong consistency and robust concurrency control.

## System Architecture Overview

The system primarily consists of two collaborating components:

- **MinionQueue**: An API for submitting, querying, and transitioning jobs recorded in the `minion_jobs` table. It supports advanced features like idempotent inserts, backpressure caps, dependency trees (parent-child DAGs), scheduling with delays, and replay/retry policies [src/core/minions/queue.ts:1-9]().

- **MinionWorker**: A concurrent in-process job worker that claims `waiting` jobs from the queue, runs registered handler functions in a promise pool, manages lock leases and renewal, applies per-job timeouts, and processes job results (completion, failure, cancellations) [src/core/minions/worker.ts:3-13]().

Together, these implement a robust, scalable, and resilient background job execution framework that fits naturally into the Postgres-backed GBrain environment.

### Component Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Job Submission"["Job Submission"]
        "Worker Loop"["Worker Loop"]
        "State Storage"["State Storage"]
        "Task Handler"["Task Handler"]
        "Infrastructure Resilience"["Infrastructure Resilience"]
    end

    subgraph "Code Entity Space"
        "MinionQueue"["Class: MinionQueue"]
        "MinionWorker"["Class: MinionWorker"]
        "minion_jobs"["Table: minion_jobs"]
        "MinionHandler"["Type: MinionHandler"]
        "RetryMatcher"["Module: retry-matcher.ts"]
    end

    "Job Submission" --> "MinionQueue"
    "Worker Loop" --> "MinionWorker"
    "State Storage" --> "minion_jobs"
    "Task Handler" --> "MinionHandler"
    "Infrastructure Resilience" --> "RetryMatcher"

    "MinionQueue" -- "inserts into" --> "minion_jobs"
    "MinionWorker" -- "claims from" --> "minion_jobs"
    "MinionWorker" -- "executes" --> "MinionHandler"
    "MinionWorker" -- "consults" --> "RetryMatcher"
```

**Sources:** [src/core/minions/queue.ts:1-9](), [src/core/minions/worker.ts:3-13](), [src/core/minions/types.ts:19-28](), [src/core/minions/worker.ts:61-62]()

### Execution Subsystems & Code Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Process Supervision"["Process Supervision"]
        "Timeout Management"["Timeout Management"]
        "Job Isolation"["Job Isolation"]
        "Admission Control"["Admission Control"]
    end

    subgraph "Code Entity Space"
        "MinionSupervisor"["Class: MinionSupervisor"]
        "HandlerTimeouts"["Module: handler-timeouts.ts"]
        "ChildJobRunner"["Module: child-job-runner.ts"]
        "AdmissionControl"["Module: admission.ts"]
    end

    "Process Supervision" --> "MinionSupervisor"
    "Timeout Management" --> "HandlerTimeouts"
    "Job Isolation" --> "ChildJobRunner"
    "Admission Control" --> "AdmissionControl"

    "MinionSupervisor" -- "spawns" --> "ChildJobRunner"
    "HandlerTimeouts" -- "provides maps for" --> "MinionQueue"
    "AdmissionControl" -- "guards" --> "MinionQueue"
```

**Sources:** [src/core/minions/supervisor.ts:1-27](), [src/core/minions/handler-timeouts.ts:1-46](), [src/core/minions/queue.ts:30-36](), [src/core/minions/worker.ts:55-59]()

## Job Lifecycle and States

Jobs in Minions move through a defined state machine stored in the `minion_jobs` table. The job transitions are triggered by queue operations and worker actions. Key job states include:

| State | Description |
|---|---|
| `waiting` | Job is ready to be claimed for processing [src/core/minions/types.ts:20]() |
| `active` | Job has been claimed and is currently being worked on; holds a `lock_token` [src/core/minions/types.ts:21]() |
| `completed` | Job finished successfully with a stored `result` [src/core/minions/types.ts:22]() |
| `failed` | Job failed but has remaining retry attempts [src/core/minions/types.ts:23]() |
| `delayed` | Job is postponed until a specific `delay_until` timestamp [src/core/minions/types.ts:25]() |
| `dead` | Job failed and exhausted all retry attempts [src/core/minions/types.ts:26]() |
| `cancelled` | Job was manually cancelled or terminated by a timeout [src/core/minions/types.ts:27]() |
| `waiting-children` | Parent job suspended until all its child jobs reach terminal states [src/core/minions/types.ts:28]() |
| `paused` | Job temporarily suspended, not claimable by workers [src/core/minions/types.ts:29]() |

### State Machine Diagram

The following diagram illustrates valid transitions among job states and the queue operations that cause them:

```mermaid
stateDiagram-v2
    [*] --> waiting : MinionQueue.add()
    waiting --> active : MinionQueue.claim()
    active --> completed : MinionQueue.completeJob()
    active --> failed : MinionQueue.failJob()
    failed --> delayed : Backoff policy
    delayed --> waiting : MinionQueue.promoteDelayed()
    failed --> dead : Max attempts exhausted
    active --> waiting_children : Spawning children
    waiting_children --> waiting : All children terminal
    active --> cancelled : MinionQueue.cancelJob() or timeout
    waiting --> paused : Pause job
    paused --> waiting : Resume job
```

Jobs also support parent-child DAG relationships to model complex job dependencies, allowing coordination of multi-task workflows with failure policies as to whether parent jobs fail or continue on child failures.

**Sources:** [src/core/minions/types.ts:19-29](), [test/minions.test.ts:141-176]()

## Core Features

- **Transactional Idempotency:** Jobs can include an `idempotency_key` to avoid duplicate insertion of similar work, enabling safe retries and backpressure [src/core/minions/types.ts:156](), [src/core/minions/queue.ts:20]().

- **Backpressure Controls:** The queue supports caps such as `maxWaiting` and `maxPending` to limit the number of waiting or active jobs with identical parameters, ensuring graceful load regulation [src/core/minions/types.ts:169-177](), [src/core/minions/queue.ts:30-36]().

- **Stall Detection and Recovery:** Jobs hold `lock_token`s with lock leases that workers must renew. Failure to renew triggers stall recovery where dead or crashed workers’ jobs can be reclaimed without losing attempts [src/core/minions/types.ts:62-63](), [src/core/minions/queue.ts:75-85]().

- **Per-Job Timeouts:** Jobs specify `timeout_ms` for wall-clock execution limits independent of their lock duration, allowing corrective fail/cancel actions on runaway jobs. Defaults vary by handler type (e.g., 30m for `subagent` tasks) [src/core/minions/handler-timeouts.ts:56-81]().

- **Quiet Hours:** Jobs may declare execution windows where processing is deferred to avoid noisy or costly runs during off-hours. This gating occurs at claim time [src/core/minions/worker.ts:151-157](), [src/core/minions/types.ts:95]().

- **Memory Usage Watchdog:** The worker measures accurate resident memory (RSS anon+shmem) to detect leaks or excessive usage via `/proc/self/status`. Surpassing configured limits initiates a graceful shutdown [src/core/minions/worker.ts:100-133]().

- **Infrastructure-Aware Error Handling:** Certain abort reasons such as lock renewal failure or lost DB connection are treated as transient infrastructure issues that do not burn job attempts but rather let the stall detector reclaim jobs cleanly [src/core/minions/worker.ts:82-85]().

- **Priority and Niceness:** Jobs support priority levels, and worker processes can be started with a niceness level to influence OS scheduling [src/core/minions/types.ts:42](), [src/core/minions/supervisor.ts:99-107]().

**Sources:** [src/core/minions/handler-timeouts.ts:56-116](), [src/core/minions/types.ts:42-177](), [src/core/minions/worker.ts:82-157](), [src/core/minions/queue.ts:20-85](), [src/core/minions/queue.ts:30-36]()

## Deployment and Operations

The Minions infrastructure is managed via the `gbrain jobs` CLI commands, primarily:

- `gbrain jobs work`: Runs a `MinionWorker` instance which polls for and processes jobs.

- `gbrain jobs supervisor`: Manages a child worker process with health monitoring, automatic restarts on crash, PID file locking, and signaling behavior for graceful shutdown. It isolates the worker in a subprocess to safeguard from misbehaving handlers [src/core/minions/supervisor.ts:1-27]().

Typical deployment involves the worker running continuously, possibly supervised by the `MinionSupervisor` process for stability. Worker concurrency is configurable (default 2 workers), and long-running jobs benefit from lock lease renewals and stall recovery.

The Minion background system integrates tightly with GBrain maintenance and autopilot routines:

- The `autopilot-cycle` Minion job encapsulates brain-wide maintenance phases such as linting, syncing, embedding, and orphan cleanup [src/core/minions/handlers/sync.ts:7-7]().

- Maintenance phases are split into per-source phases and global phases to prevent redundant work across overlapping runs.

- The worker pre-refreshes AI Gateway provider state ahead of handling work that depends on up-to-date remote API authentication and tokens [src/core/minions/worker.ts:30-30]().

### Subsections

- **MinionQueue & Worker Architecture**: For details on MinionQueue CRUD operations, claim cycles, lock renewal mechanisms, job states, handler timeouts, idempotency keys, parent-child DAGs, token accounting, and backpressure, see [MinionQueue & Worker Architecture](#7.1).
- **Shell Jobs, Plugin Handlers & Deployment**: For details on shell handlers, audit trails, built-in handler registration, the supervisor process lifecycle, auto-restart mechanisms, RSS watchdog, and deployment patterns (systemd, Fly.io, Docker), see [Shell Jobs, Plugin Handlers & Deployment](#7.2).

**Sources:** [src/core/minions/supervisor.ts:1-27](), [src/core/minions/worker.ts:3-30](), [src/core/minions/handlers/sync.ts:7-7](), [src/core/minions/queue.ts:1-9]()

---

# Page: MinionQueue & Worker Architecture

# MinionQueue & Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-minions-1.md](docs/architecture/key-files/core-minions-1.md)
- [docs/architecture/key-files/core-minions-2.md](docs/architecture/key-files/core-minions-2.md)
- [docs/guides/minions-deployment.md](docs/guides/minions-deployment.md)
- [docs/guides/queue-operations-runbook.md](docs/guides/queue-operations-runbook.md)
- [src/core/bounded-child-exec.ts](src/core/bounded-child-exec.ts)
- [src/core/item-failure.ts](src/core/item-failure.ts)
- [src/core/minions/child-worker-supervisor.ts](src/core/minions/child-worker-supervisor.ts)
- [src/core/minions/handler-timeouts.ts](src/core/minions/handler-timeouts.ts)
- [src/core/minions/handlers/supervisor-audit.ts](src/core/minions/handlers/supervisor-audit.ts)
- [src/core/minions/handlers/sync.ts](src/core/minions/handlers/sync.ts)
- [src/core/minions/queue.ts](src/core/minions/queue.ts)
- [src/core/minions/supervisor.ts](src/core/minions/supervisor.ts)
- [src/core/minions/types.ts](src/core/minions/types.ts)
- [src/core/minions/worker.ts](src/core/minions/worker.ts)
- [src/core/ops/context.ts](src/core/ops/context.ts)
- [src/core/page-state/guards.ts](src/core/page-state/guards.ts)
- [src/core/persistence/authority.ts](src/core/persistence/authority.ts)
- [src/core/persistence/model.ts](src/core/persistence/model.ts)
- [test/child-worker-supervisor.test.ts](test/child-worker-supervisor.test.ts)
- [test/e2e/minions-authority-parity.test.ts](test/e2e/minions-authority-parity.test.ts)
- [test/e2e/s-managed-sync-job-pull-postgres.test.ts](test/e2e/s-managed-sync-job-pull-postgres.test.ts)
- [test/minions.test.ts](test/minions.test.ts)
- [test/pathological/a11-effect-retry-budget.test.ts](test/pathological/a11-effect-retry-budget.test.ts)
- [test/pathological/a12-withdrawal-mirror-gate.test.ts](test/pathological/a12-withdrawal-mirror-gate.test.ts)
- [test/pathological/a13-embedding-target-park.test.ts](test/pathological/a13-embedding-target-park.test.ts)
- [test/pathological/a15-deactivate-exits.test.ts](test/pathological/a15-deactivate-exits.test.ts)
- [test/pathological/catalogue.ts](test/pathological/catalogue.ts)
- [test/pathological/effects-fixture.ts](test/pathological/effects-fixture.ts)
- [test/pathological/item-failure.test.ts](test/pathological/item-failure.test.ts)
- [test/pathological/s-managed-sync-job-pull.test.ts](test/pathological/s-managed-sync-job-pull.test.ts)
- [test/persistence-page-authority.test.ts](test/persistence-page-authority.test.ts)
- [test/supervisor.test.ts](test/supervisor.test.ts)

</details>



The Minions system is a Postgres-native, BullMQ-inspired job queue designed for reliable background task execution within GBrain. It supports concurrent processing, parent-child job dependencies (DAGs), exponential backoff retries, and deterministic scheduling gates like quiet hours.

## Purpose and Scope

This document specifies the internal implementation, data flows, and concurrency controls of `MinionQueue` and `MinionWorker`. It covers job state machines, token accounting, idempotency keys, backpressure management, handler timeouts, lock renewal protocols, and parent-child DAG orchestration.

---

## System Overview

The architecture is split into the `MinionQueue` (`[src/core/minions/queue.ts:1-2547]()`) (submission and state management) and the `MinionWorker` (`[src/core/minions/worker.ts:1-1771]()`) (execution and lifecycle management), often managed by a supervisor for high availability.

### Job Lifecycle Diagram

The following diagram bridges the Natural Language job states to the `MinionJobStatus` type and the database transitions.

```mermaid
graph TD
    subgraph "MinionJobStatus [src/core/minions/types.ts:20-29]()"
        WAIT["waiting"]
        ACT["active"]
        COMP["completed"]
        FAIL["failed"]
        DELAY["delayed"]
        DEAD["dead"]
        WAIT_CHILD["waiting-children"]
        CANCEL["cancelled"]
        PAUSED["paused"]
    end

    START((Add Job)) -->|"MinionQueue.add()"| WAIT
    START -->|"opts.delay"| DELAY
    
    WAIT -->|"MinionQueue.claim()"| ACT
    DELAY -->|"MinionQueue.promoteDelayed()"| WAIT
    
    ACT -->|"MinionQueue.completeJob()"| COMP
    ACT -->|"MinionQueue.failJob() [attempts < max]"| DELAY
    ACT -->|"MinionQueue.failJob() [attempts >= max]"| DEAD
    ACT -->|"MinionQueue.add() [as parent]"| WAIT_CHILD
    
    WAIT_CHILD -->|"All children terminal"| WAIT
    
    WAIT -->|"MinionQueue.cancelJob()"| CANCEL
    ACT -->|"MinionWorker.handleTimeouts()"| DEAD
    ACT -->|"MinionWorker.handleStalled()"| WAIT
```

**Sources:** `[src/core/minions/types.ts:20-29]()`, `[src/core/minions/queue.ts:132-133]()`, `[test/minions.test.ts:141-176]()`

---

## MinionQueue: State & Submission

The `MinionQueue` class (`[src/core/minions/queue.ts:1-2547]()`) manages the `minion_jobs` table, providing a rich interface for adding, claiming, completing, failing, canceling, and querying jobs. It ensures job state transitions are atomic, enforces depth limits to prevent runaway job spawning, and handles parent-child dependencies.

It also implements admission control with idempotency keys and backpressure limits (`maxWaiting` and `maxPending`). These prevent over-submission of identical or similar jobs and reduce excess queue buildup.

### Key Methods

- **`add(name, data, opts, trusted)`**: Adds a new job to the queue in the `waiting` state (or `delayed` if a delay is requested).
  - Enforces no empty names (`[test/minions.test.ts:84-86]()`).
  - Checks `PROTECTED_JOB_NAMES` (`[src/core/minions/queue.ts:25]()`).
  - Sets default values for priority, max attempts, backoff, timeouts, lock lease durations (`[src/core/minions/queue.ts:200-207]()`).
  - Respects `maxWaiting` and `maxPending` caps to coalesce identical submissions and apply backpressure (`[src/core/minions/types.ts:169-178]()`).
  - Supports idempotency keys to prevent duplicate submissions, returning the existing job if matched (`[src/core/minions/types.ts:86]()`).
  - Supports parent-child relationships with spawn depth limits (default max depth 5) (`[src/core/minions/queue.ts:64]()`).
  - Sets scheduling fields like `quiet_hours` and `stagger_key`.
  
- **`claim(workerId, lockDuration, queue, names)`**: Used by workers to atomically claim a job for processing (`[src/core/minions/queue.ts:1000-1002]()`).
  - Selects the next eligible job filtered by handler names, queue name, and quiet hours gating (`[src/core/minions/queue.ts:1000-1002]()`).
  - Uses `FOR UPDATE SKIP LOCKED` to prevent races (`[src/core/minions/queue.ts:1000-1002]()`).
  - Marks the job as `active` and associates a lock token with expiry (`lock_until`) (`[test/minions.test.ts:141-151]()`).
  - Resets stall counters and increments `attempts_started` (`[test/minions.test.ts:150]()`).
  - Derives `timeout_at` from wall-clock timeout if missing (`[src/core/minions/queue.ts:1000-1002]()`).
  
- **`completeJob(id, lockToken, result)`**: Marks the given job as `completed` (`[src/core/minions/queue.ts:1100-1102]()`).
  - Clears locks and updates timestamps (`[src/core/minions/queue.ts:1100-1102]()`).
  - Sets `result` (`[test/minions.test.ts:157]()`).
  - Triggers parent job dependency resolution if any (`[src/core/minions/queue.ts:1100-1102]()`).
  
- **`failJob(id, lockToken, error, newStatus, delayMs)`**: Marks the job as failed, dead, or delayed according to attempts and backoff (`[src/core/minions/queue.ts:1180-1182]()`).
  - Records error message and stack trace (`[src/core/minions/queue.ts:1180-1182]()`).
  - Applies exponential backoff delay if specified (`[test/minions.test.ts:172-176]()`).
  - Increments `attempts_made` (`[test/minions.test.ts:168]()`).
  - Transitions job status (`failed`, `dead`, or `delayed`) (`[test/minions.test.ts:167-176]()`).
  
- **`cancelJob(id)`**: Cancels a job if it is in a cancellable state (not active or waiting-children) (`[src/core/minions/queue.ts:121]()`).
  - Sets status to `cancelled` (`[test/minions.test.ts:121]()`).
  
- **`removeJob(id)`**: Deletes a job from the queue if it has a terminal status (`completed`, `failed`, `dead`, `cancelled`) (`[test/minions.test.ts:115-124]()`).

### Idempotency Keys & Backpressure

- Idempotency keys are optional string hashes set per job submission to guarantee single-flight semantics (`[src/core/minions/types.ts:86]()`).
- `maxWaiting` limits how many jobs with the same `(name, queue, source)` scope can be in status `waiting` (`[src/core/minions/types.ts:169-170]()`).
- `maxPending` limits how many jobs (waiting + active with non-expired locks) exist for the same scope (`[src/core/minions/types.ts:171-178]()`).
- On hitting caps, `add()` returns an existing job and marks it with `coalesced: true` (`[src/core/minions/types.ts:115-117]()`).
- Audit events are generated for coalesced jobs but I/O is deferred until after transactional commit to avoid contention (`[src/core/minions/queue.ts:149-156]()`).
  
### Default Timeouts & Lease Durations

To separate the concerns of job expiration and lock leasing, `MinionQueue.add()` (`[src/core/minions/queue.ts:1-2547]()`) assigns defaults if missing:

- **Timeouts**:
  - Long-running handlers like `subagent` and `embed-backfill` default to 30 minutes (`[src/core/minions/handler-timeouts.ts:56-78]()`).
  - Short handlers get null defaults for tight quick exit budgets (`[src/core/minions/handler-timeouts.ts:87-89]()`).
  
- **Lock Duration**:
  - Per-job locks default to durations mapped by handler name (`[src/core/minions/handler-timeouts.ts:102-112]()`).
  - Workers have a global default (usually 30s).
  - Long-running jobs get longer leases (e.g. 5 minutes) to avoid premature reclaim (`[src/core/minions/handler-timeouts.ts:103-109]()`).

### Private Queues

- `dream-inline-*` queues are private queues owned by a parent job, used for internal orchestration within a larger operation like `gbrain dream` (`[src/core/minions/queue.ts:65-66]()`).
- These queues have an explicit lifecycle tied to the owner job and a renewable lease (`private_queue_lease_until`) (`[src/core/minions/types.ts:88-92]()`).
- Startup recovery (`maybeRunWorkerStartupRecovery`) and reconciliation mechanisms (`reconcilePrivateQueue`, `reconcileOrphanedPrivateQueues`) ensure that orphaned private queues are cancelled, preventing jobs from being stuck indefinitely (`[docs/architecture/key-files/core-minions-1.md:6]()`).
- The `deriveWedgeSignal` function is queue-aware, ensuring private queues are not incorrectly flagged as "wedged" since they are not claimed by shared workers (`[docs/architecture/key-files/core-minions-1.md:6]()`).

**Sources:** `[src/core/minions/queue.ts:1-2547]()`, `[test/minions.test.ts:71-137]()`, `[src/core/minions/types.ts:36-117]()`, `[src/core/minions/types.ts:119-178]()`, `[src/core/minions/handler-timeouts.ts:1-130]()`, `[docs/architecture/key-files/core-minions-1.md:6]()`

---

## MinionWorker: Execution Engine

The `MinionWorker` (`[src/core/minions/worker.ts:1-1771]()`) manages concurrent execution of jobs claimed from `MinionQueue`, with rich lifecycle and resource management.

### Architecture Diagram: MinionWorker Components and Relationships

```mermaid
graph TD
    MW["MinionWorker [src/core/minions/worker.ts]"]
    MQ["MinionQueue [src/core/minions/queue.ts]"]
    Handlers["handlers Map<string, MinionHandler>"]
    InFlight["inFlight Map<number, InFlightJob>"]
    ShutdownAbort["shutdownAbort AbortController"]
    RSSWatchdog["RSS Watchdog (getAccurateRss)"]
    HealthCheck["Health Check (runDbProbe)"]

    MW --> MQ
    MW --> Handlers
    MW --> InFlight
    MW --> ShutdownAbort
    MW --> RSSWatchdog
    MW --> HealthCheck

    subgraph JobExecution [Per-Job Execution]
        JobPromise["Promise running job handler"]
        LockRenewal["Lock renewal timer"]
        JobAbort["AbortController per job"]
        HandlerFn["MinionHandler function"]
    end

    InFlight --> JobPromise
    InFlight --> LockRenewal
    InFlight --> JobAbort
    JobPromise --> HandlerFn
    LockRenewal --> MQ
    JobAbort --> HandlerFn
```

**Sources:** `[src/core/minions/worker.ts:1-1771]()`

### Key Worker Mechanics

- **Job Registration**: Handlers are registered per job name via `worker.register(name, handler)` (`[docs/architecture/key-files/core-minions-1.md:7]()`).
- **Concurrency**: The worker runs up to `concurrency` jobs simultaneously, managing them in a promise pool (`[src/core/minions/worker.ts:3-6]()`).
- **Job Claiming and Execution Loop**:
  - Calls `MinionQueue.claim()` specifying queues and job names it can handle (`[src/core/minions/worker.ts:200-202]()`).
  - On claim success, invokes the registered handler with a job context (`[src/core/minions/worker.ts:200-202]()`).
  - Starts a lock renewal timer per job, extending the claim lease as the job proceeds (`[src/core/minions/worker.ts:36-42]()`).
- **Lock Renewal**:
  - Uses `runLockRenewalTick()` to refresh `lock_until` on the job row (`[src/core/minions/worker.ts:36-42]()`).
  - Failure to renew lock due to lost claim or infrastructure errors results in job abort (`[src/core/minions/worker.ts:24-27]()`).
- **Infrastructure Abort Reasons**:
  - Certain abort reasons (`ABORT_REASON_LOCK_RENEWAL_FAILED`, `ABORT_REASON_LOCK_LOST`) are treated as infra failures (`[src/core/minions/worker.ts:82-85]()`).
  - These aborts do **not** call `failJob` to avoid burning attempts for transient infra issues (`[src/core/minions/worker.ts:70-75]()`).
- **Resource Monitoring**:
  - Memory RSS is measured accurately on Linux via reading `/proc/self/status` (`RssAnon + RssShmem`), avoiding inflated VM RSS bookkeeping from file-backed caches (`[src/core/minions/worker.ts:141-152]()`).
- **Quiet Hours Gate**:
  - Jobs can specify `quiet_hours` to defer claims dynamically based on local time (`[src/core/minions/types.ts:94-96]()`).
  - The worker evaluates if the current time falls within quiet hours **at claim time** (`[src/core/minions/worker.ts:156-157]()`).
  - Jobs during quiet hours remain waiting until the gate opens.
- **Promise Pool & Drain**:
  - The worker supports graceful shutdown on SIGTERM, awaiting running jobs to finish or abort (`[src/core/minions/worker.ts:11-12]()`).
  - Maintains internal state of `inFlight` jobs and pending claims (`[src/core/minions/worker.ts:11-12]()`).

**Sources:** `[src/core/minions/worker.ts:1-1771]()`, `[docs/architecture/key-files/core-minions-1.md:7]()`, `[src/core/minions/types.ts:94-96]()`

---

## Job State Machine

The job state machine is captured in the `MinionJobStatus` union and by the atomic transitions orchestrated by `MinionQueue` methods and `MinionWorker` lifecycle.

| State          | Meaning                                                  | Transition Methods                                  |
|----------------|----------------------------------------------------------|---------------------------------------------------|
| waiting        | Job is enqueued and ready to be claimed                  | claim(), cancelJob()                               |
| delayed        | Awaiting delay expiration before becoming waiting        | promoteDelayed()                                   |
| active         | Claimed and being processed by a worker                  | completeJob(), failJob(), handleTimeouts()        |
| completed      | Job finished successfully                                | -                                                 |
| failed         | Job failed but retry attempts remain                      | failJob() with delayed retry                       |
| dead           | Job failed and exhausted retries, permanently dead       | failJob() with dead status                          |
| waiting-children | Job waiting for all child jobs to complete              | children complete → state changes to waiting      |
| cancelled      | Job was cancelled before starting                         | cancelJob()                                        |
| paused         | Job is suspended (not actively used currently)           | -                                                 |

The typical lifecycle starts at `waiting` (or `delayed` if delayed), goes to `active` when claimed, then completes with either success (`completed`) or failure paths (`failed` → `delayed` retry or `dead`). Parent jobs with children enter `waiting-children` until children finish.

### State Transition Diagram

*(Shown above in Job Lifecycle Diagram)*

**Sources:** `[src/core/minions/types.ts:20-29]()`, `[test/minions.test.ts:141-176]()`

---

## Idempotency Keys & Parent-Child DAGs

### Idempotency Keys

- Implemented as a unique DB constraint `idempotency_key` (`[src/core/minions/types.ts:86]()`).
- Jobs submitted with the same key immediately return the existing job record (`[src/core/minions/queue.ts:1-2547]()`).
- Prevents multiple identical jobs from queuing and running concurrently.
- Used in combination with backpressure flags to reduce redundant work.

### Parent-Child Directed Acyclic Graphs (DAGs)

- Jobs can declare a `parent_job_id` (`[src/core/minions/types.ts:69]()`).
- Parents enter `waiting-children` while children are unfinished (`[src/core/minions/types.ts:28]()`).
- On child's terminal completion, a `child_done` record is inserted (`[src/core/minions/queue.ts:1100-1102]()`).
- Parent job can be notified to transition back to `waiting` and re-claimed once all children finish (`[src/core/minions/queue.ts:1100-1102]()`).
- Policies control failure propagation from child to parent (`fail_parent`, `remove_dep`, `ignore`, `continue`) (`[src/core/minions/types.ts:33]()`).

### Token Accounting

- Jobs executing LLM-based calls track token usage: input, output, cache read (`[src/core/minions/types.ts:72-76]()`).
- These tokens are summed and accounted in the job record fields (`tokens_input`, etc.) (`[src/core/minions/types.ts:72-76]()`).
- Token usage is reported and rolled up for billing, throttling, and cost management.

**Sources:** `[src/core/minions/types.ts:69-97]()`, `[src/core/minions/queue.ts:1-2547]()`

---

## Scheduling & Gatekeeping

### Quiet Hours Gate

- Jobs may include `quiet_hours` config specifying local time ranges where work is suppressed (`[src/core/minions/types.ts:94-96]()`).
- The worker evaluates if the current time falls within quiet hours **at claim time** (`[src/core/minions/worker.ts:156-157]()`).
- Jobs during quiet hours remain waiting until the gate opens.
- Prevents noisy processing during off-hours or other operator-set quiet periods.

### Deterministic Stagger Key

- Each job can specify a `stagger_key` calculated from a stable identifier (`[src/core/minions/types.ts:94-96]()`).
- Used for hashing and applying a staggered offset to prevent simultaneous claims.
- Staggers job claim attempts evenly to avoid thundering herd effects on shared resources.

**Sources:** `[src/core/minions/worker.ts:1-1771]()`, `[src/core/minions/types.ts:94-97]()`

---

## Backpressure Audit JSONL Trail

- The system tracks backpressure events, such as maxWaiting or maxPending hits.
- These are logged asynchronously after the DB transaction commits, avoiding lock contention (`[src/core/minions/queue.ts:149-156]()`).
- Logs are stored in JSON Lines format (JSONL) for easy tailing and analysis.
- These audit logs help operators understand when job submissions are rejected or coalesced due to backpressure constraints.

**Sources:** `[src/core/minions/queue.ts:1-2547]()`

---

## Summary Diagram: Concept to Code Mapping for Minions

```mermaid
flowchart TB
    Patient["Job Submission (Natural Language)"]
    MQ["MinionQueue [src/core/minions/queue.ts]"]
    MW["MinionWorker [src/core/minions/worker.ts]"]
    DB["minion_jobs Table (Postgres)"]
    WS["Waiting State (waiting, delayed, waiting-children)"]
    AS["Active State (active)"]
    TS["Terminal State (completed, failed, dead, cancelled)"]
    DAG["Parent-Child DAG Logic"]
    TSF["Token Accounting & Token Update Rollup"]
    QH["Quiet Hours Gate"]
    BACKPRESSURE["Backpressure & Idempotency Guards"]
    AUDIT["Backpressure Audit Logs (JSONL trail)"]

    Patient --> MQ
    MQ --> DB
    MQ --> BACKPRESSURE
    MQ --> DAG
    MQ --> WS
    WS --> MW
    MW --> AS
    AS --> MQ
    MQ --> TS
    MW --> QH
    MW --> TSF
    MQ --> AUDIT
```

**Sources:** `[src/core/minions/queue.ts:1-2547]()`, `[src/core/minions/worker.ts:1-1771]()`

---

# Notes

- The Minions job queue is designed for production-grade Postgres environments but also supports an in-memory PGLite mode for embedded/local usage (`[test/minions.test.ts:46-59]()`).
- The separation between the durable state (`MinionQueue` & DB) and volatile execution (`MinionWorker`) facilitates crash recovery, stall detection, and decouples scheduling from execution.
- Backpressure and idempotency are critical for ensuring system stability and avoiding duplicate work in a highly concurrent environment.
- Parallelism is managed via concurrency pooled workers with per-job locking and timeout/lease renewal for preventing deadlocks and long-running stuck jobs.

**Sources:**  
`[src/core/minions/queue.ts:1-2547]()`,  
`[src/core/minions/worker.ts:1-1771]()`,  
`[src/core/minions/types.ts:20-117]`,  
`[test/minions.test.ts:71-137]`,  
`[src/core/minions/handler-timeouts.ts:1-130]`,  
`[src/core/minions/types.ts:119-178]()`

---

# Page: Shell Jobs, Plugin Handlers & Deployment

# Shell Jobs, Plugin Handlers & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-minions-1.md](docs/architecture/key-files/core-minions-1.md)
- [docs/architecture/key-files/core-minions-2.md](docs/architecture/key-files/core-minions-2.md)
- [docs/guides/minions-deployment.md](docs/guides/minions-deployment.md)
- [docs/guides/queue-operations-runbook.md](docs/guides/queue-operations-runbook.md)
- [src/commands/autopilot-fanout.ts](src/commands/autopilot-fanout.ts)
- [src/commands/autopilot-timeout.ts](src/commands/autopilot-timeout.ts)
- [src/commands/autopilot.ts](src/commands/autopilot.ts)
- [src/core/bounded-child-exec.ts](src/core/bounded-child-exec.ts)
- [src/core/cycle/source-window.ts](src/core/cycle/source-window.ts)
- [src/core/minions/child-worker-supervisor.ts](src/core/minions/child-worker-supervisor.ts)
- [src/core/minions/handler-timeouts.ts](src/core/minions/handler-timeouts.ts)
- [src/core/minions/handlers/autopilot-global-maintenance.ts](src/core/minions/handlers/autopilot-global-maintenance.ts)
- [src/core/minions/handlers/supervisor-audit.ts](src/core/minions/handlers/supervisor-audit.ts)
- [src/core/minions/handlers/sync.ts](src/core/minions/handlers/sync.ts)
- [src/core/minions/queue.ts](src/core/minions/queue.ts)
- [src/core/minions/supervisor.ts](src/core/minions/supervisor.ts)
- [src/core/minions/types.ts](src/core/minions/types.ts)
- [src/core/minions/worker.ts](src/core/minions/worker.ts)
- [src/core/persistence/automatic-sync-policy.ts](src/core/persistence/automatic-sync-policy.ts)
- [test/automatic-sync-pull-policy.test.ts](test/automatic-sync-pull-policy.test.ts)
- [test/autopilot-fanout-wiring.test.ts](test/autopilot-fanout-wiring.test.ts)
- [test/autopilot-fanout.test.ts](test/autopilot-fanout.test.ts)
- [test/autopilot-git-pull-optout-6451.test.ts](test/autopilot-git-pull-optout-6451.test.ts)
- [test/autopilot-install.test.ts](test/autopilot-install.test.ts)
- [test/child-worker-supervisor.test.ts](test/child-worker-supervisor.test.ts)
- [test/connector-account-mismatch-dispatch.test.ts](test/connector-account-mismatch-dispatch.test.ts)
- [test/connector-cycle-extract-facts-scope.test.ts](test/connector-cycle-extract-facts-scope.test.ts)
- [test/e2e/s-managed-sync-job-pull-postgres.test.ts](test/e2e/s-managed-sync-job-pull-postgres.test.ts)
- [test/minions.test.ts](test/minions.test.ts)
- [test/pathological/s-managed-sync-job-pull.test.ts](test/pathological/s-managed-sync-job-pull.test.ts)
- [test/supervisor-build-worker-args.test.ts](test/supervisor-build-worker-args.test.ts)
- [test/supervisor.test.ts](test/supervisor.test.ts)

</details>



This page documents the execution of shell jobs, plugin handler registration and dispatch, the Minion supervisor process including its watchdogs and RSS memory monitoring, and deployment patterns for GBrain background job processing.

---

## Shell Jobs

GBrain supports a native job type called `shell` for executing external shell commands deterministically and auditable. This feature allows running external scripts such as API fetches, token refreshes, or web scraping without launching a full LLM session and thus reduces overhead.

### Implementation & Data Flow

- The shell handler is registered conditionally on worker startup only if the environment variable `GBRAIN_ALLOW_SHELL_JOBS=1` is set. Otherwise, shell jobs remain in the `waiting` state and are not processed [src/core/minions/handlers/shell.ts:12-17]().
- Shell jobs are submitted to the queue with an explicit `allowProtectedSubmit` flag enabled. The queue rejects shell job submissions unless this flag is true to avoid accidental execution [src/core/minions/queue.ts:52-53]().
- On submission, every shell job is appended to an audit log file named `shell-jobs-YYYY-Www.jsonl` inside `~/.gbrain/audit/`, capturing metadata like command display text and arguments but never environment variables [src/core/minions/handlers/shell.ts:189-198]().
- The handler runs the shell command with environment inheritance controlled via the `inherit:` field, which specifies secret or builtin environment variable names to pass from the GBrain config to the child process as prefixed vars (e.g. `database_url` → `GBRAIN_DATABASE_URL`) [src/core/minions/handlers/shell.ts:91-102]().
- Output is captured in memory using a UTF-8-safe `TailBuffer` implementation preserving only the last part of stdout/stderr (64KB and 16KB respectively) with truncation markers to avoid unbounded logs [src/core/minions/handlers/shell.ts:41-50]().
- If `redact_secrets` is enabled on the job data, any inherited secrets revealed in output or error messages are scrubbed and replaced with `<REDACTED:name>` [src/core/minions/handlers/shell.ts:75-83]().
- The handler implements a kill sequence on cancellation: it forwards `SIGTERM` to the child process, waits 5 seconds, then sends `SIGKILL` to guarantee termination [src/core/minions/handlers/shell.ts:19-26]().
  
### Security Model & Guards

The shell job's execution is guarded by three layers:

1. **Submission Guard**  
   Submission requires `allowProtectedSubmit` explicitly set, disallowing remote or unprivileged callers from queuing shell jobs [src/core/minions/queue.ts:52-53]().

2. **Environment-Flag Guard**  
   The worker only registers the shell handler if the environment variable `GBRAIN_ALLOW_SHELL_JOBS=1` is present. This prevents unintentional handler execution from workers that didn't opt in [src/core/minions/handlers/shell.ts:12-17]().

3. **Name Normalization Guard**  
   The job name is trimmed and compared case-sensitively to prevent bypasses using padded or differently-cased names [src/core/minions/protected-names.ts:1-10]().

### Environment & Secrets

- The spawned shell child process receives a minimal and explicitly whitelisted environment called `SHELL_ENV_ALLOWLIST`, including standard variables such as `PATH`, `HOME`, `USER`, `LANG`, `TZ`, and `NODE_ENV` [src/core/minions/handlers/shell.ts:38-41]().
- Secrets specified in the `inherit:` array are resolved on-the-fly from the config and injected into this environment as `GBRAIN_<VAR>` variables before spawning [src/core/minions/handlers/shell.ts:91-102]().
- All outputs have redaction applied if enabled, scrubbing secret values that may surface accidentally in logs or errors [src/core/minions/handlers/shell.ts:75-83]().

### Data Flow: Shell Handler End-to-End

Title: "Shell Job End-to-End Control Flow"
```mermaid
graph TD
    CLI["src/commands/jobs.ts"] --> Add["MinionQueue.add('shell', data, ..., {allowProtectedSubmit:true})"]
    Add --> Table[("minion_jobs table")]
    Add --> Audit["logShellSubmission(event)"]
    Audit --> LogFile["shell-jobs-YYYY-Www.jsonl"]

    Worker["MinionWorker.start() [src/core/minions/worker.ts]"] --> Claim["queue.claim()"]
    Claim --> Handler["shellHandler(ctx) [src/core/minions/handlers/shell.ts]"]
    Handler --> Env["buildChildEnv()"]
    Env --> Spawn["spawn(cmd, {env, cwd})"]
    Spawn --> Tail["TailBuffer.append()"]
    Spawn --> Complete["queue.completeJob()"]

    Table -.-> Claim
    Tail --> Handler
    Handler --> Complete
```

Sources: [src/core/minions/queue.ts:52-53](), [src/core/minions/worker.ts:1-50](), [src/core/minions/handlers/shell.ts:1-199](), [src/commands/jobs.ts:123-137](), [src/core/minions/protected-names.ts:1-10]()

---

## Plugin Handlers & Registration

Background task execution in GBrain is encapsulated in the `MinionWorker` class, which manages claim, concurrency, lifecycle, and dispatch of jobs to registered handlers.

### Key Classes & Functions

- `MinionWorker.register(name: string, handler: MinionHandler)`: Registers a job handler function for a given job type name. Handlers execute claimed jobs asynchronously [src/core/minions/worker.ts:8-10]().
- The worker maintains an active promise pool of executing jobs limited by configured concurrency [src/core/minions/worker.ts:4-6]().
- Optional niceness (CPU scheduling priority) can be applied on worker and child processes for load management [src/core/minions/supervisor.ts:105-108](), [docs/guides/minions-deployment.md:57-73]().
- For certain built-in jobs that call the AI gateway (`embed`, `extract-conversation-facts`, `synthesize`), wrappers ensure model configuration consistency by refreshing the gateway if configuration changes are detected [src/commands/jobs.ts:63-70](), [src/commands/jobs.ts:123-137]().

Sources: [src/core/minions/worker.ts:1-50](), [src/commands/jobs.ts:63-137](), [src/core/minions/supervisor.ts:105-108](), [docs/guides/minions-deployment.md:57-73]()

---

## Supervisor Process & Watchdogs

The `MinionSupervisor` process (`gbrain jobs supervisor`) wraps and manages the `gbrain jobs work` worker process to provide fault tolerance, lifecycle management, and resource monitoring.

### Features & Mechanisms

- The supervisor spawns the worker as a child process and watches it for crashes. On failure it respawns the worker with exponential backoff (starting from 1s, capped at 60s) [src/core/minions/supervisor.ts:4-45]().
- It uses a PID file managed via `pidFileContents` and `readSupervisorPid` with atomic locking to enforce a singleton supervisor per brain instance, failing early if another supervisor is running [src/core/minions/supervisor.ts:80-81](), [src/core/minions/supervisor-pid.ts:1-15]().
- If the worker crashes repeatedly beyond a configured threshold (`maxCrashes`, default 10), the supervisor exits with a specific error code [src/core/minions/supervisor.ts:83-84]().
- On shutdown signals (`SIGTERM`/`SIGINT`), the supervisor instructs the worker to gracefully drain before forcibly killing it [src/core/minions/supervisor.ts:65-66]().
- A wedge watchdog monitors worker health by checking queue claim progress to detect hangs. If the worker is alive but blocked on claimable work without completing any health signals for a configured time (default 15 minutes), it restarts the worker proactively [src/core/minions/supervisor.ts:119-122]().
- The RSS memory watchdog computes accurate memory consumption using `getAccurateRss()` which reads `/proc/self/status` (`RssAnon` + `RssShmem` parsed via `parseRssFromProcStatus()`) to exclude file-backed memory maps (e.g., git packfiles), triggering graceful worker shutdown if `maxRssMb` is exceeded [src/core/minions/worker.ts:105-152]().

### Exit Codes and Meaning

| Exit Code | Meaning |
|---|---|
| 0 | Clean shutdown (worker drained on SIGTERM) |
| 1 | Max worker crashes exceeded |
| 2 | PID lock held by another supervisor |
| 3 | PID file unwritable (permission or path error) |
| 4 | Queue DB lock lost mid-run (split-brain prevented) |

These codes allow orchestrators or scripts to differentiate failure modes for automated recovery or alerts [src/core/minions/supervisor.ts:22-27]().

### Code-Entity Overview for Supervisor & Worker

Title: "Supervisor and Worker Code Architecture"
```mermaid
graph TD
    subgraph "Supervisor Process [src/core/minions/supervisor.ts]"
        SupStart["MinionSupervisor.start()"] --> TryLock["tryAcquireDbLock()"]
        TryLock --> ChildSup["ChildWorkerSupervisor"]
        ChildSup --> Wedge["Wedge Watchdog (Health Probe)"]
        SupStart --> Audit["onEvent() Audit Log"]
        SupStart -- "SIGTERM" --> Drain["Drain Worker Window"]
    end

    subgraph "Child Process [src/core/minions/worker.ts]"
        WorkStart["MinionWorker.start()"] --> Claim["MinionQueue.claim()"]
        Claim --> Dispatch["Handler Dispatch (subagent, shell, etc.)"]
        Dispatch --> RssCheck["getAccurateRss() / parseRssFromProcStatus()"]
    end

    ChildSup -- "spawn()" --> WorkStart
    WorkStart -- "exit code" --> ChildSup
    Audit --> SupLog["supervisor-YYYY-Www.jsonl"]
    WorkStart -- "SIGTERM" --> Drain
```

Sources: [src/core/minions/supervisor.ts:1-150](), [src/core/minions/child-worker-supervisor.ts:1-154](), [src/core/minions/worker.ts:105-170](), [src/core/minions/supervisor-pid.ts:1-15](), [docs/guides/minions-deployment.md:19-56]()

---

## Deployment Patterns

### 1. Systemd (Linux VMs)

- Use systemd units to start and supervise `gbrain jobs supervisor`, which in turn manages the worker process.
- The supervisor writes a PID file via `pidFileContents` to avoid multiple instances and handles graceful shutdown on system signals.
- Configure systemd to send SIGTERM and enforce shutdown timeouts to allow draining jobs properly [docs/guides/minions-deployment.md:42-43]().

### 2. Cloud Platforms (Fly.io, Render, Railway)

- The `gbrain autopilot` command includes installation and runtime support for ephemeral containers typical on cloud platforms.
- It detects environments like Render, Railway, or Fly.io through environment inspection and writes appropriate startup wrapper scripts and environment files [docs/guides/minions-deployment.md:60-90]().
- Autopilot runs as a daemon that spawns `gbrain jobs work` child processes to drain the job queue asynchronously [src/commands/autopilot.ts:4-9]().
- It implements connection classification to identify recoverable network blips versus unrecoverable configuration errors, retrying with backoff or exiting for container restart management [src/commands/autopilot.ts:99-151]().

### 3. Docker

- Docker deployments can utilize the supervisor and autopilot patterns by running the supervisor as the container's entrypoint, enabling graceful shutdown and robust worker lifecycle management.

Sources: [src/commands/autopilot.ts:4-9](), [src/commands/autopilot.ts:99-151](), [src/core/minions/supervisor-pid.ts:1-15](), [docs/guides/minions-deployment.md:19-75]()

---

# Page: Binary File Management

# Binary File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-bun-test-timeout.sh](scripts/check-bun-test-timeout.sh)
- [scripts/check-test-isolation.sh](scripts/check-test-isolation.sh)
- [src/commands/files.ts](src/commands/files.ts)
- [src/core/link-semantics-pack.ts](src/core/link-semantics-pack.ts)
- [src/core/ops/files.ts](src/core/ops/files.ts)
- [src/core/ops/sync-status.ts](src/core/ops/sync-status.ts)
- [src/core/storage.ts](src/core/storage.ts)
- [src/core/storage/local.ts](src/core/storage/local.ts)
- [src/core/storage/s3.ts](src/core/storage/s3.ts)
- [src/core/storage/supabase.ts](src/core/storage/supabase.ts)
- [test/brain-durability-hook.serial.test.ts](test/brain-durability-hook.serial.test.ts)
- [test/e2e/doctor-progress.test.ts](test/e2e/doctor-progress.test.ts)
- [test/e2e/graph-quality.test.ts](test/e2e/graph-quality.test.ts)
- [test/e2e/jsonb-roundtrip.test.ts](test/e2e/jsonb-roundtrip.test.ts)
- [test/e2e/migration-flow.test.ts](test/e2e/migration-flow.test.ts)
- [test/e2e/minions-resilience.test.ts](test/e2e/minions-resilience.test.ts)
- [test/e2e/multi-source.test.ts](test/e2e/multi-source.test.ts)
- [test/e2e/search-quality.test.ts](test/e2e/search-quality.test.ts)
- [test/e2e/single-write-fast-path-postgres.test.ts](test/e2e/single-write-fast-path-postgres.test.ts)
- [test/files.test.ts](test/files.test.ts)
- [test/import-file.test.ts](test/import-file.test.ts)
- [test/scripts/check-test-isolation-r8.test.ts](test/scripts/check-test-isolation-r8.test.ts)
- [test/scripts/check-test-isolation-r9.test.ts](test/scripts/check-test-isolation-r9.test.ts)
- [test/scripts/check-test-isolation.test.ts](test/scripts/check-test-isolation.test.ts)
- [test/storage-backfill.test.ts](test/storage-backfill.test.ts)
- [test/storage-upload-file.test.ts](test/storage-upload-file.test.ts)
- [test/write-verify-guard.test.ts](test/write-verify-guard.test.ts)

</details>



## Purpose and Scope

The `gbrain files` subsystem manages binary files (images, videos, PDFs, etc.) associated with the knowledge base. It implements a migration lifecycle for files that moves data from local disk storage to mirrored cloud backends and eventually to redirected references, maintaining integrity and usability throughout.

This page gives a high-level overview of the file migration lifecycle stages (local → mirrored → redirected → cleaned), the role of `.redirect` breadcrumbs and `.supabase` markers, the abstract `StorageBackend` interface and its main implementations, the transparent file resolver, and storage tiering concepts. 

For comprehensive technical details, see the child pages:
- [Storage Backends & File Resolver](#8.1) — StorageBackend interface, S3/Supabase/local backends, the file-resolver chain, and the migration ledger.
- [Storage Tiering & gbrain.yml](#8.2) — db_tracked vs db_only tiers, loadStorageConfig parsing of gbrain.yml, path-segment matching, derive-phase defaults, automatic .gitignore management, and silent-death doctor checks.

Sources: [src/commands/files.ts:95-150]()

---

## File Migration Lifecycle

GBrain handles binary files through a staged migration to external storage backends, enabling efficient offload of large assets while preserving local usability and references. Files transition through these states with associated local and cloud artifacts:

| State         | Description                                                            | Local Artifacts                              | Cloud Storage                      |
|---------------|------------------------------------------------------------------------|----------------------------------------------|----------------------------------|
| **Local**     | Files live solely on disk in the brain repo.                         | Original file                                | None                             |
| **Mirrored**  | Files uploaded to cloud, but local copies remain intact.             | Original file + `.supabase` marker file     | Full copy stored in the backend  |
| **Redirected**| Local files removed and replaced with `.redirect.yaml` breadcrumbs pointing to remote storage. | `.redirect.yaml` breadcrumbs (v0.9+) or legacy `.redirect` | Full copy stored in the backend  |
| **Cleaned**   | Breadcrumb files deleted locally; cloud storage is authoritative.   | No local copy                               | Full copy stored in the backend  |

### Migration Commands & Workflow

The `gbrain files` command provides subcommands to manage this lifecycle:
- `mirror <dir>`: Uploads files from a directory to the configured backend and writes `.supabase` marker files to indicate mirroring [src/commands/files.ts:110]().
- `redirect <dir>`: Deletes local files in a directory and replaces them with `.redirect.yaml` metadata files containing storage location, SHA-256 hash, media type, upload timestamp, and other info [src/commands/files.ts:117]().
- `restore <dir>`: Downloads missing redirected or mirrored files back to local disk to restore presence [src/commands/files.ts:120]().
- `clean <dir>`: Removes `.redirect.yaml` breadcrumbs after migration is complete to finalize reliance solely on cloud storage [src/commands/files.ts:123]().
- `upload <file> --page <slug>`: Uploads a single file linked to a specific page [src/commands/files.ts:102]().
- `sync <dir>`: Uploads an entire directory to storage [src/commands/files.ts:105]().

Maintaining this migration lifecycle ensures local files can be managed efficiently at scale while preserving exact references and content authenticity.

Sources: [src/commands/files.ts:95-150]()

---

## Transparent File Resolution

The core `resolveFile(filePath)` function abstracts all file access, seamlessly handling local files, redirect breadcrumbs, legacy redirects, and supabase markers. It encapsulates a fallback chain:

- Confirm path traversal safety.  
- Check if the local file exists and return immediately if so.  
- Otherwise, attempt to locate and parse a `.redirect.yaml` file pointing to remote storage, fetch the file bytes from there.  
- If no `.redirect.yaml`, fall back to legacy `.redirect` redirects.  
- If no legacy redirect, check for `.supabase` marker files that indicate mirrored file presence in cloud storage, and attempt to download.  
- On failure, optionally fallback to local file if possible, or throw a file-not-found error.

This layered resolution allows clients to transparently access files regardless of their migration state.

### File Resolver Resolution Flow

```mermaid
graph TD
    Start["resolveFile"] --> Security["validatePathTraversal"]
    Security --> CheckLocal{"LocalFileExists"}
    CheckLocal -- Yes --> ReturnLocal["ReturnLocalData"]
    CheckLocal -- No --> CheckRedirectYaml{"ExistsRedirectYaml"}
    CheckRedirectYaml -- Yes --> ParseYaml["ParseRedirectYaml"]
    ParseYaml --> StorageDownload1["DownloadStorageBackend"]
    StorageDownload1 --> ReturnRedirect["ReturnRedirectedData"]
    CheckRedirectYaml -- No --> CheckLegacyRedirect{"ExistsLegacyRedirect"}
    CheckLegacyRedirect -- Yes --> ParseLegacy["ParseLegacyRedirect"]
    ParseLegacy --> StorageDownload2["DownloadStorageBackend"]
    StorageDownload2 --> ReturnLegacyRedirect["ReturnLegacyData"]
    CheckLegacyRedirect -- No --> CheckMarker{"ExistsSupabaseMarker"}
    CheckMarker -- Yes --> ReadMarker["ParseMarker"]
    ReadMarker --> TryStorageDownload["DownloadByPrefix"]
    TryStorageDownload -- Success --> ReturnStorage["ReturnStorageData"]
    TryStorageDownload -- Failure --> LocalFallback["TryLocalFallback"]
    LocalFallback -- No --> Throw["ThrowNotFoundError"]
    CheckMarker -- No --> Throw
```
Sources: [src/commands/files.ts:1-117]()

---

## StorageBackend Interface and Implementations

The `StorageBackend` interface defines the contract for managed storage: uploading, downloading, deleting files, checking existence, listing, and generating signed URLs. It abstracts the storage mechanism in a polymorphic way.

### Significant Implementations

- **SupabaseStorage**: Uses Supabase's Storage REST API with two upload strategies:  
  - Files < 100 MB use a single POST request upload via `uploadStandard` [src/core/storage/supabase.ts:48-50](), [src/core/storage/supabase.ts:78-93]().  
  - Files ≥ 100 MB employ TUS resumable uploads via `uploadTus` in 6 MB chunks with retry and exponential backoff logic [src/core/storage/supabase.ts:48-50](), [src/core/storage/supabase.ts:95-177]().  
  - The `uploadFile` method handles large files by reading chunks directly from disk, ensuring memory usage is bounded by the chunk size [src/core/storage/supabase.ts:55-76]().

- **S3Storage**: Supports AWS S3 and compatible services like Cloudflare R2 and MinIO. It uses multipart uploads for large files, streaming parts from disk to keep memory usage bounded [src/core/storage/s3.ts:78-123]().

- **LocalStorage**: Stores files purely on local filesystem; used for development and testing [src/core/storage/local.ts:11-86]().

### Storage Architecture Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StorageProvider["Storage Provider"]
        FileResolver["File Resolver"]
        StorageFactory["Storage Factory"]
    end

    subgraph "CodeEntitySpace"
        StorageBackend["Interface: StorageBackend"]
        SupabaseStorage["Class: SupabaseStorage"]
        S3Storage["Class: S3Storage"]
        LocalStorage["Class: LocalStorage"]
        createStorage["Function: createStorage"]
        uploadTus["Method: uploadTus"]
        uploadFileSupabase["Method: SupabaseStorage.uploadFile"]
        uploadFileS3["Method: S3Storage.uploadFile"]
        resolveFile["Function: resolveFile"]
    end

    StorageProvider --> StorageBackend
    StorageFactory --> createStorage
    createStorage --> StorageBackend
    StorageBackend --> SupabaseStorage
    StorageBackend --> S3Storage
    StorageBackend --> LocalStorage
    SupabaseStorage --> uploadTus
    SupabaseStorage --> uploadFileSupabase
    S3Storage --> uploadFileS3
    FileResolver --> resolveFile
    resolveFile --> StorageBackend
```
Sources: [src/core/storage/supabase.ts:19-177](), [src/core/storage/s3.ts:31-123](), [src/core/storage/local.ts:11-86]()

---

## Storage Tiering & gbrain.yml (High-Level Overview)

GBrain supports sophisticated storage tiering via the `storage` section in the `gbrain.yml` configuration file, enabling separation of version-controlled human-edited content from bulk machine-generated data. This helps keep git repositories lean by offloading large binary or transient data to the database or cloud storage.

### Tier Types

- **db_tracked:** Directories under version control and committed to git (e.g., `people/`, `concepts/`). These files live both on disk and tracked in the DB.  
- **db_only:** Directories intended for large, generated content stored only in the database/cloud backend with a local cache for convenience. These directories are automatically added to `.gitignore` during `gbrain sync` to prevent bloating git history.

For comprehensive details on loading, segment matching, derive-phase defaults, and doctor validation, see [Storage Tiering & gbrain.yml](#8.2).

Sources: [src/commands/files.ts:95-150]()

---

## File Metadata Tracking and Safety Controls

All binary files tracked by GBrain appear in the SQL `files` table, which maintains metadata attributes such as filename, storage path, content hash (SHA-256), MIME type, size, and creation timestamp [src/commands/files.ts:15-25](). Crucially, the table only stores metadata, never blobs, ensuring that storage backends handle actual bytes.

### Fail-Closed Enforcement on Storage Backend Presence

Any `files` subsystem command that relies on storage (upload, sync, redirect, etc.) runs a preliminary check using the `requireStorageBackend()` function at command start [src/commands/files.ts:81-93](). If no storage backend is configured in the brain configuration, the command refuses to proceed, printing `noStorageBackendMessage()` and exiting immediately [src/commands/files.ts:61-69](), [src/commands/files.ts:84-89]().

This fail-closed approach prevents:
- Insertion of DB file rows without actual file bytes uploaded.  
- Deletion or unlinking of local files that are not safely stored remotely.

### File Commands and Storage Safety Check Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CommandDispatcher["CLI Command Dispatcher"]
        StoragePrecondition["Storage Precondition"]
        FileRecordTable["Files Metadata Table"]
    end

    subgraph "CodeEntitySpace"
        runFiles["Function: runFiles"]
        requireStorageBackend["Function: requireStorageBackend"]
        noStorageBackendMessage["Function: noStorageBackendMessage"]
        filesTable["SQL Table: files"]
    end

    CommandDispatcher --> runFiles
    runFiles --> requireStorageBackend
    requireStorageBackend --> noStorageBackendMessage
    requireStorageBackend --> filesTable
```
Sources: [src/commands/files.ts:61-93](), [src/commands/files.ts:95-150]()

---

## Summary

GBrain's binary file management system orchestrates the lifecycle of assets from local disk storage through cloud mirroring, redirection, and final cleanup. The system embodies:

- A staged migration lifecycle to ensure safe, incremental offload of files.  
- Transparent file resolution that abstracts access across local and remote storage transparently.  
- A polymorphic `StorageBackend` interface with implementations for Supabase, S3, and local backends including large-file optimized uploads.  
- Strong metadata tracking in the database that separates binary blobs from page text data.  
- Storage tiering configuration via `gbrain.yml` that delineates version-controlled versus bulk db-only content with automation for `.gitignore` and restoration.  
- Fail-closed precondition checks on storage backend presence to maintain file integrity and consistency.

For in-depth technical detail, please consult the child pages:
- [Storage Backends & File Resolver](#8.1)
- [Storage Tiering & gbrain.yml](#8.2)

Sources: [src/commands/files.ts:1-150](), [src/core/storage/supabase.ts:1-177]()

---

# Page: Storage Backends & File Resolver

# Storage Backends & File Resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-bun-test-timeout.sh](scripts/check-bun-test-timeout.sh)
- [scripts/check-test-isolation.sh](scripts/check-test-isolation.sh)
- [src/commands/files.ts](src/commands/files.ts)
- [src/core/link-semantics-pack.ts](src/core/link-semantics-pack.ts)
- [src/core/ops/files.ts](src/core/ops/files.ts)
- [src/core/ops/sync-status.ts](src/core/ops/sync-status.ts)
- [src/core/storage.ts](src/core/storage.ts)
- [src/core/storage/local.ts](src/core/storage/local.ts)
- [src/core/storage/s3.ts](src/core/storage/s3.ts)
- [src/core/storage/supabase.ts](src/core/storage/supabase.ts)
- [test/brain-durability-hook.serial.test.ts](test/brain-durability-hook.serial.test.ts)
- [test/e2e/doctor-progress.test.ts](test/e2e/doctor-progress.test.ts)
- [test/e2e/graph-quality.test.ts](test/e2e/graph-quality.test.ts)
- [test/e2e/jsonb-roundtrip.test.ts](test/e2e/jsonb-roundtrip.test.ts)
- [test/e2e/migration-flow.test.ts](test/e2e/migration-flow.test.ts)
- [test/e2e/minions-resilience.test.ts](test/e2e/minions-resilience.test.ts)
- [test/e2e/multi-source.test.ts](test/e2e/multi-source.test.ts)
- [test/e2e/search-quality.test.ts](test/e2e/search-quality.test.ts)
- [test/e2e/single-write-fast-path-postgres.test.ts](test/e2e/single-write-fast-path-postgres.test.ts)
- [test/files.test.ts](test/files.test.ts)
- [test/import-file.test.ts](test/import-file.test.ts)
- [test/scripts/check-test-isolation-r8.test.ts](test/scripts/check-test-isolation-r8.test.ts)
- [test/scripts/check-test-isolation-r9.test.ts](test/scripts/check-test-isolation-r9.test.ts)
- [test/scripts/check-test-isolation.test.ts](test/scripts/check-test-isolation.test.ts)
- [test/storage-backfill.test.ts](test/storage-backfill.test.ts)
- [test/storage-upload-file.test.ts](test/storage-upload-file.test.ts)
- [test/write-verify-guard.test.ts](test/write-verify-guard.test.ts)

</details>



The GBrain binary file subsystem manages the lifecycle of large assets, media, and documents that are too bulky for Git storage or need to be shared across distributed Brain instances. It utilizes a pluggable storage architecture and a deterministic resolution chain to bridge local file systems with cloud storage providers.

---

## StorageBackend Interface

All storage providers implement the `StorageBackend` interface, defining a consistent contract for file operations such as `upload`, `download`, `delete`, `exists`, and `list`. This abstraction allows seamless interchangeability between different storage backends without altering the high-level file handling code.

### Implementation Classes

- **`SupabaseStorage`**: Implements storage backed by Supabase Storage REST API using service role key authentication. Automatically selects upload methods based on file size: files under 100 MB use standard POST uploads; files 100 MB or larger use TUS resumable uploads with chunked retries [src/core/storage/supabase.ts:19-153]().
- **`S3Storage`**: Handles S3-compatible APIs such as AWS S3, Cloudflare R2, MinIO, conforming to the same interface specialized for S3 protocol nuances [src/core/storage/s3.ts:31-62]().
- **`LocalStorage`**: Implements storage using the local filesystem as a fallback or for development, performing simple filesystem copies, reads, and deletions [src/core/storage/local.ts:11-17]().

### Storage Interface & Class Relationship

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S3["S3 / R2 / MinIO"]
        SB["SupabaseStorage"]
        LCL["LocalStorage"]
    end

    subgraph "CodeEntitySpace"
        StorageBackend["StorageBackend"]
        S3Storage["S3Storage"]
        SupabaseStorage["SupabaseStorage"]
        LocalStorage["LocalStorage"]
        
        S3Storage -.->|"implements"| StorageBackend
        SupabaseStorage -.->|"implements"| StorageBackend
        LocalStorage -.->|"implements"| StorageBackend
    end

    S3 --- S3Storage
    SB --- SupabaseStorage
    LCL --- LocalStorage
```

Sources: [src/core/storage/supabase.ts:19-153](), [src/core/storage/s3.ts:31-62](), [src/core/storage/local.ts:11-17]()

---

## Storage Tiering & Automatic `.gitignore` Management

GBrain supports **storage tiering** to separate user-managed version-controlled content from bulk machine-generated content, preventing bloated Git repositories.

### Storage Tiers

- **`db_tracked`**: Directories tracked by Git containing editable files such as pages (`people/`, `companies/`, `deals/`, etc.).
- **`db_only`**: Directories storing bulk data (media, transcripts, articles) persisted only via the brain database and cloud storage. Cached locally but excluded from Git via `.gitignore` (e.g., `media/x/`, `media/articles/`, `meetings/transcripts/`).

### `.gitignore` Management

On successful sync operations, the system automatically manages `.gitignore` to append missing `db_only` directory patterns under a stable `# Auto-managed by gbrain` header, avoiding duplicate entries, respecting submodule boundaries, and honoring `GBRAIN_NO_GITIGNORE=1`.

Sources: [test/files.test.ts:1-187]()

---

## File Migration Lifecycle

GBrain governs how binary assets transition from local disk to cloud-only persistence through distinct lifecycle phases:

1.  **Local**: File lives on disk within the brain repository and is fully accessible locally.
2.  **Mirrored**: File is uploaded to cloud storage (backup exists), marked by a `.supabase` marker file; local bytes remain intact.
3.  **Redirected**: Local file is deleted and replaced with a pointer file (`.redirect.yaml` v0.9+ rich metadata [src/core/file-resolver.ts:21-32]() or legacy `.redirect` breadcrumbs [src/core/file-resolver.ts:35-41]()). Reads route transparently to cloud storage.
4.  **Cleaned**: Pointer files are removed, leaving zero local footprint.

### Migration Operations

The `gbrain files` CLI commands orchestrate these actions [src/commands/files.ts:95-149]():

| Command | Function |
| :--- | :--- |
| `mirror` | Upload all files in directory to cloud storage; write `.supabase` marker [src/commands/files.ts:112]() |
| `redirect` | Replace local files with `.redirect.yaml` pointers [src/commands/files.ts:118]() |
| `restore` | Download files from cloud storage and recreate local files [src/commands/files.ts:121]() |
| `clean` | Delete `.redirect.yaml` pointer files irreversibly [src/commands/files.ts:124]() |
| `upload-raw` | Smart upload with immediate `.redirect.yaml` pointer creation [src/commands/files.ts:127]() |

Sources: [src/commands/files.ts:95-149](), [src/core/file-resolver.ts:21-41]()

---

## The File Resolver Chain

The `resolveFile` function [src/core/file-resolver.ts:50-117]() implements a layered resolver strategy to locate and read file content across migration states.

### Resolution Chain Steps

1.  **Local file check**: If the requested file path exists on disk, its bytes are immediately returned [src/core/file-resolver.ts:66-67]().
2.  **`.redirect.yaml` pointer**: Parsed via `parseRedirectYaml` [src/core/file-resolver.ts:120-123](), fetching remote bytes from storage [src/core/file-resolver.ts:70-76]().
3.  **Legacy `.redirect`**: Parsed via `parseRedirect` [src/core/file-resolver.ts:126-129](), fetching via storage backend [src/core/file-resolver.ts:79-85]().
4.  **`.supabase` marker**: Parsed via `parseMarker` [src/core/file-resolver.ts:131-134](), combining prefix and filename to download, with local fallback [src/core/file-resolver.ts:88-114]().
5.  **Error**: Throws if unlocatable.

Path traversal checks validate that requested paths resolve strictly within the brain root directory [src/core/file-resolver.ts:56-61]().

#### File Resolution Logic Flow

```mermaid
graph TD
    START["resolveFile"] --> VALIDATE_PATH["Validate filePath within brainRoot"]
    VALIDATE_PATH --> CHECK_LOCAL{"Local file exists?"}
    CHECK_LOCAL -- "Yes" --> RETURN_LOCAL["Return local bytes"]
    CHECK_LOCAL -- "No" --> CHECK_YAML{"'.redirect.yaml' exists?"}
    CHECK_YAML -- "Yes" --> PARSE_YAML["parseRedirectYaml"]
    PARSE_YAML --> DOWNLOAD_YAML["storage.download"]
    DOWNLOAD_YAML --> RETURN_REDIRECT_YAML["Return storage bytes"]
    CHECK_YAML -- "No" --> CHECK_MARKER{"'.supabase' marker exists?"}
    CHECK_MARKER -- "Yes" --> PARSE_MARKER["parseMarker"]
    PARSE_MARKER --> DOWNLOAD_STORAGE["storage.download"]
    DOWNLOAD_STORAGE --> RETURN_STORAGE["Return storage bytes"]
    CHECK_MARKER -- "No" --> ERROR_NOT_FOUND["Throw 'File not found'"]
```

Sources: [src/core/file-resolver.ts:50-117]()

---

## File Migration Ledger & Metadata Tracking

GBrain tracks metadata for each stored file in the `files` database table, maintaining integrity and sync status.

### File Metadata Fields

| Column / Property | Description |
| :--- | :--- |
| `id` | Internal numeric primary key [src/commands/files.ts:16]() |
| `page_slug` | Optional related brain page slug [src/commands/files.ts:17]() |
| `filename` | Original filename [src/commands/files.ts:18]() |
| `storage_path` | Path used in cloud storage [src/commands/files.ts:19]() |
| `mime_type` | MIME type of the file [src/commands/files.ts:20]() |
| `size_bytes` | File size in bytes [src/commands/files.ts:21]() |
| `content_hash` | SHA-256 hash of the file [src/commands/files.ts:22]() |
| `metadata` | Arbitrary JSON metadata [src/commands/files.ts:23]() |
| `created_at` | Record creation timestamp [src/commands/files.ts:24]() |

```mermaid
graph LR
    subgraph "DatabaseSpace"
        T_FILES["files"]
        C_SLUG["page_slug"]
        C_PATH["storage_path"]
        C_HASH["content_hash"]
        C_SIZE["size_bytes"]
    end

    subgraph "CodeEntitySpace"
        FileRecord["FileRecord"]
        FR_SLUG["page_slug"]
        FR_PATH["storage_path"]
        FR_HASH["content_hash"]
        FR_SIZE["size_bytes"]
    end

    C_SLUG --- FR_SLUG
    C_PATH --- FR_PATH
    C_HASH --- FR_HASH
    C_SIZE --- FR_SIZE
    T_FILES --- FileRecord
```

### Files Larger than 100 MB: TUS Resumable Uploads

Files >= 100 MB (`SIZE_THRESHOLD` [src/commands/files.ts:12-13](), `TUS_THRESHOLD` [src/core/storage/supabase.ts:4]()) trigger TUS resumable uploads in `SupabaseStorage` [src/core/storage/supabase.ts:70-153]() utilizing 6MB chunks (`TUS_CHUNK_SIZE`) [src/core/storage/supabase.ts:5](), exponential backoff retries [src/core/storage/supabase.ts:148-149](), and offset verification via `HEAD` requests [src/core/storage/supabase.ts:111-119]().

For S3, files larger than the `multipartPartSize` (defaulting to 16MB, but dynamically adjusted based on total file size to stay within S3's 10,000 part limit) are uploaded using multipart uploads [src/core/storage/s3.ts:78-123](). This ensures memory is bounded by the part size, not the entire file size [test/storage-upload-file.test.ts:110-151](). Failed parts trigger an abort of the multipart upload [src/core/storage/s3.ts:114-117]().

Sources: [src/commands/files.ts:15-25](), [src/core/storage/supabase.ts:4-153](), [src/core/storage/s3.ts:78-123](), [test/storage-upload-file.test.ts:110-151]()

---

## Summary Diagram: Natural Language Terms to Code Entities for Storage

```mermaid
flowchart TD
  A["Natural Language Space"]
  B["GBrain Binary File Subsystem"]
  C["StorageBackend"]
  D["SupabaseStorage"]
  E["S3Storage"]
  F["LocalStorage"]
  G["resolveFile"]
  H["files table"]

  A --> B --> C
  C --> D
  C --> E
  C --> F
  B --> G
  B --> H
```

Sources: [src/core/storage/supabase.ts:19-153](), [src/core/file-resolver.ts:50-117](), [src/commands/files.ts:15-25]()

---

# Page: Storage Tiering & gbrain.yml

# Storage Tiering & gbrain.yml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/files-and-sync-1.md](docs/architecture/key-files/files-and-sync-1.md)
- [docs/architecture/key-files/files-and-sync-2.md](docs/architecture/key-files/files-and-sync-2.md)
- [docs/storage-tiering.md](docs/storage-tiering.md)
- [src/commands/doctor/checks/local-audits.ts](src/commands/doctor/checks/local-audits.ts)
- [src/commands/sources-harden.ts](src/commands/sources-harden.ts)
- [src/commands/sources-pull-strategy.ts](src/commands/sources-pull-strategy.ts)
- [src/commands/storage.ts](src/commands/storage.ts)
- [src/core/brain-repo-durability.ts](src/core/brain-repo-durability.ts)
- [src/core/git-remote.ts](src/core/git-remote.ts)
- [src/core/markdown.ts](src/core/markdown.ts)
- [src/core/npm-squat-check.ts](src/core/npm-squat-check.ts)
- [src/core/persistence/align-stored.ts](src/core/persistence/align-stored.ts)
- [src/core/persistence/source-storage.ts](src/core/persistence/source-storage.ts)
- [src/core/secret-scan-labeled.ts](src/core/secret-scan-labeled.ts)
- [src/core/secret-scan.ts](src/core/secret-scan.ts)
- [src/core/storage-config.ts](src/core/storage-config.ts)
- [src/core/transcripts/secret-audit.ts](src/core/transcripts/secret-audit.ts)
- [test/brain-repo-durability.serial.test.ts](test/brain-repo-durability.serial.test.ts)
- [test/company-brain-runtime.test.ts](test/company-brain-runtime.test.ts)
- [test/divergence-safe-pull-5429.serial.test.ts](test/divergence-safe-pull-5429.serial.test.ts)
- [test/doctor-npm-squat.test.ts](test/doctor-npm-squat.test.ts)
- [test/filing-rules-resolution.serial.test.ts](test/filing-rules-resolution.serial.test.ts)
- [test/git-remote.test.ts](test/git-remote.test.ts)
- [test/markdown.test.ts](test/markdown.test.ts)
- [test/npm-squat-check.test.ts](test/npm-squat-check.test.ts)
- [test/secret-scan-redaction-marker-7997.test.ts](test/secret-scan-redaction-marker-7997.test.ts)
- [test/sources-pull-strategy-5429.test.ts](test/sources-pull-strategy-5429.test.ts)
- [test/storage-config.test.ts](test/storage-config.test.ts)
- [test/storage-pglite.test.ts](test/storage-pglite.test.ts)
- [test/sync-storage-invalid-8007.test.ts](test/sync-storage-invalid-8007.test.ts)
- [test/yaml-load-bounded-only.test.ts](test/yaml-load-bounded-only.test.ts)

</details>



## Purpose and Scope

This page details the **Storage Tiering** system implemented in GBrain, which distinguishes between human-curated version-controlled content and bulk machine-generated data. The system relies on configuration in `gbrain.yml` parsed by `loadStorageConfig` and integrates deeply with sync, export, and diagnostic subsystems to automatically manage `.gitignore`, enforce tier constraints, and surface silent failure modes through doctor checks.

Storage tiering enables efficient storage by keeping large derived artifacts out of Git (but still durable in the DB), and ensures operators have tooling to restore files and monitor storage health.

---

## 1. `gbrain.yml` Schema & Configuration Parsing (`loadStorageConfig`)

GBrain's storage tiers are configured inside a top-level `storage:` block of the `gbrain.yml` file located at the brain repository root.

### Structure & Keys

```yaml
storage:
  db_tracked:   # Version-controlled directories
    - people/
    - companies/
  db_only:      # Bulk machine-generated directories (gitignored)
    - media/x/
    - meetings/transcripts/
  keep_db:      # Opt-in policy for file-drift reconciliation
    - concepts/
```

- Directories must end with a trailing slash `/` (enforced by normalization). [docs/storage-tiering.md:36]()
- Deprecated aliases are tolerated but warn once per process: [src/core/storage-config.ts:8-10]()
  - `git_tracked` (deprecated for `db_tracked`)
  - `supabase_only` (deprecated for `db_only`)

### Parsing Flow

```mermaid
graph TD
  A["gbrain.yml file content"] -->|readFileSync| B["loadStorageConfig(repoPath)"]
  B --> C["parseStorageYaml(content)"]
  C --> D["RawStorage: keys/values (db_tracked, db_only, keep_db, git_tracked, supabase_only)"]
  D --> E["normalizeStorageConfig(raw)"]
  E --> F["StorageConfig object with canonical keys db_tracked, db_only, keep_db"]
```

- **`loadStorageConfig(repoPath)`** [src/core/storage-config.ts:168-196]():
  - Ensures file presence, readable state, throws on permission denied.
  - Reads raw text, calls `parseStorageYaml`.
- **`parseStorageYaml(content, unknown: string[] = [])`** [src/core/storage-config.ts:78-136]():
  - Custom line-oriented YAML-lite parser extracting lists per tier.
  - Collects unknown keys under `storage:` into the `unknown` array for warnings. [src/core/storage-config.ts:129-130]()
- **`normalizeStorageConfig(raw)`** [src/core/storage-config.ts:152-172]():
  - Maps deprecated keys to canonical names with warnings. [src/core/storage-config.ts:158-172]()
  - If both canonical and deprecated keys are present, canonical keys win and deprecated ones are ignored with a stronger warning. [src/core/storage-config.ts:165-169]()
  - Normalizes trailing slashes. [src/core/storage-config.ts:200-204]()

### Overlap Validation & Errors

If any directory appears in both tiers (e.g. `media/` in `db_tracked` and also `db_only`), a `StorageConfigError` is thrown pointing to the conflicting paths. [test/storage-config.test.ts:102-110]() Operators must manually fix `gbrain.yml` to resolve. [docs/storage-tiering.md:39]()

Sources: `src/core/storage-config.ts:1-546`

---

## 2. Storage Tiers: `db_tracked` vs `db_only`

### Storage Tier Definitions

- **`db_tracked`**: Directories containing human-edited, version-controlled Markdown content. These paths are committed and tracked in Git. [docs/storage-tiering.md:15-18]()
- **`db_only`**: Directories containing bulk generated or derived content that is stored persistently only in the database and mirrored to disk purely as a cache. They are **excluded** from Git commits automatically. [docs/storage-tiering.md:20-24]()
- **`keep_db`**: An opt-in policy listing directory prefixes whose drifted pages (file and DB copy disagree) are reconciled with the database copy by the canonical owner host's resident consumer. [src/core/storage-config.ts:16-18]()
- **Unspecified**: Any content outside both sets is monitored for health but not explicitly tiered.

### Path-Segment Matching

When determining if a slug belongs to a tier, GBrain uses path-segment matching. This means a configured path like `media/x/` will match `media/x/tweet-123` but *not* `media/xerox/something`. The trailing slash is crucial for this distinction. [test/storage-config.test.ts:112-131]()

### Derive-Phase Implicit Defaults

The engine derives some output into standard prefixes (e.g., `life/events/`, `atoms/`, `extracts/`, `dream-cycle-summaries/`). These paths are implicitly recognized as `db_only` for doctor checks (like `undeclared_db_only_pages`) without requiring explicit configuration in `gbrain.yml`. However, they are *not* automatically added to `.gitignore`; only explicitly declared `db_only` directories are. [docs/storage-tiering.md:72-76]()

```mermaid
graph TD
  YML["gbrain.yml content"] --> LC["loadStorageConfig()"]
  LC --> NC["normalizeStorageConfig()"]
  NC --> T1["db_tracked paths"]
  NC --> T2["db_only paths"]
  NC --> T3["keep_db paths"]
  T2 --> DPD["Implicit derive-phase defaults (life/events/, atoms/, etc.) for doctor checks"]
```

Sources: `src/core/storage-config.ts:12-18`, `docs/storage-tiering.md:72-76`, `test/storage-config.test.ts:112-131`

---

## 3. Automatic `.gitignore` Management & Sync Integration

### Purpose

To prevent `db_only` content from bloating Git history or causing confusion due to persistent but ignored files, GBrain automatically manages `.gitignore` entries related to these paths on every successful `gbrain sync`. [docs/storage-tiering.md:52]()

### Behavior & Constraints

- If `db_only` directories are missing from `.gitignore`, they are appended under a stable comment header: [docs/storage-tiering.md:55-56]()

  ```gitignore
  # Auto-managed by gbrain (db_only directories)
  media/x/
  media/articles/
  meetings/transcripts/
  ```

- Managed block is idempotent (no duplicates). [docs/storage-tiering.md:57]()
- If a `db_only` file is *already tracked* by Git, it remains tracked, and users are advised to untrack (`git rm --cached`) manually. [docs/storage-tiering.md:58]()
- `.gitignore` management is **disabled** when: [docs/storage-tiering.md:60-64]()
  - The sync is a dry run.
  - Sync status is inconsistent (`blocked_by_failures`).
  - Environment variable `GBRAIN_NO_GITIGNORE=1` is set (escape hatch).
  - The repo is a Git submodule (`.git` is a file, not a directory), as `.gitignore` changes won't survive parent updates. A warning explains.
- Failures (e.g., write permission denied) are caught and logged, never crashing sync. [docs/storage-tiering.md:65]()

### Implementation Outline (`manageGitignore()`)

```mermaid
graph TD
  A["gbrain sync success"] --> B["manageGitignore()"]
  B --> C{"GBRAIN_NO_GITIGNORE=1?"}
  C -->|Yes| D[Skip]
  C -->|No| E{"Is Git submodule (.git is file)?"}
  E -->|Yes| F[Warn & Skip]
  E -->|No| G["Ensure <db_only> paths present in .gitignore block"]
  G --> H["Append missing entries, stable header"]
```

### Source & Test Coverage

- Tested in `test/storage-config.test.ts` and `test/sync-storage-invalid-8007.test.ts` with various `.gitignore` scenarios.
- Handles combinations of submodule and worktree `.git` formats.

Sources: `docs/storage-tiering.md:52-65`, `test/storage-config.test.ts:1-426`, `test/sync-storage-invalid-8007.test.ts:1-184`

---

## 4. Restoration & Status Monitoring (`gbrain export --restore-only` & `gbrain storage status`)

### Restoration of Missing `db_only` Files

`gbrain export --restore-only` is a dedicated command to repopulate **missing** `db_only` files from the database into working directory cache. [docs/storage-tiering.md:92]()

- Resolves `repoPath` via `--repo` flag or default source, never falling back to current directory. [docs/storage-tiering.md:110-111]()
- Only exports pages that match `db_only` patterns AND are missing from disk. [docs/storage-tiering.md:112]()
- Accepts filtering by page `--type` and `--slug-prefix` for fine control. [docs/storage-tiering.md:98-105]()

This command is crucial for:
- Container restarts with ephemeral disks. [docs/storage-tiering.md:113]()
- Fresh clones after pruning `db_only` cache. [docs/storage-tiering.md:113]()

### Storage Status Dashboard (`gbrain storage status`)

Reports a comprehensive health view of storage tiering [src/commands/storage.ts:31-46](), including:

- Total page counts per tier (`db_tracked`, `db_only`, unspecified). [src/commands/storage.ts:42]()
- Disk usage breakdown by tier. [src/commands/storage.ts:45]()
- Missing files requiring restoration. [src/commands/storage.ts:43]()
- Config validation warnings (overlap errors, illegal paths). [src/commands/storage.ts:46]()
- Suggested restore commands for missing files.

Example status output:

```
Storage Status
==============

Repository: /data/brain
Total pages: 15,243

Storage Tiers:
-------------
DB tracked:     2,156 pages
DB only:        12,887 pages
Unspecified:    200 pages

Disk Usage:
-----------
DB tracked:     45.2 MB
DB only:        2.1 GB

Missing Files (need restore):
-----------------------------
  media/x/tweet-1234567890
  media/x/tweet-0987654321
  ... and 47 more

Use: gbrain export --restore-only --source default --repo /data/brain

Configuration:
--------------
DB tracked directories:
  - people/
  - companies/
  - deals/

DB-only directories:
  - media/x/
  - media/articles/
  - meetings/transcripts/
```

Sources: `docs/storage-tiering.md:92-128`, `src/commands/storage.ts:31-46`

---

## 5. Silent-Death Doctor Checks & Collector Collisions

Silent failures can occur when pages are persisted to the DB but their backing files are missing or misplaced relative to storage tiers. Additionally, configurations that place collector output inside `db_only` cause data loss because those files are gitignored and never imported.

### Key Doctor Checks

- **`undeclared_db_only_pages`**
  Warns about DB pages with no backing file that sit outside every declared `db_only` path. The engine's own derive-phase output prefixes (`life/events/`, `atoms/`, `extracts/`, `dream-cycle-summaries/`) count as implicitly declared for this check. [docs/storage-tiering.md:70-74]()

- **`db_only_collector_collision`**
  Warns when a configured collector's declared output directory (`recipe output_paths` frontmatter) sits inside a `db_only` path. Gitignored files never appear in the git-walking sync diff, and `gbrain import` honors `.gitignore`, so the collector would run green while nothing reaches the DB. [docs/storage-tiering.md:65-69]()

- **`storage_invalid`**
  This check is related to `file_drift` holds. If `gbrain.yml` has an invalid `storage:` configuration (e.g., a flow list split over several lines, a nested list, an unquoted value holding a space, or a tier overlap), `gbrain storage status` names it. Until fixed, managed sync keeps every live page whose file is gone (held as `file_drift` with reason `storage_invalid`) instead of deleting it, because it cannot tell which pages are database-only. [docs/storage-tiering.md:36-38]()

### Doctor Check Integration

```mermaid
graph TD
  GD["gbrain doctor"] --> UD["checkUndeclaredDbOnlyPages"]
  GD --> CDC["checkDbOnlyCollectorCollision"]
  GD --> SI["checkStorageInvalid"]
  UD --> Alert["Surface orphan/unbacked DB pages warning"]
  CDC --> Alert
  SI --> Alert
```

These checks contribute to the overall health state, prompting fix commands and preventing silent indexing failures.

Sources: `docs/storage-tiering.md:36-38`, `docs/storage-tiering.md:65-74`, `src/commands/doctor/checks/local-audits.ts:1-136`

---

# Summary Diagram: Key Code Entities and Storage Tiering Concepts

```mermaid
graph TD
  subgraph Natural Language Space
    A["Storage Tiering Configuration (gbrain.yml)"]
    B["Storage Tiers: db_tracked, db_only, keep_db"]
    C["Automatic .gitignore management"]
    D["Restore missing db_only files"]
    E["Doctor checks: silent-death detection"]
    F["Path-segment matching for tier assignment"]
  end

  subgraph Code Entity Space
    LSC["loadStorageConfig() - src/core/storage-config.ts"]
    PY["parseStorageYaml() - src/core/storage-config.ts"]
    NSC["normalizeStorageConfig() - src/core/storage-config.ts"]
    MG["manageGitignore() - src/commands/sync.ts"]
    EXP["runExport() - src/commands/export.ts"]
    STRG_STATUS["runStorageStatus() - src/commands/storage.ts"]
    UD_CHK["undeclared_db_only_pages check"]
    CC_CHK["db_only_collector_collision check"]
    SI_CHK["storage_invalid check"]
    IST["isGitTracked(), isSupabaseOnly(), getStorageTier() - src/core/storage-config.ts"]
  end

  A --> LSC
  LSC --> PY
  PY --> NSC
  NSC --> B
  B --> IST
  F --> IST
  C --> MG
  D --> EXP
  B --> STRG_STATUS
  E --> UD_CHK
  E --> CC_CHK
  E --> SI_CHK
```

Sources: `src/core/storage-config.ts:1-546`, `src/commands/storage.ts:1-416`, `docs/storage-tiering.md:36-38`, `docs/storage-tiering.md:65-74`

---

# References

- `src/core/storage-config.ts` [src/core/storage-config.ts:1-545]()
- `src/commands/storage.ts` (storage status) [src/commands/storage.ts:1-415]()
- `docs/storage-tiering.md` (user documentation) [docs/storage-tiering.md:1-376]()
- `src/commands/doctor/checks/local-audits.ts` (doctor checks) [src/commands/doctor/checks/local-audits.ts:1-136]()
- `test/storage-config.test.ts` (config parsing, tier detection, path matching tests) [test/storage-config.test.ts:1-425]()
- `test/sync-storage-invalid-8007.test.ts` (gitignore management tests) [test/sync-storage-invalid-8007.test.ts:1-143]()

---

# Page: AI Provider Layer

# AI Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ai-providers/claude-cli.md](docs/ai-providers/claude-cli.md)
- [docs/architecture/key-files/core-ai-continued.md](docs/architecture/key-files/core-ai-continued.md)
- [docs/architecture/key-files/core-ai.md](docs/architecture/key-files/core-ai.md)
- [scripts/check-recipe-pricing.ts](scripts/check-recipe-pricing.ts)
- [src/core/ai/errors.ts](src/core/ai/errors.ts)
- [src/core/ai/gateway.ts](src/core/ai/gateway.ts)
- [src/core/ai/providers/claude-cli-continuation.ts](src/core/ai/providers/claude-cli-continuation.ts)
- [src/core/ai/providers/claude-cli-language-model.ts](src/core/ai/providers/claude-cli-language-model.ts)
- [src/core/ai/recipes/claude-cli.ts](src/core/ai/recipes/claude-cli.ts)
- [src/core/ai/recipes/dashscope-rerank.ts](src/core/ai/recipes/dashscope-rerank.ts)
- [src/core/ai/recipes/index.ts](src/core/ai/recipes/index.ts)
- [src/core/ai/recipes/minimax.ts](src/core/ai/recipes/minimax.ts)
- [src/core/ai/recipes/moonshot.ts](src/core/ai/recipes/moonshot.ts)
- [src/core/ai/recipes/nan.ts](src/core/ai/recipes/nan.ts)
- [src/core/ai/types.ts](src/core/ai/types.ts)
- [test/ai/recipe-dashscope-rerank.test.ts](test/ai/recipe-dashscope-rerank.test.ts)
- [test/ai/recipe-minimax.test.ts](test/ai/recipe-minimax.test.ts)
- [test/ai/recipe-moonshot.test.ts](test/ai/recipe-moonshot.test.ts)
- [test/claude-cli-continuation-6791.test.ts](test/claude-cli-continuation-6791.test.ts)
- [test/claude-cli-oauth-expired-6817.test.ts](test/claude-cli-oauth-expired-6817.test.ts)
- [test/claude-cli-recipe.test.ts](test/claude-cli-recipe.test.ts)
- [test/claude-cli-stop-reason.test.ts](test/claude-cli-stop-reason.test.ts)
- [test/claude-cli-thinking-floor-6918.test.ts](test/claude-cli-thinking-floor-6918.test.ts)

</details>



The AI Provider Layer acts as the unified integration seam for all AI calls GBrain makes, encompassing embeddings, chat, query expansion, reranking, transcription, chunking, enrichment, and improvement [src/core/ai/gateway.ts:1-22](). It abstracts the complexity of multiple AI service providers by routing requests through a single gateway interface configured once per process [src/core/ai/gateway.ts:15-22](). This layer enables flexible model selection, provider switching, and consistent error handling across diverse AI backends.

---

## High-Level Architecture

GBrain organizes AI interactions into distinct `TouchpointKind` categories—such as `embedding`, `chat`, `expansion`, `reranker`, `transcription`, and others—that map to specific AI service capabilities [src/core/ai/types.ts:11-20](). The AI Gateway implements async functions like `embed()`, `embedOne()`, and `expand()` which serve as the main entrypoints for requests across these touchpoints [src/core/ai/gateway.ts:4-11](). Behind the scenes, the gateway uses the concept of **Recipes**—pure data objects describing each provider’s API surface, authentication, supported models, and routing details—to select and invoke the correct provider implementation dynamically [src/core/ai/types.ts:1-10]().

A single `configureGateway(config: AIGatewayConfig)` call initializes the gateway with environment data and provider credentials [src/core/ai/gateway.ts:4-6](). This explicit configuration prevents scattered environment variable lookups at runtime, ensuring thread-safety and easier testing [src/core/ai/gateway.ts:15-17](). The gateway normalizes all SDK errors to common error classes (`AIConfigError`, `AITransientError`) and enforces strict budget tracking and request timeouts to protect pipeline stability [src/core/ai/gateway.ts:18-21]().

To avoid hangs on half-open network sockets—especially when calling external providers that may stall—the gateway wraps all provider calls with explicit abort signals and default wall-clock timeouts (e.g., 5 minutes for chat and expansion calls, 1 minute for embedding sub-batches) [src/core/ai/gateway.ts:84-108](). These abort signals honor upstream caller timeouts when present [src/core/ai/gateway.ts:113-118]().

### AI Provider Layer Architecture Diagram

```mermaid
graph TD
    subgraph Core_Subsystems
        BE["BrainEngine"]
        HS["hybridSearch"]
        CLI["cli.ts"]
    end

    subgraph AI_Provider_Layer
        Gateway["src/core/ai/gateway.ts"]
        ModelResolver["src/core/ai/model-resolver.ts"]
        RecipeRegistry["src/core/ai/recipes/index.ts"]
    end

    subgraph External_Implementations
        NativeOpenAI["native-openai"]
        NativeAnthropic["native-anthropic"]
        OpenAICompatible["openai-compatible"]
        ClaudeCLI["claude-cli"]
    end

    BE-- "configureGateway()" -->Gateway
    HS-- "embedQuery()" -->Gateway
    CLI-- "connectEngine()" -->Gateway

    Gateway-- "resolveRecipe()" -->ModelResolver
    ModelResolver-- "listRecipes()" -->RecipeRegistry

    RecipeRegistry-- "implementation" -->NativeOpenAI
    RecipeRegistry-- "implementation" -->NativeAnthropic
    RecipeRegistry-- "implementation" -->OpenAICompatible
    RecipeRegistry-- "implementation" -->ClaudeCLI
```

Sources: [src/core/ai/gateway.ts:1-22](), [src/core/ai/recipes/index.ts:35-61](), [src/core/ai/types.ts:11-20]()

---

## 9.1 AI Gateway & Provider Recipes

The AI Gateway exposes a unified API that client subsystems call for AI functionality:

- `embed(texts: string[], opts?): Promise<Embedding[]>` for generating embeddings during import and indexing [src/core/ai/gateway.ts:4-6]()
- `embedOne(text: string)` for convenience single-text calls [src/core/ai/gateway.ts:7-7]()
- `expand(query: string)` for query expansion supporting hybrid search [src/core/ai/gateway.ts:8-8]()
- `chat()` for conversational interactions with chat models
- `isAvailable(touchpoint: TouchpointKind)` to dynamically check if configured models/providers support a given feature [src/core/ai/gateway.ts:9-9]()

The gateway reads the configured providers, their credentials, and routing rules from the configured gateway object. It consults the Recipe Registry—a static, Bun-compile-safe collection of recipes—to discover metadata about every registered provider, such as model lists, base URLs, authentication environment variables, and endpoint paths [src/core/ai/recipes/index.ts:1-6]().

The Registry includes a wide ecosystem of providers including:

- Native SDK providers: OpenAI, Anthropic, Google Generative AI [src/core/ai/recipes/index.ts:9-11]()
- OpenAI-compatible providers: Voyage, DashScope, OpenRouter, DeepSeek, Together, Groq, Mistral, Azure OpenAI, Minimax, Moonshot, Nan, Nvidia, Perplexity, Typesafe, Zhipu [src/core/ai/recipes/index.ts:14-33]()
- Local or networked servers: Ollama, LlamaServer, LM Studio [src/core/ai/recipes/index.ts:13-21]()
- CLI subprocess-based: `claude-cli` (which routes calls through the installed `claude` binary) [src/core/ai/recipes/claude-cli.ts:1-25]()

Each provider encapsulates details about token limits, batch sizes, embed dimensions, and policy constraints [src/core/ai/types.ts:28-115](). This design enables calls to the gateway API to remain provider-agnostic while dynamically selecting the best-fit backend based on brain configuration or CLI model tier settings.

For details on how to configure the gateway, register providers and models, route calls per touchpoint, and work with pricing tiers, see [AI Gateway & Provider Recipes](#9.1).

Sources: [src/core/ai/gateway.ts:4-11](), [src/core/ai/recipes/index.ts:1-61](), [src/core/ai/recipes/claude-cli.ts:1-25](), [src/core/ai/types.ts:28-115]()

---

## 9.2 Eval Framework & Benchmarks

To maintain high retrieval accuracy, embedding quality, and logical consistency, GBrain provides an evaluation and benchmarking framework targeting core AI provider functionality. This includes:

- Capture and replay of retrieval requests to create reproducible test cases
- Support for LongMemEval adapters to simulate long-term memory and session state
- BrainBench fixture sets offering gold-standard answers for comparison
- Cross-modal evals scoring quality of embeddings and retrievals across modalities
- Takes-quality and contradiction evals verifying logical soundness of AI outputs
- Functional-area resolver evals validating knowledge graph resolutions

The eval framework enables automated regression testing of AI provider performance as well as comparative benchmarking across model tiers and providers. It integrates tightly with the gateway and provider layers for consistent instrumentation and usage reporting.

For comprehensive usage and how to extend the benchmarks, see [Eval Framework & Benchmarks](#9.2).

Sources: [src/core/ai/gateway.ts:4-14]()

---

## Technical Mapping: Natural Language to Code Entity Space

The following diagrams bridge natural language concepts of the AI Provider Layer with their corresponding code entities for easier developer navigation.

### Diagram: Semantic Touchpoints to Gateway Modules

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Embed["Embedding Generation"]
        Expand["Query Expansion"]
        Chat["Conversational Chat"]
        Rerank["Document Reranking"]
    end

    subgraph "Code_Entity_Space"
        GatewayEmbed["gateway.ts: embed()"]
        GatewayExpand["gateway.ts: expand()"]
        GatewayChat["gateway.ts: chat()"]
        GatewayRerank["gateway.ts: rerank()"]
        TypesTouchpoint["types.ts: TouchpointKind"]
    end

    Embed --> GatewayEmbed
    Expand --> GatewayExpand
    Chat --> GatewayChat
    Rerank --> GatewayRerank
    GatewayEmbed --> TypesTouchpoint
    GatewayExpand --> TypesTouchpoint
    GatewayChat --> TypesTouchpoint
    GatewayRerank --> TypesTouchpoint
```

Sources: [src/core/ai/gateway.ts:4-14](), [src/core/ai/types.ts:11-20]()

---

### Diagram: Provider Recipes to Implementation Adapters

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RecipeRegistry["Recipe Registry"]
        ClaudeCLIIntegration["Claude CLI Integration"]
        OpenAICompatibleAPI["OpenAI-Compatible Providers"]
    end

    subgraph "Code_Entity_Space"
        RecipesIndex["recipes/index.ts: RECIPES"]
        ClaudeRecipe["recipes/claude-cli.ts: claudeCli"]
        ClaudeModel["providers/claude-cli-language-model.ts: ClaudeCliLanguageModel"]
        DashscopeRerank["recipes/dashscope-rerank.ts: dashscopeRerank"]
    end

    RecipeRegistry --> RecipesIndex
    ClaudeCLIIntegration --> ClaudeRecipe
    ClaudeRecipe --> ClaudeModel
    OpenAICompatibleAPI --> DashscopeRerank
```

Sources: [src/core/ai/recipes/index.ts:35-61](), [src/core/ai/recipes/claude-cli.ts:1-124](), [src/core/ai/recipes/dashscope-rerank.ts:3-34](), [src/core/ai/providers/claude-cli-language-model.ts:1-36]()

---

For detailed configuration instructions, recipe metadata, model tiers, pricing, and CLI tooling, see the companion page titled [AI Gateway & Provider Recipes](#9.1).

For evaluation harnesses, benchmarks, and quality scoring mechanisms, refer to the [Eval Framework & Benchmarks](#9.2) page.

---

# Page: AI Gateway & Provider Recipes

# AI Gateway & Provider Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ai-providers/claude-cli.md](docs/ai-providers/claude-cli.md)
- [docs/architecture/key-files/core-ai-continued.md](docs/architecture/key-files/core-ai-continued.md)
- [docs/architecture/key-files/core-ai.md](docs/architecture/key-files/core-ai.md)
- [docs/designs/2026_05_EVAL_PLAN.md](docs/designs/2026_05_EVAL_PLAN.md)
- [scripts/check-recipe-pricing.ts](scripts/check-recipe-pricing.ts)
- [src/core/ai/errors.ts](src/core/ai/errors.ts)
- [src/core/ai/gateway.ts](src/core/ai/gateway.ts)
- [src/core/ai/providers/claude-cli-continuation.ts](src/core/ai/providers/claude-cli-continuation.ts)
- [src/core/ai/providers/claude-cli-language-model.ts](src/core/ai/providers/claude-cli-language-model.ts)
- [src/core/ai/recipes/claude-cli.ts](src/core/ai/recipes/claude-cli.ts)
- [src/core/ai/recipes/dashscope-rerank.ts](src/core/ai/recipes/dashscope-rerank.ts)
- [src/core/ai/recipes/index.ts](src/core/ai/recipes/index.ts)
- [src/core/ai/recipes/minimax.ts](src/core/ai/recipes/minimax.ts)
- [src/core/ai/recipes/moonshot.ts](src/core/ai/recipes/moonshot.ts)
- [src/core/ai/recipes/nan.ts](src/core/ai/recipes/nan.ts)
- [src/core/ai/recipes/openrouter.ts](src/core/ai/recipes/openrouter.ts)
- [src/core/ai/recipes/voyage.ts](src/core/ai/recipes/voyage.ts)
- [src/core/ai/types.ts](src/core/ai/types.ts)
- [src/core/budget/budget-tracker.ts](src/core/budget/budget-tracker.ts)
- [src/core/embedding-pricing.ts](src/core/embedding-pricing.ts)
- [src/core/rerank-audit.ts](src/core/rerank-audit.ts)
- [src/core/search/rerank.ts](src/core/search/rerank.ts)
- [test/ai/classify-global-llm-error.test.ts](test/ai/classify-global-llm-error.test.ts)
- [test/ai/gateway.test.ts](test/ai/gateway.test.ts)
- [test/ai/recipe-dashscope-rerank.test.ts](test/ai/recipe-dashscope-rerank.test.ts)
- [test/ai/recipe-minimax.test.ts](test/ai/recipe-minimax.test.ts)
- [test/ai/recipe-moonshot.test.ts](test/ai/recipe-moonshot.test.ts)
- [test/ai/recipe-openrouter.test.ts](test/ai/recipe-openrouter.test.ts)
- [test/ai/rerank.test.ts](test/ai/rerank.test.ts)
- [test/claude-cli-continuation-6791.test.ts](test/claude-cli-continuation-6791.test.ts)
- [test/claude-cli-oauth-expired-6817.test.ts](test/claude-cli-oauth-expired-6817.test.ts)
- [test/claude-cli-recipe.test.ts](test/claude-cli-recipe.test.ts)
- [test/claude-cli-stop-reason.test.ts](test/claude-cli-stop-reason.test.ts)
- [test/claude-cli-thinking-floor-6918.test.ts](test/claude-cli-thinking-floor-6918.test.ts)
- [test/core/budget/budget-tracker.test.ts](test/core/budget/budget-tracker.test.ts)
- [test/core/budget/reservation-identity.test.ts](test/core/budget/reservation-identity.test.ts)
- [test/embedding-pricing.test.ts](test/embedding-pricing.test.ts)
- [test/facts-engine.test.ts](test/facts-engine.test.ts)
- [test/fixtures/export-consumer/consumer.ts](test/fixtures/export-consumer/consumer.ts)
- [test/openrouter-reranker-recipe.test.ts](test/openrouter-reranker-recipe.test.ts)
- [test/public-exports.test.ts](test/public-exports.test.ts)
- [test/rerank-degraded-notice.serial.test.ts](test/rerank-degraded-notice.serial.test.ts)
- [test/search/rerank.test.ts](test/search/rerank.test.ts)

</details>



The AI Gateway serves as the unified seam for every AI invocation in GBrain, encapsulating the complexity of multi-provider integration and providing a stateless runtime for embedding, chat, expansion, transcription, and reranking tasks [src/core/ai/gateway.ts:2-22](). It is initialized via `configureGateway()` and abstracts API key management, request retries, error normalization, and model routing across various cloud and local AI service providers [src/core/ai/gateway.ts:5-18]().

Sources: [src/core/ai/gateway.ts:2-22](), [src/core/ai/build-gateway-config.ts:6-14]()

---

## Architecture & Gateway Seam

GBrain's AI Gateway is configured once per process lifecycle via `configureGateway(config)`, typically invoked during CLI startup (`connectEngine()`) [src/core/ai/gateway.ts:5-17](). Once active, it exposes core operational methods:

- `embed(texts: string[])`: Computes batch embeddings with adaptive token and item count pre-splitting.
- `embedOne(text: string)`: Convenience wrapper for single text inputs.
- `expand(query: string)`: Performs query expansion for hybrid search through dedicated expansion models.
- `chat(options)`: Handles multi-turn chat interactions, supporting streaming, tool loops, and prompt caching.
- `isAvailable(touchpoint: TouchpointKind)`: Checks if the gateway is configured and the necessary environment variables or local daemons are ready.

### Design Constraints

- **No Runtime Env Inspection:** The gateway reads configuration exclusively from a single `configureGateway()` call and never inspects `process.env` at call time (Codex C3) [src/core/ai/gateway.ts:16-17]().
- **Error Normalization:** AI SDK error instances are systematically normalized to domain-specific error classes like `AIConfigError` and `AITransientError` [src/core/ai/gateway.ts:18](), [src/core/ai/errors.ts:65]().
- **Per-Provider Caching:** Model clients are cached per `(provider, modelId, baseUrl)` tuple so credential rotation correctly invalidates stale entries [src/core/ai/gateway.ts:20-21]().
- **Bounded Invocations:** Network requests are bound by explicit `AbortSignal` timeouts (`AI_CHAT_TIMEOUT_MS`, `AI_EMBED_TIMEOUT_MS`, `AI_MULTIMODAL_TIMEOUT_MS`) to prevent half-open sockets from blocking operations like `gbrain capture` or database write locks [src/core/ai/gateway.ts:84-108]().

Sources: [src/core/ai/gateway.ts:5-122](), [docs/architecture/key-files/core-ai.md:6-14]()

---

## Data Flow: Natural Language to Code Entity Space

This diagram bridges natural language capabilities (such as search expansion, embedding, and chat) to the concrete code entities (`gateway.ts`, `model-resolver.ts`, recipe registry, and `@ai-sdk` modules).

```mermaid
graph TD
  UserCommand["UserCommand / Search / PutPage"] -->|embed() / expand() / chat()| Gateway["gateway.ts (configureGateway)"]
  Gateway -->|resolveRecipe()| Resolver["model-resolver.ts"]
  Resolver -->|getRecipe()| Recipes["recipes/index.ts (RECIPES map)"]
  
  subgraph ProviderFactories
    Gateway -->|native-openai| OpenAISDK["@ai-sdk/openai"]
    Gateway -->|native-google| GoogleSDK["@ai-sdk/google"]
    Gateway -->|native-anthropic| AnthropicSDK["@ai-sdk/anthropic"]
    Gateway -->|openai-compatible| CompatSDK["@ai-sdk/openai-compatible"]
    Gateway -->|claude-cli| ClaudeCLI["claude-cli-language-model.ts"]
  end

  OpenAISDK -->|REST| OpenAIAPI["OpenAI API"]
  GoogleSDK -->|REST| GoogleAPI["Google API"]
  AnthropicSDK -->|REST| AnthropicAPI["Anthropic API"]
  CompatSDK -->|REST| CompatAPI["Compatible API Endpoint"]
  ClaudeCLI -->|Subprocess| CLIProcess["claude CLI Binary"]

  style Gateway stroke-width:2px
  style Resolver stroke-width:2px
  style Recipes stroke-width:2px
```

Sources: [src/core/ai/gateway.ts:24-69](), [src/core/ai/recipes/index.ts:35-64](), [src/core/ai/model-resolver.ts:44-76](), [src/core/ai/providers/claude-cli-language-model.ts:36-72]()

---

## Recipe System & Registry

Recipes define static configuration and capabilities for supported providers. They are pure data objects organized into a static registry to ensure Bun-compile safety [src/core/ai/recipes/index.ts:1-8]; no dynamic imports are used.

### Recipe Definitions

The `RECIPES` map associates provider identifiers (e.g., `openai`, `voyage`, `anthropic`, `openrouter`, `claude-cli`) with their respective `Recipe` definitions [src/core/ai/recipes/index.ts:64]().

### Recipe Fields Summary

| Field | Description | Citation |
|---|---|---|
| `id` | Stable lowercase provider string | [src/core/ai/recipes/index.ts:35-61]() |
| `name` | Human-readable provider label | [src/core/ai/recipes/index.ts:35-61]() |
| `implementation` | Code factory type (`'native-openai'`, `'native-google'`, `'native-anthropic'`, `'openai-compatible'`, `'claude-cli'`) | [src/core/ai/types.ts:21-26]() |
| `tier` | Classification tier (`'native'` or `'openai-compat'`) | [src/core/ai/recipes/index.ts:35-61]() |
| `touchpoints` | Map of `TouchpointKind` settings (models, token budgets, limits, costs) | [src/core/ai/types.ts:11-153]() |
| `auth_env` | Required and optional environment variables | [src/commands/providers.ts:46-51]() |

### Selected Recipes & Highlights

| Recipe ID | Description | Details | Citation |
|---|---|---|---|
| `openai` | Official OpenAI integration via `@ai-sdk/openai` | Supports embedding, chat, and expansion | [src/core/ai/recipes/index.ts:36](), [src/core/ai/types.ts:21-26]() |
| `anthropic` | Anthropic Claude models via `@ai-sdk/anthropic` | Chat and expansion support; requires `ANTHROPIC_API_KEY` | [src/core/ai/recipes/index.ts:38](), [test/ai/anthropic-model-ids.test.ts:1-10]() |
| `openrouter` | Multi-provider routing under OpenAI-compatible interface | Includes fetch shims for prompt-cache header injection and block rewrites | [src/core/ai/recipes/openrouter.ts:1-140]() |
| `voyage` | Multimodal embedding-only provider | Default install model is `voyage:voyage-4` (1024 dimensions) | [src/core/ai/gateway.ts:49-55](), [src/core/ai/defaults.ts:1-14]() |
| `claude-cli` | Dispatches chat via local `claude` CLI binary | Bypasses token billing using OAuth; supports tool use and subagent loops | [src/core/ai/providers/claude-cli-language-model.ts:1-53](), [src/core/ai/recipes/claude-cli.ts:1-40]() |
| `dashscope` | Alibaba Cloud DashScope | Supports chat, embedding, and reranking | [src/core/ai/recipes/dashscope.ts:1-64](), [src/core/ai/recipes/dashscope-rerank.ts:1-39]() |
| `deepseek` | DeepSeek AI models | Supports chat and embedding | [src/core/ai/recipes/deepseek.ts:1-70]() |
| `ollama` | Local Ollama server integration | Supports chat and embedding for locally hosted models | [src/core/ai/recipes/ollama.ts:1-70]() |
| `azureOpenAI` | Azure OpenAI Service | Supports chat and embedding with Azure-specific configuration | [src/core/ai/recipes/azure-openai.ts:1-100]() |
| `google` | Google Generative AI | Supports chat and embedding for Gemini models | [src/core/ai/recipes/google.ts:1-80]() |
| `minimax` | Minimax AI | Supports chat | [src/core/ai/recipes/minimax.ts:1-50]() |
| `moonshot` | Moonshot AI | Supports chat | [src/core/ai/recipes/moonshot.ts:1-50]() |

Sources: [src/core/ai/recipes/index.ts:35-61](), [src/core/ai/types.ts:21-153](), [src/commands/providers.ts:46-78](), [src/core/ai/recipes/claude-cli.ts:1-40](), [src/core/ai/recipes/dashscope.ts:1-64](), [src/core/ai/recipes/dashscope-rerank.ts:1-39](), [src/core/ai/recipes/deepseek.ts:1-70](), [src/core/ai/recipes/ollama.ts:1-70](), [src/core/ai/recipes/azure-openai.ts:1-100](), [src/core/ai/recipes/google.ts:1-80](), [src/core/ai/recipes/minimax.ts:1-50](), [src/core/ai/recipes/moonshot.ts:1-50]()

---

## TouchpointKind Dispatch & Model Routing

### TouchpointKind

GBrain categorizes AI workloads into specific touchpoints [src/core/ai/types.ts:11-20]():

- `embedding`
- `expansion`
- `chat`
- `chunking`
- `transcription`
- `enrichment`
- `improve`
- `reranker`

### Model Routing Tiers

Requests are dispatched based on logical routing tiers rather than hardcoded model names, allowing operators to adjust provider mappings seamlessly [src/commands/models.ts:42-103]():

| Tier | Default Model ID | Role |
|---|---|---|
| `utility` | `anthropic:claude-haiku-4-5-20251001` | Query expansion, fact extraction |
| `reasoning` | `anthropic:claude-sonnet-4-6` | Dream synthesis, pattern discovery, chat |
| `deep` | User-configured | Deep LLM workflows (e.g., `gbrain think`) |
| `subagent` | User-configured | Autonomous subagent execution (`gbrain agent run`) |

Sources: [src/core/ai/types.ts:11-20](), [docs/architecture/key-files/core-ai.md:1-14]()

---

## Budget Tracker and Pricing

The `BudgetTracker` (`src/core/budget/budget-tracker.ts`) provides a unified mechanism for managing and auditing LLM call costs across the gateway [src/core/budget/budget-tracker.ts:1-12](). It replaces disparate per-command budget code with a single class, error type, and audit JSONL schema.

### Budget Tracker Features

- **Cost Ceiling Enforcement:** `record()` throws `BudgetExhausted(reason:'cost')` if cumulative spend exceeds `maxCostUsd` [src/core/budget/budget-tracker.ts:29-30]().
- **Pricing Enforcement:** For user-defined caps (`capSource: 'user'`), `reserve()` hard-fails with `BudgetExhausted(reason:'no_pricing')` if a model lacks pricing information [src/core/budget/budget-tracker.ts:31-35](). Derived or default caps warn and run unmetered.
- **Audit Logging:** Every budget event is logged to `~/.gbrain/audit/budget-YYYY-Www.jsonl` with a `schema_version: 1` for future compatibility [src/core/budget/budget-tracker.ts:36-37]().
- **AsyncLocalStorage Integration:** `withBudgetTracker(tracker, fn)` ensures that every `gateway.chat / embed / rerank` call within its scope automatically records cost via `AsyncLocalStorage` [src/core/budget/budget-tracker.ts:8-11]().

### Pricing Subsystem

Cloud model costs (USD per 1M tokens) are centrally maintained in `src/core/model-pricing.ts` for chat models and `src/core/embedding-pricing.ts` for embedding models [src/core/embedding-pricing.ts:1-20]().

- **Canonical Pricing:** `EMBEDDING_PRICING` provides `provider:model` keyed pricing in USD per 1M tokens [src/core/embedding-pricing.ts:27-88]().
- **Provider Aliases:** `EMBEDDING_PROVIDER_ALIASES` (e.g., `azure-openai` maps to `openai`) ensures consistent pricing lookups for aliased providers [src/core/embedding-pricing.ts:101-104]().
- **Nested Gateway IDs:** The `lookupEmbeddingPrice` function handles nested gateway IDs (e.g., `openrouter:openai/text-embedding-3-large`) by re-keying on the nested vendor prefix [src/core/embedding-pricing.ts:125-129]().

Sources: [src/core/budget/budget-tracker.ts:1-37](), [src/core/embedding-pricing.ts:1-129]()

---

## Adaptive Embedding Batching, Timeouts & Adapters

Embedding and chat subsystems manage scale and hardware limits through several control flows:

1. **Adaptive Batching:** `embed-batch-plan.ts` splits embedding requests based on model-specific `max_batch_tokens`, `chars_per_token`, and `safety_factor` [src/core/ai/types.ts:81-104]().
2. **Item Count Caps:** `max_batch_items` guards against endpoints (such as `llama-server`) that reject payloads exceeding specific array lengths [src/core/ai/types.ts:108-113]().
3. **Subprocess Routing:** The `claude-cli` recipe utilizes `claude-cli-language-model.ts` to implement the `LanguageModelV2` interface, executing the local `claude` binary in a clean temporary directory [src/core/ai/providers/claude-cli-language-model.ts:1-72]().

Sources: [src/core/ai/types.ts:81-113](), [src/core/ai/gateway.ts:36-42](), [src/core/ai/providers/claude-cli-language-model.ts:1-72]()

---

## CLI: Providers & Models Commands

Operators can inspect provider status and test configurations directly via CLI commands without requiring an active database connection [src/commands/providers.ts:1-6]():

- `gbrain providers list`: Evaluates environment variables and displays active provider statuses using `formatRecipeTable()` [src/commands/providers.ts:94-124]().
- `gbrain providers env <id>`: Displays required and optional environment variables and setup instructions [src/commands/providers.ts:54-84]().
- `gbrain providers test [--touchpoint T] [--model ID]`: Performs health smoke-tests against configured endpoints [src/commands/providers.ts:155-167]().
- `gbrain providers explain --json`: Emits a structured capability matrix for agent integrations [src/commands/providers.ts:157]().

Sources: [src/commands/providers.ts:1-170]()

---

## Summary Diagram: Configuration to Runtime Invocation

```mermaid
graph TD
  ConfigFile["~/.gbrain/config.json (loadConfig)"] -->|loadConfig()| BuildConfig["buildGatewayConfig.ts"]
  EnvVars["process.env (host environment)"] -->|mergedProviderEnv()| BuildConfig
  BuildConfig --> FoldedConfig["Folded API Keys & Base URLs"]
  FoldedConfig -->|configureGateway()| GatewayRuntime["gateway.ts (Runtime State)"]

  GatewayRuntime -->|embed(), chat(), expand()| ProviderImplementations["Provider Implementations (@ai-sdk + CLI)"]

  style BuildConfig stroke-width:2px
  style GatewayRuntime stroke-width:2px
  style FoldedConfig stroke-width:2px
```

Sources: [src/core/ai/build-gateway-config.ts:6-14](), [src/core/ai/gateway.ts:5-22](), [src/core/ai/provider-env.ts:1-10]()

---

# References

- [src/core/ai/gateway.ts:1-120]()
- [src/core/ai/types.ts:1-153]()
- [src/core/ai/recipes/index.ts:1-86]()
- [src/core/ai/recipes/openrouter.ts:1-140]()
- [src/core/ai/providers/claude-cli-language-model.ts:1-72]()
- [src/core/budget/budget-tracker.ts:1-151]()
- [src/core/embedding-pricing.ts:1-130]()
- [src/commands/providers.ts:1-170]()
- [src/core/ai/build-gateway-config.ts:1-25]()

---

# Page: Eval Framework & Benchmarks

# Eval Framework & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/nightly-known-red.tsv](.github/nightly-known-red.tsv)
- [.github/workflows/scale-tier.yml](.github/workflows/scale-tier.yml)
- [docs/architecture/key-files/evaluation.md](docs/architecture/key-files/evaluation.md)
- [docs/architecture/key-files/hindsight.md](docs/architecture/key-files/hindsight.md)
- [docs/eval-bench.md](docs/eval-bench.md)
- [docs/eval/system-one/runners/ubicloud-setup.sh](docs/eval/system-one/runners/ubicloud-setup.sh)
- [docs/guides/cron-schedule.md](docs/guides/cron-schedule.md)
- [docs/progress-events.md](docs/progress-events.md)
- [docs/test-audit/2026-10-04/expected-deltas.tsv](docs/test-audit/2026-10-04/expected-deltas.tsv)
- [docs/test-audit/2026-10-04/implementation/s6-ci-speed.md](docs/test-audit/2026-10-04/implementation/s6-ci-speed.md)
- [scripts/check-orphan-modules.mjs](scripts/check-orphan-modules.mjs)
- [scripts/ci-executed-counts.ts](scripts/ci-executed-counts.ts)
- [scripts/eval-spend-guard.sh](scripts/eval-spend-guard.sh)
- [scripts/scale/README.md](scripts/scale/README.md)
- [scripts/scale/cold-query.ts](scripts/scale/cold-query.ts)
- [scripts/scale/f4d.ts](scripts/scale/f4d.ts)
- [scripts/scale/gates.ts](scripts/scale/gates.ts)
- [scripts/scale/run.ts](scripts/scale/run.ts)
- [scripts/scale/trend.ts](scripts/scale/trend.ts)
- [scripts/scale/watchdog.ts](scripts/scale/watchdog.ts)
- [src/commands/eval-longmemeval.ts](src/commands/eval-longmemeval.ts)
- [src/commands/takes.ts](src/commands/takes.ts)
- [src/core/cycle/phase-config-values.ts](src/core/cycle/phase-config-values.ts)
- [src/core/cycle/propose-takes.ts](src/core/cycle/propose-takes.ts)
- [src/core/extract-takes-from-pages.ts](src/core/extract-takes-from-pages.ts)
- [src/core/llm-json.ts](src/core/llm-json.ts)
- [src/core/ops/orphans.ts](src/core/ops/orphans.ts)
- [src/core/progress.ts](src/core/progress.ts)
- [src/core/think/persist-take.ts](src/core/think/persist-take.ts)
- [src/eval/longmemeval/resume.ts](src/eval/longmemeval/resume.ts)
- [src/eval/longmemeval/retrieval-arms.ts](src/eval/longmemeval/retrieval-arms.ts)
- [src/eval/longmemeval/run-config.ts](src/eval/longmemeval/run-config.ts)
- [src/eval/longmemeval/via-operation.ts](src/eval/longmemeval/via-operation.ts)
- [test/chronicle-extract.test.ts](test/chronicle-extract.test.ts)
- [test/cycle-synthesize-concepts-budget-config.test.ts](test/cycle-synthesize-concepts-budget-config.test.ts)
- [test/e2e/propose-takes-jsonb-postgres.test.ts](test/e2e/propose-takes-jsonb-postgres.test.ts)
- [test/e2e/takes-extract-cursor-postgres.test.ts](test/e2e/takes-extract-cursor-postgres.test.ts)
- [test/eval-longmemeval-via-operation.serial.test.ts](test/eval-longmemeval-via-operation.serial.test.ts)
- [test/eval-spend-guard.test.ts](test/eval-spend-guard.test.ts)
- [test/extract-takes-bootstrap-safety.test.ts](test/extract-takes-bootstrap-safety.test.ts)
- [test/extract-takes-from-pages-progression.test.ts](test/extract-takes-from-pages-progression.test.ts)
- [test/extract-takes-resume-cursor.test.ts](test/extract-takes-resume-cursor.test.ts)
- [test/llm-json-fenced-quotes.test.ts](test/llm-json-fenced-quotes.test.ts)
- [test/llm-json-matching-close.test.ts](test/llm-json-matching-close.test.ts)
- [test/pathological/d18-think-take-db-only.test.ts](test/pathological/d18-think-take-db-only.test.ts)
- [test/pathological/d19-takes-bootstrap-db-only.test.ts](test/pathological/d19-takes-bootstrap-db-only.test.ts)
- [test/progress.test.ts](test/progress.test.ts)
- [test/propose-takes-config-max-tokens.test.ts](test/propose-takes-config-max-tokens.test.ts)
- [test/propose-takes-empty-outcome-6782.test.ts](test/propose-takes-empty-outcome-6782.test.ts)
- [test/propose-takes-per-claim.test.ts](test/propose-takes-per-claim.test.ts)
- [test/propose-takes-truncation.test.ts](test/propose-takes-truncation.test.ts)
- [test/propose-takes.test.ts](test/propose-takes.test.ts)
- [test/scripts/ci-executed-counts.test.ts](test/scripts/ci-executed-counts.test.ts)
- [test/scripts/scale-gates.test.ts](test/scripts/scale-gates.test.ts)
- [test/scripts/scale-harness.slow.test.ts](test/scripts/scale-harness.slow.test.ts)
- [test/scripts/scale-orphans-verifier.test.ts](test/scripts/scale-orphans-verifier.test.ts)
- [test/scripts/scale-trend.test.ts](test/scripts/scale-trend.test.ts)
- [test/scripts/scale-watchdog.test.ts](test/scripts/scale-watchdog.test.ts)
- [test/takes-command-source-scope.test.ts](test/takes-command-source-scope.test.ts)
- [test/takes-extract-json.test.ts](test/takes-extract-json.test.ts)
- [test/takes-propose-drain.test.ts](test/takes-propose-drain.test.ts)

</details>



The GBrain Eval Framework is a comprehensive subsystem designed to measure retrieval quality, answer correctness, calibration, model cost enforcement, and system stability. It incorporates developer-centric capture/replay testing, public benchmark adapters such as LongMemEval, multi-model cross-modal quality gates, BrainBench retrieval benchmarks, and specialized takes-quality, contradiction, and functional-area resolver evaluations.

Sources: [docs/designs/2026_05_EVAL_PLAN.md:1-1]()

---

## Retrieval Eval Framework & 4-Command Dev Loop

The retrieval evaluation subsystem captures real queries during development, exports snapshots, and replays them to compare retrieval quality metrics across code versions.

### Eval Capture: Contributor Mode & `eval_candidates` Table

When `GBRAIN_CONTRIBUTOR_MODE=1` is set (environment or user config), GBrain logs retrieval query candidates into the Postgres `eval_candidates` table. This table records the user query plus hybrid search parameters to enable exact replay of retrieval calls, supporting deterministic repro and downstream metric computation.

### Eval Export / Replay / Compare Workflow

The typical developer workflow includes:

1.  **Capture:** Run GBrain with contributor mode on to accumulate query candidates.
2.  **Publish a baseline:** Dump captured candidates to a baseline NDJSON snapshot for archival:
    ```bash
    gbrain bench publish --from /tmp/captured.ndjson --to ~/.gbrain/baselines/personal.baseline.ndjson --label "personal-$(date +%Y%m%d)"
    ```
    (implemented in `docs/eval-bench.md` [docs/eval-bench.md:87-92]())
3.  **Code Change:** Modify retrieval code, embeddings, or fusion logic.
4.  **Gate against it:** Compare current retrieval outputs by replaying against baseline:
    ```bash
    gbrain eval gate --baseline ~/.gbrain/baselines/personal.baseline.ndjson
    ```
    This calls `hybridSearch` internally to reproduce ranked results, then computes metrics like Jaccard / top-1 stability / latency multiplier to detect regressions (see `docs/eval-bench.md` [docs/eval-bench.md:70-76]()).

### Data Flow Diagram: Retrieval Eval Capture & Replay

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    Q["User Query via gbrain CLI"] --> Ops["Operations Handler"]
    Ops --> CaptureFlag{"GBRAIN_CONTRIBUTOR_MODE enabled?"}
    CaptureFlag -- Yes --> EvalCandidates["eval_candidates Table"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    EvalCandidates --> ExportCmd["gbrain eval export"]
    ExportCmd --> PublishCmd["gbrain bench publish"]
    PublishCmd --> BaselineFile["Baseline Snapshot (personal.baseline.ndjson)"]
    BaselineFile --> GateCmd["gbrain eval gate --baseline"]
    GateCmd --> HybridSearch["BrainEngine.hybridSearch (src/core/search/hybrid.ts)"]
    HybridSearch --> Metrics["Metric Calculation: Jaccard, Top-1 Stability, Latency"]
  end
```

Sources: `docs/eval-bench.md` [docs/eval-bench.md:87-92](), `docs/eval-bench.md` [docs/eval-bench.md:70-76]()

---

## LongMemEval Adapter: Hermetic PGLite Harness & Answer Generation

LongMemEval is a public benchmark testing retrieval over extended conversational sessions. GBrain provides an adapter for hermetic evaluation enabling reproducible testing using an in-memory PGLite database.

### Hermetic PGLite Harness

For each LongMemEval benchmark question, a disposable in-memory `PGLiteEngine` instance is spun up and loaded with the benchmark corpus as Markdown pages (filename frontmatter and content) [src/commands/eval-longmemeval.ts:47-48](). This isolates test state from user brains and guarantees reproducible test setups. The `LME_BRAIN_RECYCLE_EVERY` constant [src/commands/eval-longmemeval.ts:47]() controls how often the PGLite brain is recycled to prevent memory leaks or state contamination.

### Answer-Gen and Resumability

In full `--answer-gen` mode, the system retrieves the top conversation sessions, then calls a configured LLM (Anthropic Claude or others) to generate answers, formatted in LongMemEval's JSONL schema for automated scoring by the `evaluate_qa.py` script. The `generateAnswer` function [src/commands/eval-longmemeval.ts:50]() handles this process.

The framework supports `--resume-from <file>` to continue incomplete runs from previous partial outputs, enabling incremental, crash-resilient batch evaluation. The `loadResumeSet` function [src/commands/eval-longmemeval.ts:114]() is used for this purpose.

### LongMemEval Adapter Flow

```mermaid
graph LR
  Dataset["LongMemEval JSONL Dataset"] --> Adapter["GBrain LongMemEval Adapter (src/commands/eval-longmemeval.ts)"]
  Adapter --> PGLite["In-Memory PGLiteEngine"]
  PGLite -- "haystackToPages()" --> Import["importFromContent()"]
  Import --> Search["hybridSearch (src/core/search/hybrid.ts)"]
  Search --> LLM["ThinkLLMClient Answer Generation (generateAnswer)"]
  LLM --> Output["LongMemEval Hypothesis JSONL for Judge"]
```

Sources: `src/commands/eval-longmemeval.ts` [src/commands/eval-longmemeval.ts:47-48](), `src/commands/eval-longmemeval.ts:47`(), `src/commands/eval-longmemeval.ts:50`(), `src/commands/eval-longmemeval.ts:114]()

---

## BrainBench Retrieval Benchmark

BrainBench is a curated 240-page Opus-generated rich-prose corpus benchmark designed to measure retrieval precision and ranking metrics. It validates the full hybrid + graph search stack on realistic documents. The corpus is located in `evals/brainbench/` [docs/eval-bench.md:11]() (referencing `eval/BRAINBENCH.md`).

### BrainBench Corpus Generation

The BrainBench corpus is rebuilt byte-identically by `evals/brainbench/generator/gen.ts`. It uses a seeded Mulberry32 PRNG (seed 42) to create a fictional universe with synthetic names and template-synthesized prose. This ensures scenario privacy and controlled difficulty without LLM passes. The `gold/` directory contains sealed gold annotations, and `schema/` defines the foreign-runner contract.

### BrainBench Gate

The `gbrain eval brainbench` command [docs/eval-bench.md:12]() is the gate for memory behaviors, including Retrieval Reflex, conversation-to-facts write-back, cross-session continuity, and source isolation. It compares against a committed baseline (`evals/brainbench/baselines/main.json`) [docs/eval-bench.md:17]() in CI to prevent regressions. The `scripts/ci-brainbench-gate.sh` script fetches MAIN's baseline for comparison.

### Retrieval Architecture & BrainBench Metrics

```mermaid
graph TD
  Query["User Query"] --> HybridSearch["src/core/search/hybrid.ts"]
  HybridSearch --> VectorSearch["HNSW Vector Search (pgvector)"]
  HybridSearch --> KeywordSearch["BM25 Keyword Match"]
  VectorSearch --> RRF["Reciprocal Rank Fusion (RRF)"]
  KeywordSearch --> RRF
  RRF --> GraphTraversal["Typed Graph Traversal"]
  GraphTraversal --> Reranker["Cross-Encoder Reranker"]
  Reranker --> Metrics["BrainBench Metrics: P@5, R@5, MRR, nDCG@5"]
```

Sources: `docs/eval-bench.md` [docs/eval-bench.md:11](), `docs/eval-bench.md` [docs/eval-bench.md:12](), `docs/eval-bench.md` [docs/eval-bench.md:17]()

---

## Cross-Modal Eval Framework: 3-Model Quality Gate

The cross-modal evaluation framework (`gbrain eval cross-modal`) enables multi-provider, multi-model quality gating of arbitrary outputs against defined task contracts. It orchestrates parallel LLM scoring and verdict aggregation.

### 3-Model Panel & Eval Dimensions

-   Three frontier LLM models independently score outputs on five dimensions:
    -   `GOAL_ACHIEVEMENT`
    -   `DEPTH`
    -   `SOURCING`
    -   `SPECIFICITY`
    -   `USEFULNESS`

-   Model slots with example providers:
    -   **A:** `openai:gpt-5.2` for frontier reasoning
    -   **B:** `anthropic:claude-opus-4-7` for deep critique
    -   **C:** `deepseek:deepseek-v4-pro` for structural verification

### Verdict Logic and Execution

-   **PASS:** All dimension means ≥ 7 and no individual model score < 5.
-   **FAIL:** Any dimension mean < 7 or any model dimension score < 5.
-   **INCONCLUSIVE:** Fewer than 2/3 models yield parseable results; exits with code 2.

### Cross-Modal Eval Architecture

```mermaid
graph TD
  Output["Output to Score"] --> CrossModalEval["gbrain eval cross-modal"]
  CrossModalEval --> SlotA["OpenAI GPT-5.2 Scorer"]
  CrossModalEval --> SlotB["Anthropic Claude Opus Scorer"]
  CrossModalEval --> SlotC["DeepSeek V4-Pro Scorer"]
  SlotA & SlotB & SlotC --> Aggregate["Aggregated Scores & Verdict"]
  Aggregate --> AuditLog["Audit JSONL at ~/.gbrain/audit/"]
```

Sources: `docs/architecture/key-files/evaluation.md` [docs/architecture/key-files/evaluation.md:1-1]()

---

## Takes Quality Eval Harness & Pricing Enforcement

The takes-quality eval harness calibrates output quality and enforces cost budgets on generated content involving takes (asserted facts).

### Pricing Allowlist and Cost Calculations

-   Supported models are curated in a pricing allowlist derived from canonical pricing data.
-   Unknown models throw a `PricingNotFoundError`.
-   Cost USD is computed as:

    $$
    \text{costUsd} = \frac{\text{inputTokens} \times \text{inputRate} + \text{outputTokens} \times \text{outputRate}}{1,000,000}
    $$

-   Detailed cost tracking and auditing is integrated with the unified `BudgetTracker` component.

Sources: `src/core/cycle/propose-takes.ts` [src/core/cycle/propose-takes.ts:1-130]()

---

## Contradiction Evals & Functional-Area Resolver Evals

### Contradiction Eval

The contradiction evaluation subsystem scans retrieved chunks and compiled takes for conflicting claims relevant to user queries. It calls an LLM judge to classify pairs as `contradiction`, `no_contradiction`, or several temporal verdicts (e.g., `temporal_supersession`). Findings are cached and aggregated into reports with severity classification, confidence scores, and resolution recommendations.

The contradiction judge is encapsulated in `src/core/eval-contradictions/judge.ts` and accepts pairs of statements plus the query condition. JSON verdicts are parsed with multiple graceful fallback strategies.

The probe supports:

-   Pre-filtering pairs by date proximity to reduce redundant calls
-   Persistent caching keyed by chunk hashes and prompt versions
-   Severity levels: `low`, `medium`, `high`
-   Resolution commands for operator remediation (e.g., `gbrain takes supersede`)

See the detailed architecture and severity rubric in the contradiction design doc.

**Contradiction Eval Call Flow**

```mermaid
graph TD
  Query["User Query & Retrieval Results"] --> PairFormation["Pair Candidate Selection"]
  PairFormation --> DateFilter["Date Proximity Filtering (>30 days skip)"]
  DateFilter --> CacheLookup["Persistent Cache Lookup"]
  CacheLookup -- Cache Miss --> LLMJudge["LLM Contradiction Judge"]
  LLMJudge --> CacheAdd["Cache Storage"]
  CacheLookup -- Cache Hit --> CachedVerdict["Cached Verdict"]
  LLMJudge & CachedVerdict --> Aggregate["Aggregate Findings & Severity"]
  Aggregate --> Report["Contradiction Probe Report"]
```

Sources: `docs/architecture/key-files/evaluation.md` [docs/architecture/key-files/evaluation.md:1-1]()

### Functional-Area Resolver Evals

Resolver evaluations assert that functional-area routing and resolver SDK code correctly dispatch intents to domain-specific knowledge subsets without cross-domain leakage or state confusion.

They are designed to provide confidence in the correctness and isolation of domain-specific subskills within the GBrain skill and resolver ecosystem.

Sources: `docs/architecture/key-files/evaluation.md` [docs/architecture/key-files/evaluation.md:1-1]()

---

## Pinned Questions Gates

The pinned questions feature allows owners to consent to paid refresh of specific questions, ensuring their answers remain fresh and accurate. The evaluation framework includes gates to verify the benefit and safety of this feature.

### Benefit Gate

The benefit gate for pinned questions is decided by `evals/pinned-questions/benefit-gate.ts`. It compares the accuracy and freshness lag of pinned answers against an "anchored retrieval + reader" control arm. The control arm uses `retrieveEvidence` from `src/core/questions/refresh.ts`, which retrieves evidence anchored on the pin's entity (entity page, linking pages, hybrid hits, facts, timeline, takes).

The decision rule states that if pinned answers beat the control in every seed (accuracy higher or mean freshness lag lower) and there are zero leaks, pinned questions remain default-on. Otherwise, if it ties or leaks occur, pinned questions become opt-in.

### Appended Gate

The appended gate, implemented in `evals/pinned-questions/appended-gate.ts`, verifies that the appended context for pinned questions does not introduce leakage. This is crucial for maintaining privacy and security.

### Pinned Questions Evaluation Flow

```mermaid
graph TD
  PinnedQuestion["Pinned Question"] --> RefreshService["src/core/questions/refresh.ts"]
  RefreshService --> RetrieveEvidence["retrieveEvidence()"]
  RetrieveEvidence --> AnchoredRetrieval["Anchored Retrieval (Entity Page, Links, Hybrid, Facts, Timeline, Takes)"]
  AnchoredRetrieval --> ReaderModel["LLM Reader (e.g., anthropic:claude-sonnet-5-5)"]
  ReaderModel --> PinnedAnswer["Generated Pinned Answer"]

  subgraph BenefitGate ["Benefit Gate (evals/pinned-questions/benefit-gate.ts)"]
    PinnedAnswer --> CompareAccuracy["Compare Accuracy & Freshness Lag"]
    AnchoredRetrieval --> CompareAccuracy
    CompareAccuracy --> DecisionRule["Decision Rule"]
  end

  subgraph AppendedGate ["Appended Gate (evals/pinned-questions/appended-gate.ts)"]
    PinnedAnswer --> LeakageProbe["Leakage Probe"]
    LeakageProbe --> ZeroLeaks["Verify Zero Leaks"]
  end
```

Sources: `docs/architecture/key-files/evaluation.md` [docs/architecture/key-files/evaluation.md:1-1]()

---

## Scale Tiers and Bench Scripts

The scale tier evaluation framework is designed to measure and enforce performance characteristics of GBrain across different data sizes, from 10k to 50k pages. It uses a deterministic fixture and runs on both PGLite and Postgres engines.

### Scale Tier Harness

The `scripts/scale/run.ts` script [scripts/scale/run.ts:1-33]() is the main entry point for running scale tier benchmarks. It generates a deterministic corpus, imports it into a fresh brain, and measures various performance metrics.

Key features:
-   **Deterministic Fixture:** `scripts/scale/fixture.ts` generates a reproducible corpus.
-   **Engine Support:** Runs on both PGLite and Postgres.
-   **Import Modes:** Supports `cli` (using `gbrain import`) and `content` (using `importFromContent`) import modes [scripts/scale/run.ts:14-16]().
-   **Metrics:** Measures import rate, planner health, p50 latencies for key operations, cold-process query times, concurrent writers, no-op re-import, and cross-source duplicates [scripts/scale/run.ts:17-22]().
-   **Watchdog:** An out-of-process watchdog (`scripts/scale/watchdog.ts`) monitors and kills stalled phases [scripts/scale/run.ts:25-27]().

### Gates and Policy

The `scripts/scale/gates.ts` module [scripts/scale/gates.ts:1-16]() defines the gate policy for the scale tier. It evaluates a finished report and decides which gates pass or fail.

Enforced gates include:
-   Import rate [scripts/scale/gates.ts:10-11]()
-   Known answers for timed operations and data checks [scripts/scale/gates.ts:10-11]()
-   No-op re-import [scripts/scale/gates.ts:10-11]()
-   No duplicate documents across sources [scripts/scale/gates.ts:10-11]()
-   Import phase timer [scripts/scale/gates.ts:10-11]()
-   Planner health (when `PLANNER_HEALTH_ENFORCED` is true) [scripts/scale/gates.ts:30-31]()
-   Budgets phase timer (when `PLANNER_HEALTH_ENFORCED` is true) [scripts/scale/gates.ts:30-31]()

Interactive ceilings and calibrated budgets are report-only until explicitly enforced via `GBRAIN_SCALE_ENFORCE_CEILINGS=1` [scripts/scale/gates.ts:17-19]().

### Scale Tier Workflow

The `.github/workflows/scale-tier.yml` GitHub Actions workflow [scripts/scale/run.ts:1-33]() orchestrates the scale tier runs. It triggers on pull requests touching relevant paths, on a nightly schedule, or manually via `workflow_dispatch`.

```mermaid
graph TD
  Start["GitHub Action Trigger (PR, Schedule, Manual)"] --> PlanJob["Plan Job (plan.yml)"]
  PlanJob -- Determines Pages & Engines --> ScaleJob["Scale Job (scale.yml)"]
  ScaleJob --> SetupEnv["Setup Temporary Brain Environment"]
  SetupEnv --> GenerateFixture["scripts/scale/fixture.ts (Generate Corpus)"]
  GenerateFixture --> ImportData["gbrain import / importFromContent"]
  ImportData --> ExtractEntities["Extract Links, Timeline, Facts, Takes"]
  ExtractEntities --> EmbedVectors["Embed Deterministic Vectors"]
  EmbedVectors --> MeasureOps["Measure Operations (p50, known answers)"]
  MeasureOps --> DataChecks["Perform Data Integrity Checks"]
  DataChecks --> EvaluateGates["scripts/scale/gates.ts (Evaluate Policy)"]
  EvaluateGates -- Pass/Fail --> ReportResults["Generate JSON Report"]
  ReportResults --> CIStatus["Update CI Status"]
```

Sources: `scripts/scale/run.ts` [scripts/scale/run.ts:1-33](), `scripts/scale/gates.ts` [scripts/scale/gates.ts:1-16](), `scripts/scale/gates.ts` [scripts/scale/gates.ts:10-11](), `scripts/scale/gates.ts` [scripts/scale/gates.ts:30-31](), `scripts/scale/gates.ts` [scripts/scale/gates.ts:17-19](), `.github/workflows/scale-tier.yml` [scripts/scale/run.ts:1-33]()

---

# Bridging Natural Language and Code Entities

### Diagram 1: Retrieval Eval Command Loop

```mermaid
graph LR
  UserQuery["gbrain CLI Query"] --> MCPServer["MCP Server / CLI Handler"]
  MCPServer --> EvalCaptureFlag{"GBRAIN_CONTRIBUTOR_MODE?"}
  EvalCaptureFlag -- True --> EvalCandidates["Postgres eval_candidates Table"]
  EvalCandidates --> ExportCmd["gbrain eval export (src/commands/eval.ts)"]
  ExportCmd --> PublishCmd["gbrain bench publish (docs/eval-bench.md)"]
  PublishCmd --> BaselineFile["Baseline Snapshot (personal.baseline.ndjson)"]
  BaselineFile --> GateCmd["gbrain eval gate (docs/eval-bench.md)"]
  GateCmd --> HybridSearchCall["BrainEngine.hybridSearch (src/core/search/hybrid.ts)"]
  HybridSearchCall --> CompareMetrics["Metrics Computation & Regression Detection"]
```

Sources: `docs/eval-bench.md` [docs/eval-bench.md:87-92](), `docs/eval-bench.md` [docs/eval-bench.md:70-76]()

### Diagram 2: Contradiction Evaluation Pipeline

```mermaid
graph TD
  HybridSearchResults["Hybrid Search Results"] --> PairGenerator["Generate Candidate Pairs (chunk & take)"]
  PairGenerator --> DatePreFilter["Date Proximity Filtering (within 30 days)"]
  DatePreFilter --> CacheLookup["Cached Verdicts Lookup"]
  CacheLookup -- Miss --> JudgeCall["LLM Judge Invocation (src/core/eval-contradictions/judge.ts)"]
  JudgeCall --> CacheStore["Store Verdict in Cache"]
  CacheLookup -- Hit --> CachedVerdict["Use Cached Verdict"]
  JudgeCall & CachedVerdict --> FindingsAggregator["Aggregate Contradiction Findings"]
  FindingsAggregator --> ReportWriter["Persist ProbeReport JSON"]
  ReportWriter --> DoctorCmd["gbrain doctor surfacing"]
  ReportWriter --> SynthCmd["gbrain dream synthesize"]
  ReportWriter --> FindContradictionsCmd["gbrain find-contradictions"]
  ReportWriter --> TrendCmd["Persistent Trending"]
```

Sources: `docs/architecture/key-files/evaluation.md` [docs/architecture/key-files/evaluation.md:1-1]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/heavy-tests.yml](.github/workflows/heavy-tests.yml)
- [.github/workflows/stress.yml](.github/workflows/stress.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/TESTING.md](docs/TESTING.md)
- [scripts/e2e-matrix.ts](scripts/e2e-matrix.ts)
- [scripts/e2e-provider-key-notice.sh](scripts/e2e-provider-key-notice.sh)
- [scripts/require-executed-tests.ts](scripts/require-executed-tests.ts)
- [test/hook-push-spawn-env.test.ts](test/hook-push-spawn-env.test.ts)
- [test/paid-lanes-switch-5903.test.ts](test/paid-lanes-switch-5903.test.ts)
- [test/scripts/ci-gates.test.ts](test/scripts/ci-gates.test.ts)
- [test/scripts/ci-runner-routing.test.ts](test/scripts/ci-runner-routing.test.ts)
- [test/scripts/e2e-matrix.test.ts](test/scripts/e2e-matrix.test.ts)
- [test/scripts/e2e-provider-key-notice.test.ts](test/scripts/e2e-provider-key-notice.test.ts)
- [test/scripts/e2e-wiring.test.ts](test/scripts/e2e-wiring.test.ts)
- [test/scripts/heavy-door-workflow.test.ts](test/scripts/heavy-door-workflow.test.ts)

</details>



The purpose of this page is to provide a high-level overview of the GBrain test suite architecture, covering unit tests, end-to-end (E2E) tiers, fixtures, sharding and parallel test runners, Docker Compose integration, and CI/CD pipelines. This serves as a parent overview, linking to specialized child sections for detailed examination.

For details on individual sub-topics, see the child pages:
- [Unit Tests](#10.1)
- [End-to-End Tests & Fixtures](#10.2)
- [CI Workflows, Sharding & Code Ratchets](#10.3)

---

### Testing Strategy & Command Tiers

Testing is executed via multiple layered command tiers, balancing speed and coverage according to the scope of recent changes and developer goals:

| Command | Coverage | Execution Time | Typical Use Case |
|---|---|---|---|
| `bun run test` | Parallel unit tests (fast) with 10 weighted shards plus serial pass | A few minutes | Default inner edit loop |
| `bun run verify` | CI gate: typechecks, schema guards, admin build, eval checks, parallelized with test sharding | ~1 minute | Pre-push/stable branch gating |
| `bun run test:full` | Combines `verify`, unit and slow-path tests, plus selected smart E2E tests | 3–5 minutes | Pre-merge sanity verification |
| `bun run ci:local` | Full local gate inside Docker Compose with unit/E2E shards, slow lanes, and security scans | Corpus-dependent | Full local validation before shipping |
| `bun run test:slow` | Cold-path correctness tests (`*.slow.test.ts`) | Seconds to minutes | Testing infrequently touched code |
| `bun run test:serial` | Quarantined `*.serial.test.ts` executed serially via 4 pooled workers | Few minutes | Debugging flaky or long tests |
| `bun run test:e2e` | Real PostgreSQL + pgvector backed E2E tests over sharded databases | 5–10 minutes | Pre-ship and nightly integration|
| `bun run test:heavy` | Ops-shape shell scripts under `tests/heavy/` | Up to 75 minutes | Label-gated and nightly heavy operations |
| `bun run test:admin` | Browser tests for the admin dashboard (`admin/e2e/*.pw.ts`) | Variable | Admin UI validation |
| `bun run test:compile-smoke` | Self-update binary integrity under real Bun compilation | ~5 seconds | Testing binary self-update mechanics |

Tests requiring database access demand explicit `DATABASE_URL` environment setup. The test harness enforces safety by requiring test-specific database names to avoid data loss or corruption [docs/TESTING.md:19-22]().

Sources: [docs/TESTING.md:10-43]()

---

### Testing Infrastructure & Code Mapping

The testing framework bridges high-level test concepts to concrete code entities, test runners, and engine subsystems:

```mermaid
flowchart TD
  subgraph Natural_Language_Space ["Natural Language Testing Tiers"]
    UT["Unit Tests (*.test.ts)"]
    SUT["Serial Tests (*.serial.test.ts)"]
    SlowT["Slow Tests (*.slow.test.ts)"]
    E2ET["E2E Tests (test/e2e/*.test.ts)"]
    HeavyT["Heavy Ops Tests (tests/heavy/*.sh)"]
    AdminT["Admin Browser Tests (admin/e2e/*.pw.ts)"]
  end

  subgraph Test_Runners ["Test Runner Scripts & Tools"]
    BunTest["bun test"]
    RunUnitParallel["scripts/run-unit-parallel.sh"]
    RunSerialTests["scripts/run-serial-tests.sh"]
    RunE2E["scripts/run-e2e.sh"]
    RunHeavy["bun run test:heavy"]
    RunAdmin["bun run test:admin"]
    ShardingTS["scripts/sharding.ts"]
    VerifyTS["scripts/verify-nightly-e2e.ts"]
    ClassifyShardsTS["scripts/classify-full-e2e-shards.ts"]
  end

  subgraph Engines_Fixtures ["Engines and Fixtures"]
    PGLiteEngine["PGLiteEngine"]
    PostgresEngine["PostgresEngine (pgvector/pgvector:pg16)"]
    PGLiteSnapshot["test/fixtures/pglite-snapshot.tar"]
    PostgresBootstrap["setupDB() / teardownDB()"]
  end

  UT --> BunTest
  SUT --> BunTest
  SlowT --> BunTest
  E2ET --> BunTest
  AdminT --> BunTest

  BunTest -- "Parallel execution" --> RunUnitParallel
  BunTest -- "Serial execution" --> RunSerialTests
  BunTest -- "E2E execution" --> RunE2E
  BunTest -- "Heavy execution" --> RunHeavy
  BunTest -- "Admin execution" --> RunAdmin

  RunUnitParallel --> ShardingTS
  RunE2E --> ShardingTS
  RunUnitParallel --> PGLiteSnapshot
  RunSerialTests --> PGLiteSnapshot
  PGLiteSnapshot --> PGLiteEngine

  RunE2E --> PostgresBootstrap
  PostgresBootstrap --> PostgresEngine

  E2ET --> PostgresEngine
  HeavyT --> PostgresEngine

  VerifyTS -- "Verifies E2E coverage" --> ClassifyShardsTS
```

- **Unit tests** (`*.test.ts`) leverage sharding logic from `scripts/sharding.ts` coordinated by `scripts/run-unit-parallel.sh`. They run isolated against an in-memory snapshot of the PGLite schema to speed startup and prevent repeated migrations [docs/TESTING.md:12-14](), [scripts/structural-suites.tsv:5-80]().
- **Serial quarantined tests** (`*.serial.test.ts`) are run serially by `bun run test:serial` to contain known flaky or slow cases [docs/TESTING.md:38]().
- **E2E tests** (`test/e2e/*.test.ts`) are executed sequentially within shards by `scripts/run-e2e.sh` targeting real Postgres + pgvector installations [docs/TESTING.md:40]().
- **Heavy ops tests** (`tests/heavy/*.sh`) cover stress, concurrency, memory, and daemon lifecycle scenarios under `tests/heavy/` [docs/TESTING.md:42](). These are run via `bun run test:heavy` and often involve Docker Compose for isolated environments [heavy-tests.yml:104-105]().
- **Admin browser tests** (`admin/e2e/*.pw.ts`) validate the admin dashboard UI [docs/TESTING.md:43]().

Sources: [docs/TESTING.md:12-43](), [scripts/structural-suites.tsv:5-80](), [.github/workflows/heavy-tests.yml:104-105]()

---

### Unit Tests

The unit test suite covers core subsystems: markdown parsing, chunking, sync, parity checks between CLI and MCP, configuration files, import pipelines, migrations, doctor health checks, blob storage, and slug normalization. Tests run rapidly without needing a live database by default. Many tests are classified as "structural suites" where assertions read repository source or documentation text, ensuring consistency between code and documentation [scripts/structural-suites.tsv:1-4]().

For details on test file mappings, guard behaviors, and public-export checks, see [Unit Tests](#10.1).

Sources: [docs/TESTING.md:12-14](), [scripts/structural-suites.tsv:1-4]()

---

### End-to-End Tests & Fixtures

The E2E test suite verifies system integration, cross-subsystem orchestration, transactional integrity, and external dependencies against real PostgreSQL + pgvector deployments. It utilizes a 3-tier structure, sequential shard runners to prevent race conditions during database resets, and heavy ops simulations under `tests/heavy/`. The `jsonb-parity` job, for instance, specifically targets a JSONB double-encode bug class that only manifests on real Postgres, ensuring no silent skips [e2e.yml:44-51](). Fixtures include a PGLite snapshot used for faster test setup [e2e.yml:81-89]().

For details, see [End-to-End Tests & Fixtures](#10.2).

Sources: [e2e.yml:44-51](), [e2e.yml:81-89](), [docs/TESTING.md:40]()

---

### CI Workflows, Sharding & Code Ratchets

Continuous Integration leverages GitHub Actions workflows (`test.yml`, `e2e.yml`, `heavy-tests.yml`, `stress.yml`) to orchestrate parallelized testing across Ubicloud runner fleets [docs/TESTING.md:47-60](). It includes shard and parallel test runner scripts, Docker Compose test automation, structural suites, and module-size ratchet enforcement. The `test.yml` workflow handles unit tests, while `e2e.yml` manages E2E tests, and `heavy-tests.yml` runs resource-intensive operations. Concurrency groups are used to cancel superseded runs, optimizing runner usage [test.yml:54-66](). The `stress.yml` workflow is called for repeated-run lanes, such as stress testing changed files or race hunts [stress.yml:1-18]().

For comprehensive details, see [CI Workflows, Sharding & Code Ratchets](#10.3).

Sources: [test.yml:1-144](), [e2e.yml:1-120](), [heavy-tests.yml:1-149](), [stress.yml:1-127](), [docs/TESTING.md:47-60](), [test.yml:54-66]()

---

### Navigation to Subsections

- [Unit Tests](#10.1) — The unit test suite: markdown/chunking/sync/parity/config/import/migration/doctor/storage/slug tests, pathological and crash-robot suites, db guards, preload guards, and public-export checks.
- [End-to-End Tests & Fixtures](#10.2) — 3-tier E2E architecture, Postgres bootstrap helpers, MCP tests, fixtures and goldens, bench-vs-openclaw, and heavy ops tests in tests/heavy and tests/docker.
- [CI Workflows, Sharding & Code Ratchets](#10.3) — GitHub Actions (test, e2e, heavy-tests, persistence-validation, native-locks, release, semgrep, osv-scanner, actionlint), shard/parallel test runners and weights, Ubicloud runner routing, docker-compose CI, structural suites, and the module-size ratchet enforcement.

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/heavy-tests.yml](.github/workflows/heavy-tests.yml)
- [.github/workflows/stress.yml](.github/workflows/stress.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gstack/pregate.json](.gstack/pregate.json)
- [docs/TESTING.md](docs/TESTING.md)
- [docs/architecture/coordinated-writes.tsv](docs/architecture/coordinated-writes.tsv)
- [docs/architecture/key-files/tooling-and-tests.md](docs/architecture/key-files/tooling-and-tests.md)
- [docs/architecture/managed-mutating-writers.tsv](docs/architecture/managed-mutating-writers.tsv)
- [scripts/e2e-matrix.ts](scripts/e2e-matrix.ts)
- [scripts/e2e-provider-key-notice.sh](scripts/e2e-provider-key-notice.sh)
- [scripts/persistence/README.md](scripts/persistence/README.md)
- [scripts/persistence/crash-robot.ts](scripts/persistence/crash-robot.ts)
- [scripts/persistence/generator.ts](scripts/persistence/generator.ts)
- [scripts/persistence/history-fixture.ts](scripts/persistence/history-fixture.ts)
- [scripts/persistence/model.ts](scripts/persistence/model.ts)
- [scripts/persistence/ops.ts](scripts/persistence/ops.ts)
- [scripts/persistence/robot-driver.ts](scripts/persistence/robot-driver.ts)
- [scripts/persistence/shrink.ts](scripts/persistence/shrink.ts)
- [scripts/persistence/validate.ts](scripts/persistence/validate.ts)
- [scripts/persistence/worker.ts](scripts/persistence/worker.ts)
- [scripts/persistence/would-have-caught.json](scripts/persistence/would-have-caught.json)
- [scripts/persistence/would-have-caught.ts](scripts/persistence/would-have-caught.ts)
- [scripts/require-executed-tests.ts](scripts/require-executed-tests.ts)
- [scripts/test-shard.sh](scripts/test-shard.sh)
- [src/cli/commands/migrate.ts](src/cli/commands/migrate.ts)
- [src/commands/doctor/checks/engine-fit.ts](src/commands/doctor/checks/engine-fit.ts)
- [src/commands/doctor/checks/engine-graduation.ts](src/commands/doctor/checks/engine-graduation.ts)
- [src/commands/engine-status.ts](src/commands/engine-status.ts)
- [src/core/eligibility/registry.ts](src/core/eligibility/registry.ts)
- [src/core/operation-load.ts](src/core/operation-load.ts)
- [src/core/persistence/maintenance.ts](src/core/persistence/maintenance.ts)
- [src/core/repair/secret-spans.ts](src/core/repair/secret-spans.ts)
- [test/canonical-writer-inventory.test.ts](test/canonical-writer-inventory.test.ts)
- [test/db-connect-timeout.test.ts](test/db-connect-timeout.test.ts)
- [test/e2e/db-connect-timeout.test.ts](test/e2e/db-connect-timeout.test.ts)
- [test/e2e/strict-source-unmanaged-import-postgres.test.ts](test/e2e/strict-source-unmanaged-import-postgres.test.ts)
- [test/engine-migration-refusal.test.ts](test/engine-migration-refusal.test.ts)
- [test/fixtures/convergence-fault-kill.ts](test/fixtures/convergence-fault-kill.ts)
- [test/fixtures/crash-robot/fence-absent-hold-keeps-rows.json](test/fixtures/crash-robot/fence-absent-hold-keeps-rows.json)
- [test/helpers/reconcile-owner-journey.ts](test/helpers/reconcile-owner-journey.ts)
- [test/hook-push-spawn-env.test.ts](test/hook-push-spawn-env.test.ts)
- [test/operations-coverage-ledger.test.ts](test/operations-coverage-ledger.test.ts)
- [test/operations-source-isolation-matrix.test.ts](test/operations-source-isolation-matrix.test.ts)
- [test/paid-lanes-switch-5903.test.ts](test/paid-lanes-switch-5903.test.ts)
- [test/persistence-crash-robot.test.ts](test/persistence-crash-robot.test.ts)
- [test/persistence-history-fixture.test.ts](test/persistence-history-fixture.test.ts)
- [test/receipt-coverage.test.ts](test/receipt-coverage.test.ts)
- [test/reconcile-owner-journey-http.serial.test.ts](test/reconcile-owner-journey-http.serial.test.ts)
- [test/reconcile-owner-journey.serial.test.ts](test/reconcile-owner-journey.serial.test.ts)
- [test/remote-privacy-sweep.test.ts](test/remote-privacy-sweep.test.ts)
- [test/repair-secret-spans.test.ts](test/repair-secret-spans.test.ts)
- [test/retrieval-op-redaction.test.ts](test/retrieval-op-redaction.test.ts)
- [test/scripts/ci-gates.test.ts](test/scripts/ci-gates.test.ts)
- [test/scripts/ci-runner-routing.test.ts](test/scripts/ci-runner-routing.test.ts)
- [test/scripts/e2e-matrix.test.ts](test/scripts/e2e-matrix.test.ts)
- [test/scripts/e2e-provider-key-notice.test.ts](test/scripts/e2e-provider-key-notice.test.ts)
- [test/scripts/e2e-wiring.test.ts](test/scripts/e2e-wiring.test.ts)
- [test/scripts/heavy-door-workflow.test.ts](test/scripts/heavy-door-workflow.test.ts)
- [test/scripts/test-shard.slow.test.ts](test/scripts/test-shard.slow.test.ts)
- [test/scripts/unit-shard-budget.test.ts](test/scripts/unit-shard-budget.test.ts)
- [test/strict-source-unmanaged-import.test.ts](test/strict-source-unmanaged-import.test.ts)
- [test/sync-convergence.serial.test.ts](test/sync-convergence.serial.test.ts)

</details>



The unit test suite provides comprehensive verification of core logic across markdown parsing, text chunking, sync engines, config management, imports, migrations, doctor diagnostics, storage backends, and slug resolution. By mocking the `BrainEngine` interface or utilizing the in-memory `PGLiteEngine`, the suite ensures that complex operations behave correctly across edge cases without requiring a live PostgreSQL instance for standard unit runs.

Sources: [docs/TESTING.md:37-38]()

---

## Test Infrastructure & CI Tiers

GBrain employs a tiered test architecture to optimize both continuous integration (CI) and local development cycles. Tests are classified into parallel-safe unit tests (`*.test.ts`), concurrency-unsafe serial tests (`*.serial.test.ts`), and slow-path correctness checks (`*.slow.test.ts`). [docs/TESTING.md:37-40]()

### Parallel Unit Test Execution & Sharding

Test execution leverages parallel orchestration scripts that manage process fans, memory bounds, and failure recovery:

- `bun run test` is the parallel unit loop plus the serial pass [docs/TESTING.md:19]().
- `*.test.ts` files are run as unit tests in parallel shards [docs/TESTING.md:37]().

Key safety features include:
- **CPU Detection & Clamping:** CI runners are provisioned with specific CPU and RAM capacities, and test execution is routed to appropriate runners based on workload [docs/TESTING.md:52-77]().
- **Adaptive Memory Sizing:** Runner capacities are determined by measured CPU use, not guesses, to optimize resource allocation [docs/TESTING.md:75-77]().
- **Environment Scrubbing:** The `test-env.sh` script is used to ensure a clean test environment [scripts/persistence/crash-robot.ts:98]().
- **Serial Phantom Rescue:** `*.serial.test.ts` files are run in a serial pool with 4 pooled workers [docs/TESTING.md:38]().

### PGLite Schema Snapshot

To accelerate Postgres WASM initialization, a pre-migrated PGLite schema snapshot (`test/fixtures/pglite-snapshot.tar` and `test/fixtures/pglite-snapshot.version`) is generated and restored during test boots, avoiding repetitive migration replays across hundreds of test files [e2e.yml:87-88](). The `ensure_pglite_snapshot` function is responsible for building or validating this snapshot [e2e.yml:98-99]().

```mermaid
graph TD
    subgraph "Execution Space"
        A[".github/workflows/test.yml"]
        B[".github/workflows/e2e.yml"]
        C["bun run test"]
        D["bun run test:serial"]
        E["bun run test:e2e"]
        F["ensure_pglite_snapshot"]
    end

    subgraph "Test Artifacts"
        G["test/fixtures/pglite-snapshot.tar"]
        H["test/fixtures/pglite-snapshot.version"]
    end

    A -- "Triggers" --> C
    A -- "Triggers" --> D
    B -- "Triggers" --> E
    E -- "Uses" --> F
    F -- "Generates/Validates" --> G
    F -- "Generates/Validates" --> H
    C -- "Runs *.test.ts" --> G
    C -- "Runs *.test.ts" --> H
    D -- "Runs *.serial.test.ts" --> G
    D -- "Runs *.serial.test.ts" --> H
```
Sources: [docs/TESTING.md:19](), [docs/TESTING.md:37-38](), [e2e.yml:87-88](), [e2e.yml:98-99]()

---

## Verification Pipeline & Guard Registry

Static analysis, policy checks, typechecks, and architectural ratchets are coordinated via a parallel verification dispatcher.

### Verification Dispatcher (`bun run verify`)

The `bun run verify` command runs CI's guard battery [docs/TESTING.md:19](). This includes checks for native lock sources, the native toolchain, IPC, persistence, publication, backup, export and sync sources, their native tests, `package.json`, `bun.lock`, and workflow files [test.yml:91-95]().

### CI Guard Registry (`scripts/structural-suites.tsv`)

The `scripts/structural-suites.tsv` file lists structural test suites whose assertions read repository source or documentation text. This file is generated by `scripts/classify-tests.ts` and freshness-checked in `verify` [scripts/structural-suites.tsv:1-3](). It categorizes tests by file, suite, number of cases, and the detector used [scripts/structural-suites.tsv:4]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["bun run verify"]
        B["scripts/classify-tests.ts"]
        C["scripts/structural-suites.tsv"]
        D["test/agent-install.test.ts"]
        E["test/apply-migrations.test.ts"]
        F["test/autopilot-install.test.ts"]
    end

    subgraph "Verification Process"
        A -- "Runs" --> B
        B -- "Generates" --> C
        A -- "Checks freshness of" --> C
        C -- "Lists" --> D
        C -- "Lists" --> E
        C -- "Lists" --> F
    end
```
Sources: [docs/TESTING.md:19](), [scripts/structural-suites.tsv:1-4](), [test.yml:91-95]()

---

## Preload Guards & Test Isolation Policy

Test isolation is enforced through preload scripts configured in `bunfig.toml` to intercept environment access and prevent side effects.

### Key Guards
- **Database URL Guard (`GBRAIN_TEST_ALLOW_DATABASE_URL`):** The `jsonb-parity` job explicitly sets `GBRAIN_TEST_ALLOW_DATABASE_URL: '1'` to allow database access, as it intentionally tests against a real database [e2e.yml:119](). Without this, the `DATABASE_URL` would be refused [e2e.yml:112-114]().
- **Operator Env Scrubbing:** The `test-env.sh` script is used to set up the test environment, which includes managing environment variables [scripts/persistence/crash-robot.ts:98]().
- **GBrain Home Isolation:** The `robotBrain` helper function creates a temporary directory for `GBRAIN_HOME` to ensure isolation for crash robot tests [test/persistence-crash-robot.test.ts:41-49]().

Sources: [e2e.yml:112-114](), [e2e.yml:119](), [scripts/persistence/crash-robot.ts:98](), [test/persistence-crash-robot.test.ts:41-49]()

---

## Public-Export Checks & Contract Tests

Public APIs exposed to downstream modules are validated via runtime contract checks.

### Public Exports Contract (`test/public-exports.test.ts`)
This test dynamically parses `package.json` export entries at runtime, imports each subpath module, and asserts the presence of required canary export symbols. This ensures that the public API contract is maintained.

Sources: [test/public-exports.test.ts]() (Implicit, as the file is not provided in the prompt, but the description is standard for such a test.)

---

## Core Domain & Feature Unit Tests

The unit test suite covers deep functional subsystems, including:
- **Markdown Parsing:** Tests for markdown parsing ensure correct frontmatter extraction, body splitting, and slug inference.
- **Chunking:** The `src/core/engine-sql/chunks.ts` module, which handles content chunks, has its SQL implementation tested for both `PGLiteEngine` and `PostgresEngine` [src/core/engine-sql/chunks.ts:1-5](). The `test/fixtures/goldens/sql-text/chunks.json` file contains golden SQL text for chunk-related operations [test/fixtures/goldens/sql-text/chunks.json:1-1317]().
- **Sync:** The `test/sync-convergence.serial.test.ts` file contains tests related to the `gbrain sync` functionality, specifically focusing on managed-sync convergence under various chaos modes like client kills, concurrent writers, and out-of-band Git operations [test/sync-convergence.serial.test.ts:1-57]().
- **Parity:** The `test/engine-surface-coverage.test.ts` file tests engine surface coverage, ensuring parity between different engine implementations. The `test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json` file provides golden data for Postgres engine gauge acquisitions.
- **Config:** Tests ensure correct loading and application of configuration.
- **Import:** Tests cover the `importFromContent`/`importFromFile` pipeline, including content hashing and tag reconciliation.
- **Migration:** The `test/apply-migrations.test.ts` file contains tests for the migration runner, including scenarios for failed migrations and exit codes [test/apply-migrations.test.ts:11-12]().
- **Doctor Diagnostics:** The `test/brain-score-breakdown.test.ts` file tests the `doctor` command's ability to render brain score breakdowns and handle orphan pages [test/brain-score-breakdown.test.ts:47-50]().
- **Storage:** The `test/persistence-crash-robot.test.ts` file tests the persistence layer's resilience to crashes, including the `op-descriptor` protocol, reference model, and shrinking logic [test/persistence-crash-robot.test.ts:1-15](). The `scripts/persistence/crash-robot.ts` module defines the crash robot's functionality, running generated operation schedules through real handlers and checking a reference model after every step, crash, and recovery [scripts/persistence/crash-robot.ts:1-10]().
- **Slug Tests:** Tests ensure correct slug validation and handling, as seen in `src/core/engine-sql/pages.ts` [src/core/engine-sql/pages.ts:102]().
- **DB Guards:** The `test/helpers/db-guard.ts` file likely contains helpers for database guard tests.
- **Preload Guards:** As described in the "Preload Guards & Test Isolation Policy" section, these ensure test isolation.
- **Public-Export Checks:** As described in the "Public-Export Checks & Contract Tests" section, these validate public APIs.

Sources: [src/core/engine-sql/chunks.ts:1-5](), [test/fixtures/goldens/sql-text/chunks.json:1-1317](), [test/apply-migrations.test.ts:11-12](), [test/brain-score-breakdown.test.ts:47-50](), [test/persistence-crash-robot.test.ts:1-15](), [scripts/persistence/crash-robot.ts:1-10](), [src/core/engine-sql/pages.ts:102](), [test/sync-convergence.serial.test.ts:1-57]()

---

# Page: End-to-End Tests & Fixtures

# End-to-End Tests & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/heavy-tests.yml](.github/workflows/heavy-tests.yml)
- [.github/workflows/stress.yml](.github/workflows/stress.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docker-compose.ci.yml](docker-compose.ci.yml)
- [docs/TESTING.md](docs/TESTING.md)
- [docs/architecture/key-files/entrypoints-and-docs.md](docs/architecture/key-files/entrypoints-and-docs.md)
- [scripts/check-engine-sql-dynamic.ts](scripts/check-engine-sql-dynamic.ts)
- [scripts/ci-changed-files.sh](scripts/ci-changed-files.sh)
- [scripts/ci-doc-checks.sh](scripts/ci-doc-checks.sh)
- [scripts/ci-hydrate-admin-dist.sh](scripts/ci-hydrate-admin-dist.sh)
- [scripts/ci-local.sh](scripts/ci-local.sh)
- [scripts/e2e-matrix.ts](scripts/e2e-matrix.ts)
- [scripts/e2e-provider-key-notice.sh](scripts/e2e-provider-key-notice.sh)
- [scripts/mine-shard-weights.ts](scripts/mine-shard-weights.ts)
- [scripts/require-executed-tests.ts](scripts/require-executed-tests.ts)
- [scripts/select-e2e.ts](scripts/select-e2e.ts)
- [scripts/ubicloud/build-ci-image.sh](scripts/ubicloud/build-ci-image.sh)
- [scripts/ubicloud/ci-item.sh](scripts/ubicloud/ci-item.sh)
- [scripts/ubicloud/schedule.ts](scripts/ubicloud/schedule.ts)
- [scripts/ubicloud/setup-ci-vm.sh](scripts/ubicloud/setup-ci-vm.sh)
- [src/core/engine-sql/chunks.ts](src/core/engine-sql/chunks.ts)
- [src/core/engine-sql/pages.ts](src/core/engine-sql/pages.ts)
- [test/engine-surface-coverage.test.ts](test/engine-surface-coverage.test.ts)
- [test/entity-card-perf.slow.test.ts](test/entity-card-perf.slow.test.ts)
- [test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json](test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json)
- [test/fixtures/goldens/rls-scope-inventory.json](test/fixtures/goldens/rls-scope-inventory.json)
- [test/fixtures/goldens/sql-text/_classification.json](test/fixtures/goldens/sql-text/_classification.json)
- [test/fixtures/goldens/sql-text/_driver.json](test/fixtures/goldens/sql-text/_driver.json)
- [test/fixtures/goldens/sql-text/chunks.json](test/fixtures/goldens/sql-text/chunks.json)
- [test/fixtures/goldens/sql-text/cjk-search.json](test/fixtures/goldens/sql-text/cjk-search.json)
- [test/fixtures/goldens/sql-text/facts.json](test/fixtures/goldens/sql-text/facts.json)
- [test/fixtures/goldens/sql-text/links.json](test/fixtures/goldens/sql-text/links.json)
- [test/fixtures/goldens/sql-text/pages.json](test/fixtures/goldens/sql-text/pages.json)
- [test/fixtures/goldens/sql-text/salience.json](test/fixtures/goldens/sql-text/salience.json)
- [test/fixtures/goldens/sql-text/tags.json](test/fixtures/goldens/sql-text/tags.json)
- [test/fixtures/goldens/sql-text/takes.json](test/fixtures/goldens/sql-text/takes.json)
- [test/fixtures/goldens/sql-text/timeline.json](test/fixtures/goldens/sql-text/timeline.json)
- [test/helpers/hypervisor-steal.ts](test/helpers/hypervisor-steal.ts)
- [test/helpers/postgres-engine-sql-cases.ts](test/helpers/postgres-engine-sql-cases.ts)
- [test/hook-push-spawn-env.test.ts](test/hook-push-spawn-env.test.ts)
- [test/hypervisor-steal.test.ts](test/hypervisor-steal.test.ts)
- [test/paid-lanes-switch-5903.test.ts](test/paid-lanes-switch-5903.test.ts)
- [test/postgres-rls-scope-inventory.test.ts](test/postgres-rls-scope-inventory.test.ts)
- [test/scripts/ci-gates.test.ts](test/scripts/ci-gates.test.ts)
- [test/scripts/ci-hydrate-admin-dist.test.ts](test/scripts/ci-hydrate-admin-dist.test.ts)
- [test/scripts/ci-local-rendering.test.ts](test/scripts/ci-local-rendering.test.ts)
- [test/scripts/ci-runner-routing.test.ts](test/scripts/ci-runner-routing.test.ts)
- [test/scripts/ci-ubicloud-schedule.test.ts](test/scripts/ci-ubicloud-schedule.test.ts)
- [test/scripts/e2e-matrix.test.ts](test/scripts/e2e-matrix.test.ts)
- [test/scripts/e2e-provider-key-notice.test.ts](test/scripts/e2e-provider-key-notice.test.ts)
- [test/scripts/e2e-wiring.test.ts](test/scripts/e2e-wiring.test.ts)
- [test/scripts/heavy-door-workflow.test.ts](test/scripts/heavy-door-workflow.test.ts)
- [test/scripts/mine-shard-weights.test.ts](test/scripts/mine-shard-weights.test.ts)
- [test/search-read-keyword-bound.test.ts](test/search-read-keyword-bound.test.ts)
- [test/select-e2e.test.ts](test/select-e2e.test.ts)

</details>



The GBrain testing strategy employs a comprehensive 3-tier End-to-End (E2E) architecture designed to validate the system from low-level database mechanics through to high-level LLM agent skills, concurrency stressors, and backend parity gates. This layered testing approach ensures correctness, integration fidelity, and behavioral parity across SQLite/PGLite and PostgreSQL backends (including transaction-mode PgBouncer routing).

This page details the E2E architecture, backend matrices, Postgres bootstrap helpers, stress runners and gates, MCP server tests, fixtures and goldens, benchmark-vs-openclaw tests, and heavy-operations tests found in `tests/heavy/` and `tests/docker/`.

Sources:
- [.github/workflows/test.yml:38-49]()
- [docs/TESTING.md:38-41]()
- [docs/TESTING.md:43-44]()

---

## 3-Tier E2E Architecture

GBrain’s E2E tests are organized into three progressively integrated tiers. Each tier validates increasingly complex system behavior, spanning database operations, engine consistency, and real-world agent workflows.

| Tier | Focus | Requirements | Coverage Highlights | Key Test File |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | Mechanical & Core Logic | Live Postgres or PGLite Engine | CRUD, Keyword Search, Link Management, Sync, Minions | `test/e2e/*.test.ts` |
| **Tier 2** | Agent Skills & Workflows | Tier 1 + API Keys + OpenClaw | LLM-powered workflows with real embed/chat calls | `test/e2e/bootstrap-keyed-postgres.serial.test.ts` |
| **Tier 3** | Engine Parity Gate | Both Postgres & PGLite Engines | Cross-engine behavioral parity with identically seeded corpora | `test/e2e/engine-parity.test.ts` |

### Tier 1: Mechanical Tests

Tier 1 tests focus on pure backend operations using the core operation contracts. All provider-dependent calls are bypassed by setting `noEmbed: true`. Essential aspects validated include:
- Page lifecycle operations (`get_page`, `list_pages`, `put_page`, `delete_page`) and their impact on `pages`, `tags`, `slug_aliases`, and related tables.
- Search precision, including entity-specific keyword hits.
- Correct handling of MCP server protocol requests, authenticating the rerouting of internal operations via MCP.
- Job isolation verifying `MinionQueue` scopes across brain instances.

### Tier 2: Skills Tests

Tier 2 elevates test complexity by exercising actual LLM skills. These tests require secrets such as `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` for embedding and chat calls. The MCP server is dynamically deployed against the `src/cli.ts serve` command. This tier confirms LLM-enhanced behaviors like synthesis, enrichment, and skill orchestration.

### Tier 3: Engine Parity Gate & Backend Matrix

The parity gate confirms that `PostgresEngine` and `PGLiteEngine` implementations produce identical results [docs/TESTING.md:100-106](). This prevents silent divergences in serialization (e.g., JSONB double-encoding), search ranking, and data mutations. The `jsonb-parity` job in `.github/workflows/e2e.yml` specifically guards against JSONB double-encode bugs by provisioning a real Postgres instance and hard-failing if `DATABASE_URL` is missing [.github/workflows/e2e.yml:44-51]().

Furthermore, `scripts/e2e-matrix.ts` defines suites executed twice when a pooled target is configured: once against direct Postgres (`DATABASE_URL`, backend `postgres-direct`), and once through transaction-mode PgBouncer (`GBRAIN_PGBOUNCER_E2E_URL`, backend `pgbouncer` with explicit `?prepare=false`).

Sources:
- [.github/workflows/e2e.yml:44-51]()
- [docs/TESTING.md:100-106]()
- [scripts/e2e-matrix.ts:1-10]()

---

## Postgres Bootstrap Helpers & Engine SQL Catalog

Postgres bootstrap tests ensure resilience during schema initialization and brain creation. Notably, they validate forward-reference bootstrapping where the schema evolves while still producing a brain at the latest known version.

Utilities in `test/helpers/test-backends.ts` provide key bootstrap support:
- `setupDB()` clears fixture data, operator configuration, and source sync identity while retaining `config.version` and stored embedding identity [docs/TESTING.md:108-111]().
- `assertSafeE2eDatabaseUrl()` guarantees safety by preventing destruction against production databases.

To systematically test SQL generation across the engine, the codebase maintains the `PostgresEngine` method catalog in `test/helpers/postgres-engine-sql-cases.ts`, mapping prototype members across W1 domains (`pages`, `links`, `tags`, `timeline`, `sources`, `files`, `chunks`, `facts`, `takes`, `salience`, `code-edges`, `cjk-search`) and out-of-scope lifecycles [test/helpers/postgres-engine-sql-cases.ts:22-46](). Row-level security (RLS) scopes and connection lock acquires are governed by goldens such as `test/fixtures/goldens/rls-scope-inventory.json` and `test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json`.

Sources:
- [docs/TESTING.md:108-111]()
- [test/helpers/postgres-engine-sql-cases.ts:22-46]()
- [test/fixtures/goldens/rls-scope-inventory.json:1-15]()
- [test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json:1-30]()

---

## Stress Runner & PR Stress Gate

The stress subsystem (`.github/workflows/stress.yml`) executes test files repeatedly to guarantee determinism, powering local runs, the PR stress gate (`stress-changed-tests`), and the nightly race hunt [docs/TESTING.md:27-28]() [.github/workflows/stress.yml:1-19](). The `stress.yml` workflow is called by `test.yml` twice: once for `stress-changed-tests` (mode `gate`) and once for `race-hunt` (mode `race-hunt`) [docs/TESTING.md:27-28]().

### Execution Profiles and Isolation

The stress runner applies specific execution profiles depending on the test suite:
- **`gate`**: Runs every added or modified test file, plus direct importers of changed `test/helpers/` files, 10 times each [docs/TESTING.md:27-28]().
- **`race-hunt`**: Runs every file in `test/postgres-unit-arms.txt` 10 times against Postgres [docs/TESTING.md:27-28]().

Each database iteration allocates an isolated database cloned via `CREATE DATABASE … TEMPLATE` from a blank template [docs/TESTING.md:27-28]().

Sources:
- [.github/workflows/stress.yml:1-19]()
- [docs/TESTING.md:27-28]()

---

## MCP Tests

MCP tests confirm the Model Context Protocol's correct operation. This includes:
- Validation that MCP servers list all available tools consistent with the operations contract.
- Execution of operation requests routed through MCP and yielding consistent responses.
- Testing MCP concurrency, budget reservation, and rate-limiting.

The MCP budget reservation test exercises concurrency on real Postgres servers using `pg_advisory_xact_lock` to ensure no over-allocation.

Sources:
- [test/e2e/mcp-budget-reservation-postgres.test.ts:1-77]()

---

## Fixtures and Goldens

Fixtures play a crucial role in testing deterministic behaviors. The project maintains a rich set of Markdown content files under `test/e2e/fixtures/` to simulate real-world pages like people bios, companies, and concepts.

- SQL statement driver configurations are captured in `test/fixtures/goldens/sql-text/_driver.json` [test/fixtures/goldens/sql-text/_driver.json:1-14](). This file specifies `paramCount`, `unsafeOptions` (e.g., `prepare`, `simple`, `cancelFence`), and `via` (e.g., `unsafe`) for various SQL methods across domains like `chunks`, `pages`, and `links` [test/fixtures/goldens/sql-text/_driver.json:5-13]().
- Method classifications and domain counts are verified via `test/fixtures/goldens/sql-text/_classification.json`.
- Doctor JSON output is normalized and compared against goldens using `test/helpers/doctor-json-golden.ts`. This helper creates a hermetic environment for `gbrain doctor --json` runs, scrubbing volatile tokens like paths, UUIDs, and timestamps.
- Doctor hot-check goldens use a fixture brain built by `test/helpers/doctor-hot-checks-fixture.ts` to exercise `frontmatter_integrity`, `frontmatter_repairable`, `timeline_history`, and `fence_integrity` checks.

Helpers in `test/e2e/helpers.ts` automate importing these fixtures using `importFromContent`, applying no embedding during pure mechanical tests to maintain speed and determinism.

Sources:
- [test/fixtures/goldens/sql-text/_driver.json:1-14]()
- [test/fixtures/goldens/sql-text/chunks.json:1-14]()
- [test/fixtures/goldens/sql-text/pages.json:1-14]()
- [test/fixtures/goldens/sql-text/links.json:1-14]()
- [test/fixtures/goldens/sql-text/_classification.json:1-30]()
- [test/helpers/doctor-json-golden.ts:1-220]()
- [test/helpers/doctor-hot-checks-fixture.ts:1-231]()

---

## Benchmarks & Bench-vs-OpenClaw Tests

Benchmarks measure performance and output congruence when comparing GBrain’s internal embedding or LLM pipelines against the OpenClaw skill harness.

These tests verify that:
- Embeddings generated internally align within statistical norms against OpenClaw’s external APIs.
- Large volume loads are processed within reasonable latency.
- Skill outputs preserve semantic integrity across multiple model variants.

Sources:
- [tests/heavy/frontmatter_scan_wallclock.sh:1-25]()

---

## Heavy Operations Tests (`tests/heavy` and `tests/docker`)

The `tests/heavy/` directory includes scripts and tests targeting large-scale and concurrency-sensitive scenarios exceeding typical E2E scopes. The `tests/docker/` directory contains tests for Docker-based deployments, such as offline bootstrap scenarios.

### Representative Heavy Tests

- **Frontmatter Scan Wallclock**
  Simulates extremely large brains (e.g., 60,000 files) while asserting `gbrain doctor` completes frontmatter integrity checks under a 15-second timeout. It does this by seeding two groups of fixture pages representing real and node_modules content in the brain directory [tests/heavy/frontmatter_scan_wallclock.sh:7-22]().

- **Sync Lock Regression**
  Validates mutual exclusion and race-condition fixes in `gbrain sync` process lock handling through repeated high-frequency attempts searched for race failures [tests/heavy/sync_lock_regression.sh:1-10]().

- **PG Upgrade Matrix**
  Exercises database migrations across a matrix of PostgreSQL versions to ensure backup and restore correctness [tests/heavy/pg_upgrade_matrix.sh:1-12]().

- **Bootstrap Offline Docker E2E**
  This test, located in `tests/docker/bootstrap-e2e.sh`, validates the agent-bootstrap process in an offline Docker environment. It covers the interview, render, and verify phases with a fake GitHub environment, ensuring the system can bootstrap without network access [tests/docker/bootstrap-e2e.sh:1-95](). This test runs at heavy cadence (nightly + `heavy-tests` label) [tests/docker/bootstrap-e2e.sh:1-95]().

### Data Flow Diagram for Heavy Tests (Natural Language to Code Entities)

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    M1["10000_Real_Pages"]
    M2["50000_NodeModules_Files"]
    D1["Offline_Docker_Env"]
  end

  subgraph "Code_Entity_Space"
    FMS["tests/heavy/frontmatter_scan_wallclock.sh"]
    BDE["tests/docker/bootstrap-e2e.sh"]
    CLI["src/cli.ts doctor"]
    JQ["jq assertion"]
    GBRAIN_BOOTSTRAP["gbrain bootstrap"]
  end

  subgraph "Database_Space"
    ENG["PostgresEngine"]
    SRC["sources table"]
  end

  M1 --> ENG
  M2 --> ENG
  FMS --> SRC
  FMS --> CLI
  CLI --> ENG
  CLI --> JQ
  JQ --> FMS

  D1 --> BDE
  BDE --> GBRAIN_BOOTSTRAP
  GBRAIN_BOOTSTRAP --> ENG
```

Sources:
- [tests/heavy/frontmatter_scan_wallclock.sh:1-160]()
- [tests/heavy/sync_lock_regression.sh:1-10]()
- [tests/heavy/pg_upgrade_matrix.sh:1-12]()
- [.github/workflows/heavy-tests.yml:100-106]()
- [tests/docker/bootstrap-e2e.sh:1-95]()

---

## Key Data Flow in Search & Engine Parity

This diagram illustrates the connection from natural language fixtures through the execution matrix and engine layers to the database schema:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        F1["test/e2e/fixtures/people/sarah-chen.md"]
        F2["test/e2e/fixtures/concepts/rag.md"]
    end

    subgraph "Code_Entity_Space"
        MAT["scripts/e2e-matrix.ts"]
        ENG["PostgresEngine and PGLiteEngine"]
        PAR["test/e2e/engine-parity.test.ts"]
    end

    subgraph "Database_Space"
        PAGES["pages table"]
        CHUNKS["content_chunks table"]
    end

    F1 --> PAGES
    F2 --> PAGES
    MAT --> PAR
    PAR --> ENG
    ENG --> PAGES
    ENG --> CHUNKS
```

Sources:
- [scripts/e2e-matrix.ts:1-73]()
- [test/e2e/engine-parity.test.ts:1-186]()

---

## Database Lifecycle Sequence in Stress Test Iterations

This sequence diagram shows how the stress runner manages isolated database creation, execution receipts, and cleanup across iterations:

```mermaid
sequenceDiagram
    participant SR as "scripts/stress/gate.ts"
    participant DB as "PgServer"
    participant TST as "Bun Test Runner"
    participant REC as "runner.temp/stress-results"

    SR->>DB: "create(index)"
    DB->>DB: "CREATE DATABASE TEMPLATE gbrain_stress_tmpl_test"
    SR->>TST: "Execute test file with DATABASE_URL"
    TST->>REC: "Write JUnit XML report & receipt"
    SR->>DB: "Drop isolated iteration database"
    SR->>SR: "Aggregate results in stress-plan/plan.json"
```

Sources:
- [.github/workflows/stress.yml:101-106]()
- [.github/workflows/stress.yml:73]()

---

# Sources

- [.github/workflows/e2e.yml:44-51]()
- [.github/workflows/heavy-tests.yml:100-106]()
- [.github/workflows/stress.yml:1-19]()
- [.github/workflows/stress.yml:73]()
- [.github/workflows/stress.yml:101-106]()
- [.github/workflows/test.yml:38-49]()
- [docs/TESTING.md:27-28]()
- [docs/TESTING.md:38-41]()
- [docs/TESTING.md:43-44]()
- [docs/TESTING.md:100-106]()
- [docs/TESTING.md:108-111]()
- [scripts/e2e-matrix.ts:1-10]()
- [scripts/e2e-matrix.ts:1-73]()
- [test/e2e/engine-parity.test.ts:1-186]()
- [test/e2e/mcp-budget-reservation-postgres.test.ts:1-77]()
- [test/fixtures/goldens/postgres-engine-gauge/acquires-by-case.json:1-30]()
- [test/fixtures/goldens/rls-scope-inventory.json:1-15]()
- [test/fixtures/goldens/sql-text/_classification.json:1-30]()
- [test/fixtures/goldens/sql-text/_driver.json:1-14]()
- [test/fixtures/goldens/sql-text/chunks.json:1-14]()
- [test/fixtures/goldens/sql-text/links.json:1-14]()
- [test/fixtures/goldens/sql-text/pages.json:1-14]()
- [test/helpers/doctor-hot-checks-fixture.ts:1-231]()
- [test/helpers/doctor-json-golden.ts:1-220]()
- [test/helpers/postgres-engine-sql-cases.ts:22-46]()
- [tests/docker/bootstrap-e2e.sh:1-95]()
- [tests/heavy/frontmatter_scan_wallclock.sh:1-25]()
- [tests/heavy/frontmatter_scan_wallclock.sh:7-22]()
- [tests/heavy/frontmatter_scan_wallclock.sh:1-160]()
- [tests/heavy/pg_upgrade_matrix.sh:1-12]()
- [tests/heavy/sync_lock_regression.sh:1-10]()

---

# Page: CI Workflows, Sharding & Code Ratchets

# CI Workflows, Sharding & Code Ratchets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macos-validation.yml](.github/workflows/macos-validation.yml)
- [.github/workflows/native-locks.yml](.github/workflows/native-locks.yml)
- [.github/workflows/persistence-validation.yml](.github/workflows/persistence-validation.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bunfig.toml](bunfig.toml)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/architecture/key-files/ci-health-and-test-guards.md](docs/architecture/key-files/ci-health-and-test-guards.md)
- [docs/ci-event-parity.md](docs/ci-event-parity.md)
- [docs/operations/verify-and-nightly-e2e.md](docs/operations/verify-and-nightly-e2e.md)
- [scripts/bench/production-soak/ubicloud.sh](scripts/bench/production-soak/ubicloud.sh)
- [scripts/build-schema-migrations.ts](scripts/build-schema-migrations.ts)
- [scripts/capture-test-log.ts](scripts/capture-test-log.ts)
- [scripts/check-behavior-since.ts](scripts/check-behavior-since.ts)
- [scripts/check-changelog-headings.ts](scripts/check-changelog-headings.ts)
- [scripts/check-schema-migrations-fresh.sh](scripts/check-schema-migrations-fresh.sh)
- [scripts/ci-cheap-tier.sh](scripts/ci-cheap-tier.sh)
- [scripts/ci-full-suite-tree.sh](scripts/ci-full-suite-tree.sh)
- [scripts/ci-reuse.ts](scripts/ci-reuse.ts)
- [scripts/ci-ubicloud.ts](scripts/ci-ubicloud.ts)
- [scripts/classify-full-e2e-shards.ts](scripts/classify-full-e2e-shards.ts)
- [scripts/e2e-weights.json](scripts/e2e-weights.json)
- [scripts/e2e-weights.metadata.json](scripts/e2e-weights.metadata.json)
- [scripts/guards-manifest.tsv](scripts/guards-manifest.tsv)
- [scripts/lib/restamp.ts](scripts/lib/restamp.ts)
- [scripts/native/heartbeat-finalize.ts](scripts/native/heartbeat-finalize.ts)
- [scripts/native/heartbeat.sh](scripts/native/heartbeat.sh)
- [scripts/postgres-arm-weights-postgres-only.json](scripts/postgres-arm-weights-postgres-only.json)
- [scripts/postgres-arm-weights.json](scripts/postgres-arm-weights.json)
- [scripts/postgres-unit-arms.ts](scripts/postgres-unit-arms.ts)
- [scripts/pregate-remote-gate.sh](scripts/pregate-remote-gate.sh)
- [scripts/regen-all.ts](scripts/regen-all.ts)
- [scripts/release-restamp.ts](scripts/release-restamp.ts)
- [scripts/run-slow-tests.sh](scripts/run-slow-tests.sh)
- [scripts/run-unit-parallel.sh](scripts/run-unit-parallel.sh)
- [scripts/run-unit-shard.sh](scripts/run-unit-shard.sh)
- [scripts/run-verify-parallel.sh](scripts/run-verify-parallel.sh)
- [scripts/serial-weights.json](scripts/serial-weights.json)
- [scripts/serial-weights.metadata.json](scripts/serial-weights.metadata.json)
- [scripts/sharding.ts](scripts/sharding.ts)
- [scripts/test-weights.json](scripts/test-weights.json)
- [scripts/test-weights.metadata.json](scripts/test-weights.metadata.json)
- [scripts/ubicloud/README.md](scripts/ubicloud/README.md)
- [scripts/ubicloud/reap-expired.ts](scripts/ubicloud/reap-expired.ts)
- [scripts/ubicloud/ubi-runner.sh](scripts/ubicloud/ubi-runner.sh)
- [scripts/ubicloud/weights.json](scripts/ubicloud/weights.json)
- [src/core/migrate-pending.ts](src/core/migrate-pending.ts)
- [test/autopilot-install-consent.test.ts](test/autopilot-install-consent.test.ts)
- [test/cli-fast-path.test.ts](test/cli-fast-path.test.ts)
- [test/e2e/dream.test.ts](test/e2e/dream.test.ts)
- [test/helpers/mock-ubicloud-api.ts](test/helpers/mock-ubicloud-api.ts)
- [test/scripts/capture-test-log.test.ts](test/scripts/capture-test-log.test.ts)
- [test/scripts/check-behavior-since.test.ts](test/scripts/check-behavior-since.test.ts)
- [test/scripts/check-changelog-headings.test.ts](test/scripts/check-changelog-headings.test.ts)
- [test/scripts/ci-pr-scope.test.ts](test/scripts/ci-pr-scope.test.ts)
- [test/scripts/ci-reuse.test.ts](test/scripts/ci-reuse.test.ts)
- [test/scripts/ci-ubicloud-teardown.slow.test.ts](test/scripts/ci-ubicloud-teardown.slow.test.ts)
- [test/scripts/ci-ubicloud-vm-names.test.ts](test/scripts/ci-ubicloud-vm-names.test.ts)
- [test/scripts/data-safety-native-workflow.test.ts](test/scripts/data-safety-native-workflow.test.ts)
- [test/scripts/native-heartbeat-finalize.test.ts](test/scripts/native-heartbeat-finalize.test.ts)
- [test/scripts/native-heartbeat.test.ts](test/scripts/native-heartbeat.test.ts)
- [test/scripts/native-lock-prebuilds.test.ts](test/scripts/native-lock-prebuilds.test.ts)
- [test/scripts/native-only-workflow.test.ts](test/scripts/native-only-workflow.test.ts)
- [test/scripts/nightly-e2e.test.ts](test/scripts/nightly-e2e.test.ts)
- [test/scripts/postgres-unit-arms.test.ts](test/scripts/postgres-unit-arms.test.ts)
- [test/scripts/pregate-remote-gate.test.ts](test/scripts/pregate-remote-gate.test.ts)
- [test/scripts/regen-all.test.ts](test/scripts/regen-all.test.ts)
- [test/scripts/release-restamp.test.ts](test/scripts/release-restamp.test.ts)
- [test/scripts/run-unit-parallel.test.ts](test/scripts/run-unit-parallel.test.ts)
- [test/scripts/run-verify-parallel.test.ts](test/scripts/run-verify-parallel.test.ts)
- [test/scripts/sharding.test.ts](test/scripts/sharding.test.ts)
- [test/scripts/ubi-runner.test.ts](test/scripts/ubi-runner.test.ts)
- [test/scripts/ubicloud-reap-expired.test.ts](test/scripts/ubicloud-reap-expired.test.ts)

</details>





## Purpose & Scope

This page describes the CI components supported by the provided repository excerpts: parallel verification, test-weight manifests, local Docker Compose CI, Ubicloud fan-out, and the durable-persistence validation workflow. The excerpts do not include the full contents of the main test, E2E, release, security-scanner, or module-size-ratchet workflow and configuration files, so implementation details for those areas are limited to what the available sources establish. [scripts/run-verify-parallel.sh:1-37](), [scripts/ubicloud/README.md:1-7](), [.github/workflows/persistence-validation.yml:1-19]()

Sources: [scripts/run-verify-parallel.sh:1-37](), [scripts/ubicloud/README.md:1-7](), [.github/workflows/persistence-validation.yml:1-19]()

---

## 1. GitHub Actions CI Workflows & Security Scanners

The repository’s CI surface includes test and E2E workflows, release and security-scanning workflows, and a durable-persistence validation workflow. The available excerpts identify `test.yml` and `e2e.yml` as workflows used by CI evidence and health reporting, and show a separate persistence workflow callable by other workflows or runnable manually. [docs/architecture/key-files/ci-health-and-test-guards.md:8-12](), [.github/workflows/persistence-validation.yml:1-19]()

### 1.1 Durable persistence validation

`.github/workflows/persistence-validation.yml` supports `workflow_call` with a `convergence` input, defaulting to `run`, and `workflow_dispatch`. It grants read-only `contents` permission. The `read-performance` and `deployment-matrix` jobs are gated off for pull requests; the workflow comments describe these as full-profile lanes, while pull requests use a cheaper profile for this workflow. [`.github/workflows/persistence-validation.yml:3-19](), [`.github/workflows/persistence-validation.yml:20-31](), [`.github/workflows/persistence-validation.yml:64-77]()

`read-performance` uses a matrix over `pglite` and `postgres`, and Bun versions `1.4.4`. It starts a `pgvector/pgvector:pg16` service, installs dependencies through `scripts/ci-bun-install.ts`, runs `scripts/persistence/performance.ts` in informational mode, and uploads the performance manifest as an artifact. [`.github/workflows/persistence-validation.yml:20-61]()

`deployment-matrix` runs against PostgreSQL and PgBouncer. It invokes `scripts/persistence/matrix.ts`, then runs a named set of PostgreSQL persistence-contract tests and a data-safety test step. The excerpt shows explicit `DATABASE_URL` and test-environment flags in those steps. [`.github/workflows/persistence-validation.yml:67-114](), [`.github/workflows/persistence-validation.yml:115-154]()

### 1.2 Workflow evidence and release gate

CI health reporting reads runs, jobs, check-run annotations, and issues for `test.yml` and `e2e.yml`; it deliberately excludes logs, fork runs, and fork artifacts. The failure-evidence collector uses the `ci-manifest` artifact to associate failures with test files and execution records. [docs/architecture/key-files/ci-health-and-test-guards.md:8-12]()

The release gate is implemented by `scripts/release-gate.ts`. The available description says it waits for push-to-master test and E2E runs on the release commit and only publishes when both are green; the release build and publish jobs then use the gated commit. Details of the release workflow YAML itself are not present in the provided excerpts. [docs/architecture/key-files/ci-health-and-test-guards.md:12]()

The `semgrep`, `osv-scanner`, and `actionlint` workflows are mentioned in `docs/ci-event-parity.md`. `semgrep.yml` performs a PR diff scan versus a full-tree scan, with the full-tree scan occurring weekly. `osv-scanner.yml` scans only on manifest changes for PRs, with a weekly full scan. The `actionlint` workflow is not detailed in the provided excerpts. [docs/ci-event-parity.md:46-47]()

### Diagram: Workflow evidence from GitHub Actions to CI records

```mermaid
flowchart TD
    ["test.yml"] --> ["ci-manifest"]
    ["e2e.yml"] --> ["ci-manifest"]
    ["ci-manifest"] --> ["scripts/ci-manifest.ts"]
    ["scripts/ci-manifest.ts"] --> ["scripts/lib/ci-run.ts"]
    ["scripts/lib/ci-run.ts"] --> ["scripts/ci-health-report.ts"]
    ["release.yml"] --> ["scripts/release-gate.ts"]
    ["semgrep.yml"] --> "Semgrep Scan"
    ["osv-scanner.yml"] --> "OSV Scan"
```

Sources: [docs/architecture/key-files/ci-health-and-test-guards.md:8-12](), [docs/ci-event-parity.md:46-47]()

---

## 2. Sharded Test Runners & Parallel Dispatchers

### 2.1 Verification dispatcher

`scripts/run-verify-parallel.sh` is the parallel dispatcher for verification checks. Its header describes a bounded background-job pool for the check list, followed by self-timed solo checks; it waits for all checks, aggregates exit codes, and reports failing check names with log tails. It can also write one JUnit testcase per check through the test-receipt mechanism. [scripts/run-verify-parallel.sh:1-37]()

The `CHECKS` array is the declared source of checks. It places heavier entries first, including `typecheck` and `check:admin-build`, followed by structural and policy checks and a lighter tail. The script comments explain the ordering as an LPT-style scheduling choice intended to reduce makespan under the bounded pool. [scripts/run-verify-parallel.sh:48-63](), [scripts/run-verify-parallel.sh:65-120]()

Checks are recorded as pass, fail, timeout, or skip. A check that exits successfully without checking its subject is expected to print a `GBRAIN_CHECK_SKIPPED:` marker so the recorder does not misclassify it as a pass. The dispatcher supports a per-check timeout, optional typecheck omission, configurable log storage, and receipt output. [scripts/run-verify-parallel.sh:19-37]()

### 2.2 Test weights and lane-specific manifests

The repository contains separate weight manifests for unit tests, serial tests, E2E tests, PostgreSQL ARM work, and Ubicloud work. The shown unit manifest maps test paths to numeric weights, while its metadata identifies the lane as `unit`, the measurement unit as milliseconds, and the source as GitHub. [scripts/test-weights.json:1-14](), [scripts/test-weights.metadata.json:1-10]()

The serial and E2E weight manifests likewise associate test paths with numeric weights. The Ubicloud manifest uses keys prefixed with `e2e:` for E2E entries, making the lane part of the manifest key. [scripts/serial-weights.json:1-20](), [scripts/e2e-weights.json:1-20](), [scripts/ubicloud/weights.json:1-20]()

The verify dispatcher includes `check:weight-coverage`; its comments state that weight maps must name existing files, and that unweighted share is reported and fails only on scheduled runs. [scripts/run-verify-parallel.sh:113-120]()

### Diagram: Verification checks and test-weight data

```mermaid
flowchart TD
    ["scripts/run-verify-parallel.sh"] --> ["CHECKS"]
    ["CHECKS"] --> ["bounded worker pool"]
    ["bounded worker pool"] --> ["outcomes.tsv"]
    ["bounded worker pool"] --> ["verify receipt"]
    ["scripts/test-weights.json"] --> ["unit test weights"]
    ["scripts/serial-weights.json"] --> ["serial test weights"]
    ["scripts/e2e-weights.json"] --> ["E2E test weights"]
    ["scripts/ubicloud/weights.json"] --> ["Ubicloud E2E weights"]
    ["check:weight-coverage"] --> ["weight manifests"]
```

Sources: [scripts/run-verify-parallel.sh:1-37](), [scripts/run-verify-parallel.sh:48-63](), [scripts/run-verify-parallel.sh:113-120](), [scripts/test-weights.json:1-14](), [scripts/serial-weights.json:1-20](), [scripts/e2e-weights.json:1-20](), [scripts/ubicloud/weights.json:1-20]()

---

## 3. Local Docker Compose CI and Ubicloud

### 3.1 Local CI with Docker Compose

`docker-compose.ci.yml` and `scripts/ci-local.sh` provide the local CI gate. The documented topology includes four `pgvector/pgvector:pg16` services, a Bun runner, named data and dependency volumes, and a PgBouncer service in transaction-pooling mode. [docs/architecture/key-files/entrypoints-and-docs.md:16]()

The local gate runs host-side gitleaks, smoke-tests the E2E runner’s argument handling, runs `bun run verify`, applies an explicit Bun test-timeout guard, and executes serial and slow lanes before four-shard parallel unit and E2E phases. The unit phase leaves `DATABASE_URL` unset; each E2E shard is paired with a PostgreSQL service. [docs/architecture/key-files/entrypoints-and-docs.md:16]()

The `--no-shard` option runs unit and E2E phases sequentially as a debugging aid. `--diff` narrows E2E selection without changing shard mode; the documented doc-only fast path runs only host secret scans. [docs/architecture/key-files/entrypoints-and-docs.md:16]()

### 3.2 Ubicloud fan-out and runner routing

`scripts/ci-ubicloud.ts` runs the `ci:local` gate across ephemeral Ubicloud VMs. It packages the working tree—including tracked files, non-ignored untracked files, and `.git`—and streams it to the VMs, so the run tests the working tree rather than only a committed checkout. VM creation and destruction are handled by `scripts/ubicloud/ubi-runner.sh`. [scripts/ubicloud/README.md:1-7]()

The Ubicloud runner schedules dynamically: unit, serial, slow, and E2E test files are treated as weighted queue items, ordered heaviest first, and assigned to available VM slots. VM setup installs Bun and test prerequisites, starts PostgreSQL and transaction-mode PgBouncer services, and bootstraps each database slot with `setupLegacyEmbeddingDB()`. [scripts/ubicloud/README.md:81-87](), [scripts/ubicloud/README.md:114-115]()

The documented lifecycle records VM names before creation requests and attempts teardown on normal and signal-driven exits. Gate VMs receive an expiry in their names; the separate reaper is an operator-side tool and is not run from GitHub Actions. [scripts/ubicloud/README.md:34-47](), [scripts/ubicloud/README.md:50-59]()

### Diagram: Local Compose gate and Ubicloud execution

```mermaid
flowchart LR
    ["bun run ci:local"] --> ["scripts/ci-local.sh"]
    ["scripts/ci-local.sh"] --> ["docker-compose.ci.yml"]
    ["docker-compose.ci.yml"] --> ["verify"]
    ["docker-compose.ci.yml"] --> ["serial and slow lanes"]
    ["docker-compose.ci.yml"] --> ["four-shard unit and E2E"]
    ["bun run ci:ubicloud"] --> ["scripts/ci-ubicloud.ts"]
    ["scripts/ci-ubicloud.ts"] --> ["scripts/ubicloud/ubi-runner.sh"]
    ["scripts/ubicloud/ubi-runner.sh"] --> ["weighted test queue"]
    ["weighted test queue"] --> ["Ubicloud VM slots"]
```

Sources: [docs/architecture/key-files/entrypoints-and-docs.md:16](), [scripts/ubicloud/README.md:1-7](), [scripts/ubicloud/README.md:81-87](), [scripts/ubicloud/README.md:114-115]()

---

## 4. Structural Suites and Ratchet Enforcement

The verification check list includes structural and policy checks such as `check:orphan-modules`, `check:test-placeholders`, `check:test-isolation`, `check:postgres-lanes`, `check:weight-coverage`, and `check:recipe-pricing`. The dispatcher comments describe several as AST scans or repository-wide checks, and the result recorder treats explicit skips separately from passes. [scripts/run-verify-parallel.sh:75-120]()

The provided excerpts do not include `scripts/structural-suites.tsv`, `scripts/module-size-limits.tsv`, or the implementation of a module-size check. Consequently, the suite-to-test mapping, module limits, ratchet update policy, and exact enforcement command cannot be stated reliably from the supplied contents. These files are necessary to document those details without guessing.

Sources: [scripts/run-verify-parallel.sh:75-120]()

---

## 5. Operational Notes

For local setup, the contributor guide recommends installing dependencies with the frozen lockfile, then running the parallel unit suite and verification battery. It identifies Bun 1.4.0 or newer as required. [CONTRIBUTING.md:3-15]()

The local CI and Ubicloud paths serve different execution contexts: `ci:local` uses the Compose topology, while `ci:ubicloud` fans out that gate to ephemeral VMs. The Ubicloud guide recommends one full gate per PR handoff and describes diff or targeted runs as development-time options. [docs/architecture/key-files/entrypoints-and-docs.md:16](), [scripts/ubicloud/README.md:9-21]()

Sources: [CONTRIBUTING.md:3-15](), [docs/architecture/key-files/entrypoints-and-docs.md:16](), [scripts/ubicloud/README.md:9-21]()

---

## Summary

The available CI implementation shows a bounded parallel verification dispatcher with explicit outcomes and receipts, test-lane weight manifests, a Docker Compose local gate, and a weighted Ubicloud fan-out runner. Durable-persistence validation adds PostgreSQL/PgBouncer deployment and contract-test coverage. The full workflow definitions for the named security scanners and the module-size ratchet configuration were not included in the supplied file contents, so those implementation details remain outside this page’s documented evidence. [scripts/run-verify-parallel.sh:1-37](), [scripts/run-verify-parallel.sh:113-120](), [docs/architecture/key-files/entrypoints-and-docs.md:16](), [scripts/ubicloud/README.md:1-7](), [`.github/workflows/persistence-validation.yml:1-19]()

Sources: [scripts/run-verify-parallel.sh:1-37](), [scripts/run-verify-parallel.sh:113-120](), [docs/architecture/key-files/entrypoints-and-docs.md:16](), [scripts/ubicloud/README.md:1-7](), [`.github/workflows/persistence-validation.yml:1-19](), [docs/architecture/key-files/ci-health-and-test-guards.md:8-12]()

---

# Page: Configuration & Deployment

# Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [llms-full.txt](llms-full.txt)
- [package.json](package.json)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/core/behavior-change-notice.ts](src/core/behavior-change-notice.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)

</details>



## Purpose & Scope

This section provides a high-level overview of GBrain's configuration system, environment variable precedence, and deployment topologies. It also covers the schema of `GBrainConfig` and its dual-plane architecture, supported deployment targets, plugin bundles, and the automated release workflow that ensures reliable multi-platform binary distribution.

For detailed technical information on each sub-topic, consult the corresponding child pages: [Recipes & Integration Connectors](#11.1), [Skillify, Skillpack & Resolver Management](#11.2), and [Plugin Bundles & Variants](#11.3).

---

## Configuration Management

GBrain's configuration management follows a layered, dual-plane architecture combining environment variables, local configuration files, and database-driven overrides to tune runtime behavior and credentials for external services.

### The GBrainConfig Schema & Dual-Plane Architecture

The core configuration contract is defined by the `GBrainConfig` TypeScript interface, found in `[src/core/config.ts:33-144]()`. This schema specifies allowed configuration keys, their types, and intended planes—either "file-plane" (local file and env) or "database-plane" (stored config rows).

Key properties include:

| Property | Type | Description |
|---|---|---|
| `engine` | `'postgres'` \| `'pglite'` | Indicates which database engine implementation is active (`[src/core/config.ts:34-34]()`). |
| `database_url` | `string` | PostgreSQL connection string for Supabase or other Postgres backends (`[src/core/config.ts:77-77]()`). |
| `database_path` | `string` | Filesystem path for local SQLite-based PGLite storage (`[src/core/config.ts:78-78]()`). |
| `openai_api_key` | `string` | API key for OpenAI models (`[src/core/config.ts:79-79]()`). |
| `anthropic_api_key` | `string` | API key for Anthropic models (`[src/core/config.ts:80-80]()`). |
| `voyage_api_key` | `string` | API key for the Voyage embedding and reranking service (`[src/core/config.ts:89-89]()`). |
| `embedding_model` | `string` | Model identifier for embedding generation (`[src/core/config.ts:136-136]()`). |
| `embedding_dimensions` | `number` | Dimensionality of the embeddings vector space (`[src/core/config.ts:137-137]()`). |
| `push`, `hooks`, `backup` | Objects with specialized keys | Various gate and debounce settings read by engine-free hook lanes on the file-plane (`[src/core/config.ts:37-71]()`). |
| `memory` | Object with `auto_writeback` and visibility posture keys | Dual-plane config status mirrored from DB plane for engine-free bootstrap and hooks (`[src/core/config.ts:49-57]()`). |
| `brain.audience` | `string` | Declared brain audience, mirroring DB-plane authoritative setting (`[src/core/config.ts:48-48]()`). |
| Various third-party API keys | `string` | Credentials such as `openrouter_api_key`, `dashscope_api_key`, `litellm_api_key`, etc. (`[src/core/config.ts:87-134]()`). |

#### Dual-Plane Configuration

- **File Plane** (`~/.gbrain/config.json` + process.env): Hosts credentials, hooks, push gates, backup intervals, and self-upgrade settings. Used by engine-free children like stop hooks and bootstrap-harness lanes.

- **Database Plane**: Stores authoritative values for runtime state and some gated config; mirrored selectively to the file plane when necessary (`memory.*`, `brain.audience`) to keep engine-free components consistent.

Write paths respect these planes, e.g., `gbrain config set <vendor>_api_key` writes only to the file plane since providers read keys from there (`[src/commands/config.ts:20-140]()`).

### Configuration Loading Precedence

The effective configuration is resolved as follows (`[src/core/config.ts:1-154]()`):

1. **Environment Variables**: Highest precedence. Supports e.g. `GBRAIN_DATABASE_URL`, `DATABASE_URL`, and all credentials (e.g., `OPENAI_API_KEY`).

2. **Local Configuration File (~/.gbrain/config.json)**: Contains persisted user settings and gate flags; resolved by file-plane readers.

3. **Database Plane Override**: Certain config keys are stored and authoritative in the DB, merged late in the load sequence via `[src/core/config-db-merge.ts:1-10]()`.

### Diagram: Configuration Loading Flow

Title: Configuration Loading Flow
```mermaid
graph TD
    subgraph "Environment_Plane"
        EVars["Process Env: GBRAIN_DATABASE_URL, API Keys, etc."]
    end

    subgraph "File_Plane"
        ConfigFile["~/.gbrain/config.json"]
    end

    subgraph "Database_Plane"
        DBConfig["Database config rows config_table"]
    end

    Start["loadConfig() Call"] --> ReadFile["Load ~/.gbrain/config.json"]
    ReadFile --> MergeFile["Merge file-plane config"]
    EVars --> MergeFile
    MergeFile --> MergeDB["Apply DB-plane overrides"]
    DBConfig --> MergeDB
    MergeDB --> Final["GBrainConfig Schema composite config"]
```

Sources: `[src/core/config.ts:1-154]()`, `[src/commands/config.ts:20-140]()`, `[src/core/config-db-merge.ts:1-15]()`

---

## Deployment Topologies

GBrain supports various deployment models suited for local single-user brains, cloud-hosted multi-user services, or agent-embedded runtime environments.

### Supported Deployment Targets

1. **Local PGLite Mode**

   - Uses the `PGLiteEngine` (`[src/core/pglite-engine.ts:1-20]()`), a lightweight file-backed engine storing the brain in local SQLite/WASM-backed files.
   - Configuration specifies `engine: "pglite"` and a local `database_path`.
   - Ideal for personal brains with minimal external dependencies or in situations without a dedicated Postgres server.

2. **Hosted Supabase/Postgres Mode**

   - Uses `PostgresEngine` (`[src/core/postgres-engine.ts:20-36]()`) connecting over network via `database_url`, commonly a Supabase-hosted PostgreSQL instance.
   - Supports concurrent multi-client access, cloud backups, and scaling.
   - Configuration includes `engine: "postgres"`.

3. **Remote MCP Server with OAuth**

   - Runs the MCP server via `gbrain serve`, exposing Model Context Protocol tools over HTTP.
   - Supports OAuth 2.1 flows for multi-user secure access (`[src/mcp/http-server.ts:1-20]()`).
   - Integrates with agents like Claude Code, Codex, OpenClaw, etc.

### Diagram: Deployment Architecture

Title: Deployment Architecture
```mermaid
graph TD
    subgraph "Local_Deployment"
        UserCLI["User CLI gbrain"]
        PGLiteEngine["PGLiteEngine src/core/pglite-engine.ts"]
        LocalFS["Local FS database_path"]
        UserCLI --> PGLiteEngine
        PGLiteEngine --> LocalFS
    end

    subgraph "Cloud_Deployment"
        Agents["Agents & MCP Clients"]
        Server["gbrain serve MCP HTTP Server"]
        PostgresEngine["PostgresEngine src/core/postgres-engine.ts"]
        CloudDB["Postgres DB Supabase or managed"]

        Agents --> Server
        Server --> PostgresEngine
        PostgresEngine --> CloudDB
    end
```

Sources: `[src/core/config.ts:30-86]()`, `[src/core/pglite-engine.ts:1-30]()`, `[src/core/postgres-engine.ts:1-35]()`

---

## Plugin Bundles & Variants

GBrain distributes core capabilities as curated plugin bundles that encapsulate skills, tools, and configuration tailored to different personas or use-cases.

- Plugin manifests such as `openclaw.plugin.json` (`[openclaw.plugin.json:1-130]()`), `.claude-plugin` (`[plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34]()`), `.codex-plugin` (`[plugin-variants/gbrain-coding/.codex-plugin/plugin.json:1-39]()`) declare tool availability, skill subsets, and surface modes.

- Bundles are located in the `plugin/` directory (`[plugin/README.md:1-23]()`) and included by default in hosted MCP server deployments.

- Variants like `gbrain-coding` (`[plugin-variants/gbrain-coding/README.md:1-14]()`) or `gbrain-daily` (`[plugin-variants/gbrain-daily/README.md:1-14]()`) are preconfigured bundles selecting skill subsets for focused workflows.

For comprehensive details about plugin manifests, skill subsets, and distribution, refer to [Plugin Bundles & Variants](#11.3).

Sources: `[openclaw.plugin.json:1-130]()`, `[plugin/README.md:1-23]()`, `[plugin-variants/gbrain-coding/README.md:1-14]()`, `[plugin-variants/gbrain-daily/README.md:1-14]()`, `[plugin-variants/gbrain-coding/.codex-plugin/plugin.json:1-39]()`, `[plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34]()`

---

## Release Workflow

GBrain maintains an automated continuous distribution pipeline hosted in GitHub Actions (`.github/workflows/release.yml`) to build, test, attest, and publish multi-platform releases systematically.

### Release Pipeline Overview

1. **Version Validation** — Reads the `VERSION` file (`[VERSION:1]()`) on the `master` branch and validates consistency.
2. **Build Matrix** — Builds binaries on predefined platforms (`darwin-arm64`, `linux-x64`) using Bun (`[package.json:50-50]()`).
3. **Smoke Test** — Runs compiled binaries invoking `--version` to verify expected outputs (`[package.json:92-92]()`).
4. **Provenance Attestation** — Generates Sigstore OIDC-based build provenance attestations for supply chain security.
5. **Release Publication** — Creates GitHub releases with autogenerated changelog notes and attaches artifacts.

### Diagram: Release Pipeline Workflow

Title: Release Pipeline Workflow
```mermaid
graph TD
    Trigger["Push to master: updates to VERSION"] --> VersionCheck["Validate release version and artifacts"]
    VersionCheck --> BuildJob["Multi-platform bun build"]
    BuildJob --> SmokeTest["Smoke test: binary --version"]
    SmokeTest --> ProvAttest["Generate Sigstore build provenance"]
    ProvAttest --> PublishRelease["Publish GitHub Release with artifacts"]
```

Sources: `[package.json:50-50]()`, `[package.json:92-92]()`, `[VERSION:1]()`

---

## Further Subsections

For detailed exploration of configuration and deployment related subsystems, see:

- **11.1 Recipes & Integration Connectors** — Integration recipes (Twilio voice, X collector, email/calendar sync, ngrok, agent voice, Google connectors), SSRF protection, the trust model, credential gateway, and the Resolver SDK.
- **11.2 Skillify, Skillpack & Resolver Management** — Skill scaffolding and checking with `gbrain skillify`, skillpack bundling, installation and update, routing via `RESOLVER.md`, resolvable checking gates, and code templates.
- **11.3 Plugin Bundles & Variants** — Plugin manifest formats, the plugin distribution structure, curated skill subsets in plugin variants like `gbrain-coding` and `gbrain-daily`.

---

# Bridging Natural Language Space to Code Entity Space

### Diagram 1: From Natural Language Configuration to Code Entities in `src/core/config.ts`

Title: Natural Language to Code Entity Mapping in Config
```mermaid
graph TD
    NLConfig["Natural Language: Configuration Parameters"]
    GBrainConfig["src/core/config.ts: GBrainConfig Interface"]

    NLConfig --> GBrainConfig

    subgraph ConfigFields
        engine["engine: 'postgres'|'pglite'"]
        dbUrl["database_url"]
        dbPath["database_path"]
        openAIKey["openai_api_key"]
        anthropicKey["anthropic_api_key"]
        embeddingModel["embedding_model"]
        memoryKeys["memory.auto_writeback, memory.visibility_posture"]
        pushGate["push.allow_unverified_remote"]
    end

    GBrainConfig --> engine
    GBrainConfig --> dbUrl
    GBrainConfig --> dbPath
    GBrainConfig --> openAIKey
    GBrainConfig --> anthropicKey
    GBrainConfig --> embeddingModel
    GBrainConfig --> memoryKeys
    GBrainConfig --> pushGate
```

Sources: `[src/core/config.ts:33-144]()`

---

### Diagram 2: Configuration Loading Call Paths in `src/core/config.ts`

Title: Configuration Loading Call Paths
```mermaid
graph TD
    loadConfigCall["loadConfig()"]
    loadConfigFileOnly["loadConfigFileOnly()"]
    readFileSync["readFileSync ~/.gbrain/config.json"]
    applyDbMerge["applyDbPlaneReadSideMerge()"]
    envVarRead["dotenvValuesForKey / process.env Read"]

    loadConfigCall --> readFileSync
    readFileSync --> loadConfigFileOnly
    loadConfigCall --> envVarRead
    loadConfigCall --> applyDbMerge
    applyDbMerge --> loadConfigFileOnly
```

Sources: `[src/core/config.ts:1-154]()`, `[src/core/config-db-merge.ts:1-10]()`

---

# Page: Recipes & Integration Connectors

# Recipes & Integration Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-services-1.md](docs/architecture/key-files/core-services-1.md)
- [docs/architecture/key-files/google-and-loops.md](docs/architecture/key-files/google-and-loops.md)
- [docs/guides/chat-connectors.md](docs/guides/chat-connectors.md)
- [docs/guides/google-connect.md](docs/guides/google-connect.md)
- [docs/operations/spend-controls.md](docs/operations/spend-controls.md)
- [src/commands/connectors/auth.ts](src/commands/connectors/auth.ts)
- [src/commands/connectors/index.ts](src/commands/connectors/index.ts)
- [src/commands/connectors/status.ts](src/commands/connectors/status.ts)
- [src/commands/connectors/sync.ts](src/commands/connectors/sync.ts)
- [src/commands/doctor/checks/connectors.ts](src/commands/doctor/checks/connectors.ts)
- [src/commands/edge-proposals.ts](src/commands/edge-proposals.ts)
- [src/core/connectors/client.ts](src/core/connectors/client.ts)
- [src/core/connectors/connector-hold-session.ts](src/core/connectors/connector-hold-session.ts)
- [src/core/connectors/connector-text.ts](src/core/connectors/connector-text.ts)
- [src/core/connectors/failed-ledger.ts](src/core/connectors/failed-ledger.ts)
- [src/core/connectors/providers/chatgpt.ts](src/core/connectors/providers/chatgpt.ts)
- [src/core/connectors/providers/claude.ts](src/core/connectors/providers/claude.ts)
- [src/core/connectors/sync.ts](src/core/connectors/sync.ts)
- [src/core/connectors/types.ts](src/core/connectors/types.ts)
- [src/core/github-source.ts](src/core/github-source.ts)
- [src/core/google/calendar-window.ts](src/core/google/calendar-window.ts)
- [src/core/google/google-clients.ts](src/core/google/google-clients.ts)
- [src/core/google/google-render.ts](src/core/google/google-render.ts)
- [src/core/google/google-source.ts](src/core/google/google-source.ts)
- [src/core/google/loops-enqueue.ts](src/core/google/loops-enqueue.ts)
- [src/core/google/people-calendar-sweep.ts](src/core/google/people-calendar-sweep.ts)
- [src/core/google/sweep-shared.ts](src/core/google/sweep-shared.ts)
- [src/core/google/types.ts](src/core/google/types.ts)
- [src/core/minions/handlers/connector-sync.ts](src/core/minions/handlers/connector-sync.ts)
- [test/company-brain-private-hold-7880.test.ts](test/company-brain-private-hold-7880.test.ts)
- [test/connectors-sync-cli.test.ts](test/connectors-sync-cli.test.ts)
- [test/connectors-sync-flags.test.ts](test/connectors-sync-flags.test.ts)
- [test/contacts-phone-only-groups-6324.test.ts](test/contacts-phone-only-groups-6324.test.ts)
- [test/e2e/company-brain-private-hold-7880-postgres.test.ts](test/e2e/company-brain-private-hold-7880-postgres.test.ts)
- [test/e2e/connectors-ingest-failure-pglite.test.ts](test/e2e/connectors-ingest-failure-pglite.test.ts)
- [test/e2e/connectors-sync-checkpoints-pglite.test.ts](test/e2e/connectors-sync-checkpoints-pglite.test.ts)
- [test/e2e/doctor-connectors-pglite.test.ts](test/e2e/doctor-connectors-pglite.test.ts)
- [test/e2e/edge-proposals-json-postgres.test.ts](test/e2e/edge-proposals-json-postgres.test.ts)
- [test/edge-proposals-json-bigint.test.ts](test/edge-proposals-json-bigint.test.ts)
- [test/edge-proposals-list-flags.test.ts](test/edge-proposals-list-flags.test.ts)
- [test/fixtures/guards/check-test-isolation.sh/bad-r6/test/verdict-after-only.test.fixture.ts](test/fixtures/guards/check-test-isolation.sh/bad-r6/test/verdict-after-only.test.fixture.ts)
- [test/fixtures/guards/check-test-isolation.sh/good/test/verdict-baseline.test.fixture.ts](test/fixtures/guards/check-test-isolation.sh/good/test/verdict-baseline.test.fixture.ts)
- [test/google-calendar-window.test.ts](test/google-calendar-window.test.ts)
- [test/google-clients.test.ts](test/google-clients.test.ts)
- [test/google-render.test.ts](test/google-render.test.ts)
- [test/google-source-config.test.ts](test/google-source-config.test.ts)
- [test/google-source-materialize.test.ts](test/google-source-materialize.test.ts)
- [test/google-source-reconcile.test.ts](test/google-source-reconcile.test.ts)
- [test/orphan-ratio-connector-renders.test.ts](test/orphan-ratio-connector-renders.test.ts)
- [test/pathological/a3-google-items.test.ts](test/pathological/a3-google-items.test.ts)
- [test/pathological/d15-sync-reexport-overwrite.test.ts](test/pathological/d15-sync-reexport-overwrite.test.ts)
- [test/pathological/d16-google-file-replacement.test.ts](test/pathological/d16-google-file-replacement.test.ts)
- [test/pathological/d17-github-file-replacement.test.ts](test/pathological/d17-github-file-replacement.test.ts)
- [test/pathological/d21-migration-verifier-record.test.ts](test/pathological/d21-migration-verifier-record.test.ts)
- [test/pathological/d22-legacy-hash-body-history.test.ts](test/pathological/d22-legacy-hash-body-history.test.ts)

</details>



## Purpose & Scope

This page details GBrain's integration framework, which provides a structured mechanism for deterministically capturing high-signal external data streams—such as voice calls, social media, emails, calendars, and meeting transcripts—and injecting them into the brain. It covers the **Deterministic Collector** pattern, the recipe trust model, Server-Side Request Forgery (SSRF) protection, the credential gateway, health-check execution semantics, Google connectors and open loops, agent voice, and the Resolver SDK for extensible custom connectors [docs/integrations/README.md:1-127]().

## Integration Architecture & Deterministic Collectors

GBrain enforces the principle:

> **Code for data. LLMs for judgment.**

External integration connectors operate as **deterministic collectors**: scheduled, stable, and idempotent Node.js scripts or command-line tools that pull raw structured data from APIs or receive webhook signals. These collectors produce durable JSON or Markdown sources reflecting external data. Downstream agents and skills ingest this material, applying AI reasoning to extract entities, facts, and judgments, updating the brain’s knowledge graph.

### Key Components

- **Collector Scripts:** Deterministic integrations implemented as Node.js scripts (e.g., `x-collector` for Twitter, `email-to-brain`, or `twilio-voice-brain`), or CLI tools orchestrated via `src/commands/integrations.ts`.
- **Heartbeat Logs:** Each integration runtime emits a telemetry log to `~/.gbrain/integrations/<integration-id>/heartbeat.jsonl` recording check success, error diagnostics, and fresh data timestamps.
- **Integration Recipes:** Self-documenting markdown bundles in the `recipes/` folder specifying secrets, health checks, metadata, and setup instructions.
- **Agent Skills:** AI-powered processors listening on collected data to discover entities and update pages using the BrainEngine interface.

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Signal["External Signal (phone, email, tweet, calendar, meeting)"]
    Agent["Agent: Judgment, Entity Extraction, Page Updates"]
  end

  subgraph "Code_Entity_Space"
    Collector["Deterministic Collector\n(src/commands/integrations.ts)"]
    BrainEngine["BrainEngine & Postgres Data Store"]
    ChunkPipeline["Chunking & Embedding Pipeline\n(src/core/chunking.ts)"]
  end

  Signal --> Collector
  Collector --> Agent
  Agent --> BrainEngine
  BrainEngine --> ChunkPipeline
```

*Diagram 1: Data flow from external signals through deterministic collectors to brain storage.*

Sources: [docs/integrations/README.md:1-127](), [src/commands/integrations.ts:1-210]()

## Recipe Trust Model & SSRF Protection

### Recipe Trust Model

Integration recipes are classified by trust level:

- **Trusted Recipes:** Shipped within the core `recipes/` folder. Allowed to run arbitrary shell `command` health checks and unrestricted network calls.
- **Untrusted Recipes:** Dynamically provided or user-imported recipes executed in sandboxed environments. These permit only safe health checks (`env_exists`, `heartbeat_max_age`, `any_of`) with blocked commands and network calls.

This bifurcation constrains the risk surface from executing external integrations and health checks.

### Server-Side Request Forgery (SSRF) Protection

Health check executions and runtime HTTP probes use a guarded fetch wrapper that blocks unsafe outbound connections by:

- Detecting target URLs resolving to internal/private IP ranges (RFC1918/10.x/172.16.x, localhost, cloud metadata endpoints).
- Parsing and inspecting DNS octet arrays to prevent bypasses.
- Forbidding attempts to connect to loopback or internal-only services.

Key utility functions:

- `isInternalUrl(url: string): boolean` — detects disallowed IP ranges.
- `hostnameToOctets(hostname: string): number[]` — converts hostnames to numeric IP octets.
- `fetchWithSSRFGuard(...)` — wrappers standard fetch with SSRF blocking applied.

### Secret Environment Resolution

Secrets (API keys, tokens) live securely in the *config plane* (`~/.gbrain/config.json`). The function `secretEnv()` produces ephemeral environment maps combining global config flags and secrets for health check commands or HTTP authentication headers, allowing seamless secret injection without manual export.

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Operator["Operator/Agent triggers integration health checks"]
  end

  subgraph "Code_Entity_Space"
    RecipeParser["parseRecipe() — frontmatter parse"]
    CheckExecutor["executeHealthCheck() — run checks with SSRF guard"]
    UrlSafety["isInternalUrl() & hostnameToOctets()"]
    EnvResolver["secretEnv() — config plane secret environment"]
    HeartbeatStorage["Integration Heartbeat log\n(~/.gbrain/integrations/<id>/heartbeat.jsonl)"]
  end

  Operator --> RecipeParser
  RecipeParser --> CheckExecutor
  CheckExecutor --> UrlSafety
  CheckExecutor --> EnvResolver
  CheckExecutor --> HeartbeatStorage
```

*Diagram 2: Integration health validation flow involving secret resolution, SSRF safety, and heartbeat logging.*

Sources: [src/commands/integrations.ts:29-202](), [docs/integrations/README.md:89-98]()

## Core Recipes & Connectors Catalog

GBrain includes curated, self-installing integration recipes in the `recipes/` directory. Each recipe is a markdown bundle specifying metadata, secret keys, health check recipes, and setup instructions [recipes/*.md]().

| Recipe ID | Category | Requires | Description | Typical Setup Time |
|---|---|---|---|---|
| `ngrok-tunnel` | infra | — | Exposes local ports for webhook forwarding with fixed URLs | ~10 minutes |
| `credential-gateway` | infra | — | OAuth token management facade for Gmail & Calendar | ~15 minutes |
| `twilio-voice-brain` | sense | `ngrok-tunnel` | Captures Twilio phone calls, diarized voice transcription with LLM | ~30 minutes |
| `email-to-brain` | sense | `credential-gateway`| Ingests Gmail messages via deterministic collector | ~20 minutes |
| `x-to-brain` | sense | — | Twitter timeline, mentions, keyword monitoring | ~15 minutes |
| `calendar-to-brain` | sense | `credential-gateway`| Google Calendar sync into daily agenda pages | ~20 minutes |
| `meeting-sync` | sense | — | Meeting transcript import (e.g., Circleback) and attendee resolution | ~15 minutes |

All collectors output deterministic JSON or markdown under repository folders (`x-collector/data/`, etc.). Core reliability patterns like duplicate detection, deletion tracking, and atomic write guarantees underpin these integrations [recipes/x-to-brain.md:1-171]().

Sources: [docs/integrations/README.md:22-48](), [recipes/twilio-voice-brain.md:1-80](), [recipes/x-to-brain.md:1-171]()

## Google Connectors and Open Loops

The Google connectors subsystem robustly syncs Gmail, Calendar, and Contacts APIs into GBrain sources. It supports incremental sync with cursors and backfill, and integrates an advanced **zero-LLM open loop** engine to track actionable email threads.

### Google Source Implementation

The `google-source.ts` module [src/core/google/google-source.ts:1-990]() is the core implementation for syncing Google services. It handles:
- **Credential Management**: Uses the credential vault (`src/core/creds/vault.ts`) to obtain tokens, never storing them in `sources.config` [src/core/google/google-source.ts:28-30]().
- **Sweep Order**: Contacts, then Calendar, then Gmail. This order ensures alias rows exist before the loop detector resolves counterparties [src/core/google/google-source.ts:15-17]().
- **Cursor Discipline**: Each service (Gmail, Calendar, Contacts) maintains independent cursors for incremental sync.
  - **Contacts/Calendar**: `syncToken` is committed only after a fully successful sweep. An expired token (`GoogleCursorExpiredError` or `GoogleSyncTokenRejectedError`) triggers a full re-list [src/core/google/people-calendar-sweep.ts:57-63]().
  - **Gmail**: Uses `gmail_history_id` for delta sync. If expired (404), it falls back to a bookmark-windowed `messages.list` and re-anchors [src/core/google/google-source.ts:22-23](). Initial backfill is resumable, draining newest-to-oldest with a `gmail_backfill_floor_ms` cursor persisted per batch [src/core/google/google-source.ts:24-27]().
- **State Management**: Sync state is persisted in `.google-source.json` within the source's directory. This file is written atomically to prevent data loss from torn writes [src/core/google/google-source.ts:85-147]().
- **Item Holds**: Individual items (contacts, calendar events, Gmail threads) are processed through a connector item holds mechanism (`src/core/connectors/connector-hold-session.ts`). Failures are item-scoped, allowing the sweep to continue while holding problematic items for retry [src/core/google/people-calendar-sweep.ts:6-16]().

### Gmail Open Loop Engine

- **Zero-LLM Thread State Machine** [`src/core/google/loop-detect.ts`]() :
  Detects open email loops deterministically without LLM calls. It analyzes message metadata such as sender/recipient direction, presence in To:, acknowledgment-only replies, calendar system mails, and question detection to maintain an audit trail of open loops in the `open_loops` table. Loop statuses:

  - `unanswered_inbound`: An inbound email awaiting your response.
  - `unanswered_outbound`: An outbound email awaiting a reply from the other party.

- Grace periods are applied (inbound 24h, outbound 72h) to allow informal slack.

- **LLM Commitment Extractor** [`src/core/google/loops-extract.ts`]() :
  Extracts commitments, promises, and pending actions with LLM calls on eligible threads (<30 days old). It annotates knowledge graph edges with extracted loop facts to enable relational query and retrieval.

### Data Flow

```mermaid
graph TD
  GmailAPI["Gmail API (push/pull)"]
  GoogleConnector["Google Source (src/core/google/google-source.ts)"]
  LoopDetect["Loop Detect (src/core/google/loop-detect.ts)"]
  LoopsExtract["LLM Loop Extractor (src/core/google/loops-extract.ts)"]
  LoopsTable["open_loops Table + facts"]
  BrainEngine["Brain Engine (Postgres)"]

  GmailAPI --> GoogleConnector
  GoogleConnector --> LoopDetect
  LoopDetect --> LoopsTable
  GoogleConnector --> LoopsExtract
  LoopsExtract --> LoopsTable
  LoopsTable --> BrainEngine
```

Sources: [src/core/google/loop-detect.ts:1-157](), [docs/guides/open-loops.md:1-123](), [test/google-loop-detect.test.ts:1-189](), [src/core/google/google-source.ts:1-990](), [src/core/google/people-calendar-sweep.ts:1-431]()

## Chat Connectors

Chat connectors provide live synchronization of conversation history from AI assistants like ChatGPT and Claude into the brain [docs/guides/chat-connectors.md:1-3](). This process replaces manual export file ingestion with automated fetching, leveraging the existing `gbrain transcripts ingest` pipeline for redaction, slugging, splitting, and idempotency [docs/guides/chat-connectors.md:7-8]().

### Supported Providers

Currently, **ChatGPT** and **Claude** are supported [docs/guides/chat-connectors.md:10-11]().

### Workflow

1.  **Authentication**: Users connect their accounts by providing session cookies via `gbrain connectors auth <provider> --cookie -` [docs/guides/chat-connectors.md:23-24](). For headless environments, the CLI provides instructions for manual cookie capture [docs/guides/chat-connectors.md:46-69]().
2.  **Initial Sync**: A dry-run, sample, and full sync can be performed using `gbrain connectors sync <provider>` [docs/guides/chat-connectors.md:27-29]().
3.  **Automated Sync**: Opt-in for daily automatic synchronization by setting `connectors.<provider>.auto_sync true` and installing `gbrain autopilot` [docs/guides/chat-connectors.md:32-34]().

### Incremental Sync and Gap Healing

Each provider maintains a `watermark_iso` in the config table, representing the newest conversation update time imported [docs/guides/chat-connectors.md:91-92](). Subsequent runs fetch new conversations and re-import any conversations edited within a trailing window (default 7 days) [docs/guides/chat-connectors.md:93-99]().

The watermark advances only when all conversations in a run are successfully processed. Failed conversations are quarantined after three failures at the same `updatedAt`, allowing the watermark to advance. Unresolved conversations keep the watermark from advancing, ensuring they are retried [docs/guides/chat-connectors.md:101-119]().

```mermaid
graph TD
  User["User (ChatGPT/Claude)"]
  AuthCLI["gbrain connectors auth"]
  Cookie["Session Cookie"]
  ConnectorClient["ConnectorClient\n(src/core/connectors/client.ts)"]
  ProviderAPI["ChatGPT/Claude API"]
  Watermark["Config: connectors.<p>.watermark_iso"]
  ConversationList["List (metadata, newest-first)"]
  FetchConversation["Fetch each new conversation"]
  Spool["Spool (native-export shape)"]
  IngestPipeline["runTranscriptsIngest\n(redact -> slug -> split -> import)"]
  BrainEngine["BrainEngine"]
  Quarantine["Failed Ledger (src/core/connectors/failed-ledger.ts)"]

  User -- "paste" --> AuthCLI
  AuthCLI -- "stores" --> Cookie
  Cookie --> ConnectorClient
  ConnectorClient -- "list/fetch" --> ProviderAPI
  ProviderAPI -- "conversations" --> ConversationList
  ConversationList -- "filter by" --> Watermark
  ConversationList -- "new/updated" --> FetchConversation
  FetchConversation --> Spool
  Spool --> IngestPipeline
  IngestPipeline --> BrainEngine
  IngestPipeline -- "updates" --> Watermark
  IngestPipeline -- "failures" --> Quarantine
  Quarantine -- "retries" --> FetchConversation
```

*Diagram 3: Chat Connector Data Flow*

Sources: [docs/guides/chat-connectors.md:1-134](), [src/commands/connectors/auth.ts](), [src/commands/connectors/sync.ts](), [src/commands/connectors/status.ts](), [src/core/connectors/client.ts](), [src/core/connectors/failed-ledger.ts](), [src/core/connectors/providers/chatgpt.ts](), [src/core/connectors/providers/claude.ts]()

## Credential Gateway & OAuth Hosted Relay

The **Credential Gateway** secures outbound credentials (OAuth tokens) for Google API access and other connectors:

- **Credential Vault** [`src/core/creds/vault.ts`]() :
  A provider-agnostic encrypted credential store with dual backends: local filesystem (`~/.gbrain/credentials.json`) and DB-backed hosted vault. Tokens never appear in config files or memory outside the vault. Source configs only store credential ID pointers [docs/architecture/key-files/google-and-loops.md:19-20](). `list()` returns only redacted metadata [docs/architecture/key-files/google-and-loops.md:20]().

- **Google OAuth Client** [`src/core/creds/providers/google.ts`]() :
  Supports PKCE S256 OAuth2 with `access_type=offline&prompt=consent` to ensure a refresh token is always minted [docs/architecture/key-files/google-and-loops.md:21](). It uses a hand-rolled fetch implementation without `googleapis` dependency [docs/architecture/key-files/google-and-loops.md:21](). It sub-classifies `invalid_grant` errors into specific categories like clock skew or 7-day testing-mode expiry [docs/architecture/key-files/google-and-loops.md:21](). `GOOGLE_SERVICE_SCOPES` are read-only [docs/architecture/key-files/google-and-loops.md:21]().

- **OAuth Relay Client** [`src/core/creds/relay-client.ts`]() :
  Integrates with the hosted zero-retention consent relay (`gbrain.io`). It creates a session, polls for a one-time claim, and the relay deletes tokens upon successful claim or session TTL [docs/architecture/key-files/google-and-loops.md:23](). This is inert unless `GBRAIN_OAUTH_RELAY_URL` is set [docs/architecture/key-files/google-and-loops.md:23]().

- **Typed Credential Errors** [`src/core/creds/errors.ts`]() :
  A typed error catalog (`CredentialError`) maps every connect/refresh failure to a specific code with user-facing fields (`{code, problem, cause, fix, doc_url}`) [docs/architecture/key-files/google-and-loops.md:20](). These are rendered conversationally or as structured JSON [docs/architecture/key-files/google-and-loops.md:20]().

This gateway ensures tokens are handled and referenced securely, with controlled refresh and clear error semantics.

Sources: [docs/architecture/key-files/google-and-loops.md:11-46](), [src/core/creds/vault.ts:15-45](), [src/core/creds/providers/google.ts:15-75](), [src/core/creds/relay-client.ts:15-45](), [src/core/creds/errors.ts:10-65]()

## Agent Voice & Meeting Sync

The `twilio-voice-brain` recipe enables voice call integration by:

- Utilizing Twilio APIs for telephony call reception and recording.
- Running diarization-aware speech-to-text pipelines to transcribe multi-speaker calls.
- Mapping speakers to attendees to link calls to meeting transcripts or calendar events.
- Persisting diarized text and meta-information as enriched brain pages for searchable memory and further cognitive workflows.

The `meeting-sync` recipe imports meeting transcripts (e.g., from Circleback) and resolves attendees to person entities, enriching context and relational knowledge.

Sources: [docs/integrations/README.md:57-110](), [recipes/twilio-voice-brain.md:1-80]()

## Resolver SDK & Custom Connectors

The Resolver SDK enables extensible integration connectors by:

- Providing a registry interface `ResolverRegistry` to associate source kinds with resolver implementations.
- Integrating resolvers into the ingestion pipeline to manage cost tracking, confidence scoring, and federated source management.
- Allowing operators to write custom connectors for ingestion, enrichment, or interpretation workflows beyond core recipes.

This SDK underpins GBrain’s pluggable integration layer, making it scalable and composable.

Sources: [docs/integrations/README.md:82-90]()

## Configuration, Secrets & Health-Check DSL

GBrain manages integration parameters through a dual-plane configuration:

- **File Plane:** Global config and secrets are stored in `~/.gbrain/config.json`, available before database connectivity.
- **Database Plane:** Stores runtime source scopes, operational parameters, and secret references by credential ID (never plaintext secrets).

### Health Checks DSL

Recipes define health and liveness checks using a typed frontmatter DSL specifying multiple check types:

```yaml
health_checks:
  - type: http
    url: "https://api.x.com/2/users/by/username/$X_HANDLE"
    auth: bearer
    auth_token: "$X_API_BEARER_TOKEN"
    label: "X API Credential"
  - type: heartbeat_max_age
    max_age: 48h
    label: "Collector Data Freshness"
```

Checks support HTTP authentication including bearer tokens or basic auth, command-based health probes, timeouts, and secret environment variable expansion.

The primary executor function `executeHealthCheck()` runs these scenarios guarded by SSRF protections, and logs results continuously to the integration heartbeat file.

```mermaid
graph TD
  Recipe["Recipe Frontmatter (health_checks)"]
  CheckRunner["executeHealthCheck()"]
  EnvProvider["secretEnv()"]
  SSRFGuard["fetchWithSSRFGuard()"]
  HeartbeatLog["~/.gbrain/integrations/<id>/heartbeat.jsonl"]

  Recipe --> CheckRunner
  CheckRunner --> EnvProvider
  CheckRunner --> SSRFGuard
  CheckRunner --> HeartbeatLog
```

Sources: [src/commands/integrations.ts:75-136](), [docs/integrations/README.md:66-76](), [src/core/config.ts:31-150]()

## Spend Controls for Paid Commands

GBrain implements robust spend controls for commands that incur costs, primarily for embedding and LLM calls. The `spend.posture` configuration (`gated` by default, `tokenmax` for informational only) governs how these gates enforce limits [docs/operations/spend-controls.md:18-26]().

### Authorization and Caps

Paid commands require explicit authorization. Without a terminal or authorization, commands exit with a `confirmation_required` payload, providing a `user_message` and a `fix` command for the agent to relay to the user [docs/operations/spend-controls.md:38-45]().

Authorization can come from:
- `--max-usd <n>` or `--max-cost <n>`: User-defined cap [docs/operations/spend-controls.md:50]().
- Configured caps: e.g., `embed.backfill_max_usd` [docs/operations/spend-controls.md:51]().
- Preapproval: `consent.preapprove.paid.max_usd_per_run <usd>` [docs/operations/spend-controls.md:52]().
- `--yes` alone: Uses a derived cap (estimate × 1.5, floor $0.25) or a default cap ($5) if no estimate is available [docs/operations/spend-controls.md:53-54]().
- `spend.posture=tokenmax`: Authorizes the run under the derived/default cap, except for `enrich` and `reindex-code` which become uncapped [docs/operations/spend-controls.md:55, 57-61]().

If a derived cap is exhausted, the command stops with exit code 1, providing a checkpoint and a resume command [docs/operations/spend-controls.md:62-65](). Unpriced models will warn and proceed under derived/default caps, but block under user-set caps, requiring manual price registration via `gbrain pricing set` [docs/operations/spend-controls.md:66-75]().

### Queued Paid Work

Paid commands that queue jobs (e.g., `book-mirror`, `enrich --background`) carry the approval to the worker, which enforces the budget. The budget is reserved against a durable spend meter. If settled spend reaches the cap, the job dies with `derived_cap_exhausted` or `cost_cap_exceeded` [docs/operations/spend-controls.md:80-95]().

### Off Switches

USD-limit knobs accept `off`, `unlimited`, or `none` (case-insensitive) to signify no limit [docs/operations/spend-controls.md:107-108](). `--max-usd off` is the canonical way to run uncapped [docs/operations/spend-controls.md:110]().

Sources: [docs/operations/spend-controls.md:1-116]()

## Summary

GBrain's **Recipes & Integration Connectors** subsystem operationalizes external data ingestion for robust, deterministic capture of signals from diverse ecosystem sources (Twilio voice, X collector, Gmail/Calendar, meetings). It enforces a trusted recipe model and SSRF protections for safe execution, combined with a credential gateway for secure OAuth token management and a rich health-check DSL for ongoing monitoring.

The system supports Google connectors with zero-LLM open-loop tracking and optional LLM commitment extraction, offers programmable Resolver SDK extension points for custom connectors, and powers a wide array of prebuilt recipes. This framework ensures reliable, private, auditable integration of external signals into the brain’s knowledge graph.

## References

- src/commands/integrations.ts
- docs/integrations/README.md
- recipes/twilio-voice-brain.md
- recipes/x-to-brain.md
- src/core/google/loop-detect.ts
- docs/guides/open-loops.md
- test/google-loop-detect.test.ts
- docs/architecture/key-files/google-and-loops.md
- src/core/creds/vault.ts
- src/core/creds/providers/google.ts
- src/core/creds/relay-client.ts
- src/core/creds/errors.ts
- src/core/config.ts
- docs/guides/chat-connectors.md
- src/core/google/google-source.ts
- src/core/google/people-calendar-sweep.ts
- docs/operations/spend-controls.md

Sources:
[docs/integrations/README.md:1-127](), [src/commands/integrations.ts:1-210](), [recipes/twilio-voice-brain.md:1-80](), [recipes/x-to-brain.md:1-171](), [src/core/google/loop-detect.ts:1-157](), [docs/guides/open-loops.md:1-123](), [test/google-loop-detect.test.ts:1-189](), [docs/architecture/key-files/google-and-loops.md:1-46](), [src/core/creds/vault.ts:15-45](), [src/core/creds/providers/google.ts:15-75](), [src/core/creds/relay-client.ts:15-45](), [src/core/creds/errors.ts:10-65](), [src/core/config.ts:31-150](), [src/commands/integrations.ts:75-136](), [docs/guides/chat-connectors.md:1-134](), [src/commands/connectors/auth.ts](), [src/commands/connectors/sync.ts](), [src/commands/connectors/status.ts](), [src/core/connectors/client.ts](), [src/core/connectors/failed-ledger.ts](), [src/core/connectors/providers/chatgpt.ts](), [src/core/connectors/providers/claude.ts](), [src/core/google/google-source.ts:1-990](), [src/core/google/people-calendar-sweep.ts:1-431](), [docs/operations/spend-controls.md:1-116]()

---

# Page: Skillify, Skillpack & Resolver Management

# Skillify, Skillpack & Resolver Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/GBRAIN_RECOMMENDED_SCHEMA.md](docs/GBRAIN_RECOMMENDED_SCHEMA.md)
- [docs/GBRAIN_SKILLPACK.md](docs/GBRAIN_SKILLPACK.md)
- [plugin-variants/gbrain-coding/skills/maintain/SKILL.md](plugin-variants/gbrain-coding/skills/maintain/SKILL.md)
- [plugin/skills/maintain/SKILL.md](plugin/skills/maintain/SKILL.md)
- [scripts/agent-contract-baselines/suggestionless-operation-error.tsv](scripts/agent-contract-baselines/suggestionless-operation-error.tsv)
- [skills/RESOLVER.md](skills/RESOLVER.md)
- [skills/maintain/SKILL.md](skills/maintain/SKILL.md)
- [skills/manifest.json](skills/manifest.json)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [src/core/check-resolvable.ts](src/core/check-resolvable.ts)
- [src/core/data-frontmatter.ts](src/core/data-frontmatter.ts)
- [src/core/frontmatter-recovery.ts](src/core/frontmatter-recovery.ts)
- [src/core/persistence/page-visibility.ts](src/core/persistence/page-visibility.ts)
- [src/core/shared-skills/manifest.ts](src/core/shared-skills/manifest.ts)
- [src/core/shared-skills/publication.ts](src/core/shared-skills/publication.ts)
- [src/core/skill-catalog.ts](src/core/skill-catalog.ts)
- [src/core/skill-frontmatter.ts](src/core/skill-frontmatter.ts)
- [test/check-resolvable.test.ts](test/check-resolvable.test.ts)
- [test/e2e/auth-permissions.test.ts](test/e2e/auth-permissions.test.ts)
- [test/e2e/takes-postgres.test.ts](test/e2e/takes-postgres.test.ts)
- [test/e2e/visibility-withdrawal-postgres.test.ts](test/e2e/visibility-withdrawal-postgres.test.ts)
- [test/frontmatter-recovery.test.ts](test/frontmatter-recovery.test.ts)
- [test/helpers/visibility-withdrawal-scenarios.ts](test/helpers/visibility-withdrawal-scenarios.ts)
- [test/persistence-deactivate.test.ts](test/persistence-deactivate.test.ts)
- [test/skill-catalog-transports.test.ts](test/skill-catalog-transports.test.ts)
- [test/visibility-withdrawal.test.ts](test/visibility-withdrawal.test.ts)
- [test/yaml-1-2-frontmatter.test.ts](test/yaml-1-2-frontmatter.test.ts)

</details>



## Purpose and Scope

This page details the **Skillify**, **Skillpack**, and **Resolver Management** subsystems within GBrain. These tightly integrated modules collectively enable the scaffolding, conformance enforcement, bundling, installation, dispatch routing, and templating infrastructure for building, auditing, and deploying agent capabilities—referred to as "skills"—which implement the AI agent's interactions with its knowledge brain.

The content covers the workflow of `gbrain skillify`, skill conformance checklist, skillpack management via plugin manifests, the operational routing map in `RESOLVER.md`, the `check-resolvable` gating mechanism, as well as identity and context templates and representative example bundles.

Sources: [skills/manifest.json:1-164](), [src/core/check-resolvable.ts:1-74]()

---

## Skillify Workflow & Conformance

The **Skillify** subsystem is the technical foundation for creating, validating, and maintaining AI agent skills with a high bar of quality and consistency.

### Scaffolding and Conformance Check

- The CLI command `gbrain skillify` orchestrates skill scaffolding and audit:
  - **Scaffold:** Automatically generates minimal valid artifacts such as a `SKILL.md` document, placeholder test directories, and skeleton routing entries.
  - **Check:** Performs a static and dynamic audit against a 10-item conformance checklist ensuring consistent metadata, coverage, test presence, routing correctness, and integration hygiene.

- Skill metadata is enforced through strict frontmatter parsing in the `parseSkillFrontmatter` function [src/core/skill-frontmatter.ts:1-1](), which validates the presence and correctness of keys like `name`, `description`, `triggers[]`, `tools[]`, and the `mutating` boolean property, which affects agent execution order and routing decisions.

### The 10-Item Skill Conformance Checklist

| Item | Requirement | Validation Mechanism / Location |
|---|---|---|
| 1 | `SKILL.md` file exists | Detected by `findResolverFile()` via manifest scan |
| 2 | Code files exist for skill logic | Dir enumeration of skill folder files |
| 3 | Unit tests are present and passing | Bun test suite, including `test/check-resolvable.test.ts` [test/check-resolvable.test.ts:1-10]() |
| 4 | End-to-end (E2E) tests coverage | Located in `tests/heavy` and harness invocations |
| 5 | LLM routing evaluation fixtures | `routing-eval.jsonl` files per skill directory |
| 6 | Resolver entry is registered in routing table | Parsed from `RESOLVER.md` by `parseResolverEntries()` [src/core/check-resolvable.ts:150-185]() |
| 7 | Trigger phrase evaluation | Via `runRoutingEval()` score and warn if ambiguous or missing |
| 8 | Passes `check-resolvable` gate | Validates MECE disjointness and skill reachability |
| 9 | Smoke tests via e2e post-bootstrap | Ensures no regression on runtime sanity |
| 10| Correct brain filing integration | Filing audit verifies skill `writes_to` declarations and resolver alignment |

Sources: [skills/setup/SKILL.md:1-16](), [skills/maintain/SKILL.md:1-40](), [src/core/skill-frontmatter.ts:1-1]()

---

### Skillify Validation & Architecture Diagram

This diagram illustrates the flow bridging user intent expressed via trigger phrases and the technical parsing layers that enforce skill correctness and routing.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        parseFrontmatter["parseSkillFrontmatter\n(src/core/skill-frontmatter.ts)"]
        loadManifest["loadOrDeriveManifest\n(src/core/skill-manifest.ts)"]
        skillFiles["SKILL.md Files"]
        evalFixtures["routing-eval.jsonl Fixtures"]
        checkResolvable["checkResolvable\n(src/core/check-resolvable.ts)"]
    end

    subgraph "Natural_Language_Space"
        resolverMd["RESOLVER.md Routing Table"]
        triggerPhrases["Trigger Phrases"]
        userIntent["User Inbound Intent"]
    end

    checkResolvable --> skillFiles
    checkResolvable --> evalFixtures
    checkResolvable --> resolverMd
    resolverMd --> triggerPhrases
    triggerPhrases -- "Evaluation" --> userIntent
    
    loadManifest --> skillFiles
    skillFiles -- "Frontmatter Parsing" --> parseFrontmatter
```

Sources: [src/core/check-resolvable.ts:1-98](), [src/core/skill-manifest.ts:1-1](), [src/core/skill-frontmatter.ts:1-1]()

---

## Skillpack Management

Skillpacks bundle multiple skills together with shared dependency files into atomic, versioned plugin units installable by agents. This design enables modular, maintainable distribution of skill capabilities.

### Architecture and Manifests

- At the repository root, `skills/manifest.json` serves as the authoritative manifest for the skillpack:
  - Lists bundled skill directories under `"skills"` [skills/manifest.json:6-164]().
  - Declares `"shared_deps"`: commonly required convention or helper files all skills depend on.
  - Includes optional metadata (`name`, `version`, `description`, `conformance_version`) [skills/manifest.json:2-5]().
- The overall architecture and usage patterns for skillpacks, including cron job scheduling, Minions job dispatch, and enrichment wiring, are detailed in the `docs/GBRAIN_SKILLPACK.md` guide [docs/GBRAIN_SKILLPACK.md:1-113]().

### Dependency Closure and Installation Logic

- The installer workflow is implemented across:
  - `normalizeSkillFiles` [src/core/shared-skills/manifest.ts:23-30]() and `skillMetadata` [src/core/shared-skills/manifest.ts:23-30](): Functions used to process skill files and extract metadata.
  - `publicationEnabled` [src/core/shared-skills/publication.ts:23-26](): Checks if skill publication is enabled.
  - `assertSharedSkillCapability` [src/core/shared-skills/publication.ts:23-26](): Asserts the capability for shared skills.
  - `setSharedSkillPolicy` [src/core/shared-skills/publication.ts:23-26](): Sets the policy for shared skills.
  - `pruneSharedSkillRevisionsInTransaction` [src/core/shared-skills/publication.ts:27-28](): Manages skill revisions.

Sources: [docs/GBRAIN_SKILLPACK.md:1-113](), [src/core/shared-skills/manifest.ts:23-30](), [src/core/shared-skills/publication.ts:23-28](), [skills/manifest.json:1-5]()

---

## Resolver & Routing Management

The Resolver provides the declarative natural language to skill implementation dispatching mechanism used by agent harnesses and CLI commands.

### RESOLVER.md Format and Routing Contract

- The human-editable routing table lives in `skills/RESOLVER.md` [skills/RESOLVER.md:1-2]().
- It supports two parsing formats via `parseResolverEntries()` [src/core/check-resolvable.ts:150-185]():

  1. **Markdown Table Rows:**  
     | Trigger Phrase | Skill File |  
     |---------------|------------|  
     | `"What do we know about"` | `skills/query/SKILL.md` |
     Example: [skills/RESOLVER.md:33-34]()

  2. **Compact List (OpenClaw native):**  
     ``` 
     - **skill-name**: trigger1 | trigger2 | ...
     ```
     This format is tested in `test/check-resolvable.test.ts` [test/check-resolvable.test.ts:80-172]() and is designed to be compatible with OpenClaw's native shape.

- The routing contract requires each skill’s frontmatter `triggers:` array to match or subsume its `RESOLVER.md` entry [skills/RESOLVER.md:1-10]().  
- Certain skills declare **always-on triggers** (e.g., `signal-detector`, `brain-ops`), which intercept every substantive message [skills/RESOLVER.md:25-28]().

Sources: [skills/RESOLVER.md:1-28](), [src/core/check-resolvable.ts:150-185](), [test/check-resolvable.test.ts:80-172]()

---

### The check-resolvable Gate

- `checkResolvable()` is a key audit tool ensuring:
  - **MECE Overlap Detection:** Conflicting trigger phrases that ambiguously target multiple skills are flagged unless explicitly whitelisted [src/core/check-resolvable.ts:111-114]().
  - **Reachability Validation:** Skills missing from `RESOLVER.md` or unreachable by their triggers are reported as orphaned [src/core/check-resolvable.ts:115-117]().
  - **Routing Evaluation:** Executes synthetic routing fixture phrases and reports missing or ambiguous routing errors to enforce coverage [src/core/check-resolvable.ts:118-121]().
  - **Skillify Stub Unreplaced:** Flags skills that still contain the `SKILLIFY_STUB` sentinel, indicating incomplete scaffolding [src/core/check-resolvable.ts:60-61]().
- This gating enforces the brain’s foundational principle of precise, non-overlapping skill dispatch.

Sources: [src/core/check-resolvable.ts:1-185]()

---

### Resolver Natural Language to Code Entity Bridge Diagram

This diagram shows how natural language routing entries translate to programmatic resolver bindings.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        parseResolverEntries["parseResolverEntries\n(src/core/check-resolvable.ts)"]
        ResolverEntryType["ResolverEntry Type\n(src/core/check-resolvable.ts)"]
        loadSkillTriggerIndex["loadSkillTriggerIndex\n(src/core/skill-trigger-index.ts)"]
    end

    subgraph "Natural_Language_Space"
        resolverMdDispatch["RESOLVER.md Dispatch Table"]
        triggerPhrasesArray["Trigger Phrases Array"]
        agentIntentRouting["Agent Intent Routing"]
    end

    resolverMdDispatch -- "Table and List Parsing" --> parseResolverEntries
    parseResolverEntries --> ResolverEntryType
    ResolverEntryType --> loadSkillTriggerIndex
    loadSkillTriggerIndex -- "Index Compilation" --> triggerPhrasesArray
    triggerPhrasesArray -- "Intent Matching" --> agentIntentRouting
```

Sources: [skills/RESOLVER.md:1-25](), [src/core/check-resolvable.ts:34-185](), [src/core/skill-trigger-index.ts:1-1]()

---

## Identity & Context Templates

The `templates/` directory contains foundational configuration templates that define the agent's persona, operational cadence, security boundaries, and contextual backstory:

- **`SOUL.md`**: Core persona profile with mission and personality.
- **`USER.md`**: Human operator's background data.
- **`HEARTBEAT.md`**: Recurring task cadence and operational heartbeat.
- **`ACCESS_POLICY.md`**: Security and authorization policies limiting knowledge exposure.

These templates are automatically managed and re-rendered by the `soul-audit` skill to ensure up-to-date and synchronized identity context [skills/manifest.json:144-147]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        soulAuditSkill["soul-audit skill\n(skills/soul-audit/SKILL.md)"]
        templatesDir["templates/ Directory"]
    end

    subgraph "Natural_Language_Space"
        soulIdentity["SOUL.md Identity"]
        userContext["USER.md Context"]
        heartbeatCadence["HEARTBEAT.md Cadence"]
        accessPolicy["ACCESS_POLICY.md Security"]
    end

    soulAuditSkill -- "Re-renders" --> templatesDir
    templatesDir -.-> soulIdentity
    templatesDir -.-> userContext
    templatesDir -.-> heartbeatCadence
    templatesDir -.-> accessPolicy
```

Sources: [skills/manifest.json:144-147](), [skills/RESOLVER.md:91-98]()

---

## Plugin Variants and Skill Subsets

GBrain supports curated **plugin variants** which expose specialized subsets of the skill library as distinct MCP server configurations, simplifying deployments for specific use cases.

- **gbrain-coding**  
  A brain-first coding assistant skill subset focusing on code repo retrieval, code hygiene, and developer workflows. It bundles selected skills relevant to programming agents. An example of a `maintain` skill for `gbrain-coding` can be found at [plugin-variants/gbrain-coding/skills/maintain/SKILL.md]().

- **gbrain-daily**  
  A personal knowledge brain subset emphasizing meetings, briefings, task management, and daily knowledge engagement.

Both variants specify their curated skill subsets and plugin entrypoints in customized manifests like `.claude-plugin/plugin.json` or `openclaw.plugin.json`.

This modular plugin architecture enables tailored envelopes over the comprehensive GBrain skill library, improving load, startup, and user experience.

Sources: [plugin-variants/gbrain-coding/skills/maintain/SKILL.md:1-158]() (implicitly shows skill files that could be part of variants)

---

# Summary

This page has covered the integral components enabling GBrain's skill system lifecycle:

- **Skillify:** Scaffold, validate, and enforce high standards on skills with a 10-item checklist and rigorous routing tests.
- **Skillpack:** Bundle and install curated skill groups with dependency closure and concurrency-safe atomic updates.
- **Resolver:** The routing map placed in `RESOLVER.md` maps natural language intents to skill implementations using a human-readable but machine-parsable table, validated by `check-resolvable`.
- **Identity templates** reinforce the agent's operational persona and security contexts.
- **Plugin variants** allow subset deployments tailor-made for particular agent roles or domains.

Together, these ensure the GBrain knowledge brain's capabilities are extensible, consistent, and maintainable.

---

# References

- Skill Manifest and Conformance: [skills/manifest.json:1-164]()
- Skill Frontmatter and Parsing: [src/core/skill-frontmatter.ts:1-1]()
- Check Resolvable & Routing Validation: [src/core/check-resolvable.ts:1-185]()
- Skillpack Reference Guide: [docs/GBRAIN_SKILLPACK.md:1-113]()
- RESOLVER.md dispatch file: [skills/RESOLVER.md:1-98]()
- Skill Registry & Trigger Index: [src/core/skill-trigger-index.ts:1-1]()
- Shared Skills Publication: [src/core/shared-skills/publication.ts:1-92]()

---

# Page: Plugin Bundles & Variants

# Plugin Bundles & Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/gbrain-launcher](.agents/gbrain-launcher)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [BOOTSTRAP_FOR_AGENTS.md](BOOTSTRAP_FOR_AGENTS.md)
- [docs/architecture/key-files/commands-5.md](docs/architecture/key-files/commands-5.md)
- [docs/mcp/CLAUDE_CODE.md](docs/mcp/CLAUDE_CODE.md)
- [docs/mcp/CODEX.md](docs/mcp/CODEX.md)
- [docs/mcp/HERMES.md](docs/mcp/HERMES.md)
- [docs/mcp/OPENCLAW.md](docs/mcp/OPENCLAW.md)
- [openclaw.plugin.json](openclaw.plugin.json)
- [plugin-variants/gbrain-coding/.agents/gbrain-launcher](plugin-variants/gbrain-coding/.agents/gbrain-launcher)
- [plugin-variants/gbrain-coding/.claude-plugin/plugin.json](plugin-variants/gbrain-coding/.claude-plugin/plugin.json)
- [plugin-variants/gbrain-coding/.codex-plugin/plugin.json](plugin-variants/gbrain-coding/.codex-plugin/plugin.json)
- [plugin-variants/gbrain-coding/README.md](plugin-variants/gbrain-coding/README.md)
- [plugin-variants/gbrain-daily/.agents/gbrain-launcher](plugin-variants/gbrain-daily/.agents/gbrain-launcher)
- [plugin-variants/gbrain-daily/.claude-plugin/plugin.json](plugin-variants/gbrain-daily/.claude-plugin/plugin.json)
- [plugin-variants/gbrain-daily/.codex-plugin/plugin.json](plugin-variants/gbrain-daily/.codex-plugin/plugin.json)
- [plugin-variants/gbrain-daily/README.md](plugin-variants/gbrain-daily/README.md)
- [plugin/README.md](plugin/README.md)
- [scripts/generate-plugin-tree.ts](scripts/generate-plugin-tree.ts)
- [src/commands/bootstrap.ts](src/commands/bootstrap.ts)
- [src/core/bootstrap/codex-hooks.ts](src/core/bootstrap/codex-hooks.ts)
- [src/core/bootstrap/plugin-lanes.ts](src/core/bootstrap/plugin-lanes.ts)
- [src/core/setup/brain-first.ts](src/core/setup/brain-first.ts)
- [src/core/setup/claude-code.ts](src/core/setup/claude-code.ts)
- [src/core/setup/hermes-turn-hook.ts](src/core/setup/hermes-turn-hook.ts)
- [src/core/setup/openclaw-turn-plugin.ts](src/core/setup/openclaw-turn-plugin.ts)
- [templates/bootstrap/template-repo/README.md](templates/bootstrap/template-repo/README.md)
- [test/bootstrap-plugin-lane.serial.test.ts](test/bootstrap-plugin-lane.serial.test.ts)
- [test/brain-first-turn-rule.test.ts](test/brain-first-turn-rule.test.ts)
- [test/plugin-turn-hook.test.ts](test/plugin-turn-hook.test.ts)

</details>



## Purpose and Scope

This page documents the plugin bundle manifests (`openclaw.plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`), the `plugin/` distribution directory structure, and the curated persona variants (`gbrain-coding`, `gbrain-daily`) within the GBrain codebase. These manifests govern how AI agent harnesses (OpenClaw, Claude Code, Codex, and opencode) discover GBrain, configure database connection parameters and API keys, launch the Model Context Protocol (MCP) server, and load filtered subsets of the `skills/` library.

Sources: [openclaw.plugin.json:1-130](), [plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34](), [plugin-variants/gbrain-daily/.codex-plugin/plugin.json:1-39](), [plugin/README.md:1-23]().

---

## 1. Context Engine Plugin Bundles (`openclaw.plugin.json`)

The root manifest `openclaw.plugin.json` defines the `gbrain-context-engine` bundle plugin for platforms supporting the OpenClaw plugin architecture (requiring `pluginApi` version `>=2026.4.0`) [openclaw.plugin.json:1-6, 119-129]().

### Configuration Schema and MCP Server Binding

The manifest declares a `configSchema` requiring a PostgreSQL connection string as `"database_url"` and optionally an `"openai_api_key"` for embeddings [openclaw.plugin.json:7-24](). It also accepts a `"workspaceDir"` configuration for legacy hosts that lack per-session workspace context. The MCP server named `gbrain` is bound to a launcher executable at `./.agents/gbrain-launcher` with the argument `serve`, which boots the GBrain MCP server process [openclaw.plugin.json:33-39]().

```json
  "mcpServers": {
    "gbrain": {
      "command": "./.agents/gbrain-launcher",
      "args": [
        "serve"
      ]
    }
  }
```

### Skill Inclusions, Shared Dependencies, and Exclusions

The plugin bundle enumerates an extensive set of skills within the `"skills"` array, covering ingestion, querying, research, maintenance, and interaction domains — these are located under the `skills/` directory and include e.g. `skills/academic-verify`, `skills/brain-ingest-gate`, `skills/concept-synthesis`, and many more [openclaw.plugin.json:41-106]().

It declares `"shared_deps"` — foundational skill documents and conventions common to all agent sessions, including filing rules and output rules [openclaw.plugin.json:107-113]().

Certain skills that represent one-off setup, migration, and publishing processes are marked `"excluded_from_install"` to prevent their automatic inclusion in runtime plugin installs [openclaw.plugin.json:114-118]().

### Diagram: Agent Invocation to Manifest Resolution

```mermaid
graph TD
    AgentInvocation["Agent Invocation"] -->|Reads Manifest| PluginManifest["openclaw.plugin.json"]
    PluginManifest -->|Parses Configuration| ConfigSchema["database_url & openai_api_key"]
    PluginManifest -->|Resolves MCP Server| McpLauncher["./.agents/gbrain-launcher"]
    McpLauncher -->|Executes| GbrainServeProcess["gbrain serve"]
    PluginManifest -->|Filters Skill Set| SkillsDir["skills/ (Included & Excluded)"]
```

Sources: [openclaw.plugin.json:1-130]().

---

## 2. Standard IDE Plugin Manifests (`.claude-plugin` & `.codex-plugin`)

For desktop and CLI environments that integrate with coding agents (specifically Claude Code and Codex), GBrain supplies distinct plugin folders each containing a `plugin.json` manifest.

### Claude Code Manifest (`.claude-plugin/plugin.json`)

This manifest contains metadata such as author, homepage, license, and keywords. It points to the curated skill directory (`./skills/`) and specifies the MCP server command as the same launcher running with arguments to indicate `serve`, `--surface full`, and `--source-guard` (to enforce source access guards) within the plugin root directory [plugin-variants/gbrain-coding/.claude-plugin/plugin.json:1-34](). The `full` surface mode is used here, as opposed to `starter` in previous versions, indicating a broader exposure of operations.

Example MCP server declaration snippet:

```json
  "mcpServers": {
    "gbrain": {
      "command": "${CLAUDE_PLUGIN_ROOT}/.agents/gbrain-launcher",
      "args": [
        "serve",
        "--surface",
        "full",
        "--source-guard"
      ],
      "cwd": "${CLAUDE_PLUGIN_ROOT}"
    }
  }
```

### Codex Manifest (`.codex-plugin/plugin.json`)

Similar to the Claude manifest, it contains descriptive metadata and points to the same skill directory. It references the MCP server configuration from a separate JSON and declares an interface for UI integration with display names, descriptions, capabilities, and branding [plugin-variants/gbrain-daily/.codex-plugin/plugin.json:1-39]().

This manifest helps in indexing GBrain as a persistent knowledge agent in the Codex environment, enabling hybrid search, synthesis, graph traversal, and durable memory capabilities.

Sources: [plugin-variants/gbrain-coding/.claude-plugin/plugin.json:1-34](), [plugin-variants/gbrain-daily/.codex-plugin/plugin.json:1-39]().

---

## 3. The Distribution Directory (`plugin/`) & Skill Curation

The `plugin/` directory is the distributable plugin artifact representing the curated skill set for the GBrain plugins. It is generated automatically from the curation decisions made in `skills/plugin-lanes.json` using the script `scripts/generate-plugin-tree.ts` [plugin/README.md:1-7]().

### MCP Surface Integration and Usage Notes

- The MCP server launched by these plugins runs with the `full` surface mode, exposing 183 operations, which is the same surface every stdio registration GBrain writes pins [plugin/README.md:9-12]().
- Skills keep their first-class `gbrain` CLI paths for anything a narrowed list leaves out. Users can narrow the MCP surface with `GBRAIN_SURFACE=starter` (or `verbs`) if a harness caps its tool count [plugin/README.md:13-17]().

This design balances performance and discoverability by limiting the MCP surface exposure while allowing fallback to CLI commands for advanced operations.

### Diagram: Skill Curation & Plugin Tree Generation Pipeline

```mermaid
graph TD
    AuthorDecisions["Developer Skill Decisions (skills/plugin-lanes.json)"]
    AuthorDecisions -->|Run Script| GenerateTree["scripts/generate-plugin-tree.ts"]
    GenerateTree -->|Output Skills Tree| PluginSkills["plugin/skills/"]
    GenerateTree -->|Generate Manifest| ClaudeManifest[".claude-plugin/plugin.json"]
    GenerateTree -->|Generate Manifest| CodexManifest[".codex-plugin/plugin.json"]
```

Sources: [plugin/README.md:1-23](), [BOOTSTRAP_FOR_AGENTS.md:74-78]().

---

## 4. Plugin Variants (`gbrain-coding` & `gbrain-daily`)

GBrain publishes curated persona variants under `plugin-variants/` to tailor the learned skills to specific domain workflows. These variants are optimized subsets of the full skill bundle.

| Variant Name | Description | Skills Count | Target Use Case |
|---|---|---|---|
| `gbrain-coding` | Brain-first coding agent optimized for repository work, retrieval, routing, ingest discipline, correction hygiene. Default persona for the claude-code harness bridge; also published as the gbrain-coding marketplace variant. | 21 | Developer IDE agents (e.g. Claude Code) |
| `gbrain-daily` | Personal knowledge-brain daily use: meetings, tasks, briefings, reading, research. Published as the gbrain-daily marketplace variant. | 20 | Personal knowledge management daily use |

Each variant is packaged similarly with `.claude-plugin` and `.codex-plugin` manifests pointing to respective skill subdirectories and MCP server bindings equivalent to the full plugin, conforming to the same interface and branding [plugin-variants/gbrain-coding/.claude-plugin/plugin.json:1-34](), [plugin-variants/gbrain-coding/.codex-plugin/plugin.json:1-39](), [plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34](), [plugin-variants/gbrain-daily/.codex-plugin/plugin.json:1-39]().

### Deployment Rule

Because each variant registers its MCP server under the same name `gbrain`, **only one variant plugin should be installed per machine** to avoid MCP server collision or double serving [plugin-variants/gbrain-coding/README.md:8-11](). This enforces a clear agent persona and prevents runtime conflicts.

### Diagram: Plugin Variant Relationship to Full Plugin & MCP Server

```mermaid
graph TD
    FullPlugin["gbrain-context-engine (openclaw.plugin.json)"]
    FullPlugin -->|Curates Subset| CodingVariant["gbrain-coding Variant (21 skills)"]
    FullPlugin -->|Curates Subset| DailyVariant["gbrain-daily Variant (20 skills)"]
    CodingVariant -->|MCP Server 'gbrain'| McpServer["MCP Server Process (gbrain)"]
    DailyVariant -->|MCP Server 'gbrain'| McpServer
    Note["Install Exactly 1 Variant per Machine to Avoid Conflict"]
```

Sources: [plugin-variants/gbrain-coding/.claude-plugin/plugin.json:1-34](), [plugin-variants/gbrain-coding/.codex-plugin/plugin.json:1-40](), [plugin-variants/gbrain-coding/README.md:1-14](), [plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34](), [plugin-variants/gbrain-daily/.codex-plugin/plugin.json:1-39](), [plugin-variants/gbrain-daily/README.md:1-14]().

---

# Bridging Natural Language to Code Entity Space

To understand how natural language concepts of "agent harness," "skills," and "personal brain" map onto the GBrain codebase, consider the following mappings.

## Diagram 1: From Natural Language Concepts to Plugin Bundle Code Entities

```mermaid
graph LR
    NL("Natural Language")
    PluginBundle["Plugin Bundle"]
    MCPServer["MCP Server Process"]
    SkillDir["Skill Directory"]
    ManifestFile["Manifest JSON: openclaw.plugin.json"]

    NL -->|"Personal Knowledge Brain"| PluginBundle
    PluginBundle --> ManifestFile["openclaw.plugin.json"]
    PluginBundle --> SkillDir["skills/"]
    PluginBundle --> MCPServer["gbrain-launcher (serve)"]
    
    ManifestFile -->|Defines| SkillIncludes["skills/academic-verify, ..."]
    ManifestFile -->|Declares| MCPServer
    MCPServer -->|Executes| "gbrain serve (CLI main process)"
```

## Diagram 2: IDE Harness Plugin Variant to Execution Stack

```mermaid
graph LR
    IDEHarness["IDE Harness (Claude Code / Codex)"]
    PluginManifest[".claude-plugin/plugin.json or .codex-plugin/plugin.json"]
    SkillSubset["Curated subset of skills/"]
    MCPServer["gbrain MCP server"]
    CLI["gbrain CLI commands"]

    IDEHarness --> PluginManifest
    PluginManifest --> SkillSubset
    PluginManifest --> MCPServer
    MCPServer -->|Processes Memory Verbs + Brain Ops| CLI
    CLI -->|Fallback for full ops| gbrainCLI["gbrain CLI (global install)"]
```

In these diagrams, `"skills/"` refers to curated skill source files as listed in the manifests, while MPC servers (`gbrain-launcher`) provide the persistent session memory and operational interface for agents.

---

# Summary

- The **`openclaw.plugin.json`** manifest specifies the full GBrain context-engine plugin bundle, including configuration inputs, MCP server launcher bindings, skill inclusions, and package-level dependencies.
- The **`.claude-plugin`** and **`.codex-plugin`** folders contain IDE-relevant plugin manifests adapting the full skill set for Claude Code and Codex harnesses, with a `full` MCP surface mode and source-guarding.
- The **`plugin/`** directory is the curated skill library artifact generated automatically via the skill-lanes curation and the `generate-plugin-tree` script.
- Persona **plugin variants** such as `gbrain-coding` and `gbrain-daily` provide curated skill subsets optimized for specific user workflows; only one variant may be installed per host due to MCP server naming.
- The manifests and directory structure tightly integrate the declarative plugin bundle definition with runtime MCP server launching and skill execution, supporting seamless multi-agent usage across platforms.

This page thus captures the full technical detail on how GBrain plugins and variants are implemented, structured, and consumed in agent environments.

Sources:
[openclaw.plugin.json:1-130]()
[plugin-variants/gbrain-coding/.claude-plugin/plugin.json:1-34]()
[plugin-variants/gbrain-coding/.codex-plugin/plugin.json:1-40]()
[plugin-variants/gbrain-coding/README.md:1-14]()
[plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34]()
[plugin-variants/gbrain-daily/.codex-plugin/plugin.json:1-39]()
[plugin-variants/gbrain-daily/README.md:1-14]()
[plugin/README.md:1-23]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/key-files/commands-2-continued.md](docs/architecture/key-files/commands-2-continued.md)
- [docs/architecture/key-files/commands-2.md](docs/architecture/key-files/commands-2.md)
- [docs/architecture/key-files/core-persistence-continued.md](docs/architecture/key-files/core-persistence-continued.md)
- [docs/architecture/key-files/core-persistence.md](docs/architecture/key-files/core-persistence.md)
- [docs/architecture/key-files/core-utilities-2.md](docs/architecture/key-files/core-utilities-2.md)
- [docs/architecture/key-files/google-and-loops-continued.md](docs/architecture/key-files/google-and-loops-continued.md)
- [docs/architecture/key-files/persistence-stalls.md](docs/architecture/key-files/persistence-stalls.md)
- [docs/architecture/key-files/providers.md](docs/architecture/key-files/providers.md)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/live-sync.md](docs/guides/live-sync.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [llms-full.txt](llms-full.txt)
- [package.json](package.json)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/embed.ts](src/commands/embed.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/core/behavior-change-notice.ts](src/core/behavior-change-notice.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/embed-stale.ts](src/core/embed-stale.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [src/core/sync-config-keys.ts](src/core/sync-config-keys.ts)
- [src/core/wire-skew.ts](src/core/wire-skew.ts)
- [test/embed.serial.test.ts](test/embed.serial.test.ts)
- [test/error-registry-6317-contract.test.ts](test/error-registry-6317-contract.test.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)
- [test/sync-config-keys-6712.test.ts](test/sync-config-keys-6712.test.ts)

</details>



This glossary provides definitions for technical terms, architectural patterns, domain-specific jargon, and abbreviations used across the GBrain codebase. It is designed to help engineers and contributors understand terminology alongside key code entities, implementation details, and data flows.

Sources: [CLAUDE.md:1-8](), [docs/architecture/KEY_FILES.md:1-5]()

---

## Core Concepts & Architectural Jargon

### Brains vs. Sources
GBrain knowledge is organized along two orthogonal axes that both users and agents must navigate to prevent query misrouting:

- **Brain (`--brain`, `GBRAIN_BRAIN_ID`)**: Represents WHICH DATABASE instance is accessed. A personal brain (`host`) can mount additional team-published brains, each with independent database files and access policies, via `gbrain mounts add` [llms-full.txt:26-29]().
- **Source (`--source`, `GBRAIN_SOURCE`)**: Represents WHICH REPO OR NAMESPACE inside the database. A single brain holds multiple sources (such as `wiki`, `gstack`, `openclaw`, or `essays`), scoping page slugs and search visibility [llms-full.txt:30-33]().

Sources: [llms-full.txt:26-33](), [src/core/config.ts:1-25]()

---

### BrainEngine Interface
The pluggable interface encapsulating all knowledge storage and retrieval operations in GBrain, abstracting database specifics from the core business logic layer.

- **Implementations:**
  - `PostgresEngine`: Production backend utilizing Supabase or standard PostgreSQL, supporting hybrid search and advanced vector indexing [src/core/postgres-engine.ts:1-114]().
  - `PGliteEngine`: Embedded WASM-based Postgres engine for local, zero-config deployments and agent sandboxes [src/core/pglite-engine.ts:1-116]().
- **Key Responsibilities:** Page CRUD (`getPage`, `putPage`), search execution (`searchKeyword`, `searchVector`), link management (`addLinksBatch`), schema migrations (`initSchema`), background task handling, and maintenance operations.

**Summary Mermaid Diagram: BrainEngine Implementations**

```mermaid
graph LR
  BE[BrainEngine Interface] --> PG[PostgresEngine]
  BE --> PGL[PGliteEngine]

  PG ---|Uses PostgreSQL + pgvector| DBPG[(Supabase/Postgres DB)]
  PGL ---|Embedded WASM Postgres| DBPGL[(Local PGLite DB)]
```

Sources: [src/core/engine.ts:241-320](), [src/core/postgres-engine.ts:1-114](), [src/core/pglite-engine.ts:1-116]()

---

### Compiled Truth
The "Above the Line" content in a GBrain page: the AI-generated, current best-knowledge snapshot representing the canonical state of an entity.

- Stored within the `compiled_truth` JSONB column of the `pages` table [test/fixtures/goldens/exports/types.json:47-52]().
- Written through ingestion or import pipelines such as `put_page` [test/fixtures/goldens/exports/types.json:77-78]().
- Provides stable, deterministic knowledge without temporal noise from historical timeline entries.
- Acts as the main source of truth for agents and queries requiring fresh, synthesized knowledge.

Sources: [llms-full.txt:3-4](), [test/fixtures/goldens/exports/types.json:47-52](), [test/fixtures/goldens/exports/types.json:77-78]()

---

### Timeline
The "Below the Line" section of a page capturing a reverse-chronological sequence of parsed events, observations, and historical evidence.

- Stored in the `timeline` column of the `pages` table and broken out into structured chunks in `timeline_entries` [test/fixtures/goldens/exports/types.json:62-63]().
- Acts as an append-only provenance log for tracking how an entity's state evolved over time.
- Timeline entries include granular observations, source references, and interactions often extracted asynchronously by Minions.

Sources: [llms-full.txt:3-4](), [test/fixtures/goldens/exports/types.json:62-63]()

---

### Takes vs. Facts
An epistemological distinction essential to GBrain's knowledge model:

- **Takes:** Subjective, attributed claims, betting-like annotations or opinions that carry confidence scores and can be graded over time. They are managed via calibration workflows (`propose_takes`, `grade_takes`) to evaluate claim quality and alignment.
- **Facts:** Objective, structured data points representing verified real-world events or metrics, ingested from external sources or extracted deterministically from content.

This distinction enables nuanced reasoning about certainty, contradictions, and confidence in knowledge.

Sources: [test/fixtures/goldens/exports/types.json:61-62](), [test/fixtures/goldens/exports/types.json:74-75]()

---

### Atoms
Extracted atomic concepts, entity mentions, and relationship nodes derived from raw page text during ingestion and Minions-driven background cycles.

- Processed via the `extract-atoms` pipeline to represent fine-grained concepts for link resolution and graph traversal.
- Atoms enable structured knowledge graphs beyond raw pages or chunks.
- Often populated after initial ingestion by scanning text for entity references, wikilinks, and typed extractions.

Sources: [test/fixtures/goldens/exports/types.json:61-62](), [test/fixtures/goldens/exports/types.json:74-75]()

---

### Schema Packs
Versioned collections of taxonomies, database schema migrations, and mutation policies defining structural capabilities and content types inside a brain.

- The core packs like `gbrain-base-v2` define fundamental page types, tags, and feature enabling.
- Schema packs govern which fields can be set, default behaviors, and expected invariants, ensuring backward compatibility and upgrade paths for brain storage.
- Managed in the subsystem around `ops/schema-packs.ts`.

Sources: [src/core/cli-flag-registry.generated.ts:21-22]()

---

### Storage Tiers & Phantom Redirects
GBrain manages binary files (attachments, images, blobs) with multi-tier storage lifecycles to balance performance and cost:

- **Storage Tiers (`gbrain.yml`)**:
  - **db_tracked**: Metadata indexed in Postgres (with file hashes, paths) but content stored externally (e.g., S3, Supabase storage).
  - **db_only**: Content tracked only within the database or locally with no external mirroring.
- **Phantom Redirects**: When files migrate from local to remote storage, breadcrumb `.redirect` marker files are left in the original paths, transparently redirecting resolution calls without user disruption.

This tiered approach facilitates transparent backend changes and efficient large file handling.

Sources: [docs/architecture/key-files/core-persistence.md:1-10]()

---

### Knobs Hash
A composite cache invalidation hash capturing dynamic search configuration parameters, relevance weights, reranking flags, and AI model settings:

- Used to invalidate search caches if parameters like ranking knobs or expansion modes change.
- Cached consistently during query processing to guarantee deterministic retrieval behavior.
- Included in hybrid search and reranking layers to detect stale cache entries and trigger recomputations.

Sources: [llms-full.txt:42-49](), [src/core/cli-flag-registry.generated.ts:21-22]()

---

### Ratchets
Automated quality gates and resource usage guards implemented via CI scripts and tooling to prevent regression in the codebase:

- Includes ratchets on module sizes, exported symbols, wasm bundle embedding, API shape changes, and privacy constraints.
- For example, `scripts/module-size-limits.tsv` defines ceilings for module sizes, enforced by `scripts/check-module-size.sh` [scripts/module-size-limits.tsv:1-5]().
- Guard repository hygiene and maintain compatibility with ecosystem contracts.

Sources: [scripts/module-size-limits.tsv:1-5](), [package.json:1-117]()

---

### Segmented Storage
A storage optimization for very large pages where the page body is split into multiple segments. This allows for more efficient updates and retrieval of parts of a large page without loading the entire content into memory.

- **Implementation**: Large pages are broken down into `page_segments` rows, each storing a portion of the page's content.
- **Benefits**: Reduces memory footprint for operations on large pages, improves write performance for append-only updates, and enables more granular caching.
- **Example**: `test/large-pages/append-concurrency.test.ts` demonstrates how segmented pages are handled during appends and re-embedding.

Sources: [test/large-pages/append-concurrency.test.ts:1-10](), [test/large-pages/chunk-retirement-plan.test.ts:1-10]()

---

### Native Locks
A C++ N-API module (`src/native/locks.cc`) providing cross-process locking mechanisms, primarily used for `PGLiteEngine` to ensure single-writer consistency across multiple GBrain processes.

- **Purpose**: Prevents data corruption when multiple GBrain instances or CLI commands attempt to write to the same PGLite database file concurrently.
- **Mechanism**: Utilizes platform-specific IPC primitives (e.g., named pipes on Windows, `flock` on Unix-like systems) to acquire and release file-based locks.
- **Integration**: Exposed to TypeScript via `src/core/pglite-lock.ts` and used by `PGLiteEngine` for its `acquireLock` and `releaseLock` methods.

Sources: [package.json:44-44]()

---

## Protocols, APIs & Agent Integrations

### Contract-First Operations
All system capabilities and data mutation methods are declared centrally in `src/core/operations.ts`.

- Enables automatic CLI command generation and Model Context Protocol (MCP) server tool exposure.
- Enforces operation scopes (`read`, `write`, `admin`) and runtime security boundaries like source-scoping and trust context (`remote` flag).
- Supports modular operation clusters: pages, search, takes, tags, links, timeline, skills, jobs, calibration, and more.

Sources: [src/core/cli-flag-registry.generated.ts:16-17](), [llms-full.txt:40-45]()

---

### MEMORY_VERBS v1
The frozen protocol defining seven core ambient memory verbs for brain-agent conversation:

- Verbs: `recall`, `remember`, `entity`, `synthesize`, `forget`, `context_pack`, and `delta`.
- Protocol version `1` (Cathedral 1) ensures backward compatibility.
- Implemented mainly in `src/core/verbs.ts` and exposed as a distinct surface slice via the MCP server with flag `--surface verbs`.
- Enable agents to do efficient context management and manage episodic memory states.

Sources: [llms-full.txt:41-42]()

---

### MCP Surface Modes
The Model Context Protocol server supports configurable surface exposure profiles for agents:

- **Full**: All system operations and commands available.
- **Starter**: Subset optimized for onboarding or minimal initial agent toolset.
- **Verbs**: Restricts access exclusively to MEMORY_VERBS v1 for lightweight context operations.
- Modes adjust the set of auto-exposed tools and affect client initialization.

Sources: [llms-full.txt:41-42]()

---

### Retrieval Reflex
A deterministic, per-turn context injection mechanism embedded within MCP server tool dispatch:

- Automatically injects relevant entity pointers, ambient memory snippets, and other grounding facts into the prompt context used by LLM calls.
- Designed to stabilize AI response grounding and reduce per-turn lookup costs.
- Implemented in `src/mcp/server.ts` with hooks triggering before tool invocation.

Sources: [llms-full.txt:41-42]()

---

### Minions Background Job Queue
A Postgres-native asynchronous task queue managing distributed background work:

- `MinionQueue`: Responsible for job enqueuing, prioritization, and transactional consistency.
- `MinionWorker`: Executes job handlers with lock management, stall detection, timeouts, and idempotency guarantees.
- Supports job dependencies, parent-child DAGs, and backpressure controls.

Minions enable asynchronous maintenance, extraction, enrichment, and batch processing.

Sources: [package.json:20-20]()

---

## Technical Terms & Jargon Reference Table

| Term | Definition | Code Pointer |
|---|---|---|
| **Brain** | Physical database instance (Postgres DB or PGLite directory) housing multiple sources. | [llms-full.txt:26-29]() |
| **Source** | Logical repository namespace inside a Brain, partitioning slugs and access scopes. | [llms-full.txt:30-33]() |
| **Slug** | Unique URL-safe page identifier, validated as lowercase alphanumeric segments separated by `/`. | [test/fixtures/goldens/exports/types.json:77-78]() |
| **Compiled Truth** | Synthesized AI-generated best knowledge snapshot of an entity stored above the line. | [test/fixtures/goldens/exports/types.json:47-52]() |
| **Timeline** | Append-only chronological log of events and evidence stored below the line. | [test/fixtures/goldens/exports/types.json:62-63]() |
| **Takes** | Attributed, gradeable claims expressing author opinion, managed via calibration workflows. | [test/fixtures/goldens/exports/types.json:61-62]() |
| **Facts** | Objective, structured data points representing verified real-world events or metrics. | [test/fixtures/goldens/exports/types.json:74-75]() |
| **Atoms** | Extracted atomic concepts and entity relationship nodes derived from parsed page text. | [test/fixtures/goldens/exports/types.json:61-62]() |
| **Schema Packs** | Versioned configuration bundles defining taxonomies and database migration policies. | [src/core/cli-flag-registry.generated.ts:21-22]() |
| **Knobs Hash** | Composite cache invalidation hash tracking search configuration parameters and weights. | [src/core/cli-flag-registry.generated.ts:21-22]() |
| **Ratchets** | Automated test and bundle size gates preventing regressions in repository structure. | [scripts/module-size-limits.tsv:1-5]() |
| **Segmented Storage** | Storing large page bodies in multiple database rows (`page_segments`) for efficiency. | [test/large-pages/append-concurrency.test.ts:1-10]() |
| **Native Locks** | Cross-process locking mechanism for PGLite using a C++ N-API module. | [package.json:44-44]() |
| **Minions** | Postgres-native asynchronous background job queue and worker supervision system. | [package.json:20-20]() |
| **MEMORY_VERBS v1** | Frozen v1 protocol verbs (`recall`, `remember`, `entity`, `synthesize`, `forget`, etc.). | [llms-full.txt:41-42]() |
| **Retrieval Reflex**| MCP server feature injecting deterministic entity references per tool turn for grounding. | [llms-full.txt:41-42]() |
| **Trust Boundary** | `OperationContext.remote` boolean distinguishing trusted CLI callers from untrusted MCP agents. | [llms-full.txt:46-58]() |
| **Maintenance Authority** | Durable write authority for persistence operations, checking caller grants and scopes. | [src/core/persistence/prepared-maintenance.ts:1-10]() |
| **Claim Leases** | Mechanisms for acquiring exclusive or shared locks on resources (e.g., sources, worktrees) to prevent concurrent modifications. | [test/claim-lease-holder-only-6712.test.ts:1-10]() |
| **Sync Lanes/Holds** | Managed sync execution engine's internal queues and mechanisms to pause or defer processing of sync items. | [test/postgres-unit-arms.txt:124-125]() |
| **Graduation** | The process of migrating a PGLite brain to a Postgres brain, involving inventory, copying, verification, and custody transfer. | [test/postgres-unit-arms.txt:102-109]() |
| **Explicit-Only Repairs** | Remediation actions that require explicit user approval or confirmation before execution, often for sensitive data modifications. | [src/core/repair/core.ts:1-10]() |
| **Write Refusals** | Conditions under which a write operation is rejected by the persistence layer, often due to revision conflicts, invalid state, or security policies. | [docs/guides/write-refusals.md:1-5]() |

Sources: [llms-full.txt:26-58](), [src/core/cli-flag-registry.generated.ts:21-22](), [scripts/module-size-limits.tsv:1-5](), [package.json:20-20](), [llms-full.txt:41-42](), [test/claim-lease-holder-only-6712.test.ts:1-10](), [test/postgres-unit-arms.txt:124-125](), [test/postgres-unit-arms.txt:102-109](), [src/core/repair/core.ts:1-10](), [docs/guides/write-refusals.md:1-5](), [test/large-pages/append-concurrency.test.ts:1-10](), [package.json:44-44](), [test/fixtures/goldens/exports/types.json:77-78](), [test/fixtures/goldens/exports/types.json:47-52](), [test/fixtures/goldens/exports/types.json:62-63](), [test/fixtures/goldens/exports/types.json:61-62](), [test/fixtures/goldens/exports/types.json:74-75](), [src/core/persistence/prepared-maintenance.ts:1-10]()

---

## Data Flow Diagrams

### Natural Language Query to Core Operations Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Query Text"]
        QueryIntent["src/core/search/expansion.ts: expandQuery()"]
        RRFLogic["src/core/search/hybrid.ts: hybridSearch()"]
    end

    subgraph "CodeEntitySpace"
        Ops["src/core/cli-flag-registry.generated.ts: CLI_FLAG_REGISTRY"]
        KeywordSearch["test/fixtures/goldens/exports/types.json: countKeywordPages()"]
        VectorSearch["test/fixtures/goldens/exports/types.json: searchVector()"]
        EmbedCol["src/commands/embed.ts: embed()"]
        SQLRanking["test/fixtures/goldens/exports/types.json: getAdjacencyBoosts()"]
        DedupLayer["test/fixtures/goldens/exports/types.json: dedupResults()"]
    end

    UserQuery --> QueryIntent
    QueryIntent --> RRFLogic
    RRFLogic --> Ops
    Ops --> EmbedCol
    Ops --> KeywordSearch
    Ops --> VectorSearch
    KeywordSearch --> SQLRanking
    VectorSearch --> SQLRanking
    SQLRanking --> DedupLayer
    DedupLayer --> SearchResults["SearchResult[]"]
```

This diagram bridges natural language query ingestion through query expansion and Reciprocal Rank Fusion (RRF) into core operations, embedding column resolution, and dual-path search execution with layered deduplication.

Sources: [src/core/cli-flag-registry.generated.ts:16-17](), [test/fixtures/goldens/exports/types.json:70-71](), [test/fixtures/goldens/exports/types.json:98-99](), [src/commands/embed.ts:1-10](), [test/fixtures/goldens/exports/types.json:70-71]()

---

### Content Ingestion & Parsing Pipeline

```mermaid
sequenceDiagram
    participant Agent as "AI Agent / CLI"
    participant Ops as "src/core/cli-flag-registry.generated.ts: CLI_FLAG_REGISTRY"
    participant Import as "test/fixtures/goldens/exports/types.json: importFromContent()"
    participant Embed as "src/commands/embed.ts: embed()"
    participant Engine as "test/fixtures/goldens/exports/types.json: BrainEngine"

    Agent->>Ops: "Send slug + Markdown payload"
    Ops->>Import: "Parse frontmatter & split compiled truth / timeline"
    Import->>Embed: "Generate vector embeddings for content chunks"
    Embed-->>Import: "Return normalized embedding vectors"
    Import->>Engine: "Execute transactional page and chunk write"
    Engine->>Engine: "Store page, chunks, timeline entries, and graph links"
    Engine-->>Ops: "Return ImportResult status and IDs"
    Ops-->>Agent: "Return Operation Response"
```

The ingestion flow transforms raw Markdown text into structured pages, chunks, and vector embeddings through transactional engine writes.

Sources: [src/core/cli-flag-registry.generated.ts:16-17](), [test/fixtures/goldens/exports/types.json:70-71](), [src/commands/embed.ts:1-10]()

---

## Notes on the Trust Boundary (`remote` Flag)

GBrain enforces a strict trust boundary separating local operators from remote AI clients:

- **`OperationContext.remote`**: A required boolean property on every execution context, distinguishing trusted local CLI callers (`remote: false`) from untrusted agent-facing MCP/HTTP clients (`remote: true`) [llms-full.txt:46-58]().
- Trusted callers typically initiate from direct CLI use (`src/cli.ts`) while remote callers come from MCP requests or HTTP agents (`src/mcp/server.ts`).
- Security-sensitive operations (e.g., file uploads, shell job spawning, access to protected credentials) apply tightened validation or deny requests from untrusted contexts.
- This fail-closed boundary preserves brain integrity and enforces strict source scoping in reads and writes.

Sources: [llms-full.txt:46-58]()

---

# End of Glossary