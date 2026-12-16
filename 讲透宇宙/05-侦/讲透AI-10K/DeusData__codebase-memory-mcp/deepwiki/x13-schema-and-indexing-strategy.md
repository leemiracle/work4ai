<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Schema and Indexing Strategy · fetched 2026-11-19 -->

# Schema and Indexing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/sqlite_writer.c](internal/cbm/sqlite_writer.c)
- [internal/cbm/sqlite_writer.h](internal/cbm/sqlite_writer.h)
- [src/graph_buffer/graph_buffer.c](src/graph_buffer/graph_buffer.c)
- [src/graph_buffer/graph_buffer.h](src/graph_buffer/graph_buffer.h)
- [src/pipeline/pass_envscan.c](src/pipeline/pass_envscan.c)
- [src/pipeline/path_alias.c](src/pipeline/path_alias.c)
- [src/pipeline/path_alias.h](src/pipeline/path_alias.h)
- [tests/test_graph_buffer.c](tests/test_graph_buffer.c)
- [tests/test_path_alias.c](tests/test_path_alias.c)
- [tests/test_sqlite_writer.c](tests/test_sqlite_writer.c)
- [tests/test_store_bulk.c](tests/test_store_bulk.c)
- [tests/test_store_checkpoint.c](tests/test_store_checkpoint.c)
- [tests/test_store_edges.c](tests/test_store_edges.c)
- [tests/test_store_pragmas.c](tests/test_store_pragmas.c)

</details>



This document presents detailed technical insights into the persistent graph store schema and indexing strategies for the `codebase-memory-mcp` system. The SQLite database schema provided here defines tables, columns, generated fields, and indexes optimized to support fast queries on the code knowledge graph. Further, it covers pragmas, checkpointing practices, custom FTS5 tokenizer usage, generated columns, and fast bulk write paths that avoid SQL parsing overhead.

This is a foundational component underpinning sub-millisecond query latency and scalable indexing of large repositories. For query execution patterns and higher-level abstractions, see [Search and Graph Traversal]() and [Cypher Query Engine]().

---

## Database Schema Overview

The graph store uses a single SQLite database per installation, typically located in the user cache directory under `codebase-memory.db`. It holds all projects indexed by the system and their associated graph data.

### Schema Entity Relationship Diagram

```mermaid
erDiagram
    "projects" ||--o{ "file_hashes" : "tracks files"
    "projects" ||--o{ "nodes" : "contains"
    "projects" ||--o{ "edges" : "contains"
    "nodes" ||--o{ "edges" : "source_id"
    "nodes" ||--o{ "edges" : "target_id"
    "projects" ||--o{ "lsp_surfaces" : "contains"

    "projects" {
        TEXT name PK
        TEXT indexed_at
        TEXT root_path
    }

    "file_hashes" {
        TEXT project FK
        TEXT rel_path
        TEXT sha256
        INTEGER mtime_ns
        INTEGER size
    }

    "nodes" {
        INTEGER id PK
        TEXT project FK
        TEXT label
        TEXT name
        TEXT qualified_name
        TEXT file_path
        INTEGER start_line
        INTEGER end_line
        TEXT properties
    }

    "edges" {
        INTEGER id PK
        TEXT project FK
        INTEGER source_id FK
        INTEGER target_id FK
        TEXT type
        TEXT properties
        TEXT url_path_gen
    }

    "lsp_surfaces" {
        TEXT project FK
        TEXT rel_path PK
        TEXT surface_sha
        TEXT defs_json
        BLOB ref_bloom
        TEXT config_ctx
    }
```

The schema models:

- `projects`: Metadata about indexed repositories including unique project name, root path, and last indexed timestamp.
- `file_hashes`: Tracks file state (checksum, mod time, size) for incremental indexing.
- `nodes`: Graph nodes representing code entities, keyed by ID with project scoping.
- `edges`: Directed graph edges linking nodes, typed for relation semantics.
- `lsp_surfaces`: Language Server Protocol surfaces per file for incremental cross-file dependency resolution.

**Sources:** [src/store/store.c:217-264]()

---

## Tables and Column Details

### 1. `projects` Table

| Column      | Type | Constraints          | Purpose                                                   |
|-------------|------|----------------------|-----------------------------------------------------------|
| `name`      | TEXT | PRIMARY KEY          | Unique project identifier (repo name)                     |
| `indexed_at`| TEXT | NOT NULL             | ISO 8601 timestamp of last successful index run           |
| `root_path` | TEXT | NOT NULL             | Absolute filesystem path of the project root               |

