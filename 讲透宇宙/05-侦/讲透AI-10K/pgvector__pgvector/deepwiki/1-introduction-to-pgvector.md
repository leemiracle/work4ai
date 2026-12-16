<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 1 Introduction to pgvector · fetched 2026-11-19 -->

# Introduction to pgvector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of pgvector, a PostgreSQL extension that adds vector similarity search capabilities. It covers the core architecture, data types, indexing methods, and how the system integrates with PostgreSQL.

**Related pages:**
- Vector data types: see page 3
- Index methods (HNSW and IVFFlat): see page 5
- Getting started guide: see page 2
- Performance tuning: see page 6

---

## What is pgvector?

pgvector is an open-source PostgreSQL extension that enables vector similarity search within PostgreSQL databases. It stores vector embeddings alongside relational data and provides both exact and approximate nearest neighbor search.

**Key characteristics:**
- Implements two approximate nearest neighbor (ANN) index methods: HNSW and IVFFlat
- Supports four vector types: `vector` (float32), `halfvec` (float16), `sparsevec` (sparse), `bit` (binary)
- Provides six distance metrics: L2, inner product, cosine, L1, Hamming, Jaccard
- Integrates fully with PostgreSQL: ACID compliance, WAL replication, point-in-time recovery
- Works with any language that has a PostgreSQL client

**Sources:** [README.md:1-12]()

---

## Core Capabilities

pgvector provides the following capabilities:

| Capability | Implementation | Code Reference |
|------------|----------------|----------------|
| **Vector Types** | `vector`, `halfvec`, `sparsevec`, `bit` | [src/vector.c](), [src/halfvec.c](), [src/sparsevec.c](), [src/bitvector.c]() |
| **Distance Operators** | `<->`, `<#>`, `<=>`, `<+>`, `<~>`, `<%>` | Distance functions in [src/vector.c]() |
| **Index Methods** | `USING hnsw`, `USING ivfflat` | [src/hnsw.c](), [src/ivfflat.c]() |
| **Index Build** | Parallel builds, in-memory/on-disk phases | [src/hnswbuild.c](), [src/ivfbuild.c]() |
| **Query Execution** | Greedy graph search, k-means list probing | [src/hnswscan.c](), [src/ivfscan.c]() |
| **Maintenance** | VACUUM with graph repair, iterative scans | [src/hnswvacuum.c](), [README.md:470-508]() |

**Sources:** [README.md:5-12]()

---

## System Architecture Overview

pgvector follows a layered architecture that integrates with PostgreSQL at multiple levels:

**System Architecture with Code Mappings**

