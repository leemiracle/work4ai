<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 1 GBrain Overview · fetched 2026-11-19 -->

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