The `projects` table acts as the root entity to which all nodes, edges, and other metadata are tied.

**Sources:** [src/store/store.c:217-222]()

---

### 2. `file_hashes` Table

| Column     | Type    | Constraints               | Purpose                                  |
|------------|---------|---------------------------|------------------------------------------|
| `project`  | TEXT    | FOREIGN KEY → projects(name) | Project scoping                         |
| `rel_path` | TEXT    | NOT NULL                  | File path relative to repository root   |
| `sha256`   | TEXT    | NOT NULL                  | SHA-256 content hash                     |
| `mtime_ns` | INTEGER | DEFAULT 0                 | Modification timestamp in nanoseconds   |
| `size`     | INTEGER | DEFAULT 0                 | File size                                |

Composite Primary Key: `(project, rel_path)` ensures unique file records per project for fast lookups in incremental indexing.

**Sources:** [src/store/store.c:223-231]()

---

### 3. `nodes` Table

| Column          | Type    | Constraints                           | Purpose                                             |
|-----------------|---------|-------------------------------------|-----------------------------------------------------|
| `id`            | INTEGER | PRIMARY KEY AUTOINCREMENT            | Unique stable node ID                               |
| `project`       | TEXT    | FOREIGN KEY → projects(name)          | Project scoping                                    |
| `label`         | TEXT    | NOT NULL                            | Node type (e.g., Function, Class, Module)          |
| `name`          | TEXT    | NOT NULL                            | Simple name of the entity                           |
| `qualified_name`| TEXT    | UNIQUE (composite with project)    | Fully qualified name (project-scoped uniqueness)   |
| `file_path`     | TEXT    | DEFAULT ''                         | Relative file path                                  |
| `start_line`    | INTEGER | DEFAULT 0                         | Source starting line                                |
| `end_line`      | INTEGER | DEFAULT 0                         | Source ending line                                  |
| `properties`    | TEXT    | DEFAULT '{}'                      | JSON-encoded extensible metadata                   |

The `(project, qualified_name)` unique index ensures no duplicate nodes within a project.

**Sources:** [src/store/store.c:242-252]()

---

### 4. `edges` Table

| Column         | Type    | Constraints                                  | Purpose                                                        |
|----------------|---------|----------------------------------------------|----------------------------------------------------------------|
| `id`           | INTEGER | PRIMARY KEY AUTOINCREMENT                      | Unique stable edge ID                                           |
| `project`      | TEXT    | FOREIGN KEY → projects(name)                    | Project scoping                                                |
| `source_id`    | INTEGER | FOREIGN KEY → nodes(id)                         | Source node of edge                                           |
| `target_id`    | INTEGER | FOREIGN KEY → nodes(id)                         | Target node of edge                                           |
| `type`         | TEXT    | NOT NULL                                     | Edge type (CALLS, IMPORTS, SEMANTICALLY_RELATED, etc.)        |
| `properties`   | TEXT    | DEFAULT '{}'                                | JSON-encoded edge metadata                                   |
| `url_path_gen` | TEXT    | GENERATED ALWAYS AS `json_extract(properties, '$.url_path')` STORED | Extracted URL path for HTTP call edges                         |

Unique constraint on `(source_id, target_id, type)` ensures one edge per relation type between two nodes.

**Sources:** [src/store/store.c:254-264](), [src/store/store.c:275-280]()

---

### 5. `lsp_surfaces` Table

| Column      | Type    | Constraints                   | Purpose                                                             |
|-------------|---------|-------------------------------|---------------------------------------------------------------------|
| `project`   | TEXT    | FOREIGN KEY → projects(name)   | Project scoping                                                    |
| `rel_path`  | TEXT    | PRIMARY KEY                   | File path relative to root                                        |
| `surface_sha`| TEXT   | NOT NULL                     | SHA256 hash of canonical LSP surface JSON                         |
| `defs_json` | TEXT    | NOT NULL                     | Canonical JSON array describing the LSP surface                   |
| `ref_bloom` | BLOB    |                              | Bloom filter for referenced symbols to speed dependency lookups  |
| `config_ctx`| TEXT    | NOT NULL                     | Hash of build config governing parsing (e.g. tsconfig.json)      |

This table helps track file-level APIs and dependencies for incremental indexing.

**Sources:** [src/store/store.c:233-240]()

---

## Indexing Strategy and Query Optimization

The schema carefully introduces indexes optimized for common query patterns, with idempotent `CREATE INDEX IF NOT EXISTS` calls during schema init.

### Key Indexes and Their Usage

