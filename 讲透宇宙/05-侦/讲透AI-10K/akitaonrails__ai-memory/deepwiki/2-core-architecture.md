<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-mcp/src/admin.rs](crates/ai-memory-mcp/src/admin.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/lifecycle-ops.md](docs/lifecycle-ops.md)
- [docs/security-boundaries.md](docs/security-boundaries.md)
- [docs/usage.md](docs/usage.md)

</details>



The `ai-memory` system is a single-binary Rust application designed to provide long-term, shared memory for AI coding agents [docs/ARCHITECTURE.md:7-15](). It functions as a centralized hub that ingests agent lifecycle events, processes them into a structured Markdown wiki, and exposes that knowledge back to agents via the Model Context Protocol (MCP) [docs/ARCHITECTURE.md:7-15]().

The architecture prioritizes a **Markdown-first** approach where the filesystem is the source of truth, complemented by a high-performance SQLite index for retrieval, full-text search, and metadata management [docs/design-decisions.md:40-47]().

Sources: [docs/ARCHITECTURE.md:7-22](), [docs/design-decisions.md:40-47]()

## System Overview & Data Flow

The system operates as a long-running server (`ai-memory serve`) managing data flow from external agent hooks to internal persistence layers [docs/ARCHITECTURE.md:47-60]().

### Data Flow Diagram
This diagram illustrates the transition from agent-initiated events (Natural Language and JSON space) into the internal storage actors (Code Entity Space) using specific code symbols.

```mermaid
graph TD
    subgraph "Agent Space (External)"
        A["AgentCLI"]
        B["HookScript[_lib.sh]"]
    end

    subgraph "ai-memory-hooks (Ingestion)"
        C["RouterPostHook[crates/ai-memory-hooks/src/router.rs]"]
        D["HookEnvelope[crates/ai-memory-hooks/src/payload.rs]"]
        E["SanitizerLayer[ai_memory_core::sanitize::Sanitizer]"]
    end

    subgraph "ai-memory-store (Persistence)"
        F["WriterHandleActor[crates/ai-memory-store/src/writer.rs]"]
        G[("MemorySqlite[crates/ai-memory-store/src/lib.rs]")]
    end

    subgraph "ai-memory-wiki (Source of Truth)"
        H["WikiStruct[crates/ai-memory-wiki/src/wiki.rs]"]
        I[/"MarkdownFiles[wiki/]/]
    end

    A -->|executes| B
    B -->|JSON Payload| C
    C -->|normalizes| D
    D -->|scrubs privacy| E
    E -->|WriteCmd| F
    F -->|SQL Transactions| G
    F -->|Atomic File IO| H
    H -->|writes| I
    I -.->|Watcher Reconciliation| G
```
Sources: [docs/ARCHITECTURE.md:25-61](), [crates/ai-memory-hooks/src/router.rs:1-45](), [crates/ai-memory-store/src/writer.rs:1-20]()

## Dual-Layer Storage Model

The architecture relies on two synchronized storage layers:

1.  **Markdown Wiki (Source of Truth):** A git-versioned directory of Markdown files stored on disk, ensuring memory is human-readable, portable, and easily backed up [docs/design-decisions.md:43-46]().
2.  **SQLite Index (Derived Data):** A SQLite database (`db/memory.sqlite`) containing FTS5 full-text search tables, packed vector embeddings, and relational metadata [crates/ai-memory-store/src/lib.rs:97-120]().

### Storage Interaction Diagram
This diagram maps high-level storage concepts to specific Rust structs and database entities bridging system concepts to code symbols.

```mermaid
graph LR
    subgraph "Code Entity Space"
        W["WikiStruct[crates/ai-memory-wiki/src/wiki.rs]"]
        S["StoreStruct[crates/ai-memory-store/src/lib.rs]"]
        WH["WriterHandleActor[crates/ai-memory-store/src/writer.rs]"]
        RP["ReaderPool[crates/ai-memory-store/src/reader.rs]"]
    end

    subgraph "Physical Storage"
        DB[("MemorySqliteDb[db/memory.sqlite]")]
        FS[/"WikiMarkdownFiles[wiki/*.md]"/]
    end

    W -- "Manages" --> FS
    S -- "Owns" --> WH
    S -- "Spawns" --> RP
    WH -- "Exclusive Write Lock" --> DB
    RP -- "Shared Read Pool" --> DB
    W -- "Triggers Indexing" --> WH
```
Sources: [crates/ai-memory-store/src/lib.rs:112-145](), [crates/ai-memory-wiki/src/wiki.rs:121-140]()