```mermaid
graph TB
    subgraph SQL["SQL Interface"]
        CREATE_EXT["CREATE EXTENSION vector"]
        CREATE_TABLE["CREATE TABLE items<br/>(embedding vector(3))"]
        CREATE_INDEX["CREATE INDEX ON items<br/>USING hnsw (embedding vector_l2_ops)"]
        QUERY["SELECT * FROM items<br/>ORDER BY embedding <-> '[1,2,3]'<br/>LIMIT 5"]
    end
    
    subgraph EXT["Extension Layer - sql/vector--0.8.1.sql"]
        TYPE_DEFS["CREATE TYPE vector<br/>CREATE TYPE halfvec<br/>CREATE TYPE sparsevec"]
        OP_DEFS["CREATE OPERATOR <-><br/>CREATE OPERATOR <#><br/>CREATE OPERATOR <=>"]
        FUNC_DEFS["CREATE FUNCTION vector_in<br/>CREATE FUNCTION vector_out<br/>CREATE FUNCTION binary_quantize"]
        AM_DEFS["CREATE ACCESS METHOD hnsw<br/>CREATE ACCESS METHOD ivfflat"]
    end
    
    subgraph TYPES["Type System - src/"]
        VECTOR_C["vector.c<br/>vector_in()<br/>vector_out()<br/>vector_send()<br/>vector_recv()"]
        HALFVEC_C["halfvec.c<br/>halfvec_in()<br/>halfvec_out()<br/>halfvec_to_vector()"]
        SPARSE_C["sparsevec.c<br/>sparsevec_in()<br/>sparsevec_out()"]
        BIT_C["bitvector.c<br/>binary_quantize()"]
    end
    
    subgraph DISTANCE["Distance Functions - src/vector.c"]
        L2["vector_l2_distance()<br/>l2_distance()"]
        IP["vector_negative_inner_product()<br/>inner_product()"]
        COS["vector_cosine_distance()<br/>cosine_distance()"]
        L1["vector_l1_distance()<br/>l1_distance()"]
    end
    
    subgraph HNSW["HNSW Index - src/hnsw*.c"]
        HNSW_H["hnsw.c<br/>hnswhandler()<br/>hnswcostestimate()"]
        HNSW_B["hnswbuild.c<br/>BuildCallback()<br/>InsertTuple()"]
        HNSW_S["hnswscan.c<br/>hnswgettuple()<br/>HnswSearchLayer()"]
        HNSW_V["hnswvacuum.c<br/>hnswbulkdelete()"]
    end
    
    subgraph IVF["IVFFlat Index - src/ivf*.c"]
        IVF_H["ivfflat.c<br/>ivfflathandler()<br/>ivfflatcostestimate()"]
        IVF_B["ivfbuild.c<br/>BuildCallback()<br/>ComputeCenters()"]
        IVF_K["ivfkmeans.c<br/>ElkanKmeans()"]
        IVF_S["ivfscan.c<br/>ivfflatgettuple()<br/>GetScanLists()"]
    end
    
    CREATE_EXT --> TYPE_DEFS
    CREATE_TABLE --> TYPE_DEFS
    CREATE_INDEX --> AM_DEFS
    QUERY --> OP_DEFS
    
    TYPE_DEFS --> VECTOR_C
    TYPE_DEFS --> HALFVEC_C
    TYPE_DEFS --> SPARSE_C
    
    OP_DEFS --> L2
    OP_DEFS --> IP
    OP_DEFS --> COS
    OP_DEFS --> L1
    
    FUNC_DEFS --> BIT_C
    
    AM_DEFS --> HNSW_H
    AM_DEFS --> IVF_H
    
    HNSW_H --> HNSW_B
    HNSW_H --> HNSW_S
    HNSW_H --> HNSW_V
    
    IVF_H --> IVF_B
    IVF_H --> IVF_S
    IVF_B --> IVF_K
    
    L2 --> HNSW_S
    L2 --> IVF_S
    VECTOR_C --> HNSW_B
    VECTOR_C --> IVF_B
```

**Architecture Layers:**

1. **SQL Interface**: Users create tables with vector columns (`CREATE TABLE items (embedding vector(3))`), create indexes (`CREATE INDEX USING hnsw`), and query with distance operators (`ORDER BY embedding <-> '[1,2,3]'`).

2. **Extension Definitions**: The [sql/vector--0.8.1.sql]() file defines types, operators, functions, and access methods that PostgreSQL loads when `CREATE EXTENSION vector` is executed.

3. **Type System**: Each vector type has I/O functions in C:
   - `vector_in()` and `vector_out()` in [src/vector.c]() for text parsing/formatting
   - `vector_send()` and `vector_recv()` for binary protocol
   - Similar functions for `halfvec`, `sparsevec` in their respective files

4. **Distance Functions**: Operators like `<->` (L2) map to C functions like `vector_l2_distance()` in [src/vector.c](). These implement SIMD-optimized calculations.

5. **Index Access Methods**: 
   - HNSW: `hnswhandler()` in [src/hnsw.c]() returns `IndexAmRoutine` with pointers to build/scan/vacuum functions
   - IVFFlat: `ivfflathandler()` in [src/ivfflat.c]() provides similar interface for inverted file index

**Key Integration Points:**

**PostgreSQL Extension Interface:**

