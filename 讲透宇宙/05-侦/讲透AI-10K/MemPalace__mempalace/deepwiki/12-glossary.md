<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.dsh-plugin/package.json](.dsh-plugin/package.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md)
- [integrations/shared/coordination-protocol.md](integrations/shared/coordination-protocol.md)
- [mempalace/config.py](mempalace/config.py)
- [mempalace/hallways.py](mempalace/hallways.py)
- [mempalace/instructions/shared_brain_rules.md](mempalace/instructions/shared_brain_rules.md)
- [mempalace/mcp_server/schemas.py](mempalace/mcp_server/schemas.py)
- [mempalace/palace_graph.py](mempalace/palace_graph.py)
- [mempalace/version.py](mempalace/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_hallways.py](tests/test_hallways.py)
- [tests/test_hallways_pagination.py](tests/test_hallways_pagination.py)
- [tests/test_hallways_palace_scoped.py](tests/test_hallways_palace_scoped.py)
- [tests/test_hallways_store.py](tests/test_hallways_store.py)
- [tests/test_mcp_hallways_paging.py](tests/test_mcp_hallways_paging.py)
- [tests/test_mcp_logstream.py](tests/test_mcp_logstream.py)
- [tests/test_palace_graph_tunnels.py](tests/test_palace_graph_tunnels.py)
- [uv.lock](uv.lock)
- [website/concepts/agent-logstream.md](website/concepts/agent-logstream.md)
- [website/guide/shared-brain.md](website/guide/shared-brain.md)
- [website/reference/cli.md](website/reference/cli.md)
- [website/reference/mcp-tools.md](website/reference/mcp-tools.md)

</details>



This page defines the technical terms, jargon, and domain concepts used within the MemPalace codebase. MemPalace uses a "Palace" metaphor to organize AI memory into a structured, navigable hierarchy rather than a flat search index.

## Core Concepts & Metaphors

### Palace
The top-level directory containing all persistent memory state. It includes the vector store (defaulting to ChromaDB), the SQLite knowledge graph (`knowledge_graph.sqlite3`), and the metadata registry (`.mempalace/`).
*   **Default Path:** `~/.mempalace/palace` [mempalace/config.py:284-288]()
*   **Code Entity:** `MempalaceConfig.palace_path` [mempalace/config.py:284-288]()

### Wing
The first level of the palace hierarchy. Wings categorize memory by broad context, such as a specific project (e.g., `wing_code`) or a user profile. Wing names are normalized to slugs (lowercase, underscores) to ensure consistency across different OS environments.
*   **Normalization:** Lowercases, converts spaces and hyphens to underscores, collapses dots and trims edge separators via `normalize_wing_name` [mempalace/config.py:51-66]().
*   **Code Entity:** `wing` parameter in `mine()` [mempalace/miner.py:270]() and `search_memories()` [mempalace/searcher.py:241]().

### Room
The second level of the hierarchy, representing specific topics or directories within a Wing. Files and conversation chunks are routed to rooms based on path matching or content heuristics.
*   **Detection:** Handled by room detection routines using keyword scoring and path analysis [mempalace/miner.py:349-389]().
*   **Code Entity:** `room` metadata field in collections [mempalace/miner.py:536]().

### Drawer
The fundamental unit of storage in the vector database. A drawer represents a single verbatim chunk of text (typically 800 characters) along with its metadata (wing, room, source file, chunk index).
*   **Storage:** Stored in the `mempalace_drawers` collection [mempalace/palace.py:35]().
*   **Code Entity:** `upsert_drawer_batch` [mempalace/miner.py:521-551]().

### Closet
A specialized collection (`mempalace_closets`) used for high-level indexing and AAAK dialect storage. Closets act as a "ranking signal" that boosts the relevance of specific drawers during hybrid search.
*   **Code Entity:** `get_closets_collection` [mempalace/palace.py:34]().
*   **Search Integration:** Closet-derived drawer ID extraction [mempalace/searcher.py:179-190]().

### Hallway & Tunnel
Navigational structures constructed from drawer metadata. Hallways represent common thematic corridors, while tunnels link disparate wings via shared rooms or entities.
*   **Code Entity:** `palace_graph.py` and `hallways.py` [mempalace/palace_graph.py:1-16]().

Sources: [mempalace/config.py:51-66](), [mempalace/miner.py:270](), [mempalace/palace.py:34-35](), [mempalace/palace_graph.py:1-16]()

---

## Technical Components & Jargon

### AAAK (Abbreviation/Acronym/Asynchronous/K-structure)
A compression dialect used in the L1 memory layer. It packs entities, topics, and emotional context into dense, token-efficient strings (e.g., "Zettel" format).
*   **Code Entity:** `Dialect` class [mempalace/dialect.py:10]().
*   **Key Functions:** `compress()`, `encode_zettel()` [mempalace/dialect.py:116-140]().

### Knowledge Graph (KG)
A temporal entity-relationship graph stored in SQLite. It tracks facts about entities using triples (subject, predicate, object) with temporal validity windows.
*   **Storage:** `knowledge_graph.sqlite3` [mempalace/knowledge_graph.py:103]().
*   **Code Entity:** `KnowledgeGraph` class [mempalace/knowledge_graph.py:129]().

### L0–L7 Memory Stack
The multi-layered memory hierarchy ranging from raw verbatim chunks (L0) through compressed Zettel representations, closets, hallways, and deep relational knowledge graphs (L7).
*   **Code Entity:** `layers.py` [mempalace/layers.py:1-30]().

### Logstream & Artifacts
An append-only event layer for multi-agent coordination, stored in `logstream.sqlite3`. It facilitates task packets, handoffs, and artifact submission between agents.
*   **Code Entity:** `Logstream` event store [mempalace/mcp_server.py:104]().

