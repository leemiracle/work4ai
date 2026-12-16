<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 5 Persistence Layer · fetched 2026-11-13 -->

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [src/everos/config/__init__.py](src/everos/config/__init__.py)
- [src/everos/core/persistence/lancedb/base.py](src/everos/core/persistence/lancedb/base.py)
- [src/everos/core/persistence/locking.py](src/everos/core/persistence/locking.py)
- [tests/integration/test_cascade_scenarios.py](tests/integration/test_cascade_scenarios.py)

</details>



The EverOS persistence layer employs a "Three-Database" strategy to manage the diverse storage requirements of a high-performance memory system. This architecture separates concerns between human-readable document storage, system state management, and high-performance vector and full-text retrieval indices.

For a comprehensive overview of how memories flow through this stack, see [docs/how-memory-works.md:24-34]().

## Three-Database Persistence Strategy

EverOS utilizes three distinct storage backends, each optimized for specific memory retrieval and state management patterns. Unlike traditional databases, EverOS treats the local filesystem as the authoritative source of truth [docs/storage_layout.md:6-7]().

| Layer | Backed by | Holds | Rebuildable? |
| :--- | :--- | :--- | :--- |
| **Markdown + YAML** | plain `.md` files | Primary source of truth. Human-readable, portable, and git-friendly. | — (it *is* the truth) |
| **SQLite** (`aiosqlite`) | `.index/sqlite/*.db` | System state, audit log, cascade queue, boundary buffer, and OME state [docs/storage_layout.md:46-51](). | ✅ from markdown |
| **Derived Index** | `.index/lancedb/` or Milvus | Vector embeddings, BM25 tokens, and scalar columns for retrieval [docs/storage_layout.md:33-33](). | ✅ from markdown |

**Key architectural guarantee**: The Markdown write is strongly consistent. SQLite and the derived vector/FTS indices are eventually consistent via the cascade daemon. Deleting the entire `.index/` directory results in zero data loss, as all indices can be fully rebuilt from the `.md` tree [docs/how-memory-works.md:35-39]().

Sources: [docs/storage_layout.md:26-34](), [docs/how-memory-works.md:24-40]()

## On-Disk Storage Layout and Concurrency

The default memory root is `~/.everos/` (configurable via `EVEROS_ROOT` or `--root`). Memory is strictly partitioned by `<app_id>/<project_id>` to ensure clean multi-tenant isolation at the directory level before reaching user or agent namespaces [docs/how-memory-works.md:43-52](). 

Process-wide exclusive access to the memory root is governed by POSIX advisory locking via `fcntl.flock` in `memory_root_lock`, ensuring safe coordination across concurrent local processes [src/everos/core/persistence/locking.py:1-20]().

Sources: [docs/how-memory-works.md:43-85](), [src/everos/core/persistence/locking.py:1-96]()

## Persistence Architecture Mapping

The following diagram bridges the natural language concepts of the persistence layer to the specific code entities and infrastructure assets.

"Persistence Architecture Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [A_Truth]["MarkdownTruth"]
        [B_State]["SystemState"]
        [C_Index]["SearchIndex"]
    end

    subgraph "CodeEntitySpace"
        [A1_Writer]["MarkdownWriter"]
        [B1_Sqlite]["SqliteManager"]
        [C1_Lance]["LancedbManager"]
    end

    subgraph "InfrastructureLayer"
        [MDT_Files]["MarkdownFilesAndFrontmatter"]
        [SQL_DB][("SQLiteSystemDb")]
        [LDB_DB][("LanceDBTables")]
    end

    [A_Truth] --- [A1_Writer]
    [B_State] --- [B1_Sqlite]
    [C_Index] --- [C1_Lance]

    [A1_Writer] --> [MDT_Files]
    [B1_Sqlite] --> [SQL_DB]
    [C1_Lance] --> [LDB_DB]
```
Sources: [docs/storage_layout.md:46-57](), [src/everos/core/persistence/locking.py:1-20]()

## Storage Directory Hierarchy

The physical layout organizes user-editable truth separately from system-managed derived state.

"Storage Directory Hierarchy"
```mermaid
graph TD
    [root]["MemoryRootDirectory"]
    [root] --> [app]["AppAndProjectScope"]
    
    subgraph "SourceOfTruth"
        [app] --> [users]["UsersAndUserId"]
        [app] --> [agents]["AgentsAndAgentId"]
        [app] --> [knowledge]["KnowledgeBase"]
        [users] --> [u_md]["UserProfileMarkdown"]
        [users] --> [u_ep]["EpisodesDailyLogs"]
        [agents] --> [a_sk]["AgentSkills"]
        [knowledge] --> [k_cat]["CategoryDirectory"]
        [k_cat] --> [k_doc]["DocumentDirectory"]
        [k_doc] --> [k_idx]["IndexMarkdown"]
    end

    subgraph "SystemManaged"
        [root] --> [index_dir]["IndexDirectory"]
        [index_dir] --> [sqlite_dir]["SqliteSystemDb"]
        [index_dir] --> [lancedb_dir]["LanceDbTables"]
        [root] --> [tmp_dir]["TempStagingDirectory"]
    end
```
Sources: [docs/how-memory-works.md:53-85]()

## Child Pages

For detailed technical specifications, implementation details, and backend internals, refer to the child pages:

- [Markdown Storage: Writers, Readers, and File Layout](#5.1) — Detailed Markdown persistence adapter: file naming conventions, YAML frontmatter, path-traversal hardening, and daily-log append vs single-file rewrite patterns.
- [SQLite State and Queue Repositories](#5.2) — Implementation of `sqlite_manager`, the `md_change_state` cascade queue, LSN tracking, and core state repositories.
- [Derived Index Backends: LanceDB and Milvus](#5.3) — Pluggable derived-index port covering the embedded LanceDB backend and remote Milvus/Zilliz backend, shared predicate compilation, and collection management.
- [Configuration and Settings](#5.4) — The configuration layer: `Settings` schema, environment variable overrides (`EVEROS_*`), `ObservabilitySettings`, and prompt slot overlays.

Sources: [docs/storage_layout.md:1-169](), [src/everos/config/__init__.py:1-44]()

---