| Component | PostgreSQL Interface | pgvector Implementation |
|-----------|---------------------|-------------------------|
| **Type I/O** | `TypeInputFunc`, `TypeOutputFunc` | `vector_in()`, `vector_out()` in [src/vector.c]() |
| **Binary I/O** | `TypeSendFunc`, `TypeReceiveFunc` | `vector_send()`, `vector_recv()` in [src/vector.c]() |
| **Operators** | `Operator` catalog | `<->` → `vector_l2_distance()` in [src/vector.c]() |
| **Access Method** | `IndexAmRoutine` struct | `hnswhandler()` in [src/hnsw.c](), `ivfflathandler()` in [src/ivfflat.c]() |
| **Cost Estimation** | `amcostestimate` callback | `hnswcostestimate()`, `ivfflatcostestimate()` |
| **Index Build** | `IndexBuildCallback` | `BuildCallback()` in [src/hnswbuild.c](), [src/ivfbuild.c]() |
| **Index Scan** | `ambeginscan`, `amgettuple` | `hnswbeginscan()`, `hnswgettuple()` in [src/hnswscan.c]() |
| **Vacuum** | `ambulkdelete`, `amvacuumcleanup` | `hnswbulkdelete()` in [src/hnswvacuum.c]() |

**Sources:** [README.md:1-15](), [README.md:51-79](), [README.md:194-246](), [README.md:330-373]()

---

## Key Components and Code Structure

**Code Structure: Vector Types and Operations**

```mermaid
graph TB
    subgraph TYPES["Vector Type Files"]
        VECTOR["src/vector.c<br/>vector_in()<br/>vector_out()<br/>vector_send()<br/>vector_recv()"]
        HALFVEC["src/halfvec.c<br/>halfvec_in()<br/>halfvec_out()<br/>halfvec_to_vector()"]
        SPARSE["src/sparsevec.c<br/>sparsevec_in()<br/>sparsevec_out()<br/>sparsevec_to_vector()"]
        BIT["src/bitvector.c<br/>binary_quantize()"]
    end
    
    subgraph OPS["Operator Functions - src/vector.c"]
        L2["vector_l2_distance()<br/>Operator: <->"]
        IP["vector_negative_inner_product()<br/>Operator: <#>"]
        COS["vector_cosine_distance()<br/>Operator: <=>"]
        L1["vector_l1_distance()<br/>Operator: <+>"]
        HAM["hamming_distance()<br/>Operator: <~>"]
        JAC["jaccard_distance()<br/>Operator: <%>"]
    end
    
    subgraph UTILS["Utility Functions"]
        FUNCS["vector_dims()<br/>vector_norm()<br/>l2_normalize()<br/>subvector()"]
        AGG["avg(vector)<br/>sum(vector)"]
    end
    
    VECTOR --> L2
    VECTOR --> IP
    VECTOR --> COS
    VECTOR --> L1
    VECTOR --> FUNCS
    VECTOR --> AGG
    
    HALFVEC --> L2
    HALFVEC --> IP
    HALFVEC --> COS
    HALFVEC --> L1
    HALFVEC --> FUNCS
    HALFVEC --> AGG
    
    SPARSE --> L2
    SPARSE --> IP
    SPARSE --> COS
    SPARSE --> L1
    SPARSE --> FUNCS
    
    BIT --> HAM
    BIT --> JAC
```

**Code Structure: Index Implementations**

```mermaid
graph TB
    subgraph HNSW["HNSW Index Files"]
        HNSW_H["src/hnsw.c<br/>hnswhandler()<br/>hnswcostestimate()<br/>hnswhandler returns IndexAmRoutine"]
        HNSW_B["src/hnswbuild.c<br/>hnswbuild()<br/>BuildCallback()<br/>InsertTuple()"]
        HNSW_I["src/hnswinsert.c<br/>hnswinsert()<br/>HnswInsertTuple()"]
        HNSW_S["src/hnswscan.c<br/>hnswbeginscan()<br/>hnswgettuple()<br/>HnswSearchLayer()"]
        HNSW_V["src/hnswvacuum.c<br/>hnswbulkdelete()<br/>hnswvacuumcleanup()<br/>UpdateNeighbors()"]
        HNSW_U["src/hnswutils.c<br/>HnswGetMetaPage()<br/>HnswGetDistance()"]
    end
    
    subgraph IVF["IVFFlat Index Files"]
        IVF_H["src/ivfflat.c<br/>ivfflathandler()<br/>ivfflatcostestimate()<br/>ivfflathandler returns IndexAmRoutine"]
        IVF_B["src/ivfbuild.c<br/>ivfflatbuild()<br/>BuildCallback()<br/>ComputeCenters()<br/>AssignTuples()"]
        IVF_K["src/ivfkmeans.c<br/>ElkanKmeans()<br/>FindClosestCenters()"]
        IVF_I["src/ivfinsert.c<br/>ivfflatinsert()<br/>IvfflatInsertTuple()"]
        IVF_S["src/ivfscan.c<br/>ivfflatbeginscan()<br/>ivfflatgettuple()<br/>GetScanLists()<br/>GetScanItems()"]
        IVF_V["src/ivfvacuum.c<br/>ivfflatbulkdelete()<br/>ivfflatvacuumcleanup()"]
        IVF_U["src/ivfutils.c<br/>IvfflatGetMetaPage()<br/>IvfflatUpdateList()"]
    end
    
    HNSW_H --> HNSW_B
    HNSW_H --> HNSW_I
    HNSW_H --> HNSW_S
    HNSW_H --> HNSW_V
    HNSW_B --> HNSW_U
    HNSW_S --> HNSW_U
    HNSW_V --> HNSW_U
    
    IVF_H --> IVF_B
    IVF_H --> IVF_I
    IVF_H --> IVF_S
    IVF_H --> IVF_V
    IVF_B --> IVF_K
    IVF_B --> IVF_U
    IVF_S --> IVF_U
```