## Core Types and Identity (3-Tuple Scoping)

Every memory item, page, and session is anchored by a universal identity coordinate known as the **3-tuple scoping**: `(WorkspaceId, ProjectId, PagePath)` [crates/ai-memory-core/src/ids.rs:1-7](). 

*   `WorkspaceId`: Top-level tenant or user boundary [crates/ai-memory-core/src/ids.rs:80]().
*   `ProjectId`: Middle coordinate isolating individual code repositories or workspaces [crates/ai-memory-core/src/ids.rs:81]().
*   `PagePath`: POSIX-style relative path inside the wiki tree (e.g., `concepts/foo.md`, `decisions/bar.md`) [crates/ai-memory-core/src/ids.rs:96-105]().

This design prevents cross-project collision and ensures deterministic hierarchy mapping across disk and database indices.

Sources: [crates/ai-memory-core/src/ids.rs:1-105]()

## Subsystems & Child Pages

The core architecture delegates deep responsibilities to specialized sub-modules and child pages:

- [Storage Layer: SQLite Store](#2.1) — Deep dive into single-writer/multi-reader SQLite: `WriterHandle` actor, `ReaderPool`, ops, schema migrations (80 SQL files), FTS5 query building, page ingestion windows, belief/authority tables, and error handling.
- [Wiki Layer: Markdown Filesystem](#2.2) — How the git-versioned Markdown wiki works: atomic writes, `Wiki` coordinator, filesystem watcher, `git2` integration, markdown/frontmatter parsing, ledger, wiki migrations (OKF conformance) and backups.
- [Hook Ingestion Pipeline](#2.3) — How agent lifecycle events flow in: `/hook` and `/hook/batch` endpoints, `HookEnvelope` payload normalization, capture policy, rate limiting, session synthesis, assistant capture, and auto-handoff.
- [Memory Tiers and Retention (Decay, Dream, Experience)](#2.4) — The four memory tiers, decay formula and `DecayCandidate` scoring, forget-sweep, curator, cold-cluster dream pass, entropy filter and experience extraction, pinned/slot immunity.
- [Scope Resolution & Active Project](#2.5) — How `(workspace_id, project_id, path)` identity is resolved: `ActiveProject` markers, store scope module, auto-scope heuristics, CLI `resolve_scope` ladder, and container/host cwd fallbacks.
- [Cross-Project Profile & Rules Promotion](#2.6) — The cross-project profile subsystem: profile harvesting from sessions, classification prompts, core/store/consolidate profile modules, `admin_profile` routes, and promotion of project rules to global scope.

Sources: [crates/ai-memory-store/src/lib.rs:1-40](), [crates/ai-memory-wiki/src/wiki.rs:1-145](), [crates/ai-memory-hooks/src/router.rs:1-35]()

## Cross-Cutting Invariants

*   **Single Binary:** All components (MCP server, HTTP server, CLI, and Background Workers) compile into a single `ai-memory` executable [docs/ARCHITECTURE.md:9-11]().
*   **Privacy First:** A `Sanitizer` layer scrubs sensitive patterns (keys, tokens) before data hits the `WriterHandle` actor [crates/ai-memory-core/src/sanitize.rs:1-40](), [docs/ARCHITECTURE.md:61-63]().
*   **Self-Healing:** Schema migrations run on startup using `refinery`, accompanied by periodic integrity audits ensuring alignment between the SQLite index and Markdown files [docs/design-decisions.md:16](), [crates/ai-memory-store/src/lib.rs:135-146]().
*   **Backpressure & Non-Blocking Hooks:** The `/hook` endpoint responds immediately (`202 Accepted` or `429 Too Many Requests` when saturated) ensuring agent CLIs never block on persistence latency [crates/ai-memory-hooks/src/router.rs:1-10]().

Sources: [docs/ARCHITECTURE.md:9-63](), [docs/design-decisions.md:16](), [crates/ai-memory-store/src/lib.rs:135-146](), [crates/ai-memory-hooks/src/router.rs:1-10]()

---

