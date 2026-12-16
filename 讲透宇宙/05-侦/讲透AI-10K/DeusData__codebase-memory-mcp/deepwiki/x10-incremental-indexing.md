<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Incremental Indexing · fetched 2026-11-19 -->

# 5.4.8 Incremental Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/service_patterns.c](internal/cbm/service_patterns.c)
- [internal/cbm/service_patterns.h](internal/cbm/service_patterns.h)
- [src/pipeline/pass_route_nodes.c](src/pipeline/pass_route_nodes.c)
- [src/pipeline/pipeline_delta.c](src/pipeline/pipeline_delta.c)
- [tests/test_incremental.c](tests/test_incremental.c)
- [tests/test_infrascan.c](tests/test_infrascan.c)
- [tests/test_integration.c](tests/test_integration.c)

</details>



This section covers the *Incremental Indexing* subsystem in the codebase-memory-mcp project, focusing on the implementation details and data flow managed primarily by the files `pipeline_incremental.c` and `pipeline_delta.c`. Incremental indexing is the mechanism by which the MCP server updates its code knowledge graph efficiently when source files change, avoiding the overhead of a full reindex. Key concepts include semantic manifests, file hash classification, edge preservation strategies, deletion cascades, and fallback to full reindexing when necessary.

---

## Purpose and Scope

Incremental indexing enables the codebase-memory-mcp system to maintain a persistent, up-to-date knowledge graph of source code by applying changes only to affected parts of the graph rather than rebuilding everything. This allows sub-millisecond structural queries over large repositories with minimal latency after source changes.

This page details:

- How semantic manifests classify files by hash and track versions.
- Preservation and repositioning of edges inbound to unchanged files.
- Deletion cascading for removed files and nodes.
- The mechanism for delta staging and patching the SQLite graph store.
- Fallback to force-full reindexing when incremental repair is not feasible.

---

## Core Components

### pipeline_incremental.c and pipeline_delta.c

- **pipeline_incremental.c** orchestrates incremental indexing at the pipeline level, invoking semantic manifests to classify changes and coordinating with the delta subsystem.
- **pipeline_delta.c** implements the *delta-repair* staging primitives, managing a copy-on-write clone of the live database, patching changed nodes and edges inside a transaction, and re-linking edges.

Both modules cooperate to produce a patched database reflecting only the changes applied, improving efficiency and reliability.

---

## Semantic Manifests and File Hash Classification

Incremental indexing relies heavily on *semantic manifests*, which record the hash digest (e.g., SHA-256) of each indexed file and associate it with its semantic content state. During an incremental run:

1. Files are rehashed, and their hashes compared to stored manifest entries.
2. Files with unchanged hashes are classified as *unchanged*.
3. Files with differing hashes are marked for re-extraction and graph update.
4. New files are added, and deleted files are removed from the manifest.

This classification drives efficient indexing by:

- Avoiding re-extraction of unchanged files.
- Targeting updates and patches only where necessary.

The manifest is stored persistently between runs.

---

## Delta-Reactive Patch Staging

Rather than reloading the entire prior graph into RAM and writing out a complete new database dump, the delta subsystem achieves incremental update by:

1. **Clone-on-write staging**: The live database file is cloned (copied or copy-on-write clone if filesystem supports it) into a staging path.
2. **Pre-seeded in-memory graph buffer (gbuf)**: Contains PROXY nodes referencing existing nodes by ID to maintain ID consistency.
3. **Patch insertion**: Fresh nodes (with IDs above `max_db_id`) and edges with updated endpoints replace old entries inside a single SQLite transaction.
4. **Edge snapshot**: Inbound cross-file edges into changed files are snapshotted and restored selectively.
5. **Freezing and publishing**: The patched database is sealed and promoted atomically as the new live store.

This approach minimizes risk of data loss and leverages the autoincrement ID discipline to preserve referential integrity.

---

## Inbound Edge Preservation

A critical problem in incremental indexing is preserving edges (relationships between code entities) inbound to unchanged files/nodes. If these edges were discarded, queries could break or yield inconsistent graphs.

To address this:

- The delta subsystem snapshots inbound edges from outside changed files keyed by endpoint qualified names (QNs).
- Edges that are fully recomputed by the whole indexing pipeline (e.g., semantic similarity, data flows) are excluded because they differ each build.
- Snapshot results are restored into the patched graph, so inbound edges remain intact even if their source nodes reside in files not undergoing re-extraction.

This design reduces the need to reload full graphs and avoids unnecessary recomputation.

---

## Deletion Cascade

On file deletion:

- The system calculates the closure of nodes and edges transitively reachable from the deleted files.
- All associated entities are deleted to maintain consistency.
- Since node IDs are autoincrement and never reused, deleted nodes do not interfere with future additions.
- The FTS (full-text search) index is contentless, allowing lazy purges without reindexing live nodes.

This cascading deletion ensures no stale references remain for removed code.

---

## Force-Full Reindex Fallbacks

Incremental updating is preferred but not always feasible. Situations triggering force-full fallback include:

- Significant schema changes.
- Manifest corruption or mismatch.
- Massive file churn making delta patch inefficient.
- Errors during staging or patch application.

In these cases, the pipeline abandons incremental mode and runs a full pipeline index from scratch, emitting a completely rebuilt database.

---

## Data Flow Overview

### Incremental Indexing Workflow