**File Responsibilities:**

| File | Key Functions | Purpose |
|------|--------------|---------|
| **vector.c** | `vector_in()`, `vector_out()`, `vector_recv()`, `vector_send()`, `vector_l2_distance()` | Float32 vector I/O and distance operators |
| **halfvec.c** | `halfvec_in()`, `halfvec_out()`, `halfvec_to_vector()` | Float16 vector I/O with F16C optimization |
| **sparsevec.c** | `sparsevec_in()`, `sparsevec_out()` | Sparse vector format: `{index:value,...}/dims` |
| **bitvector.c** | `binary_quantize()` | Quantization: `vector` → `bit` |
| **hnsw.c** | `hnswhandler()` | Returns `IndexAmRoutine` struct with function pointers |
| **hnswbuild.c** | `hnswbuild()`, `BuildCallback()`, `InsertTuple()` | Two-phase build: in-memory then on-disk |
| **hnswscan.c** | `hnswgettuple()`, `HnswSearchLayer()` | Greedy graph search with `ef_search` candidates |
| **hnswvacuum.c** | `hnswbulkdelete()` | Three-pass: mark, repair graph, cleanup |
| **ivfflat.c** | `ivfflathandler()` | Returns `IndexAmRoutine` for inverted lists |
| **ivfbuild.c** | `ivfflatbuild()`, `ComputeCenters()` | Sample + k-means + assign tuples to lists |
| **ivfkmeans.c** | `ElkanKmeans()` | Elkan's algorithm with triangle inequality |
| **ivfscan.c** | `GetScanLists()`, `GetScanItems()` | Probe `ivfflat.probes` nearest lists |

**Sources:** [README.md:51-127](), [README.md:194-246](), [README.md:330-373](), [README.md:542-623]()

---

## File Organization

pgvector's source code is organized into functional modules:

**Core Type System:**
- [src/vector.c]() - `vector` type (float32, 4 bytes/dim)
- [src/halfvec.c]() - `halfvec` type (float16, 2 bytes/dim)
- [src/sparsevec.c]() - `sparsevec` type (indices + values, 8 bytes/nnz)
- [src/bitvector.c]() - Binary vectors and `binary_quantize()` function

**HNSW Index:**
- [src/hnsw.c]() - `hnswhandler()` returns `IndexAmRoutine`
- [src/hnswbuild.c]() - Build with in-memory graph then on-disk insertion
- [src/hnswinsert.c]() - `hnswinsert()` for INSERT/UPDATE operations
- [src/hnswscan.c]() - `HnswSearchLayer()` implements greedy search
- [src/hnswvacuum.c]() - Graph repair with `UpdateNeighbors()`
- [src/hnswutils.c]() - `HnswGetMetaPage()`, `HnswGetDistance()`