| Index Name                       | Columns                        | Purpose                                            |
|---------------------------------|--------------------------------|----------------------------------------------------|
| `idx_nodes_label`                | `(project, label)`             | Fast filter by node type (e.g., all functions)     |
| `idx_nodes_name`                 | `(project, name)`              | Filter nodes by simple name                         |
| `idx_nodes_file`                 | `(project, file_path)`         | Lookup nodes by source file                         |
| `idx_edges_source`               | `(source_id, type)`            | Outbound edges traversal                            |
| `idx_edges_target`               | `(target_id, type)`            | Inbound edges traversal                             |
| `idx_edges_type`                 | `(project, type)`              | Filter all edges by type                            |
| `idx_edges_url_path`             | `(project, url_path_gen)`      | HTTP route matching queries                         |
| `idx_lsp_surfaces_project_rel_path` | `(project, rel_path)`        | Primary key for LSP surface lookup                  |
| `idx_lsp_surfaces_project`      | `(project)`                   | Query all LSP surfaces in a project                  |

These indexes support various MCP query patterns like structural search, BFS traversal, and route matching.

---

### Index and Query Pattern Mapping Diagram

```mermaid
graph LR
    subgraph "Query_Patterns"
        Q1["search_graph_by_label"]
        Q2["search_graph_by_name_pattern"]
        Q3["search_graph_by_file_path"]
        Q4["trace_call_path_outbound"]
        Q5["trace_call_path_inbound"]
        Q6["HTTP_route_matching"]
        Q7["FTS_search_nodes"]
        Q8["LSP_surface_lookup"]
        Q9["LSP_dependent_files"]
    end

    subgraph "Indexes"
        I1["idx_nodes_label"]
        I2["idx_nodes_name"]
        I3["idx_nodes_file"]
        I4["idx_edges_source"]
        I5["idx_edges_target"]
        I6["idx_edges_type"]
        I7["idx_edges_url_path"]
        I8["nodes_fts (FTS5)"]
        I9["idx_lsp_surfaces_project_rel_path"]
        I10["idx_lsp_surfaces_project"]
    end

    Q1 --> I1
    Q2 --> I2
    Q3 --> I3
    Q4 --> I4
    Q5 --> I5
    Q6 --> I7
    Q7 --> I8
    Q8 --> I9
    Q9 --> I10
```

**Sources:** [src/store/store.c:282-315]()

---

## Full-Text Search (FTS5) with `cbm_camel_split`

The `nodes_fts` virtual table implements full-text search over node fields. It uses `fts5` with a custom `cbm_camel_split` tokenizer designed for code identifiers, splitting camelCase and PascalCase names into separated tokens. This enables efficient partial matching on identifiers such as `HandleRequest` by indexing tokens `handle` and `request` separately.

```sql
CREATE VIRTUAL TABLE nodes_fts USING fts5(
    project,
    label,
    name,
    qualified_name,
    file_path,
    properties,
    content='nodes',
    content_rowid='id',
    tokenize='cbm_camel_split'
);
```

This FTS5 table is contentless for node fields but references `nodes` as its content table and uses the `id` column for rowids. The custom tokenizer is critical for semantic code search.

---

## Generated Columns

The `edges` table uses a **generated column**, `url_path_gen`, which extracts `$.url_path` from the JSON `properties` column:

```sql
url_path_gen TEXT GENERATED ALWAYS AS (json_extract(properties, '$.url_path')) STORED
```

This enables indexing and fast query predicates on the URL path for edges without storing redundant data.

---

## SQLite Pragmas and Store Configuration

Several pragmas and environment-controlled settings optimize the SQLite database for this application’s workload:

| Pragmas / Settings      | Value / Description                                      | Purpose                                                                    |
|------------------------|---------------------------------------------------------|----------------------------------------------------------------------------|
| `journal_mode`          | `WAL`                                                   | Write-Ahead Logging supports concurrent readers and writers               |
| `synchronous`           | `NORMAL`                                                | Syncs during checkpoint rather than every commit for performance          |
| `temp_store`            | `MEMORY`                                               | Use in-memory temp storage to boost query speed                           |
| `mmap_size`             | Default 64 MB (`CBM_SQLITE_MMAP_SIZE` env controls)    | Memory maps DB to improve read access speed                              |
| `journal_size_limit`    | 256 MiB                                                | Limits WAL file growth to avoid excessive disk consumption                |

The mapping size can be disabled or adjusted via the environment variable `CBM_SQLITE_MMAP_SIZE`. Setting this to `0` disables memory mapped I/O to avoid `SIGBUS` crashes on macOS when WAL files are truncated externally [tests/test_store_pragmas.c:19-44]().

