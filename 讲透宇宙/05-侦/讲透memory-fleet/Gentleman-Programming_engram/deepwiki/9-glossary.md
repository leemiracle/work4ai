<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/doctor.go](cmd/engram/doctor.go)
- [cmd/engram/doctor_test.go](cmd/engram/doctor_test.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DOCTOR.md](docs/DOCTOR.md)
- [docs/codebase/sync-and-cloud.md](docs/codebase/sync-and-cloud.md)
- [internal/diagnostic/checks.go](internal/diagnostic/checks.go)
- [internal/diagnostic/diagnostic_test.go](internal/diagnostic/diagnostic_test.go)
- [internal/diagnostic/registry.go](internal/diagnostic/registry.go)
- [internal/diagnostic/repair.go](internal/diagnostic/repair.go)
- [internal/diagnostic/repair_test.go](internal/diagnostic/repair_test.go)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/diagnostic.go](internal/store/diagnostic.go)
- [internal/store/diagnostic_repair_test.go](internal/store/diagnostic_repair_test.go)
- [internal/store/legacy_null_project_test.go](internal/store/legacy_null_project_test.go)
- [internal/store/session_ownership_test.go](internal/store/session_ownership_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)
- [internal/sync/git_export_content.go](internal/sync/git_export_content.go)
- [internal/sync/git_export_content_test.go](internal/sync/git_export_content_test.go)
- [internal/sync/local_edit_export_test.go](internal/sync/local_edit_export_test.go)
- [internal/sync/sync.go](internal/sync/sync.go)
- [internal/sync/sync_test.go](internal/sync/sync_test.go)

</details>



This glossary defines the codebase-specific terms, domain concepts, jargon, abbreviations, and architectural components used throughout the Engram persistent memory system.

## Core Domain Concepts

### Observation
The fundamental unit of memory in Engram. It represents a single discrete event, decision, error fix, or architectural discovery captured during an AI coding session.
*   **Implementation**: Defined in `internal/store/store.go` [internal/store/store.go:1-6]().
*   **Attributes**: Includes memory type (e.g., bugfix, decision), title, content body, topic key, scope, and normalized hashes used for deduplication.
*   **Persistence**: Stored in SQLite and indexed via FTS5 virtual tables for ranked retrieval [internal/store/store.go:3-5]().

Sources: [internal/store/store.go:1-6]()

### Session
A logical container grouping a sequence of interactions and observations between a user and an AI coding agent. Sessions maintain chronological context and track ownership.
*   **Implementation**: Sessions are managed as primary database entities with unique identifiers (`session_id`) [internal/store/store.go:69-73]().
*   **Lifecycle**: Controlled through protocol tools such as session start, end, and summary generation [internal/mcp/mcp.go:1-14]().

Sources: [internal/store/store.go:69-73](), [internal/mcp/mcp.go:1-14]()

### Topic Key
A stable, human-readable namespaced identifier (typically formatted as `family/topic`) used to group evolving observations [internal/mcp/mcp.go:75-75](). Instead of creating duplicate memories for the same component, agents use topic keys to perform upsert operations.
*   **Helper**: `store.SuggestTopicKey` generates consistent keys using family-based heuristics [internal/mcp/mcp.go:75-75]().

Sources: [internal/mcp/mcp.go:75-75]()

### Scope
A visibility tier separating memories by accessibility and reuse context.
*   **Project**: Memories tied specifically to a local repository or workspace.
*   **Personal**: Memories that persist across different projects for a specific user.
*   **Global**: Memories shared across all users and repositories.
*   **Implementation**: Captured in the observation scope field [internal/store/store_test.go:70-74]().

Sources: [internal/store/store_test.go:70-74]()

### Memory Conflict and Relations
A condition where a new memory insertion (`mem_save`) semantically overlaps or conflicts with existing entries.
*   **Conflict Surfacing**: FTS5 search identifies candidates during saves [internal/mcp/mcp.go:58-72]().
*   **Judgment**: Recorded via `mem_judge` or `mem_compare`, creating rows in the relationship tables [cmd/engram/main.go:135-144]().
*   **Deferred Application**: Unresolved relation payloads referencing missing local observations are held in `sync_apply_deferred` [internal/store/store.go:103-113]().

Sources: [internal/store/store.go:103-113](), [internal/mcp/mcp.go:58-72](), [cmd/engram/main.go:135-144]()

---

## Technical Components