### Harness & PalaceRef
Client harnesses (Claude Code, Codex CLI, Cursor, Antigravity) that integrate MemPalace via MCP or hooks. `PalaceRef` handles isolated palace directory references.
*   **Code Entity:** `PalaceRef` configuration and harness dispatch modules.

### HNSW Flush-Lag & Quarantine
Measures handling ChromaDB index consistency. HNSW flush-lag monitors segment compaction state, and quarantine isolates corrupt index segments to prevent process crashes.
*   **Code Entity:** `quarantine_stale_hnsw` [mempalace/backends/chroma.py:30]().

### Sentinel & Write Routing
Mechanisms ensuring safe concurrent access. Sentinels and write routing policies (`direct`, `prefer`, `require`) manage daemon coordination and lease management.
*   **Code Entity:** `cli_write_routing` [mempalace/write_routing.py:1-40]().

### Hub & Daemon
Long-running services providing multi-agent coordination, append-only logstream synchronization, and HTTP transport serving.
*   **Code Entity:** `daemon.py` and service routing modules.

### Mine Lock
A file-based locking mechanism preventing concurrent write collisions during intensive project mining or checkpoint operations.
*   **Code Entity:** `mine_lock` [mempalace/palace.py:40]().

### RFC 001 / 002 / 003 / 004
Design documents defining core protocols: RFC 001 (Palace core architecture), RFC 002 (Source adapter plugin framework), RFC 003 (Write routing & hubs), and RFC 004 (Temporal knowledge graph schema).
*   **Code Entity:** Located under `docs/` and referenced across migration and ingestion modules.

Sources: [mempalace/dialect.py:10-140](), [mempalace/knowledge_graph.py:103-129](), [mempalace/backends/chroma.py:30](), [mempalace/write_routing.py:1-40](), [mempalace/palace.py:40]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Mining Pipeline
This diagram bridges the conceptual "Mining" process to the specific Python classes and functions responsible for data ingestion.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["\"Mine my project files\""]
        B["\"Ingest my chat history\""]
    end

    subgraph "Code Entity Space"
        A --> CMDR_M["mempalace mine (CLI)"]
        B --> CMDR_C["mempalace mine --mode convos"]
        
        CMDR_M --> MINER_PY["mempalace/miner.py: mine()"]
        CMDR_C --> CONVO_PY["mempalace/convo_miner.py: mine_convos()"]
        
        MINER_PY --> READ_F["_read_text_no_follow()"]
        CONVO_PY --> NORM_C["normalize_conversations()"]
        
        MINER_PY --> CHUNK_V["DEFAULT_CHUNK_SIZE: 800"]
        CONVO_PY --> EXCH_F["file_conversation_exchange()"]
    end
    
    subgraph "Storage Entities"
        CHUNK_V --> CHROMA["ChromaCollection: \"mempalace_drawers\""]
        EXCH_F --> CHROMA
    end
```
Sources: [mempalace/miner.py:61-99](), [mempalace/miner.py:190-193](), [mempalace/miner.py:270](), [mempalace/convo_miner.py:31](), [mempalace/convo_miner.py:69-101]()

### Natural Language to Code Entity Mapping: Retrieval & Search
This diagram shows how a user's semantic search query is processed through sanitization and retrieval layers.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Q["\"What did we decide about the API?\""]
    end

    subgraph "Code Entity Space"
        Q --> MCP["mempalace_search (MCP Tool)"]
        MCP --> SAN["sanitize_query()"]
        
        subgraph "mempalace/query_sanitizer.py"
            SAN --> P1["passthrough"]
            SAN --> P2["question_extraction"]
        end
        
        SAN --> SRCH["search_memories()"]
        SRCH --> DIST["_distance_to_similarity()"]
        SRCH --> WIN["filed_at_in_window()"]
    end

    subgraph "Data Storage"
        SRCH --> DB[("chroma.sqlite3")]
    end
```
Sources: [mempalace/mcp_server.py:84-88](), [mempalace/searcher.py:84-88](), [mempalace/date_window.py:82](), [mempalace/query_sanitizer.py:83]()

---

## Glossary Reference Table

| Term | Definition | Relevant File/Class |
| :--- | :--- | :--- |
| **Embedder Identity** | A contract ensuring the embedding model used for search matches storage. | `_enforce_embedder_identity` [mempalace/palace.py:101-201]() |
| **HNSW Ratio** | Size ratio between index files used to detect corruption. | `_hnsw_link_to_data_ratio` [mempalace/backends/chroma.py:58-83]() |
| **Normalize Version** | Schema version for drawer text; triggers re-mining if cleaning logic changes. | `NORMALIZE_VERSION` [mempalace/palace.py:75]() |
| **O_NONBLOCK Ingest** | Safety mechanism preventing `mine` from hanging on named pipes. | `_read_text_no_follow` [mempalace/miner.py:78-92]() |
| **Quarantine** | Isolating a corrupt HNSW segment to prevent crashes. | `quarantine_stale_hnsw` [mempalace/backends/chroma.py:30]() |
| **Stdio Protection** | Redirection of `stdout` to `stderr` to protect the JSON-RPC stream. | `_REAL_STDOUT` [mempalace/mcp_server.py:27-45]() |
| **Temporal Validity** | Time window (`valid_from` to `valid_to`) for KG facts. | `sanitize_iso_temporal` [mempalace/config.py:162-196]() |
| **Mine Lock** | File-based lock preventing concurrent write collisions. | `mine_lock` [mempalace/palace.py:40]() |

Sources: [mempalace/palace.py:75-201](), [mempalace/miner.py:61-92](), [mempalace/backends/chroma.py:30-83](), [mempalace/mcp_server.py:27-45](), [mempalace/config.py:162-196]()