---

## WAL Checkpointing with `SQLITE_CHECKPOINT_PASSIVE`

The system opts for `SQLITE_CHECKPOINT_PASSIVE` when checkpointing WAL files instead of the more aggressive `SQLITE_CHECKPOINT_TRUNCATE`. This avoids physically truncating the WAL and causing potential crashes or signal faults due to mmap usage by sibling processes on macOS and other platforms.

The WAL file size remains stable (though logically truncated), preventing `SIGBUS` errors while still reclaiming space effectively on subsequent writes.

**Checkpointing approach:**

- Checks WAL size vs. a starvation threshold (~1 GiB)
- Issues warnings if starvation threatens
- Uses passive checkpoint to mark WAL frames checkpointed without truncation

---

## In-Memory Graph Buffer and Bulk Write Path

During indexing, the system uses an **in-memory graph buffer** (`cbm_gbuf_t`) to hold all nodes and edges before flushing them to persistent storage. This buffer supports fast O(1) lookup by qualified name (`QN`) and edge deduplication by composite key.

### Key Features of `cbm_gbuf_t`

- Uses hash tables for `node_by_qn` (qualified name) and edge deduplication by `"srcID:tgtID:type"` key.
- Maintains secondary indexes for fast lookup by label and name.
- Holds nodes and edges as individually heap-allocated structs with stable pointers.
- Supports worker buffers for parallel extraction with shared atomic ID sources.
- Provides bulk merge operation merging worker buffers into the main buffer.
- Dumps data to disk using the direct SQLite page-writing path (below).

### `cbm_gbuf_node_t` and `cbm_gbuf_edge_t` Structures

```c
typedef struct {
    int64_t id;
    char *label;
    char *name;
    char *qualified_name;
    char *file_path;
    int start_line;
    int end_line;
    char *properties_json;
} cbm_gbuf_node_t;

typedef struct {
    int64_t id;
    int64_t source_id;
    int64_t target_id;
    char *type;
    char *properties_json;
} cbm_gbuf_edge_t;
```

Upserts by qualified name ensure unique nodes; edges deduplicate on `(source_id, target_id, type)` keys with property merges.

---

### Graph Buffer Data Flow and Dump to Disk

```mermaid
flowchart TD
  IndexingPipeline["Indexing Pipeline"]
  GBufMain["cbm_gbuf_t Main Buffer"]
  GBufWorker["cbm_gbuf_t Worker Buffer(s)"]
  Merge["cbm_gbuf_merge(dst, src)"]
  SQLiteWriter["sqlite_writer.c Bulk Writer"]
  SQLiteDB["SQLite DB (.db file)"]

  IndexingPipeline --> GBufWorker
  GBufWorker -- Parallel --> Merge
  Merge --> GBufMain
  GBufMain --> SQLiteWriter
  SQLiteWriter --> SQLiteDB
```

- Parallel indexing workers write to separate `cbm_gbuf_t` buffers with shared atomic ID generation.
- Worker buffers are merged into the main buffer via `cbm_gbuf_merge()`.
- Once all nodes and edges are collected, the main buffer dumps data in bulk using a direct SQLite page writer (`cbm_write_db`) that constructs the file with no SQL parsing or inserts.
- The SQLite writer creates B-tree pages directly, carefully encoding varints, skipping reserved pages, and sorting records in parallel for nodes and edges using dedicated threads [internal/cbm/sqlite_writer.c]().

**Sources:** [src/graph_buffer/graph_buffer.c:1-179](), [src/graph_buffer/graph_buffer.h:15-153](), [internal/cbm/sqlite_writer.c:1-224]().

---

## Bulk Write Paths and Crash Safety

The bulk write path avoids SQL insert overhead by directly writing the SQLite file pages. It allows:

- Incremental appending of node batches with associated heavy properties.
- Finalization step that writes edges, indexes, metadata, and `sqlite_master`.
- Preserves WAL journal mode during bulk operations to guarantee crash resilience.
- Supports recovery after crashes with uncommitted bulk writes discarded but completed data intact. 

The system also exposes `cbm_store_begin_bulk()` and `cbm_store_end_bulk()` to bracket bulk writes without switching journal modes from WAL, avoiding corruption risks.

### WAL Journal Mode Invariance Tests

Ensures `journal_mode` remains `wal` during and after bulk writes to maintain database recoverability in case of crashes.

### Crash Recovery Tests

Fork-based tests simulate crashes mid-bulk write and verify the database opens cleanly afterwards with only committed data visible.

