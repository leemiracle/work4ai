<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Memory Management and Optimization · fetched 2026-11-19 -->

# Memory Management and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_memwaste.yml](.github/workflows/_memwaste.yml)
- [.gitleaksignore](.gitleaksignore)
- [internal/cbm/result_spill.c](internal/cbm/result_spill.c)
- [internal/cbm/result_spill.h](internal/cbm/result_spill.h)
- [internal/cbm/sqlite_writer.c](internal/cbm/sqlite_writer.c)
- [internal/cbm/sqlite_writer.h](internal/cbm/sqlite_writer.h)
- [internal/cbm/vendored/zstd/zstd.c](internal/cbm/vendored/zstd/zstd.c)
- [internal/cbm/vendored/zstd/zstd.h](internal/cbm/vendored/zstd/zstd.h)
- [internal/cbm/vendored/zstd/zstd_errors.h](internal/cbm/vendored/zstd/zstd_errors.h)
- [internal/cbm/zstd_store.c](internal/cbm/zstd_store.c)
- [internal/cbm/zstd_store.h](internal/cbm/zstd_store.h)
- [scripts/lint-memory-core.py](scripts/lint-memory-core.py)
- [scripts/memlab-report.py](scripts/memlab-report.py)
- [scripts/memory-core-baseline.txt](scripts/memory-core-baseline.txt)
- [src/foundation/arena.c](src/foundation/arena.c)
- [src/foundation/diagnostics.c](src/foundation/diagnostics.c)
- [src/foundation/mem.c](src/foundation/mem.c)
- [src/foundation/mem.h](src/foundation/mem.h)
- [src/foundation/mem_core.c](src/foundation/mem_core.c)
- [src/foundation/mem_core.h](src/foundation/mem_core.h)
- [src/foundation/mem_events.c](src/foundation/mem_events.c)
- [src/foundation/mem_events.h](src/foundation/mem_events.h)
- [src/foundation/mem_override_darwin.c](src/foundation/mem_override_darwin.c)
- [src/foundation/mem_override_libc.c](src/foundation/mem_override_libc.c)
- [src/foundation/mem_override_posix.c](src/foundation/mem_override_posix.c)
- [src/foundation/mem_override_win.c](src/foundation/mem_override_win.c)
- [src/foundation/platform.c](src/foundation/platform.c)
- [src/foundation/platform.h](src/foundation/platform.h)
- [src/foundation/system_info.c](src/foundation/system_info.c)
- [src/graph_buffer/graph_buffer.c](src/graph_buffer/graph_buffer.c)
- [src/graph_buffer/graph_buffer.h](src/graph_buffer/graph_buffer.h)
- [src/pipeline/artifact.c](src/pipeline/artifact.c)
- [src/pipeline/artifact.h](src/pipeline/artifact.h)
- [tests/test_artifact.c](tests/test_artifact.c)
- [tests/test_graph_buffer.c](tests/test_graph_buffer.c)
- [tests/test_mem.c](tests/test_mem.c)
- [tests/test_mem_events.c](tests/test_mem_events.c)
- [tests/test_sqlite_writer.c](tests/test_sqlite_writer.c)
- [tests/test_store_edges.c](tests/test_store_edges.c)

</details>



This document details the memory management and optimization strategies implemented in the **codebase-memory-mcp** indexing pipeline. It covers memory budgeting based on actual process RSS, the integration and tuning of `mimalloc` as the system allocator with global overrides, in-memory arena/slab allocators, result spilling to disk, the in-memory `GraphBuffer` structure and its `sqlite_writer` persistence, artifact compression using LZ4 and Zstd, and periodic diagnostics collection.

---

## Overview

The indexing pipeline must process very large codebases efficiently, managing memory to avoid excessive resource usage or crashes. Key strategies and components include:

- **Memory Budgets**: The system calculates a process memory budget, primarily based on a fraction of total RAM (e.g., 25% for 16 GB hosts, scaling upward). This budget is enforced by monitoring actual Resident Set Size (RSS) via `mimalloc` and OS fallbacks. [src/foundation/mem.c:4-130](), [src/foundation/mem.h:14-27]()

- **mimalloc Tuning and Overrides**: The global allocator is replaced with `mimalloc` in production builds (except on macOS where it is disabled), tuned for lazy arena commits on Linux, and wrapped on Windows to safely intercept system CRT allocations. [src/foundation/mem.c:50-80](), [src/foundation/mem_override_win.c:40-80]()

- **Arena and Slab Allocator Integration**: The system uses arena allocators and slab allocators for efficient allocations of medium-size objects, reducing fragmentation and overhead. These are layered on top of `mimalloc`. [tests/test_mem.c:40-80]()

- **Result Spilling**: When memory pressure rises above the budget, the pipeline triggers spilling partial results to disk to avoid out-of-memory crashes.