**IVFFlat Index:**
- [src/ivfflat.c]() - `ivfflathandler()` returns `IndexAmRoutine`
- [src/ivfbuild.c]() - K-means clustering with `ComputeCenters()`
- [src/ivfinsert.c]() - `ivfflatinsert()` for tuple insertion
- [src/ivfscan.c]() - `GetScanLists()` probes nearest centroids
- [src/ivfvacuum.c]() - `ivfflatbulkdelete()` for deletions
- [src/ivfkmeans.c]() - `ElkanKmeans()` with triangle inequality
- [src/ivfutils.c]() - `IvfflatGetMetaPage()`, list utilities

**Support Infrastructure:**
- [src/halfutils.c]() - F16C-optimized float16 conversion
- [src/bitutils.c]() - AVX512-optimized bit operations
- [sql/vector--0.8.1.sql]() - Type/operator/function definitions
- [vector.control]() - Extension metadata

**Sources:** [README.md:16-50]()

---

## Query Execution Flow

The following diagram shows how a nearest neighbor query flows through pgvector's components:

**HNSW Query Execution Flow**

```mermaid
sequenceDiagram
    participant SQL["SQL Query"]
    participant Planner["Planner<br/>hnswcostestimate()"]
    participant Scan["hnswbeginscan()"]
    participant Search["HnswSearchLayer()"]
    participant Meta["HnswGetMetaPage()"]
    participant Buf["Buffer Manager"]
    
    SQL->>Planner: SELECT * FROM items<br/>ORDER BY embedding <-> '[1,2,3]'<br/>LIMIT 5
    
    Planner->>Planner: hnswcostestimate()<br/>estimates cost
    Planner->>Scan: Choose index scan
    
    Scan->>Meta: Get entry point
    Meta->>Buf: Read metapage
    Buf-->>Meta: HnswMetaPage
    Meta-->>Scan: entryBlkno, entryOffno
    
    Scan->>Scan: Allocate ef_search queue<br/>(default: 40)
    
    loop hnswgettuple() until LIMIT reached
        Scan->>Search: HnswSearchLayer(query, layer)
        
        loop Descend layers (top to 0)
            Search->>Buf: Read element page
            Search->>Search: Get neighbors from<br/>HnswNeighborTuple
            Search->>Search: Greedy: move to closer<br/>neighbors
            alt At layer 0
                Search->>Search: Expand candidates<br/>to ef_search size
            else Higher layer
                Search->>Search: Find single closest<br/>descend to next layer
            end
        end
        
        Search-->>Scan: Return heap TID
        Scan->>Buf: Fetch heap tuple
        Scan->>Scan: Apply WHERE clause
        
        alt Passes filter
            Scan-->>SQL: Return result
        else Fails filter and iterative_scan
            Scan->>Search: Continue search<br/>get more candidates
        end
    end
    
    SQL-->>SQL: Return result set
```

**Query Execution Stages:**

1. **Planning**: `hnswcostestimate()` in [src/hnsw.c]() calculates estimated cost based on index statistics. Planner compares against sequential scan cost.

2. **Scan Setup**: `hnswbeginscan()` in [src/hnswscan.c]() initializes:
   - Reads metapage with `HnswGetMetaPage()` to get entry point location
   - Allocates priority queue for `ef_search` candidates (default 40)
   - Parses query vector from SQL

3. **Layer Traversal**: `HnswSearchLayer()` implements greedy search:
   - Start at entry point (highest layer)
   - Read element tuple: contains level, heap TIDs, neighbor pointer
   - Read neighbor tuple: contains neighbor index TIDs
   - Calculate distances with `HnswGetDistance()`
   - Move to closer neighbors greedily
   - Descend to next layer when no improvement found
   - At layer 0: expand to `ef_search` candidates

4. **Result Return**: `hnswgettuple()` returns one candidate at a time:
   - Pop closest candidate from queue
   - Fetch heap tuple from buffer manager
   - Executor applies WHERE filters
   - Return to SQL or continue if more needed

5. **Iterative Scan** (v0.8.0+): If `hnsw.iterative_scan` set:
   - `strict_order`: Continue search to maintain exact ordering
   - `relaxed_order`: Allow slight reordering for better recall
   - Auto-expands until `hnsw.max_scan_tuples` reached

**Sources:** [src/hnsw.c](), [src/hnswscan.c](), [README.md:268-286](), [README.md:470-530]()

---

