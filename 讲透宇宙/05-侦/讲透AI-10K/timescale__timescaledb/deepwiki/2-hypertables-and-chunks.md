<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 2 Hypertables and Chunks · fetched 2026-11-19 -->

# Hypertables and Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/ddl_api.sql](sql/ddl_api.sql)
- [src/chunk.c](src/chunk.c)
- [src/chunk.h](src/chunk.h)
- [src/chunk_constraint.c](src/chunk_constraint.c)
- [src/chunk_constraint.h](src/chunk_constraint.h)
- [src/dimension.c](src/dimension.c)
- [src/dimension.h](src/dimension.h)
- [src/dimension_slice.c](src/dimension_slice.c)
- [src/dimension_slice.h](src/dimension_slice.h)
- [src/hypercube.c](src/hypercube.c)
- [src/hypercube.h](src/hypercube.h)
- [src/hypertable.c](src/hypertable.c)
- [src/hypertable.h](src/hypertable.h)
- [src/hypertable_cache.c](src/hypertable_cache.c)
- [src/hypertable_cache.h](src/hypertable_cache.h)
- [src/partitioning.c](src/partitioning.c)
- [src/partitioning.h](src/partitioning.h)
- [src/scan_iterator.c](src/scan_iterator.c)
- [src/scan_iterator.h](src/scan_iterator.h)
- [src/scanner.c](src/scanner.c)
- [src/scanner.h](src/scanner.h)

</details>



This document describes the core data model of TimescaleDB: hypertables and chunks. A hypertable is a logical abstraction over a partitioned table, while chunks are the physical PostgreSQL tables that store the actual data. This page covers hypertable creation, chunk management, dimensional partitioning, and the catalog metadata structures that tie everything together.