- **GraphBuffer and SQLite Writer**: The indexed graph is accumulated in a large in-memory `cbm_gbuf_t` structure implementing lookups, deduplication, secondary indexes, string interning, and semantic vector storage. It batches writes to an SQLite DB using a custom `sqlite_writer` that writes valid pages directly without a full SQLite engine. [src/graph_buffer/graph_buffer.c:1-179](), [internal/cbm/sqlite_writer.c:1-224]()

- **Persistent Artifact Compression**: Exported index artifacts are compressed with Zstd using tiered quality levels (fast or best) to minimize disk and network footprint during sharing. Imports verify decompressed size to prevent overflows. [src/pipeline/artifact.c:1-196]()

- **Periodic Diagnostics**: Periodic memory and query diagnostics write snapshots and trajectories in private directories, enabling leak detection and profiling with minimal runtime impact. [src/foundation/diagnostics.c:1-197]()

---

## Memory Budgets and RSS-based Enforcement

The memory budget determines how much RAM the MCP indexing process may use, with dynamic enforcement against actual RSS.

### Budget Calculation

- **Tiered Fraction Approach**: Uses host total RAM to define budget fractions:
  - ≤16 GB RAM → 25% budget
  - ≤32 GB RAM → 35% budget
  - >32 GB RAM → 50% budget

- **Override Variable**: `CBM_MEM_BUDGET_MB` environment variable can explicitly define a budget in MiB, clamped to total RAM. Improper or malformed values are ignored.

- **Worker Cap**: Workers have a derived, capped per-worker budget (`cbm_mem_worker_budget`) dividing the total.

- **Hard Cap**: An internal hard cap prevents runaway allocations even with crazy overrides.

- The budget is initialized exactly once per process by `cbm_mem_init(double ram_fraction)`. Workers also can set caps via `cbm_mem_init_with_cap(double ram_fraction, size_t hard_cap_bytes)`.

### RSS Monitoring

- The system reads RSS primarily through `mi_process_info()` from `mimalloc`.

- Fallback RSS queries for ASan builds or platforms without mimalloc override:

  - Windows: `GetProcessMemoryInfo`
  - macOS: `task_info` with `resident_size`
  - Linux: Parse `/proc/self/statm`

- Memory pressure is logged as warnings if RSS exceeds the budget.

### Memory Pressure and Spill Decisions

- `cbm_mem_over_budget()` returns true if current RSS exceeds budget.

- `cbm_mem_should_relieve()` signals when the system is under memory pressure (over budget or genuine system short).

- Fragmentation is tracked separately using allocator committed bytes.

```mermaid
graph LR
  subgraph "Memory Budgeting and Monitoring"
    Init["cbm_mem_init(ram_fraction)"]
    Override["CBM_MEM_BUDGET_MB env"]
    BudgetCalc["cbm_mem_resolve_budget"]
    BudgetStore["g_budget static"]
    RSSQuery["cbm_mem_rss() (via mi_process_info or OS)"]
    PressureCheck["check_pressure()"]
    LogWarn["mem.pressure.warn log"]
  end

  Override --"Overrides"--> BudgetCalc
  Init --> BudgetCalc --> BudgetStore
  RSSQuery --> PressureCheck
  PressureCheck -->|Over budget| LogWarn
```

Sources: [src/foundation/mem.c:19-157](), [src/foundation/mem.h:14-28](), [tests/test_mem.c:114-173]()

---

## mimalloc Global Override and Platform Integration

### Global Allocator Setup

- In production Linux and Windows builds, `mimalloc` replaces the system allocator globally (`MI_OVERRIDE=1`), redirecting all `malloc/free` calls including SQLite and Tree-sitter. This provides consistent behavior and tracking.

- On macOS, the override is disabled to avoid crashes due to symbol interposing conflicts.

### Windows malloc Wrapping

- Windows uses linker `--wrap` to intercept system allocations, but it needs to verify ownership of pointers before freeing to avoid invalid pointer crashes.

- Uses `mi_is_in_heap_region()` to check whether a pointer belongs to `mimalloc`; system CRT pointers are passed through to the original allocator.

- Attempts to detect improper frees by crash handling.

### Arena Commit Settings

- Linux sets `mi_option_set(mi_option_arena_eager_commit, 2)` to eager commit on Linux due to OS overcommit semantics; macOS and Windows keep it lazy (`0`).

- Lazy arena commit reduces the number of memory mappings and fragmentation but can cause slower reclaim.

### Purging and Memory Return

- System calls `mi_collect()` and, on macOS, `malloc_zone_pressure_relief()` to return freed pages to the OS.

- This occurs between indexing phases to bound peak per-file memory usage.

Sources: [src/foundation/mem.c:42-83](), [src/foundation/mem_override_win.c:30-70](), [tests/test_mem.c:45-65]()