### Store Module (SQLite + FTS5)
The underlying persistence engine managing all SQLite operations, full-text indexing, WAL mode configuration, and migration pathways.
*   **Location**: `internal/store/store.go` [internal/store/store.go:1-6]().
*   **Engine**: Built using `modernc.org/sqlite` with robust busy timeout handling and query size limits [internal/store/store.go:36-52]().

Sources: [internal/store/store.go:1-52]()

### MCP Server
An implementation of the Model Context Protocol exposing persistent memory tools via standard I/O (stdio) transport.
*   **Location**: `internal/mcp/mcp.go` [internal/mcp/mcp.go:1-14]().
*   **Profiles**: Supports filtering tools into operational agent sets and administrative management sets [internal/mcp/mcp.go:7-14]().

Sources: [internal/mcp/mcp.go:1-14]()

### Cloud Sync (Mutation-Based)
A replication system maintaining an append-only journal of mutations pushed to or pulled from a PostgreSQL CloudStore instance.
*   **Implementation**: Managed via autosync routines and remote transport layers [cmd/engram/main.go:33-36]().

Sources: [cmd/engram/main.go:33-36]()

### Git Sync (Chunk-Based)
Collaboration sync utilizing compressed JSONL chunks stored within a `.engram/` directory, indexed via a lightweight `manifest.json` [internal/sync/sync.go:1-20]().
*   **Design**: Avoids merge conflicts by generating immutable, append-only chunk files [internal/sync/sync.go:6-9]().

Sources: [internal/sync/sync.go:1-20]()

### Terminal User Interface (TUI)
An interactive Bubbletea-based dashboard for browsing, searching, and curating memories directly from the terminal [cmd/engram/main.go:47-50]().
*   **Implementation**: Driven by the Elm Architecture pattern (Model/Update/View) [cmd/engram/main.go:115-117]().

Sources: [cmd/engram/main.go:47-50](), [cmd/engram/main.go:115-117]()

---

## Data Flow & Architecture Diagrams

### Diagram: Natural Language to Code Entities (Write Path)
This diagram illustrates how natural language agent intents translate into SQLite store operations and synchronization queues.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["\"Remember that we use JWT for auth\""] --> T1["mem_save(title, content, type)"]
    end

    subgraph "MCPEntrypoint [internal/mcp]"
        T1 --> H1["handleSave()"]
    end

    subgraph "PersistenceSpace [internal/store]"
        H1 --> S1["Store.AddObservation()"]
        S1 --> DB1[("SQLite: observations table")]
        S1 --> DB2[("SQLite: observations_fts table")]
        S1 --> MQ["Enqueue sync_mutations"]
    end
```
Sources: [internal/mcp/mcp.go:1-14](), [internal/store/store.go:1-6]()

### Diagram: Natural Language to Code Entities (Search and Sync Path)
This diagram maps search queries and synchronization triggers to internal package functions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL2["\"What did we decide about auth?\""] --> T2["mem_search(query)"]
    end

    subgraph "MCPEntrypoint [internal/mcp]"
        T2 --> H2["handleSearch()"]
    end

    subgraph "SyncSpace [internal/sync]"
        H2 --> S2["Store.Search()"]
        S2 --> FTS["FTS5 Ranked Retrieval"]
        FTS --> SM["sync.Manifest & Chunks"]
    end
```
Sources: [internal/store/store.go:1-6](), [internal/sync/sync.go:1-20]()

---

## Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FTS5** | SQLite Full-Text Search extension version 5 used for ranked queries. | [internal/store/store.go:3-5]() |
| **WAL** | Write-Ahead Logging mode enabling concurrent SQLite access. | [internal/store/store.go:1-6]() |
| **TEA** | The Elm Architecture (Model/Update/View) powering the Bubbletea TUI. | [cmd/engram/main.go:47-50]() |
| **Dedupe** | Content hashing strategy preventing duplicate observations. | [internal/store/store_test.go:35-36]() |
| **Compaction** | Context window reset where older LLM conversation turns are pruned. | [README.md:38-46]() |
| **Topic Upsert** | Updating or inserting an observation associated with a specific topic key. | [internal/mcp/mcp.go:75-75]() |
| **Mutation** | A discrete CRUD event logged in the synchronization journal. | [internal/sync/sync.go:102-110]() |
| **Daemon** | Background service process managed via `engram run -d` [cmd/engram/main.go:5-6](). | [cmd/engram/main.go:5-6]() |

Sources: [internal/store/store.go:1-6](), [cmd/engram/main.go:5-50](), [internal/sync/sync.go:102-110](), [README.md:38-46]()