For details on specific operations, see the child pages:
- [Creating and Configuring Hypertables](#2.1) — Functionality of `create_hypertable`, dimensions, and adaptive chunking.
- [Chunk Lifecycle Management](#2.2) — Chunk creation, modification (split/merge), and the `SubspaceStore` cache.
- [Catalog Schema and Metadata](#2.3) — Internal tables (`hypertable`, `chunk`, `dimension`) and their relationships.
- [DDL Operations on Hypertables](#2.4) — Interception and propagation of `ALTER`, `DROP`, and `VACUUM`.

## Hypertable Overview

A **hypertable** is TimescaleDB's abstraction for a time-series table. From the user's perspective, it appears as a single PostgreSQL table, but internally it is partitioned into multiple **chunks**. Each chunk is a regular PostgreSQL table that stores a subset of the hypertable's data based on dimensional constraints.

The key components:
- **Hypertable**: Logical table defined in `_timescaledb_catalog.hypertable`.
- **Hyperspace**: N-dimensional space defined by partitioning dimensions.
- **Chunk**: Physical table storing data for specific dimensional ranges.
- **Dimension**: Partitioning axis (time or space).
- **Dimension Slice**: A range within a dimension.

```mermaid
graph TB
    subgraph "User View"
        HT["Hypertable<br/>(Logical Table)"]
    end
    
    subgraph "Catalog Metadata"
        HT_META["_timescaledb_catalog.hypertable<br/>FormData_hypertable"]
        DIM_META["_timescaledb_catalog.dimension<br/>FormData_dimension"]
        CHUNK_META["_timescaledb_catalog.chunk<br/>FormData_chunk"]
        SLICE_META["_timescaledb_catalog.dimension_slice<br/>FormData_dimension_slice"]
        CONSTRAINT_META["_timescaledb_catalog.chunk_constraint"]
    end
    
    subgraph "In-Memory Structures"
        HT_STRUCT["Hypertable struct<br/>src/hypertable.h"]
        HYPERSPACE["Hyperspace struct<br/>Dimension dimensions[]"]
        CHUNK_STRUCT["Chunk struct<br/>src/chunk.h"]
        HYPERCUBE["Hypercube struct<br/>DimensionSlice* slices[]"]
    end
    
    subgraph "Physical Storage"
        C1["_hyper_1_1_chunk<br/>(PostgreSQL table)"]
        C2["_hyper_1_2_chunk<br/>(PostgreSQL table)"]
        C3["_hyper_1_3_chunk<br/>(PostgreSQL table)"]
    end
    
    HT -->|"ts_hypertable_create"| HT_META
    HT_META --> HT_STRUCT
    HT_STRUCT --> HYPERSPACE
    
    HT_META --> DIM_META
    DIM_META --> HYPERSPACE
    
    HT -->|"ts_chunk_create_for_point"| CHUNK_STRUCT
    CHUNK_META --> CHUNK_STRUCT
    CHUNK_STRUCT --> HYPERCUBE
    
    SLICE_META --> HYPERCUBE
    CONSTRAINT_META -->|"links"| SLICE_META
    CONSTRAINT_META -->|"links"| CHUNK_META
    
    CHUNK_STRUCT --> C1
    CHUNK_STRUCT --> C2
    CHUNK_STRUCT --> C3
```
**Diagram: Hypertable and Chunk Architecture**
Sources: [src/hypertable.h:42-50](), [src/chunk.h:62-77](), [src/dimension.h:89-97](), [src/hypercube.h:1-20]()

## Hypertable Structure and Metadata

### FormData_hypertable
The catalog table `_timescaledb_catalog.hypertable` stores core metadata. The corresponding C structure is `FormData_hypertable` [src/hypertable.h:44]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | int32 | Unique hypertable identifier |
| `schema_name` | Name | Schema containing the hypertable |
| `table_name` | Name | Name of the hypertable |
| `associated_schema_name` | Name | Schema for chunk tables (default: `_timescaledb_internal`) |
| `associated_table_prefix` | Name | Prefix for chunk table names |
| `num_dimensions` | int16 | Number of partitioning dimensions |
| `chunk_target_size` | int64 | Target chunk size in bytes (for adaptive chunking) |
| `compression_state` | int16 | Compression configuration state |
| `status` | int32 | Status flags |

### Hypertable In-Memory Structure
The `Hypertable` struct [src/hypertable.h:42-50]() combines catalog data with runtime information, including the `Hyperspace` [src/dimension.h:89-97]() which defines the N-dimensional partitioning scheme.

Sources: [src/hypertable.h:42-50](), [src/hypertable.c:192-213](), [src/dimension.h:89-97]()

## Dimensions and Partitioning

### Dimension Types
TimescaleDB supports two types of dimensions [src/dimension.h:63-69]():
- **DIMENSION_TYPE_OPEN**: Unbounded dimension (typically time) using fixed interval ranges.
- **DIMENSION_TYPE_CLOSED**: Bounded dimension (space partitioning) using hash or custom functions.

### Dimension Structure
The `Dimension` struct [src/dimension.h:71-78]() tracks the column and its partitioning properties.

```mermaid
graph LR
    subgraph "Open Dimension (Time)"
        OPEN["Dimension<br/>type=DIMENSION_TYPE_OPEN"]
        OPEN_INTERVAL["interval_length=86400000000"]
        OPEN_SLICES["ts_dimension_calculate_default_slice"]
    end
    
    subgraph "Closed Dimension (Space)"
        CLOSED["Dimension<br/>type=DIMENSION_TYPE_CLOSED"]
        CLOSED_NUM["num_slices=4"]
        CLOSED_FUNC["ts_partitioning_func_is_valid"]
    end
    
    subgraph "Dimension Slices"
        SLICE1["DimensionSlice<br/>FormData_dimension_slice"]
        SLICE2["DimensionSlice<br/>FormData_dimension_slice"]
    end
    
    OPEN --> OPEN_SLICES
    CLOSED --> CLOSED_NUM
    OPEN_SLICES --> SLICE1
    CLOSED_NUM --> SLICE2
```
**Diagram: Dimension Types and Slicing Logic**
Sources: [src/dimension.h:63-78](), [src/dimension.c:185-256](), [src/partitioning.c:182-205]()

## Chunks: Physical Storage Units

### Chunk Structure
A **chunk** is a physical PostgreSQL table. Each chunk corresponds to a `Hypercube` [src/chunk.h:74]() defined by a collection of `DimensionSlice` objects.

The `Chunk` struct [src/chunk.h:62-77]() contains:
- `FormData_chunk fd`: Catalog metadata.
- `Oid table_id`: The actual PostgreSQL relation OID.
- `Hypercube *cube`: The dimensional boundaries.
- `ChunkConstraints *constraints`: CHECK constraints on the chunk table.

Sources: [src/chunk.h:62-77](), [src/chunk.c:189-205](), [src/dimension_slice.h:39-44]()

### Chunk Creation and Lifecycle
Chunks are created lazily via `ts_chunk_create_for_point` [src/chunk.c:160-161](). When a row is inserted, the system calculates the `Point` in hyperspace [src/dimension.h:105-111]() and determines if a chunk already exists or needs to be created.

For details, see [Chunk Lifecycle Management](#2.2).

Sources: [src/chunk.c:1150-1200](), [src/hypertable.c:121-127]()

## Catalog Schema

The relationship between hypertables, chunks, and dimensions is managed through internal catalog tables.

```mermaid
erDiagram
    "FormData_hypertable" ||--o{ "FormData_dimension" : "has"
    "FormData_hypertable" ||--o{ "FormData_chunk" : "contains"
    "FormData_dimension" ||--o{ "FormData_dimension_slice" : "defines"
    "FormData_chunk" ||--o{ "FormData_chunk_constraint" : "has"
    "FormData_dimension_slice" ||--o{ "FormData_chunk_constraint" : "bounds"
    
    "FormData_hypertable" {
        int32 id
        name table_name
        int16 num_dimensions
    }
    "FormData_chunk" {
        int32 id
        int32 hypertable_id
        name table_name
    }
    "FormData_dimension" {
        int32 id
        name column_name
        int64 interval_length
    }
    "FormData_dimension_slice" {
        int32 id
        int32 dimension_id
        int64 range_start
        int64 range_end
    }
```
**Diagram: Catalog Metadata Entity Space**
Sources: [src/hypertable.h:44](), [src/chunk.h:64](), [src/dimension.h:73](), [src/dimension_slice.h:32](), [src/chunk_constraint.h:20]()

## Chunk Cache and SubspaceStore

To avoid expensive catalog lookups during every insert or query, TimescaleDB uses a `SubspaceStore` [src/hypertable.h:48](). This cache allows for fast lookup of chunks based on their dimensional coordinates.

The `HypertableCache` [src/hypertable_cache.c]() ensures that hypertable metadata is pinned in memory during execution.

Sources: [src/hypertable_cache.c:57-87](), [src/hypertable_cache.h:1-20](), [src/hypertable.h:48]()

---