## Version Information and Compatibility

**Current Version:**
- Latest: 0.8.1 (2025-09-04)
- PostgreSQL: 13-19 (including 18 rc1)

**Recent Versions:**

| Version | Date | Key Changes |
|---------|------|-------------|
| 0.8.1 | 2025-09-04 | Postgres 18 rc1, optimized `binary_quantize()` |
| 0.8.0 | 2024-10-30 | Iterative scans (`hnsw.iterative_scan`, `ivfflat.iterative_scan`) |
| 0.7.0 | 2024-04-29 | `halfvec`, `sparsevec`, `bit` indexing, L1 for HNSW, `binary_quantize()` |
| 0.6.0 | 2024-01-29 | Parallel HNSW builds, `vector` storage changed to EXTERNAL |
| 0.5.0 | 2023-08-28 | HNSW added, parallel IVFFlat builds |

**Platform Support:**
- **OS**: Linux, macOS, Windows, FreeBSD
- **CPU**: x86-64, ARM64, i386, PowerPC, RISC-V
- **SIMD**: Runtime dispatch for AVX, F16C, FMA, AVX512

**Sources:** [CHANGELOG.md:1-82](), [README.md:16-50]()

---

## Dimension Limits

| Vector Type | Storage Limit | HNSW Index Limit | IVFFlat Index Limit | Bytes per Element |
|-------------|---------------|------------------|---------------------|-------------------|
| `vector` | 16,000 | 2,000 | 2,000 | 4 (float32) |
| `halfvec` | 16,000 | 4,000 | 4,000 | 2 (float16) |
| `sparsevec` | 16,000 non-zero | 1,000 non-zero | Not supported | 8 per nnz |
| `bit` | 64,000 | 64,000 | 64,000 | 0.125 (1 bit) |

**Workarounds for higher dimensions:**
- Half-precision indexing: `CREATE INDEX ON items USING hnsw ((embedding::halfvec(3)) halfvec_l2_ops)`
- Binary quantization: `CREATE INDEX ON items USING hnsw ((binary_quantize(embedding)::bit(3)) bit_hamming_ops)`
- Subvector indexing: `CREATE INDEX ON items USING hnsw ((subvector(embedding, 1, 3)::vector(3)) vector_cosine_ops)`

**Sources:** [README.md:248-254](), [README.md:368-373](), [README.md:550-562](), [README.md:581-601](), [README.md:636-656]()

---

## Storage Formats

| Type | Storage Formula | Example (3D) | Precision | Notes |
|------|-----------------|--------------|-----------|-------|
| `vector` | `4 × dims + 8` bytes | 20 bytes | float32 | Default, TOAST EXTERNAL |
| `halfvec` | `2 × dims + 8` bytes | 14 bytes | float16 | 50% size reduction, F16C support |
| `sparsevec` | `8 × nnz + 16` bytes | 40 bytes | float32 | Format: `{1:val1,3:val2}/5` |
| `bit` | `dims / 8 + 8` bytes | 9 bytes | 1 bit | 32× compression vs vector |

**Example SQL:**
```sql
-- Standard vector: '[1,2,3]'
CREATE TABLE items (embedding vector(3));

-- Half precision: '[1,2,3]'
CREATE TABLE items (embedding halfvec(3));

-- Sparse: '{1:1.0,3:2.0}/5' means [1.0, 0, 2.0, 0, 0]
CREATE TABLE items (embedding sparsevec(5));

-- Binary: '101' means [1, 0, 1]
CREATE TABLE items (embedding bit(3));
```

**Sources:** [README.md:949-951](), [README.md:987-989](), [README.md:1025-1027](), [README.md:1043-1045]()

---

## Next Steps

To continue learning about pgvector:

1. **Understand the vector types**: Start with [Vector Data Types](#2) to learn about storage formats and conversions
2. **Learn about distance metrics**: See [Distance Functions and Operators](#3) for query patterns
3. **Explore indexing options**: Read [Index Methods](#4) for HNSW and IVFFlat details
4. **Get practical experience**: See [Usage Examples](#5) for common patterns
5. **Optimize performance**: Consult [Index Performance and Tuning](#4.3) for best practices

**Sources:** [README.md:1-1338]()

---