---

## Arena and Slab Allocators

The system includes custom arena and slab allocators layered atop `mimalloc` to efficiently manage small and medium objects.

- **Arena Allocators**: Bulk allocation strategy using large memory blocks split into small objects, reducing allocation overhead and fragmentation.

- **Slab Allocators**: Fixed-size chunks for frequently allocated object types to avoid overhead and boost locality.

- This combination is critical for the indexing pipeline's per-file and per-pass data structures where many small allocations dominate.

- Tests confirm correct behavior, including memory reclaim between files and proper arena commit configuration. [tests/test_mem.c:40-111]()

---

## GraphBuffer — In-memory Graph Accumulation

### Structure and Functionality

- `cbm_gbuf_t` is the central in-memory graph accumulator during indexing.

- Supports:

  - $O(1)$ node lookup via `node_by_qn` hash table.

  - $O(1)$ edge deduplication via composite keys (`srcID:tgtID:type`) in `edge_by_key`.

  - Dense node ID lookup with `by_id` array for fast ID→node mapping, critical for high performance at scale.

  - Secondary indexes by label and node name for quick filtered lookups.

  - String interning pool for deduplicating highly repetitive strings like labels and file paths.

  - Storage for semantic embedding vectors and token vectors used in advanced queries.

- Nodes and edges are stored as pointers in dynamic arrays with stable addresses, allowing hash table keys to safely store them despite array reallocation.

- Nodes and edges are individually heap-allocated to prevent movements upon array growth.

### Key Functions

- `cbm_gbuf_upsert_node`: Insert or update nodes by their qualified name.

- `cbm_gbuf_insert_edge`: Insert edges and handle deduplication.

- Interning is done via `gb_intern()` which collapses duplicates and returns stable pointers.

- Semantic vector storage functions `cbm_gbuf_store_vector` and `cbm_gbuf_store_token_vector` hold embedding data.

### Lifecycle and ID Management

- Created via `cbm_gbuf_new`.

- Supports shared atomic ID counters for safe concurrency in worker threads.

- `cbm_gbuf_free` cleans all allocations.

```mermaid
graph TB
  subgraph "Memory-resident Graph (cbm_gbuf_t)"
    NodeArr["nodes (dynamic array of node pointers)"]
    EdgeArr["edges (dynamic array of edge pointers)"]
    NodeMap["node_by_qn (hash table, QN → node*)"]
    EdgeMap["edge_by_key (hash table, composite → edge*)"]
    ByID["by_id array (node* indexed by int64_t id)"]
    LabelIndex["nodes_by_label (hash table)"]
    NameIndex["nodes_by_name (hash table)"]
    InternPool["intern_pool (string deduplication)"]
    DumpVectors["dump_vectors (semantic CBMDumpVector*)"]
    DumpTokenVecs["dump_token_vecs (CBMDumpTokenVec*)"]
  end

  subgraph "Key APIs in graph_buffer.c"
    Upsert["cbm_gbuf_upsert_node()"]
    InsertE["cbm_gbuf_insert_edge()"]
    FindID["cbm_gbuf_find_by_id()"]
    StoreVec["cbm_gbuf_store_vector()"]
    StoreTokVec["cbm_gbuf_store_token_vector()"]
    Intern["gb_intern()"]
  end

  Upsert --> NodeArr
  Upsert --> NodeMap
  Upsert --> InternPool
  Intern --> InternPool

  InsertE --> EdgeArr
  InsertE --> EdgeMap

  NodeMap --> ByID
  FindID --> ByID

  StoreVec --> DumpVectors
  StoreTokVec --> DumpTokenVecs

  NodeArr --> LabelIndex
  NodeArr --> NameIndex
```

Sources: [src/graph_buffer/graph_buffer.c:50-179](), [src/graph_buffer/graph_buffer.h:70-141](), [tests/test_graph_buffer.c:20-180]()

---

## Persisting GraphBuffer to SQLite Using sqlite_writer

A specialized SQLite writer module builds an `.db` file directly from sorted in-memory data:

- Avoids overhead of executing many SQL inserts or letting SQLite rebalance trees.

- Optimizes for large bulk writes with a fixed page size (64 KiB pages).

- The writer handles:

  - Page layout with a valid header and leaf/interior pages.

  - Varint encoding for integers.

  - Efficient sorting and batching of nodes and edges.

- This approach balances fast persistence with a fully queryable SQLite database.

Sources: [internal/cbm/sqlite_writer.c:1-224]()

---

## Spill Management and Memory Pressure Relief

- Under heavy memory pressure detected via RSS and budget checks, the system triggers **result spilling**:

  - Partial results from indexing phases are written to spill files on disk.

  - Spilling avoids out-of-memory scenarios when indexing very large repositories.

  - Disk space availability is checked before spilling to prevent I/O errors during recovery.