**Sources:** [tests/test_store_bulk.c:60-178](), [tests/test_store_pragmas.c:5-60](), [tests/test_store_checkpoint.c:2-183]()

---

## Pragma Configuration Summary

| PRAGMA           | Value | Notes                                            |
|------------------|-------|--------------------------------------------------|
| `journal_mode`   | `WAL` | Enables concurrent reading and crash-safe writes |
| `synchronous`    | `NORMAL` | Sync on checkpoint only                             |
| `temp_store`     | `MEMORY` | Fast temp storage for intermediate queries          |
| `mmap_size`      | User-controllable (default 64MB) | Memory map DB file to speed reads                  |
| `journal_size_limit` | 256MB | Limits WAL size to avoid disk bloat and WAL starvation |

Checkpointing uses passive mode to avoid truncation-induced crashes on macOS due to memory mapping.

**Sources:** [src/store/store.c:302-312](), [tests/test_store_pragmas.c]().

---

# Bridging Natural Language to Code Entity Space

```mermaid
graph TD
  NL["Natural Language Space"]
  MCP_SRV["cbm_mcp_server_t"]
  PIPELINE["Indexing Pipeline"]
  GBUF["cbm_gbuf_t"]
  STORE["cbm_store_t SQLite Store"]
  WRITER["sqlite_writer (cbm_write_db)"]
  SQL_DB["SQLite Database File"]

  NL -->|queries via JSON-RPC| MCP_SRV
  MCP_SRV -->|starts indexing| PIPELINE
  PIPELINE -->|buffers nodes/edges| GBUF
  GBUF -->|bulk dump| WRITER
  WRITER -->|writes pages| SQL_DB
  SQL_DB -->|optimized by| STORE
```

This diagram shows the flow starting from natural language or client MCP queries flowing through the MCP server (`cbm_mcp_server_t`), interacting with the indexing pipeline, which produces an in-memory graph buffer (`cbm_gbuf_t`). This buffer dumps data via the SQLite writer (`sqlite_writer.c`) directly into the persistent SQLite database file, abstracted by the `cbm_store_t`.

---

```mermaid
graph TD
  Nodes["nodes table"] -->|indexed by| idx_nodes_label["idx_nodes_label (project,label)"]
  Nodes -->|indexed by| idx_nodes_name["idx_nodes_name (project,name)"]
  Nodes -->|indexed by| idx_nodes_file["idx_nodes_file (project,file_path)"]
  Edges["edges table"] -->|indexed by| idx_edges_source["idx_edges_source (source_id,type)"]
  Edges -->|indexed by| idx_edges_target["idx_edges_target (target_id,type)"]
  Edges -->|indexed by| idx_edges_type["idx_edges_type (project,type)"]
  Edges -->|indexed by| idx_edges_url_path["idx_edges_url_path (project,url_path_gen)"]
  Nodes --> nodes_fts["nodes_fts FTS5 table"] --> cbm_camel_split["cbm_camel_split tokenizer"]
  LSP["lsp_surfaces table"] -->|indexed by| idx_lsp_project_rel["idx_lsp_surfaces_project_rel_path (project,rel_path)"]
  LSP -->|indexed by| idx_lsp_project["idx_lsp_surfaces_project (project)"]
```

This diagram maps core schema tables to their indexes and illustrates the special FTS5 full-text index on nodes, tokenized by the custom `cbm_camel_split` function, critical for efficient code entity name searches.

---

# Summary

- The database schema models projects, files, nodes, edges, and language server surfaces.
- Built-in indexes map closely to common query filters and traversal patterns.
- Full-text search employs a custom camel case splitter tokenizer for identifiers.
- Generated columns extract commonly queried JSON fields for indexing.
- Pragmas configure SQLite for WAL mode, mapping, and checkpointing resilience.
- The in-memory buffer (`cbm_gbuf_t`) provides fast transient storage with node dedup and edge dedup before dumping.
- The direct SQLite page writer constructs the `.db` file efficiently and crash-safely.
- Bulk write APIs preserve WAL mode and support crash recovery in case of indexer interruptions.

This detailed architecture enables high-throughput indexing and sub-millisecond structural queries required by the MCP server and client agents.

---

**Sources:**  
[src/store/store.c:217-315](), [src/graph_buffer/graph_buffer.c:1-179](), [src/graph_buffer/graph_buffer.h:15-153](), [internal/cbm/sqlite_writer.c:1-224](), [tests/test_store_pragmas.c:5-60](), [tests/test_store_bulk.c:60-178](), [tests/test_store_checkpoint.c:2-183]()

---

