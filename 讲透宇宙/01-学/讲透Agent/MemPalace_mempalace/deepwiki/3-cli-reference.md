<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 3 CLI Reference · fetched 2026-11-13 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/__init__.py](mempalace/cli/__init__.py)
- [mempalace/cli/_common.py](mempalace/cli/_common.py)
- [mempalace/cli/cmd_rooms.py](mempalace/cli/cmd_rooms.py)
- [mempalace/entity_detector.py](mempalace/entity_detector.py)
- [mempalace/migrate.py](mempalace/migrate.py)
- [mempalace/project_config.py](mempalace/project_config.py)
- [mempalace/project_scanner.py](mempalace/project_scanner.py)
- [mempalace/repair.py](mempalace/repair.py)
- [mempalace/room_detector_local.py](mempalace/room_detector_local.py)
- [tests/test_backups.py](tests/test_backups.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_entity_detector.py](tests/test_entity_detector.py)
- [tests/test_migrate.py](tests/test_migrate.py)
- [tests/test_palace.py](tests/test_palace.py)
- [tests/test_project_scanner.py](tests/test_project_scanner.py)
- [tests/test_repair.py](tests/test_repair.py)
- [tests/test_room_detector_local.py](tests/test_room_detector_local.py)
- [tests/test_rooms.py](tests/test_rooms.py)
- [tests/test_rooms_pending_snapshot_contract.py](tests/test_rooms_pending_snapshot_contract.py)

</details>



The `mempalace` command-line interface is the primary entry point for managing your local memory palace. It serves as an orchestrator that coordinates data ingestion (mining), semantic retrieval, and database health. The CLI is designed to work without external API keys, utilizing local resources for both vector storage and knowledge graph management.

For details on package structure (`parser.py`, `cmd_*` modules), command dispatching, and environment sanitation, see `tests/test_cli.py` [tests/test_cli.py:41-95]().

### Command Overview

The CLI follows a standard sub-command pattern: `mempalace <command> [options]`.

| Command | Purpose | Primary Module |
| :--- | :--- | :--- |
| `init` | Scans directory for entities and sets up room taxonomy. | `entity_detector.py`, `room_detector_local.py` |
| `mine` | Ingests project files, conversations, or binary documents. | `miner.py`, `convo_miner.py`, `general_extractor.py` |
| `search` | Performs semantic search across wings and rooms. | `searcher.py` |
| `wake-up` | Generates a "context injection" string for AI session starts. | `layers.py` |
| `status` | Displays palace statistics and ingestion history. | `miner.py` |
| `repair` | Rebuilds the HNSW vector index and prunes corrupt IDs. | `repair.py` |
| `split` | Splits concatenated mega-files into per-session files. | `split_mega_files.py` |
| `mcp` | Displays the setup command for the MCP server. | `mcp_server.py` |
| `logstream` | Coordination layer for multi-agent event tailing (RFC 003). | `logstream.py` |

**Sources:** [tests/test_cli.py:18-32](), [mempalace/repair.py:11-25]()

---

### Orchestration Architecture & Code Space Mapping

The CLI acts as the bridge between the user's "Natural Language Space" (queries and files) and the "Code Entity Space" (vector collections and relational triples).

**CLI to Engine Mapping (Natural Language Space to Code Entity Space)**
```mermaid
graph TD
    User["User Natural Language Query / Files"] -- "mempalace mine" --> CLI_Mine["mempalace.cli:cmd_mine"]
    User -- "mempalace search" --> CLI_Search["mempalace.cli:cmd_search"]
    User -- "mempalace repair" --> CLI_Repair["mempalace.cli:cmd_repair"]
    
    CLI_Mine -- "invokes" --> Miner["mempalace.miner:mine"]
    CLI_Search -- "invokes" --> Searcher["mempalace.searcher:search"]
    CLI_Repair -- "invokes" --> Repair["mempalace.repair:rebuild_from_sqlite"]
    
    Miner -- "upserts into" --> Chroma["ChromaBackend / ChromaCollection"]
    Miner -- "adds triples to" --> KG["mempalace.knowledge_graph:KnowledgeGraph"]
    
    Searcher -- "queries" --> Chroma
    Searcher -- "applies filters" --> Metadata["Metadata (wing, room)"]

    Repair -- "reads ground truth" --> SQLite["chroma.sqlite3"]
    Repair -- "rebuilds index" --> Chroma
```
**Sources:** [tests/test_cli.py:100-170](), [mempalace/repair.py:14-18](), [mempalace/repair.py:53-60]()

---

### Core Operations

#### Data Ingestion: Mining
The `mine` command is the workhorse for populating the palace. It supports project source mining via `miner.py` [tests/test_cli.py:25-25](), conversation transcription via `convo_miner.py`, and general extractions. Entity and room detection during initialization rely on `entity_detector.py` [mempalace/entity_detector.py:1-31]() and `room_detector_local.py` [mempalace/room_detector_local.py:1-10](), while codebases and repositories are scanned via `project_scanner.py` [mempalace/project_scanner.py:1-16]().

For details on file discovery, gitignore rules, chunking, locking, and idempotency, see [Data Ingestion: Mining Projects & Conversations](#3.1).

#### Search & Memory Retrieval
The `search` command allows for high-precision retrieval by leveraging the Palace hierarchy, supporting wing/room filters and date windows (`since`, `before`) [tests/test_cli.py:147-170](). The `wake-up` command queries the memory stack to inject context.

For details on the searcher package, closet boosting, the 4-layer Memory Stack (`layers.py`), and hybrid BM25+vector ranking, see [Search & Memory Retrieval](#3.2).

#### Database Maintenance
Because MemPalace relies on local storage (ChromaDB and SQLite), it includes robust utilities to handle data corruption, version migration, and performance bloat:
*   **Repair:** Scans for corrupt IDs and rebuilds HNSW indices from `chroma.sqlite3` [mempalace/repair.py:11-18]().
*   **Migrate:** Recovers palaces created with different ChromaDB versions [mempalace/migrate.py:3-13]().
*   **Dedup & Sync:** Cleans duplicate drawers and synchronizes with gitignore state.

For details on repair, dedup, sync, migrate, audit, and backup commands, see [Database Maintenance: Dedup, Repair, Sync & Migration](#3.3).

---

### Execution Flow: Initialization to Search

The following diagram illustrates the lifecycle coordination across CLI modules.

**Palace Lifecycle Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant C as mempalace.cli
    participant ED as mempalace.entity_detector
    participant M as mempalace.miner
    participant S as mempalace.searcher
    participant R as mempalace.repair

    U->>C: mempalace init
    C->>ED: detect_entities() / scan()
    ED-->>C: Entity Candidates & Taxonomy
    Note over C: Sets up Wing/Room structure

    U->>C: mempalace mine
    C->>M: mine(project_dir)
    M->>M: check idempotency & file locks
    Note over M: Ingests into vector & KG storage

    U->>C: mempalace search "query"
    C->>S: search(query, wing, room, since)
    S-->>U: Ranked Memory Drawers

    U->>C: mempalace repair
    C->>R: rebuild_from_sqlite()
    Note over R: Rebuilds HNSW index from chroma.sqlite3
```
**Sources:** [tests/test_cli.py:20-32](), [mempalace/repair.py:11-18](), [mempalace/entity_detector.py:26-31]()

---