```mermaid
flowchart TD
  A[Start Incremental Indexing] --> B[Load Semantic Manifest]
  B --> C[Hash Files and Classify Changes]
  C -->|Unchanged Files| D[Preserve Existing Graph Nodes & Edges]
  C -->|Changed Files| E[Re-extract & Build New Nodes/Edges]
  C -->|Deleted Files| F[Delete Nodes & Cascade Deletions]
  E --> G[Prepare Patch with Updated Nodes/Edges]
  D --> G
  F --> G
  G --> H[Clone Live DB to Staging]
  H --> I[Apply Patch in Single Transaction]
  I --> J[Snapshot & Restore Inbound Edges]
  J --> K[Finalize & Replace Live DB]
  K --> L[Update Semantic Manifest]
  L --> M[Complete Incremental Indexing]
  C -->|Force-Full Fallback| N[Run Full Re-index Pipeline]
  N --> M
```

---

## Key Functions and Implementation Notes

### Semantic Manifest Loading and Classification

- Uses persistent manifests storing file hashes.
- Compares current file hash to stored value to mark files as changed or unchanged.
- File hashes are computed using SHA variants (details in `foundation/sha256.c` but called from indexing pipeline).
- This phase occurs early in incremental update to minimize unnecessary extraction work.

### Delta Clone and Patch

- `cbm_delta_stage_clone(final_db_path, &out_stage_path)` clones the live database into a writable staging DB (see `pipeline_delta.c:77-90`).
- The staging DB becomes the target of patch operations applied in a single SQLite transaction.
- Updates are restricted to new/changed nodes with IDs greater than the max DB ID of the original graph.
- Deleted nodes are removed by ID but no ID reuse occurs.

### Inbound Edge Snapshot

- Implemented in `cbm_delta_snapshot_inbound()` (see `pipeline_delta.c:102-160`).
- Queries the SQLite DB for edges incoming into changed files from outside files.
- Filters out edge types that the pipeline fully recomputes in each run, for consistency.
- Results placed into a temporary structure for re-insertion post-patch.
- This preserves edge continuity even if the source node is unchanged.

### Edge Type Recalculation Exclusion

- Edges with types `"SIMILAR_TO"`, `"SEMANTICALLY_RELATED"`, `"FILE_CHANGES_WITH"`, and `"DATA_FLOWS"` are fully recomputed and not restored from snapshots.
- This avoids inconsistent or stale edges across incremental builds.

### Id Autoincrement Discipline

- Node IDs increment strictly and never recycle.
- This guarantees a simple way to identify newly inserted nodes in the patch (`id > max_db_id`).
- Edge endpoints are always valid database IDs.

### Fallback Detection and Handling

- On detection of manifest corruption or incremental failure, the pipeline runs a full index and dump.
- This ensures correctness at the cost of performance.
- Incremental code paths are engineered to handle as many edge cases as possible without falling back.

---

## Bridging Natural Language Concepts to Code Entities

### Incremental Indexing System Components & Code Entities

```mermaid
graph TD
  Node["File Nodes (unchanged/changed)"]
  Edge["Edges (CALLS, CONTAINS, HTTP_CALLS, etc.)"]
  SemMan["Semantic Manifest"]
  Delta["Delta Subsystem (pipeline_delta.c)"]
  Clone["DB Clone & Patch"]
  Snapshot["Inbound Edge Snapshot"]
  Patch["Patch Insert & Finalize"]
  Fallback["Full Reindex Fallback"]
  MCP["MCP Server"]

  SemMan -->|classifies files by hash| Node
  Node -->|produce| Edge
  Edge -->|snapshot & preserve| Snapshot
  Snapshot --> Delta
  Clone --> Delta
  Delta --> Patch
  Patch --> MCP
  MCP -->|serves graph queries| Edge
  Delta -->|on failure triggers| Fallback
```

---

### Incremental Indexing Pipeline Flow (high-level)

```mermaid
sequenceDiagram
  participant User
  participant MCP as MCP Server
  participant Pipeline as Indexing Pipeline
  participant Manifest as Semantic Manifest
  participant Delta as Delta Layer
  participant Store as SQLite DB Store

  User->>MCP: Request incremental index
  MCP->>Manifest: Load previous manifest
  Pipeline->>Manifest: Compute file hashes, classify changes
  Pipeline->>Store: Load live DB max node ID
  Pipeline->>Delta: Clone DB to staging
  Pipeline->>Pipeline: Extract changed files to nodes/edges
  Pipeline->>Delta: Prepare patch with new nodes/edges
  Delta->>Delta: Snapshot inbound edges to changed files
  Delta->>Store: Apply patch in transaction
  Delta->>Store: Restore inbound edges
  Delta->>Store: Commit & promote staging DB
  Pipeline->>Manifest: Update manifest hashes
  MCP-->>User: Indexing complete
```

---

## Summary

Incremental indexing in codebase-memory-mcp is an advanced, carefully engineered subsystem that balances performance with accuracy by:

- Utilizing semantic manifests to detect unchanged files.
- Cloning and patching the live graph DB instead of full reloads.
- Preserving inbound edges from unchanged files.
- Cascading node deletions consistently.
- Falling back to full reindex only when necessary.

This approach delivers fast updates with minimal disruption, enabling real-time code knowledge indexing at scale.

---

## Sources

- `src/pipeline/pipeline_delta.c:1-160`  
- `tests/test_incremental.c:1-209`  
- `internal/cbm/service_patterns.c:1-144`  
- `internal/cbm/service_patterns.h:1-80`

---