- Spill files allow subsequent passes or workers to load partial states and proceed without holding all intermediate data in RAM.

Sources: [internal/cbm/result_spill.c] (not fully shown)

---

## Artifact Compression System

### Export

- Artifacts comprising persistent index data are exported by:

  1. Stripping SQLite indexes (e.g., to reduce size and rebuild on import).

  2. Running `VACUUM INTO` to optimize DB layout.

  3. Compressing with Zstd at configurable levels (`CBM_ARTIFACT_FAST = 3` or `CBM_ARTIFACT_BEST = 9`).

  4. Writing `.zst` compressed files plus metadata JSON files alongside.

- The export process is careful to avoid buffer overflows by limiting decompressed sizes.

### Import

- Imports verify sizes against metadata and reject mismatched or excessively large decompressed buffers.

- Proper atomic file operations (writing temp files and renaming) avoid partial failures.

### Configuration Constants

| Constant                 | Value            | Description                                       |
|-------------------------|------------------|-------------------------------------------------|
| `ART_MAX_DECOMPRESSED_BYTES` | 64 GB            | Maximum decompressed size accepted               |
| `ART_ZSTD_FAST`          | 3                | Compression level for fast exports               |
| `ART_ZSTD_BEST`          | 9                | Compression level for best export quality        |

```mermaid
graph LR
  Export["Export: strip + vacuum + zstd compress"]
  Import["Import: decompress + verify + integrity check"]
  ZstdLevelFast["Zstd -3 (FAST)"]
  ZstdLevelBest["Zstd -9 (BEST)"]
  SizeLimit["Max Decompressed Size (64GB)"]

  Export --> ZstdLevelFast
  Export --> ZstdLevelBest
  Import --> SizeLimit
```

Sources: [src/pipeline/artifact.c:1-196](), [tests/test_artifact.c:150-180]()

---

## Diagnostics and Memory Profiling

- The system writes periodic diagnostics files in an owner-private directory for memory profiling:

  - Dumps include `snapshot.json` (heap snapshots) and `trajectory.ndjson` (time series).

  - File creation uses exclusive and no-symlink flags for security.

- Diagnostic writes are interruptible and best-effort to avoid blocking main processes.

- Allocator-level stats, including fragmentation and committed pages from `mimalloc`, are captured when enabled via `CBM_MEM_STATS=1`.

- Query stats (counts, max durations, errors) are also recorded.

Sources: [src/foundation/diagnostics.c:1-197]()

---

## Summary Diagram: Memory Management Components and Data Flow

```mermaid
graph TB
  subgraph "Natural Language Concepts"
    RAM["System RAM"]
    MemBudget["Memory Budget (cbm_mem_budget)"]
    RSS["Process RSS"]
    Spill["Result Spilling to Disk"]
    Diagnostics["Diagnostics & Memory Profiling"]
    Artifact["Artifact Compression (Zstd)"]
  end

  subgraph "Code Entities"
    MemInit["cbm_mem_init() / cbm_mem_init_with_cap()"]
    Mimalloc["mimalloc Allocator + Overrides"]
    Arena["Arena/Slab Allocators"]
    GBuf["cbm_gbuf_t GraphBuffer"]
    SpillModule["result_spill.c"]
    SQLiteWriter["sqlite_writer.c"]
    ArtifactModule["pipeline/artifact.c"]
    DiagnosticsModule["diagnostics.c"]
  end

  RAM --> MemBudget
  MemBudget --> MemInit
  MemInit --> Mimalloc
  Mimalloc --> Arena
  Arena --> GBuf
  GBuf --> SQLiteWriter
  MemBudget -->|Monitor via| RSS
  RSS -->|Triggers| SpillModule
  SpillModule --> Spill
  GBuf --> ArtifactModule
  ArtifactModule --> Artifact
  Diagnostics --> DiagnosticsModule
  Mimalloc --> DiagnosticsModule
```

---

# References and Sources

- Memory Budget, RSS monitoring and mimalloc integration: [src/foundation/mem.c:1-173](), [src/foundation/mem.h:1-95](), [tests/test_mem.c:1-205]()

- Windows malloc override and ownership audit: [src/foundation/mem_override_win.c:30-80]()

- GraphBuffer in-memory data structure: [src/graph_buffer/graph_buffer.c:1-179](), [src/graph_buffer/graph_buffer.h:70-141]()

- GraphBuffer tests: [tests/test_graph_buffer.c:1-180]()

- SQLite direct page writer for bulk data: [internal/cbm/sqlite_writer.c:1-224]()

- Artifact compression with Zstd: [src/pipeline/artifact.c:1-196](), [tests/test_artifact.c:150-180]()

- Diagnostics and profiling: [src/foundation/diagnostics.c:1-197]()

---

