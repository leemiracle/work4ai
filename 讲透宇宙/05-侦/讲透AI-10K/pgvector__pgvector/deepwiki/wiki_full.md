# Page: Introduction to pgvector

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This document provides a high-level overview of setting up and using pgvector for the first time. It covers prerequisites, the extension activation process, and the basic workflow for storing and querying vector data.

For detailed installation procedures across different platforms, see [Installation](#2.1). For comprehensive examples of basic operations, see [Basic Usage Examples](#2.2). For guidance on creating approximate nearest neighbor indexes, see [Creating Your First Index](#2.3).

## Prerequisites and Compatibility

pgvector requires PostgreSQL version 13 or higher. The extension compiles as a shared library that integrates with PostgreSQL's extension system using the PGXS build framework.

**Supported PostgreSQL Versions**: 13, 14, 15, 16, 17, 18+

**Supported Platforms**:
- Linux (x86-64, ARM, i386, PowerPC, RISC-V)
- macOS (x86-64, ARM)
- Windows (x86-64)

**Key System Requirements**:
- C compiler (GCC, Clang, or MSVC for Windows)
- PostgreSQL development files (`postgresql-server-dev` on Debian/Ubuntu)
- Sufficient `maintenance_work_mem` for index builds (recommended: 8GB+)
- Sufficient `shared_buffers` for query performance (recommended: 25% of server memory)

Sources: [README.md:1-50](), [README.md:1067-1141]()

## Extension Activation Workflow

```mermaid
graph TB
    subgraph "Installation Phase"
        COMPILE["Compile Extension<br/>make && make install"]
        INSTALL_LIB["Install Shared Library<br/>vector.so / vector.dll<br/>to $libdir"]
        INSTALL_SQL["Install SQL Scripts<br/>vector--*.sql<br/>to $sharedir/extension"]
    end
    
    subgraph "Database Activation"
        CREATE_EXT["Execute SQL<br/>CREATE EXTENSION vector"]
        LOAD_LIB["PostgreSQL loads<br/>vector.so via<br/>_PG_init()"]
        EXEC_SQL["Execute<br/>vector--0.8.1.sql"]
    end
    
    subgraph "Available Features"
        TYPES["Vector Types<br/>vector, halfvec<br/>sparsevec, bit"]
        OPERATORS["Distance Operators<br/><->, <#>, <=><br/><+>, <~>, <%>"]
        FUNCTIONS["Functions<br/>l2_distance()<br/>binary_quantize()<br/>l2_normalize()"]
        INDEX_AM["Index Access Methods<br/>hnswhandler<br/>ivfflathandler"]
    end
    
    COMPILE --> INSTALL_LIB
    COMPILE --> INSTALL_SQL
    INSTALL_LIB --> CREATE_EXT
    INSTALL_SQL --> CREATE_EXT
    CREATE_EXT --> LOAD_LIB
    CREATE_EXT --> EXEC_SQL
    LOAD_LIB --> TYPES
    LOAD_LIB --> INDEX_AM
    EXEC_SQL --> TYPES
    EXEC_SQL --> OPERATORS
    EXEC_SQL --> FUNCTIONS
    
    TYPES --> READY["Ready for Use"]
    OPERATORS --> READY
    FUNCTIONS --> READY
    INDEX_AM --> READY
```

When `CREATE EXTENSION vector` is executed, PostgreSQL performs the following operations:

1. **Load Shared Library**: PostgreSQL calls `_PG_init()` in [src/vector.c:1-50]() which registers the extension's type cache invalidation callback
2. **Execute SQL Script**: PostgreSQL runs [sql/vector--0.8.1.sql:1-100]() which creates:
   - Type definitions for `vector`, `halfvec`, `sparsevec`, and `bit` types
   - Input/output functions (`vector_in`, `vector_out`, `vector_recv`, `vector_send`)
   - Distance operators and their operator families
   - Index access method handlers (`hnswhandler`, `ivfflathandler`)
   - Utility functions for vector operations

Sources: [README.md:51-57](), [sql/vector--0.8.1.sql:1-100]()

## Basic Workflow Overview

```mermaid
graph LR
    subgraph "Step 1: Enable Extension"
        ENABLE["CREATE EXTENSION vector"]
    end
    
    subgraph "Step 2: Create Table"
        TABLE["CREATE TABLE items<br/>id bigserial PRIMARY KEY<br/>embedding vector(3)"]
    end
    
    subgraph "Step 3: Insert Data"
        INSERT["INSERT INTO items<br/>embedding VALUES<br/>'[1,2,3]', '[4,5,6]'"]
    end
    
    subgraph "Step 4: Query Data"
        QUERY["SELECT * FROM items<br/>ORDER BY embedding <-> '[3,1,2]'<br/>LIMIT 5"]
    end
    
    subgraph "Step 5: Optional - Add Index"
        INDEX["CREATE INDEX ON items<br/>USING hnsw<br/>embedding vector_l2_ops"]
    end
    
    ENABLE --> TABLE
    TABLE --> INSERT
    INSERT --> QUERY
    QUERY --> INDEX
    INDEX --> QUERY_FAST["Fast Approximate<br/>Nearest Neighbor Search"]
```

Sources: [README.md:51-79](), [README.md:193-246]()

## Quick Start Commands

### Enable the Extension

```sql
CREATE EXTENSION vector;
```

This command must be run once per database. It requires appropriate privileges (typically database owner or superuser).

### Create a Table with Vector Column

```sql
CREATE TABLE items (
    id bigserial PRIMARY KEY,
    embedding vector(3)
);
```

The `vector(3)` type specifies a vector with exactly 3 dimensions. Each vector element is stored as a single-precision floating-point number (4 bytes per dimension).

### Insert Vector Data

```sql
INSERT INTO items (embedding) VALUES 
    ('[1,2,3]'), 
    ('[4,5,6]');
```

Vector literals are specified as text strings in the format `'[dim1,dim2,dim3]'`. The parser is defined in [src/vector.c:100-300]() and validates dimension counts and finite values.

### Query Nearest Neighbors

```sql
SELECT * FROM items 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

The `<->` operator computes L2 (Euclidean) distance. Without an index, this performs exact nearest neighbor search using sequential scan.

Sources: [README.md:51-79](), [README.md:128-149]()

## Vector Type System Overview

```mermaid
graph TB
    subgraph "Type Definitions"
        VECTOR_TYPE["vector type<br/>4 bytes/dimension<br/>Max 16,000 dims"]
        HALFVEC_TYPE["halfvec type<br/>2 bytes/dimension<br/>Max 16,000 dims"]
        SPARSEVEC_TYPE["sparsevec type<br/>8 bytes/nnz element<br/>Max 16,000 nnz"]
        BIT_TYPE["bit type<br/>1 bit/dimension<br/>Built-in Postgres type"]
    end
    
    subgraph "Type Implementation Files"
        VECTOR_C["src/vector.c<br/>vector_in(), vector_out()<br/>vector_recv(), vector_send()"]
        HALFVEC_C["src/halfvec.c<br/>halfvec_in(), halfvec_out()<br/>F16C optimizations"]
        SPARSEVEC_C["src/sparsevec.c<br/>sparsevec_in(), sparsevec_out()<br/>Sparse format parsing"]
    end
    
    subgraph "Storage Formats"
        VEC_STORE["Vector storage:<br/>uint16 dim<br/>uint16 unused<br/>float x[dim]<br/>EXTERNAL TOAST"]
        HALF_STORE["Halfvec storage:<br/>uint16 dim<br/>uint16 unused<br/>uint16 x[dim]<br/>EXTERNAL TOAST"]
        SPARSE_STORE["Sparsevec storage:<br/>int32 dim<br/>int32 nnz<br/>int32 indices[nnz]<br/>float values[nnz]<br/>EXTERNAL TOAST"]
    end
    
    VECTOR_TYPE --> VECTOR_C
    HALFVEC_TYPE --> HALFVEC_C
    SPARSEVEC_TYPE --> SPARSEVEC_C
    
    VECTOR_C --> VEC_STORE
    HALFVEC_C --> HALF_STORE
    SPARSEVEC_C --> SPARSE_STORE
```

The extension provides four vector types, each optimized for different use cases:

| Type | Storage Size | Max Dimensions | Use Case |
|------|--------------|----------------|----------|
| `vector` | 4 bytes/dim + 8 | 16,000 | Standard single-precision vectors |
| `halfvec` | 2 bytes/dim + 8 | 16,000 | Memory-efficient half-precision vectors |
| `sparsevec` | 8 bytes/nnz + 16 | 16,000 nnz | Sparse high-dimensional vectors |
| `bit` | 1 bit/dim + 8 | Unlimited | Binary quantized vectors |

Sources: [README.md:949-1065](), [src/vector.c:1-100](), [src/halfvec.c:1-100](), [src/sparsevec.c:1-100]()

## Distance Operators and Functions

```mermaid
graph TB
    subgraph "Distance Operators"
        L2_OP["<-> operator<br/>L2 distance<br/>Euclidean"]
        IP_OP["<#> operator<br/>Inner product<br/>Negative for ASC order"]
        COS_OP["<=> operator<br/>Cosine distance<br/>Angular similarity"]
        L1_OP["<+> operator<br/>L1 distance<br/>Manhattan/Taxicab"]
        HAM_OP["<~> operator<br/>Hamming distance<br/>Binary vectors"]
        JAC_OP["<%> operator<br/>Jaccard distance<br/>Binary vectors"]
    end
    
    subgraph "Implementation Functions"
        L2_FUNC["l2_distance()<br/>src/vector.c"]
        IP_FUNC["inner_product()<br/>src/vector.c"]
        COS_FUNC["cosine_distance()<br/>src/vector.c"]
        L1_FUNC["l1_distance()<br/>src/vector.c"]
        HAM_FUNC["hamming_distance()<br/>src/bit.c"]
        JAC_FUNC["jaccard_distance()<br/>src/bit.c"]
    end
    
    subgraph "SIMD Optimizations"
        DISPATCH["CPU Dispatch<br/>src/vector.c<br/>Runtime detection"]
        AVX["AVX/FMA path<br/>x86-64 optimized"]
        GENERIC["Generic C path<br/>Portable fallback"]
    end
    
    L2_OP --> L2_FUNC
    IP_OP --> IP_FUNC
    COS_OP --> COS_FUNC
    L1_OP --> L1_FUNC
    HAM_OP --> HAM_FUNC
    JAC_OP --> JAC_FUNC
    
    L2_FUNC --> DISPATCH
    IP_FUNC --> DISPATCH
    COS_FUNC --> DISPATCH
    L1_FUNC --> DISPATCH
    
    DISPATCH --> AVX
    DISPATCH --> GENERIC
```

**Available Distance Functions**:

| Operator | Function Name | Description | Supported Types |
|----------|---------------|-------------|-----------------|
| `<->` | `l2_distance()` | Euclidean distance | vector, halfvec, sparsevec |
| `<#>` | `inner_product()` | Negative inner product | vector, halfvec, sparsevec |
| `<=>` | `cosine_distance()` | Cosine distance (1 - cosine similarity) | vector, halfvec, sparsevec |
| `<+>` | `l1_distance()` | Manhattan distance | vector, halfvec, sparsevec |
| `<~>` | `hamming_distance()` | Hamming distance | bit |
| `<%>` | `jaccard_distance()` | Jaccard distance | bit |

Sources: [README.md:136-178](), [src/vector.c:500-800]()

## Index Access Methods

pgvector provides two approximate nearest neighbor (ANN) index types. Indexes are optional but recommended for large datasets to improve query performance.

### HNSW (Hierarchical Navigable Small World)

- **Implementation**: [src/hnsw.c:1-100](), [src/hnswbuild.c:1-100](), [src/hnswscan.c:1-100]()
- **Structure**: Multi-layer graph with hierarchical navigation
- **Handler Function**: `hnswhandler` defined in [src/hnsw.c:1-50]()
- **Best For**: High recall requirements, queries without heavy filtering
- **Build Time**: Slower than IVFFlat
- **Query Performance**: Better speed-recall tradeoff

### IVFFlat (Inverted File with Flat Compression)

- **Implementation**: [src/ivfflat.c:1-100](), [src/ivfflatbuild.c:1-100](), [src/ivfflatscan.c:1-100]()
- **Structure**: K-means clustering with inverted lists
- **Handler Function**: `ivfflathandler` defined in [src/ivfflat.c:1-50]()
- **Best For**: Fast build times, lower memory requirements
- **Build Time**: Faster than HNSW
- **Query Performance**: Good for less selective queries

Sources: [README.md:204-246](), [README.md:330-373]()

## Configuration Parameters

pgvector introduces several PostgreSQL GUC (Grand Unified Configuration) parameters:

### HNSW Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `hnsw.ef_search` | 40 | Dynamic candidate list size for search |
| `hnsw.iterative_scan` | `off` | Enable iterative scanning (`strict_order`, `relaxed_order`) |
| `hnsw.max_scan_tuples` | 20000 | Maximum tuples to visit during iterative scan |
| `hnsw.scan_mem_multiplier` | 1 | Memory multiplier for scan operations |

### IVFFlat Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ivfflat.probes` | 1 | Number of lists to probe during search |
| `ivfflat.iterative_scan` | `off` | Enable iterative scanning (`relaxed_order`) |
| `ivfflat.max_probes` | - | Maximum probes for iterative scanning |

Sources: [README.md:268-541]()

## Next Steps

- **Installation**: See [Installation](#2.1) for platform-specific installation instructions
- **Basic Operations**: See [Basic Usage Examples](#2.2) for detailed examples of CRUD operations
- **Indexing**: See [Creating Your First Index](#2.3) for guidance on creating HNSW or IVFFlat indexes
- **Performance Tuning**: See [Query Optimization](#6) for advanced query optimization techniques
- **Advanced Features**: See [Advanced Topics](#7) for parallel builds, binary quantization, and CPU optimizations

Sources: [README.md:1-1352]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [README.md](README.md)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [vector.control](vector.control)

</details>



This page documents the installation process for pgvector across different platforms and methods. It covers compiling from source on Unix-like systems and Windows, using pre-built packages, and Docker deployment.

For information about using the extension after installation, see [Basic Usage Examples](#2.2). For building from source as a developer with custom compiler flags, see [Building from Source](#8.1).

---

## Overview

pgvector can be installed through multiple methods depending on your platform and deployment requirements. The extension is compiled as a PostgreSQL extension using either the PGXS (PostgreSQL Extension Build Infrastructure) on Unix-like systems or MSVC on Windows.

**Supported PostgreSQL Versions**: 13 through 19

**Supported Platforms**: Linux (x86-64, ARM, i386), macOS (Intel, ARM), Windows (x86-64)

Sources: [README.md:16-50](), [META.json:13-16](), [vector.control:1-5]()

---

## Installation Methods Overview

pgvector supports multiple installation paths that ultimately deploy the same extension files to PostgreSQL directories.

**Installation Methods**:

| Method | Primary Use Case | Build System |
|--------|------------------|--------------|
| Compile from source (Unix) | Custom builds, development | `make` with PGXS |
| Compile from source (Windows) | Custom builds on Windows | `nmake` with MSVC |
| Package managers | Production systems | Distribution packages |
| Docker | Containerized deployments | Multi-arch images |
| Hosted providers | Managed databases | Pre-installed |

**Installed Components**:
- `vector.so` / `vector.dll` - Shared library containing compiled C code
- `vector.control` - Extension metadata file
- `vector--0.8.1.sql` - SQL definitions for types, functions, operators
- `vector--*--*.sql` - Upgrade scripts between versions
- Header files: `vector.h`, `halfvec.h`, `sparsevec.h`

Sources: [README.md:16-49](), [vector.control:1-5](), [Makefile:6-8](), [Makefile.win:4-6]()

---

## Compiling from Source (Linux and Mac)

### Build Process

The Unix build system uses PostgreSQL's PGXS extension build infrastructure with compiler optimizations for vector operations.

**Makefile Targets and Variables**:

```mermaid
graph TB
    subgraph "Makefile Variables"
        EXTENSION["EXTENSION = vector"]
        EXTVERSION["EXTVERSION = 0.8.1"]
        MODULE_BIG["MODULE_big = vector"]
        OBJS["OBJS = 19 object files"]
        OPTFLAGS["OPTFLAGS = -march=native"]
        PG_CFLAGS["PG_CFLAGS += -ftree-vectorize<br/>-fassociative-math<br/>-fno-signed-zeros<br/>-fno-trapping-math"]
    end
    
    subgraph "PGXS Integration"
        PG_CONFIG["PG_CONFIG ?= pg_config"]
        PGXS_PATH["PGXS := $(shell $(PG_CONFIG) --pgxs)"]
        PGXS_INCLUDE["include $(PGXS)"]
    end
    
    subgraph "Source Files"
        C_SRC["src/*.c<br/>vector.c, hnsw*.c, ivf*.c<br/>halfvec.c, sparsevec.c<br/>bitvec.c, bitutils.c"]
        SQL_SRC["sql/vector.sql"]
        HEADERS["src/*.h<br/>vector.h, halfvec.h, sparsevec.h"]
    end
    
    subgraph "Build Targets"
        ALL["all: sql/vector--0.8.1.sql"]
        SQL_COPY["sql/vector--0.8.1.sql:<br/>cp sql/vector.sql $@"]
        COMPILE["compile .c to .o"]
        LINK["link to vector.so"]
    end
    
    subgraph "Install Target"
        INSTALL_LIB["$(PKGLIBDIR)/vector.so"]
        INSTALL_SQL["$(SHAREDIR)/extension/<br/>vector--*.sql"]
        INSTALL_CTL["$(SHAREDIR)/extension/<br/>vector.control"]
        INSTALL_HDR["$(INCLUDEDIR_SERVER)/<br/>extension/vector/*.h"]
    end
    
    EXTENSION --> MODULE_BIG
    EXTVERSION --> SQL_COPY
    OBJS --> LINK
    OPTFLAGS --> PG_CFLAGS
    
    PG_CONFIG --> PGXS_PATH
    PGXS_PATH --> PGXS_INCLUDE
    
    C_SRC --> COMPILE
    SQL_SRC --> SQL_COPY
    HEADERS --> INSTALL_HDR
    
    ALL --> SQL_COPY
    COMPILE --> LINK
    
    LINK --> INSTALL_LIB
    SQL_COPY --> INSTALL_SQL
```

**Key Build Variables**:

| Variable | Value | Purpose |
|----------|-------|---------|
| `EXTENSION` | `vector` | Extension name |
| `MODULE_big` | `vector` | Shared library name |
| `OBJS` | 19 `.o` files | Object files to link |
| `DATA` | `sql/*--*--*.sql` | Upgrade scripts |
| `DATA_built` | `sql/vector--0.8.1.sql` | Main SQL script |
| `OPTFLAGS` | `-march=native` | CPU optimizations |

Sources: [Makefile:1-53](), [README.md:18-32]()

### Installation Commands

```bash
cd /tmp
git clone --branch v0.8.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
make install  # may need sudo
```

**Key Configuration Variables**:

| Variable | Purpose | Default |
|----------|---------|---------|
| `PG_CONFIG` | Path to pg_config utility | System PATH |
| `OPTFLAGS` | CPU-specific optimizations | `-march=native` |
| `maintenance_work_mem` | Memory for index builds | PostgreSQL default |

Sources: [README.md:22-28](), [Makefile:14-33]()

### Compiler Optimizations

The build system applies aggressive compiler optimizations for vector operations:

**Auto-Vectorization Flags** ([Makefile:30-33]()):
- `-ftree-vectorize`: Enables SIMD vectorization (GCC/Clang)
- `-fassociative-math`: Allows reordering of floating-point operations
- `-fno-signed-zeros`: Treats +0 and -0 as equivalent
- `-fno-trapping-math`: Assumes floating-point operations don't trap

**Platform-Specific Behavior** ([Makefile:14-28]()):
- **Default**: `-march=native` compiles for the current CPU's instruction set
- **macOS ARM**: Disables `-march=native` (no performance difference)
- **PowerPC**: Disables `-march=native` (not supported)

Sources: [Makefile:14-39]()

### Specifying PostgreSQL Installation

For systems with multiple PostgreSQL installations:

```bash
export PG_CONFIG=/Library/PostgreSQL/18/bin/pg_config
make clean
make
sudo --preserve-env=PG_CONFIG make install
```

**Common pg_config Paths**:
- **EDB Installer (macOS)**: `/Library/PostgreSQL/18/bin/pg_config`
- **Homebrew ARM64**: `/opt/homebrew/opt/postgresql@18/bin/pg_config`
- **Homebrew x86-64**: `/usr/local/opt/postgresql@18/bin/pg_config`

Sources: [README.md:1067-1088]()

---

## Compiling from Source (Windows)

### Build Process

Windows builds use NMAKE with Microsoft Visual C++ compiler and different optimization flags than Unix builds.

**Makefile.win Structure**:

```mermaid
graph TB
    subgraph "Build Variables"
        EXTENSION_VAR["EXTENSION = vector"]
        EXTVERSION_VAR["EXTVERSION = 0.8.1"]
        OBJS_VAR["OBJS = 19 .obj files"]
        PGROOT_VAR["PGROOT environment variable"]
        OPTFLAGS_VAR["OPTFLAGS = (empty)"]
        PG_CFLAGS_VAR["PG_CFLAGS = /O2 /fp:fast"]
    end
    
    subgraph "Directory Variables"
        BINDIR["BINDIR = $(PGROOT)\bin"]
        INCLUDEDIR["INCLUDEDIR = $(PGROOT)\include"]
        INCLUDEDIR_SERVER["INCLUDEDIR_SERVER =<br/>$(PGROOT)\include\server"]
        LIBDIR["LIBDIR = $(PGROOT)\lib"]
        PKGLIBDIR["PKGLIBDIR = $(PGROOT)\lib"]
        SHAREDIR["SHAREDIR = $(PGROOT)\share"]
    end
    
    subgraph "Build Rules"
        C_TO_OBJ[".c.obj: $(CC) /c"]
        LINK_RULE["$(SHLIB):<br/>$(CC) $(OBJS) /link /DLL"]
        SQL_COPY["sql\vector--0.8.1.sql:<br/>copy sql\vector.sql"]
    end
    
    subgraph "Build Targets"
        ALL_TARGET["all: vector.dll + SQL"]
        INSTALL_TARGET["install: copy files"]
        INSTALLCHECK["installcheck: pg_regress"]
        UNINSTALL["uninstall: delete files"]
        CLEAN["clean: delete artifacts"]
    end
    
    subgraph "Output Files"
        DLL["vector.dll"]
        LIB["vector.lib"]
        EXP["vector.exp"]
        SQL_BUILT["sql\vector--0.8.1.sql"]
    end
    
    PGROOT_VAR --> BINDIR
    PGROOT_VAR --> INCLUDEDIR
    PGROOT_VAR --> INCLUDEDIR_SERVER
    PGROOT_VAR --> LIBDIR
    PGROOT_VAR --> PKGLIBDIR
    PGROOT_VAR --> SHAREDIR
    
    OBJS_VAR --> LINK_RULE
    PG_CFLAGS_VAR --> C_TO_OBJ
    
    C_TO_OBJ --> OBJS_VAR
    LINK_RULE --> DLL
    LINK_RULE --> LIB
    LINK_RULE --> EXP
    SQL_COPY --> SQL_BUILT
    
    ALL_TARGET --> DLL
    ALL_TARGET --> SQL_BUILT
```

**Key Differences from Unix Build**:

| Aspect | Unix (Makefile) | Windows (Makefile.win) |
|--------|-----------------|------------------------|
| Build tool | `make` | `nmake` |
| Compiler | GCC/Clang | MSVC (`cl.exe`) |
| Object files | `.o` | `.obj` |
| Shared library | `.so` | `.dll` |
| Optimization | `-march=native` | `/O2` |
| Vectorization | `-ftree-vectorize` | `/fp:fast` |
| Config detection | `pg_config` via PGXS | `PGROOT` environment variable |

Sources: [Makefile.win:1-78](), [README.md:34-49]()

### Installation Commands

Run as administrator in `x64 Native Tools Command Prompt for VS [version]`:

```cmd
set "PGROOT=C:\Program Files\PostgreSQL\18"
cd %TEMP%
git clone --branch v0.8.1 https://github.com/pgvector/pgvector.git
cd pgvector
nmake /F Makefile.win
nmake /F Makefile.win install
```

**Build Targets**:
- `nmake /F Makefile.win` - Compile the extension
- `nmake /F Makefile.win install` - Install to PostgreSQL directories
- `nmake /F Makefile.win installcheck` - Run regression tests
- `nmake /F Makefile.win clean` - Remove build artifacts
- `nmake /F Makefile.win uninstall` - Remove installed files

Sources: [README.md:36-47](), [Makefile.win:45-71]()

### MSVC Optimization Flags

The Windows build uses different optimization flags than Unix ([Makefile.win:11-21]()):

| Flag | Purpose |
|------|---------|
| `/O2` | Maximum optimization (speed) |
| `/fp:fast` | Fast floating-point model for auto-vectorization |
| `/Qvec-report:2` | Debug flag to report vectorization (commented out) |

Sources: [Makefile.win:11-21]()

---

## Docker Installation

### Official Images

pgvector provides official multi-architecture Docker images based on the official PostgreSQL images.

**Dockerfile Build Steps**:

```mermaid
graph TB
    subgraph "Build Arguments"
        ARG_PG["ARG PG_MAJOR=17"]
        ARG_DEB["ARG DEBIAN_CODENAME=bookworm"]
    end
    
    subgraph "Base Image"
        FROM["FROM postgres:$PG_MAJOR-$DEBIAN_CODENAME"]
    end
    
    subgraph "Source Acquisition"
        ADD["ADD https://github.com/pgvector/<br/>pgvector.git#v0.8.1 /tmp/pgvector"]
    end
    
    subgraph "RUN Commands"
        APT_UPDATE["apt-get update"]
        APT_INSTALL["apt-get install build-essential<br/>postgresql-server-dev-$PG_MAJOR"]
        MAKE_CLEAN["cd /tmp/pgvector && make clean"]
        MAKE_BUILD["make OPTFLAGS=\"\""]
        MAKE_INSTALL["make install"]
        COPY_DOCS["cp LICENSE README.md<br/>/usr/share/doc/pgvector"]
        APT_REMOVE["apt-get remove build tools"]
        APT_CLEAN["rm -rf /var/lib/apt/lists/*"]
    end
    
    subgraph "Multi-Arch Platforms"
        AMD64["linux/amd64"]
        ARM64["linux/arm64"]
    end
    
    ARG_PG --> FROM
    ARG_DEB --> FROM
    FROM --> ADD
    ADD --> APT_UPDATE
    APT_UPDATE --> APT_INSTALL
    APT_INSTALL --> MAKE_CLEAN
    MAKE_CLEAN --> MAKE_BUILD
    MAKE_BUILD --> MAKE_INSTALL
    MAKE_INSTALL --> COPY_DOCS
    COPY_DOCS --> APT_REMOVE
    APT_REMOVE --> APT_CLEAN
    
    APT_CLEAN --> AMD64
    APT_CLEAN --> ARM64
```

**Makefile Docker Targets**:

| Target | Command | Purpose |
|--------|---------|---------|
| `docker` | `docker build` | Local single-arch build |
| `docker-release` | `docker buildx build --platform linux/amd64,linux/arm64` | Multi-arch bookworm release |
| `docker-release-trixie` | `docker buildx build --platform linux/amd64,linux/arm64` | Multi-arch trixie release |

**Available Tags**: `pg{13-19}-{bookworm,trixie}`, `0.8.1-pg{13-19}-{bookworm,trixie}`

Sources: [Dockerfile:1-24](), [Makefile:73-89](), [README.md:1141-1163]()

### Pulling Images

```bash
docker pull pgvector/pgvector:pg18-bookworm
```

**Available Tags** ([README.md:1151-1163]()):
- `pg{13-19}-bookworm` - Debian Bookworm (stable)
- `pg{13-19}-trixie` - Debian Trixie (testing)
- `0.8.1-pg{13-19}-bookworm` - Version-pinned tags

### Dockerfile Build Process

The Dockerfile uses a portable build configuration ([Dockerfile:8-23]()):

1. **Base Image**: Uses official `postgres:$PG_MAJOR-$DEBIAN_CODENAME`
2. **Source Acquisition**: Clones specific version tag via `ADD https://github.com/pgvector/pgvector.git#v0.8.1`
3. **Build Dependencies**: Installs `build-essential` and `postgresql-server-dev-$PG_MAJOR`
4. **Compilation**: Uses `make OPTFLAGS=""` for portable binaries (no CPU-specific optimizations)
5. **Installation**: Runs `make install` to deploy extension files
6. **Cleanup**: Removes build dependencies and temporary files

**Key Detail**: `OPTFLAGS=""` disables `-march=native` to ensure images work on any CPU architecture.

Sources: [Dockerfile:1-24](), [Makefile:14-15]()

---

## Package Manager Installation

Pre-built packages are available through multiple package management systems.

**Package Availability**:

| Platform | Package Manager | Package Name | Install Command |
|----------|----------------|--------------|-----------------|
| macOS | Homebrew | `pgvector` | `brew install pgvector` |
| macOS | Postgres.app | Pre-installed | N/A |
| Debian/Ubuntu | APT | `postgresql-{13-19}-pgvector` | `apt install postgresql-18-pgvector` |
| RHEL/CentOS | Yum | `pgvector_{13-19}` | `yum install pgvector_18` |
| FreeBSD | pkg | `postgresql{13-19}-pgvector` | `pkg install postgresql18-pgvector` |
| Alpine | APK | `pgvector` | `apk add pgvector` |
| Cross-platform | conda-forge | `pgvector` | `conda install -c conda-forge pgvector` |
| Cross-platform | PGXN | `vector` | `pgxn install vector` |

Sources: [README.md:32](), [README.md:1165-1250]()

**Notes**:
- Replace version numbers (e.g., `18`, `{13-19}`) with your PostgreSQL major version
- Package managers handle dependency resolution and install pre-compiled binaries
- PGXN requires PostgreSQL development files and compiles from source
- conda-forge provides packages for Linux, macOS, and Windows

Sources: [README.md:1165-1250]()

---

## Enabling the Extension

After installation by any method, the extension must be enabled in each database where it will be used:

```sql
CREATE EXTENSION vector;
```

This command:
1. Loads the shared library (`vector.so` or `vector.dll`)
2. Executes the SQL script (`vector--0.8.1.sql`) to register types, functions, and operators
3. Creates extension metadata in `pg_extension` catalog

**Note**: Requires `CREATE` privilege on the database or superuser access.

Sources: [README.md:51-57](), [vector.control:1-5]()

---

## Troubleshooting

### Compilation Issues

#### Missing Header: postgres.h

**Symptom**: `fatal error: postgres.h: No such file or directory`

**Cause**: PostgreSQL development files not installed

**Solution (Ubuntu/Debian)**:
```bash
sudo apt install postgresql-server-dev-18
```

Sources: [README.md:1089-1099]()

#### Missing SDK (macOS)

**Symptom**: `warning: no such sysroot directory` during compilation

**Cause**: PostgreSQL installation references non-existent SDK path

**Solution**: Reinstall PostgreSQL

**Diagnosis**:
```bash
pg_config --cppflags
```

Sources: [README.md:1101-1109]()

#### Mismatched Architecture (Windows)

**Symptom**: `error C2196: case value '4' already used`

**Cause**: Building with wrong command prompt (32-bit instead of 64-bit)

**Solution**: 
1. Use `x64 Native Tools Command Prompt for VS`
2. Clean previous build: `nmake /F Makefile.win clean`
3. Rebuild

Sources: [README.md:1127-1129]()

### Installation Issues

#### Access Denied (Windows)

**Symptom**: Installation fails with "Access is denied"

**Solution**: Run command prompt as administrator

Sources: [README.md:1135-1137]()

#### Permissions (Linux/Mac)

**Symptom**: `make install` fails with permission errors

**Solution**: 
```bash
sudo make install
# or with custom PG_CONFIG
sudo --preserve-env=PG_CONFIG make install
```

Sources: [README.md:27](), [README.md:1076-1079]()

### Portability Issues

#### Illegal Instruction Error

**Symptom**: `Illegal instruction` error when running extension compiled on different machine

**Cause**: Extension compiled with `-march=native` contains CPU-specific instructions

**Solution**: Recompile for portability:
```bash
make OPTFLAGS=""
```

This disables CPU-specific optimizations, creating a binary that works on a wider range of CPUs at the cost of some performance.

Sources: [README.md:1111-1119](), [Makefile:14-15]()

---

## Installation File Locations

After successful installation, files are placed in standard PostgreSQL directories.

**Installed File Locations**:

```mermaid
graph TB
    subgraph "pg_config Variables"
        PKGLIBDIR["PKGLIBDIR<br/>$(pg_config --pkglibdir)"]
        SHAREDIR["SHAREDIR<br/>$(pg_config --sharedir)"]
        INCLUDEDIR_SERVER["INCLUDEDIR_SERVER<br/>$(pg_config --includedir-server)"]
    end
    
    subgraph "vector Extension Files"
        SHLIB["vector.so (Unix)<br/>vector.dll (Windows)"]
        CONTROL["vector.control"]
        SQL_MAIN["vector--0.8.1.sql"]
        SQL_UPGRADE["vector--0.7.0--0.7.1.sql<br/>vector--0.7.1--0.7.2.sql<br/>... (upgrade scripts)"]
        HDR_VECTOR["vector.h"]
        HDR_HALFVEC["halfvec.h"]
        HDR_SPARSEVEC["sparsevec.h"]
    end
    
    SHLIB --> PKGLIBDIR
    CONTROL --> SHAREDIR
    SQL_MAIN --> SHAREDIR
    SQL_UPGRADE --> SHAREDIR
    HDR_VECTOR --> INCLUDEDIR_SERVER
    HDR_HALFVEC --> INCLUDEDIR_SERVER
    HDR_SPARSEVEC --> INCLUDEDIR_SERVER
```

**Path Discovery Commands**:
```bash
pg_config --pkglibdir           # e.g., /usr/lib/postgresql/18/lib
pg_config --sharedir            # e.g., /usr/share/postgresql/18
pg_config --includedir-server   # e.g., /usr/include/postgresql/18/server
```

**Makefile Installation Targets**:
- Unix: `install` target uses PGXS-provided installation rules ([Makefile:53]())
- Windows: `install` target copies files explicitly ([Makefile.win:56-61]())

Sources: [Makefile:51-53](), [Makefile.win:24-32](), [Makefile.win:56-61]()

---

## CI/CD Testing Matrix

The pgvector project uses GitHub Actions to test installation across multiple platforms and PostgreSQL versions:

| Platform | PostgreSQL Versions | Architecture | Build Tool |
|----------|---------------------|--------------|------------|
| Ubuntu 24.04 | 17, 18, 19 | x86-64 | make + GCC |
| Ubuntu 24.04 ARM | 16 | ARM64 | make + GCC |
| Ubuntu 22.04 | 13, 15 | x86-64 | make + GCC |
| Ubuntu 22.04 ARM | 14 | ARM64 | make + GCC |
| macOS 26 | 18 | ARM64 | make + Clang |
| macOS 15 Intel | 14 | x86-64 | make + Clang |
| Windows 2025 | 17 | x86-64 | nmake + MSVC |
| Windows 2022 | 14 | x86-64 | nmake + MSVC |
| Debian i386 | 15 | x86 (32-bit) | make + GCC |

**Additional Testing**:
- **Valgrind**: Memory leak detection on Ubuntu with PostgreSQL 18
- **TAP Tests**: Perl-based integration tests on all platforms

Sources: [.github/workflows/build.yml:1-144]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)

</details>



This page demonstrates fundamental operations with pgvector, including creating tables, inserting vector data, and performing basic queries. These examples cover the core functionality needed to get started with vector similarity search.

**Scope:** This page focuses on basic CRUD operations and simple queries without indexes. For installation instructions, see [Installation](#2.1). For creating indexes to accelerate queries, see [Creating Your First Index](#2.3). For advanced features like binary quantization and subvector indexing, see [Advanced Topics](#7).

---

## Enabling the Extension

Before using pgvector, the extension must be enabled in your database. This operation creates all necessary types, functions, and operators.

```sql
CREATE EXTENSION vector;
```

This command registers the extension and makes available:
- Four vector types: `vector`, `halfvec`, `sparsevec`, `bit`
- Distance operators and functions
- Access methods for indexing (HNSW and IVFFlat)

**Sources:** [README.md:51-57](), [sql/vector.sql:1-262]()

---

## Creating Tables with Vector Columns

pgvector supports four vector types, each optimized for different use cases:

| Type | Storage Size | Precision | Max Dimensions | Use Case |
|------|-------------|-----------|----------------|----------|
| `vector` | 4 bytes/dim + 8 bytes | Single (float32) | 16,000 | Standard embeddings |
| `halfvec` | 2 bytes/dim + 8 bytes | Half (float16) | 16,000 | Memory-efficient storage |
| `sparsevec` | 8 bytes/non-zero + 16 bytes | Single (float32) | 1B dimensions, 16k non-zero | Sparse embeddings |
| `bit` | 1 bit/dim + 8 bytes | Binary | Unlimited | Binary quantized vectors |

### Creating Tables with vector Type

The `vector` type stores single-precision floating-point vectors with a specified number of dimensions.

```sql
-- Create table with fixed-dimension vector column
CREATE TABLE items (
    id bigserial PRIMARY KEY,
    embedding vector(3)
);

-- Create table with variable-dimension vectors
CREATE TABLE embeddings (
    model_id bigint,
    item_id bigint,
    embedding vector,
    PRIMARY KEY (model_id, item_id)
);

-- Add vector column to existing table
ALTER TABLE products ADD COLUMN embedding vector(1536);
```

**Sources:** [README.md:59-93](), [sql/vector.sql:6-30]()

### Creating Tables with halfvec Type

The `halfvec` type uses half-precision (16-bit) floats, reducing memory usage by 50%.

```sql
CREATE TABLE items_half (
    id bigserial PRIMARY KEY,
    embedding halfvec(3)
);
```

**Sources:** [README.md:542-548](), [sql/vector.sql:336-360]()

### Creating Tables with sparsevec Type

The `sparsevec` type efficiently stores sparse vectors with many zero values.

```sql
CREATE TABLE sparse_items (
    id bigserial PRIMARY KEY,
    embedding sparsevec(1000)  -- 1000 total dimensions
);
```

**Sources:** [README.md:603-609](), [sql/vector.sql:693-717]()

### Creating Tables with bit Type

The `bit` type stores binary vectors for quantized representations.

```sql
CREATE TABLE binary_items (
    id bigserial PRIMARY KEY,
    embedding bit(128)
);
```

**Sources:** [README.md:564-571](), [sql/vector.sql:650-668]()

---

## Vector Type System Architecture

```mermaid
graph TB
    subgraph "Input Formats"
        TEXT["Text Literal<br/>'[1,2,3]'<br/>vector_in()"]
        SPARSE_TEXT["Sparse Format<br/>'{1:1.0,3:2.0}/5'<br/>sparsevec_in()"]
        BIT_TEXT["Bit String<br/>'101010'"]
        ARRAY_INT["integer[]<br/>array_to_vector()"]
        ARRAY_FLOAT["real[]<br/>array_to_vector()"]
        ARRAY_DOUBLE["double precision[]<br/>array_to_vector()"]
        BINARY["Binary Protocol<br/>vector_recv()"]
    end
    
    subgraph "Vector Types - Storage Layer"
        VECTOR["vector<br/>4 bytes/dim<br/>STORAGE = external<br/>vl_len_() header"]
        HALFVEC["halfvec<br/>2 bytes/dim<br/>STORAGE = external<br/>float16 encoding"]
        SPARSEVEC["sparsevec<br/>8 bytes/nnz<br/>STORAGE = external<br/>indices + values"]
        BIT["bit<br/>1 bit/dim<br/>STORAGE = plain<br/>PostgreSQL type"]
    end
    
    subgraph "Type Conversions"
        V_TO_H["vector_to_halfvec()"]
        H_TO_V["halfvec_to_vector()"]
        V_TO_S["vector_to_sparsevec()"]
        S_TO_V["sparsevec_to_vector()"]
        H_TO_S["halfvec_to_sparsevec()"]
        S_TO_H["sparsevec_to_halfvec()"]
    end
    
    TEXT --> VECTOR
    BINARY --> VECTOR
    ARRAY_INT --> VECTOR
    ARRAY_FLOAT --> VECTOR
    ARRAY_DOUBLE --> VECTOR
    
    TEXT --> HALFVEC
    ARRAY_INT --> HALFVEC
    
    SPARSE_TEXT --> SPARSEVEC
    ARRAY_INT --> SPARSEVEC
    
    BIT_TEXT --> BIT
    
    VECTOR --> V_TO_H --> HALFVEC
    HALFVEC --> H_TO_V --> VECTOR
    VECTOR --> V_TO_S --> SPARSEVEC
    SPARSEVEC --> S_TO_V --> VECTOR
    HALFVEC --> H_TO_S --> SPARSEVEC
    SPARSEVEC --> S_TO_H --> HALFVEC
```

**Diagram: Vector Type Input and Conversion Flow**

This diagram shows how data enters the system through input functions and how types can be converted. Each type has dedicated input functions (`vector_in`, `halfvec_in`, `sparsevec_in`) and cast functions for type conversions.

**Sources:** [sql/vector.sql:6-30](), [sql/vector.sql:134-171](), [sql/vector.sql:336-360](), [sql/vector.sql:464-513](), [sql/vector.sql:693-717](), [sql/vector.sql:770-825]()

---

## Inserting Vector Data

### Text Format Insertion

The most common method uses text literals with square bracket notation:

```sql
-- Insert vector data
INSERT INTO items (embedding) VALUES 
    ('[1,2,3]'),
    ('[4,5,6]'),
    ('[7,8,9]');

-- Insert halfvec data (same format)
INSERT INTO items_half (embedding) VALUES
    ('[1.5,2.5,3.5]');

-- Insert sparse vector data (format: {index:value,...}/dimensions)
INSERT INTO sparse_items (embedding) VALUES
    ('{1:1.0,3:2.0,5:3.0}/1000'),
    ('{2:4.0,4:5.0}/1000');

-- Insert bit vector data
INSERT INTO binary_items (embedding) VALUES
    ('10101010'),
    ('01010101');
```

**Sources:** [README.md:66-69](), [README.md:97-101](), [README.md:611-615](), [README.md:568-571]()

### Array Casting

Vectors can be created from PostgreSQL arrays using explicit casts:

```sql
-- From integer array
INSERT INTO items (embedding) VALUES
    (ARRAY[1,2,3]::vector(3));

-- From real array
INSERT INTO items (embedding) VALUES
    ('{1.1,2.2,3.3}'::real[]::vector(3));

-- From double precision array
INSERT INTO items (embedding) VALUES
    (ARRAY[1.1,2.2,3.3]::double precision[]::vector(3));
```

**Sources:** [README.md:846-872](), [sql/vector.sql:160-171]()

### Bulk Loading with COPY

For large datasets, use the `COPY` command with binary format for optimal performance:

```sql
-- Binary format loading
COPY items (embedding) FROM STDIN WITH (FORMAT BINARY);
```

The binary protocol uses `vector_recv()` for parsing and is significantly faster than text parsing for large datasets.

**Sources:** [README.md:103-107](), [README.md:678-683](), [sql/vector.sql:17-21]()

### Update and Upsert Operations

```sql
-- Update vector
UPDATE items SET embedding = '[1,2,3]' WHERE id = 1;

-- Upsert (INSERT ... ON CONFLICT)
INSERT INTO items (id, embedding) VALUES (1, '[1,2,3]'), (2, '[4,5,6]')
    ON CONFLICT (id) DO UPDATE SET embedding = EXCLUDED.embedding;

-- Delete vector
DELETE FROM items WHERE id = 1;
```

**Sources:** [README.md:109-126]()

---

## Data Flow for Vector Insertion

```mermaid
graph LR
    subgraph "Input Layer"
        SQL_TEXT["SQL Text<br/>'[1,2,3]'"]
        SQL_ARRAY["SQL Array<br/>ARRAY[1,2,3]"]
        COPY_BIN["COPY BINARY<br/>Binary Stream"]
    end
    
    subgraph "Parser Functions"
        VECTOR_IN["vector_in()<br/>Text parsing"]
        ARRAY_CAST["array_to_vector()<br/>Array conversion"]
        VECTOR_RECV["vector_recv()<br/>Binary deserialization"]
    end
    
    subgraph "Validation"
        CHECK_DIM["Check dimensions<br/>typmod constraint"]
        CHECK_FINITE["Check finite values<br/>No NaN/Infinity"]
    end
    
    subgraph "Storage"
        TOAST["TOAST Management<br/>STORAGE = external<br/>Compression if >2KB"]
        HEAP["Heap Storage<br/>Table pages"]
    end
    
    SQL_TEXT --> VECTOR_IN
    SQL_ARRAY --> ARRAY_CAST
    COPY_BIN --> VECTOR_RECV
    
    VECTOR_IN --> CHECK_DIM
    ARRAY_CAST --> CHECK_DIM
    VECTOR_RECV --> CHECK_DIM
    
    CHECK_DIM --> CHECK_FINITE
    CHECK_FINITE --> TOAST
    TOAST --> HEAP
```

**Diagram: Vector Data Insertion Pipeline**

This diagram illustrates the complete path from SQL input to storage. Text input goes through `vector_in()`, arrays through `array_to_vector()`, and binary data through `vector_recv()`. All paths validate dimensions and ensure finite values before storage.

**Sources:** [sql/vector.sql:8-21](), [sql/vector.sql:134-171](), [README.md:919-923]()

---

## Basic Query Operations

### Nearest Neighbor Search

The core operation in vector search is finding the k-nearest neighbors using distance operators:

```sql
-- L2 distance (Euclidean)
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;

-- Inner product (negative, so lower is more similar)
SELECT * FROM items ORDER BY embedding <#> '[3,1,2]' LIMIT 5;

-- Cosine distance
SELECT * FROM items ORDER BY embedding <=> '[3,1,2]' LIMIT 5;

-- L1 distance (Manhattan/Taxicab)
SELECT * FROM items ORDER BY embedding <+> '[3,1,2]' LIMIT 5;

-- Hamming distance (for bit vectors)
SELECT * FROM binary_items ORDER BY embedding <~> '101' LIMIT 5;

-- Jaccard distance (for bit vectors)
SELECT * FROM binary_items ORDER BY embedding <%> '101' LIMIT 5;
```

**Important:** Without an index, these queries perform sequential scans. See [Creating Your First Index](#2.3) for adding indexes.

**Sources:** [README.md:71-77](), [README.md:130-144](), [sql/vector.sql:174-192]()

### Distance Operators to Functions Mapping

```mermaid
graph TB
    subgraph "SQL Operators"
        OP_L2["<-> operator<br/>L2 distance"]
        OP_IP["<#> operator<br/>Negative inner product"]
        OP_COS["<=> operator<br/>Cosine distance"]
        OP_L1["<+> operator<br/>L1 distance"]
        OP_HAM["<~> operator<br/>Hamming distance"]
        OP_JAC["<%> operator<br/>Jaccard distance"]
    end
    
    subgraph "Distance Functions - vector type"
        FUNC_L2["l2_distance(vector, vector)<br/>C implementation"]
        FUNC_IP["vector_negative_inner_product()<br/>Returns -1 * inner_product"]
        FUNC_COS["cosine_distance(vector, vector)<br/>1 - (a·b)/(||a||*||b||)"]
        FUNC_L1["l1_distance(vector, vector)<br/>Sum of absolute differences"]
    end
    
    subgraph "Distance Functions - bit type"
        FUNC_HAM["hamming_distance(bit, bit)<br/>Count differing bits"]
        FUNC_JAC["jaccard_distance(bit, bit)<br/>1 - (intersection/union)"]
    end
    
    subgraph "Underlying Implementation"
        DIST_C["src/vector.c<br/>VectorDistance functions"]
        BIT_C["src/bit.c<br/>Bit distance calculations"]
    end
    
    OP_L2 --> FUNC_L2
    OP_IP --> FUNC_IP
    OP_COS --> FUNC_COS
    OP_L1 --> FUNC_L1
    OP_HAM --> FUNC_HAM
    OP_JAC --> FUNC_JAC
    
    FUNC_L2 --> DIST_C
    FUNC_IP --> DIST_C
    FUNC_COS --> DIST_C
    FUNC_L1 --> DIST_C
    FUNC_HAM --> BIT_C
    FUNC_JAC --> BIT_C
```

**Diagram: SQL Distance Operators to C Function Mapping**

This diagram shows how SQL operators map to distance functions, which are implemented in C for performance. Each operator has a corresponding function that can be called directly or used in expressions.

**Sources:** [sql/vector.sql:34-44](), [sql/vector.sql:96-103](), [sql/vector.sql:174-192](), [sql/vector.sql:652-668]()

### Direct Distance Calculations

Distance functions can be called directly to retrieve distance values:

```sql
-- Get L2 distance as a column
SELECT id, embedding <-> '[3,1,2]' AS distance 
FROM items
ORDER BY distance;

-- Get inner product (multiply by -1 since <#> returns negative)
SELECT id, (embedding <#> '[3,1,2]') * -1 AS inner_product
FROM items;

-- Get cosine similarity (1 - cosine distance)
SELECT id, 1 - (embedding <=> '[3,1,2]') AS cosine_similarity
FROM items;

-- Use distance functions directly
SELECT id, l2_distance(embedding, '[3,1,2]') AS l2_dist
FROM items;
```

**Sources:** [README.md:159-177](), [sql/vector.sql:34-44]()

### Row-to-Row Comparisons

Compare vectors from different rows:

```sql
-- Find vectors similar to a specific row
SELECT * FROM items 
WHERE id != 1 
ORDER BY embedding <-> (SELECT embedding FROM items WHERE id = 1) 
LIMIT 5;
```

**Sources:** [README.md:146-149]()

### Range Queries

Find all vectors within a specific distance:

```sql
-- Find vectors within distance threshold
SELECT * FROM items WHERE embedding <-> '[3,1,2]' < 5;

-- Combine with ORDER BY and LIMIT to use an index (when present)
SELECT * FROM items 
WHERE embedding <-> '[3,1,2]' < 5 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 10;
```

**Sources:** [README.md:151-158]()

---

## Basic Query Execution Flow

```mermaid
graph TB
    subgraph "Query Entry"
        SQL["SELECT * FROM items<br/>ORDER BY embedding <-> '[3,1,2]'<br/>LIMIT 5"]
    end
    
    subgraph "Query Parsing"
        PARSE["Parser<br/>Parse SQL text"]
        REWRITE["Rewriter<br/>Apply rules"]
    end
    
    subgraph "Query Planning - No Index"
        PLAN["Planner<br/>Generate query plan"]
        SEQ_SCAN["Sequential Scan<br/>Read all rows"]
        SORT["Sort Operation<br/>tuplesort by distance"]
        LIMIT["Limit Node<br/>Return top 5"]
    end
    
    subgraph "Execution - Distance Calculation"
        SCAN_ROWS["Scan Table Rows<br/>Read from heap"]
        CALC_DIST["Calculate Distance<br/>l2_distance(embedding, '[3,1,2]')"]
        COLLECT["Collect & Sort<br/>Maintain top-k heap"]
    end
    
    subgraph "Output"
        RESULT["Result Tuples<br/>5 nearest neighbors"]
    end
    
    SQL --> PARSE
    PARSE --> REWRITE
    REWRITE --> PLAN
    
    PLAN --> SEQ_SCAN
    SEQ_SCAN --> SORT
    SORT --> LIMIT
    
    SEQ_SCAN --> SCAN_ROWS
    SCAN_ROWS --> CALC_DIST
    CALC_DIST --> COLLECT
    
    LIMIT --> RESULT
    COLLECT --> RESULT
```

**Diagram: Sequential Scan Query Execution**

This diagram shows query execution without an index. The planner selects a sequential scan, reading all rows and calculating distances using `l2_distance()`. Results are sorted and limited. With an index (covered in [Creating Your First Index](#2.3)), the execution path changes significantly.

**Sources:** [README.md:698-716](), [sql/vector.sql:34-36]()

---

## Vector Operations

### Arithmetic Operations

Vectors support element-wise arithmetic:

```sql
-- Addition
SELECT '[1,2,3]'::vector + '[4,5,6]'::vector;  -- Result: [5,7,9]

-- Subtraction
SELECT '[4,5,6]'::vector - '[1,2,3]'::vector;  -- Result: [3,3,3]

-- Multiplication (element-wise)
SELECT '[1,2,3]'::vector * '[2,2,2]'::vector;  -- Result: [2,4,6]

-- Concatenation
SELECT '[1,2]'::vector || '[3,4]'::vector;     -- Result: [1,2,3,4]
```

**Sources:** [README.md:953-965](), [sql/vector.sql:63-73](), [sql/vector.sql:194-210]()

### Aggregate Functions

Aggregate vectors across multiple rows:

```sql
-- Calculate average vector
SELECT AVG(embedding) FROM items;

-- Average by group
SELECT category_id, AVG(embedding) AS avg_embedding
FROM items
GROUP BY category_id;

-- Sum vectors
SELECT SUM(embedding) FROM items;
```

The `avg()` aggregate uses `vector_accum()` as the state transition function and `vector_avg()` as the finalization function. It's parallel-safe and can be used in distributed queries.

**Sources:** [README.md:179-191](), [sql/vector.sql:105-130](), [README.md:980-986]()

### Utility Functions

```sql
-- Get number of dimensions
SELECT vector_dims(embedding) FROM items WHERE id = 1;

-- Get Euclidean norm (L2 norm)
SELECT vector_norm(embedding) FROM items WHERE id = 1;

-- Normalize vector to unit length
SELECT l2_normalize(embedding) FROM items WHERE id = 1;

-- Extract subvector (start_pos, length)
SELECT subvector(embedding, 1, 3) FROM items WHERE id = 1;

-- Binary quantization (convert to bit vector)
SELECT binary_quantize(embedding) FROM items WHERE id = 1;
```

**Sources:** [README.md:966-979](), [sql/vector.sql:46-59]()

---

## Vector Operations Architecture

```mermaid
graph TB
    subgraph "Arithmetic Operators"
        ADD["+ operator<br/>vector_add(a, b)"]
        SUB["- operator<br/>vector_sub(a, b)"]
        MUL["* operator<br/>vector_mul(a, b)"]
        CONCAT["|| operator<br/>vector_concat(a, b)"]
    end
    
    subgraph "Aggregate Operations"
        AVG_START["AVG(vector)<br/>State: double precision[]"]
        AVG_ACCUM["vector_accum()<br/>Accumulate sum & count"]
        AVG_FINAL["vector_avg()<br/>Divide by count"]
        SUM_OP["SUM(vector)<br/>vector_add() as SFUNC"]
    end
    
    subgraph "Transformation Functions"
        NORM_L2["l2_normalize(vector)<br/>Scale to unit length"]
        QUANT["binary_quantize(vector)<br/>Convert to bit"]
        SUBVEC["subvector(vector, s, l)<br/>Extract slice"]
    end
    
    subgraph "Inspection Functions"
        DIMS["vector_dims(vector)<br/>Return dimension count"]
        NORM["vector_norm(vector)<br/>Calculate L2 norm"]
    end
    
    subgraph "Implementation Layer"
        C_IMPL["C implementations<br/>src/vector.c<br/>Optimized with SIMD"]
    end
    
    ADD --> C_IMPL
    SUB --> C_IMPL
    MUL --> C_IMPL
    CONCAT --> C_IMPL
    
    AVG_START --> AVG_ACCUM
    AVG_ACCUM --> AVG_FINAL
    AVG_ACCUM --> C_IMPL
    AVG_FINAL --> C_IMPL
    
    SUM_OP --> ADD
    
    NORM_L2 --> C_IMPL
    QUANT --> C_IMPL
    SUBVEC --> C_IMPL
    DIMS --> C_IMPL
    NORM --> C_IMPL
```

**Diagram: Vector Operations and Function Hierarchy**

This diagram shows the relationship between SQL-level operations and their C implementations. Arithmetic operators call corresponding C functions, aggregates use state transition functions, and transformations operate directly on vector data.

**Sources:** [sql/vector.sql:63-73](), [sql/vector.sql:105-130](), [sql/vector.sql:46-59](), [sql/vector.sql:194-210]()

---

## Type-Specific Operations Summary

### Operations by Vector Type

| Operation | vector | halfvec | sparsevec | bit |
|-----------|--------|---------|-----------|-----|
| L2 distance (`<->`) | ✓ | ✓ | ✓ | - |
| Inner product (`<#>`) | ✓ | ✓ | ✓ | - |
| Cosine distance (`<=>`) | ✓ | ✓ | ✓ | - |
| L1 distance (`<+>`) | ✓ | ✓ | ✓ | - |
| Hamming distance (`<~>`) | - | - | - | ✓ |
| Jaccard distance (`<%>`) | - | - | - | ✓ |
| Addition (`+`) | ✓ | ✓ | - | - |
| Subtraction (`-`) | ✓ | ✓ | - | - |
| Multiplication (`*`) | ✓ | ✓ | - | - |
| Concatenation (`\|\|`) | ✓ | ✓ | - | - |
| AVG aggregate | ✓ | ✓ | - | - |
| SUM aggregate | ✓ | ✓ | - | - |
| l2_normalize() | ✓ | ✓ | ✓ | - |
| binary_quantize() | ✓ | ✓ | - | - |
| subvector() | ✓ | ✓ | - | - |

**Sources:** [sql/vector.sql:34-130](), [sql/vector.sql:364-460](), [sql/vector.sql:719-737](), [sql/vector.sql:650-668]()

---

## Common Patterns and Best Practices

### Checking Data Before Queries

```sql
-- Verify extension is installed
SELECT extversion FROM pg_extension WHERE extname = 'vector';

-- Check number of dimensions in a column
SELECT vector_dims(embedding) FROM items LIMIT 1;

-- Count non-null vectors
SELECT COUNT(*) FROM items WHERE embedding IS NOT NULL;

-- Check for invalid vectors (null and zero vectors aren't indexed)
SELECT COUNT(*) FROM items 
WHERE embedding IS NULL OR vector_norm(embedding) = 0;
```

**Sources:** [README.md:1272-1275](), [README.md:927-929]()

### Performance Considerations for Basic Queries

Without indexes, vector queries perform sequential scans. Key factors affecting performance:

1. **Parallel execution:** Increase `max_parallel_workers_per_gather` for faster sequential scans
2. **Vector normalization:** For normalized vectors (like OpenAI embeddings), use inner product (`<#>`) for better performance
3. **TOAST storage:** Large vectors may use out-of-line storage, affecting sequential scan performance

```sql
-- Enable parallel sequential scan
SET max_parallel_workers_per_gather = 4;

-- For normalized vectors, inner product is faster than cosine distance
SELECT * FROM items ORDER BY embedding <#> '[3,1,2]' LIMIT 5;
```

**Sources:** [README.md:704-716](), [README.md:906-916]()

### Next Steps

After mastering these basic operations, proceed to:
- [Creating Your First Index](#2.3) - Add HNSW or IVFFlat indexes to accelerate queries
- [Vector Data Types](#3) - Deep dive into type specifications and conversion rules
- [Distance Functions and Operators](#4) - Understand distance metrics in detail
- [Query Optimization](#6) - Learn about filtering, iterative scans, and re-ranking patterns

**Sources:** [README.md:193-418]()

---

# Page: Creating Your First Index

# Creating Your First Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This page provides a step-by-step guide for creating vector indexes to enable fast similarity search. It covers the basics of both HNSW and IVFFlat index types, including syntax, configuration options, and when to use each method. For detailed information about HNSW internals and advanced configuration, see [HNSW Index](#5.1). For IVFFlat internals, see [IVFFlat Index](#5.2). For installation instructions, see [Installation](#2.1).

**Sources:** [README.md:1-203]()

---

## Exact vs Approximate Search

By default, pgvector performs **exact nearest neighbor search** using sequential scans. This provides perfect recall but becomes slow on large tables.

Adding an index enables **approximate nearest neighbor search** (ANN), which trades some recall for significant speed improvements. Unlike traditional B-tree indexes, you may see different query results after creating a vector index because the search is approximate.

### Query Flow Decision

```mermaid
flowchart TD
    Query["Query with ORDER BY distance LIMIT k"]
    CheckIndex{"Index\navailable?"}
    CheckData{"Table has\nsignificant data?"}
    SeqScan["Sequential Scan\n(Exact Search)\n100% recall"]
    IndexScan["Index Scan\n(Approximate Search)\nFast, ~90-99% recall"]
    
    Query --> CheckIndex
    CheckIndex -->|No| SeqScan
    CheckIndex -->|Yes| CheckData
    CheckData -->|Small table| SeqScan
    CheckData -->|Large table| IndexScan
```

**Sources:** [README.md:195-198]()

---

## Index Types Overview

pgvector supports two index access methods, each implemented through PostgreSQL's Index Access Method API:

| Index Type | Build Speed | Memory Usage | Query Speed | Recall | Training Required | Handler Function |
|------------|-------------|--------------|-------------|--------|-------------------|------------------|
| **HNSW** | Slower | Higher | Faster | Better | No | `hnswhandler` |
| **IVFFlat** | Faster | Lower | Slower | Lower | Yes (k-means) | `ivfflathandler` |

### Index Access Method Registration

```mermaid
graph TB
    SQL["CREATE INDEX USING hnsw/ivfflat"]
    PG_AM["PostgreSQL Access Method API"]
    HNSW_HANDLER["hnswhandler()<br/>Returns IndexAmRoutine"]
    IVF_HANDLER["ivfflathandler()<br/>Returns IndexAmRoutine"]
    
    HNSW_BUILD["hnswbuild()<br/>Index construction"]
    HNSW_INSERT["hnswinsert()<br/>Tuple insertion"]
    HNSW_SCAN["hnswbeginscan()<br/>Query execution"]
    
    IVF_BUILD["ivfflatbuild()<br/>K-means + indexing"]
    IVF_INSERT["ivfflatinsert()<br/>Tuple insertion"]
    IVF_SCAN["ivfflatbeginscan()<br/>Query execution"]
    
    SQL --> PG_AM
    PG_AM -->|"USING hnsw"| HNSW_HANDLER
    PG_AM -->|"USING ivfflat"| IVF_HANDLER
    
    HNSW_HANDLER --> HNSW_BUILD
    HNSW_HANDLER --> HNSW_INSERT
    HNSW_HANDLER --> HNSW_SCAN
    
    IVF_HANDLER --> IVF_BUILD
    IVF_HANDLER --> IVF_INSERT
    IVF_HANDLER --> IVF_SCAN
```

**Sources:** [README.md:204-206](), [README.md:330-332]()

---

## Creating an HNSW Index

HNSW (Hierarchical Navigable Small World) creates a multilayer graph structure. It provides better query performance than IVFFlat but requires more memory during builds.

### Basic Syntax

The general syntax for creating an HNSW index is:

```sql
CREATE INDEX [index_name] ON table_name 
USING hnsw (column_name operator_class) 
[WITH (m = value, ef_construction = value)];
```

### Distance Functions and Operator Classes

Each operator class binds a distance operator to index methods. Create a separate index for each distance function you need:

```sql
-- L2 (Euclidean) distance - uses <-> operator
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- Inner product - uses <#> operator (negative inner product)
CREATE INDEX ON items USING hnsw (embedding vector_ip_ops);

-- Cosine distance - uses <=> operator
CREATE INDEX ON items USING hnsw (embedding vector_cosine_ops);

-- L1 (Manhattan) distance - uses <+> operator
CREATE INDEX ON items USING hnsw (embedding vector_l1_ops);
```

### Operator Class to Distance Function Mapping

```mermaid
graph LR
    OPCLASS["Operator Class<br/>vector_l2_ops"]
    OPERATOR["Distance Operator<br/>&lt;-&gt;"]
    DISTANCE_FUNC["Distance Function<br/>l2_distance()"]
    INDEX_SUPPORT["Index Support Function<br/>vector_l2_distance()"]
    
    OPCLASS --> OPERATOR
    OPERATOR --> DISTANCE_FUNC
    OPCLASS --> INDEX_SUPPORT
```

**Sources:** [README.md:210-234](), [test/sql/hnsw_vector.sql:3-102]()

### Operator Class Mapping by Type

The operator class must match both the column type and distance metric:

| Vector Type | L2 Distance | Inner Product | Cosine | L1 Distance | Hamming | Jaccard |
|-------------|-------------|---------------|---------|-------------|---------|---------|
| `vector` | `vector_l2_ops` | `vector_ip_ops` | `vector_cosine_ops` | `vector_l1_ops` | - | - |
| `halfvec` | `halfvec_l2_ops` | `halfvec_ip_ops` | `halfvec_cosine_ops` | `halfvec_l1_ops` | - | - |
| `sparsevec` | `sparsevec_l2_ops` | `sparsevec_ip_ops` | `sparsevec_cosine_ops` | `sparsevec_l1_ops` | - | - |
| `bit` | - | - | - | - | `bit_hamming_ops` | `bit_jaccard_ops` |

### Index Options

HNSW supports two build-time parameters that cannot be changed after creation:

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
WITH (m = 16, ef_construction = 64);
```

**Parameter Details:**

- **`m`**: Maximum number of connections per layer (default: 16)
  - Valid range: 2-100
  - Higher values improve recall but increase index size and build time
  - Rule of thumb: Use default unless recall is insufficient

- **`ef_construction`**: Size of dynamic candidate list during graph construction (default: 64)
  - Valid range: 4-1000
  - Must be ≥ 2 × m
  - Higher values improve recall at the cost of build time
  - Does not affect index size or query performance

### Dimensional Limits

HNSW supports different dimensional limits based on vector type:

| Type | Maximum Dimensions |
|------|-------------------|
| `vector` | 2,000 |
| `halfvec` | 4,000 |
| `bit` | 64,000 |
| `sparsevec` | 1,000 non-zero elements |

### Complete Example

```sql
-- Create table with vector column
CREATE TABLE documents (
    id bigserial PRIMARY KEY,
    content text,
    embedding vector(1536)
);

-- Insert data (recommended before indexing)
INSERT INTO documents (content, embedding) 
VALUES ('example', '[0.1, 0.2, ...]');

-- Create HNSW index after loading data
CREATE INDEX documents_embedding_hnsw_idx 
ON documents USING hnsw (embedding vector_l2_ops)
WITH (m = 16, ef_construction = 64);

-- Query using the index
SELECT * FROM documents 
ORDER BY embedding <-> '[0.1, 0.2, ...]' 
LIMIT 5;
```

### Test Example Reference

The test suite demonstrates basic index creation and querying:

```sql
-- From test/sql/hnsw_vector.sql
CREATE TABLE t (val vector(3));
INSERT INTO t (val) VALUES ('[0,0,0]'), ('[1,2,3]'), ('[1,1,1]'), (NULL);
CREATE INDEX ON t USING hnsw (val vector_l2_ops);
SELECT * FROM t ORDER BY val <-> '[3,3,3]';
```

Expected output shows index scan returns results ordered by distance:

```
   val   
---------
 [1,2,3]  -- closest to [3,3,3]
 [1,1,1]
 [0,0,0]
```

**Sources:** [README.md:204-264](), [test/sql/hnsw_vector.sql:1-18](), [test/expected/hnsw_vector.out:7-14]()

---

## Creating an IVFFlat Index

IVFFlat (Inverted File with Flat compression) divides vectors into lists using k-means clustering. It builds faster than HNSW but provides lower query performance.

### Basic Syntax

```sql
CREATE INDEX [index_name] ON table_name 
USING ivfflat (column_name operator_class) 
WITH (lists = value);
```

### Critical Requirements

IVFFlat requires data in the table before index creation for k-means clustering:

```sql
-- ❌ WRONG: Creating index on empty table
CREATE TABLE items (embedding vector(1536));
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);
-- Will show: "NOTICE: ivfflat index created with little data"

-- ✓ CORRECT: Load data first
CREATE TABLE items (embedding vector(1536));
INSERT INTO items (embedding) VALUES (...);  -- Load your data
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);
```

### Distance Functions

IVFFlat supports three distance metrics for dense vectors plus Hamming for binary:

```sql
-- L2 distance - uses <-> operator
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);

-- Inner product - uses <#> operator
CREATE INDEX ON items USING ivfflat (embedding vector_ip_ops) WITH (lists = 100);

-- Cosine distance - uses <=> operator
CREATE INDEX ON items USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Hamming distance (for bit vectors) - uses <~> operator
CREATE INDEX ON items USING ivfflat (embedding bit_hamming_ops) WITH (lists = 100);
```

**Note:** IVFFlat does **not** support:
- L1 distance (`<+>`)
- Jaccard distance (`<%>`)
- `sparsevec` type

**Sources:** [README.md:342-366](), [test/sql/ivfflat_vector.sql:3-45]()

### Choosing the Number of Lists

The `lists` parameter determines how many clusters k-means creates:

| Table Size | Recommended Formula | Example |
|------------|-------------------|---------|
| Up to 1M rows | `rows / 1000` | 100,000 rows → 100 lists |
| Over 1M rows | `sqrt(rows)` | 1,000,000 rows → 1,000 lists |

```sql
-- For 100,000 vectors
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);

-- For 10,000,000 vectors
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 3162);
```

More lists = faster queries but lower recall. Adjust based on your speed/recall requirements.

### Dimensional Limits

| Type | Maximum Dimensions |
|------|-------------------|
| `vector` | 2,000 |
| `halfvec` | 4,000 |
| `bit` | 64,000 |

Note: `sparsevec` is **not supported** by IVFFlat.

### Complete Example

```sql
-- Create table and load data
CREATE TABLE products (
    id bigserial PRIMARY KEY,
    name text,
    embedding vector(768)
);

-- Load data first (critical for IVFFlat)
COPY products (name, embedding) FROM STDIN WITH (FORMAT BINARY);

-- Create index with appropriate lists parameter
CREATE INDEX products_embedding_ivfflat_idx 
ON products USING ivfflat (embedding vector_l2_ops) 
WITH (lists = 1000);  -- For ~1M rows

-- Query using the index
SELECT * FROM products 
ORDER BY embedding <-> '[0.1, 0.2, ...]' 
LIMIT 5;
```

### Test Example Reference

The test suite demonstrates IVFFlat creation with minimal lists:

```sql
-- From test/sql/ivfflat_vector.sql
CREATE TABLE t (val vector(3));
INSERT INTO t (val) VALUES ('[0,0,0]'), ('[1,2,3]'), ('[1,1,1]'), (NULL);
CREATE INDEX ON t USING ivfflat (val vector_l2_ops) WITH (lists = 1);
SELECT * FROM t ORDER BY val <-> '[3,3,3]';
```

Expected output shows index scan with list-based search:

```
   val   
---------
 [1,2,3]  -- nearest vector
 [1,2,4]
 [1,1,1]
 [0,0,0]
```

**Sources:** [README.md:330-373](), [test/sql/ivfflat_vector.sql:1-18](), [test/expected/ivfflat_vector.out:7-14]()

---

## Querying with Indexes

Once an index is created, queries automatically use it when appropriate. The query must have `ORDER BY` with a distance operator and `LIMIT`.

### Index Usage Pattern

```sql
-- ✓ Uses index
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;

-- ✓ Uses index with filter
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;

-- ❌ Does NOT use index (missing LIMIT)
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]';

-- ❌ Does NOT use index (expression in ORDER BY)
SELECT * FROM items ORDER BY 1 - (embedding <=> '[3,1,2]') DESC LIMIT 5;
```

### Distance Operator to Index Mapping

The query's distance operator must match the index's operator class for the planner to use the index:

```mermaid
graph TB
    QUERY["Query:<br/>ORDER BY embedding &lt;-&gt; target"]
    PLANNER["PostgreSQL Planner<br/>Cost Estimation"]
    
    INDEX_L2["Index: vector_l2_ops<br/>Supports &lt;-&gt; operator"]
    INDEX_COS["Index: vector_cosine_ops<br/>Supports &lt;=&gt; operator"]
    
    HNSW_SCAN["hnswcostestimate()<br/>Calculate index cost"]
    IVF_SCAN["ivfflatcostestimate()<br/>Calculate index cost"]
    SEQ_SCAN["Sequential Scan<br/>cpu_tuple_cost * rows"]
    
    RESULT["Execute chosen plan"]
    
    QUERY --> PLANNER
    PLANNER --> INDEX_L2
    PLANNER --> INDEX_COS
    
    INDEX_L2 -->|"Match"| HNSW_SCAN
    INDEX_L2 -->|"Match"| IVF_SCAN
    INDEX_COS -->|"No match"| SEQ_SCAN
    
    HNSW_SCAN --> RESULT
    IVF_SCAN --> RESULT
    SEQ_SCAN --> RESULT
```

| Query Operator | Required Operator Class | Distance Type | Implementation |
|----------------|------------------------|---------------|----------------|
| `<->` | `*_l2_ops` | L2 (Euclidean) | `l2_distance()` |
| `<#>` | `*_ip_ops` | Inner product | `inner_product()` |
| `<=>` | `*_cosine_ops` | Cosine | `cosine_distance()` |
| `<+>` | `*_l1_ops` | L1 (Manhattan) | `l1_distance()` |
| `<~>` | `bit_hamming_ops` | Hamming | `hamming_distance()` |
| `<%>` | `bit_jaccard_ops` | Jaccard | `jaccard_distance()` |

**Sources:** [README.md:136-144]()

### Runtime Query Parameters

#### HNSW Query Options

HNSW provides runtime parameters to control the search-accuracy tradeoff:

```sql
-- Increase search quality (default: 40, range: 1-1000)
SET hnsw.ef_search = 100;

-- Use in transaction for single query
BEGIN;
SET LOCAL hnsw.ef_search = 200;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 10;
COMMIT;
```

**Parameter Details:**
- `hnsw.ef_search`: Size of dynamic candidate list during search (default: 40)
  - Valid range: 1-1000
  - Higher values = better recall but slower queries
  - Used by `HnswSearchLayer()` function during graph traversal

#### IVFFlat Query Options

IVFFlat provides runtime parameters to control list probing:

```sql
-- Increase number of lists to probe (default: 1, range: 1-32768)
SET ivfflat.probes = 10;

-- Use in transaction for single query
BEGIN;
SET LOCAL ivfflat.probes = 20;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 10;
COMMIT;
```

**Parameter Details:**
- `ivfflat.probes`: Number of inverted lists to scan (default: 1)
  - Valid range: 1-32768
  - Higher values = better recall but slower queries
  - Setting equal to `lists` provides exact search (planner may choose sequential scan)
  - Used by `GetScanLists()` function to select lists

**Sources:** [README.md:268-286](), [README.md:374-391](), [test/sql/hnsw_vector.sql:99-102](), [test/sql/ivfflat_vector.sql:85-88]()

### Verifying Index Usage

Use `EXPLAIN` to verify the planner chose an index scan:

```sql
EXPLAIN (ANALYZE, BUFFERS) 
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
```

**Example Output - Index Used:**
```
Index Scan using items_embedding_hnsw_idx on items
  Order By: (embedding <-> '[3,1,2]'::vector)
```

**Example Output - Sequential Scan:**
```
Sort
  Sort Key: ((embedding <-> '[3,1,2]'::vector))
  ->  Seq Scan on items
```

### Forcing Index Usage for Testing

```sql
-- Temporarily disable sequential scans
BEGIN;
SET LOCAL enable_seqscan = off;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;
```

This forces the planner to use an index if available. Used in test suite:

**Sources:** [README.md:698-702](), [README.md:896-902](), [test/sql/hnsw_vector.sql:1](), [test/sql/ivfflat_vector.sql:1]()

---

## Index Creation Workflow

```mermaid
flowchart TD
    Start["Start: Need vector similarity search"]
    LoadData["Load data into table"]
    ChooseIndex{"Choose index type"}
    
    HNSW_Create["CREATE INDEX USING hnsw\n(m, ef_construction)"]
    IVF_Create["CREATE INDEX USING ivfflat\n(lists = rows/1000 or sqrt(rows))"]
    
    HNSW_Tune["Tune query:\nhnsw.ef_search"]
    IVF_Tune["Tune query:\nivfflat.probes"]
    
    Test["Test recall and performance"]
    Done["Production ready"]
    
    Start --> LoadData
    LoadData --> ChooseIndex
    
    ChooseIndex -->|"Better recall needed\nHave memory"| HNSW_Create
    ChooseIndex -->|"Faster build needed\nLess memory"| IVF_Create
    
    HNSW_Create --> HNSW_Tune
    IVF_Create --> IVF_Tune
    
    HNSW_Tune --> Test
    IVF_Tune --> Test
    
    Test --> Done
```

**Sources:** [README.md:193-419]()

---

## When to Use Which Index

### Use HNSW When:

- Query performance (speed-recall tradeoff) is critical
- You have sufficient memory for index builds
- You need to build indexes incrementally (no training step)
- You need the best recall at similar query speeds
- You need L1 distance indexing

### Use IVFFlat When:

- Build speed is more important than query speed
- Memory is limited during index creation
- You can load all data before creating the index
- Slightly lower recall is acceptable
- You have a very large dataset (billions of vectors)

### Decision Matrix

| Requirement | HNSW | IVFFlat |
|-------------|------|---------|
| Best recall | ✓ | |
| Fastest queries | ✓ | |
| Fastest builds | | ✓ |
| Lowest memory | | ✓ |
| Incremental builds | ✓ | |
| Supports sparsevec | ✓ | |
| Supports L1 distance | ✓ | |

**Sources:** [README.md:204-206](), [README.md:330-332]()

---

## Performance Considerations

### Build-Time Optimization

Both index types build faster with proper PostgreSQL configuration:

```sql
-- Increase memory for index builds (affects both HNSW and IVFFlat)
SET maintenance_work_mem = '8GB';

-- Enable parallel workers (2 by default)
SET max_parallel_maintenance_workers = 7;  -- plus leader = 8 total

-- May need to increase total worker limit
SET max_parallel_workers = 8;
```

### Build Process Overview

```mermaid
graph TB
    START["CREATE INDEX"]
    
    HNSW_PATH["HNSW Build"]
    HNSW_CHECK{"Graph fits in<br/>maintenance_work_mem?"}
    HNSW_MEM["In-Memory Build<br/>Fast insertion"]
    HNSW_DISK["On-Disk Build<br/>Slower with I/O"]
    HNSW_NOTICE["NOTICE: hnsw graph no longer<br/>fits into maintenance_work_mem"]
    
    IVF_PATH["IVFFlat Build"]
    IVF_KMEANS["K-means Clustering<br/>Sample rows * 50"]
    IVF_ASSIGN["Assign tuples to lists<br/>Parallel workers"]
    IVF_LOAD["Load tuples<br/>Sort by list"]
    
    START -->|"USING hnsw"| HNSW_PATH
    START -->|"USING ivfflat"| IVF_PATH
    
    HNSW_PATH --> HNSW_CHECK
    HNSW_CHECK -->|"Yes"| HNSW_MEM
    HNSW_CHECK -->|"No"| HNSW_NOTICE
    HNSW_NOTICE --> HNSW_DISK
    
    IVF_PATH --> IVF_KMEANS
    IVF_KMEANS --> IVF_ASSIGN
    IVF_ASSIGN --> IVF_LOAD
```

For HNSW, a notice appears when the graph exceeds `maintenance_work_mem`:

```
NOTICE:  hnsw graph no longer fits into maintenance_work_mem after 100000 tuples
DETAIL:  Building will take significantly more time.
HINT:  Increase maintenance_work_mem to speed up builds.
```

This notice is generated by the build phase when switching from in-memory to on-disk construction.

**Sources:** [README.md:287-316](), [README.md:393-402]()

### Best Practices

1. **Load data before indexing**: Creates better indexes and faster builds
2. **Use CONCURRENTLY in production**: Avoids blocking writes
   ```sql
   CREATE INDEX CONCURRENTLY ON items USING hnsw (embedding vector_l2_ops);
   ```
3. **Monitor progress**: Use `pg_stat_progress_create_index` view
   ```sql
   -- HNSW progress
   SELECT phase, round(100.0 * blocks_done / nullif(blocks_total, 0), 1) AS "%" 
   FROM pg_stat_progress_create_index;
   
   -- IVFFlat progress (% only shows during 'loading tuples' phase)
   SELECT phase, round(100.0 * tuples_done / nullif(tuples_total, 0), 1) AS "%" 
   FROM pg_stat_progress_create_index;
   ```
   
   **HNSW Phases:**
   1. `initializing`
   2. `loading tuples`
   
   **IVFFlat Phases:**
   1. `initializing`
   2. `performing k-means`
   3. `assigning tuples`
   4. `loading tuples`

4. **Start with defaults**: Only adjust parameters if recall is insufficient

**Sources:** [README.md:317-323](), [README.md:403-419](), [README.md:690-694]()

### Common Issues

```mermaid
flowchart TD
    Issue["Index not being used?"]
    Check1{"Has ORDER BY\nand LIMIT?"}
    Check2{"Operator matches\nindex op_class?"}
    Check3{"Table is\nlarge enough?"}
    
    Fix1["Add ORDER BY ... LIMIT"]
    Fix2["Create matching index\nor change operator"]
    Fix3["Table too small,\nseq scan is faster"]
    
    Issue --> Check1
    Check1 -->|No| Fix1
    Check1 -->|Yes| Check2
    Check2 -->|No| Fix2
    Check2 -->|Yes| Check3
    Check3 -->|No| Fix3
```

**Sources:** [README.md:287-316](), [README.md:393-402](), [README.md:686-734](), [README.md:880-903]()

---

## Next Steps

After creating your first index:

- **Optimize queries**: See [Query Optimization](#6) for filtering strategies and iterative scans
- **Learn index internals**: See [HNSW Index](#5.1) and [IVFFlat Index](#5.2) for detailed documentation
- **Compare performance**: See [Index Performance and Comparison](#5.3)
- **Handle filters**: See [Filtering Strategies](#6.3) for combining WHERE clauses with similarity search
- **Advanced features**: See [Iterative Scanning](#6.2) for automatic search expansion with filters

**Sources:** [README.md:1-1310]()

---

# Page: Vector Data Types

# Vector Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/halfvec.c](src/halfvec.c)
- [src/halfvec.h](src/halfvec.h)
- [src/sparsevec.h](src/sparsevec.h)
- [src/vector.c](src/vector.c)
- [src/vector.h](src/vector.h)

</details>



## Purpose and Scope

This page introduces the four vector data types provided by pgvector for storing and manipulating embeddings in PostgreSQL. Each type offers different tradeoffs between precision, storage efficiency, and supported operations.

For details on operations and distance functions that work with these types, see [Distance Functions and Operators](#4). For information on how these types are indexed, see [Index Methods](#5).

## Overview of Vector Types

pgvector provides four distinct vector types, each optimized for different use cases:

| Type | Element Type | Storage per Element | Max Dimensions | Primary Use Case |
|------|-------------|---------------------|----------------|------------------|
| `vector` | float32 | 4 bytes | 16,000 | Standard dense vectors with full precision |
| `halfvec` | float16 | 2 bytes | 16,000 | Memory-efficient dense vectors |
| `sparsevec` | float32 (sparse) | 8 bytes per non-zero | 1 billion dim, 16,000 nnz | High-dimensional sparse vectors |
| `bit` | binary | 1 bit | Unlimited | Binary quantized vectors |

Sources: [src/vector.h:1-30](), [src/halfvec.h:1-70](), [src/sparsevec.h:1-40]()

## Type System Architecture

```mermaid
graph TB
    subgraph "Dense Vector Types"
        VECTOR["vector<br/>Vector struct<br/>float32 x[]<br/>VECTOR_MAX_DIM = 16000"]
        HALFVEC["halfvec<br/>HalfVector struct<br/>half x[]<br/>HALFVEC_MAX_DIM = 16000"]
    end
    
    subgraph "Specialized Types"
        SPARSE["sparsevec<br/>SparseVector struct<br/>int32 indices[]<br/>float values[]<br/>SPARSEVEC_MAX_DIM = 1B<br/>SPARSEVEC_MAX_NNZ = 16000"]
        BIT["bit<br/>VarBit (PostgreSQL type)<br/>Binary vectors"]
    end
    
    subgraph "Input Formats"
        TEXT["Text Format<br/>'[1,2,3]'"]
        BINARY["Binary Protocol<br/>COPY BINARY"]
        ARRAY["PostgreSQL Arrays<br/>int4[], float4[], float8[]"]
    end
    
    subgraph "Common Operations"
        IO["I/O Functions<br/>_in(), _out()<br/>_recv(), _send()"]
        TYPMOD["Type Modifier<br/>vector(n)<br/>Dimension validation"]
        VALIDATE["Validation<br/>CheckDim()<br/>CheckElement()"]
    end
    
    TEXT --> VECTOR
    TEXT --> HALFVEC
    TEXT --> SPARSE
    BINARY --> VECTOR
    BINARY --> HALFVEC
    BINARY --> SPARSE
    ARRAY --> VECTOR
    ARRAY --> HALFVEC
    
    VECTOR --> IO
    HALFVEC --> IO
    SPARSE --> IO
    BIT --> IO
    
    VECTOR --> TYPMOD
    HALFVEC --> TYPMOD
    SPARSE --> TYPMOD
    
    VECTOR --> VALIDATE
    HALFVEC --> VALIDATE
    SPARSE --> VALIDATE
```

**Type System Architecture**: This diagram shows the four vector types and their relationship to input formats, I/O processing, and common validation infrastructure.

Sources: [src/vector.h:11-17](), [src/halfvec.h:60-66](), [src/sparsevec.h:15-22]()

## Storage Format and Memory Layout

Each vector type has a specific in-memory and on-disk representation:

```mermaid
graph LR
    subgraph "vector Storage"
        V_HEADER["vl_len_: int32<br/>PostgreSQL varlena header"]
        V_DIM["dim: int16<br/>Number of dimensions"]
        V_UNUSED["unused: int16<br/>Reserved (zero)"]
        V_DATA["x: float[dim]<br/>4 bytes × dim"]
        
        V_HEADER --> V_DIM
        V_DIM --> V_UNUSED
        V_UNUSED --> V_DATA
    end
    
    subgraph "halfvec Storage"
        H_HEADER["vl_len_: int32"]
        H_DIM["dim: int16"]
        H_UNUSED["unused: int16"]
        H_DATA["x: half[dim]<br/>2 bytes × dim"]
        
        H_HEADER --> H_DIM
        H_DIM --> H_UNUSED
        H_UNUSED --> H_DATA
    end
    
    subgraph "sparsevec Storage"
        S_HEADER["vl_len_: int32"]
        S_DIM["dim: int32<br/>Total dimensions"]
        S_NNZ["nnz: int32<br/>Non-zero count"]
        S_UNUSED["unused: int32"]
        S_INDICES["indices: int32[nnz]<br/>4 bytes × nnz"]
        S_VALUES["values: float[nnz]<br/>4 bytes × nnz"]
        
        S_HEADER --> S_DIM
        S_DIM --> S_NNZ
        S_NNZ --> S_UNUSED
        S_UNUSED --> S_INDICES
        S_INDICES --> S_VALUES
    end
```

**Memory Layout**: Each type follows PostgreSQL's varlena structure with a header, dimension metadata, and data payload. The `sparsevec` type stores indices separately from values for efficient sparse representation.

### Size Calculations

The macros define exact storage requirements:

- **vector**: `VECTOR_SIZE(dim) = offsetof(Vector, x) + sizeof(float) * dim`
- **halfvec**: `HALFVEC_SIZE(dim) = offsetof(HalfVector, x) + sizeof(half) * dim`
- **sparsevec**: `SPARSEVEC_SIZE(nnz) = offsetof(SparseVector, indices) + (nnz * 4) + (nnz * 4)`

Sources: [src/vector.h:6](), [src/halfvec.h:55](), [src/sparsevec.h:26-30]()

### Storage Characteristics

All vector types use PostgreSQL's TOAST (The Oversized-Attribute Storage Technique) mechanism when they exceed the inline storage threshold:

- **vector** and **halfvec**: Stored with `EXTERNAL` storage strategy for efficient out-of-line storage
- **sparsevec**: Also uses `EXTERNAL` storage
- **bit**: Uses `PLAIN` storage (standard PostgreSQL bit type)

Large vectors are automatically compressed and stored in TOAST tables when they exceed approximately 2KB.

Sources: Based on varlena structure in [src/vector.h:11-17]()

## Input and Output Formats

### Text Representation

All dense vector types (`vector`, `halfvec`, `sparsevec`) share a similar text input format:

```
'[value1,value2,value3,...]'
```

The parsing logic follows these rules:

1. **Whitespace handling**: Whitespace is allowed before/after brackets and around values
2. **Value parsing**: Uses `strtof()` to parse floating-point values (consistent with PostgreSQL's `float4` type)
3. **Validation**: Checks for NaN and infinity (both rejected)
4. **Dimension validation**: Enforces min/max dimension limits and type modifier constraints

Sources: [src/vector.c:170-275](), [src/halfvec.c:174-280]()

### Text Parsing Flow

```mermaid
graph TB
    INPUT["Input String<br/>'[1.5,2.3,...]'"]
    
    SKIP1["Skip leading whitespace<br/>vector_isspace()"]
    CHECK_OPEN["Check for '['<br/>Error if missing"]
    SKIP2["Skip whitespace"]
    CHECK_EMPTY["Check for ']'<br/>Error: must have ≥1 dim"]
    
    LOOP_START["Parse loop"]
    SKIP3["Skip whitespace"]
    STRTOF["Parse float with strtof()"]
    CHECK_RANGE["Check errno == ERANGE<br/>Check for infinity"]
    CHECK_ELEMENT["CheckElement()<br/>Reject NaN, infinity"]
    STORE["Store value in array"]
    CHECK_SEP["Check separator"]
    COMMA["Found ',' → continue"]
    BRACKET["Found ']' → done"]
    ERROR["Error: invalid syntax"]
    
    VALIDATE["CheckDim()<br/>CheckExpectedDim()<br/>Validate dimension count"]
    RESULT["InitVector(dim)<br/>Copy values to result"]
    
    INPUT --> SKIP1
    SKIP1 --> CHECK_OPEN
    CHECK_OPEN --> SKIP2
    SKIP2 --> CHECK_EMPTY
    CHECK_EMPTY --> LOOP_START
    LOOP_START --> SKIP3
    SKIP3 --> STRTOF
    STRTOF --> CHECK_RANGE
    CHECK_RANGE --> CHECK_ELEMENT
    CHECK_ELEMENT --> STORE
    STORE --> CHECK_SEP
    CHECK_SEP --> COMMA
    CHECK_SEP --> BRACKET
    CHECK_SEP --> ERROR
    COMMA --> LOOP_START
    BRACKET --> VALIDATE
    VALIDATE --> RESULT
```

**Text Parsing Flow**: The `vector_in()` function implements a state machine parser that validates format, parses values, and checks dimension constraints.

Sources: [src/vector.c:170-275](), [src/halfvec.c:174-280]()

### Binary Protocol

The binary format is more compact and efficient for bulk loading:

```
| dim: int16 | unused: int16 | value1 | value2 | ... | valueN |
```

- **vector**: Each value is a 4-byte float (network byte order via `pq_getmsgfloat4()`)
- **halfvec**: Each value is a 2-byte half (network byte order via custom `pq_getmsghalf()`)
- **sparsevec**: Uses int32 for dimensions and nnz, followed by indices array and values array

The `_recv()` and `_send()` functions implement the binary protocol using PostgreSQL's StringInfo buffer API.

Sources: [src/vector.c:368-416](), [src/halfvec.c:36-63](), [src/halfvec.c:365-413]()

## Validation Rules

### Dimension Validation

Each type enforces strict dimension limits through `CheckDim()` and `CheckExpectedDim()` functions:

| Validation | vector | halfvec | sparsevec |
|------------|--------|---------|-----------|
| Minimum dimensions | 1 | 1 | 1 |
| Maximum dimensions | 16,000 | 16,000 | 1,000,000,000 |
| Type modifier check | typmod == -1 or typmod == dim | typmod == -1 or typmod == dim | typmod == -1 or typmod == dim |
| Error code | `ERRCODE_DATA_EXCEPTION` or `ERRCODE_PROGRAM_LIMIT_EXCEEDED` | Same | Same |

Sources: [src/vector.c:89-100](), [src/halfvec.c:93-104]()

### Element Validation

The `CheckElement()` function enforces finite values for all vector types:

- **NaN**: Rejected with `ERRCODE_DATA_EXCEPTION` ("NaN not allowed in vector")
- **Infinity**: Rejected with `ERRCODE_DATA_EXCEPTION` ("infinite value not allowed in vector")

For **halfvec**, specialized functions `HalfIsNan()` and `HalfIsInf()` handle half-precision checking.

Sources: [src/vector.c:106-117](), [src/halfvec.c:109-121]()

## Type Modifiers

Type modifiers allow specifying fixed dimensions at table creation time:

```sql
CREATE TABLE items (
  id serial PRIMARY KEY,
  embedding vector(1536),      -- Fixed 1536 dimensions
  compact halfvec(768),         -- Fixed 768 dimensions
  sparse sparsevec(100000)      -- Fixed 100,000 dimensions (sparse)
);
```

The `_typmod_in()` functions parse and validate type modifiers:

1. Extract integer value from array
2. Check exactly one parameter provided
3. Validate dimension is within allowed range
4. Return dimension as `int32` type modifier

Sources: [src/vector.c:337-363](), [src/halfvec.c:334-360]()

## Type Conversion Infrastructure

```mermaid
graph TB
    subgraph "Conversion Functions"
        V2H["vector_to_halfvec()<br/>Float4ToHalf()"]
        H2V["halfvec_to_vector()<br/>HalfToFloat4()"]
        V2S["sparsevec_to_vector()<br/>Expand to dense"]
        S2H["sparsevec_to_halfvec()<br/>Expand + convert"]
        V2BIT["binary_quantize()<br/>Threshold at 0"]
        H2BIT["halfvec_binary_quantize()<br/>Threshold at 0"]
    end
    
    subgraph "Array Conversions"
        A2V["array_to_vector()<br/>int4[], float4[], float8[], numeric[]"]
        A2H["array_to_halfvec()<br/>Same array types"]
        V2A["vector_to_float4()"]
        H2A["halfvec_to_float4()"]
    end
    
    subgraph "Precision Tradeoffs"
        FULL["Full Precision<br/>vector: float32"]
        HALF["Half Precision<br/>halfvec: float16<br/>50% size reduction"]
        BINARY["Binary<br/>bit: 1 bit<br/>97% size reduction"]
    end
    
    VECTOR["vector"] --> V2H
    HALFVEC["halfvec"] --> H2V
    SPARSE["sparsevec"] --> V2S
    SPARSE --> S2H
    VECTOR --> V2BIT
    HALFVEC --> H2BIT
    
    V2H --> HALFVEC
    H2V --> VECTOR
    V2S --> VECTOR
    S2H --> HALFVEC
    V2BIT --> BIT["bit"]
    H2BIT --> BIT
    
    ARRAY["PostgreSQL Arrays"] --> A2V
    ARRAY --> A2H
    VECTOR --> V2A
    HALFVEC --> H2A
    A2V --> VECTOR
    A2H --> HALFVEC
    V2A --> ARRAY
    H2A --> ARRAY
    
    FULL --> HALF
    FULL --> BINARY
    HALF --> BINARY
```

**Type Conversion Infrastructure**: Conversion functions enable moving between vector types with explicit precision tradeoffs. Array conversions provide interoperability with standard PostgreSQL array types.

Sources: [src/vector.c:535-552](), [src/halfvec.c:532-549](), [src/vector.c:1308-1326](), [src/halfvec.c:1193-1211]()

## halfvec Optimization: F16C and Hardware Support

The `halfvec` type includes sophisticated hardware detection for optimal performance:

```mermaid
graph TB
    HALFVEC_INIT["HalfvecInit()<br/>Called at extension load"]
    
    CHECK_F16C["Check F16C support<br/>CPUID detection"]
    CHECK_FLT16["Check _Float16 support<br/>Compile-time feature"]
    
    F16C_PATH["F16C Intrinsics<br/>_mm_cvtph_ps()<br/>_mm_cvtps_ph()"]
    FLT16_PATH["Native _Float16<br/>Hardware float16 ops"]
    FALLBACK["Software Emulation<br/>Bit manipulation"]
    
    HALFVEC_INIT --> CHECK_F16C
    HALFVEC_INIT --> CHECK_FLT16
    
    CHECK_F16C -->|"F16C available"| F16C_PATH
    CHECK_F16C -->|"Not available"| CHECK_FLT16
    
    CHECK_FLT16 -->|"_Float16 supported"| FLT16_PATH
    CHECK_FLT16 -->|"Not supported"| FALLBACK
```

**halfvec Hardware Optimization**: The type system detects available CPU features and selects the fastest implementation at runtime.

The build system enables these optimizations through preprocessor macros:

- `F16C_SUPPORT`: Defined when `-mf16c` flag is available (x86-64 with F16C instruction set)
- `FLT16_SUPPORT`: Defined when compiler supports `_Float16` type
- `HALFVEC_DISPATCH`: Enables runtime CPU feature detection

Sources: [src/halfvec.h:8-51]()

## Accessor Macros and Helper Functions

Each type provides standardized accessor patterns:

### vector Type

```c
#define VECTOR_SIZE(_dim) (offsetof(Vector, x) + sizeof(float)*(_dim))
#define DatumGetVector(x) ((Vector *) PG_DETOAST_DATUM(x))
#define PG_GETARG_VECTOR_P(x) DatumGetVector(PG_GETARG_DATUM(x))
#define PG_RETURN_VECTOR_P(x) PG_RETURN_POINTER(x)

Vector *InitVector(int dim);  // Allocates and initializes
```

### halfvec Type

```c
#define HALFVEC_SIZE(_dim) (offsetof(HalfVector, x) + sizeof(half)*(_dim))
#define DatumGetHalfVector(x) ((HalfVector *) PG_DETOAST_DATUM(x))
#define PG_GETARG_HALFVEC_P(x) DatumGetHalfVector(PG_GETARG_DATUM(x))
#define PG_RETURN_HALFVEC_P(x) PG_RETURN_POINTER(x)

HalfVector *InitHalfVector(int dim);  // Allocates and initializes
```

### sparsevec Type

```c
// Size depends on number of non-zeros (nnz), not total dimensions
static inline Size SPARSEVEC_SIZE(int nnz) {
    return offsetof(SparseVector, indices) + (nnz * sizeof(int32)) + (nnz * sizeof(float));
}

// Values array comes after indices array
static inline float *SPARSEVEC_VALUES(SparseVector *x) {
    return (float *)(((char *)x) + offsetof(SparseVector, indices) + (x->nnz * sizeof(int32)));
}

SparseVector *InitSparseVector(int dim, int nnz);
```

Sources: [src/vector.h:4-19](), [src/halfvec.h:53-68](), [src/sparsevec.h:7-38]()

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Core Type Structs"
        VECTOR_S["Vector<br/>src/vector.h:11-17<br/>vl_len_, dim, unused, x[]"]
        HALFVEC_S["HalfVector<br/>src/halfvec.h:60-66<br/>vl_len_, dim, unused, x[]"]
        SPARSE_S["SparseVector<br/>src/sparsevec.h:15-22<br/>vl_len_, dim, nnz, unused, indices[]"]
    end
    
    subgraph "I/O Functions - vector"
        V_IN["vector_in()<br/>src/vector.c:172"]
        V_OUT["vector_out()<br/>src/vector.c:285"]
        V_RECV["vector_recv()<br/>src/vector.c:370"]
        V_SEND["vector_send()<br/>src/vector.c:404"]
    end
    
    subgraph "I/O Functions - halfvec"
        H_IN["halfvec_in()<br/>src/halfvec.c:176"]
        H_OUT["halfvec_out()<br/>src/halfvec.c:290"]
        H_RECV["halfvec_recv()<br/>src/halfvec.c:367"]
        H_SEND["halfvec_send()<br/>src/halfvec.c:401"]
    end
    
    subgraph "Validation Functions"
        CHECKDIM["CheckDim()<br/>Validate 1 ≤ dim ≤ MAX"]
        CHECKELEM["CheckElement()<br/>Reject NaN, infinity"]
        CHECKEXP["CheckExpectedDim()<br/>Validate type modifier"]
    end
    
    subgraph "Initialization Functions"
        INITV["InitVector(dim)<br/>src/vector.c:123"]
        INITH["InitHalfVector(dim)<br/>src/halfvec.c:127"]
    end
    
    VECTOR_S --> V_IN
    VECTOR_S --> V_OUT
    VECTOR_S --> V_RECV
    VECTOR_S --> V_SEND
    
    HALFVEC_S --> H_IN
    HALFVEC_S --> H_OUT
    HALFVEC_S --> H_RECV
    HALFVEC_S --> H_SEND
    
    V_IN --> CHECKDIM
    V_IN --> CHECKELEM
    V_IN --> CHECKEXP
    V_IN --> INITV
    
    H_IN --> CHECKDIM
    H_IN --> CHECKELEM
    H_IN --> CHECKEXP
    H_IN --> INITH
```

**Code Entity Mapping**: This diagram maps system concepts to their implementation in the codebase, showing the relationship between data structures and their associated I/O and validation functions.

Sources: [src/vector.h:11-17](), [src/halfvec.h:60-66](), [src/sparsevec.h:15-22](), [src/vector.c:122-134](), [src/halfvec.c:126-138]()

## Summary

pgvector's type system provides four complementary vector types:

1. **vector**: Standard single-precision (float32) dense vectors up to 16,000 dimensions
2. **halfvec**: Half-precision (float16) dense vectors with 50% storage reduction and F16C hardware optimization
3. **sparsevec**: Sparse vectors supporting up to 1 billion dimensions with 16,000 non-zero elements
4. **bit**: Binary vectors for quantized representations

All types integrate with PostgreSQL's type system, support text and binary I/O formats, enforce dimension and element validation, and interoperate through conversion functions. The implementation leverages PostgreSQL's varlena structure for variable-length storage and TOAST for efficient handling of large vectors.

For detailed information about operations on these types, see [Distance Functions and Operators](#4). For indexing strategies, see [Index Methods](#5).

---

# Page: vector Type

# vector Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)
- [src/halfvec.c](src/halfvec.c)
- [src/halfvec.h](src/halfvec.h)
- [src/sparsevec.h](src/sparsevec.h)
- [src/vector.c](src/vector.c)
- [src/vector.h](src/vector.h)

</details>



## Overview

The `vector` type is pgvector's primary data type for storing dense vectors with single-precision (32-bit) floating-point elements. It stores each dimension as a 4-byte `float` value and supports up to 16,000 dimensions (2,000 for indexing).

**Key Characteristics:**
- **Precision**: 32-bit floating-point (IEEE 754 single precision)
- **Storage**: 4 bytes per dimension + 8 byte overhead
- **Dimensions**: 1 to 16,000 (1 to 2,000 for indexes)
- **Element constraints**: No NaN or infinity values allowed

The `vector` type is the default choice for most embedding use cases, offering a balance between precision and storage efficiency. For further storage reduction, consider `halfvec` (page 3.2) which uses half the storage. For extremely sparse high-dimensional vectors, consider `sparsevec` (page 3.3).

**Sources:** [src/vector.h:1-30](), [src/vector.c:85-117]()

## Internal Representation

### Memory Layout

The `vector` type is implemented as a PostgreSQL varlena type with the following structure:

```mermaid
graph LR
    subgraph "Vector Structure (vector.h:11-17)"
        VL["vl_len_<br/>int32<br/>4 bytes"]
        DIM["dim<br/>int16<br/>2 bytes"]
        UNUSED["unused<br/>int16<br/>2 bytes"]
        X["x[0...dim-1]<br/>float[]<br/>4*dim bytes"]
    end
    VL --> DIM
    DIM --> UNUSED
    UNUSED --> X
```

**Sources:** [src/vector.h:11-17]()

| Field | Type | Size | Description |
|-------|------|------|-------------|
| `vl_len_` | `int32` | 4 bytes | Varlena header containing total structure size |
| `dim` | `int16` | 2 bytes | Number of dimensions (1 to 16,000) |
| `unused` | `int16` | 2 bytes | Reserved for future use, always zero |
| `x` | `float[]` | 4 × dim bytes | Array of single-precision float elements |

**Total size:** `4 * dimensions + 8` bytes

### Dimension Constraints

- **Minimum dimensions:** 1
- **Maximum dimensions:** 16,000 (`VECTOR_MAX_DIM`)
- **Maximum dimensions for indexing:** 2,000 (HNSW and IVFFlat)

**Sources:** [src/vector.h:4](), [src/vector.c:85-96]()

### Element Constraints

All vector elements must be finite single-precision floating-point values:
- No `NaN` (Not a Number)
- No `Infinity`
- No `-Infinity`

These constraints are enforced during input parsing, binary reception, and array conversion.

**Sources:** [src/vector.c:99-113]()

## Input/Output Functions

### Textual Representation

#### Input Format (`vector_in`)

The `vector_in` function converts textual representation to internal format. Vectors are represented as comma-separated values enclosed in square brackets:

```
[1.5, 2.0, 3.5]
```

**Parsing process:**

```mermaid
graph TB
    START["Input String"]
    SKIP1["Skip Whitespace"]
    CHECK_OPEN["Check for '['"]
    SKIP2["Skip Whitespace"]
    CHECK_EMPTY["Check for ']'"]
    PARSE_LOOP["Parse Elements"]
    PARSE_FLOAT["Parse Float (strtof)"]
    CHECK_ELEM["Check Element Validity"]
    STORE["Store Element"]
    CHECK_SEP["Check Separator"]
    SKIP3["Skip Whitespace"]
    FINAL["Skip Final Whitespace"]
    CHECK_END["Check End of String"]
    RESULT["Return Vector"]
    
    START --> SKIP1
    SKIP1 --> CHECK_OPEN
    CHECK_OPEN -->|"!= '['"| ERROR1["Error: Must start with ["]
    CHECK_OPEN -->|"== '['"| SKIP2
    SKIP2 --> CHECK_EMPTY
    CHECK_EMPTY -->|"== ']'"| ERROR2["Error: At least 1 dim required"]
    CHECK_EMPTY -->|"!= ']'"| PARSE_LOOP
    PARSE_LOOP --> PARSE_FLOAT
    PARSE_FLOAT --> CHECK_ELEM
    CHECK_ELEM -->|"NaN or Inf"| ERROR3["Error: Element invalid"]
    CHECK_ELEM -->|"Valid"| STORE
    STORE --> SKIP3
    SKIP3 --> CHECK_SEP
    CHECK_SEP -->|"== ','"| PARSE_LOOP
    CHECK_SEP -->|"== ']'"| FINAL
    CHECK_SEP -->|"Other"| ERROR4["Error: Invalid syntax"]
    FINAL --> CHECK_END
    CHECK_END -->|"!= '\\0'"| ERROR5["Error: Junk after ]"]
    CHECK_END -->|"== '\\0'"| RESULT
```

**Key features:**
- Uses `strtof()` for parsing (matching PostgreSQL's `float4in` behavior)
- Whitespace is allowed around elements and separators
- Range checking for overflow/underflow
- Dimension validation against type modifier

**Sources:** [src/vector.c:165-270]()

#### Output Format (`vector_out`)

The `vector_out` function converts internal representation to textual format using the shortest decimal representation:

```mermaid
graph LR
    VEC["Vector Input"]
    ALLOC["Allocate Buffer<br/>FLOAT_SHORTEST_DECIMAL_LEN * dim + 2"]
    OPEN["Append '['"]
    LOOP["For each element"]
    SEP["Append ',' if i > 0"]
    FLOAT["Append float using<br/>float_to_shortest_decimal_bufn"]
    CLOSE["Append ']'"]
    NULL["Append '\\0'"]
    RESULT["Return C String"]
    
    VEC --> ALLOC
    ALLOC --> OPEN
    OPEN --> LOOP
    LOOP --> SEP
    SEP --> FLOAT
    FLOAT --> LOOP
    LOOP -->|"Done"| CLOSE
    CLOSE --> NULL
    NULL --> RESULT
```

**Sources:** [src/vector.c:278-315]()

### Binary Representation

#### Binary Representation

The binary format uses PostgreSQL's binary protocol for `COPY BINARY` operations and network transmission:

| Offset | Field | Type | Description |
|--------|-------|------|-------------|
| 0 | dim | int16 | Number of dimensions |
| 2 | unused | int16 | Reserved (must be 0) |
| 4 | x[0] | float4 | First element |
| 8 | x[1] | float4 | Second element |
| ... | ... | ... | ... |

The `vector_recv` function reads this format, while `vector_send` serializes to it.

**Sources:** [src/vector.c:363-416]()

## Type Modifiers

Type modifiers allow specifying the expected number of dimensions at table creation time:

```sql
CREATE TABLE items (embedding vector(3));
```

### Type Modifier Functions

```mermaid
graph TB
    TYPMOD_IN["vector_typmod_in"]
    PARSE["Parse Array Argument"]
    VALIDATE["Validate:<br/>- Exactly 1 argument<br/>- >= 1 dimension<br/>- <= 16,000 dimensions"]
    RETURN["Return typmod"]
    
    CAST["vector(vector, integer, boolean)"]
    CHECK["CheckExpectedDim:<br/>Compare actual vs expected"]
    PASSTHRU["Return vector"]
    
    TYPMOD_IN --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> RETURN
    
    CAST --> CHECK
    CHECK -->|"Match"| PASSTHRU
    CHECK -->|"Mismatch"| ERROR["Error: dimension mismatch"]
```

**Sources:** [src/vector.c:332-358](), [src/vector.c:417-427]()

## Type Conversions and Casts

### Array to Vector Conversions

The `vector` type supports conversion from PostgreSQL array types using `ASSIGNMENT` cast:

**Supported Array Types Conversion Flow:**

```mermaid
graph TB
    INT4["int4[]"]
    REAL["real[] (float4[])"]
    FLOAT8["double precision[] (float8[])"]
    NUMERIC["numeric[]"]
    
    FUNC["array_to_vector"]
    
    VEC["vector"]
    
    INT4 -->|"ASSIGNMENT cast"| FUNC
    REAL -->|"ASSIGNMENT cast"| FUNC
    FLOAT8 -->|"ASSIGNMENT cast"| FUNC
    NUMERIC -->|"ASSIGNMENT cast"| FUNC
    
    FUNC --> VEC
```

The `array_to_vector` function validates the array is 1-dimensional with no nulls, converts each element to single-precision float, and validates all elements are finite.

**Example:**
```sql
-- Explicit cast
SELECT ARRAY[1,2,3]::vector;

-- Implicit in INSERT
INSERT INTO items (embedding) VALUES (ARRAY[1.0, 2.0, 3.0]);
```

**Sources:** [src/vector.c:437-506](), [sql/vector.sql:160-170]()

### Vector to Array Conversion

Convert `vector` back to `real[]` array:

```sql
SELECT embedding::real[] FROM items;
```

Cast type: `IMPLICIT` (automatic conversion)

**Sources:** [src/vector.c:511-530](), [sql/vector.sql:157-158]()

### Cross-Type Vector Conversions

**Vector Type Conversions:**

```mermaid
graph LR
    VEC["vector<br/>(4 bytes/dim)"]
    HALF["halfvec<br/>(2 bytes/dim)"]
    SPARSE["sparsevec<br/>(8 bytes/nnz)"]
    
    VEC <-->|"halfvec_to_vector<br/>vector_to_halfvec<br/>(IMPLICIT)"| HALF
    VEC <-->|"sparsevec_to_vector<br/>vector_to_sparsevec<br/>(IMPLICIT)"| SPARSE
```

Conversions between vector types are bi-directional with `IMPLICIT` or `ASSIGNMENT` cast contexts. See pages 3.2 (halfvec) and 3.3 (sparsevec) for details.

**Sources:** [src/vector.c:535-552](), [src/vector.c:1308-1326](), [sql/vector.sql:154-155, 493-498]()

## Distance Functions

The `vector` type supports four distance metrics through operator and function interfaces:

**Distance Operators:**

| Operator | Distance Metric | Function | Use Case |
|----------|----------------|----------|----------|
| `<->` | L2 (Euclidean) | `l2_distance` | General-purpose similarity |
| `<#>` | Negative inner product | `inner_product` | Maximum similarity search |
| `<=>` | Cosine distance | `cosine_distance` | Normalized similarity |
| `<+>` | L1 (Manhattan) | `l1_distance` | Sparse or high-dim data |

**Example Usage:**
```sql
-- Find nearest neighbors using L2 distance
SELECT * FROM items ORDER BY embedding <-> '[1,2,3]' LIMIT 5;

-- Find maximum inner product
SELECT * FROM items ORDER BY embedding <#> '[1,2,3]' LIMIT 5;
```

**Note:** The `<#>` operator returns the **negative** inner product to enable ascending order index scans in PostgreSQL.

Each distance function implementation uses auto-vectorized loops and CPU-specific optimizations (see page 7.4 for details). For complete details on distance metrics and their mathematical properties, see page 4.1. For implementation details including SIMD optimizations, see page 4.2.

**Sources:** [src/vector.c:554-744](), [sql/vector.sql:34-44, 174-192]()

## Vector Operations

### Arithmetic Operators

**Element-wise Binary Operations:**

| Operator | Function | Operation | Example |
|----------|----------|-----------|---------|
| `+` | `vector_add` | Element-wise addition | `'[1,2]'::vector + '[3,4]'::vector` → `[4,6]` |
| `-` | `vector_sub` | Element-wise subtraction | `'[5,7]'::vector - '[2,3]'::vector` → `[3,4]` |
| `*` | `vector_mul` | Element-wise multiplication | `'[2,3]'::vector * '[4,5]'::vector` → `[8,15]` |
| `||` | `vector_concat` | Concatenation | `'[1,2]'::vector || '[3,4]'::vector` → `[1,2,3,4]` |

All arithmetic operations validate matching dimensions (except concatenation), allocate a result vector, and check for overflow/underflow conditions.

**Sources:** [src/vector.c:818-941](), [sql/vector.sql:194-210]()

### Utility Functions

**Available Utility Functions:**

| Function | Returns | Description | Example |
|----------|---------|-------------|---------|
| `vector_dims(vector)` | `integer` | Number of dimensions | `vector_dims('[1,2,3]'::vector)` → `3` |
| `vector_norm(vector)` | `float8` | L2 norm (Euclidean length) | `vector_norm('[3,4]'::vector)` → `5.0` |
| `l2_normalize(vector)` | `vector` | Normalize to unit length | `l2_normalize('[3,4]'::vector)` → `[0.6, 0.8]` |
| `binary_quantize(vector)` | `bit` | Convert to binary (1 bit/dim) | `binary_quantize('[1,-2,3]'::vector)` → `'101'::bit` |
| `subvector(vector, int, int)` | `vector` | Extract subvector | `subvector('[1,2,3,4]'::vector, 2, 2)` → `[2,3]` |

**Notes:**
- `l2_normalize` returns a zero vector if the input has zero norm
- `binary_quantize` maps positive values to `1`, non-positive to `0`
- `subvector` uses 1-based indexing (SQL convention)

**Sources:** [src/vector.c:749-1019](), [sql/vector.sql:46-59]()

## Comparison and Ordering

The `vector` type supports standard comparison operators for B-tree indexing and sorting:

**Supported Comparison Operators:** `<`, `<=`, `=`, `<>`, `>=`, `>`

**Comparison Semantics:**
1. Lexicographic comparison: compares elements left-to-right
2. If all common elements are equal, shorter vectors compare less than longer vectors

**Example:**
```sql
-- Sorting vectors
SELECT * FROM items ORDER BY embedding;

-- Equality check
SELECT * FROM items WHERE embedding = '[1,2,3]';
```

The `vector_ops` B-tree operator class is the DEFAULT for the `vector` type.

**Sources:** [src/vector.c:1024-1137](), [sql/vector.sql:212-290]()

## Aggregate Functions

The `vector` type supports two aggregate functions:

**AVG Aggregate - Component-wise Average:**

```mermaid
graph LR
    INPUT["Input Vectors"]
    ACCUM["vector_accum<br/>(accumulate sums)"]
    STATE["State: double precision[]<br/>[count, sum1, sum2, ...]"]
    COMBINE["vector_combine<br/>(parallel merge)"]
    FINAL["vector_avg<br/>(divide by count)"]
    RESULT["Averaged Vector"]
    
    INPUT --> ACCUM
    ACCUM --> STATE
    STATE --> COMBINE
    COMBINE --> STATE
    STATE --> FINAL
    FINAL --> RESULT
```

**Example:**
```sql
-- Average embeddings by category
SELECT category, AVG(embedding) 
FROM items 
GROUP BY category;
```

**SUM Aggregate - Component-wise Sum:**
```sql
-- Sum embeddings
SELECT SUM(embedding) FROM items;
```

Both aggregates are parallel-safe and use overflow checking. The `AVG` aggregate uses `double precision` for intermediate state to maintain precision.

**Sources:** [src/vector.c:1142-1303](), [sql/vector.sql:116-130]()

## Indexing Support

The `vector` type supports both IVFFlat and HNSW index access methods with multiple distance metrics:

**Index Access Methods and Operator Classes:**

| Index Type | Operator Class | Distance Metric | Operator |
|------------|----------------|-----------------|----------|
| IVFFlat | `vector_l2_ops` (DEFAULT) | L2 distance | `<->` |
| IVFFlat | `vector_ip_ops` | Inner product | `<#>` |
| IVFFlat | `vector_cosine_ops` | Cosine distance | `<=>` |
| HNSW | `vector_l2_ops` | L2 distance | `<->` |
| HNSW | `vector_ip_ops` | Inner product | `<#>` |
| HNSW | `vector_cosine_ops` | Cosine distance | `<=>` |
| HNSW | `vector_l1_ops` | L1 distance | `<+>` |

**Example:**
```sql
-- Create HNSW index with L2 distance (default)
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- Create IVFFlat index with cosine distance
CREATE INDEX ON items USING ivfflat (embedding vector_cosine_ops);
```

For detailed information on operator classes and their functions, see page 4.3. For index implementation details, see pages 5.1 (HNSW) and 5.2 (IVFFlat).

**Sources:** [sql/vector.sql:292-332]()

## Performance Optimizations

### SIMD and CPU Dispatching

Distance calculations and arithmetic operations use auto-vectorized loops and CPU feature detection:

**Auto-vectorization Example:**
```c
/* Auto-vectorized - compiler uses SIMD instructions */
for (int i = 0; i < dim; i++)
{
    float diff = ax[i] - bx[i];
    distance += diff * diff;
}
```

**CPU Feature Optimizations:**
- `target_clones` attribute enables multi-versioned functions (GNU/Linux)
- Runtime dispatch selects FMA code path when available
- Compiler auto-vectorization uses SSE/AVX/AVX2/AVX-512 instructions
- Build system can use `-march=native` for architecture-specific optimization

For detailed information on CPU optimization and dispatching mechanisms, see page 7.4.

**Sources:** [src/vector.c:36-40, 554-612]()

## Storage Characteristics

### Storage Class

The `vector` type uses `STORAGE = external`:
- Not stored inline in the table's main heap (for most cases)
- Stored in TOAST (The Oversized-Attribute Storage Technique)
- Prevents compression (external vs. extended)
- Optimizes for performance over compression

**Sources:** [sql/vector.sql:23-30]()

### Memory Footprint Examples

| Dimensions | Storage Size | Example Use Case |
|------------|--------------|------------------|
| 128 | 520 bytes | Small embeddings |
| 384 | 1,544 bytes | Sentence embeddings |
| 768 | 3,080 bytes | BERT-style models |
| 1536 | 6,152 bytes | OpenAI embeddings |
| 2000 | 8,008 bytes | Maximum for indexing |

**Sources:** [README.md:944]()

---

# Page: halfvec Type

# halfvec Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)
- [src/bitvec.c](src/bitvec.c)
- [src/halfutils.c](src/halfutils.c)
- [src/halfutils.h](src/halfutils.h)
- [src/halfvec.c](src/halfvec.c)
- [src/halfvec.h](src/halfvec.h)
- [src/sparsevec.h](src/sparsevec.h)
- [src/vector.c](src/vector.c)
- [src/vector.h](src/vector.h)

</details>



The `halfvec` type provides half-precision (16-bit floating point) vector storage for memory-efficient similarity search. It reduces storage size by 50% compared to the standard `vector` type while maintaining acceptable precision for most machine learning applications. This type is particularly useful when working with large-scale vector datasets where memory is a constraint.

For the standard single-precision vector type, see [vector Type](#3.1). For sparse vectors, see [sparsevec Type](#3.3). For binary vectors, see [bit Type](#3.4).

---

## Data Structure and Storage Format

The `halfvec` type stores vectors using IEEE 754 half-precision (binary16) floating point format, consuming 2 bytes per dimension instead of 4 bytes for standard vectors.

### HalfVector Structure

```mermaid
graph TB
    subgraph "HalfVector Memory Layout"
        HEADER["vl_len_<br/>(int32, 4 bytes)<br/>varlena header"]
        DIM["dim<br/>(int16, 2 bytes)<br/>number of dimensions"]
        UNUSED["unused<br/>(int16, 2 bytes)<br/>reserved, always 0"]
        DATA["x[dim]<br/>(half, 2*dim bytes)<br/>half-precision elements"]
    end
    
    HEADER --> DIM
    DIM --> UNUSED
    UNUSED --> DATA
    
    SIZE["Total Size = 8 + 2*dim bytes"]
    DATA -.-> SIZE
```

**HalfVector Structure Definition**

The structure is defined in [src/halfvec.h:60-66]():

- `vl_len_`: PostgreSQL varlena header (managed by VARSIZE macros)
- `dim`: Number of dimensions (1 to `HALFVEC_MAX_DIM` = 16000)
- `unused`: Reserved field, always zero
- `x`: Flexible array of `half` elements (2 bytes each)

The storage strategy uses `STORAGE = external` in PostgreSQL, forcing TOAST for vectors that would otherwise be inlined. This is consistent with the `vector` type design.

**Sources:** [src/halfvec.h:1-71](), [sql/vector.sql:353-360]()

---

## Half-Precision Floating Point Format

The `half` type uses one of three representations depending on platform and compiler support:

### Type Definitions

```mermaid
graph LR
    subgraph "Half Type Selection"
        COMPILE["Compile Time<br/>Platform Detection"]
        F16C["F16C_SUPPORT<br/>defined"]
        FLT16["FLT16_SUPPORT<br/>defined"]
        UINT16["Neither defined"]
        
        COMPILE --> F16C
        COMPILE --> FLT16
        COMPILE --> UINT16
        
        F16C --> TYPE_F16C["half = uint16<br/>Hardware F16C<br/>instructions"]
        FLT16 --> TYPE_FLT16["half = _Float16<br/>Compiler native<br/>float16 type"]
        UINT16 --> TYPE_UINT16["half = uint16<br/>Software<br/>emulation"]
    end
```

The type selection is determined in [src/halfvec.h:38-51]():

1. **F16C_SUPPORT**: When `__F16C__` is defined, uses hardware F16C instructions with `uint16` storage
2. **FLT16_SUPPORT**: When `__FLT16_MAX__` is available, uses compiler's native `_Float16` type
3. **Fallback**: Uses `uint16` with software conversion routines

### Half-Precision Format Characteristics

| Property | Value |
|----------|-------|
| Size | 2 bytes (16 bits) |
| Sign bits | 1 |
| Exponent bits | 5 |
| Mantissa bits | 10 |
| Maximum value | 65504 (`HALF_MAX`) |
| Precision | ~3 decimal digits |
| Range | ±5.96×10⁻⁸ to ±65504 |

**Sources:** [src/halfvec.h:38-51](), [src/halfutils.h:20-64]()

---

## CPU Optimizations and Runtime Dispatch

The `halfvec` type includes optimized distance computation using F16C/AVX/FMA instructions on x86-64 platforms.

### CPU Feature Detection and Dispatch

```mermaid
graph TB
    subgraph "Initialization - HalfvecInit()"
        INIT["HalfvecInit()<br/>Called at extension load"]
        CHECK["SupportsCpuFeature()<br/>Check AVX, F16C, FMA"]
        
        INIT --> CHECK
    end
    
    subgraph "Function Pointer Assignment"
        CHECK -->|"Supported"| F16C_IMPL["Assign F16C<br/>implementations"]
        CHECK -->|"Not Supported"| DEFAULT_IMPL["Assign default<br/>implementations"]
        
        F16C_IMPL --> PTR_L2["HalfvecL2SquaredDistance<br/>→ ...F16c()"]
        F16C_IMPL --> PTR_IP["HalfvecInnerProduct<br/>→ ...F16c()"]
        F16C_IMPL --> PTR_COS["HalfvecCosineSimilarity<br/>→ ...F16c()"]
        F16C_IMPL --> PTR_L1["HalfvecL1Distance<br/>→ ...F16c()"]
        
        DEFAULT_IMPL --> PTR_L2_D["HalfvecL2SquaredDistance<br/>→ ...Default()"]
        DEFAULT_IMPL --> PTR_IP_D["HalfvecInnerProduct<br/>→ ...Default()"]
        DEFAULT_IMPL --> PTR_COS_D["HalfvecCosineSimilarity<br/>→ ...Default()"]
        DEFAULT_IMPL --> PTR_L1_D["HalfvecL1Distance<br/>→ ...Default()"]
    end
    
    subgraph "Distance Computation"
        CALL["Distance function called"]
        DISPATCH["Indirect call through<br/>function pointer"]
        EXECUTE["Execute optimized or<br/>default implementation"]
        
        CALL --> DISPATCH
        DISPATCH --> EXECUTE
    end
```

**CPU Feature Detection**

The runtime dispatch mechanism checks CPU features at extension initialization [src/halfutils.c:278-300]():

1. `_PG_init()` calls `HalfvecInit()` [src/vector.c:52-59]()
2. `HalfvecInit()` calls `SupportsCpuFeature()` to check for:
   - `CPU_FEATURE_AVX` (bit 28)
   - `CPU_FEATURE_F16C` (bit 29)
   - `CPU_FEATURE_FMA` (bit 12)
3. If all features are present, F16C-optimized functions are assigned to function pointers
4. Otherwise, default (auto-vectorized) implementations are used

### F16C Optimized Implementation Example

The F16C implementation processes 8 half-precision values at once using AVX registers [src/halfutils.c:46-78]():

- Loads 128-bit chunks (8 halfs) using `_mm_loadu_si128`
- Converts to float using `_mm256_cvtph_ps` (hardware F16C instruction)
- Performs vectorized operations with FMA instructions
- Accumulates results in AVX registers
- Handles remaining elements with scalar code

**Sources:** [src/halfutils.c:1-301](), [src/halfutils.h:1-264](), [src/halfvec.h:8-36]()

---

## Type I/O and Conversions

### Input and Output Functions

```mermaid
graph TB
    subgraph "Text Input - halfvec_in()"
        TEXT_IN["Text input:<br/>'[1.5,2.3,3.1]'"]
        PARSE["Parse text<br/>strtof()"]
        CONVERT["Float4ToHalfUnchecked()<br/>Convert to half"]
        VALIDATE["CheckElement()<br/>Validate NaN/Inf"]
        RESULT_IN["HalfVector<br/>result"]
        
        TEXT_IN --> PARSE
        PARSE --> CONVERT
        CONVERT --> VALIDATE
        VALIDATE --> RESULT_IN
    end
    
    subgraph "Text Output - halfvec_out()"
        VEC_OUT["HalfVector<br/>input"]
        TO_FLOAT["HalfToFloat4()<br/>Convert each element"]
        FORMAT["float_to_shortest_decimal_bufn()<br/>Format as text"]
        RESULT_OUT["Text output:<br/>'[1.5,2.3,3.1]'"]
        
        VEC_OUT --> TO_FLOAT
        TO_FLOAT --> FORMAT
        FORMAT --> RESULT_OUT
    end
    
    subgraph "Binary I/O"
        BIN_RECV["halfvec_recv()<br/>COPY BINARY input"]
        BIN_SEND["halfvec_send()<br/>COPY BINARY output"]
        
        BIN_RECV -.->|"pq_getmsghalf()"| MSG_HALF["Read 2-byte<br/>half values"]
        BIN_SEND -.->|"pq_sendhalf()"| SEND_HALF["Write 2-byte<br/>half values"]
    end
```

**Text Format**

Input and output use the same textual format as `vector` [src/halfvec.c:174-280](), [src/halfvec.c:288-329]():
- Input: `'[1.5,2.3,3.1]'` parsed with `strtof()`
- Output: Elements converted to float and formatted with shortest decimal representation
- Validation: NaN and infinity are rejected during input

**Binary Protocol**

The binary format [src/halfvec.c:365-413]() consists of:
1. Dimension count (int16)
2. Unused field (int16, must be 0)
3. Half-precision values (2 bytes each)

### Type Conversions

```mermaid
graph TB
    subgraph "Type Conversion Graph"
        HALFVEC["halfvec"]
        VECTOR["vector"]
        SPARSEVEC["sparsevec"]
        ARRAYS["PostgreSQL Arrays<br/>int4[], float4[], float8[], numeric[]"]
        
        HALFVEC <-->|"IMPLICIT<br/>vector_to_halfvec<br/>halfvec_to_vector"| VECTOR
        HALFVEC <-->|"IMPLICIT/ASSIGNMENT<br/>halfvec_to_sparsevec<br/>sparsevec_to_halfvec"| SPARSEVEC
        HALFVEC -->|"ASSIGNMENT<br/>halfvec_to_float4"| ARRAYS
        ARRAYS -->|"ASSIGNMENT<br/>array_to_halfvec"| HALFVEC
    end
```

**Conversion Functions**

| Source | Target | Function | Cast Type | Implementation |
|--------|--------|----------|-----------|----------------|
| `halfvec` | `vector` | `halfvec_to_vector()` | ASSIGNMENT | [src/vector.c:535-552]() |
| `vector` | `halfvec` | `vector_to_halfvec()` | IMPLICIT | [src/halfvec.c:532-549]() |
| `halfvec` | `sparsevec` | `halfvec_to_sparsevec()` | IMPLICIT | Implementation in sparsevec.c |
| `sparsevec` | `halfvec` | `sparsevec_to_halfvec()` | ASSIGNMENT | [src/halfvec.c:1193-1211]() |
| `halfvec` | `real[]` | `halfvec_to_float4()` | ASSIGNMENT | [src/halfvec.c:508-527]() |
| `int4[]` | `halfvec` | `array_to_halfvec()` | ASSIGNMENT | [src/halfvec.c:434-503]() |
| `float4[]` | `halfvec` | `array_to_halfvec()` | ASSIGNMENT | [src/halfvec.c:434-503]() |
| `float8[]` | `halfvec` | `array_to_halfvec()` | ASSIGNMENT | [src/halfvec.c:434-503]() |
| `numeric[]` | `halfvec` | `array_to_halfvec()` | ASSIGNMENT | [src/halfvec.c:434-503]() |

Conversions use `Float4ToHalf()` and `HalfToFloat4()` functions [src/halfutils.h:62-261]() which handle:
- Range checking (half max = 65504)
- Overflow detection
- NaN and infinity handling
- Rounding for float-to-half conversion

**Sources:** [src/halfvec.c:434-549](), [src/halfvec.c:1193-1211](), [src/halfutils.h:62-261](), [sql/vector.sql:464-512]()

---

## Distance Functions and Operators

The `halfvec` type supports the same distance metrics as `vector`, with optimized implementations.

### Distance Function Call Flow

```mermaid
graph TB
    subgraph "SQL Query"
        QUERY["SELECT * FROM items<br/>ORDER BY embedding <-> '[1,2,3]'::halfvec"]
    end
    
    subgraph "Operator Resolution"
        OP["<-> operator<br/>(L2 distance)"]
        FUNC["l2_distance(halfvec, halfvec)<br/>→ halfvec_l2_distance()"]
    end
    
    subgraph "Distance Computation"
        ENTRY["halfvec_l2_distance()<br/>[src/halfvec.c:554-564]"]
        CALL["HalfvecL2SquaredDistance<br/>(function pointer)"]
        SQRT["sqrt(distance)"]
        
        ENTRY --> CALL
        CALL --> SQRT
    end
    
    subgraph "Implementation Dispatch"
        CALL -->|"F16C available"| F16C["HalfvecL2SquaredDistanceF16c<br/>[src/halfutils.c:46-78]<br/>AVX/F16C/FMA optimized"]
        CALL -->|"Default"| DEFAULT["HalfvecL2SquaredDistanceDefault<br/>[src/halfutils.c:29-43]<br/>Auto-vectorized loop"]
    end
    
    QUERY --> OP
    OP --> FUNC
    FUNC --> ENTRY
```

### Distance Operators

| Operator | Distance Metric | SQL Function | Internal Function |
|----------|----------------|--------------|-------------------|
| `<->` | L2 (Euclidean) | `l2_distance()` | `halfvec_l2_distance()` |
| `<#>` | Inner product (negative) | `halfvec_negative_inner_product()` | `halfvec_negative_inner_product()` |
| `<=>` | Cosine distance | `cosine_distance()` | `halfvec_cosine_distance()` |
| `<+>` | L1 (Manhattan) | `l1_distance()` | `halfvec_l1_distance()` |

### Distance Function Implementations

**L2 Distance** [src/halfvec.c:554-564]()
- Calls `HalfvecL2SquaredDistance()` function pointer
- Returns `sqrt(squared_distance)`
- F16C version processes 8 elements at once [src/halfutils.c:46-78]()

**Inner Product** [src/halfvec.c:584-594]()
- Computes dot product: `Σ(ax[i] * bx[i])`
- Negated for use with indexes (`<#>` operator)
- F16C version uses FMA instructions [src/halfutils.c:94-121]()

**Cosine Distance** [src/halfvec.c:614-639]()
- Computes `1 - (dot(a,b) / (norm(a) * norm(b)))`
- Returns similarity in range [-1, 1]
- Clamping to prevent acos() NaN [src/halfvec.c:632-637]()
- F16C version computes similarity and norms in one pass [src/halfutils.c:147-194]()

**L1 Distance** [src/halfvec.c:670-680]()
- Manhattan distance: `Σ|ax[i] - bx[i]|`
- F16C version uses bitwise operations for absolute value [src/halfutils.c:211-239]()

**Sources:** [src/halfvec.c:554-680](), [src/halfutils.c:29-239](), [sql/vector.sql:364-374](), [sql/vector.sql:516-534]()

---

## Vector Operations

### Arithmetic Operations

```mermaid
graph LR
    subgraph "Binary Operations"
        ADD["halfvec_add(a, b)<br/>a + b<br/>Element-wise addition"]
        SUB["halfvec_sub(a, b)<br/>a - b<br/>Element-wise subtraction"]
        MUL["halfvec_mul(a, b)<br/>a * b<br/>Element-wise multiplication"]
        CONCAT["halfvec_concat(a, b)<br/>a || b<br/>Concatenation"]
    end
    
    subgraph "Operations"
        ADD --> CHECK_OVF["Check overflow<br/>HalfIsInf()"]
        SUB --> CHECK_OVF
        MUL --> CHECK_UND["Check underflow<br/>HalfIsZero()"]
        MUL --> CHECK_OVF
    end
```

**Arithmetic Operations** [src/halfvec.c:758-897]()

All arithmetic operations:
1. Check dimension compatibility with `CheckDims()`
2. Allocate result with `InitHalfVector()`
3. Perform element-wise operation
4. Validate results for overflow/underflow

When `FLT16_SUPPORT` is available, operations use native `_Float16` arithmetic. Otherwise, they convert to float, compute, and convert back using `Float4ToHalfUnchecked()`.

### Normalization and Transformation

```mermaid
graph TB
    subgraph "l2_normalize()"
        INPUT["halfvec input"]
        COMPUTE_NORM["Compute L2 norm:<br/>sqrt(Σ x[i]²)"]
        DIVIDE["Divide each element<br/>by norm"]
        CHECK_OVF["Check overflow:<br/>HalfIsInf()"]
        OUTPUT["Normalized halfvec"]
        
        INPUT --> COMPUTE_NORM
        COMPUTE_NORM --> DIVIDE
        DIVIDE --> CHECK_OVF
        CHECK_OVF --> OUTPUT
    end
    
    subgraph "binary_quantize()"
        INPUT_BQ["halfvec input"]
        CONVERT["Convert to float:<br/>HalfToFloat4()"]
        THRESHOLD["Apply threshold:<br/>x > 0"]
        PACK["Pack bits:<br/>8 values per byte"]
        OUTPUT_BQ["bit vector output"]
        
        INPUT_BQ --> CONVERT
        CONVERT --> THRESHOLD
        THRESHOLD --> PACK
        PACK --> OUTPUT_BQ
    end
    
    subgraph "subvector()"
        INPUT_SV["halfvec input"]
        EXTRACT["Extract elements<br/>from start to start+count"]
        OUTPUT_SV["halfvec output"]
        
        INPUT_SV --> EXTRACT
        EXTRACT --> OUTPUT_SV
    end
```

**L2 Normalization** [src/halfvec.c:719-753]()
- Computes unit vector: `x / ||x||₂`
- Returns zero vector if input norm is zero
- Checks for overflow after division

**Binary Quantization** [src/halfvec.c:902-928]()
- Converts to 1-bit representation
- Threshold at zero: positive → 1, non-positive → 0
- Returns PostgreSQL `bit` type
- Enables memory-efficient approximate search

**Subvector Extraction** [src/halfvec.c:933-975]()
- Extracts contiguous dimensions
- 1-based indexing (like SQL `substring`)
- Validates dimension bounds

**Utility Functions**

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `vector_dims()` | Get dimension count | [src/halfvec.c:685-692]() |
| `l2_norm()` | Compute L2 norm | [src/halfvec.c:697-714]() |

**Sources:** [src/halfvec.c:685-975](), [sql/vector.sql:376-389]()

---

## Aggregates and Comparisons

### Aggregate Functions

```mermaid
graph TB
    subgraph "avg() Aggregate"
        INPUT["Input rows with<br/>halfvec values"]
        ACCUM["halfvec_accum()<br/>State: double precision[]<br/>Accumulate sum and count"]
        COMBINE["halfvec_combine()<br/>Parallel combine<br/>(uses vector_combine)"]
        FINAL["halfvec_avg()<br/>Compute average<br/>sum / count"]
        OUTPUT["Result: halfvec"]
        
        INPUT --> ACCUM
        ACCUM --> COMBINE
        COMBINE --> FINAL
        FINAL --> OUTPUT
    end
    
    subgraph "sum() Aggregate"
        INPUT_SUM["Input rows with<br/>halfvec values"]
        ADD["halfvec_add()<br/>Element-wise sum"]
        OUTPUT_SUM["Result: halfvec"]
        
        INPUT_SUM --> ADD
        ADD --> OUTPUT_SUM
    end
```

**Average Aggregate** [src/halfvec.c:1098-1188]()

The `avg()` aggregate follows PostgreSQL's pattern:
1. **State Transition**: `halfvec_accum()` maintains `double precision[]` array with count and sums
2. **Combine**: `halfvec_combine()` merges states for parallel aggregation (delegates to `vector_combine()`)
3. **Finalize**: `halfvec_avg()` divides sums by count and converts back to `halfvec`

The use of `double precision` for accumulation prevents overflow and maintains precision.

**Sum Aggregate** [sql/vector.sql:455-460]()

The `sum()` aggregate uses `halfvec_add()` directly as state transition function, returning a `halfvec` result.

### Comparison Operators

```mermaid
graph LR
    subgraph "Comparison Operators"
        LT["<"]
        LE["<="]
        EQ["="]
        NE["<>"]
        GE[">="]
        GT[">"]
        
        LT --> CMP["halfvec_cmp_internal()"]
        LE --> CMP
        EQ --> CMP
        NE --> CMP
        GE --> CMP
        GT --> CMP
    end
    
    subgraph "halfvec_cmp_internal()"
        CMP --> LOOP["Compare elements<br/>HalfToFloat4()"]
        LOOP --> DIM["Compare dimensions<br/>if all elements equal"]
        DIM --> RESULT["Return -1, 0, or 1"]
    end
```

**Comparison Implementation** [src/halfvec.c:980-1093]()

The comparison functions use `halfvec_cmp_internal()` [src/halfvec.c:980-1002]():
1. Compare element values (converted to float for comparison)
2. If all equal, compare dimension counts
3. Return -1 (less), 0 (equal), or 1 (greater)

This enables:
- B-tree indexing via `halfvec_ops` operator class
- Sorting and ORDER BY operations
- DISTINCT and GROUP BY operations

**Sources:** [src/halfvec.c:980-1188](), [sql/vector.sql:446-460](), [sql/vector.sql:405-424](), [sql/vector.sql:592-599]()

---

## Index Support

The `halfvec` type supports both HNSW and IVFFlat index methods through specialized operator classes.

### Operator Classes

```mermaid
graph TB
    subgraph "HNSW Index Support"
        HNSW_L2["halfvec_l2_ops<br/><-> operator"]
        HNSW_IP["halfvec_ip_ops<br/><#> operator"]
        HNSW_COS["halfvec_cosine_ops<br/><=> operator"]
        HNSW_L1["halfvec_l1_ops<br/><+> operator"]
        
        HNSW_L2 --> HNSW_SUPPORT["hnsw_halfvec_support()<br/>Support function"]
        HNSW_IP --> HNSW_SUPPORT
        HNSW_COS --> HNSW_SUPPORT
        HNSW_L1 --> HNSW_SUPPORT
    end
    
    subgraph "IVFFlat Index Support"
        IVF_L2["halfvec_l2_ops<br/><-> operator"]
        IVF_IP["halfvec_ip_ops<br/><#> operator"]
        IVF_COS["halfvec_cosine_ops<br/><=> operator"]
        
        IVF_L2 --> IVF_SUPPORT["ivfflat_halfvec_support()<br/>Support function"]
        IVF_IP --> IVF_SUPPORT
        IVF_COS --> IVF_SUPPORT
    end
    
    subgraph "B-tree Index Support"
        BTREE["halfvec_ops<br/>Comparison operators"]
        BTREE --> BTREE_CMP["halfvec_cmp()<br/>Comparison function"]
    end
```

### Index Operator Class Definitions

**HNSW Operator Classes** [sql/vector.sql:625-649]()

| Operator Class | Operator | Distance Function | Support Function |
|----------------|----------|-------------------|------------------|
| `halfvec_l2_ops` | `<->` | `halfvec_l2_squared_distance()` | `hnsw_halfvec_support()` |
| `halfvec_ip_ops` | `<#>` | `halfvec_negative_inner_product()` | `hnsw_halfvec_support()` |
| `halfvec_cosine_ops` | `<=>` | `halfvec_negative_inner_product()`, `l2_norm()` | `hnsw_halfvec_support()` |
| `halfvec_l1_ops` | `<+>` | `l1_distance()` | `hnsw_halfvec_support()` |

**IVFFlat Operator Classes** [sql/vector.sql:601-624]()

| Operator Class | Operator | Distance Function | Clustering Function | Support Function |
|----------------|----------|-------------------|---------------------|------------------|
| `halfvec_l2_ops` | `<->` | `halfvec_l2_squared_distance()` | `l2_distance()` | `ivfflat_halfvec_support()` |
| `halfvec_ip_ops` | `<#>` | `halfvec_negative_inner_product()` | `halfvec_spherical_distance()` | `ivfflat_halfvec_support()` |
| `halfvec_cosine_ops` | `<=>` | `halfvec_negative_inner_product()` | `halfvec_spherical_distance()` | `ivfflat_halfvec_support()` |

The IVFFlat operator classes use function 3 for k-means clustering (spherical for IP/cosine) and function 4 for normalization (cosine distance).

**B-tree Operator Class** [sql/vector.sql:592-599]()

The `halfvec_ops` operator class supports standard comparison operations for sorting, DISTINCT, and other operations requiring total ordering.

**Support Functions**

Support functions provide index-specific metadata:
- `hnsw_halfvec_support()`: Returns type information for HNSW indexes [sql/vector.sql:272-273]()
- `ivfflat_halfvec_support()`: Returns type information for IVFFlat indexes [sql/vector.sql:266-267]()

These enable the index methods to handle `halfvec` columns using the same algorithms as `vector`, with appropriate conversions.

**Sources:** [sql/vector.sql:266-273](), [sql/vector.sql:592-649]()

---

## Performance Characteristics

### Memory Efficiency

```mermaid
graph LR
    subgraph "Storage Comparison"
        V1000_VEC["vector(1000)<br/>1000 dims × 4 bytes<br/>+ 8 byte header<br/>= 4,008 bytes"]
        V1000_HALF["halfvec(1000)<br/>1000 dims × 2 bytes<br/>+ 8 byte header<br/>= 2,008 bytes"]
        
        V1000_VEC -.->|"50% reduction"| V1000_HALF
    end
    
    subgraph "Memory Savings Example"
        MILLION["1 million vectors"]
        DIM["1536 dimensions"]
        
        VECTOR_SIZE["vector: ~5.9 GB"]
        HALFVEC_SIZE["halfvec: ~3.0 GB"]
        
        MILLION --> VECTOR_SIZE
        MILLION --> HALFVEC_SIZE
        DIM --> VECTOR_SIZE
        DIM --> HALFVEC_SIZE
    end
```

**Storage Benefits**

The `halfvec` type provides:
- **50% size reduction** compared to `vector`
- **84% size reduction** compared to `double precision[]`
- Reduced I/O overhead for index scans
- Lower memory pressure for index builds

For a typical machine learning workload with 1536-dimensional embeddings:
- 1M `vector` rows: ~5.9 GB
- 1M `halfvec` rows: ~3.0 GB
- Savings: ~2.9 GB (nearly 50%)

### CPU Optimization Performance

```mermaid
graph TB
    subgraph "Distance Computation Performance"
        AUTO["Default Implementation<br/>Auto-vectorized loops<br/>HalfToFloat4 per element"]
        F16C["F16C Implementation<br/>Hardware F16C + AVX<br/>8 elements per iteration"]
        
        AUTO -.->|"~2-3x faster"| F16C
    end
    
    subgraph "Platform Requirements"
        REQUIRED["AVX + F16C + FMA support<br/>Intel Ivy Bridge (2012+)<br/>AMD Excavator (2015+)"]
    end
```

**CPU Optimization Benefits**

The F16C-optimized implementations provide significant speedup:
- **Batched conversion**: Converts 8 halfs to floats in one instruction
- **FMA utilization**: Fused multiply-add reduces instruction count
- **Vectorized computation**: SIMD operations on 8 values simultaneously

Performance gains vary by dimension and CPU:
- L2 distance: ~2-3x faster with F16C
- Inner product: ~2-3x faster with F16C
- Cosine similarity: ~2-3x faster with F16C

On platforms without F16C, the default implementation still benefits from compiler auto-vectorization.

### Precision Tradeoffs

| Aspect | vector (float32) | halfvec (float16) |
|--------|------------------|-------------------|
| Precision | ~7 decimal digits | ~3 decimal digits |
| Maximum value | 3.4×10³⁸ | 65,504 |
| Minimum positive | 1.2×10⁻³⁸ | 5.96×10⁻⁸ |
| Storage per dim | 4 bytes | 2 bytes |
| Index size | Larger | Smaller |

**When to Use halfvec**

Use `halfvec` when:
- Memory is constrained (large-scale deployments)
- Embeddings are pre-normalized
- Slight precision loss is acceptable
- Vector values fit within ±65,504 range

Use `vector` when:
- Maximum precision is required
- Values may exceed halfvec range
- Computation involves accumulation errors

**Sources:** [src/halfvec.h:1-71](), [src/halfutils.c:1-301](), [src/halfvec.c:1-1212]()

---

# Page: sparsevec Type

# sparsevec Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)
- [src/sparsevec.c](src/sparsevec.c)
- [test/expected/cast.out](test/expected/cast.out)
- [test/sql/cast.sql](test/sql/cast.sql)

</details>



The `sparsevec` type provides efficient storage and computation for sparse vectors in pgvector. This data type is optimized for vectors where most elements are zero, storing only non-zero values and their indices to minimize memory usage and computation time.

For information about dense vector operations, see [vector Type](#2.1). For half-precision vectors, see [halfvec Type](#2.2). For binary vectors, see [bit Type](#2.4).

## Internal Structure and Memory Layout

The `SparseVector` struct uses a compact memory layout that stores dimensions, non-zero count, and packed index-value pairs.

```mermaid
graph TD
    subgraph "SparseVector Memory Layout"
        A[vl_len_]
        B[dim - int32]
        C[nnz - int32]
        D[unused - int32]
        E[indices[0]]
        F[indices[1]]
        G[...]
        H[indices[nnz-1]]
        I[values[0]]
        J[values[1]]
        K[...]
        L[values[nnz-1]]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**SparseVector Memory Layout**

Sources: [src/sparsevec.h:15-22](), [src/sparsevec.h:26-36]()

The structure separates indices and values into distinct arrays within the same memory allocation. The `SPARSEVEC_VALUES` macro calculates the values array offset by adding the size of all indices to the base structure offset.

| Field | Type | Purpose |
|-------|------|---------|
| `vl_len_` | int32 | PostgreSQL varlena header |
| `dim` | int32 | Total vector dimensions |
| `nnz` | int32 | Number of non-zero elements |
| `unused` | int32 | Reserved field (always zero) |
| `indices[]` | int32[] | Zero-based indices of non-zero elements |
| `values[]` | float[] | Corresponding non-zero values |

Sources: [src/sparsevec.h:15-22]()

## Text Representation Format

Sparse vectors use a specialized text format that explicitly lists non-zero elements with their indices.

```mermaid
graph LR
    A["'{1:1.5,3:3.5}/5'"] --> B["sparsevec_in()"]
    B --> C["Parse indices and values"]
    C --> D["Convert 1-based to 0-based"]
    D --> E["Sort by indices"]
    E --> F["SparseVector struct"]
    
    F --> G["sparsevec_out()"]
    G --> H["Convert 0-based to 1-based"]
    H --> I["Format as text"]
    I --> J["'{1:1.5,3:3.5}/5'"]
```

**Text Format Processing Pipeline**

Sources: [src/sparsevec.c:187-389](), [src/sparsevec.c:408-456]()

The text format follows the pattern: `{index1:value1,index2:value2,...}/dimensions`

**Format Rules:**
- Uses 1-based indexing in text representation (SQL convention)
- Indices must be positive integers within dimension bounds
- Values must be finite floating-point numbers
- Zero values are automatically excluded during input parsing
- Output automatically sorts indices in ascending order

Sources: [src/sparsevec.c:306-312](), [src/sparsevec.c:376-386]()

## Constraints and Validation

The sparse vector implementation enforces several constraints to ensure data integrity and performance.

| Constraint | Limit | Error Message |
|------------|-------|---------------|
| Maximum dimensions | 1,000,000,000 | "sparsevec cannot have more than 1000000000 dimensions" |
| Maximum non-zero elements | 16,000 | "sparsevec cannot have more than 16000 non-zero elements" |
| Minimum dimensions | 1 | "sparsevec must have at least 1 dimension" |
| Index bounds | 0 ≤ index < dim | "sparsevec index out of bounds" |
| Index ordering | Ascending | "sparsevec indices must be in ascending order" |
| Index uniqueness | No duplicates | "sparsevec indices must not contain duplicates" |

Sources: [src/sparsevec.h:4-5](), [src/sparsevec.c:54-65](), [src/sparsevec.c:71-87](), [src/sparsevec.c:93-116]()

```mermaid
graph TD
    A["Input Validation"] --> B["CheckDim()"]
    A --> C["CheckNnz()"]
    A --> D["CheckIndex()"]
    A --> E["CheckElement()"]
    
    B --> F["1 ≤ dim ≤ 1,000,000,000"]
    C --> G["0 ≤ nnz ≤ min(16000, dim)"]
    D --> H["0 ≤ index < dim"]
    D --> I["Indices sorted ascending"]
    D --> J["No duplicate indices"]
    E --> K["No NaN or Infinity"]
```

**Sparse Vector Validation Functions**

Sources: [src/sparsevec.c:54-65](), [src/sparsevec.c:71-87](), [src/sparsevec.c:93-116](), [src/sparsevec.c:122-133]()

## Type Conversions

The `sparsevec` type supports bidirectional conversion with other pgvector types and PostgreSQL arrays.

```mermaid
graph TD
    A["vector"] --> B["vector_to_sparsevec()"]
    C["halfvec"] --> D["halfvec_to_sparsevec()"]
    E["PostgreSQL Arrays"] --> F["array_to_sparsevec()"]
    
    B --> G["SparseVector"]
    D --> G
    F --> G
    
    G --> H["sparsevec_to_vector()"]
    G --> I["sparsevec_to_halfvec()"]
    
    H --> J["vector"]
    I --> K["halfvec"]
```

**Type Conversion Functions**

Sources: [src/sparsevec.c:586-624](), [src/sparsevec.c:629-667](), [src/sparsevec.c:672-798]()

**Supported Array Types:**
- `int4[]` (integer arrays)
- `float4[]` (real arrays)  
- `float8[]` (double precision arrays)
- `numeric[]` (numeric arrays)

The conversion process automatically excludes zero values and validates all constraints. For array conversions, special handling ensures that NaN and Infinity values are properly detected across different floating-point representations.

Sources: [src/sparsevec.c:704-736](), [src/sparsevec.c:754-779]()

## Distance Functions and Operators

Sparse vectors support the same distance metrics as dense vectors, with optimized implementations for sparse data.

```mermaid
graph TD
    A["SparseVector A"] --> B["Distance Functions"]
    C["SparseVector B"] --> B
    
    B --> D["SparsevecL2SquaredDistance()"]
    B --> E["SparsevecInnerProduct()"]
    B --> F["sparsevec_cosine_distance()"]
    B --> G["sparsevec_l1_distance()"]
    
    D --> H["L2 Distance: <->"]
    E --> I["Inner Product: <#>"]
    F --> J["Cosine Distance: <=>"]
    G --> K["L1 Distance: <+>"]
```

**Sparse Vector Distance Operators**

Sources: [src/sparsevec.c:851-861](), [src/sparsevec.c:918-928](), [src/sparsevec.c:948-988](), [src/sparsevec.c:993-1037]()

**Algorithm Optimization:**
The distance functions use a two-pointer technique to efficiently compute distances by simultaneously traversing both sparse vectors' indices arrays. This approach has O(nnz₁ + nnz₂) complexity instead of O(dim).

```mermaid
graph LR
    A["Vector A indices: [0,2,4]"] --> D["Two-pointer traversal"]
    B["Vector B indices: [1,2,3]"] --> D
    C["Values aligned by index"] --> D
    D --> E["Efficient distance calculation"]
```

**Two-Pointer Distance Algorithm**

Sources: [src/sparsevec.c:804-846](), [src/sparsevec.c:882-913]()

## Normalization and Vector Operations

The `sparsevec` type provides L2 normalization with special handling for edge cases that may produce zero values after normalization.

```mermaid
graph TD
    A["Original SparseVector"] --> B["Calculate L2 norm"]
    B --> C["norm > 0?"]
    
    C -->|Yes| D["Divide values by norm"]
    C -->|No| E["Return zero vector"]
    
    D --> F["Check for new zeros"]
    F --> G["zeros > 0?"]
    
    G -->|No| H["Return normalized vector"]
    G -->|Yes| I["Allocate smaller vector"]
    I --> J["Copy non-zero values"]
    J --> K["Return compacted vector"]
```

**L2 Normalization with Zero Compaction**

Sources: [src/sparsevec.c:1060-1124]()

The normalization process includes overflow detection and automatic compaction when division by the norm produces additional zero values, ensuring the sparse representation remains optimal.

## Comparison and Ordering

Sparse vectors implement lexicographic comparison that considers both indices and values, with special handling for vectors of different dimensions.

```mermaid
graph TD
    A["sparsevec_cmp_internal()"] --> B["Compare values at common indices"]
    B --> C["All common values equal?"]
    
    C -->|No| D["Return value comparison"]
    C -->|Yes| E["Compare non-zero counts"]
    
    E --> F["Different nnz?"]
    F -->|Yes| G["Consider implicit zeros"]
    F -->|No| H["Compare dimensions"]
    
    G --> I["Return adjusted comparison"]
    H --> J["Return dimension comparison"]
```

**Sparse Vector Comparison Logic**

Sources: [src/sparsevec.c:1129-1165]()

The comparison algorithm ensures consistent ordering while handling the complexity of comparing sparse representations where missing indices represent implicit zeros.

---

# Page: bit Type

# bit Type

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)
- [src/bitvec.c](src/bitvec.c)
- [src/halfutils.c](src/halfutils.c)
- [src/halfutils.h](src/halfutils.h)

</details>



The bit type in pgvector extends PostgreSQL's built-in `bit` type with vector similarity search capabilities. This page covers pgvector's enhancements to the bit type, including binary quantization, distance functions, operators, and indexing support for efficient binary vector operations.

For information about other vector data types, see [vector Type](#2.1), [halfvec Type](#2.2), and [sparsevec Type](#2.3).

## Overview

pgvector extends PostgreSQL's `bit` type to support binary quantized vectors through:

- Binary quantization functions that convert `vector` and `halfvec` to `bit`
- Hamming and Jaccard distance functions for binary similarity search
- Distance operators `<~>` and `<%>`
- Index support via HNSW and IVFFlat access methods
- CPU-optimized implementations using SIMD instructions

## Binary Quantization

Binary quantization converts continuous floating-point vectors into binary representations where each dimension becomes a single bit (0 or 1). This technique dramatically reduces memory usage and enables faster similarity computations using bitwise operations.

### Quantization Functions

pgvector provides two binary quantization functions:

| Function | Input Type | Purpose |
|----------|------------|---------|
| `binary_quantize(vector)` | `vector` | Convert 32-bit float vector to binary |
| `binary_quantize(halfvec)` | `halfvec` | Convert 16-bit half vector to binary |

The quantization rule is simple: values greater than 0 become 1, values less than or equal to 0 become 0.

### Implementation Details

The binary quantization algorithm processes vectors in chunks of 8 dimensions for efficiency:

```mermaid
graph TD
    A["Input Vector"] --> B["Process 8 elements at a time"]
    B --> C["For each element: value > 0 ? 1 : 0"]
    C --> D["Pack 8 bits into 1 byte"]
    D --> E["Handle remaining elements"]
    E --> F["Return VarBit result"]
```

**Sources:** [src/vector.c:941-967](), [src/halfvec.c:893-919]()

## Distance Functions

pgvector implements two distance functions optimized for binary vectors:

### Hamming Distance

The Hamming distance counts the number of positions where corresponding bits differ between two binary vectors. It's calculated using XOR operations followed by bit counting.

- **Function:** `hamming_distance(bit, bit) RETURNS float8`
- **Operator:** `<~>`
- **Use case:** Measuring binary similarity, duplicate detection

### Jaccard Distance

The Jaccard distance measures dissimilarity based on the Jaccard coefficient, calculated as `1 - |intersection| / |union|` where intersection and union are computed using bitwise AND and OR operations.

- **Function:** `jaccard_distance(bit, bit) RETURNS float8`
- **Operator:** `<%>`
- **Use case:** Set similarity, document similarity with binary features

### Distance Computation Architecture

```mermaid
graph LR
    A["bit vector A"] --> C["BitHammingDistance"]
    B["bit vector B"] --> C
    C --> D["XOR + popcount"]
    D --> E["Hamming result"]
    
    A --> F["BitJaccardDistance"]
    B --> F
    F --> G["AND + OR + popcount"]
    G --> H["Jaccard result"]
```

**Sources:** [src/bitutils.h:11-12](), [src/bitutils.c:47-71](), [src/bitutils.c:96-129]()

## Operators

pgvector defines two distance operators for bit vectors:

| Operator | Function | Commutative | Purpose |
|----------|----------|-------------|---------|
| `<~>` | `hamming_distance` | Yes | Hamming distance |
| `<%>` | `jaccard_distance` | Yes | Jaccard distance |

These operators integrate with PostgreSQL's query planner and can be used in ORDER BY clauses for nearest neighbor queries.

**Sources:** [sql/vector.sql:660-668]()

## Index Support

pgvector provides operator classes for both HNSW and IVFFlat indexes with bit vectors:

### HNSW Index Support

```mermaid
graph TD
    A["bit_hamming_ops"] --> B["HNSW Index"]
    C["bit_jaccard_ops"] --> B
    B --> D["hnsw_bit_support"]
    D --> E["Graph-based search"]
    E --> F["Ordered results"]
```

### IVFFlat Index Support

```mermaid
graph TD
    A["bit_hamming_ops"] --> B["IVFFlat Index"]
    B --> C["ivfflat_bit_support"]
    C --> D["List-based search"]
    D --> E["Ordered results"]
```

### Operator Classes

| Index Type | Operator Class | Supported Operators | Distance Functions |
|------------|----------------|--------------------|--------------------|
| HNSW | `bit_hamming_ops` | `<~>` | `hamming_distance` |
| HNSW | `bit_jaccard_ops` | `<%>` | `jaccard_distance` |
| IVFFlat | `bit_hamming_ops` | `<~>` | `hamming_distance` |

**Sources:** [sql/vector.sql:672-689]()

## CPU Optimizations

pgvector implements runtime CPU feature detection and dispatching for optimal performance on different architectures.

### Function Pointer Dispatch

```mermaid
graph TD
    A["BitvecInit()"] --> B{"CPU supports AVX512?"}
    B -->|Yes| C["BitHammingDistanceAvx512Popcount"]
    B -->|No| D["BitHammingDistanceDefault"]
    C --> E["Function pointers assigned"]
    D --> E
```

### Optimization Strategies

| Strategy | Implementation | Benefit |
|----------|---------------|----------|
| Target Clones | `BIT_TARGET_CLONES` attribute | Compiler-generated dispatch |
| SIMD Instructions | AVX512 VPOPCNTDQ | Parallel popcount operations |
| Built-in Functions | `__builtin_popcountl` | Hardware popcount when available |

### Performance Characteristics

The optimized implementations process data in chunks:
- **Default:** 64-bit chunks with `popcount64`
- **AVX512:** 512-bit chunks with vector popcount instructions
- **Fallback:** Byte-by-byte processing using lookup tables

**Sources:** [src/bitutils.c:27-32](), [src/bitutils.c:74-93](), [src/bitutils.c:205-222]()

## Memory Layout and Storage

Binary vectors use PostgreSQL's `VarBit` type internally, providing:

- **Compact storage:** 8 dimensions per byte
- **Variable length:** Supports vectors of different sizes
- **Alignment:** Proper memory alignment for SIMD operations

```mermaid
graph LR
    A["128-dim vector"] --> B["16 bytes VarBit"]
    C["256-dim vector"] --> D["32 bytes VarBit"]
    E["1000-dim vector"] --> F["125 bytes VarBit"]
```

**Sources:** [src/vector.c:947-948](), [src/halfvec.c:899-900]()

## Integration with Other Types

Binary quantization creates a bridge between continuous and binary vector representations:

```mermaid
graph TD
    A["vector (32-bit)"] --> C["binary_quantize()"]
    B["halfvec (16-bit)"] --> C
    C --> D["bit (binary)"]
    D --> E["Hamming distance <~>"]
    D --> F["Jaccard distance <%>"]
    E --> G["HNSW/IVFFlat Index"]
    F --> G
```

This allows applications to use high-precision vectors for training and low-precision binary vectors for fast inference and storage.

**Sources:** [sql/vector.sql:55-56](), [sql/vector.sql:385-386]()

---

# Page: Type Conversions and Casting

# Type Conversions and Casting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)
- [src/halfvec.c](src/halfvec.c)
- [src/sparsevec.c](src/sparsevec.c)
- [src/vector.c](src/vector.c)
- [test/expected/cast.out](test/expected/cast.out)
- [test/sql/cast.sql](test/sql/cast.sql)

</details>



This document describes the type conversion and casting system in pgvector, which enables automatic and explicit conversions between vector types (`vector`, `halfvec`, `sparsevec`) and PostgreSQL native array types. The casting system is integrated with PostgreSQL's type coercion framework and provides dimension validation during conversion.

For information about the internal structure and storage characteristics of individual vector types, see pages [3.1](#3.1), [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4).

## Overview

pgvector implements PostgreSQL casts to enable conversions between:

- **Array types to vector types**: Convert `integer[]`, `real[]`, `double precision[]`, and `numeric[]` arrays to any vector type
- **Vector types to vector types**: Convert between `vector`, `halfvec`, and `sparsevec`
- **Vector types to arrays**: Convert back to `real[]` arrays
- **Same-type casts**: Validate type modifiers (dimensions) when casting a type to itself

Each cast is defined with a specific **cast context** that determines when the conversion is automatically applied:
- **IMPLICIT**: Conversion happens automatically in any context
- **ASSIGNMENT**: Conversion happens automatically in assignment contexts (e.g., INSERT, UPDATE)
- **EXPLICIT**: Conversion requires an explicit `CAST()` or `::` operator

## Cast Context Classification

```mermaid
graph LR
    subgraph "IMPLICIT Casts (Automatic)"
        V1["vector → halfvec"]
        V2["halfvec → sparsevec"]
        V3["vector → sparsevec"]
        VT["vector → vector<br/>(typmod check)"]
        HT["halfvec → halfvec<br/>(typmod check)"]
        ST["sparsevec → sparsevec<br/>(typmod check)"]
        VA["vector → real[]"]
    end
    
    subgraph "ASSIGNMENT Casts (Insert/Update)"
        A1["halfvec → vector"]
        A2["sparsevec → vector"]
        A3["sparsevec → halfvec"]
        A4["integer[] → vector"]
        A5["real[] → vector"]
        A6["double precision[] → vector"]
        A7["numeric[] → vector"]
        A8["arrays → halfvec"]
        A9["arrays → sparsevec"]
        A10["halfvec → real[]"]
    end
```

**Sources**: [sql/vector.sql:154-171](), [sql/vector.sql:489-512](), [sql/vector.sql:797-824]()

The asymmetric casting pattern (e.g., `vector` → `halfvec` is IMPLICIT but reverse is ASSIGNMENT) prioritizes automatic conversion to more compact representations while requiring explicit action to convert back to higher precision.

## Cast Function Signature

All type conversion functions follow a standard three-parameter signature:

| Parameter | Type | Purpose |
|-----------|------|---------|
| Source value | Source type | The value being converted |
| `typmod` | `integer` | Target dimension specification (or -1 for no constraint) |
| `isExplicit` | `boolean` | Whether cast is explicit (currently unused in validation logic) |

The `typmod` parameter enables dimension checking at cast time. For example, casting to `vector(3)` validates that the source has exactly 3 dimensions.

**Sources**: [src/vector.c:432-438](), [src/halfvec.c:425-431]()

## Array to Vector Type Conversions

### Supported Array Element Types

The `array_to_vector`, `array_to_halfvec`, and `array_to_sparsevec` functions support conversion from these PostgreSQL array types:

| Array Element Type | OID Constant | Conversion Method |
|-------------------|--------------|-------------------|
| `integer[]` | `INT4OID` | Direct cast to float |
| `real[]` (float4) | `FLOAT4OID` | Direct assignment |
| `double precision[]` (float8) | `FLOAT8OID` | Cast to float4 |
| `numeric[]` | `NUMERICOID` | `numeric_float4()` conversion |

**Array to Vector Type Conversion Flow**:

```mermaid
graph TB
    INPUT["Input: PostgreSQL Array"]
    
    subgraph "Validation Phase"
        DIM_CHECK["Check: 1-D array only<br/>ARR_NDIM(array) > 1"]
        NULL_CHECK["Check: No NULL elements<br/>array_contains_nulls()"]
    end
    
    subgraph "Deconstruction"
        DECONSTRUCT["deconstruct_array()<br/>Extract elements"]
        TYPE_CHECK["Get element type<br/>ARR_ELEMTYPE()"]
    end
    
    subgraph "Element Conversion"
        INT["INT4OID → float"]
        FLOAT4["FLOAT4OID → direct"]
        FLOAT8["FLOAT8OID → float"]
        NUMERIC["NUMERICOID → numeric_float4()"]
    end
    
    subgraph "Target Initialization"
        INIT_V["InitVector(dim)"]
        INIT_H["InitHalfVector(dim)<br/>+ Float4ToHalf()"]
        INIT_S["InitSparseVector(dim)"]
    end
    
    VALIDATE["CheckElement()<br/>Validate: no NaN/Inf"]
    RESULT["Return vector type"]
    
    INPUT --> DIM_CHECK
    DIM_CHECK --> NULL_CHECK
    NULL_CHECK --> DECONSTRUCT
    DECONSTRUCT --> TYPE_CHECK
    
    TYPE_CHECK --> INT
    TYPE_CHECK --> FLOAT4
    TYPE_CHECK --> FLOAT8
    TYPE_CHECK --> NUMERIC
    
    INT --> INIT_V
    FLOAT4 --> INIT_V
    FLOAT8 --> INIT_V
    NUMERIC --> INIT_V
    
    INT --> INIT_H
    FLOAT4 --> INIT_H
    FLOAT8 --> INIT_H
    NUMERIC --> INIT_H
    
    INT --> INIT_S
    FLOAT4 --> INIT_S
    FLOAT8 --> INIT_S
    NUMERIC --> INIT_S
    
    INIT_V --> VALIDATE
    INIT_H --> VALIDATE
    INIT_S --> VALIDATE
    VALIDATE --> RESULT
```

**Sources**: [src/vector.c:432-501](), [src/halfvec.c:425-494](), [src/sparsevec.c:array_to_sparsevec]()

### Implementation Details

The array conversion functions implement these validation checks:

1. **Dimension validation** via `CheckDim()`: Arrays must have at least 1 element and not exceed `VECTOR_MAX_DIM` (16000)
2. **Null checking**: Arrays cannot contain NULL values
3. **Multi-dimensional rejection**: Only 1-D arrays are supported
4. **Element validation** via `CheckElement()`: After conversion, values cannot be NaN or infinity

```c
// Example from array_to_vector
if (ARR_NDIM(array) > 1)
    ereport(ERROR, (errcode(ERRCODE_DATA_EXCEPTION),
                    errmsg("array must be 1-D")));

if (ARR_HASNULL(array) && array_contains_nulls(array))
    ereport(ERROR, (errcode(ERRCODE_NULL_VALUE_NOT_ALLOWED),
                    errmsg("array must not contain nulls")));
```

**Sources**: [src/vector.c:445-453](), [src/vector.c:496-498]()

## Inter-Vector Type Conversions

### Vector Type Cast Graph

```mermaid
graph TB
    V["vector<br/>(32-bit float)"]
    H["halfvec<br/>(16-bit float)"]
    S["sparsevec<br/>(sparse storage)"]
    
    V -->|"IMPLICIT<br/>vector_to_halfvec()"| H
    H -->|"ASSIGNMENT<br/>halfvec_to_vector()"| V
    
    V -->|"IMPLICIT<br/>vector_to_sparsevec()"| S
    S -->|"ASSIGNMENT<br/>sparsevec_to_vector()"| V
    
    H -->|"IMPLICIT<br/>halfvec_to_sparsevec()"| S
    S -->|"ASSIGNMENT<br/>sparsevec_to_halfvec()"| H
    
    V -.->|"IMPLICIT<br/>vector(vector, typmod)"| V
    H -.->|"IMPLICIT<br/>halfvec(halfvec, typmod)"| H
    S -.->|"IMPLICIT<br/>sparsevec(sparsevec, typmod)"| S
    
    style V fill:#f9f9f9
    style H fill:#f9f9f9
    style S fill:#f9f9f9
```

**Sources**: [sql/vector.sql:154-158](), [sql/vector.sql:490-512](), [sql/vector.sql:799-812]()

### Conversion Function Mapping

| Source Type | Target Type | Function Name | Cast Context | File Location |
|-------------|-------------|---------------|--------------|---------------|
| `vector` | `halfvec` | `vector_to_halfvec` | IMPLICIT | [src/halfvec.c:523-540]() |
| `halfvec` | `vector` | `halfvec_to_vector` | ASSIGNMENT | [src/vector.c:530-547]() |
| `vector` | `sparsevec` | `vector_to_sparsevec` | IMPLICIT | [src/sparsevec.c]() |
| `sparsevec` | `vector` | `sparsevec_to_vector` | ASSIGNMENT | [src/vector.c:1303-1321]() |
| `halfvec` | `sparsevec` | `halfvec_to_sparsevec` | IMPLICIT | [src/sparsevec.c]() |
| `sparsevec` | `halfvec` | `sparsevec_to_halfvec` | ASSIGNMENT | [src/sparsevec.c]() |

**Sources**: [sql/vector.sql:467-512](), [sql/vector.sql:799-812]()

### Precision and Range Considerations

When converting between vector types, precision loss may occur:

**vector → halfvec**: 
- Converts 32-bit IEEE 754 floats to 16-bit half precision
- Range reduced from ±3.4×10³⁸ to ±65504
- Function `Float4ToHalf()` performs range checking and raises `ERRCODE_NUMERIC_VALUE_OUT_OF_RANGE` for out-of-range values

```c
// From vector_to_halfvec
for (int i = 0; i < vec->dim; i++)
    result->x[i] = Float4ToHalf(vec->x[i]);
```

**vector → sparsevec**:
- Stores only non-zero elements with their indices
- Zero elements are discarded (not stored)
- More efficient for high-dimensional vectors with many zeros

**sparsevec → vector**:
- Expands sparse representation to dense
- Missing indices filled with 0.0
- May significantly increase memory usage

**Sources**: [src/halfvec.c:523-540](), [src/vector.c:1303-1321]()

## Type Modifier Validation

### Typmod Parameter Handling

Type modifiers specify the fixed dimensionality of a vector type (e.g., `vector(128)` is a 128-dimensional vector). During casting, the `CheckExpectedDim()` function validates that the source dimensions match the target type modifier:

```c
static inline void
CheckExpectedDim(int32 typmod, int dim)
{
    if (typmod != -1 && typmod != dim)
        ereport(ERROR,
                (errcode(ERRCODE_DATA_EXCEPTION),
                 errmsg("expected %d dimensions, not %d", typmod, dim)));
}
```

**Sources**: [src/vector.c:72-79](), [src/halfvec.c:72-79]()

### Same-Type Casts

Each vector type defines an IMPLICIT cast to itself specifically for type modifier validation:

| Cast Definition | Purpose | Function |
|----------------|---------|----------|
| `vector AS vector` | Validate dimension matches typmod | `vector(vector, integer, boolean)` |
| `halfvec AS halfvec` | Validate dimension matches typmod | `halfvec(halfvec, integer, boolean)` |
| `sparsevec AS sparsevec` | Validate dimension matches typmod | `sparsevec(sparsevec, integer, boolean)` |

These functions simply verify the typmod and return the input unchanged if valid:

```c
Datum
vector(PG_FUNCTION_ARGS)
{
    Vector *vec = PG_GETARG_VECTOR_P(0);
    int32 typmod = PG_GETARG_INT32(1);
    
    CheckExpectedDim(typmod, vec->dim);
    
    PG_RETURN_POINTER(vec);
}
```

**Sources**: [src/vector.c:417-427](), [src/halfvec.c:410-420](), [sql/vector.sql:154-156]()

## Vector to Array Conversions

### Conversion to float4 Arrays

Both `vector` and `halfvec` can be implicitly converted back to PostgreSQL `real[]` arrays:

**vector_to_float4 Implementation**:

```mermaid
graph LR
    INPUT["vector input"]
    ALLOC["Allocate Datum array<br/>size = vec->dim"]
    LOOP["For each dimension<br/>datums[i] = Float4GetDatum(vec->x[i])"]
    CONSTRUCT["construct_array()<br/>FLOAT4OID, TYPALIGN_INT"]
    OUTPUT["real[] output"]
    
    INPUT --> ALLOC --> LOOP --> CONSTRUCT --> OUTPUT
```

**Sources**: [src/vector.c:506-525](), [src/halfvec.c:499-518]()

The conversion uses `construct_array()` with these parameters:
- Element type: `FLOAT4OID` (real/float4)
- Alignment: `TYPALIGN_INT` (4-byte alignment for float4)
- Pass by value: `true` (float4 is pass-by-value on most platforms)

For `halfvec`, each element is converted through `HalfToFloat4()` before creating the array:

```c
for (int i = 0; i < vec->dim; i++)
    datums[i] = Float4GetDatum(HalfToFloat4(vec->x[i]));
```

**Sources**: [src/halfvec.c:509-510]()

## Element Validation

### CheckElement Function

All conversion paths validate elements to ensure they do not contain invalid floating-point values:

```c
static inline void
CheckElement(float value)
{
    if (isnan(value))
        ereport(ERROR,
                (errcode(ERRCODE_DATA_EXCEPTION),
                 errmsg("NaN not allowed in vector")));
    
    if (isinf(value))
        ereport(ERROR,
                (errcode(ERRCODE_DATA_EXCEPTION),
                 errmsg("infinite value not allowed in vector")));
}
```

**Sources**: [src/vector.c:98-113](), [src/halfvec.c:98-113]()

For `halfvec`, similar validation uses `HalfIsNan()` and `HalfIsInf()` macros:

```c
static inline void
CheckElement(half value)
{
    if (HalfIsNan(value))
        ereport(ERROR, ...);
    
    if (HalfIsInf(value))
        ereport(ERROR, ...);
}
```

**Sources**: [src/halfvec.c:98-113]()

This validation ensures that:
- NaN (Not a Number) values are rejected with `ERRCODE_DATA_EXCEPTION`
- Infinity values (positive or negative) are rejected
- Valid finite floating-point values pass through

## Cast Usage Examples

### Automatic Conversions

**IMPLICIT casts** occur automatically without explicit syntax:

```sql
-- vector to halfvec (automatic, lossy)
INSERT INTO halfvec_table VALUES ('[1,2,3]'::vector);

-- Array to vector in INSERT (automatic via ASSIGNMENT)
INSERT INTO vector_table VALUES (ARRAY[1.0, 2.0, 3.0]);

-- vector to sparsevec (automatic)
SELECT embedding::sparsevec FROM vector_embeddings;
```

### Explicit Conversions

**ASSIGNMENT casts** require assignment context or explicit CAST:

```sql
-- Explicit cast from halfvec to vector
SELECT embedding::vector FROM halfvec_table;

-- Explicit CAST syntax
SELECT CAST(embedding AS vector) FROM halfvec_table;

-- In function calls (assignment context)
SELECT l2_distance('[1,2,3]'::vector, embedding::vector) FROM halfvec_table;
```

### Dimension Validation

Type modifiers enforce dimension checking:

```sql
-- Create table with fixed dimensions
CREATE TABLE embeddings (
    id serial PRIMARY KEY,
    embedding vector(1536)  -- Fixed at 1536 dimensions
);

-- Valid insert (matches typmod)
INSERT INTO embeddings (embedding) VALUES (ARRAY[...]::vector(1536));

-- Error: dimension mismatch
INSERT INTO embeddings (embedding) VALUES ('[1,2,3]'::vector);
-- ERROR: expected 1536 dimensions, not 3
```

**Sources**: Based on cast definitions in [sql/vector.sql:154-824]()

## Summary

The pgvector casting system provides:

1. **Flexible type conversions**: Bidirectional casts between vector types and PostgreSQL arrays
2. **Dimension safety**: Type modifiers validated at cast time via `CheckExpectedDim()`
3. **Element validation**: NaN and infinity values rejected via `CheckElement()`
4. **Smart defaults**: IMPLICIT casts favor compact representations, ASSIGNMENT casts prevent unintentional precision loss
5. **Multiple input types**: Support for integer, float4, float8, and numeric arrays
6. **Standard interface**: All cast functions use the three-parameter signature (value, typmod, isExplicit)

The casting rules balance convenience (automatic conversions where safe) with safety (explicit conversions where data loss may occur).

**Sources**: [sql/vector.sql:132-824](), [src/vector.c:417-547](), [src/halfvec.c:410-540]()

---

# Page: Distance Functions and Operators

# Distance Functions and Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)

</details>



This page introduces the distance functions and operators available in pgvector. Distance functions compute similarity or dissimilarity between vectors and are fundamental to nearest neighbor search operations. Each distance function has a corresponding SQL operator that enables ORDER BY queries used by the index methods.

For detailed information about specific distance metrics and their mathematical properties, see [Distance Metrics Overview](#4.1). For implementation details including SIMD optimizations, see [Distance Function Implementation](#4.2). For how operators integrate with indexing, see [Operator Classes](#4.3).

## Overview

pgvector provides six distance metrics, each exposed through both function and operator forms. The operator form is required for index-accelerated queries, while the function form can be used for explicit distance calculations. All distance functions return `double precision` (float8) values and are marked as `IMMUTABLE`, `STRICT`, and `PARALLEL SAFE`.

The system supports four vector types (`vector`, `halfvec`, `sparsevec`, `bit`) with varying distance metric support based on the mathematical properties of each type.

Sources: [README.md:136-143](), [sql/vector.sql:34-44]()

## Distance Operators by Type

### Vector and Halfvec Operators

The `vector` and `halfvec` types support four distance metrics through their operators:

| Operator | Distance Metric | Function Name | Description |
|----------|----------------|---------------|-------------|
| `<->` | L2 (Euclidean) | `l2_distance` | Sum of squared differences |
| `<#>` | Inner Product | `vector_negative_inner_product` | Negative dot product |
| `<=>` | Cosine | `cosine_distance` | Angular distance (1 - cosine similarity) |
| `<+>` | L1 (Manhattan) | `l1_distance` | Sum of absolute differences |

**Important**: The `<#>` operator returns the **negative** inner product to maintain compatibility with PostgreSQL's ascending order index scans. For the actual inner product value, multiply by -1:

```sql
SELECT (embedding <#> '[3,1,2]') * -1 AS inner_product FROM items;
```

For cosine similarity (rather than distance), use:

```sql
SELECT 1 - (embedding <=> '[3,1,2]') AS cosine_similarity FROM items;
```

Sources: [README.md:136-177](), [sql/vector.sql:174-192](), [sql/vector.sql:516-534]()

### Bit Type Operators

The `bit` type supports two distance metrics designed for binary vectors:

| Operator | Distance Metric | Function Name | Description |
|----------|----------------|---------------|-------------|
| `<~>` | Hamming | `hamming_distance` | Count of differing bits |
| `<%>` | Jaccard | `jaccard_distance` | 1 - (intersection / union) |

These operators enable efficient similarity search on binary quantized vectors, commonly used for memory-efficient approximate search.

Sources: [README.md:573-579](), [sql/vector.sql:652-668]()

### Sparsevec Operators

The `sparsevec` type supports the same four operators as dense vectors (`<->`, `<#>`, `<=>`, `<+>`), but calculations only consider non-zero elements for efficiency.

Sources: [README.md:619-623](), [sql/vector.sql:828-846]()

## Operator to Function Mapping

The following diagram shows how SQL operators map to their underlying C function implementations:

```mermaid
graph TB
    subgraph "Vector Type Operators"
        V_L2["<-> operator<br/>(vector, vector)"]
        V_IP["<#> operator<br/>(vector, vector)"]
        V_COS["<=> operator<br/>(vector, vector)"]
        V_L1["<+> operator<br/>(vector, vector)"]
    end
    
    subgraph "Halfvec Type Operators"
        H_L2["<-> operator<br/>(halfvec, halfvec)"]
        H_IP["<#> operator<br/>(halfvec, halfvec)"]
        H_COS["<=> operator<br/>(halfvec, halfvec)"]
        H_L1["<+> operator<br/>(halfvec, halfvec)"]
    end
    
    subgraph "Bit Type Operators"
        B_HAM["<~> operator<br/>(bit, bit)"]
        B_JAC["<%> operator<br/>(bit, bit)"]
    end
    
    subgraph "Sparsevec Type Operators"
        S_L2["<-> operator<br/>(sparsevec, sparsevec)"]
        S_IP["<#> operator<br/>(sparsevec, sparsevec)"]
        S_COS["<=> operator<br/>(sparsevec, sparsevec)"]
        S_L1["<+> operator<br/>(sparsevec, sparsevec)"]
    end
    
    subgraph "C Implementation Functions"
        F_L2["l2_distance<br/>MODULE_PATHNAME"]
        F_VIP["vector_negative_inner_product<br/>MODULE_PATHNAME"]
        F_COS["cosine_distance<br/>MODULE_PATHNAME"]
        F_L1["l1_distance<br/>MODULE_PATHNAME"]
        F_HIP["halfvec_negative_inner_product<br/>MODULE_PATHNAME"]
        F_HAM["hamming_distance<br/>MODULE_PATHNAME"]
        F_JAC["jaccard_distance<br/>MODULE_PATHNAME"]
        F_SIP["sparsevec_negative_inner_product<br/>MODULE_PATHNAME"]
    end
    
    V_L2 --> F_L2
    V_IP --> F_VIP
    V_COS --> F_COS
    V_L1 --> F_L1
    
    H_L2 --> F_L2
    H_IP --> F_HIP
    H_COS --> F_COS
    H_L1 --> F_L1
    
    B_HAM --> F_HAM
    B_JAC --> F_JAC
    
    S_L2 --> F_L2
    S_IP --> F_SIP
    S_COS --> F_COS
    S_L1 --> F_L1
```

Sources: [sql/vector.sql:174-192](), [sql/vector.sql:516-534](), [sql/vector.sql:660-668](), [sql/vector.sql:828-846]()

## Function Forms

All distance operators have corresponding function forms that can be called directly:

### Vector Type Functions

```sql
-- L2 distance
SELECT l2_distance(embedding, '[3,1,2]') FROM items;

-- Inner product (NOT negated in function form)
SELECT inner_product(embedding, '[3,1,2]') FROM items;

-- Cosine distance
SELECT cosine_distance(embedding, '[3,1,2]') FROM items;

-- L1 distance
SELECT l1_distance(embedding, '[3,1,2]') FROM items;
```

Note that `inner_product()` returns the actual inner product value, unlike the `<#>` operator which returns the negative.

### Halfvec Type Functions

The same function names are overloaded for `halfvec`:

```sql
SELECT l2_distance(embedding::halfvec(3), '[3,1,2]') FROM items;
SELECT inner_product(embedding::halfvec(3), '[3,1,2]') FROM items;
SELECT cosine_distance(embedding::halfvec(3), '[3,1,2]') FROM items;
SELECT l1_distance(embedding::halfvec(3), '[3,1,2]') FROM items;
```

### Bit Type Functions

```sql
SELECT hamming_distance(embedding, '101') FROM items;
SELECT jaccard_distance(embedding, '101') FROM items;
```

### Sparsevec Type Functions

```sql
SELECT l2_distance(embedding, '{1:3,3:1,5:2}/5') FROM items;
SELECT inner_product(embedding, '{1:3,3:1,5:2}/5') FROM items;
SELECT cosine_distance(embedding, '{1:3,3:1,5:2}/5') FROM items;
SELECT l1_distance(embedding, '{1:3,3:1,5:2}/5') FROM items;
```

Sources: [sql/vector.sql:34-44](), [sql/vector.sql:364-374](), [sql/vector.sql:652-656](), [sql/vector.sql:721-731]()

## Operator Properties

All distance operators are defined with the `COMMUTATOR` property, indicating that the order of operands can be swapped:

```sql
-- These are equivalent
embedding <-> '[3,1,2]'
'[3,1,2]' <-> embedding
```

This property allows PostgreSQL's query planner to optimize queries regardless of operand order.

Sources: [sql/vector.sql:174-192]()

## Type Compatibility Matrix

The following diagram illustrates which distance metrics are supported by each vector type and which index methods can utilize them:

```mermaid
graph LR
    subgraph "Vector Types"
        VECTOR["vector<br/>single-precision<br/>float32"]
        HALFVEC["halfvec<br/>half-precision<br/>float16"]
        SPARSEVEC["sparsevec<br/>sparse float32"]
        BIT["bit<br/>binary"]
    end
    
    subgraph "Distance Metrics"
        L2["L2 distance<br/><->"]
        IP["Inner product<br/><#>"]
        COS["Cosine distance<br/><=>"]
        L1["L1 distance<br/><+>"]
        HAM["Hamming distance<br/><~>"]
        JAC["Jaccard distance<br/><%>"]
    end
    
    subgraph "Index Methods"
        HNSW["HNSW<br/>hnswhandler"]
        IVF["IVFFlat<br/>ivfflathandler"]
    end
    
    VECTOR --> L2
    VECTOR --> IP
    VECTOR --> COS
    VECTOR --> L1
    
    HALFVEC --> L2
    HALFVEC --> IP
    HALFVEC --> COS
    HALFVEC --> L1
    
    SPARSEVEC --> L2
    SPARSEVEC --> IP
    SPARSEVEC --> COS
    SPARSEVEC --> L1
    
    BIT --> HAM
    BIT --> JAC
    
    L2 --> HNSW
    L2 --> IVF
    IP --> HNSW
    IP --> IVF
    COS --> HNSW
    COS --> IVF
    L1 --> HNSW
    HAM --> HNSW
    HAM --> IVF
    JAC --> HNSW
```

**Key observations:**
- Dense types (`vector`, `halfvec`) support all four standard distance metrics
- Sparse type (`sparsevec`) supports the same metrics but only with HNSW indexing
- Binary type (`bit`) supports Hamming and Jaccard distances
- IVFFlat only supports L2, inner product, cosine, and Hamming distances
- HNSW supports all six distance metrics across all types

Sources: [README.md:248-254](), [README.md:368-373](), [sql/vector.sql:292-332](), [sql/vector.sql:601-648]()

## Query Usage Patterns

### Index-Accelerated Queries

For a query to use an index, it must:
1. Include an `ORDER BY` clause with a distance operator (not a function)
2. Use the operator result directly (not in an expression)
3. Include a `LIMIT` clause
4. Use ascending order (`ASC`, which is the default)

```sql
-- Will use index
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;

-- Will NOT use index (uses function instead of operator)
SELECT * FROM items ORDER BY l2_distance(embedding, '[3,1,2]') LIMIT 5;

-- Will NOT use index (operator result in expression)
SELECT * FROM items ORDER BY (embedding <-> '[3,1,2]') + 0 LIMIT 5;

-- Will NOT use index (descending order)
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' DESC LIMIT 5;
```

Sources: [README.md:883-893]()

### Distance Filtering

Distance operators can be used in `WHERE` clauses for filtering:

```sql
-- Get vectors within distance 5
SELECT * FROM items WHERE embedding <-> '[3,1,2]' < 5;
```

However, this alone won't use an index. Combine with `ORDER BY` and `LIMIT` for index usage:

```sql
SELECT * FROM items 
WHERE embedding <-> '[3,1,2]' < 5 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 10;
```

With iterative index scans (version 0.8.0+), you can use a materialized CTE for better performance with distance filters:

```sql
WITH nearest_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    ORDER BY distance 
    LIMIT 5
) 
SELECT * FROM nearest_results 
WHERE distance < 5 
ORDER BY distance;
```

Sources: [README.md:151-158](), [README.md:500-509]()

## Operator Class Registration

Each distance operator is registered in an operator class for each supported index method. The operator classes define:
- Which operator is used for ordering (`FOR ORDER BY float_ops`)
- Which support functions are needed for distance calculations
- Which vector type and index method combination is supported

Example operator class definition for vector L2 distance with HNSW:

```sql
CREATE OPERATOR CLASS vector_l2_ops
    FOR TYPE vector USING hnsw AS
    OPERATOR 1 <-> (vector, vector) FOR ORDER BY float_ops,
    FUNCTION 1 vector_l2_squared_distance(vector, vector);
```

The `OPERATOR 1` line registers the `<->` operator as an ordering operator, allowing queries with `ORDER BY embedding <-> value` to use the HNSW index.

For more details on operator classes and their role in indexing, see [Operator Classes](#4.3).

Sources: [sql/vector.sql:313-316](), [sql/vector.sql:625-629]()

## Arithmetic and Utility Operators

In addition to distance operators, pgvector provides arithmetic operators for vector manipulation:

| Operator | Operation | Types |
|----------|-----------|-------|
| `+` | Element-wise addition | vector, halfvec |
| `-` | Element-wise subtraction | vector, halfvec |
| `*` | Element-wise multiplication | vector, halfvec |
| `\|\|` | Concatenation | vector, halfvec |

These operators are useful for preprocessing but do not directly participate in distance calculations or indexing.

Example usage:

```sql
-- Combine two vectors
SELECT '[1,2]'::vector || '[3,4]'::vector;  -- Returns [1,2,3,4]

-- Element-wise operations
SELECT '[1,2,3]'::vector + '[4,5,6]'::vector;  -- Returns [5,7,9]
SELECT '[1,2,3]'::vector * '[2,2,2]'::vector;  -- Returns [2,4,6]
```

Sources: [README.md:955-965](), [sql/vector.sql:194-210]()

## Internal Distance Functions

Some distance functions are used internally by indexes but not exposed as user-facing operators:

### Vector Type Internal Functions

- `vector_l2_squared_distance(vector, vector)`: Returns squared L2 distance (used by indexes to avoid square root computation)
- `vector_negative_inner_product(vector, vector)`: Used directly by the `<#>` operator
- `vector_spherical_distance(vector, vector)`: Used internally for cosine distance calculations

### Halfvec Type Internal Functions

- `halfvec_l2_squared_distance(halfvec, halfvec)`
- `halfvec_negative_inner_product(halfvec, halfvec)`
- `halfvec_spherical_distance(halfvec, halfvec)`

### Sparsevec Type Internal Functions

- `sparsevec_l2_squared_distance(sparsevec, sparsevec)`
- `sparsevec_negative_inner_product(sparsevec, sparsevec)`

These functions are registered as support functions in operator classes and are called by the index access methods during search operations.

Sources: [sql/vector.sql:96-103](), [sql/vector.sql:426-433](), [sql/vector.sql:762-766]()

## Special Considerations

### NULL and NaN Values

Distance operators and functions handle special values as follows:
- `NULL` vectors are not indexed and return `NULL` for distance calculations
- Vectors with `NaN`, `Infinity`, or `-Infinity` elements are rejected during input validation
- For cosine distance, zero vectors (all elements are 0) are not indexed

### Dimension Compatibility

Distance operations require both operands to have the same number of dimensions. Attempting to compute distance between vectors of different dimensions results in an error:

```sql
-- ERROR: different vector dimensions
SELECT '[1,2,3]'::vector <-> '[1,2]'::vector;
```

However, comparison operators (`<`, `<=`, `>`, `>=`, `=`, `<>`) were updated in version 0.7.0 to support vectors with different dimensions, enabling ordering operations across mixed-dimension data.

Sources: [README.md:928-941](), [CHANGELOG.md:55]()

### Performance Notes

- Operator form is optimized for index scans
- Function form may be more readable for explicit calculations
- For normalized vectors (length = 1), inner product provides best performance for similarity search
- Squared distance functions avoid expensive square root operations during index scans

The next sections provide deeper dives into [specific distance metrics](#4.1), [implementation details](#4.2), and [operator class mechanics](#4.3).

---

# Page: Distance Metrics Overview

# Distance Metrics Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)

</details>



## Purpose and Scope

This page provides a comprehensive survey of all distance metrics supported by pgvector. It covers the mathematical definitions, SQL operators, supported vector types, and index compatibility for each metric. For details on the C implementations and SIMD optimizations of these distance functions, see [Distance Function Implementation](#4.2). For information on how distance operators integrate with index access methods, see [Operator Classes](#4.3).

## Supported Distance Metrics

pgvector supports six distance metrics across four vector data types. The choice of distance metric depends on the nature of your data and the similarity measure that best suits your application.

| Distance Metric | SQL Operator | Function Name | Vector Types | Index Support |
|----------------|--------------|---------------|--------------|---------------|
| L2 (Euclidean) | `<->` | `l2_distance()` | vector, halfvec, sparsevec | HNSW, IVFFlat |
| Inner Product (negative) | `<#>` | `inner_product()` | vector, halfvec, sparsevec | HNSW, IVFFlat |
| Cosine Distance | `<=>` | `cosine_distance()` | vector, halfvec, sparsevec | HNSW, IVFFlat |
| L1 (Manhattan) | `<+>` | `l1_distance()` | vector, halfvec, sparsevec | HNSW only |
| Hamming | `<~>` | `hamming_distance()` | bit | HNSW, IVFFlat |
| Jaccard | `<%>` | `jaccard_distance()` | bit | HNSW only |

Sources: [README.md:136-143](), [README.md:956-1066]()

## Distance Metric Architecture

```mermaid
graph TB
    subgraph "Dense Vector Metrics"
        L2["L2 Distance<br/><-><br/>l2_distance()"]
        IP["Inner Product<br/><#><br/>inner_product()"]
        COS["Cosine Distance<br/><=><br/>cosine_distance()"]
        L1["L1 Distance<br/><+><br/>l1_distance()"]
    end
    
    subgraph "Binary Vector Metrics"
        HAM["Hamming Distance<br/><~><br/>hamming_distance()"]
        JAC["Jaccard Distance<br/><%><br/>jaccard_distance()"]
    end
    
    subgraph "Vector Types"
        VEC["vector<br/>float32"]
        HALF["halfvec<br/>float16"]
        SPARSE["sparsevec<br/>sparse"]
        BIT["bit<br/>binary"]
    end
    
    subgraph "Index Methods"
        HNSW["HNSW Index<br/>hnswhandler"]
        IVF["IVFFlat Index<br/>ivfflathandler"]
    end
    
    VEC --> L2
    VEC --> IP
    VEC --> COS
    VEC --> L1
    
    HALF --> L2
    HALF --> IP
    HALF --> COS
    HALF --> L1
    
    SPARSE --> L2
    SPARSE --> IP
    SPARSE --> COS
    SPARSE --> L1
    
    BIT --> HAM
    BIT --> JAC
    
    L2 --> HNSW
    L2 --> IVF
    IP --> HNSW
    IP --> IVF
    COS --> HNSW
    COS --> IVF
    L1 --> HNSW
    HAM --> HNSW
    HAM --> IVF
    JAC --> HNSW
```

**Figure 1: Distance Metrics and Their Relationships**

This diagram shows how distance metrics connect vector types to index methods. Dense vector types (vector, halfvec, sparsevec) support four distance metrics, while binary vectors (bit) support two specialized metrics for binary data.

Sources: [sql/vector.sql:174-192](), [sql/vector.sql:516-534](), [sql/vector.sql:660-668](), [sql/vector.sql:828-846]()

## L2 Distance (Euclidean Distance)

### Definition

L2 distance, also known as Euclidean distance, measures the straight-line distance between two points in vector space. For vectors **a** and **b**, it is computed as:

$$\text{L2}(\mathbf{a}, \mathbf{b}) = \sqrt{\sum_{i=1}^{n} (a_i - b_i)^2}$$

For index operations, pgvector internally uses the squared L2 distance to avoid the expensive square root operation, as it preserves the ordering of distances.

### SQL Interface

The L2 distance operator is `<->`, and the function form is `l2_distance()`:

```sql
-- Using operator
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;

-- Using function
SELECT embedding <-> '[3,1,2]' AS distance FROM items;
SELECT l2_distance(embedding, '[3,1,2]') AS distance FROM items;
```

### Implementation Mapping

```mermaid
graph LR
    subgraph "SQL Layer"
        OP["Operator: <->"]
        FUNC["Function: l2_distance()"]
    end
    
    subgraph "C Functions - vector type"
        L2_DIST["l2_distance(vector, vector)"]
        L2_SQ["vector_l2_squared_distance()"]
    end
    
    subgraph "C Functions - halfvec type"
        HALF_L2["halfvec_l2_distance()"]
        HALF_L2_SQ["halfvec_l2_squared_distance()"]
    end
    
    subgraph "C Functions - sparsevec type"
        SPARSE_L2["sparsevec_l2_distance()"]
        SPARSE_L2_SQ["sparsevec_l2_squared_distance()"]
    end
    
    subgraph "Operator Classes"
        VEC_L2_OPS["vector_l2_ops"]
        HALF_L2_OPS["halfvec_l2_ops"]
        SPARSE_L2_OPS["sparsevec_l2_ops"]
    end
    
    OP --> FUNC
    FUNC --> L2_DIST
    FUNC --> HALF_L2
    FUNC --> SPARSE_L2
    
    L2_SQ --> VEC_L2_OPS
    HALF_L2_SQ --> HALF_L2_OPS
    SPARSE_L2_SQ --> SPARSE_L2_OPS
    
    VEC_L2_OPS --> HNSW["HNSW/IVFFlat"]
    HALF_L2_OPS --> HNSW
    SPARSE_L2_OPS --> HNSW_ONLY["HNSW only"]
```

**Figure 2: L2 Distance Implementation Mapping**

Sources: [sql/vector.sql:34-36](), [sql/vector.sql:96-98](), [sql/vector.sql:174-177](), [sql/vector.sql:292-296](), [sql/vector.sql:313-316]()

### Vector Type Support

L2 distance is available for all dense vector types:

| Type | Storage Size | Function Definition | Squared Distance Function |
|------|-------------|---------------------|---------------------------|
| vector | 4 bytes/dim | [sql/vector.sql:34-36]() | [sql/vector.sql:96-98]() |
| halfvec | 2 bytes/dim | [sql/vector.sql:364-366]() | [sql/vector.sql:426-428]() |
| sparsevec | 8 bytes/nnz | [sql/vector.sql:721-723]() | [sql/vector.sql:762-764]() |

### Index Support

Both HNSW and IVFFlat indexes support L2 distance for vector and halfvec types. Only HNSW supports sparsevec with L2 distance.

**HNSW operator classes:**
- `vector_l2_ops` - [sql/vector.sql:313-316]()
- `halfvec_l2_ops` - [sql/vector.sql:625-629]()
- `sparsevec_l2_ops` - [sql/vector.sql:895-899]()

**IVFFlat operator classes:**
- `vector_l2_ops` - [sql/vector.sql:292-296]()
- `halfvec_l2_ops` - [sql/vector.sql:601-606]()

Sources: [sql/vector.sql:292-333](), [sql/vector.sql:601-649](), [sql/vector.sql:895-918]()

### Use Cases

L2 distance is suitable when the absolute magnitude of vectors matters. Common applications include:
- Computer vision embeddings where spatial relationships are important
- Physical measurements or coordinates
- General-purpose similarity when no specific geometric property is required

Sources: [README.md:71-75]()

## Inner Product (Negative)

### Definition

Inner product (dot product) measures the projection of one vector onto another. For vectors **a** and **b**:

$$\text{IP}(\mathbf{a}, \mathbf{b}) = \sum_{i=1}^{n} a_i \cdot b_i$$

PostgreSQL only supports ascending order index scans, so pgvector returns the **negative inner product** through the `<#>` operator. To get the actual inner product, multiply the result by -1.

### SQL Interface

```sql
-- Using operator (returns negative inner product)
SELECT * FROM items ORDER BY embedding <#> '[3,1,2]' LIMIT 5;

-- Get actual inner product
SELECT (embedding <#> '[3,1,2]') * -1 AS inner_product FROM items;

-- Using function (returns positive inner product)
SELECT inner_product(embedding, '[3,1,2]') AS inner_product FROM items;
```

### Implementation Mapping

```mermaid
graph LR
    subgraph "SQL Layer"
        OP["Operator: <#>"]
        FUNC["Function: inner_product()"]
    end
    
    subgraph "C Functions - vector type"
        IP["inner_product(vector, vector)"]
        NEG_IP["vector_negative_inner_product()"]
    end
    
    subgraph "C Functions - halfvec type"
        HALF_IP["halfvec_inner_product()"]
        HALF_NEG_IP["halfvec_negative_inner_product()"]
    end
    
    subgraph "C Functions - sparsevec type"
        SPARSE_IP["sparsevec_inner_product()"]
        SPARSE_NEG_IP["sparsevec_negative_inner_product()"]
    end
    
    subgraph "Operator Classes"
        VEC_IP_OPS["vector_ip_ops"]
        HALF_IP_OPS["halfvec_ip_ops"]
        SPARSE_IP_OPS["sparsevec_ip_ops"]
    end
    
    OP --> NEG_IP
    FUNC --> IP
    OP --> HALF_NEG_IP
    FUNC --> HALF_IP
    OP --> SPARSE_NEG_IP
    FUNC --> SPARSE_IP
    
    NEG_IP --> VEC_IP_OPS
    HALF_NEG_IP --> HALF_IP_OPS
    SPARSE_NEG_IP --> SPARSE_IP_OPS
    
    VEC_IP_OPS --> HNSW["HNSW/IVFFlat"]
    HALF_IP_OPS --> HNSW
    SPARSE_IP_OPS --> HNSW_ONLY["HNSW only"]
```

**Figure 3: Inner Product Implementation Mapping**

Sources: [sql/vector.sql:37-39](), [sql/vector.sql:99-101](), [sql/vector.sql:179-182](), [sql/vector.sql:298-304](), [sql/vector.sql:318-321]()

### Vector Type Support

Inner product is available for all dense vector types:

| Type | Function Definition | Negative Function |
|------|---------------------|-------------------|
| vector | [sql/vector.sql:37-39]() | [sql/vector.sql:99-101]() |
| halfvec | [sql/vector.sql:367-369]() | [sql/vector.sql:429-431]() |
| sparsevec | [sql/vector.sql:724-726]() | [sql/vector.sql:765-767]() |

### Index Support

Both HNSW and IVFFlat support inner product indexing for vector and halfvec types. Only HNSW supports sparsevec.

**HNSW operator classes:**
- `vector_ip_ops` - [sql/vector.sql:318-321]()
- `halfvec_ip_ops` - [sql/vector.sql:631-635]()
- `sparsevec_ip_ops` - [sql/vector.sql:901-905]()

**IVFFlat operator classes:**
- `vector_ip_ops` - [sql/vector.sql:298-304]()
- `halfvec_ip_ops` - [sql/vector.sql:608-615]()

The inner product operator classes use `vector_spherical_distance()` and `vector_norm()` functions for certain index operations related to normalization.

Sources: [sql/vector.sql:298-327](), [sql/vector.sql:608-642](), [sql/vector.sql:901-912]()

### Use Cases

Inner product is optimal for:
- Normalized vectors (embeddings with unit length)
- Maximum similarity scoring
- Neural network embeddings like OpenAI's, which are pre-normalized to length 1

When vectors are normalized to length 1, inner product is equivalent to cosine similarity but computationally faster.

Sources: [README.md:712-716]()

## Cosine Distance

### Definition

Cosine distance measures the angle between two vectors, independent of their magnitudes. For vectors **a** and **b**:

$$\text{cosine\_distance}(\mathbf{a}, \mathbf{b}) = 1 - \frac{\mathbf{a} \cdot \mathbf{b}}{||\mathbf{a}|| \cdot ||\mathbf{b}||}$$

The cosine similarity is `1 - cosine_distance`. Cosine distance ranges from 0 (identical direction) to 2 (opposite directions).

### SQL Interface

```sql
-- Using operator
SELECT * FROM items ORDER BY embedding <=> '[3,1,2]' LIMIT 5;

-- Get cosine similarity instead of distance
SELECT 1 - (embedding <=> '[3,1,2]') AS cosine_similarity FROM items;

-- Using function
SELECT cosine_distance(embedding, '[3,1,2]') AS distance FROM items;
```

### Implementation Mapping

```mermaid
graph LR
    subgraph "SQL Layer"
        OP["Operator: <=>"]
        FUNC["Function: cosine_distance()"]
    end
    
    subgraph "C Functions - vector type"
        COS_DIST["cosine_distance(vector, vector)"]
        NEG_IP_V["vector_negative_inner_product()"]
        NORM_V["vector_norm()"]
    end
    
    subgraph "C Functions - halfvec type"
        HALF_COS["halfvec_cosine_distance()"]
        HALF_NEG_IP["halfvec_negative_inner_product()"]
        L2_NORM_H["l2_norm(halfvec)"]
    end
    
    subgraph "C Functions - sparsevec type"
        SPARSE_COS["sparsevec_cosine_distance()"]
        SPARSE_NEG_IP["sparsevec_negative_inner_product()"]
        L2_NORM_S["l2_norm(sparsevec)"]
    end
    
    subgraph "Operator Classes"
        VEC_COS_OPS["vector_cosine_ops"]
        HALF_COS_OPS["halfvec_cosine_ops"]
        SPARSE_COS_OPS["sparsevec_cosine_ops"]
    end
    
    OP --> FUNC
    FUNC --> COS_DIST
    FUNC --> HALF_COS
    FUNC --> SPARSE_COS
    
    COS_DIST --> NEG_IP_V
    COS_DIST --> NORM_V
    
    NEG_IP_V --> VEC_COS_OPS
    NORM_V --> VEC_COS_OPS
    HALF_NEG_IP --> HALF_COS_OPS
    L2_NORM_H --> HALF_COS_OPS
    SPARSE_NEG_IP --> SPARSE_COS_OPS
    L2_NORM_S --> SPARSE_COS_OPS
    
    VEC_COS_OPS --> HNSW["HNSW/IVFFlat"]
    HALF_COS_OPS --> HNSW
    SPARSE_COS_OPS --> HNSW_ONLY["HNSW only"]
```

**Figure 4: Cosine Distance Implementation Mapping**

Cosine distance operator classes require both the negative inner product function and a norm function because the implementation normalizes vectors using their L2 norms.

Sources: [sql/vector.sql:40-42](), [sql/vector.sql:184-187](), [sql/vector.sql:305-311](), [sql/vector.sql:323-327]()

### Vector Type Support

Cosine distance is available for all dense vector types:

| Type | Function Definition | Supporting Functions |
|------|---------------------|---------------------|
| vector | [sql/vector.sql:40-42]() | `vector_norm()` [sql/vector.sql:49-51]() |
| halfvec | [sql/vector.sql:370-372]() | `l2_norm(halfvec)` [sql/vector.sql:379-381]() |
| sparsevec | [sql/vector.sql:727-729]() | `l2_norm(sparsevec)` [sql/vector.sql:733-735]() |

### Index Support

Both HNSW and IVFFlat support cosine distance for vector and halfvec types. Only HNSW supports sparsevec.

**HNSW operator classes:**
- `vector_cosine_ops` - [sql/vector.sql:323-327]()
- `halfvec_cosine_ops` - [sql/vector.sql:637-642]()
- `sparsevec_cosine_ops` - [sql/vector.sql:907-912]()

**IVFFlat operator classes:**
- `vector_cosine_ops` - [sql/vector.sql:305-311]()
- `halfvec_cosine_ops` - [sql/vector.sql:616-623]()

Note that zero vectors are not indexed for cosine distance as they have undefined direction.

Sources: [sql/vector.sql:305-327](), [sql/vector.sql:616-642](), [sql/vector.sql:907-912](), [README.md:928]()

### Use Cases

Cosine distance is ideal for:
- Text embeddings and document similarity
- Comparing vectors of different magnitudes
- Semantic search applications
- Any scenario where only the direction (not magnitude) matters

Sources: [README.md:173-177]()

## L1 Distance (Manhattan/Taxicab Distance)

### Definition

L1 distance, also known as Manhattan or taxicab distance, is the sum of absolute differences between corresponding elements. For vectors **a** and **b**:

$$\text{L1}(\mathbf{a}, \mathbf{b}) = \sum_{i=1}^{n} |a_i - b_i|$$

This metric was added in version 0.7.0 and is only supported by HNSW indexes.

### SQL Interface

```sql
-- Using operator
SELECT * FROM items ORDER BY embedding <+> '[3,1,2]' LIMIT 5;

-- Using function
SELECT l1_distance(embedding, '[3,1,2]') AS distance FROM items;
```

### Implementation Mapping

```mermaid
graph LR
    subgraph "SQL Layer"
        OP["Operator: <+>"]
        FUNC["Function: l1_distance()"]
    end
    
    subgraph "C Functions"
        L1_V["l1_distance(vector, vector)"]
        L1_H["l1_distance(halfvec, halfvec)"]
        L1_S["l1_distance(sparsevec, sparsevec)"]
    end
    
    subgraph "Operator Classes - HNSW only"
        VEC_L1_OPS["vector_l1_ops"]
        HALF_L1_OPS["halfvec_l1_ops"]
        SPARSE_L1_OPS["sparsevec_l1_ops"]
    end
    
    OP --> FUNC
    FUNC --> L1_V
    FUNC --> L1_H
    FUNC --> L1_S
    
    L1_V --> VEC_L1_OPS
    L1_H --> HALF_L1_OPS
    L1_S --> SPARSE_L1_OPS
    
    VEC_L1_OPS --> HNSW["HNSW Index"]
    HALF_L1_OPS --> HNSW
    SPARSE_L1_OPS --> HNSW
```

**Figure 5: L1 Distance Implementation Mapping**

Sources: [sql/vector.sql:43-45](), [sql/vector.sql:189-192](), [sql/vector.sql:329-332]()

### Vector Type Support

L1 distance is available for all dense vector types:

| Type | Function Definition | Added |
|------|---------------------|-------|
| vector | [sql/vector.sql:43-45]() | 0.5.0 |
| halfvec | [sql/vector.sql:373-375]() | 0.7.0 |
| sparsevec | [sql/vector.sql:730-732]() | 0.7.0 |

### Index Support

**L1 distance is only supported by HNSW indexes**, not IVFFlat. This was added in version 0.7.0.

**HNSW operator classes:**
- `vector_l1_ops` - [sql/vector.sql:329-332]()
- `halfvec_l1_ops` - [sql/vector.sql:644-648]()
- `sparsevec_l1_ops` - [sql/vector.sql:914-918]()

Sources: [sql/vector.sql:329-332](), [sql/vector.sql:644-648](), [sql/vector.sql:914-918](), [CHANGELOG.md:92](), [CHANGELOG.md:47]()

### Use Cases

L1 distance is useful for:
- Sparse data where most dimensions are zero
- Cases where you want to penalize differences equally across all dimensions
- Applications requiring robustness to outliers (compared to L2)

Sources: [README.md:230-234]()

## Hamming Distance

### Definition

Hamming distance measures the number of differing bits between two binary vectors. For binary vectors **a** and **b**:

$$\text{Hamming}(\mathbf{a}, \mathbf{b}) = \sum_{i=1}^{n} [a_i \neq b_i]$$

This metric is only applicable to the `bit` type (binary vectors) and was added in version 0.7.0.

### SQL Interface

```sql
-- Using operator
SELECT * FROM items ORDER BY embedding <~> '101' LIMIT 5;

-- Using function
SELECT hamming_distance(embedding, '101') AS distance FROM items;
```

### Implementation Mapping

```mermaid
graph LR
    subgraph "SQL Layer"
        OP["Operator: <~>"]
        FUNC["Function: hamming_distance()"]
    end
    
    subgraph "C Functions"
        HAM["hamming_distance(bit, bit)"]
    end
    
    subgraph "Support Functions"
        IVF_BIT["ivfflat_bit_support(internal)"]
        HNSW_BIT["hnsw_bit_support(internal)"]
    end
    
    subgraph "Operator Classes"
        BIT_HAM_IVF["bit_hamming_ops<br/>IVFFlat"]
        BIT_HAM_HNSW["bit_hamming_ops<br/>HNSW"]
    end
    
    OP --> FUNC
    FUNC --> HAM
    
    HAM --> BIT_HAM_IVF
    HAM --> BIT_HAM_HNSW
    IVF_BIT --> BIT_HAM_IVF
    HNSW_BIT --> BIT_HAM_HNSW
    
    BIT_HAM_IVF --> IVF["IVFFlat Index"]
    BIT_HAM_HNSW --> HNSW["HNSW Index"]
```

**Figure 6: Hamming Distance Implementation Mapping**

Sources: [sql/vector.sql:652-657](), [sql/vector.sql:660-663](), [sql/vector.sql:672-677](), [sql/vector.sql:679-683]()

### Vector Type Support

Hamming distance is only available for the `bit` type:

| Type | Storage Size | Function Definition |
|------|-------------|---------------------|
| bit | 1 bit/dim (dimensions/8 + 8 bytes) | [sql/vector.sql:652-654]() |

### Index Support

Both HNSW and IVFFlat support Hamming distance for binary vectors.

**HNSW operator class:**
- `bit_hamming_ops` - [sql/vector.sql:679-683]()

**IVFFlat operator class:**
- `bit_hamming_ops` - [sql/vector.sql:672-677]()

Support functions `ivfflat_bit_support()` and `hnsw_bit_support()` handle type-specific index operations.

Sources: [sql/vector.sql:672-683](), [README.md:236-240](), [README.md:573-577]()

### Use Cases

Hamming distance is ideal for:
- Binary quantized vectors for memory-efficient approximate search
- Image hashing (e.g., perceptual hashing)
- Binary feature descriptors
- Binary embeddings from neural networks

The `binary_quantize()` function can convert dense vectors to binary for use with Hamming distance:

```sql
CREATE INDEX ON items USING hnsw ((binary_quantize(embedding)::bit(3)) bit_hamming_ops);
SELECT * FROM items ORDER BY binary_quantize(embedding)::bit(3) <~> binary_quantize('[1,-2,3]') LIMIT 5;
```

Sources: [README.md:581-601](), [sql/vector.sql:55-57]()

## Jaccard Distance

### Definition

Jaccard distance measures dissimilarity between two binary sets. It is defined as one minus the Jaccard index (intersection over union). For binary vectors **a** and **b**:

$$\text{Jaccard}(\mathbf{a}, \mathbf{b}) = 1 - \frac{|\mathbf{a} \cap \mathbf{b}|}{|\mathbf{a} \cup \mathbf{b}|}$$

In terms of bits: `1 - (number of 1-1 matches) / (number of positions where at least one bit is 1)`.

This metric is only applicable to the `bit` type and was added in version 0.7.0. **Jaccard distance is only supported by HNSW indexes.**

### SQL Interface

```sql
-- Using operator
SELECT * FROM items ORDER BY embedding <%> '101' LIMIT 5;

-- Using function
SELECT jaccard_distance(embedding, '101') AS distance FROM items;
```

### Implementation Mapping

```mermaid
graph LR
    subgraph "SQL Layer"
        OP["Operator: <%>"]
        FUNC["Function: jaccard_distance()"]
    end
    
    subgraph "C Functions"
        JAC["jaccard_distance(bit, bit)"]
    end
    
    subgraph "Support Functions"
        HNSW_BIT["hnsw_bit_support(internal)"]
    end
    
    subgraph "Operator Classes - HNSW only"
        BIT_JAC_HNSW["bit_jaccard_ops"]
    end
    
    OP --> FUNC
    FUNC --> JAC
    
    JAC --> BIT_JAC_HNSW
    HNSW_BIT --> BIT_JAC_HNSW
    
    BIT_JAC_HNSW --> HNSW["HNSW Index"]
```

**Figure 7: Jaccard Distance Implementation Mapping**

Sources: [sql/vector.sql:655-657](), [sql/vector.sql:665-668](), [sql/vector.sql:685-689]()

### Vector Type Support

Jaccard distance is only available for the `bit` type:

| Type | Storage Size | Function Definition |
|------|-------------|---------------------|
| bit | 1 bit/dim (dimensions/8 + 8 bytes) | [sql/vector.sql:655-657]() |

### Index Support

**Jaccard distance is only supported by HNSW indexes**, not IVFFlat.

**HNSW operator class:**
- `bit_jaccard_ops` - [sql/vector.sql:685-689]()

Sources: [sql/vector.sql:685-689](), [README.md:242-246](), [README.md:579]()

### Use Cases

Jaccard distance is suitable for:
- Set similarity comparisons
- Binary feature matching where the overlap ratio matters
- Sparse binary vectors where set intersection is meaningful
- Document similarity with binary bag-of-words representations

Sources: [README.md:242-246]()

## Distance Metric Support Matrix

### By Vector Type

| Vector Type | L2 | Inner Product | Cosine | L1 | Hamming | Jaccard |
|-------------|----|--------------:|--------|----|---------:|--------:|
| vector | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ |
| halfvec | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ |
| sparsevec | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ |
| bit | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ |

### By Index Method

| Index Method | L2 | Inner Product | Cosine | L1 | Hamming | Jaccard |
|--------------|----|--------------:|--------|----|---------:|--------:|
| HNSW | ✓ (all dense types + bit for binary) | ✓ (all dense types) | ✓ (all dense types) | ✓ (all dense types) | ✓ (bit only) | ✓ (bit only) |
| IVFFlat | ✓ (vector, halfvec) | ✓ (vector, halfvec) | ✓ (vector, halfvec) | ✗ | ✓ (bit only) | ✗ |

**Key observations:**
- HNSW supports all 6 distance metrics
- IVFFlat supports only 4 metrics (L2, IP, cosine, Hamming)
- L1 and Jaccard are HNSW-exclusive
- Binary metrics (Hamming, Jaccard) are only for the `bit` type
- Dense vector metrics are only for vector, halfvec, and sparsevec types
- sparsevec is only supported by HNSW

Sources: [README.md:204-254](), [README.md:330-373]()

## Distance Function Families

```mermaid
graph TB
    subgraph "Distance Calculation Entry Points"
        SQL_OP["SQL Operators<br/><-> <#> <=> <+> <~> <%>"]
        SQL_FUNC["SQL Functions<br/>l2_distance()<br/>inner_product()<br/>cosine_distance()<br/>l1_distance()<br/>hamming_distance()<br/>jaccard_distance()"]
    end
    
    subgraph "Internal Distance Functions"
        SQ_DIST["Squared Distance Functions<br/>vector_l2_squared_distance<br/>halfvec_l2_squared_distance<br/>sparsevec_l2_squared_distance"]
        NEG_IP["Negative IP Functions<br/>vector_negative_inner_product<br/>halfvec_negative_inner_product<br/>sparsevec_negative_inner_product"]
        SPHERICAL["Spherical Distance Functions<br/>vector_spherical_distance<br/>halfvec_spherical_distance"]
        NORM["Norm Functions<br/>vector_norm<br/>l2_norm(halfvec)<br/>l2_norm(sparsevec)"]
    end
    
    subgraph "Operator Classes Use These"
        OPCLASS["Operator Class Functions<br/>FUNCTION 1: distance for index ordering<br/>FUNCTION 2: norm for normalization<br/>FUNCTION 3: support function<br/>FUNCTION 4: additional norm"]
    end
    
    SQL_OP --> SQL_FUNC
    SQL_FUNC --> SQ_DIST
    SQL_FUNC --> NEG_IP
    
    SQ_DIST --> OPCLASS
    NEG_IP --> OPCLASS
    SPHERICAL --> OPCLASS
    NORM --> OPCLASS
```

**Figure 8: Distance Function Family Architecture**

The distance function system has multiple layers:
1. **User-facing operators and functions** - SQL interface for queries
2. **Internal distance variants** - Optimized versions for index operations (squared distances, negative inner products, spherical distances)
3. **Supporting functions** - Norm calculations and type-specific support functions

This separation allows the index methods to use optimized versions (e.g., squared L2 distance) while providing intuitive SQL functions to users.

Sources: [sql/vector.sql:34-113](), [sql/vector.sql:292-332]()

## Operator Definition Patterns

All distance operators share a common pattern in their SQL definitions:

```sql
CREATE OPERATOR <operator_symbol> (
    LEFTARG = type, 
    RIGHTARG = type, 
    PROCEDURE = function_name,
    COMMUTATOR = '<operator_symbol>'
);
```

The `COMMUTATOR` property indicates that the operator is commutative (distance from A to B equals distance from B to A).

Examples:
- L2: [sql/vector.sql:174-177]()
- Inner product: [sql/vector.sql:179-182]()
- Cosine: [sql/vector.sql:184-187]()
- L1: [sql/vector.sql:189-192]()
- Hamming: [sql/vector.sql:660-663]()
- Jaccard: [sql/vector.sql:665-668]()

Sources: [sql/vector.sql:174-192](), [sql/vector.sql:660-668]()

## Related Topics

- For implementation details, CPU optimizations, and SIMD vectorization of these distance functions, see [Distance Function Implementation](#4.2)
- For information on operator classes and how distance functions integrate with index access methods, see [Operator Classes](#4.3)
- For HNSW index specifics, see [HNSW Overview and Structure](#5.1.1)
- For IVFFlat index specifics, see [IVFFlat Overview and Structure](#5.2.1)
- For binary quantization techniques, see [Binary Quantization](#7.3)

---

# Page: Distance Function Implementation

# Distance Function Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bitvec.c](src/bitvec.c)
- [src/halfutils.c](src/halfutils.c)
- [src/halfutils.h](src/halfutils.h)
- [src/halfvec.c](src/halfvec.c)
- [src/sparsevec.c](src/sparsevec.c)
- [src/vector.c](src/vector.c)
- [test/expected/cast.out](test/expected/cast.out)
- [test/sql/cast.sql](test/sql/cast.sql)

</details>



## Purpose and Scope

This document provides a deep dive into how distance functions are implemented in pgvector, including the mathematical computations and CPU optimization strategies. For an overview of available distance metrics and their mathematical properties, see [Distance Metrics Overview](#4.1). For information about how distance functions integrate with indexes through operator classes, see [Operator Classes](#4.3).

The implementation employs two primary optimization strategies:
1. **Target clones** for the `vector` type, where the compiler generates multiple versions of functions
2. **Runtime dispatch** for `halfvec` and `bit` types, where CPU features are detected at initialization

---

## Distance Function Architecture

Distance calculations are implemented separately for each vector type with type-specific optimizations:

```mermaid
graph TB
    subgraph "User Query Layer"
        SQL["SQL Query<br/>SELECT * FROM items<br/>ORDER BY vec &lt;-&gt; query"]
    end
    
    subgraph "PostgreSQL Function Layer"
        L2["l2_distance()<br/>vector.c:568"]
        IP["inner_product()<br/>vector.c:611"]
        COS["cosine_distance()<br/>vector.c:660"]
        L1["l1_distance()<br/>vector.c:729"]
        HAM["hamming_distance()<br/>bitvec.c"]
        JAC["jaccard_distance()<br/>bitvec.c"]
    end
    
    subgraph "Core Implementation Functions"
        VL2["VectorL2SquaredDistance()<br/>vector.c:549-563<br/>VECTOR_TARGET_CLONES"]
        VIP["VectorInnerProduct()<br/>vector.c:596-606<br/>VECTOR_TARGET_CLONES"]
        VCOS["VectorCosineSimilarity()<br/>vector.c:638-655<br/>VECTOR_TARGET_CLONES"]
        VL1["VectorL1Distance()<br/>vector.c:714-724<br/>VECTOR_TARGET_CLONES"]
    end
    
    subgraph "Halfvec Function Pointers"
        HL2PTR["HalfvecL2SquaredDistance<br/>Function pointer"]
        HIPPTR["HalfvecInnerProduct<br/>Function pointer"]
        HCOSPTR["HalfvecCosineSimilarity<br/>Function pointer"]
        HL1PTR["HalfvecL1Distance<br/>Function pointer"]
    end
    
    subgraph "Halfvec Implementations"
        HL2DEF["HalfvecL2SquaredDistanceDefault<br/>halfutils.c:27-41"]
        HL2F16["HalfvecL2SquaredDistanceF16c<br/>halfutils.c:44-76<br/>AVX + F16C + FMA"]
        HIPDEF["HalfvecInnerProductDefault<br/>halfutils.c:79-89"]
        HIPF16["HalfvecInnerProductF16c<br/>halfutils.c:92-119"]
        HCOSDEF["HalfvecCosineSimilarityDefault<br/>halfutils.c:122-142"]
        HCOSF16["HalfvecCosineSimilarityF16c<br/>halfutils.c:145-192"]
        HL1DEF["HalfvecL1DistanceDefault<br/>halfutils.c:195-205"]
        HL1F16["HalfvecL1DistanceF16c<br/>halfutils.c:209-237"]
    end
    
    subgraph "Bit Function Pointers"
        BHAMPTR["BitHammingDistance<br/>Function pointer"]
        BJACPTR["BitJaccardDistance<br/>Function pointer"]
    end
    
    subgraph "Bit Implementations"
        BHAMDEF["BitHammingDistanceDefault<br/>bitutils.c:47-71<br/>BIT_TARGET_CLONES"]
        BHAMAVX["BitHammingDistanceAvx512Popcount<br/>bitutils.c:74-93<br/>AVX512F + VPOPCNTDQ"]
        BJACDEF["BitJaccardDistanceDefault<br/>bitutils.c:96-129<br/>BIT_TARGET_CLONES"]
        BJACAVX["BitJaccardDistanceAvx512Popcount<br/>bitutils.c:132-157"]
    end
    
    SQL --> L2
    SQL --> IP
    SQL --> COS
    SQL --> L1
    SQL --> HAM
    SQL --> JAC
    
    L2 --> VL2
    IP --> VIP
    COS --> VCOS
    L1 --> VL1
    
    HAM --> BHAMPTR
    JAC --> BJACPTR
    
    BHAMPTR -.->|Runtime<br/>Selection| BHAMDEF
    BHAMPTR -.->|Runtime<br/>Selection| BHAMAVX
    BJACPTR -.->|Runtime<br/>Selection| BJACDEF
    BJACPTR -.->|Runtime<br/>Selection| BJACAVX
    
    HL2PTR -.->|Runtime<br/>Selection| HL2DEF
    HL2PTR -.->|Runtime<br/>Selection| HL2F16
    HIPPTR -.->|Runtime<br/>Selection| HIPDEF
    HIPPTR -.->|Runtime<br/>Selection| HIPF16
    HCOSPTR -.->|Runtime<br/>Selection| HCOSDEF
    HCOSPTR -.->|Runtime<br/>Selection| HCOSF16
    HL1PTR -.->|Runtime<br/>Selection| HL1DEF
    HL1PTR -.->|Runtime<br/>Selection| HL1F16
```

**Sources:** [src/vector.c:549-740](), [src/halfutils.c:1-298](), [src/halfutils.h:13-16](), [src/bitutils.c:1-223](), [src/bitutils.h:11-12]()

---

## Vector Type Distance Functions

The `vector` type uses compile-time optimization through the `VECTOR_TARGET_CLONES` macro, which instructs the compiler to generate multiple versions of each function.

### L2 (Euclidean) Distance

The L2 distance implementation computes the squared distance without the final square root (performed by the caller):

```mermaid
graph LR
    INPUT["Input: dim, ax[], bx[]"]
    LOOP["Loop i=0 to dim<br/>diff = ax[i] - bx[i]<br/>distance += diff * diff"]
    OUTPUT["Output: distance"]
    
    INPUT --> LOOP
    LOOP --> OUTPUT
```

Implementation details:
- Function: `VectorL2SquaredDistance` [src/vector.c:549-563]()
- Marked with `VECTOR_TARGET_CLONES` [src/vector.c:32-36]()
- Returns squared distance to avoid unnecessary sqrt
- Caller applies sqrt in `l2_distance` [src/vector.c:577]()
- Auto-vectorized by compiler with SIMD instructions

### Inner Product

Inner product computes the sum of element-wise products:

```mermaid
graph LR
    INPUT["Input: dim, ax[], bx[]"]
    LOOP["Loop i=0 to dim<br/>distance += ax[i] * bx[i]"]
    OUTPUT["Output: distance"]
    
    INPUT --> LOOP
    LOOP --> OUTPUT
```

Implementation details:
- Function: `VectorInnerProduct` [src/vector.c:596-606]()
- Marked with `VECTOR_TARGET_CLONES`
- Used for both inner product and cosine distance operators
- Negative value returned for index ordering [src/vector.c:635]()

### Cosine Similarity

Cosine similarity requires computing three sums simultaneously in a single pass:

```mermaid
graph TB
    INPUT["Input: dim, ax[], bx[]"]
    INIT["Initialize:<br/>similarity = 0.0<br/>norma = 0.0<br/>normb = 0.0"]
    LOOP["Loop i=0 to dim:<br/>similarity += ax[i] * bx[i]<br/>norma += ax[i] * ax[i]<br/>normb += bx[i] * bx[i]"]
    CALC["Calculate:<br/>similarity / sqrt(norma * normb)"]
    OUTPUT["Output: cosine similarity"]
    
    INPUT --> INIT
    INIT --> LOOP
    LOOP --> CALC
    CALC --> OUTPUT
```

Implementation details:
- Function: `VectorCosineSimilarity` [src/vector.c:638-655]()
- Computes dot product and both norms in single loop for efficiency
- Uses `sqrt(a * b)` instead of `sqrt(a) * sqrt(b)` for numerical stability [src/vector.c:654]()
- Caller clamps result to [-1, 1] range [src/vector.c:679-682]()
- Returns `1.0 - similarity` for distance [src/vector.c:684]()

### L1 (Manhattan) Distance

L1 distance sums absolute differences:

```mermaid
graph LR
    INPUT["Input: dim, ax[], bx[]"]
    LOOP["Loop i=0 to dim<br/>distance += fabsf(ax[i] - bx[i])"]
    OUTPUT["Output: distance"]
    
    INPUT --> LOOP
    LOOP --> OUTPUT
```

Implementation details:
- Function: `VectorL1Distance` [src/vector.c:714-724]()
- Marked with `VECTOR_TARGET_CLONES` despite not requiring FMA [src/vector.c:713]()
- Uses `fabsf` for absolute value
- Auto-vectorized by compiler

**Sources:** [src/vector.c:549-740]()

---

## Halfvec Type Distance Functions

The `halfvec` type uses runtime function pointer dispatch to select optimized implementations based on CPU features detected at initialization.

### Function Pointer Declarations

Function pointers are declared globally and initialized at extension load time:

| Pointer Variable | Default Implementation | Optimized Implementation |
|-----------------|----------------------|--------------------------|
| `HalfvecL2SquaredDistance` | `HalfvecL2SquaredDistanceDefault` | `HalfvecL2SquaredDistanceF16c` |
| `HalfvecInnerProduct` | `HalfvecInnerProductDefault` | `HalfvecInnerProductF16c` |
| `HalfvecCosineSimilarity` | `HalfvecCosineSimilarityDefault` | `HalfvecCosineSimilarityF16c` |
| `HalfvecL1Distance` | `HalfvecL1DistanceDefault` | `HalfvecL1DistanceF16c` |

**Sources:** [src/halfutils.h:13-16](), [src/halfutils.c:22-25]()

### Default Implementations

Default implementations convert half-precision values to float on each access:

```mermaid
graph TB
    START["Start L2 Distance Default"]
    INIT["distance = 0.0"]
    LOOP["For each dimension i:"]
    CONVERT_A["axi = HalfToFloat4(ax[i])"]
    CONVERT_B["bxi = HalfToFloat4(bx[i])"]
    CALC["diff = axi - bxi<br/>distance += diff * diff"]
    CHECK{"i < dim?"}
    RETURN["Return distance"]
    
    START --> INIT
    INIT --> LOOP
    LOOP --> CONVERT_A
    CONVERT_A --> CONVERT_B
    CONVERT_B --> CALC
    CALC --> CHECK
    CHECK -->|Yes| LOOP
    CHECK -->|No| RETURN
```

Implementation characteristics:
- Half-to-float conversion on every element access [src/halfutils.c:35]()
- Auto-vectorized by compiler despite conversions
- Used as fallback on CPUs without F16C support
- Functions: [src/halfutils.c:27-205]()

### F16C Optimized Implementations

F16C implementations use SIMD intrinsics to process 8 half-precision values at once:

```mermaid
graph TB
    START["Start L2 Distance F16c"]
    INIT["distance = 0.0<br/>dist accumulator = _mm256_setzero_ps()<br/>count = (dim / 8) * 8"]
    LOOP8["For i = 0 to count by 8:"]
    LOAD["Load 8 half values:<br/>axi = _mm_loadu_si128(ax + i)<br/>bxi = _mm_loadu_si128(bx + i)"]
    CONVERT["Convert to 8 floats:<br/>axs = _mm256_cvtph_ps(axi)<br/>bxs = _mm256_cvtph_ps(bxi)"]
    CALC["diff = _mm256_sub_ps(axs, bxs)<br/>dist = _mm256_fmadd_ps(diff, diff, dist)"]
    CHECK8{"i < count?"}
    REDUCE["_mm256_storeu_ps(s, dist)<br/>Sum 8 accumulator values"]
    TAIL["Process remaining elements<br/>with HalfToFloat4 conversions"]
    RETURN["Return distance"]
    
    START --> INIT
    INIT --> LOOP8
    LOOP8 --> LOAD
    LOAD --> CONVERT
    CONVERT --> CALC
    CALC --> CHECK8
    CHECK8 -->|Yes| LOOP8
    CHECK8 -->|No| REDUCE
    REDUCE --> TAIL
    TAIL --> RETURN
```

Key optimizations:
- **Batch conversion**: 8 half-precision values converted to float at once using `_mm256_cvtph_ps` [src/halfutils.c:57-58]()
- **FMA instruction**: `_mm256_fmadd_ps` combines multiply and add in single operation [src/halfutils.c:61]()
- **Vector accumulation**: 8 partial sums maintained in parallel [src/halfutils.c:51]()
- **Tail handling**: Remaining elements processed individually [src/halfutils.c:68-73]()

Target attribute specifies required CPU features:
```c
#define TARGET_F16C __attribute__((target("avx,f16c,fma")))
```

**Sources:** [src/halfutils.c:44-237]()

---

## Bit Vector Distance Functions

Bit vectors support Hamming and Jaccard distances using population count (popcount) operations.

### Hamming Distance

Hamming distance counts the number of differing bits:

```mermaid
graph TB
    START["BitHammingDistance"]
    DISPATCH{"CPU has<br/>AVX512 POPCNT?"}
    
    subgraph "Default Implementation"
        DEF_LOOP64["Loop over uint64 chunks:<br/>distance += popcount64(ax[i] ^ bx[i])"]
        DEF_TAIL["Process remaining bytes:<br/>distance += pg_number_of_ones[ax[i] ^ bx[i]]"]
    end
    
    subgraph "AVX512 Implementation"
        AVX_INIT["dist = _mm512_setzero_si512()"]
        AVX_LOOP["Loop over 64-byte chunks:<br/>axs = _mm512_loadu_si512(ax)<br/>bxs = _mm512_loadu_si512(bx)<br/>dist += _mm512_popcnt_epi64(_mm512_xor_si512(axs, bxs))"]
        AVX_REDUCE["distance += _mm512_reduce_add_epi64(dist)"]
        AVX_TAIL["Call default for remaining bytes"]
    end
    
    START --> DISPATCH
    DISPATCH -->|No| DEF_LOOP64
    DISPATCH -->|Yes| AVX_INIT
    
    DEF_LOOP64 --> DEF_TAIL
    
    AVX_INIT --> AVX_LOOP
    AVX_LOOP --> AVX_REDUCE
    AVX_REDUCE --> AVX_TAIL
```

Implementation details:
- Default uses `popcount64` or lookup table [src/bitutils.c:47-71]()
- AVX512 processes 64 bytes per iteration [src/bitutils.c:74-93]()
- XOR operation identifies differing bits
- Popcount counts set bits in XOR result

### Jaccard Distance

Jaccard distance computes `1 - (intersection / union)`:

```mermaid
graph LR
    INIT["Initialize:<br/>ab = 0 (intersection)<br/>aa = 0 (popcount of a)<br/>bb = 0 (popcount of b)"]
    LOOP["For each chunk:<br/>ab += popcount(ax & bx)<br/>aa += popcount(ax)<br/>bb += popcount(bx)"]
    CALC["union = aa + bb - ab<br/>return 1 - (ab / union)"]
    SPECIAL["If ab == 0: return 1"]
    
    INIT --> LOOP
    LOOP --> CALC
    CALC --> SPECIAL
```

Implementation:
- Accumulates three separate popcounts [src/bitutils.c:96-129]()
- AVX512 version processes all three in parallel [src/bitutils.c:132-157]()
- Handles zero intersection case [src/bitutils.c:125-126]()

**Sources:** [src/bitutils.c:47-157]()

---

## CPU Optimization Strategies

pgvector employs two distinct CPU optimization strategies depending on the vector type:

### Strategy Comparison

| Aspect | Target Clones (vector) | Runtime Dispatch (halfvec, bit) |
|--------|----------------------|--------------------------------|
| **Decision time** | Link time | Runtime (extension init) |
| **Mechanism** | `__attribute__((target_clones))` | Function pointers |
| **Overhead** | Indirect call per invocation | Single initialization check |
| **CPU features** | Default + FMA | Multiple implementations |
| **Flexibility** | Compiler controlled | Explicit control |
| **Files** | [src/vector.c:32-36]() | [src/halfutils.c:276-298](), [src/bitutils.c:205-222]() |

### Target Clones Implementation

The `VECTOR_TARGET_CLONES` macro instructs the compiler to generate multiple function versions:

```c
#if defined(USE_TARGET_CLONES) && !defined(__FMA__)
#define VECTOR_TARGET_CLONES __attribute__((target_clones("default", "fma")))
#else
#define VECTOR_TARGET_CLONES
#endif
```

Behavior:
- Compiler generates two versions: one baseline, one with FMA instructions
- CPU dispatcher automatically selects appropriate version at each call
- Applied to: `VectorL2SquaredDistance`, `VectorInnerProduct`, `VectorCosineSimilarity`, `VectorL1Distance`
- Only enabled when FMA not available by default [src/vector.c:32-36]()

### Runtime Dispatch Implementation

Runtime dispatch uses function pointers set during extension initialization:

```mermaid
graph TB
    START["_PG_init()"]
    INIT_BIT["BitvecInit()"]
    INIT_HALF["HalfvecInit()"]
    
    subgraph "HalfvecInit"
        SET_DEFAULT_H["Set default implementations:<br/>HalfvecL2SquaredDistance = ...Default<br/>HalfvecInnerProduct = ...Default<br/>..."]
        CHECK_F16C{"SupportsCpuFeature<br/>(AVX | F16C | FMA)"}
        SET_F16C["Set F16C implementations:<br/>HalfvecL2SquaredDistance = ...F16c<br/>HalfvecInnerProduct = ...F16c<br/>..."]
    end
    
    subgraph "BitvecInit"
        SET_DEFAULT_B["Set default implementations:<br/>BitHammingDistance = ...Default<br/>BitJaccardDistance = ...Default"]
        CHECK_AVX512{"SupportsAvx512Popcount()"}
        SET_AVX512["Set AVX512 implementations:<br/>BitHammingDistance = ...Avx512Popcount<br/>BitJaccardDistance = ...Avx512Popcount"]
    end
    
    START --> INIT_BIT
    START --> INIT_HALF
    
    INIT_HALF --> SET_DEFAULT_H
    SET_DEFAULT_H --> CHECK_F16C
    CHECK_F16C -->|Yes| SET_F16C
    CHECK_F16C -->|No| DONE_H
    SET_F16C --> DONE_H
    
    INIT_BIT --> SET_DEFAULT_B
    SET_DEFAULT_B --> CHECK_AVX512
    CHECK_AVX512 -->|Yes| SET_AVX512
    CHECK_AVX512 -->|No| DONE_B
    SET_AVX512 --> DONE_B
```

**Sources:** [src/vector.c:47-55](), [src/halfutils.c:276-298](), [src/bitutils.c:205-222]()

---

## CPU Feature Detection

CPU feature detection uses platform-specific intrinsics to query CPU capabilities.

### Halfvec F16C Detection

The `SupportsCpuFeature` function checks for AVX, F16C, FMA, and OS support:

```mermaid
graph TB
    START["SupportsCpuFeature(feature)"]
    CPUID1["Execute CPUID leaf 1<br/>__get_cpuid(1, ...)"]
    CHECK_XSAVE{"ECX has<br/>OSXSAVE bit?"}
    CHECK_XGETBV{"_xgetbv(0) & 6<br/>== 6?"}
    CHECK_FEATURE{"ECX has<br/>requested feature?"}
    
    TRUE["Return true"]
    FALSE["Return false"]
    
    START --> CPUID1
    CPUID1 --> CHECK_XSAVE
    CHECK_XSAVE -->|No| FALSE
    CHECK_XSAVE -->|Yes| CHECK_XGETBV
    CHECK_XGETBV -->|No| FALSE
    CHECK_XGETBV -->|Yes| CHECK_FEATURE
    CHECK_FEATURE -->|Yes| TRUE
    CHECK_FEATURE -->|No| FALSE
```

Detection steps:
1. **OSXSAVE check**: Verify OS supports XSAVE instruction [src/halfutils.c:264-265]()
2. **Register check**: Ensure XMM and YMM registers enabled [src/halfutils.c:268-269]()
3. **Feature check**: Verify CPU supports requested features [src/halfutils.c:272]()

**Sources:** [src/halfutils.c:252-273]()

### Bit AVX512 Detection

The `SupportsAvx512Popcount` function checks for AVX512F and AVX512VPOPCNTDQ:

```mermaid
graph TB
    START["SupportsAvx512Popcount()"]
    CPUID1["Execute CPUID leaf 1"]
    CHECK_XSAVE{"ECX has<br/>OSXSAVE?"}
    CHECK_XGETBV{"_xgetbv(0) & 0xe6<br/>== 0xe6?"}
    CPUID7["Execute CPUID leaf 7<br/>__get_cpuid_count(7, 0, ...)"]
    CHECK_AVX512F{"EBX has<br/>AVX512F?"}
    CHECK_VPOPCNT{"ECX has<br/>AVX512VPOPCNTDQ?"}
    
    TRUE["Return true"]
    FALSE["Return false"]
    
    START --> CPUID1
    CPUID1 --> CHECK_XSAVE
    CHECK_XSAVE -->|No| FALSE
    CHECK_XSAVE -->|Yes| CHECK_XGETBV
    CHECK_XGETBV -->|No| FALSE
    CHECK_XGETBV -->|Yes| CPUID7
    CPUID7 --> CHECK_AVX512F
    CHECK_AVX512F -->|No| FALSE
    CHECK_AVX512F -->|Yes| CHECK_VPOPCNT
    CHECK_VPOPCNT -->|Yes| TRUE
    CHECK_VPOPCNT -->|No| FALSE
```

Detection steps:
1. **OSXSAVE check**: Same as F16C [src/bitutils.c:183-184]()
2. **Register check**: XMM, YMM, and ZMM registers enabled [src/bitutils.c:187-188]()
3. **AVX512F check**: Base AVX512 support [src/bitutils.c:197-198]()
4. **VPOPCNTDQ check**: Population count instruction support [src/bitutils.c:201]()

**Sources:** [src/bitutils.c:171-202]()

---

## Compiler Auto-Vectorization

All distance function loops are written to enable compiler auto-vectorization with the comment `/* Auto-vectorized */`.

### Vectorization Requirements

For successful auto-vectorization, the code follows these patterns:

1. **Simple loop structure**: Fixed iteration count with no early exits
2. **Independent iterations**: No loop-carried dependencies
3. **Aligned operations**: Array indexing without pointer arithmetic
4. **Standard operations**: Addition, multiplication, subtraction only

Example from L2 distance:
```c
/* Auto-vectorized */
for (int i = 0; i < dim; i++)
{
    float diff = ax[i] - bx[i];
    distance += diff * diff;
}
```

### Compiler Optimization Flags

Build system applies aggressive optimization flags:
- `-ftree-vectorize`: Enable auto-vectorization
- `-march=native`: Use CPU-specific instructions (Unix builds)
- `-O2` or `-O3`: High optimization level

When building portable Docker images, `-march=native` is disabled via `OPTFLAGS=""` to ensure compatibility across different CPUs.

**Sources:** [src/vector.c:554-559](), Diagram 6 from high-level overview

---

## Sparse Vector Distance Functions

Sparse vectors implement distance functions differently since they store only non-zero elements. The implementations iterate over stored indices rather than all dimensions.

Implementation locations:
- L2 distance: [src/sparsevec.c]()
- Inner product: [src/sparsevec.c]()
- Cosine distance: [src/sparsevec.c]()
- L1 distance: [src/sparsevec.c]()

For details on sparse vector representation and indexing, see [sparsevec Type](#3.3).

---

## Performance Characteristics

Distance function performance varies by type and CPU features:

| Vector Type | Distance | Default Performance | Optimized Performance | Optimization |
|------------|----------|-------------------|---------------------|--------------|
| `vector` | All | Good | Better | Target clones + auto-vectorization |
| `halfvec` | All | Moderate | Good | F16C SIMD (8 at once) |
| `sparsevec` | All | Depends on sparsity | - | No SIMD optimization |
| `bit` | Hamming | Good | Excellent | AVX512 POPCNT (64 bytes at once) |
| `bit` | Jaccard | Good | Excellent | AVX512 POPCNT (64 bytes at once) |

Key performance factors:
1. **Vector dimensionality**: Higher dimensions benefit more from SIMD
2. **CPU features**: F16C and AVX512 provide substantial speedups
3. **Memory bandwidth**: Large batches may be memory-bound
4. **Cache locality**: Sequential access patterns optimize cache usage

**Sources:** [src/vector.c](), [src/halfutils.c](), [src/bitutils.c]()

---

# Page: Operator Classes

# Operator Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)
- [src/hnsw.c](src/hnsw.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)

</details>



## Purpose and Scope

This page explains operator classes in pgvector, which define how distance operators are bound to index access methods (HNSW and IVFFlat). Operator classes specify which operators can be used with which index types for each vector data type, and provide the support functions needed for index operations.

For information about the distance operators themselves, see [Distance Metrics Overview](#4.1). For details on distance function implementations, see [Distance Function Implementation](#4.2). For information about the index access methods that use these operator classes, see [Index Methods](#5).

---

## Operator Class Fundamentals

### What Are Operator Classes?

In PostgreSQL, an operator class binds operators to an index access method for a specific data type. For pgvector, operator classes define:

1. **Which distance operator** can be used with an index (e.g., `<->` for L2 distance)
2. **Which support functions** the index needs to compute distances
3. **The data type** the operator class works with (vector, halfvec, sparsevec, or bit)
4. **The index method** it applies to (HNSW or IVFFlat)

When you create an index with `CREATE INDEX ON items USING hnsw (embedding vector_l2_ops)`, the `vector_l2_ops` operator class tells PostgreSQL to use the L2 distance operator and associated support functions for HNSW indexing.

### Operator Class Structure

Each operator class declaration in pgvector follows this pattern:

```sql
CREATE OPERATOR CLASS <name>
    FOR TYPE <data_type> USING <index_method> AS
    OPERATOR 1 <operator> FOR ORDER BY float_ops,
    FUNCTION 1 <distance_function>,
    FUNCTION 2 <optional_norm_function>,
    FUNCTION 3 <optional_support_function>,
    ...
```

The operator defines which distance operator the index supports. The functions provide implementations needed by the index access method.

**Sources:** [sql/vector.sql:282-332]()

---

## Operator Classes by Index Method

### IVFFlat Operator Classes

IVFFlat requires 5 support function slots, defined by `amsupport = 5` in the index handler:

```mermaid
graph TB
    subgraph "IVFFlat Support Functions"
        FUNC1["FUNCTION 1<br/>Distance for K-means"]
        FUNC2["FUNCTION 2<br/>Normalization (optional)"]
        FUNC3["FUNCTION 3<br/>Search distance"]
        FUNC4["FUNCTION 4<br/>Normalization (optional)"]
        FUNC5["FUNCTION 5<br/>Type support"]
    end
    
    subgraph "Usage Context"
        KMEANS["K-means Clustering<br/>Uses FUNCTION 1"]
        SEARCH["Search Phase<br/>Uses FUNCTION 3"]
        NORM["Data Normalization<br/>Uses FUNCTION 2/4"]
        CONVERT["Type Conversion<br/>Uses FUNCTION 5"]
    end
    
    FUNC1 --> KMEANS
    FUNC3 --> SEARCH
    FUNC2 --> NORM
    FUNC4 --> NORM
    FUNC5 --> CONVERT
```

**Function Roles:**
- **FUNCTION 1**: Distance function used during k-means clustering to assign vectors to centroids
- **FUNCTION 2**: Normalization function for the indexed column (cosine distance only)
- **FUNCTION 3**: Distance function used during search operations
- **FUNCTION 4**: Normalization function for query vectors (cosine/inner product)
- **FUNCTION 5**: Support function for type conversion (halfvec and bit types only)

**Sources:** [src/ivfflat.c:188-242](), [sql/vector.sql:292-311]()

### HNSW Operator Classes

HNSW requires 3 support function slots, defined by `amsupport = 3` in the index handler:

```mermaid
graph TB
    subgraph "HNSW Support Functions"
        FUNC1["FUNCTION 1<br/>Distance function"]
        FUNC2["FUNCTION 2<br/>Normalization (optional)"]
        FUNC3["FUNCTION 3<br/>Type support (optional)"]
    end
    
    subgraph "Usage Context"
        BUILD["Index Build<br/>Uses FUNCTION 1"]
        SEARCH["Search/Insert<br/>Uses FUNCTION 1"]
        NORM["Query Normalization<br/>Uses FUNCTION 2"]
        CONVERT["Type Conversion<br/>Uses FUNCTION 3"]
    end
    
    FUNC1 --> BUILD
    FUNC1 --> SEARCH
    FUNC2 --> NORM
    FUNC3 --> CONVERT
```

**Function Roles:**
- **FUNCTION 1**: Distance function used for all index operations (build, search, insert)
- **FUNCTION 2**: Normalization function for cosine distance
- **FUNCTION 3**: Support function for type conversion (halfvec, bit, and sparsevec types)

**Sources:** [src/hnsw.c:269-323](), [sql/vector.sql:313-332]()

---

## Operator Classes by Data Type

### Vector Type Operator Classes

The `vector` type supports the most comprehensive set of operator classes:

| Operator Class | Index Method | Operator | Distance Metric | Default |
|----------------|--------------|----------|-----------------|---------|
| vector_ops | btree | `<`, `<=`, `=`, `>=`, `>` | Comparison | Yes |
| vector_l2_ops | ivfflat | `<->` | L2 (Euclidean) | Yes |
| vector_ip_ops | ivfflat | `<#>` | Inner Product | No |
| vector_cosine_ops | ivfflat | `<=>` | Cosine | No |
| vector_l2_ops | hnsw | `<->` | L2 (Euclidean) | No |
| vector_ip_ops | hnsw | `<#>` | Inner Product | No |
| vector_cosine_ops | hnsw | `<=>` | Cosine | No |
| vector_l1_ops | hnsw | `<+>` | L1 (Manhattan) | No |

The IVFFlat `vector_l2_ops` is marked as DEFAULT, making it the default choice when creating an IVFFlat index without specifying an operator class.

**Example Operator Class Definition:**

```sql
CREATE OPERATOR CLASS vector_cosine_ops
    FOR TYPE vector USING hnsw AS
    OPERATOR 1 <=> (vector, vector) FOR ORDER BY float_ops,
    FUNCTION 1 vector_negative_inner_product(vector, vector),
    FUNCTION 2 vector_norm(vector);
```

This defines that for cosine distance with HNSW:
- The operator is `<=>`
- FUNCTION 1 uses negative inner product for the actual distance computation
- FUNCTION 2 normalizes query vectors before search

**Sources:** [sql/vector.sql:283-332]()

### Halfvec Type Operator Classes

The `halfvec` type mirrors the `vector` type operator classes but requires type-specific support functions:

```mermaid
graph LR
    subgraph "Halfvec Operator Classes"
        HV_L2_IVF["halfvec_l2_ops<br/>ivfflat"]
        HV_IP_IVF["halfvec_ip_ops<br/>ivfflat"]
        HV_COS_IVF["halfvec_cosine_ops<br/>ivfflat"]
        HV_L2_HNSW["halfvec_l2_ops<br/>hnsw"]
        HV_IP_HNSW["halfvec_ip_ops<br/>hnsw"]
        HV_COS_HNSW["halfvec_cosine_ops<br/>hnsw"]
        HV_L1_HNSW["halfvec_l1_ops<br/>hnsw"]
    end
    
    subgraph "Support Functions"
        IVF_SUP["ivfflat_halfvec_support"]
        HNSW_SUP["hnsw_halfvec_support"]
    end
    
    HV_L2_IVF --> IVF_SUP
    HV_IP_IVF --> IVF_SUP
    HV_COS_IVF --> IVF_SUP
    HV_L2_HNSW --> HNSW_SUP
    HV_IP_HNSW --> HNSW_SUP
    HV_COS_HNSW --> HNSW_SUP
    HV_L1_HNSW --> HNSW_SUP
```

The `ivfflat_halfvec_support` and `hnsw_halfvec_support` functions handle internal conversion between halfvec and vector representations during indexing. These are registered as FUNCTION 5 for IVFFlat and FUNCTION 3 for HNSW.

**Sources:** [sql/vector.sql:601-648](), [sql/vector.sql:266-276]()

### Bit Type Operator Classes

The `bit` type supports binary vector distances (Hamming and Jaccard):

| Operator Class | Index Method | Operator | Distance Metric |
|----------------|--------------|----------|-----------------|
| bit_hamming_ops | ivfflat | `<~>` | Hamming |
| bit_hamming_ops | hnsw | `<~>` | Hamming |
| bit_jaccard_ops | hnsw | `<%>` | Jaccard |

Note that Jaccard distance is only available with HNSW, not IVFFlat.

**Example:**
```sql
CREATE OPERATOR CLASS bit_hamming_ops
    FOR TYPE bit USING hnsw AS
    OPERATOR 1 <~> (bit, bit) FOR ORDER BY float_ops,
    FUNCTION 1 hamming_distance(bit, bit),
    FUNCTION 3 hnsw_bit_support(internal);
```

**Sources:** [sql/vector.sql:672-689]()

### Sparsevec Type Operator Classes

The `sparsevec` type only supports HNSW indexing (not IVFFlat):

| Operator Class | Index Method | Operator | Distance Metric |
|----------------|--------------|----------|-----------------|
| sparsevec_l2_ops | hnsw | `<->` | L2 |
| sparsevec_ip_ops | hnsw | `<#>` | Inner Product |
| sparsevec_cosine_ops | hnsw | `<=>` | Cosine |
| sparsevec_l1_ops | hnsw | `<+>` | L1 |

All sparsevec operator classes use `hnsw_sparsevec_support` as FUNCTION 3 for type handling.

**Sources:** [sql/vector.sql:895-918]()

---

## Support Function Implementation

### Distance Functions (FUNCTION 1)

The primary distance function differs between index build and search phases for some metrics:

```mermaid
graph TB
    subgraph "IVFFlat FUNCTION 1"
        IVF_L2["vector_l2_squared_distance<br/>Squared L2 for k-means"]
        IVF_IP["vector_negative_inner_product<br/>Negative IP"]
    end
    
    subgraph "IVFFlat FUNCTION 3"
        IVF_L2_SEARCH["l2_distance<br/>Actual L2 for search"]
        IVF_SPHERE["vector_spherical_distance<br/>Spherical distance"]
    end
    
    BUILD["K-means Build"] --> IVF_L2
    SEARCH["Search Phase"] --> IVF_L2_SEARCH
    
    BUILD_IP["K-means Build"] --> IVF_IP
    SEARCH_IP["Search Phase"] --> IVF_SPHERE
```

**Why Different Functions?**

- **L2 Distance**: During k-means clustering, squared L2 distance is used (avoiding the square root) for performance. During search, actual L2 distance is computed for accurate ordering.

- **Inner Product/Cosine**: IVFFlat uses `vector_spherical_distance` during search, which handles normalized vectors appropriately for angular distance computation.

**Sources:** [sql/vector.sql:292-311]()

### Normalization Functions (FUNCTION 2/4)

Normalization functions are used for cosine and inner product distances:

```mermaid
graph LR
    subgraph "Query Processing"
        QUERY["Query Vector"]
        NORM_FUNC["vector_norm or l2_norm"]
        NORMALIZED["Normalized Vector"]
        INDEX_SEARCH["Index Search"]
    end
    
    QUERY --> NORM_FUNC
    NORM_FUNC --> NORMALIZED
    NORMALIZED --> INDEX_SEARCH
```

The normalization occurs in the scan preparation phase:

- **IVFFlat**: Normalization happens in `GetScanValue` when `normprocinfo != NULL`
- **HNSW**: Normalization happens in `GetScanValue` when `support.normprocinfo != NULL`

**Sources:** [src/ivfscan.c:201-233](), [src/hnswscan.c:88-112]()

### Type Support Functions (FUNCTION 3/5)

Type support functions handle conversions for non-standard vector types:

| Function | Purpose |
|----------|---------|
| `ivfflat_halfvec_support` | Converts halfvec to vector for IVFFlat operations |
| `ivfflat_bit_support` | Handles bit type for IVFFlat |
| `hnsw_halfvec_support` | Converts halfvec to vector for HNSW operations |
| `hnsw_bit_support` | Handles bit type for HNSW |
| `hnsw_sparsevec_support` | Handles sparsevec type for HNSW |

These functions are invoked during index operations to ensure type compatibility with the index's internal representation.

**Sources:** [sql/vector.sql:266-279]()

---

## Operator Class Selection and Usage

### How PostgreSQL Selects Operator Classes

When you create an index, PostgreSQL matches the operator class to the column type and index method:

```mermaid
graph TB
    CREATE["CREATE INDEX USING hnsw (col)"]
    CHECK_DEFAULT["Check for DEFAULT<br/>operator class"]
    EXPLICIT["User specifies<br/>operator class"]
    
    CREATE --> CHECK_DEFAULT
    CREATE --> EXPLICIT
    
    CHECK_DEFAULT --> SELECT_DEFAULT["Select default opclass<br/>for data type"]
    EXPLICIT --> SELECT_EXPLICIT["Use specified<br/>operator class"]
    
    SELECT_DEFAULT --> VALIDATE["Validate operator class<br/>hnswvalidate()"]
    SELECT_EXPLICIT --> VALIDATE
    
    VALIDATE --> SUCCESS["Index created"]
```

**Default Selection:**
- For `vector` with IVFFlat: `vector_l2_ops` (marked DEFAULT)
- For `halfvec` with btree: `halfvec_ops` (marked DEFAULT)
- For other combinations: must explicitly specify operator class

**Sources:** [src/hnsw.c:254-258](), [src/ivfflat.c:172-176]()

### Cost Estimation with Operator Classes

The query planner uses operator class information during cost estimation:

```mermaid
graph TB
    PLANNER["Query Planner"]
    OPCLASS["Operator Class"]
    COST_EST["Cost Estimation"]
    
    PLANNER --> CHECK_ORDER["Check FOR ORDER BY<br/>in operator definition"]
    CHECK_ORDER --> OPCLASS
    OPCLASS --> COST_EST
    
    COST_EST --> IVF_COST["ivfflatcostestimate<br/>Ratio based on probes"]
    COST_EST --> HNSW_COST["hnswcostestimate<br/>Based on m, ef_search"]
    
    IVF_COST --> DECISION["Choose index or<br/>sequential scan"]
    HNSW_COST --> DECISION
```

The planner checks if the query's ORDER BY clause matches the operator in the operator class. If not, the index cost is set to infinity, preventing its use:

```c
/* Never use index without order */
if (path->indexorderbys == NIL)
{
    *indexStartupCost = get_float8_infinity();
    *indexTotalCost = get_float8_infinity();
    ...
}
```

**Sources:** [src/ivfflat.c:86-151](), [src/hnsw.c:133-232]()

---

## Support Function Registration

### Retrieving Support Functions

Index methods retrieve support functions during scan initialization:

**IVFFlat:**
```c
so->procinfo = index_getprocinfo(index, 1, IVFFLAT_DISTANCE_PROC);
so->normprocinfo = IvfflatOptionalProcInfo(index, IVFFLAT_NORM_PROC);
```

**HNSW:**
```c
HnswInitSupport(&so->support, index);
```

The `index_getprocinfo` function looks up the support function by number from the operator class definition. The constants define which function slot to access:

- `IVFFLAT_DISTANCE_PROC = 1`
- `IVFFLAT_NORM_PROC = 2` (or 4 for queries)
- `HNSW_DISTANCE_PROC = 1`
- `HNSW_NORM_PROC = 2`

**Sources:** [src/ivfscan.c:287-288](), [src/hnswscan.c:141]()

### Function Invocation During Scans

Support functions are invoked using PostgreSQL's function call infrastructure:

**Distance Calculation:**
```c
distance = DatumGetFloat8(so->distfunc(so->procinfo, so->collation, 
                          PointerGetDatum(&list->center), value));
```

**Normalization:**
```c
if (so->normprocinfo != NULL)
{
    value = IvfflatNormValue(so->typeInfo, so->collation, value);
}
```

The `procinfo` structure caches the function information to avoid repeated lookups during scan operations.

**Sources:** [src/ivfscan.c:74](), [src/ivfscan.c:222-228]()

---

## Complete Operator Class Mapping

### Visual Mapping of All Operator Classes

```mermaid
graph TB
    subgraph "vector Type"
        V_BT["vector_ops<br/>btree"]
        V_L2_IVF["vector_l2_ops<br/>ivfflat (DEFAULT)"]
        V_IP_IVF["vector_ip_ops<br/>ivfflat"]
        V_COS_IVF["vector_cosine_ops<br/>ivfflat"]
        V_L2_HNSW["vector_l2_ops<br/>hnsw"]
        V_IP_HNSW["vector_ip_ops<br/>hnsw"]
        V_COS_HNSW["vector_cosine_ops<br/>hnsw"]
        V_L1_HNSW["vector_l1_ops<br/>hnsw"]
    end
    
    subgraph "halfvec Type"
        HV_BT["halfvec_ops<br/>btree (DEFAULT)"]
        HV_L2_IVF["halfvec_l2_ops<br/>ivfflat"]
        HV_IP_IVF["halfvec_ip_ops<br/>ivfflat"]
        HV_COS_IVF["halfvec_cosine_ops<br/>ivfflat"]
        HV_L2_HNSW["halfvec_l2_ops<br/>hnsw"]
        HV_IP_HNSW["halfvec_ip_ops<br/>hnsw"]
        HV_COS_HNSW["halfvec_cosine_ops<br/>hnsw"]
        HV_L1_HNSW["halfvec_l1_ops<br/>hnsw"]
    end
    
    subgraph "bit Type"
        BIT_HAM_IVF["bit_hamming_ops<br/>ivfflat"]
        BIT_HAM_HNSW["bit_hamming_ops<br/>hnsw"]
        BIT_JAC_HNSW["bit_jaccard_ops<br/>hnsw"]
    end
    
    subgraph "sparsevec Type"
        SV_BT["sparsevec_ops<br/>btree (DEFAULT)"]
        SV_L2_HNSW["sparsevec_l2_ops<br/>hnsw"]
        SV_IP_HNSW["sparsevec_ip_ops<br/>hnsw"]
        SV_COS_HNSW["sparsevec_cosine_ops<br/>hnsw"]
        SV_L1_HNSW["sparsevec_l1_ops<br/>hnsw"]
    end
    
    subgraph "Operators"
        OP_L2["<-> L2"]
        OP_IP["<#> Inner Product"]
        OP_COS["<=> Cosine"]
        OP_L1["<+> L1"]
        OP_HAM["<~> Hamming"]
        OP_JAC["<%> Jaccard"]
    end
    
    V_L2_IVF --> OP_L2
    V_L2_HNSW --> OP_L2
    HV_L2_IVF --> OP_L2
    HV_L2_HNSW --> OP_L2
    SV_L2_HNSW --> OP_L2
    
    V_IP_IVF --> OP_IP
    V_IP_HNSW --> OP_IP
    HV_IP_IVF --> OP_IP
    HV_IP_HNSW --> OP_IP
    SV_IP_HNSW --> OP_IP
    
    V_COS_IVF --> OP_COS
    V_COS_HNSW --> OP_COS
    HV_COS_IVF --> OP_COS
    HV_COS_HNSW --> OP_COS
    SV_COS_HNSW --> OP_COS
    
    V_L1_HNSW --> OP_L1
    HV_L1_HNSW --> OP_L1
    SV_L1_HNSW --> OP_L1
    
    BIT_HAM_IVF --> OP_HAM
    BIT_HAM_HNSW --> OP_HAM
    BIT_JAC_HNSW --> OP_JAC
```

### Support Function Summary Table

| Vector Type | Index Method | Operator Class | FUNCTION 1 | FUNCTION 2 | FUNCTION 3 | FUNCTION 4 | FUNCTION 5 |
|-------------|--------------|----------------|------------|------------|------------|------------|------------|
| vector | ivfflat | vector_l2_ops | `vector_l2_squared_distance` | - | `l2_distance` | - | - |
| vector | ivfflat | vector_ip_ops | `vector_negative_inner_product` | - | `vector_spherical_distance` | `vector_norm` | - |
| vector | ivfflat | vector_cosine_ops | `vector_negative_inner_product` | `vector_norm` | `vector_spherical_distance` | `vector_norm` | - |
| vector | hnsw | vector_l2_ops | `vector_l2_squared_distance` | - | - | - | - |
| vector | hnsw | vector_ip_ops | `vector_negative_inner_product` | - | - | - | - |
| vector | hnsw | vector_cosine_ops | `vector_negative_inner_product` | `vector_norm` | - | - | - |
| vector | hnsw | vector_l1_ops | `l1_distance` | - | - | - | - |
| halfvec | ivfflat | halfvec_l2_ops | `halfvec_l2_squared_distance` | - | `l2_distance` | - | `ivfflat_halfvec_support` |
| halfvec | hnsw | halfvec_l2_ops | `halfvec_l2_squared_distance` | - | `hnsw_halfvec_support` | - | - |
| bit | ivfflat | bit_hamming_ops | `hamming_distance` | - | `hamming_distance` | - | `ivfflat_bit_support` |
| bit | hnsw | bit_hamming_ops | `hamming_distance` | - | `hnsw_bit_support` | - | - |
| bit | hnsw | bit_jaccard_ops | `jaccard_distance` | - | `hnsw_bit_support` | - | - |
| sparsevec | hnsw | sparsevec_l2_ops | `sparsevec_l2_squared_distance` | - | `hnsw_sparsevec_support` | - | - |
| sparsevec | hnsw | sparsevec_cosine_ops | `sparsevec_negative_inner_product` | `l2_norm` | `hnsw_sparsevec_support` | - | - |

**Sources:** [sql/vector.sql:282-918]()

---

## Creating Indexes with Operator Classes

### Explicit Operator Class Specification

When creating an index, you can explicitly specify the operator class:

```sql
-- L2 distance with HNSW (explicit)
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- Cosine distance with IVFFlat (explicit)
CREATE INDEX ON items USING ivfflat (embedding vector_cosine_ops);

-- Inner product with HNSW for halfvec (explicit)
CREATE INDEX ON items USING hnsw (embedding halfvec_ip_ops);

-- Hamming distance with HNSW for bit vectors (explicit)
CREATE INDEX ON items USING hnsw (binary_embedding bit_hamming_ops);
```

### Default Operator Class Usage

If you omit the operator class, PostgreSQL uses the DEFAULT operator class for that type and index method:

```sql
-- Uses vector_l2_ops (the default for vector + ivfflat)
CREATE INDEX ON items USING ivfflat (embedding);

-- Uses halfvec_ops (the default for halfvec + btree)
CREATE INDEX ON items USING btree (embedding);
```

### Query Matching

The query's ORDER BY operator must match the operator class's operator:

```sql
-- This query can use vector_cosine_ops index
SELECT * FROM items ORDER BY embedding <=> '[1,2,3]' LIMIT 10;

-- This query can use vector_l2_ops index
SELECT * FROM items ORDER BY embedding <-> '[1,2,3]' LIMIT 10;

-- This query CANNOT use vector_l2_ops (operator mismatch)
-- Will use sequential scan or different index
SELECT * FROM items ORDER BY embedding <=> '[1,2,3]' LIMIT 10;
```

The planner verifies operator compatibility in cost estimation functions by checking `path->indexorderbys`.

**Sources:** [src/ivfflat.c:99-111](), [src/hnsw.c:146-158]()

---

## Summary

Operator classes in pgvector serve as the binding layer between:
- **Distance operators** (`<->`, `<#>`, `<=>`, `<+>`, `<~>`, `<%>`)
- **Index access methods** (HNSW and IVFFlat)
- **Data types** (vector, halfvec, sparsevec, bit)
- **Support functions** (distance calculations, normalization, type conversion)

Key characteristics:
- **IVFFlat** uses 5 support functions with separate functions for build (k-means) and search phases
- **HNSW** uses 3 support functions with a single distance function for all operations
- **Type-specific support functions** enable halfvec, bit, and sparsevec to work with indexes designed for float32 vectors
- **Normalization functions** are critical for cosine distance to ensure query vectors are normalized
- **Query planner** validates that queries use compatible operators before selecting an index

The operator class system provides the flexibility to support multiple distance metrics and data types while maintaining clean separation between the index implementation and the distance computation logic.

**Sources:** [sql/vector.sql:1-919](), [src/ivfflat.c:1-319](), [src/hnsw.c:1-401]()

---

# Page: Index Methods

# Index Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces the two approximate nearest neighbor (ANN) index methods provided by pgvector: **HNSW** and **IVFFlat**. It covers their purpose, how they integrate with PostgreSQL's index access method interface, their high-level characteristics, and how to choose between them.

For detailed information about building, querying, and configuring HNSW indexes, see [HNSW Index](#5.1). For IVFFlat specifics, see [IVFFlat Index](#5.2). For performance comparisons and recall testing, see [Index Performance and Comparison](#5.3).

## Approximate Nearest Neighbor Search

By default, pgvector performs **exact nearest neighbor search**, which provides perfect recall by computing distances to all vectors in the table. For large datasets, this becomes computationally expensive. Approximate nearest neighbor (ANN) indexes trade some recall accuracy for significant speed improvements by only examining a subset of vectors.

Unlike traditional B-tree or hash indexes that provide deterministic results, ANN indexes may return different results for the same query depending on index parameters and the data distribution. The goal is to find vectors that are "close enough" to the query vector without exhaustive comparison.

**Sources:** [README.md:195-203]()

## Index Methods Architecture

pgvector provides two ANN index methods that integrate with PostgreSQL's index access method (AM) interface:

```mermaid
graph TB
    subgraph "PostgreSQL Core"
        AMAPI["IndexAmRoutine Interface<br/>ambuild, aminsert, amrescan, etc."]
        PLANNER["Query Planner<br/>Cost Estimation"]
        EXECUTOR["Executor<br/>Index Scan Nodes"]
    end
    
    subgraph "pgvector Index Handlers"
        HNSWHANDLER["hnswhandler.c<br/>IndexAmRoutine for HNSW<br/>hnswhandler()"]
        IVFFLATHANDLER["ivfflathandler.c<br/>IndexAmRoutine for IVFFlat<br/>ivfflathandler()"]
    end
    
    subgraph "HNSW Implementation"
        HNSWBUILD["hnswbuild.c<br/>hnswbuild()<br/>hnswbuildCallback()"]
        HNSWINSERT["hnswinsert.c<br/>hnswinsert()<br/>hnswInsertTuple()"]
        HNSWSCAN["hnswscan.c<br/>hnswbeginscan()<br/>hnswgettuple()"]
        HNSWCOST["hnswcostestimate()"]
    end
    
    subgraph "IVFFlat Implementation"
        IVFBUILD["ivfflatbuild.c<br/>ivfflatbuild()<br/>ivfflatBuildCallback()"]
        IVFINSERT["ivfflatinsert.c<br/>ivfflatinsert()"]
        IVFSCAN["ivfflatscan.c<br/>ivfflatbeginscan()<br/>ivfflatgettuple()"]
        IVFCOST["ivfflatcostestimate()"]
    end
    
    AMAPI --> HNSWHANDLER
    AMAPI --> IVFFLATHANDLER
    
    HNSWHANDLER --> HNSWBUILD
    HNSWHANDLER --> HNSWINSERT
    HNSWHANDLER --> HNSWSCAN
    HNSWHANDLER --> HNSWCOST
    
    IVFFLATHANDLER --> IVFBUILD
    IVFFLATHANDLER --> IVFINSERT
    IVFFLATHANDLER --> IVFSCAN
    IVFFLATHANDLER --> IVFCOST
    
    PLANNER --> HNSWCOST
    PLANNER --> IVFCOST
    
    EXECUTOR --> HNSWSCAN
    EXECUTOR --> IVFSCAN
```

Each index method implements the `IndexAmRoutine` interface, which defines callbacks for all index operations:

- **ambuild**: Build a new index from table data
- **aminsert**: Insert a new tuple into the index
- **ambeginscan**: Initialize an index scan
- **amgettuple**: Fetch the next tuple from the scan
- **amrescan**: Restart an index scan with new parameters
- **amcostestimate**: Estimate the cost of using the index for a query

**Sources:** [README.md:199-203](), [README.md:204-328](), [README.md:330-418]()

## Index Method Registration

Both index methods register with PostgreSQL through SQL `CREATE ACCESS METHOD` statements that bind the handler functions to access method names:

| Access Method | Handler Function | SQL Name | File |
|---------------|------------------|----------|------|
| HNSW | `hnswhandler()` | `hnsw` | hnswhandler.c |
| IVFFlat | `ivfflathandler()` | `ivfflat` | ivfflathandler.c |

Users create indexes using the `USING` clause with the access method name:

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);
```

**Sources:** [README.md:212-214](), [README.md:344-346]()

## HNSW Overview

**Hierarchical Navigable Small World (HNSW)** builds a multi-layer graph structure where each layer contains increasingly sparse subsets of vectors. Graph edges connect similar vectors, forming "small world" navigation paths.

### Key Characteristics

- **Structure**: Multi-layer directed graph
- **Search Strategy**: Greedy graph traversal from entry point through layers
- **Build Complexity**: O(n log n) with high constant factor
- **Query Complexity**: O(log n) with tunable accuracy
- **Memory Usage**: Higher than IVFFlat (stores graph connections)
- **Training**: No training phase required; can build on empty table

### Supported Vector Types and Distance Metrics

HNSW supports all pgvector types and distance functions:

| Type | Max Dimensions | Distance Functions |
|------|---------------|-------------------|
| `vector` | 2,000 | L2, inner product, cosine, L1 |
| `halfvec` | 4,000 | L2, inner product, cosine, L1 |
| `sparsevec` | 1,000 non-zero | L2, inner product, cosine, L1 |
| `bit` | 64,000 | Hamming, Jaccard |

**Sources:** [README.md:204-207](), [README.md:248-254]()

## IVFFlat Overview

**Inverted File Flat (IVFFlat)** uses k-means clustering to partition the vector space into lists (clusters). Each vector is assigned to its nearest cluster center (centroid). Queries probe a subset of lists and scan their vectors.

### Key Characteristics

- **Structure**: Inverted lists organized by cluster centers
- **Search Strategy**: Probe nearest centroids, scan lists, sort results
- **Build Complexity**: O(n) k-means clustering + O(n) list assignment
- **Query Complexity**: O(n/lists × probes)
- **Memory Usage**: Lower than HNSW (stores centroids only)
- **Training**: Requires data for k-means clustering; should not build on empty table

### Supported Vector Types and Distance Metrics

IVFFlat supports dense and binary vector types:

| Type | Max Dimensions | Distance Functions |
|------|---------------|-------------------|
| `vector` | 2,000 | L2, inner product, cosine |
| `halfvec` | 4,000 | L2, inner product, cosine |
| `bit` | 64,000 | Hamming |

**Note**: IVFFlat does not support `sparsevec` or the L1/Jaccard distance functions.

**Sources:** [README.md:330-338](), [README.md:368-373]()

## Comparison of Index Methods

```mermaid
graph LR
    subgraph "Build Phase"
        direction TB
        HNSW_B["HNSW<br/>Two-phase build<br/>1. In-memory graph<br/>2. On-disk insertion<br/>No training required"]
        IVF_B["IVFFlat<br/>Three-phase build<br/>1. K-means sampling<br/>2. Assign tuples<br/>3. Load to disk<br/>Training required"]
    end
    
    subgraph "Index Structure"
        direction TB
        HNSW_S["HNSW<br/>Multi-layer graph<br/>Element + neighbor tuples<br/>Higher memory"]
        IVF_S["IVFFlat<br/>Inverted lists<br/>Centroids + item tuples<br/>Lower memory"]
    end
    
    subgraph "Query Phase"
        direction TB
        HNSW_Q["HNSW<br/>Graph traversal<br/>Greedy search<br/>Better recall/speed"]
        IVF_Q["IVFFlat<br/>List probing<br/>Linear scan + sort<br/>Lower recall/speed"]
    end
    
    HNSW_B --> HNSW_S
    HNSW_S --> HNSW_Q
    
    IVF_B --> IVF_S
    IVF_S --> IVF_Q
```

### Detailed Comparison Table

| Characteristic | HNSW | IVFFlat |
|---------------|------|---------|
| **Build Speed** | Slower | Faster |
| **Build Memory** | Higher (`maintenance_work_mem` critical) | Lower |
| **Index Size** | Larger (graph overhead) | Smaller |
| **Query Performance** | Better speed-recall tradeoff | Lower speed-recall tradeoff |
| **Empty Table** | Can build on empty table | Should have data before building |
| **Parallel Build** | Supported | Supported |
| **Vector Types** | All 4 types | 3 types (no `sparsevec`) |
| **Distance Metrics** | All 6 metrics | 4 metrics (no L1, Jaccard) |
| **Tuning Parameters** | `m`, `ef_construction`, `ef_search` | `lists`, `probes` |
| **Iterative Scan Modes** | `strict_order`, `relaxed_order` | `relaxed_order` only |

**Sources:** [README.md:204-207](), [README.md:330-338]()

## Cost Estimation and Query Planning

PostgreSQL's query planner uses cost estimation functions to decide whether to use an index scan or sequential scan:

```mermaid
graph TB
    QUERY["Query with ORDER BY<br/>embedding &lt;-&gt; target LIMIT k"]
    
    PLANNER["PostgreSQL Planner"]
    
    HNSW_COST["hnswcostestimate()<br/>Estimates tuples scanned<br/>Based on ef_search parameter"]
    
    IVF_COST["ivfflatcostestimate()<br/>Estimates tuples scanned<br/>Based on probes parameter"]
    
    SEQ_COST["Sequential Scan Cost<br/>Scans all tuples"]
    
    CHOOSE{"Compare Costs"}
    
    HNSW_SCAN["HNSW Index Scan<br/>hnswbeginscan()<br/>hnswgettuple()"]
    
    IVF_SCAN["IVFFlat Index Scan<br/>ivfflatbeginscan()<br/>ivfflatgettuple()"]
    
    SEQ_SCAN["Sequential Scan<br/>with distance calculation"]
    
    QUERY --> PLANNER
    PLANNER --> HNSW_COST
    PLANNER --> IVF_COST
    PLANNER --> SEQ_COST
    
    HNSW_COST --> CHOOSE
    IVF_COST --> CHOOSE
    SEQ_COST --> CHOOSE
    
    CHOOSE -->|"Lowest Cost"| HNSW_SCAN
    CHOOSE -->|"Lowest Cost"| IVF_SCAN
    CHOOSE -->|"Lowest Cost"| SEQ_SCAN
```

The cost estimation functions consider:

- **Number of tuples to scan**: Approximated based on index parameters
- **I/O cost**: Reading index and heap pages
- **CPU cost**: Distance calculations and comparisons
- **Startup cost**: Index initialization overhead

For small tables or when `ORDER BY` with `LIMIT` is not present, the planner may choose a sequential scan over an index scan.

**Sources:** [README.md:883-905]()

## Choosing an Index Method

### Use HNSW When:

- Query performance is the primary concern
- Higher build time and memory usage are acceptable
- Need better speed-recall tradeoff
- Working with `sparsevec` type or L1/Jaccard distances
- Table has few rows (can build without data)
- Need strict ordering with filtering (`strict_order` iterative scans)

### Use IVFFlat When:

- Build time and memory are constrained
- Query performance requirements are moderate
- Working with dense vectors only (`vector`, `halfvec`, `bit`)
- Using L2, inner product, cosine, or Hamming distances only
- Have data available before index creation (for k-means training)
- Want smaller index size on disk

### Example Decision Flow

For a table with 1 million 384-dimensional vectors:

**HNSW**: 
```sql
CREATE INDEX ON items USING hnsw (embedding vector_cosine_ops) 
WITH (m = 16, ef_construction = 64);
SET hnsw.ef_search = 40;  -- Tune at query time
```

**IVFFlat**: 
```sql
CREATE INDEX ON items USING ivfflat (embedding vector_cosine_ops) 
WITH (lists = 1000);  -- sqrt(1000000) = 1000
SET ivfflat.probes = 10;  -- Tune at query time
```

**Sources:** [README.md:262-264](), [README.md:344-346](), [README.md:334-338]()

## Iterative Index Scans

Starting with version 0.8.0, both index methods support **iterative scans** that automatically expand the search space when filtering reduces result counts below the `LIMIT` value:

| Index Method | Strict Order | Relaxed Order | Max Expansion |
|-------------|-------------|---------------|---------------|
| HNSW | ✓ (`strict_order`) | ✓ (`relaxed_order`) | `hnsw.max_scan_tuples` |
| IVFFlat | ✗ | ✓ (`relaxed_order`) | `ivfflat.max_probes` |

**Strict order** ensures results are in exact distance order by maintaining a priority queue. **Relaxed order** allows slight ordering variations for better recall by scanning more aggressively.

**Sources:** [README.md:470-509](), [README.md:514-541]()

## Integration with Vector Types and Operators

Both index methods work with pgvector's type system through **operator classes** that bind distance operators to index methods:

```mermaid
graph TB
    subgraph "Vector Types"
        VECTOR["vector"]
        HALFVEC["halfvec"]
        SPARSE["sparsevec"]
        BIT["bit"]
    end
    
    subgraph "Operator Classes"
        VEC_L2["vector_l2_ops<br/>&lt;-&gt; operator"]
        VEC_IP["vector_ip_ops<br/>&lt;#&gt; operator"]
        VEC_COS["vector_cosine_ops<br/>&lt;=&gt; operator"]
        VEC_L1["vector_l1_ops<br/>&lt;+&gt; operator"]
        BIT_HAM["bit_hamming_ops<br/>&lt;~&gt; operator"]
        BIT_JAC["bit_jaccard_ops<br/>&lt;%&gt; operator"]
    end
    
    subgraph "Index Methods"
        HNSW["HNSW<br/>Supports all operator classes"]
        IVF["IVFFlat<br/>Supports subset of classes"]
    end
    
    VECTOR --> VEC_L2
    VECTOR --> VEC_IP
    VECTOR --> VEC_COS
    VECTOR --> VEC_L1
    
    HALFVEC --> VEC_L2
    HALFVEC --> VEC_IP
    HALFVEC --> VEC_COS
    HALFVEC --> VEC_L1
    
    SPARSE --> VEC_L2
    SPARSE --> VEC_IP
    SPARSE --> VEC_COS
    SPARSE --> VEC_L1
    
    BIT --> BIT_HAM
    BIT --> BIT_JAC
    
    VEC_L2 --> HNSW
    VEC_IP --> HNSW
    VEC_COS --> HNSW
    VEC_L1 --> HNSW
    BIT_HAM --> HNSW
    BIT_JAC --> HNSW
    
    VEC_L2 --> IVF
    VEC_IP --> IVF
    VEC_COS --> IVF
    BIT_HAM --> IVF
```

Operator classes define which distance function to use for index operations. When creating an index, specify both the vector type and operator class:

```sql
-- HNSW with vector and L2 distance
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- IVFFlat with halfvec and cosine distance
CREATE INDEX ON items USING ivfflat (embedding halfvec_cosine_ops) WITH (lists = 100);
```

For more details on operator classes, see [Operator Classes](#4.3).

**Sources:** [README.md:210-246](), [README.md:342-366]()

---

# Page: HNSW Index

# HNSW Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)

</details>



## Purpose and Scope

This page provides an overview of the HNSW (Hierarchical Navigable Small World) index implementation in pgvector. HNSW is one of two approximate nearest neighbor index methods supported by pgvector, providing better query performance than IVFFlat at the cost of slower build times and higher memory usage.

For detailed information about specific aspects of HNSW:
- Index structure and theoretical foundations: see [5.1.1](#5.1.1)
- Build process and memory management: see [5.1.2](#5.1.2)
- Search algorithm and query execution: see [5.1.3](#5.1.3)
- Tuning parameters: see [5.1.4](#5.1.4)

For information about the alternative IVFFlat index method, see [5.2](#5.2).

Sources: [README.md:204-329](), [CHANGELOG.md:88-90]()

## Overview

HNSW (Hierarchical Navigable Small World) is an approximate nearest neighbor search algorithm that creates a multi-layer graph structure. Unlike IVFFlat which requires a training step with data, an HNSW index can be created on an empty table and builds incrementally as data is inserted.

The key characteristics of HNSW in pgvector are:

- **Multi-layer graph**: Elements are organized in a hierarchical structure with multiple layers, where higher layers are sparser and enable efficient routing to the search target
- **Better recall-speed tradeoff**: Provides superior query performance compared to IVFFlat for the same recall level
- **Incremental construction**: Does not require data to be present during index creation
- **Higher resource requirements**: Uses more memory during builds and has slower build times than IVFFlat
- **Comprehensive type support**: Works with `vector`, `halfvec`, `sparsevec`, and `bit` types
- **All distance metrics**: Supports L2, inner product, cosine, L1, Hamming, and Jaccard distances

Sources: [README.md:204-207](), [hnsw.h:1-89]()

## HNSW Architecture

```mermaid
graph TB
    subgraph "PostgreSQL Index Access Method Layer"
        HANDLER["hnswhandler<br/>(IndexAmRoutine)"]
        BUILD["hnswbuild()"]
        INSERT["hnswinsert()"]
        SCAN["hnswbeginscan()<br/>hnswgettuple()"]
        VACUUM["hnswbulkdelete()<br/>hnswvacuumcleanup()"]
    end
    
    subgraph "HNSW Core Components"
        META["HnswMetaPage<br/>magicNumber, m, efConstruction<br/>entryBlkno, entryLevel"]
        ELEMENT["HnswElementData<br/>heaptids[], level, neighbors<br/>blkno, offno, value"]
        NEIGHBOR["HnswNeighborArray<br/>length, items[]<br/>HnswCandidate entries"]
        GRAPH["HnswGraph<br/>head, entryPoint<br/>memoryUsed, flushed"]
    end
    
    subgraph "Storage Layer"
        METAPAGE["Metapage<br/>Block 0"]
        ELEMPAGE["Element Pages<br/>HnswElementTuple"]
        NEIGHPAGE["Neighbor Pages<br/>HnswNeighborTuple"]
    end
    
    subgraph "Build Process"
        INMEM["In-Memory Phase<br/>HnswBuildState<br/>graphCtx, allocator"]
        ONDISK["On-Disk Phase<br/>InsertTupleOnDisk"]
        FLUSH["FlushPages()<br/>CreateGraphPages()"]
    end
    
    subgraph "Search Algorithm"
        ENTRY["HnswGetEntryPoint()"]
        SEARCH["HnswSearchLayer()<br/>Greedy graph traversal"]
        VISITED["visited_hash<br/>tidhash/pointerhash"]
    end
    
    HANDLER --> BUILD
    HANDLER --> INSERT
    HANDLER --> SCAN
    HANDLER --> VACUUM
    
    BUILD --> INMEM
    INMEM --> FLUSH
    FLUSH --> ONDISK
    INMEM --> GRAPH
    INMEM --> ELEMENT
    
    INSERT --> ONDISK
    ONDISK --> ELEMPAGE
    ONDISK --> NEIGHPAGE
    
    SCAN --> ENTRY
    ENTRY --> META
    ENTRY --> SEARCH
    SEARCH --> NEIGHBOR
    SEARCH --> VISITED
    
    META --> METAPAGE
    ELEMENT --> ELEMPAGE
    NEIGHBOR --> NEIGHPAGE
    
    VACUUM --> ELEMPAGE
    VACUUM --> NEIGHPAGE
```

**Figure 1: HNSW Index Architecture**

The architecture consists of four main layers:

1. **Index Access Method Layer**: PostgreSQL-facing functions implementing the `IndexAmRoutine` interface
2. **Core Components**: In-memory data structures representing the graph
3. **Storage Layer**: On-disk representation using PostgreSQL pages
4. **Algorithm Implementations**: Build and search algorithms operating on the graph

Sources: [hnsw.h:186-389](), [hnswbuild.c:1-36](), [hnswutils.c:1-19]()

## Data Structure Layout

### HnswElementData

The fundamental unit of the HNSW index is `HnswElementData`, which represents a single vector in the graph:

```mermaid
graph LR
    subgraph "HnswElementData Structure"
        NEXT["next: HnswElementPtr"]
        HEAPTIDS["heaptids[10]:<br/>ItemPointerData"]
        LEVEL["level: uint8"]
        NEIGHBORS["neighbors:<br/>HnswNeighborsPtr"]
        LOCATION["blkno: BlockNumber<br/>offno: OffsetNumber"]
        VALUE["value: DatumPtr"]
        LOCK["lock: LWLock"]
    end
    
    NEXT -.-> ELEMENT2["Next Element"]
    HEAPTIDS --> HEAP["Heap Table Rows"]
    NEIGHBORS --> LAYER0["Layer 0 Neighbors"]
    NEIGHBORS --> LAYER1["Layer 1 Neighbors"]
    NEIGHBORS --> LAYERN["Layer N Neighbors"]
    VALUE --> VEC["Vector Data"]
    LOCK --> PARALLEL["Parallel Build<br/>Protection"]
```

**Figure 2: HnswElementData Structure**

Key fields in `HnswElementData` [hnsw.h:144-162]():

- **`next`**: Link to next element in the build list
- **`heaptids[HNSW_HEAPTIDS]`**: Array of up to 10 heap tuple pointers to handle duplicates
- **`level`**: The highest layer this element participates in (0 to maxLevel)
- **`neighbors`**: Pointer to array of neighbor arrays, one per layer
- **`blkno`, `offno`**: On-disk location of the element tuple
- **`neighborPage`, `neighborOffno`**: On-disk location of the neighbor tuple
- **`value`**: Pointer to the actual vector data
- **`lock`**: LWLock for protecting the element during parallel builds

Sources: [hnsw.h:144-162]()

### Storage Representation

On disk, HNSW uses two tuple types stored on PostgreSQL pages:

```mermaid
graph TB
    subgraph "Page Layout"
        HEADER["Page Header"]
        ITEMS["Item Pointers"]
        ETUP1["HnswElementTuple"]
        NTUP1["HnswNeighborTuple"]
        ETUP2["HnswElementTuple"]
        NTUP2["HnswNeighborTuple"]
        OPAQUE["HnswPageOpaqueData<br/>nextblkno"]
    end
    
    subgraph "HnswElementTuple"
        ETYPE["type: 1"]
        ELEVEL["level"]
        EHEAPTIDS["heaptids[10]"]
        ENEIGHBOR["neighbortid"]
        EDATA["Vector data"]
    end
    
    subgraph "HnswNeighborTuple"
        NTYPE["type: 2"]
        NVERSION["version"]
        NCOUNT["count"]
        NINDEXTIDS["indextids[]"]
    end
    
    ITEMS --> ETUP1
    ITEMS --> NTUP1
    ETUP1 --> ETYPE
    ETUP1 --> ENEIGHBOR
    ENEIGHBOR -.-> NTUP1
    NTUP1 --> NTYPE
    NTUP1 --> NINDEXTIDS
```

**Figure 3: On-Disk Storage Layout**

**HnswElementTuple** [hnsw.h:334-346]():
- `type`: Set to `HNSW_ELEMENT_TUPLE_TYPE` (1)
- `level`: Element's level in the graph
- `heaptids[10]`: Heap tuple pointers
- `neighbortid`: Points to the corresponding `HnswNeighborTuple`
- `data`: Variable-length vector data

**HnswNeighborTuple** [hnsw.h:348-356]():
- `type`: Set to `HNSW_NEIGHBOR_TUPLE_TYPE` (2)
- `version`: Version number for MVCC-like semantics
- `count`: Total number of neighbor slots `(level + 2) * m`
- `indextids[]`: Array of ItemPointers to neighbor elements

The tuples are kept on the same page when possible to minimize I/O during traversal [hnswbuild.c:199-210]().

Sources: [hnsw.h:334-356](), [hnswbuild.c:145-243]()

## Metapage Structure

The metapage at block 0 stores index-wide metadata:

```mermaid
graph LR
    subgraph "HnswMetaPageData"
        MAGIC["magicNumber:<br/>0xA953A953"]
        VERSION["version: 1"]
        DIMS["dimensions"]
        M["m: uint16"]
        EFC["efConstruction: uint16"]
        ENTRY["entryBlkno<br/>entryOffno<br/>entryLevel"]
        INSERT["insertPage"]
    end
    
    ENTRY --> ENTRYELEM["Entry Point<br/>Element"]
    INSERT --> INSERTPAGE["Page for Next<br/>Insert"]
```

**Figure 4: Metapage Structure**

The metapage [hnsw.h:310-322]() contains:
- **`magicNumber`**: Magic number `HNSW_MAGIC_NUMBER` (0xA953A953) for validation
- **`version`**: Index format version (currently 1)
- **`dimensions`**: Number of dimensions in vectors
- **`m`**: Maximum connections per layer
- **`efConstruction`**: Size of dynamic candidate list during construction
- **`entryBlkno`, `entryOffno`, `entryLevel`**: Location and level of entry point
- **`insertPage`**: Page hint for the next insert operation

The entry point is the element with the highest level in the graph and serves as the starting point for all searches and inserts [hnswutils.c:333-341]().

Sources: [hnsw.h:310-322](), [hnswutils.c:298-328]()

## Comparison with IVFFlat

The following table compares HNSW and IVFFlat index characteristics:

| Characteristic | HNSW | IVFFlat |
|---|---|---|
| **Algorithm** | Hierarchical navigable small world graph | Inverted file with k-means clustering |
| **Query Performance** | Better speed-recall tradeoff | Good for high-speed, lower-recall queries |
| **Build Time** | Slower | Faster |
| **Memory Usage** | Higher (graph structure) | Lower (cluster centroids) |
| **Index Size** | Larger | Smaller |
| **Training Required** | No | Yes (requires data for k-means) |
| **Empty Table Support** | Yes | No (needs data to create clusters) |
| **Supported Types** | vector, halfvec, sparsevec, bit | vector, halfvec, bit |
| **Distance Metrics** | L2, IP, Cosine, L1, Hamming, Jaccard | L2, IP, Cosine, Hamming |
| **Parallel Build** | Yes (0.6.0+) | Yes (0.5.0+) |
| **Iterative Scan** | strict_order, relaxed_order | relaxed_order only |
| **Max Dimensions** | 2000 (vector), 4000 (halfvec), 64000 (bit), 1000 nnz (sparsevec) | 2000 (vector), 4000 (halfvec), 64000 (bit) |

Sources: [README.md:204-418](), [hnsw.h:21-22]()

## Supported Types and Distance Functions

HNSW supports the most comprehensive set of types and distance functions in pgvector:

**Supported Vector Types:**
- `vector` - Single-precision floating point, up to 2000 dimensions
- `halfvec` - Half-precision floating point, up to 4000 dimensions  
- `sparsevec` - Sparse vectors, up to 1000 non-zero elements
- `bit` - Binary vectors, up to 64000 dimensions

**Supported Distance Functions:**
- `<->` L2 distance (Euclidean)
- `<#>` Inner product (negative, for max-heap compatibility)
- `<=>` Cosine distance
- `<+>` L1 distance (Manhattan/taxicab)
- `<~>` Hamming distance (bit vectors only)
- `<%>` Jaccard distance (bit vectors only)

Each combination requires a specific operator class (e.g., `vector_l2_ops`, `halfvec_cosine_ops`, `bit_hamming_ops`, `sparsevec_l1_ops`) [README.md:210-253]().

Sources: [README.md:210-253](), [hnsw.h:21-22]()

## Index Access Method Integration

```mermaid
graph TB
    subgraph "PostgreSQL Planner/Executor"
        PLANNER["Query Planner"]
        COST["hnswcostestimate()"]
        EXEC["Executor"]
    end
    
    subgraph "Index AM Handler"
        HANDLER["hnswhandler()"]
        ROUTINE["IndexAmRoutine<br/>structure"]
    end
    
    subgraph "AM Routine Functions"
        BUILD["ambuild:<br/>hnswbuild()"]
        INSERT["aminsert:<br/>hnswinsert()"]
        BEGINSC["ambeginscan:<br/>hnswbeginscan()"]
        GETTUP["amgettuple:<br/>hnswgettuple()"]
        RESCAN["amrescan:<br/>hnswrescan()"]
        ENDSC["amendscan:<br/>hnswendscan()"]
        BULKDEL["ambulkdelete:<br/>hnswbulkdelete()"]
        CLEANUP["amvacuumcleanup:<br/>hnswvacuumcleanup()"]
        COSTEST["amcostestimate:<br/>hnswcostestimate()"]
        OPTIONS["amoptions:<br/>hnswoptions()"]
    end
    
    PLANNER --> COST
    COST --> ROUTINE
    EXEC --> BEGINSC
    EXEC --> GETTUP
    
    HANDLER --> ROUTINE
    ROUTINE --> BUILD
    ROUTINE --> INSERT
    ROUTINE --> BEGINSC
    ROUTINE --> GETTUP
    ROUTINE --> RESCAN
    ROUTINE --> ENDSC
    ROUTINE --> BULKDEL
    ROUTINE --> CLEANUP
    ROUTINE --> COSTEST
    ROUTINE --> OPTIONS
```

**Figure 5: Index Access Method Integration**

HNSW integrates with PostgreSQL through the Index Access Method (AM) interface. The `hnswhandler()` function returns an `IndexAmRoutine` structure populated with function pointers for all index operations. This allows PostgreSQL's query planner and executor to work with HNSW indexes using the standard index interface.

Key integration points:
- **Cost estimation**: `hnswcostestimate()` helps the planner decide whether to use the index
- **Build**: `hnswbuild()` creates the index structure
- **Insert**: `hnswinsert()` adds new vectors to the index
- **Scan**: `hnswbeginscan()`, `hnswgettuple()`, and `hnswendscan()` implement index scans
- **Maintenance**: `hnswbulkdelete()` and `hnswvacuumcleanup()` handle VACUUM operations

Sources: [hnsw.h:451-465]()

## Build Process Overview

The HNSW index build process operates in two distinct phases:

```mermaid
graph TB
    START["Index Build Start"]
    CHECK{"Graph fits in<br/>maintenance_work_mem?"}
    INMEM["In-Memory Phase"]
    FLUSH["FlushPages()"]
    ONDISK["On-Disk Phase"]
    WAL["Write WAL"]
    END["Index Build Complete"]
    
    START --> INMEM
    INMEM --> CHECK
    CHECK -->|Yes| WAL
    CHECK -->|No| FLUSH
    FLUSH --> ONDISK
    ONDISK --> CHECK
    WAL --> END
    
    subgraph "In-Memory Phase Details"
        ALLOC["Allocate elements in<br/>graphCtx memory context"]
        FIND["HnswFindElementNeighbors()"]
        UPDATE["UpdateGraphInMemory()"]
    end
    
    subgraph "On-Disk Phase Details"
        INSERT["HnswInsertTupleOnDisk()"]
        ADDELEM["AddElementOnDisk()"]
        UPDNEIGH["HnswUpdateNeighborsOnDisk()"]
    end
    
    INMEM --> ALLOC
    ALLOC --> FIND
    FIND --> UPDATE
    
    ONDISK --> INSERT
    INSERT --> ADDELEM
    INSERT --> UPDNEIGH
```

**Figure 6: HNSW Build Process**

### In-Memory Phase

During the in-memory phase [hnswbuild.c:1-36]():
1. The entire graph is held in memory (private memory for serial builds, shared memory for parallel builds)
2. Elements are allocated using `HnswMemoryContextAlloc()` or `HnswSharedMemoryAlloc()`
3. Each element is inserted using `InsertTupleInMemory()`, which finds neighbors and updates connections
4. When memory usage reaches `maintenance_work_mem`, a notice is issued and `FlushPages()` is called

### On-Disk Phase

After flushing or when memory is exhausted [hnswbuild.c:481-568]():
1. Each new tuple is inserted using `HnswInsertTupleOnDisk()`
2. Elements are added to pages using `AddElementOnDisk()`
3. Neighbor connections are updated on disk using `HnswUpdateNeighborsOnDisk()`
4. No WAL logging during build (except for parallel builds)
5. Final WAL write of all pages after build completes

See [5.1.2](#5.1.2) for detailed build process documentation.

Sources: [hnswbuild.c:1-36](), [hnswbuild.c:428-568](), [hnswinsert.c:694-742]()

## Query Process Overview

The HNSW search algorithm traverses the multi-layer graph to find approximate nearest neighbors:

```mermaid
graph TB
    START["Query Start"]
    ENTRY["HnswGetEntryPoint()"]
    TOP["Search top layer:<br/>HnswSearchLayer(lc=entryLevel)"]
    NEXT{"More<br/>layers?"}
    LOWER["Search next lower layer:<br/>HnswSearchLayer(lc--)"]
    ITER{"Iterative scan<br/>enabled?"}
    CHECK{"Enough<br/>results?"}
    EXPAND["Expand search:<br/>increase ef or probes"]
    RETURN["Return results"]
    
    START --> ENTRY
    ENTRY --> TOP
    TOP --> NEXT
    NEXT -->|Yes| LOWER
    NEXT -->|No| ITER
    LOWER --> NEXT
    ITER -->|Yes| CHECK
    ITER -->|No| RETURN
    CHECK -->|Yes| RETURN
    CHECK -->|No| EXPAND
    EXPAND --> LOWER
    
    subgraph "HnswSearchLayer Algorithm"
        CANDIDATES["C = entry points<br/>W = entry points"]
        POP["Pop nearest from C"]
        COMP{"c.distance ><br/>W.furthest?"}
        NEIGHBORS["Load c's neighbors"]
        ADDCAND["Add unvisited to C and W"]
        PRUNE["Prune W if |W| > ef"]
    end
    
    TOP --> CANDIDATES
    CANDIDATES --> POP
    POP --> COMP
    COMP -->|"<"| NEIGHBORS
    COMP -->|">="| RETURN
    NEIGHBORS --> ADDCAND
    ADDCAND --> PRUNE
    PRUNE --> POP
```

**Figure 7: HNSW Query Process**

The search process [hnswutils.c:819-982]():
1. Gets the entry point from the metapage
2. Searches from the top layer down to layer 0 using `HnswSearchLayer()`
3. At each layer, maintains two heaps: candidates (C) for exploration and results (W)
4. Greedily traverses to the nearest neighbors by distance
5. With iterative scans (0.8.0+), automatically expands search if filtering reduces results

Key aspects:
- **`ef_search`**: Controls the size of the dynamic candidate list during search
- **Visited tracking**: Uses hash tables (`tidhash`, `pointerhash`, or `offsethash`) to avoid revisiting elements
- **Strict vs. relaxed order**: In strict mode, results are perfectly ordered by distance; relaxed allows slight out-of-order for better recall with filters

See [5.1.3](#5.1.3) for detailed query execution documentation.

Sources: [hnswutils.c:819-982](), [README.md:268-285]()

## Configuration Parameters

HNSW indexes are configured using several parameters that affect build quality, query performance, and resource usage.

### Index Creation Parameters

Set during `CREATE INDEX`:

- **`m`** (default: 16, range: 2-100): Maximum number of connections per layer [hnsw.h:42-44]()
  - Higher values increase recall but also index size and build time
  - Layer 0 has `2*m` connections; other layers have `m` connections
  
- **`ef_construction`** (default: 64, range: 4-1000): Size of dynamic candidate list during construction [hnsw.h:45-47]()
  - Higher values produce better quality indexes at the cost of build time
  - Must be >= `2*m`

### Query-Time Parameters

Set with `SET` commands:

- **`hnsw.ef_search`** (default: 40): Size of dynamic candidate list during search [hnsw.h:48-50]()
- **`hnsw.iterative_scan`** (default: off): Enable automatic search expansion when filters reduce results [hnsw.h:123-128]()
  - `off`: Disabled
  - `relaxed_order`: Allow slight result reordering
  - `strict_order`: Maintain exact distance ordering
- **`hnsw.max_scan_tuples`** (default: 20000): Maximum tuples to visit in iterative scans
- **`hnsw.scan_mem_multiplier`** (default: 1): Memory limit as multiple of `work_mem`

See [5.1.4](#5.1.4) for detailed parameter tuning guidance.

Sources: [hnsw.h:42-50](), [hnsw.h:117-121](), [README.md:255-285]()

## Key Implementation Files

The HNSW implementation is organized across several source files:

| File | Purpose | Key Functions |
|------|---------|---------------|
| `hnsw.h` | Type definitions and declarations | `HnswElementData`, `HnswGraph`, `HnswBuildState` |
| `hnswutils.c` | Core utilities and search algorithm | `HnswSearchLayer()`, `HnswGetEntryPoint()`, `HnswLoadElement()` |
| `hnswbuild.c` | Index build logic | `hnswbuild()`, `InsertTupleInMemory()`, `FlushPages()` |
| `hnswinsert.c` | Insert and update logic | `hnswinsert()`, `HnswInsertTupleOnDisk()`, `UpdateNeighborsOnDisk()` |
| `hnswvacuum.c` | Vacuum and maintenance | `hnswbulkdelete()`, `RepairGraph()`, `MarkDeleted()` |
| `hnswscan.c` | Index scan implementation | `hnswbeginscan()`, `hnswgettuple()`, `hnswendscan()` |

Sources: [hnsw.h:1-518](), [hnswutils.c:1-1850](), [hnswbuild.c:1-936](), [hnswinsert.c:1-797](), [hnswvacuum.c:1-670]()

---

# Page: HNSW Overview and Structure

# HNSW Overview and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)

</details>



## Purpose and Scope

This page explains the Hierarchical Navigable Small World (HNSW) index structure and its core components. It covers the multilayer graph architecture, key data structures, and storage organization. For information about building HNSW indexes, see [Building HNSW Indexes](#5.1.2). For query algorithms, see [Querying HNSW Indexes](#5.1.3). For configuration parameters, see [HNSW Configuration Parameters](#5.1.4).

## HNSW Algorithm Overview

HNSW is an approximate nearest neighbor search algorithm that organizes vectors into a hierarchical graph structure with multiple layers. The algorithm achieves fast search by using upper layers as a "highway system" for quickly navigating to the target region, then performing finer-grained search at lower layers.

Key characteristics:

| Aspect | Description |
|--------|-------------|
| **Structure** | Multilayer directed graph with decreasing density at higher layers |
| **Entry Point** | Single element at the highest level serves as the starting point for all searches |
| **Layer Assignment** | Each element's layer is randomly determined using exponential decay |
| **Connections** | Each element maintains bidirectional connections to nearest neighbors at each layer |
| **Search Strategy** | Greedy beam search that descends through layers |

The probabilistic layer assignment ensures logarithmic search complexity: higher-layer elements are exponentially rarer, creating a natural hierarchy for efficient navigation.

**Sources:** [src/hnsw.h:1-511](), [README.md:204-206]()

## Multilayer Graph Structure

### Layer Architecture

```mermaid
graph TB
    subgraph "Layer 2 (Highest)"
        E["Entry Point<br/>element->level = 2"]
    end
    
    subgraph "Layer 1"
        E --> A1["Element A<br/>level = 1"]
        E --> B1["Element B<br/>level = 1"]
        A1 <--> B1
    end
    
    subgraph "Layer 0 (Base)"
        E --> A0["Element A<br/>All vectors"]
        E --> B0["Element B"]
        A0 <--> B0
        A0 <--> C0["Element C<br/>level = 0"]
        B0 <--> C0
        A0 <--> D0["Element D"]
        C0 <--> D0
        B0 <--> D0
    end
    
    style E fill:#f9f9f9
    style A1 fill:#f9f9f9
    style B1 fill:#f9f9f9
```

**Diagram: HNSW Multilayer Graph with Entry Point and Layer Connectivity**

The graph has the following properties:

- **Layer 0**: Contains all vectors with `2*m` maximum connections
- **Layer 1+**: Contains progressively fewer elements with `m` maximum connections
- **Entry Point**: The element with the highest level; updated when inserting elements with higher levels
- **Bidirectional Links**: All connections are bidirectional for efficient backward navigation

Layer assignment for new elements follows `level = floor(-log(uniform_random(0,1)) * ml)` where `ml = 1/log(m)`.

**Sources:** [src/hnsw.h:82-89](), [src/hnswbuild.c:240-251](), [src/hnswutils.c:817-980]()

### Connection Management

```mermaid
graph LR
    subgraph "Element at Layer 2"
        E["HnswElement<br/>level=2"]
        E --> NL["neighbors ptr"]
        NL --> N2["Layer 2 neighbors<br/>HnswNeighborArray<br/>max length = m"]
        NL --> N1["Layer 1 neighbors<br/>max length = m"]
        NL --> N0["Layer 0 neighbors<br/>max length = 2*m"]
    end
    
    N2 --> C1["HnswCandidate[0]<br/>element ptr + distance"]
    N2 --> C2["HnswCandidate[1]"]
    N2 --> C3["..."]
    
    style E fill:#f9f9f9
    style NL fill:#f9f9f9
```

**Diagram: Element Neighbor Structure with Layer-Specific Connection Arrays**

Each element stores:
- Array of neighbor arrays (one per layer from 0 to element's level)
- Layer 0 has `2*m` connections, higher layers have `m` connections
- Neighbors ordered by distance for efficient pruning

**Sources:** [src/hnsw.h:165-170](), [src/hnsw.h:461-469](), [src/hnswutils.c:202-225]()

## Core Data Structures

### HnswElement Structure

The `HnswElement` is the central data structure representing a vector in the graph:

```mermaid
graph TB
    subgraph "HnswElementData Fields"
        NEXT["next: HnswElementPtr"]
        H["heaptids[HNSW_HEAPTIDS]<br/>heaptidsLength: uint8"]
        STATE["level: uint8<br/>deleted: uint8<br/>version: uint8<br/>hash: uint32"]
        N["neighbors: HnswNeighborsPtr"]
        LOC["blkno: BlockNumber<br/>offno: OffsetNumber<br/>neighborOffno: OffsetNumber<br/>neighborPage: BlockNumber"]
        V["value: DatumPtr"]
        LK["lock: LWLock"]
    end
    
    NEXT --> NP["Next element in build list"]
    H --> HP["Up to 10 heap TIDs per element<br/>for duplicate handling"]
    STATE --> ST["Element state and metadata"]
    N --> NN["Pointer to per-layer neighbor arrays"]
    LOC --> LD["On-disk storage locations"]
    V --> VD["Pointer to vector data"]
    LK --> LC["Parallel build synchronization"]
```

**Diagram: HnswElementData Structure Fields**

Key fields from [src/hnsw.h:144-160]():

| Field | Type | Purpose |
|-------|------|---------|
| `next` | `HnswElementPtr` | Next element in build-time linked list |
| `heaptids` | `ItemPointerData[HNSW_HEAPTIDS]` | Array of heap TIDs (HNSW_HEAPTIDS = 10) |
| `heaptidsLength` | `uint8` | Number of valid heap TIDs |
| `level` | `uint8` | Maximum layer this element appears in |
| `deleted` | `uint8` | Deletion flag for vacuum |
| `version` | `uint8` | Version number (1-15, wraps) to detect stale reads |
| `hash` | `uint32` | Hash value for in-memory lookups |
| `neighbors` | `HnswNeighborsPtr` | Pointer to array of neighbor arrays (one per layer) |
| `blkno`/`offno` | `BlockNumber`/`OffsetNumber` | Disk location of element tuple |
| `neighborPage`/`neighborOffno` | Block/Offset | Disk location of neighbor tuple |
| `value` | `DatumPtr` | Pointer to actual vector data |
| `lock` | `LWLock` | Lock for concurrent access during parallel builds |

**Sources:** [src/hnsw.h:144-160]()

### Neighbor Arrays

```mermaid
graph TB
    subgraph "HnswNeighborArray"
        LEN["length: int"]
        CS["closerSet: bool"]
        ITEMS["items[FLEXIBLE_ARRAY_MEMBER]"]
    end
    
    ITEMS --> C1["HnswCandidate[0]"]
    ITEMS --> C2["HnswCandidate[1]"]
    ITEMS --> C3["HnswCandidate[...]"]
    
    subgraph "HnswCandidate"
        EP["element: HnswElementPtr"]
        D["distance: float"]
        CL["closer: bool"]
    end
    
    C1 --> EP
    C1 --> D
    C1 --> CL
```

**Diagram: HnswNeighborArray and HnswCandidate Structure**

The `HnswNeighborArray` [src/hnsw.h:171-176]() stores neighbors for a specific layer:

- **length**: Current number of neighbors (≤ max for layer)
- **closerSet**: Optimization flag indicating if `closer` fields are valid
- **items**: Flexible array of `HnswCandidate` structures

Each `HnswCandidate` [src/hnsw.h:164-169]() contains:
- **element**: Pointer to neighbor element (relative or absolute)
- **distance**: Distance from parent to this neighbor
- **closer**: Whether this neighbor is closer to query than any other accepted neighbors (used in Algorithm 4 pruning)

**Sources:** [src/hnsw.h:164-176]()

### Pointer Abstractions

HNSW uses a dual-pointer system to support both in-memory and on-disk representations:

```mermaid
graph LR
    subgraph "Pointer Union Types"
        HP["HnswElementPtr"]
        NAP["HnswNeighborArrayPtr"]
        NP["HnswNeighborsPtr"]
        DP["DatumPtr"]
    end
    
    HP --> UNION["Union of:<br/>ptr: HnswElementData*<br/>relptr: HnswElementRelptr"]
    
    UNION --> ABS["Absolute Pointer Mode<br/>base == NULL<br/>Non-parallel builds"]
    UNION --> REL["Relative Pointer Mode<br/>base != NULL<br/>Parallel builds"]
    
    ABS --> APU["Direct memory address<br/>via .ptr field"]
    REL --> RPU["Offset from base address<br/>via .relptr field<br/>Enables shared memory"]
```

**Diagram: Dual Pointer System for In-Memory and Shared Memory Builds**

The macro-based pointer system [src/hnsw.h:106-114]():

| Macro | Purpose |
|-------|---------|
| `HnswPtrAccess(base, hp)` | Dereference pointer (handles both absolute and relative) |
| `HnswPtrStore(base, hp, value)` | Store pointer (handles both types) |
| `HnswPtrIsNull(base, hp)` | Check if pointer is null |
| `HnswPtrEqual(base, hp1, hp2)` | Compare two pointers |
| `HnswPtrPointer(hp)` | Get absolute pointer (for absolute-only code paths) |
| `HnswPtrOffset(hp)` | Get relative offset (for relative-only code paths) |

Pointer type declarations use `HnswPtrDeclare` macro [src/hnsw.h:133-142]() which creates both the relptr type and a union combining absolute and relative pointers.

When `base == NULL`, absolute pointers are used (non-parallel builds). When `base != NULL`, relative pointers are used (parallel builds with shared memory).

**Sources:** [src/hnsw.h:106-114](), [src/hnsw.h:133-142](), [src/hnswbuild.c:1-36]()

## On-Disk Storage Layout

### Page Organization

```mermaid
graph TB
    subgraph "HNSW Index Pages"
        META["Page 0: HNSW_METAPAGE_BLKNO"]
        HEAD["Page 1: HNSW_HEAD_BLKNO"]
        P2["Page 2+: Element/Neighbor Pages"]
    end
    
    META --> METAC["HnswMetaPageData:<br/>magicNumber 0xA953A953<br/>version 1<br/>dimensions uint32<br/>m uint16<br/>efConstruction uint16<br/>entryBlkno/entryOffno/entryLevel<br/>insertPage BlockNumber"]
    
    HEAD --> HC["Standard Page Header"]
    HEAD --> OPAQUE["HnswPageOpaqueData:<br/>nextblkno BlockNumber<br/>page_id 0xFF90"]
    HEAD --> ITEMS["ItemIds pointing to:<br/>HnswElementTuple<br/>HnswNeighborTuple"]
```

**Diagram: HNSW On-Disk Page Structure and Layout**

The index consists of:

1. **Metapage (Page 0)** [src/hnsw.h:310-321]():
   - `magicNumber`: `HNSW_MAGIC_NUMBER` (0xA953A953) for validation
   - `version`: `HNSW_VERSION` (1)
   - `dimensions`: Number of vector dimensions (uint32)
   - `m`, `efConstruction`: Build parameters (uint16)
   - `entryBlkno`, `entryOffno`, `entryLevel`: Location and level of entry point
   - `insertPage`: Hint for next insertion location (BlockNumber)

2. **Element/Neighbor Pages** (Pages 1+):
   - Standard PostgreSQL page format with `HnswPageOpaqueData` [src/hnsw.h:325-330]()
   - Contain both `HnswElementTuple` and `HnswNeighborTuple` structures
   - Linked list via `nextblkno` in opaque data

**Sources:** [src/hnsw.h:310-330](), [src/hnswbuild.c:83-112]()

### Element Tuple Format

```mermaid
graph TB
    subgraph "HnswElementTupleData"
        TYPE["type: uint8<br/>= HNSW_ELEMENT_TUPLE_TYPE (1)"]
        STATE["level: uint8<br/>deleted: uint8<br/>version: uint8"]
        HTIDS["heaptids[HNSW_HEAPTIDS]<br/>ItemPointerData[10]"]
        NTID["neighbortid: ItemPointerData"]
        UNUSED["unused: uint16"]
        DATA["data: Vector"]
    end
    
    TYPE --> T["Tuple type identifier"]
    STATE --> S["Element metadata"]
    HTIDS --> H["Up to 10 heap TIDs"]
    NTID --> N["Points to HnswNeighborTuple"]
    DATA --> D["Variable-length vector data"]
```

**Diagram: HnswElementTuple On-Disk Format**

The `HnswElementTuple` [src/hnsw.h:334-344]() stores:

- **type**: Set to `HNSW_ELEMENT_TUPLE_TYPE` (1)
- **level**: Maximum layer for this element (uint8)
- **deleted**: Deletion flag set during vacuum (uint8)
- **version**: Version counter to detect stale reads (1-15, wraps) (uint8)
- **heaptids[HNSW_HEAPTIDS]**: Array of heap TIDs (HNSW_HEAPTIDS = 10)
- **neighbortid**: Points to corresponding `HnswNeighborTuple` (ItemPointerData)
- **unused**: Padding (uint16)
- **data**: Actual vector data (variable length Vector type)

Tuple size calculation: `HNSW_ELEMENT_TUPLE_SIZE(size)` macro [src/hnsw.h:69]() computes `MAXALIGN(offsetof(HnswElementTupleData, data) + size)`.

Element and neighbor tuples are kept on the same page when possible to improve locality [src/hnswbuild.c:199-229]().

**Sources:** [src/hnsw.h:334-344](), [src/hnsw.h:69](), [src/hnswbuild.c:145-243]()

### Neighbor Tuple Format

```mermaid
graph TB
    subgraph "HnswNeighborTupleData"
        NTYPE["type: uint8<br/>= HNSW_NEIGHBOR_TUPLE_TYPE (2)"]
        NVER["version: uint8"]
        CNT["count: uint16"]
        TIDS["indextids[FLEXIBLE_ARRAY_MEMBER]"]
    end
    
    TIDS --> L2["Layer L: m connections"]
    TIDS --> L1["Layer L-1: m connections"]
    TIDS --> L0["Layer 0: 2*m connections"]
    
    L2 --> N1["ItemPointerData 0"]
    L2 --> N2["ItemPointerData 1"]
    L2 --> N3["..."]
```

**Diagram: HnswNeighborTuple On-Disk Format with Layer Organization**

The `HnswNeighborTuple` [src/hnsw.h:348-354]() stores neighbor connections:

- **type**: Set to `HNSW_NEIGHBOR_TUPLE_TYPE` (2)
- **version**: Must match element's version for validity (uint8)
- **count**: Total number of ItemPointerData slots = `(level + 2) * m` (uint16)
- **indextids**: Flexible array of connections organized by layer from top to bottom

The array layout is: `[Layer L connections] [Layer L-1 connections] ... [Layer 0 connections]` where L is the element's level. Each layer has `m` connections except Layer 0 which has `2*m`.

Size calculation: `HNSW_NEIGHBOR_TUPLE_SIZE(level, m)` [src/hnsw.h:70]() computes `MAXALIGN(offsetof(HnswNeighborTupleData, indextids) + (level + 2) * m * sizeof(ItemPointerData))`.

Neighbors are loaded via `HnswLoadNeighborTids()` [src/hnswutils.c:756-786]() which validates version and count before copying.

**Sources:** [src/hnsw.h:348-354](), [src/hnsw.h:70](), [src/hnswutils.c:756-786]()

## In-Memory Representation

### Build-Time Graph Structure

During index build, the graph is held in memory before being flushed to disk:

```mermaid
graph TB
    subgraph "HnswGraph Structure"
        GS["Graph state:<br/>lock slock_t<br/>head HnswElementPtr<br/>indtuples double"]
        
        ES["Entry state:<br/>entryLock LWLock<br/>entryWaitLock LWLock<br/>entryPoint HnswElementPtr"]
        
        AS["Allocations state:<br/>allocatorLock LWLock<br/>memoryUsed Size<br/>memoryTotal Size"]
        
        FS["Flushed state:<br/>flushLock LWLock<br/>flushed bool"]
    end
    
    GS --> E1["head points to first element"]
    E1 --> E2["element.next points to next"]
    E2 --> E3["..."]
```

**Diagram: HnswGraph In-Memory Structure for Build Phase**

The `HnswGraph` structure [src/hnsw.h:194-214]() manages in-memory graph state:

| Component | Fields | Purpose |
|-----------|--------|---------|
| **Graph State** | `lock` (slock_t), `head` (HnswElementPtr), `indtuples` (double) | Spinlock-protected linked list of elements and count |
| **Entry State** | `entryLock` (LWLock), `entryWaitLock` (LWLock), `entryPoint` (HnswElementPtr) | Coordination for entry point updates |
| **Allocations State** | `allocatorLock` (LWLock), `memoryUsed` (Size), `memoryTotal` (Size) | Memory management and tracking |
| **Flushed State** | `flushLock` (LWLock), `flushed` (bool) | Phase transition from in-memory to on-disk |

When `memoryUsed >= memoryTotal` (determined by `maintenance_work_mem`), the graph is flushed to disk via `FlushPages()` [src/hnswbuild.c:298-311]().

The in-memory graph is initialized by `InitGraph()` [src/hnswbuild.c:605-622]() which sets up locks and initial state.

**Sources:** [src/hnsw.h:194-214](), [src/hnswbuild.c:298-311](), [src/hnswbuild.c:605-622]()

### Parallel Build Shared Memory

For parallel builds, the graph resides in shared memory:

```mermaid
graph TB
    subgraph "HnswShared Structure"
        IMM["Immutable state:<br/>heaprelid Oid<br/>indexrelid Oid<br/>isconcurrent bool"]
        
        CV["workersdonecv<br/>ConditionVariable"]
        
        MTX["mutex slock_t"]
        
        MUT["Mutable state:<br/>nparticipantsdone int<br/>reltuples double"]
        
        GRAPH["graphData HnswGraph"]
    end
    
    subgraph "Memory Layout"
        SH["HnswShared"]
        PTS["ParallelTableScanDesc"]
        AREA["hnswarea:<br/>contiguous shared memory<br/>for element/neighbor allocation"]
    end
    
    SH --> PTS
    PTS --> AREA
```

**Diagram: HnswShared Structure for Parallel Index Builds**

The `HnswShared` structure [src/hnsw.h:216-233]() coordinates parallel workers:

- **Immutable State**: `heaprelid` (Oid), `indexrelid` (Oid), `isconcurrent` (bool) - set once at initialization
- **Worker Progress**: `workersdonecv` (ConditionVariable) - workers signal completion
- **Mutable State**: `mutex` (slock_t), `nparticipantsdone` (int), `reltuples` (double) - spinlock-protected statistics
- **Graph Data**: `graphData` (HnswGraph) - contains the shared graph structure

Memory layout accessed via `ParallelTableScanFromHnswShared` macro [src/hnsw.h:235-236]():
```
[HnswShared] [ParallelTableScanDesc] [hnswarea: dynamic allocations]
```

All elements and their neighbors are allocated from `hnswarea` using relative pointers (via `HnswSharedMemoryAlloc()` [src/hnswbuild.c:651-659]()), allowing each worker process to map the shared memory at different addresses.

Workers coordinate via `HnswParallelBuildMain()` [src/hnswbuild.c:816-874]() which performs the parallel scan and signals completion.

**Sources:** [src/hnsw.h:216-236](), [src/hnswbuild.c:651-659](), [src/hnswbuild.c:816-874]()

### Memory Allocators

Two allocator strategies are used depending on build mode:

```mermaid
graph LR
    subgraph "HnswAllocator"
        ALLOC["alloc: function pointer<br/>void* (*alloc)(Size, void*)"]
        STATE["state: void*"]
    end
    
    ALLOC --> MC["HnswMemoryContextAlloc"]
    ALLOC --> SM["HnswSharedMemoryAlloc"]
    
    MC --> MCTX["Non-parallel builds:<br/>Allocate from graphCtx<br/>Track with MemoryContextMemAllocated<br/>Absolute pointers"]
    
    SM --> SHMEM["Parallel builds:<br/>Allocate from hnswarea<br/>Bump memoryUsed offset<br/>MAXALIGN allocation<br/>Relative pointers"]
```

**Diagram: Memory Allocation Strategies for Different Build Modes**

The `HnswAllocator` [src/hnsw.h:247-251]() abstracts allocation:

1. **Memory Context Allocator** [src/hnswbuild.c:637-646]():
   - Function: `HnswMemoryContextAlloc(Size size, void *state)`
   - Used for non-parallel builds
   - Allocates from `buildstate->graphCtx` memory context via `MemoryContextAlloc()`
   - Updates `buildstate->graphData.memoryUsed` with `MemoryContextMemAllocated()`
   - Returns absolute pointers

2. **Shared Memory Allocator** [src/hnswbuild.c:651-659]():
   - Function: `HnswSharedMemoryAlloc(Size size, void *state)`
   - Used for parallel builds
   - Allocates from `buildstate->hnswarea + buildstate->graph->memoryUsed`
   - Increments `buildstate->graph->memoryUsed` by `MAXALIGN(size)`
   - Returns relative pointers (offsets from `hnswarea`)

Allocators are initialized via `InitAllocator()` [src/hnswbuild.c:627-632]() which sets the function pointer and state.

**Sources:** [src/hnsw.h:247-251](), [src/hnswbuild.c:627-659](), [src/hnswbuild.c:720]()

## Graph Navigation and Search

### Layer Traversal

The search algorithm traverses layers from top to bottom:

```mermaid
graph TB
    START["Start at Entry Point<br/>Highest Layer"]
    
    GREEDY["Greedy Search on Current Layer<br/>HnswSearchLayer function<br/>Find ef closest candidates"]
    
    FOUND{"Found closer<br/>neighbors?"}
    
    DESCEND["Descend to Next Layer<br/>Use closest candidates as entry"]
    
    L0{"At Layer 0?"}
    
    FINAL["Refine at Layer 0<br/>Return top k results"]
    
    START --> GREEDY
    GREEDY --> FOUND
    FOUND -->|Yes| GREEDY
    FOUND -->|No| L0
    L0 -->|No| DESCEND
    DESCEND --> GREEDY
    L0 -->|Yes| FINAL
    
    style START fill:#f9f9f9
    style GREEDY fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

**Diagram: HNSW Layer Traversal Algorithm Flow**

The core search is `HnswSearchLayer()` [src/hnswutils.c:817-980]() which implements Algorithm 2 from the HNSW paper:

1. Initialize visited set, candidate heap C, and working set W with entry points
2. While C is not empty and furthest candidate in W is closer than nearest in C:
   - Pop nearest candidate c from C
   - Load c's neighbors at current layer
   - For each unvisited neighbor e:
     - Calculate distance to query
     - If closer than furthest in W or W not full:
       - Add to C and W
       - Remove furthest from W if over capacity
3. Return W as the result set

Parameters:
- `ef`: Size of dynamic candidate list (controls recall)
- `lc`: Current layer
- `m`: Maximum connections parameter

**Sources:** [src/hnswutils.c:817-980](), [src/hnswscan.c:1-796]()

### Neighbor Selection (Algorithm 4)

When building the graph, neighbors are selected using a heuristic pruning algorithm:

```mermaid
graph TB
    INPUT["Input: Candidate list C<br/>lm: max connections for layer"]
    
    COPY["W = copy of C"]
    
    SORT["Sort W by distance<br/>deterministically"]
    
    LOOP{"W not empty<br/>and |R| < lm?"}
    
    POP["e = pop nearest from W"]
    
    CHECK["CheckElementCloser:<br/>Is e closer to query<br/>than any element in R?"]
    
    CLOSER{"e.closer?"}
    
    ADD["Add e to result R"]
    DISCARD["Add e to discarded list"]
    
    PRUNED["Add pruned candidates<br/>to fill R to lm"]
    
    RETURN["Return R<br/>neighbor list"]
    
    INPUT --> COPY
    COPY --> SORT
    SORT --> LOOP
    LOOP -->|Yes| POP
    POP --> CHECK
    CHECK --> CLOSER
    CLOSER -->|Yes| ADD
    CLOSER -->|No| DISCARD
    ADD --> LOOP
    DISCARD --> LOOP
    LOOP -->|No| PRUNED
    PRUNED --> RETURN
    
    style INPUT fill:#f9f9f9
    style CHECK fill:#f9f9f9
    style RETURN fill:#f9f9f9
```

**Diagram: Algorithm 4 Neighbor Selection with Heuristic Pruning**

The `SelectNeighbors()` function [src/hnswutils.c:1057-1159]() implements heuristic pruning:

1. If candidates ≤ `lm`, return all candidates
2. Sort candidates deterministically by distance (with pointer tie-breaker)
3. For each candidate e (nearest first):
   - Check if e is closer to query than all elements in result set R
   - If closer: add to R
   - If not closer: add to discarded list
4. Fill remaining slots in R with discarded candidates (preserves connectivity)

The `closer` flag is cached when possible [src/hnswutils.c:1065-1142]() to avoid redundant distance calculations.

**Sources:** [src/hnswutils.c:1057-1159](), [src/hnswutils.c:1033-1052]()

### Visited Set Management

To avoid cycles and duplicate work, the search maintains a visited set:

```mermaid
graph LR
    subgraph "visited_hash Union"
        VH["visited_hash"]
    end
    
    VH --> TH["tidhash_hash*<br/>On-disk search"]
    VH --> OH["offsethash_hash*<br/>In-memory with base"]
    VH --> PH["pointerhash_hash*<br/>In-memory without base"]
    
    TH --> THU["Keys: ItemPointerData<br/>Block + Offset"]
    OH --> OHU["Keys: Size offset<br/>Relative pointer offset"]
    PH --> PHU["Keys: uintptr_t<br/>Absolute pointer"]
    
    style VH fill:#f9f9f9
    style TH fill:#f9f9f9
    style OH fill:#f9f9f9
    style PH fill:#f9f9f9
```

**Diagram: Visited Hash Set Implementation for Different Search Contexts**

The `visited_hash` union [src/hnsw.h:352-357]() adapts to the search context:

| Context | Hash Type | Key Type | Use Case |
|---------|-----------|----------|----------|
| On-disk search | `tidhash_hash` | `ItemPointerData` | Index scans reading from disk |
| In-memory with base | `offsethash_hash` | `Size` (offset) | Parallel builds with relative pointers |
| In-memory without base | `pointerhash_hash` | `uintptr_t` | Non-parallel builds with absolute pointers |

The hash table is initialized with capacity `ef * m * 2` [src/hnswutils.c:667-675]() to handle the expected number of visited nodes during search.

**Sources:** [src/hnsw.h:352-357](), [src/hnswutils.c:55-105](), [src/hnswutils.c:667-703]()

---

# Page: Building HNSW Indexes

# Building HNSW Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



This page documents the HNSW index build process, including the two-phase build strategy, parallel building mechanism, memory management, and the algorithms used to construct the graph. For information about querying HNSW indexes, see [5.1.3](#5.1.3). For configuration parameters, see [5.1.4](#5.1.4).

## Build Overview

The HNSW index build process operates in two distinct phases to balance memory usage with build performance. The build is coordinated through the `hnswbuild()` function and can be executed serially or in parallel using multiple worker processes.

### Two-Phase Build Strategy

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> InMemoryPhase: "maintenance_work_mem available"
    InMemoryPhase --> InMemoryPhase: "Insert tuples\n(BuildCallback)"
    InMemoryPhase --> MemoryCheck: "After each tuple"
    MemoryCheck --> InMemoryPhase: "memoryUsed < memoryTotal"
    MemoryCheck --> FlushPages: "memoryUsed >= memoryTotal"
    FlushPages --> OnDiskPhase: "CreateMetaPage()\nCreateGraphPages()\nWriteNeighborTuples()"
    InMemoryPhase --> Finalize: "All tuples processed\n(graph fits in memory)"
    OnDiskPhase --> OnDiskPhase: "HnswInsertTupleOnDisk()\nfor remaining tuples"
    OnDiskPhase --> Finalize
    Finalize --> WALLogging: "Write pages to WAL"
    WALLogging --> [*]
```

**Sources:** [src/hnswbuild.c:1-36](), [src/hnswbuild.c:476-564]()

The build process starts with an initialization phase that allocates memory based on `maintenance_work_mem`. During the **in-memory phase**, the complete HNSW graph is held in memory, allowing for fast neighbor updates and insertions. When the graph size exceeds the available memory, the system **flushes** the graph to disk pages and switches to the **on-disk phase**, where tuples are inserted one at a time like regular INSERT operations (but without WAL logging during the build).

| Phase | Memory Location | Speed | When Used |
|-------|----------------|-------|-----------|
| In-Memory | `graphCtx` (serial) or shared memory (parallel) | Fast | Graph fits in `maintenance_work_mem` |
| On-Disk | Disk pages | Slower | After memory limit exceeded |

**Sources:** [src/hnswbuild.c:1-36]()

## Build State Structure

The `HnswBuildState` structure maintains all information needed throughout the build process:

```mermaid
graph TB
    subgraph "HnswBuildState Structure"
        BuildState["HnswBuildState"]
        
        RelationInfo["Relation Info<br/>heap, index, indexInfo<br/>forkNum"]
        TypeInfo["Type Info<br/>typeInfo, dimensions"]
        Parameters["Build Parameters<br/>m, efConstruction<br/>ml, maxLevel"]
        
        Statistics["Statistics<br/>indtuples, reltuples"]
        Support["HnswSupport<br/>procinfo, normprocinfo<br/>collation"]
        
        GraphData["Graph Data<br/>graphData / graph pointer<br/>head, entryPoint"]
        
        Memory["Memory Management<br/>graphCtx, tmpCtx<br/>allocator"]
        
        Parallel["Parallel Info<br/>hnswleader, hnswshared<br/>hnswarea"]
    end
    
    BuildState --> RelationInfo
    BuildState --> TypeInfo
    BuildState --> Parameters
    BuildState --> Statistics
    BuildState --> Support
    BuildState --> GraphData
    BuildState --> Memory
    BuildState --> Parallel
```

**Sources:** [src/hnsw.h:266-302](), [src/hnswbuild.c:660-721]()

Key fields:
- **`graph`**: Pointer to `HnswGraph` structure (either `graphData` for serial or shared memory for parallel)
- **`hnswarea`**: Base address of shared memory area for parallel builds (NULL for serial builds)
- **`allocator`**: Function pointer for memory allocation (uses different strategies for serial vs parallel)
- **`graphCtx`**: Memory context for graph elements in serial builds
- **`tmpCtx`**: Temporary memory context reset after each tuple

**Sources:** [src/hnsw.h:266-302]()

## In-Memory Build Phase

### Memory Allocation Strategies

The build process uses different memory allocation strategies depending on whether the build is serial or parallel:

```mermaid
graph LR
    subgraph "Serial Build"
        SerialAllocator["HnswMemoryContextAlloc"]
        SerialCtx["graphCtx<br/>(Generation Context)"]
        SerialElements["Regular Pointers"]
        
        SerialAllocator --> SerialCtx
        SerialCtx --> SerialElements
    end
    
    subgraph "Parallel Build"
        ParallelAllocator["HnswSharedMemoryAlloc"]
        SharedArea["hnswarea<br/>(Shared Memory DSM)"]
        ParallelElements["Relative Pointers<br/>(relptr)"]
        
        ParallelAllocator --> SharedArea
        SharedArea --> ParallelElements
    end
    
    BuildState["HnswBuildState.allocator"] --> SerialAllocator
    BuildState --> ParallelAllocator
```

**Sources:** [src/hnswbuild.c:622-655](), [src/hnswbuild.c:1-36]()

#### Serial Build Allocator

In a serial build, elements are allocated using `HnswMemoryContextAlloc()` from the `graphCtx` memory context:

```c
// Allocator function
void *HnswMemoryContextAlloc(Size size, void *state)
```

This tracks memory usage by querying `MemoryContextMemAllocated()` after each allocation.

**Sources:** [src/hnswbuild.c:630-642]()

#### Parallel Build Allocator

In a parallel build, elements are allocated from a large contiguous shared memory segment:

```c
// Allocator function
void *HnswSharedMemoryAlloc(Size size, void *state)
```

The allocator maintains `graph->memoryUsed` to track the offset into the shared memory area and returns pointers as `hnswarea + memoryUsed`.

**Sources:** [src/hnswbuild.c:644-655]()

### Graph Structure

The `HnswGraph` structure maintains the state of the in-memory graph:

| Field | Purpose | Protected By |
|-------|---------|--------------|
| `head` | Linked list of all elements | `lock` (spinlock) |
| `entryPoint` | Current entry point | `entryLock` (LWLock) |
| `indtuples` | Number of tuples inserted | `lock` (spinlock) |
| `memoryUsed` | Current memory consumption | `allocatorLock` (LWLock) |
| `memoryTotal` | Maximum allowed memory | Immutable |
| `flushed` | Whether graph has been flushed | `flushLock` (LWLock) |

**Sources:** [src/hnsw.h:188-208](), [src/hnswbuild.c:600-618]()

### Element Initialization

Each vector inserted during the build creates an `HnswElement`:

```mermaid
graph TD
    Insert["InsertTuple()"] --> FormValue["HnswFormIndexValue()<br/>Normalize if needed"]
    FormValue --> CheckMemory["Check memory available<br/>(with allocatorLock)"]
    
    CheckMemory --> Flush{"memoryUsed >=<br/>memoryTotal?"}
    Flush -->|Yes| FlushPages["FlushPages()<br/>Switch to on-disk"]
    Flush -->|No| InitElement["HnswInitElement()"]
    
    InitElement --> RandomLevel["Random level<br/>-log(random()) * ml"]
    RandomLevel --> AllocElement["Allocate HnswElementData"]
    AllocElement --> AllocValue["Allocate value copy"]
    AllocElement --> AllocNeighbors["HnswInitNeighbors()<br/>Allocate neighbor arrays"]
    
    AllocNeighbors --> InitLock["LWLockInitialize()<br/>(parallel only)"]
    InitLock --> InsertInMemory["InsertTupleInMemory()"]
```

**Sources:** [src/hnswbuild.c:476-564](), [src/hnswutils.c:242-266]()

The level of each element is chosen randomly using the formula: `level = -log(random()) * ml`, where `ml = 1/log(m)`. This creates a hierarchical structure where higher levels are progressively sparser.

**Sources:** [src/hnswutils.c:247]()

### Finding Neighbors

The core algorithm for finding neighbors during insertion is `HnswFindElementNeighbors()`:

```mermaid
graph TD
    Start["HnswFindElementNeighbors()"] --> EntryNull{"entryPoint<br/>== NULL?"}
    EntryNull -->|Yes| Return["Return (no neighbors)"]
    EntryNull -->|No| CreateCandidate["HnswEntryCandidate()<br/>Create search candidate"]
    
    CreateCandidate --> TopLayer["lc = entryPoint->level"]
    TopLayer --> SearchDown["Loop lc down to element->level + 1"]
    
    SearchDown --> SearchLayer["HnswSearchLayer()<br/>ef=1, find nearest"]
    SearchLayer --> Descend{"lc > element->level?"}
    Descend -->|Yes| SearchDown
    Descend -->|No| FinalSearch["HnswSearchLayer()<br/>ef=efConstruction"]
    
    FinalSearch --> SelectNeighbors["SelectNeighbors()<br/>Prune to m connections"]
    SelectNeighbors --> UpdateLevel["For each level<br/>from element->level to 0"]
    UpdateLevel --> StoreNeighbors["Store in element->neighbors"]
```

**Sources:** [src/hnswscan.c:588-665]()

The algorithm has two phases:
1. **Descent phase** (layers above element's level): Search with `ef=1` to quickly find the entry point at each layer
2. **Search phase** (layers at and below element's level): Search with `ef=efConstruction` to find the best neighbors

**Sources:** [src/hnswscan.c:588-665]()

### Updating Graph Connections

After finding neighbors for a new element, the graph must be updated:

```mermaid
graph TD
    FindNeighbors["HnswFindElementNeighbors()"] --> CheckDuplicate["FindDuplicateInMemory()"]
    
    CheckDuplicate --> IsDup{"Found duplicate?"}
    IsDup -->|Yes| AddHeapTid["AddDuplicateInMemory()<br/>Add heap TID to existing element"]
    IsDup -->|No| AddElement["AddElementInMemory()<br/>Prepend to graph->head"]
    
    AddElement --> UpdateNeighbors["UpdateNeighborsInMemory()"]
    UpdateNeighbors --> ForEachLevel["For each level lc"]
    ForEachLevel --> ForEachNeighbor["For each neighbor"]
    
    ForEachNeighbor --> LockNeighbor["LWLockAcquire(&neighbor->lock)"]
    LockNeighbor --> UpdateConnection["HnswUpdateConnection()<br/>Add element to neighbor's list"]
    UpdateConnection --> UnlockNeighbor["LWLockRelease(&neighbor->lock)"]
    
    UnlockNeighbor --> NextNeighbor{"More neighbors?"}
    NextNeighbor -->|Yes| ForEachNeighbor
    NextNeighbor -->|No| UpdateEntry["Update entryPoint<br/>if element->level > entryPoint->level"]
```

**Sources:** [src/hnswbuild.c:370-423]()

The `HnswUpdateConnection()` function selectively adds the new element to each neighbor's connection list:

1. If neighbor has room (< m connections), add directly
2. If neighbor is full, run `SelectNeighbors()` to determine if the new element should replace an existing connection
3. Use the `closer` flag to cache distance comparisons for efficiency

**Sources:** [src/hnswscan.c:667-745]()

### Parallel Build Coordination

In a parallel build, multiple worker processes insert tuples concurrently:

```mermaid
graph TB
    subgraph "Leader Process"
        LeaderInit["InitBuildState()<br/>Allocate shared memory"]
        LaunchWorkers["Launch parallel workers<br/>via parallel.c"]
        LeaderScan["Scan heap (leader portion)"]
        WaitWorkers["ParallelHeapScan()<br/>Wait for workers"]
    end
    
    subgraph "Worker Process"
        WorkerInit["HnswParallelBuildMain()<br/>Map shared memory"]
        WorkerScan["table_beginscan_parallel()<br/>Scan heap (worker portion)"]
        WorkerInsert["InsertTuple() for each row"]
        WorkerSignal["Signal completion"]
    end
    
    subgraph "Shared State (HnswShared)"
        Graph["graphData (HnswGraph)"]
        Mutex["mutex (spinlock)"]
        CondVar["workersdonecv"]
        Progress["nparticipantsdone<br/>reltuples"]
    end
    
    LeaderInit --> LaunchWorkers
    LaunchWorkers --> WorkerInit
    LeaderScan --> WaitWorkers
    
    WorkerInit --> WorkerScan
    WorkerScan --> WorkerInsert
    WorkerInsert --> WorkerSignal
    WorkerSignal --> WaitWorkers
    
    LeaderScan --> Graph
    WorkerInsert --> Graph
    WorkerSignal --> CondVar
    WaitWorkers --> CondVar
```

**Sources:** [src/hnswbuild.c:733-806](), [src/hnswbuild.c:808-889]()

#### Shared Memory Layout

The parallel build allocates a contiguous chunk of shared memory via DSM (Dynamic Shared Memory):

```mermaid
graph LR
    subgraph "Shared Memory Segment"
        HnswSharedStruct["HnswShared<br/>(metadata)"]
        ParallelScan["ParallelTableScanDesc<br/>(scan state)"]
        GraphArea["Graph Area<br/>(hnswarea)<br/>All HnswElement structs<br/>All neighbor arrays<br/>All value copies"]
    end
    
    Leader["Leader Process<br/>hnswarea = X"] --> GraphArea
    Worker1["Worker 1<br/>hnswarea = Y"] --> GraphArea
    Worker2["Worker 2<br/>hnswarea = Z"] --> GraphArea
    
    Note["Note: X, Y, Z are different<br/>virtual addresses mapped<br/>to same physical memory"]
```

**Sources:** [src/hnswbuild.c:1-36](), [src/hnswbuild.c:891-1027]()

All pointers within the graph use **relative pointers** (`relptr`) stored as offsets from `hnswarea`, allowing the shared memory to be mapped at different virtual addresses in each process.

**Sources:** [src/hnswbuild.c:11-19]()

#### Locking Strategy

The parallel build uses multiple locks to coordinate access:

| Lock | Type | Protects | Held During |
|------|------|----------|-------------|
| `graph->lock` | spinlock | `head`, `indtuples` | Adding element to list |
| `graph->entryLock` | LWLock | `entryPoint` | Finding neighbors, updating entry |
| `graph->entryWaitLock` | LWLock | Entry point updates | Exclusive entry point updates |
| `graph->allocatorLock` | LWLock | `memoryUsed` | Memory allocation |
| `graph->flushLock` | LWLock | `flushed` flag | Checking/setting flush state |
| `element->lock` | LWLock | `neighbors`, `heaptids` | Reading/modifying element |

**Sources:** [src/hnswbuild.c:428-471](), [src/hnsw.h:188-208]()

The locking protocol for inserting an element:

1. Acquire `entryWaitLock` (shared) to wait for entry point updates
2. Acquire `entryLock` (shared or exclusive) to read/update entry point
3. Find neighbors (may access other elements' locks)
4. Acquire `lock` (spinlock) to add element to `head` list
5. Acquire each neighbor's `element->lock` to update their connections

**Sources:** [src/hnswbuild.c:428-471]()

## Flushing to Disk

When memory is exhausted, `FlushPages()` materializes the in-memory graph to disk:

```mermaid
graph TD
    FlushPages["FlushPages()"] --> CreateMeta["CreateMetaPage()<br/>Write metapage"]
    CreateMeta --> CreateGraph["CreateGraphPages()"]
    
    CreateGraph --> InitBuffer["HnswNewBuffer()<br/>Allocate first page"]
    InitBuffer --> IterateElements["Iterate graph->head list"]
    
    IterateElements --> AllocTuple["Allocate etup, ntup"]
    AllocTuple --> CheckSpace{"Room on page?"}
    
    CheckSpace -->|No| AppendPage["HnswBuildAppendPage()<br/>Add new page"]
    AppendPage --> WriteElement
    CheckSpace -->|Yes| WriteElement["PageAddItem(etup)<br/>PageAddItem(ntup placeholder)"]
    
    WriteElement --> NextElement{"More elements?"}
    NextElement -->|Yes| IterateElements
    NextElement -->|No| WriteNeighbors["WriteNeighborTuples()"]
    
    WriteNeighbors --> UpdateMeta["HnswUpdateMetaPage()<br/>Set entryPoint, insertPage"]
    UpdateMeta --> ResetCtx["MemoryContextReset(graphCtx)<br/>Set graph->flushed = true"]
```

**Sources:** [src/hnswbuild.c:291-307](), [src/hnswbuild.c:79-108](), [src/hnswbuild.c:141-239](), [src/hnswbuild.c:241-289]()

### Page Structure Creation

The flush process creates two types of tuples for each element:

1. **Element tuple** (`HnswElementTuple`): Contains the vector data, heap TIDs, level, and a pointer to the neighbor tuple
2. **Neighbor tuple** (`HnswNeighborTuple`): Contains index TIDs of all neighbors across all layers

```mermaid
graph LR
    subgraph "Page Layout"
        PageHeader["Page Header"]
        Elem1["Element Tuple 1<br/>type=1, level, heaptids<br/>neighbortid, data"]
        Neigh1["Neighbor Tuple 1<br/>type=2, version, count<br/>indextids[]"]
        Elem2["Element Tuple 2"]
        Neigh2["Neighbor Tuple 2"]
        Opaque["Page Opaque<br/>nextblkno"]
    end
    
    Elem1 -->|neighbortid| Neigh1
    Elem2 -->|neighbortid| Neigh2
```

**Sources:** [src/hnswbuild.c:141-239](), [src/hnsw.h:328-350]()

The algorithm tries to keep element and neighbor tuples on the same page when possible. If they don't fit together, the neighbor tuple goes on the next page:

```
if (combinedSize <= maxSize && PageGetFreeSpace(page) < combinedSize)
    append new page
if (combinedSize <= maxSize)
    place both on same page
else
    place element on current page, neighbor on next page
```

**Sources:** [src/hnswbuild.c:196-211]()

### Neighbor Tuple Population

After all element tuples are written, `WriteNeighborTuples()` overwrites the neighbor tuple placeholders with actual neighbor data:

```c
HnswSetNeighborTuple(base, ntup, element, m);
PageIndexTupleOverwrite(page, element->neighborOffno, (Item) ntup, ntupSize);
```

The neighbor tuple contains index TIDs (block number and offset number) for all neighbors at all layers, stored from highest layer to lowest.

**Sources:** [src/hnswbuild.c:241-289](), [src/hnswutils.c:450-483]()

## On-Disk Build Phase

After flushing, the build continues with on-disk insertions via `HnswInsertTupleOnDisk()`:

```mermaid
graph TD
    InsertOnDisk["HnswInsertTupleOnDisk()"] --> AcquireLock["LockPage(HNSW_UPDATE_LOCK, ShareLock)"]
    AcquireLock --> GetEntry["HnswGetMetaPageInfo()<br/>Get m and entryPoint"]
    
    GetEntry --> InitElement["HnswInitElement()<br/>Allocate element"]
    InitElement --> CheckLevel{"element->level ><br/>entryPoint->level?"}
    
    CheckLevel -->|Yes| UpgradeLock["Release share lock<br/>LockPage(ExclusiveLock)"]
    UpgradeLock --> FindNeighbors
    CheckLevel -->|No| FindNeighbors["HnswFindElementNeighbors()"]
    
    FindNeighbors --> FindDup["FindDuplicateOnDisk()"]
    FindDup --> IsDup{"Duplicate found?"}
    
    IsDup -->|Yes| Release["ReleaseLock"]
    IsDup -->|No| AddElement["AddElementOnDisk()"]
    
    AddElement --> FindPages["Find page(s) with space"]
    FindPages --> WriteTuples["Write element and neighbor tuples"]
    WriteTuples --> UpdateNeighbors["HnswUpdateNeighborsOnDisk()"]
    UpdateNeighbors --> UpdateEntry["Update entryPoint if needed"]
    UpdateEntry --> Release
```

**Sources:** [src/hnswinsert.c:690-741](), [src/hnswinsert.c:143-345]()

### Page Selection Algorithm

When adding an element on disk, `AddElementOnDisk()` searches for pages with sufficient space:

1. Start at `insertPage` from metapage
2. Check if deleted elements can be reused (via `HnswFreeOffset()`)
3. If no reusable space and at end of list, append a new page
4. Try to keep element and neighbor tuples on same page when possible

**Sources:** [src/hnswinsert.c:143-345](), [src/hnswinsert.c:42-114]()

### Neighbor Updates on Disk

After inserting the new element, `HnswUpdateNeighborsOnDisk()` updates the neighbor lists of connected elements:

```mermaid
graph TD
    UpdateNeighbors["HnswUpdateNeighborsOnDisk()"] --> CreateCtx["Create GenerationContext<br/>for temporary data"]
    CreateCtx --> ForEachLevel["For each level lc"]
    
    ForEachLevel --> ForEachNeighbor["For each neighbor"]
    ForEachNeighbor --> GetIdx["GetUpdateIndex()<br/>Load neighbors, find insertion point"]
    
    GetIdx --> CheckIdx{"idx == -1?"}
    CheckIdx -->|Yes| NextNeighbor
    CheckIdx -->|No| UpdatePage["UpdateNeighborOnDisk()<br/>Overwrite neighbor tuple"]
    
    UpdatePage --> NextNeighbor{"More neighbors?"}
    NextNeighbor -->|Yes| ForEachNeighbor
    NextNeighbor -->|No| NextLevel{"More levels?"}
    NextLevel -->|Yes| ForEachLevel
    NextLevel -->|No| DeleteCtx["MemoryContextDelete(updateCtx)"]
```

**Sources:** [src/hnswinsert.c:540-578]()

The `GetUpdateIndex()` function:
1. Loads the current neighbors from disk via `HnswLoadNeighbors()`
2. Loads each neighbor element and computes distances
3. Runs `HnswUpdateConnection()` to determine if the new element should be added and which index to update
4. Returns -1 if the new element was not selected (already have better neighbors)
5. Returns -2 if there's room in the neighbor list
6. Returns the index of the connection to replace otherwise

**Sources:** [src/hnswinsert.c:403-446]()

## Build Performance Considerations

### Memory Usage

The in-memory phase can hold the graph as long as:

```
graph->memoryUsed < graph->memoryTotal
where graph->memoryTotal = maintenance_work_mem * 1024
```

Each element requires:
- `sizeof(HnswElementData)` = ~104 bytes (with padding)
- Neighbor arrays: `(level + 1) * HNSW_NEIGHBOR_ARRAY_SIZE(lm)`
  - Layer 0: `2m * sizeof(HnswCandidate)` = `2m * 24` bytes
  - Higher layers: `m * sizeof(HnswCandidate)` = `m * 24` bytes
- Value copy: Vector size (e.g., `4 * dimensions + 8` for `vector` type)

**Sources:** [src/hnswbuild.c:516-537](), [src/hnsw.h:138-156]()

### Build Time Notice

When the graph exceeds `maintenance_work_mem`, a notice is shown:

```
NOTICE: hnsw graph no longer fits into maintenance_work_mem after N tuples
DETAIL: Building will take significantly more time.
HINT: Increase maintenance_work_mem to speed up builds.
```

**Sources:** [src/hnswbuild.c:526-529]()

### Parallel Build Performance

Parallel builds can significantly improve performance by:
1. Distributing heap scanning across workers
2. Allowing concurrent graph insertions (with locking)
3. Sharing the same memory budget across all workers

The number of parallel workers is controlled by:
```sql
SET max_parallel_maintenance_workers = 7; -- plus leader
```

**Sources:** [README.md:307-315]()

### Build Statistics

The build process tracks progress via `pgstat_progress_update_param()`:

- `PROGRESS_CREATEIDX_TUPLES_DONE`: Number of tuples processed
- Phase: `PROGRESS_CREATEIDX_SUBPHASE_INITIALIZE` (1) or `PROGRESS_HNSW_PHASE_LOAD` (2)

**Sources:** [src/hnswbuild.c:587-590](), [src/hnsw.h:56-58]()

## Summary

The HNSW index build process efficiently constructs a hierarchical graph through a two-phase approach:

1. **In-Memory Phase**: Fast graph construction in memory (or shared memory for parallel builds) with bidirectional neighbor updates
2. **Flush**: When memory is exceeded, materialize the graph to disk pages
3. **On-Disk Phase**: Continue building by inserting remaining tuples one at a time

The build leverages parallel workers, sophisticated locking protocols, and relative pointers to enable efficient concurrent construction while maintaining graph consistency. The use of `maintenance_work_mem` allows users to trade memory for build speed, with the system automatically switching to on-disk mode when needed.

**Sources:** [src/hnswbuild.c:1-36](), [src/hnswbuild.c:476-564](), [src/hnswinsert.c:690-741]()

---

# Page: Querying HNSW Indexes

# Querying HNSW Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.c](src/hnsw.c)
- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This document describes how queries are executed against HNSW indexes in pgvector. It covers the search algorithm, graph traversal mechanics, query execution flow, and the iterative scanning feature. For information about building HNSW indexes, see [Building HNSW Indexes](#5.1.2). For configuration parameters that control query behavior, see [HNSW Configuration Parameters](#5.1.4).

---

## Query Execution Overview

HNSW index queries implement a hierarchical graph traversal algorithm that searches for approximate nearest neighbors. The process begins at the highest layer of the graph and progressively refines results as it descends to layer 0.

### Query Entry Points

The following functions implement PostgreSQL's index scan API for HNSW:

| Function | Purpose | Location |
|----------|---------|----------|
| `hnswbeginscan()` | Initialize scan state and allocate memory | [src/hnswscan.c:128-159]() |
| `hnswrescan()` | Reset scan state for new query parameters | [src/hnswscan.c:164-182]() |
| `hnswgettuple()` | Fetch next tuple matching the query | [src/hnswscan.c:187-329]() |
| `hnswendscan()` | Clean up scan resources | [src/hnswscan.c:334-343]() |

### Scan State Structure

The `HnswScanOpaque` structure maintains all state during a query scan:

```c
typedef struct HnswScanOpaqueData {
    const HnswTypeInfo *typeInfo;
    bool first;                    // First call to gettuple?
    List *w;                       // Candidate results
    visited_hash v;                // Track visited nodes
    pairingheap *discarded;        // Discarded candidates for iterative scan
    HnswQuery q;                   // Query vector
    int m;                         // Index m parameter
    int64 tuples;                  // Tuples visited
    double previousDistance;       // For strict_order mode
    Size maxMemory;                // Memory limit
    MemoryContext tmpCtx;          // Temporary allocations
    HnswSupport support;           // Distance functions
} HnswScanOpaqueData;
```

**Sources:** [src/hnsw.h:371-389]()

---

## Query Execution Flow

```mermaid
graph TB
    Start["SQL Query:<br/>SELECT * FROM t<br/>ORDER BY v &lt;-&gt; '[1,2,3]'<br/>LIMIT 10"]
    
    BeginScan["hnswbeginscan()<br/>Allocate HnswScanOpaque<br/>Initialize memory context"]
    
    Rescan["hnswrescan()<br/>Reset first flag<br/>Clear visited hash"]
    
    GetTuple["hnswgettuple()<br/>Fetch next result"]
    
    FirstCheck{"first == true?"}
    
    GetScanValue["GetScanValue()<br/>Extract query vector<br/>Normalize if needed"]
    
    AcquireLock["LockPage(HNSW_SCAN_LOCK, ShareLock)<br/>Prevent vacuum during scan"]
    
    GetScanItems["GetScanItems()<br/>Execute search algorithm"]
    
    ReleaseLock["UnlockPage(HNSW_SCAN_LOCK)"]
    
    CheckResults{"Results available?"}
    
    IterativeCheck{"Iterative scan<br/>enabled?"}
    
    MemoryCheck{"Tuples &lt; max<br/>AND<br/>Memory &lt; limit?"}
    
    ResumeScan["ResumeScanItems()<br/>Process discarded candidates"]
    
    ReturnDiscarded["Return remaining<br/>discarded tuples"]
    
    PopResult["Pop candidate from w list<br/>Extract heap TID"]
    
    StrictCheck{"strict_order<br/>mode?"}
    
    DistanceCheck{"distance &gt;=<br/>previousDistance?"}
    
    ReturnTuple["Return tuple to executor<br/>xs_heaptid = heaptid"]
    
    EndCheck{"More tuples<br/>requested?"}
    
    EndScan["hnswendscan()<br/>Free memory context"]
    
    Start --> BeginScan
    BeginScan --> Rescan
    Rescan --> GetTuple
    GetTuple --> FirstCheck
    
    FirstCheck -->|Yes| GetScanValue
    GetScanValue --> AcquireLock
    AcquireLock --> GetScanItems
    GetScanItems --> ReleaseLock
    ReleaseLock --> CheckResults
    
    FirstCheck -->|No| CheckResults
    
    CheckResults -->|Yes| PopResult
    CheckResults -->|No| IterativeCheck
    
    IterativeCheck -->|No| EndCheck
    IterativeCheck -->|Yes| MemoryCheck
    
    MemoryCheck -->|Yes| AcquireLock
    MemoryCheck -->|No| ReturnDiscarded
    
    ReturnDiscarded --> CheckResults
    
    PopResult --> StrictCheck
    
    StrictCheck -->|Yes| DistanceCheck
    StrictCheck -->|No| ReturnTuple
    
    DistanceCheck -->|Yes| ReturnTuple
    DistanceCheck -->|No| CheckResults
    
    ReturnTuple --> EndCheck
    
    EndCheck -->|Yes| GetTuple
    EndCheck -->|No| EndScan
```

**Sources:** [src/hnswscan.c:187-329](), [src/hnswscan.c:23-54](), [src/hnswscan.c:164-182]()

---

## Search Algorithm Implementation

### Algorithm 5: Entry Point Descent

The `GetScanItems()` function implements Algorithm 5 from the HNSW paper, which finds the entry point at each layer and descends to layer 0:

```mermaid
graph TB
    Start["GetScanItems(scan, value)"]
    
    GetMeta["HnswGetMetaPageInfo()<br/>Read m and entryPoint<br/>from metapage"]
    
    EntryNull{"entryPoint<br/>== NULL?"}
    
    ReturnEmpty["Return NIL<br/>(empty index)"]
    
    CreateEntry["HnswEntryCandidate()<br/>Create initial candidate<br/>with entry point"]
    
    LoopLayers["For lc = entryLevel<br/>down to 1"]
    
    SearchUpper["HnswSearchLayer(base, q, ep, 1, lc, ...)<br/>Search with ef=1 at layer lc<br/>Find single nearest neighbor"]
    
    UpdateEp["ep = w<br/>Use result as entry<br/>for next layer"]
    
    SearchGround["HnswSearchLayer(base, q, ep,<br/>hnsw_ef_search, 0, ...)<br/>Search layer 0 with ef_search<br/>Return top candidates"]
    
    ReturnResults["Return candidate list w"]
    
    Start --> GetMeta
    GetMeta --> EntryNull
    
    EntryNull -->|Yes| ReturnEmpty
    EntryNull -->|No| CreateEntry
    
    CreateEntry --> LoopLayers
    LoopLayers --> SearchUpper
    SearchUpper --> UpdateEp
    UpdateEp --> LoopLayers
    
    LoopLayers -->|lc = 0| SearchGround
    SearchGround --> ReturnResults
```

**Sources:** [src/hnswscan.c:23-54]()

### Algorithm 2: Layer Search

The `HnswSearchLayer()` function implements the core greedy search algorithm:

```mermaid
graph TB
    Start["HnswSearchLayer(base, q, ep, ef, lc, ...)"]
    
    InitHeaps["Initialize:<br/>C = pairingheap (nearest candidates)<br/>W = pairingheap (furthest candidates)<br/>v = visited hash<br/>wlen = 0"]
    
    AddEntry["Add entry points to:<br/>- visited hash v<br/>- candidate heap C<br/>- result heap W<br/>wlen += CountElement()"]
    
    LoopCheck{"C is empty?"}
    
    ReturnW["Build result list w<br/>from heap W<br/>Return w"]
    
    RemoveC["c = pairingheap_remove_first(C)<br/>Get nearest candidate"]
    
    GetF["f = pairingheap_first(W)<br/>Get furthest result"]
    
    DistCheck{"c.distance ><br/>f.distance?"}
    
    LoadNeighbors["Load neighbors of c:<br/>In-memory: HnswLoadUnvisitedFromMemory()<br/>On-disk: HnswLoadUnvisitedFromDisk()"]
    
    NeighborLoop["For each unvisited<br/>neighbor e"]
    
    CalcDist["Calculate distance:<br/>eDistance = GetElementDistance()<br/>or HnswLoadElementImpl()"]
    
    DistCompare{"eDistance &lt; f.distance<br/>OR wlen &lt; ef?"}
    
    AddToHeaps["Add e to C and W heaps<br/>wlen += CountElement()<br/>If wlen > ef, remove furthest"]
    
    AddDiscarded["If discarded != NULL:<br/>Add e to discarded heap"]
    
    Start --> InitHeaps
    InitHeaps --> AddEntry
    AddEntry --> LoopCheck
    
    LoopCheck -->|Yes| ReturnW
    LoopCheck -->|No| RemoveC
    
    RemoveC --> GetF
    GetF --> DistCheck
    
    DistCheck -->|Yes| LoopCheck
    DistCheck -->|No| LoadNeighbors
    
    LoadNeighbors --> NeighborLoop
    NeighborLoop --> CalcDist
    CalcDist --> DistCompare
    
    DistCompare -->|Yes| AddToHeaps
    DistCompare -->|No| AddDiscarded
    
    AddToHeaps --> NeighborLoop
    AddDiscarded --> NeighborLoop
    
    NeighborLoop -->|Done| LoopCheck
```

**Sources:** [src/hnswutils.c:819-982]()

### Key Search Functions

| Function | Purpose | Key Details |
|----------|---------|-------------|
| `HnswSearchLayer()` | Core greedy search at a layer | Uses two heaps: C (candidates) and W (results) |
| `HnswLoadElement()` | Load element and compute distance | [src/hnswutils.c:573-577]() |
| `HnswLoadNeighborTids()` | Load neighbor TIDs from disk | Validates version to detect concurrent updates |
| `InitVisited()` | Initialize visited hash table | Uses TID hash for disk, pointer/offset for memory |
| `AddToVisited()` | Mark element as visited | Prevents revisiting during search |

**Sources:** [src/hnswutils.c:819-982](), [src/hnswutils.c:756-786](), [src/hnswutils.c:668-677]()

---

## Graph Traversal Process

### Visited Tracking

The algorithm maintains a hash table to track visited nodes and prevent cycles:

```c
typedef union {
    struct pointerhash_hash *pointers;  // In-memory builds
    struct offsethash_hash *offsets;    // In-memory with shared memory
    struct tidhash_hash *tids;          // On-disk queries
} visited_hash;
```

The appropriate hash type is selected based on whether the index is in memory or on disk:

- **On-disk queries:** Uses `tidhash` with `ItemPointerData` keys [src/hnswutils.c:686-691]()
- **In-memory with shared memory:** Uses `offsethash` with offset keys [src/hnswutils.c:693-698]()
- **In-memory with regular pointers:** Uses `pointerhash` with pointer keys [src/hnswutils.c:699-704]()

**Sources:** [src/hnsw.h:358-363](), [src/hnswutils.c:668-705]()

### Neighbor Loading

```mermaid
graph LR
    subgraph "In-Memory Loading"
        MemStart["HnswLoadUnvisitedFromMemory()"]
        GetNeighbors["Get neighborhood array<br/>at layer lc"]
        LockShared["LWLockAcquire(element->lock, LW_SHARED)"]
        CopyLocal["memcpy() to local<br/>neighborhood buffer"]
        UnlockShared["LWLockRelease()"]
        CheckVisited["For each neighbor:<br/>Check if in visited hash"]
        AddUnvisited["Add unvisited to<br/>unvisited array"]
        
        MemStart --> GetNeighbors
        GetNeighbors --> LockShared
        LockShared --> CopyLocal
        CopyLocal --> UnlockShared
        UnlockShared --> CheckVisited
        CheckVisited --> AddUnvisited
    end
    
    subgraph "On-Disk Loading"
        DiskStart["HnswLoadUnvisitedFromDisk()"]
        LoadTids["HnswLoadNeighborTids()<br/>Read neighbor tuple<br/>from disk"]
        ValidateVersion["Check version matches<br/>element->version"]
        CopyTids["memcpy() TIDs to<br/>indextids array"]
        ProcessTids["For each TID:<br/>Check if in visited hash"]
        AddTids["Add unvisited TIDs<br/>to unvisited array"]
        
        DiskStart --> LoadTids
        LoadTids --> ValidateVersion
        ValidateVersion --> CopyTids
        CopyTids --> ProcessTids
        ProcessTids --> AddTids
    end
```

**Sources:** [src/hnswutils.c:728-751](), [src/hnswutils.c:791-814]()

### Distance Calculation

Distance is computed using the distance function specified by the operator class:

```c
static inline double
HnswGetDistance(Datum a, Datum b, HnswSupport *support)
{
    return DatumGetFloat8(FunctionCall2Coll(support->procinfo, 
                                            support->collation, a, b));
}
```

The `HnswSupport` structure holds the distance function and optional normalization function:

```c
typedef struct HnswSupport {
    FmgrInfo *procinfo;        // Distance function
    FmgrInfo *normprocinfo;    // Normalization function (optional)
    Oid collation;             // Collation for function calls
} HnswSupport;
```

**Sources:** [src/hnswutils.c:524-528](), [src/hnsw.h:260-265]()

---

## Iterative Scanning Feature

Iterative scanning, introduced in version 0.8.0, automatically expands the search when filters reduce result counts. This prevents queries with selective filters from returning too few results.

### Iterative Scan Modes

| Mode | Enum Value | Behavior |
|------|------------|----------|
| Off | `HNSW_ITERATIVE_SCAN_OFF` | No iterative scanning (default) |
| Relaxed Order | `HNSW_ITERATIVE_SCAN_RELAXED` | Resume search but don't enforce distance ordering |
| Strict Order | `HNSW_ITERATIVE_SCAN_STRICT` | Resume search and ensure distances are non-decreasing |

**Configuration:**
```sql
SET hnsw.iterative_scan = 'relaxed_order';  -- Enable with relaxed ordering
SET hnsw.iterative_scan = 'strict_order';   -- Enable with strict ordering
SET hnsw.iterative_scan = 'off';            -- Disable (default)
```

**Sources:** [src/hnsw.h:123-128](), [src/hnsw.c:27-32]()

### Iterative Scan Flow

```mermaid
graph TB
    Start["Checking for more results"]
    
    ListEmpty{"w list empty?"}
    
    IterativeOff{"iterative_scan<br/>== OFF?"}
    
    ReturnDone["Return false<br/>(scan complete)"]
    
    DiscardedNull{"discarded<br/>== NULL?"}
    
    LimitCheck{"tuples &gt;= max_scan_tuples<br/>OR<br/>memory &gt; maxMemory?"}
    
    DiscardedEmpty{"discarded heap<br/>empty?"}
    
    ReturnRemaining["Pop tuple from<br/>discarded heap<br/>Add to w list"]
    
    AcquireLock["LockPage(HNSW_SCAN_LOCK, ShareLock)"]
    
    ResumeScan["ResumeScanItems()<br/>Get next batch from discarded<br/>Call HnswSearchLayer()"]
    
    ReleaseLock["UnlockPage(HNSW_SCAN_LOCK)"]
    
    CheckW{"w list has<br/>results?"}
    
    ProcessTuple["Pop result from w list<br/>Check heaptidsLength"]
    
    StrictMode{"strict_order<br/>mode?"}
    
    DistCheck{"distance &gt;=<br/>previousDistance?"}
    
    UpdateDist["previousDistance = distance"]
    
    ReturnTuple["Return tuple"]
    
    Start --> ListEmpty
    
    ListEmpty -->|Yes| IterativeOff
    ListEmpty -->|No| ProcessTuple
    
    IterativeOff -->|Yes| ReturnDone
    IterativeOff -->|No| DiscardedNull
    
    DiscardedNull -->|Yes| ReturnDone
    DiscardedNull -->|No| LimitCheck
    
    LimitCheck -->|Yes| DiscardedEmpty
    LimitCheck -->|No| AcquireLock
    
    DiscardedEmpty -->|Yes| ReturnDone
    DiscardedEmpty -->|No| ReturnRemaining
    
    ReturnRemaining --> ListEmpty
    
    AcquireLock --> ResumeScan
    ResumeScan --> ReleaseLock
    ReleaseLock --> CheckW
    
    CheckW -->|Yes| ListEmpty
    CheckW -->|No| ReturnDone
    
    ProcessTuple --> StrictMode
    
    StrictMode -->|Yes| DistCheck
    StrictMode -->|No| ReturnTuple
    
    DistCheck -->|Yes| UpdateDist
    DistCheck -->|No| ListEmpty
    
    UpdateDist --> ReturnTuple
```

**Sources:** [src/hnswscan.c:240-289](), [src/hnswscan.c:59-85]()

### Memory Management for Iterative Scans

Memory usage is controlled by two parameters:

```c
// Configuration parameters
hnsw_max_scan_tuples = 20000;           // Max tuples to visit
hnsw_scan_mem_multiplier = 1.0;         // Multiplier for work_mem

// Calculated limit
maxMemory = (double) work_mem * hnsw_scan_mem_multiplier * 1024.0 + 256;
```

The scan stops expanding when either limit is reached and returns remaining tuples from the discarded heap.

**Sources:** [src/hnsw.h:36-37](), [src/hnswscan.c:143-154](), [src/hnswscan.c:257-258]()

---

## Query Locking Strategy

HNSW queries use page-level locks to coordinate with vacuum operations:

```mermaid
graph LR
    subgraph "Query Scan"
        Q1["LockPage(HNSW_SCAN_LOCK, ShareLock)"]
        Q2["GetScanItems() / ResumeScanItems()"]
        Q3["UnlockPage(HNSW_SCAN_LOCK)"]
        Q4["Process results"]
        
        Q1 --> Q2
        Q2 --> Q3
        Q3 --> Q4
    end
    
    subgraph "Vacuum Operation"
        V1["Wait for in-flight inserts"]
        V2["RemoveHeapTids()"]
        V3["RepairGraph()"]
        V4["LockPage(HNSW_SCAN_LOCK, ExclusiveLock)"]
        V5["MarkDeleted()"]
        V6["UnlockPage(HNSW_SCAN_LOCK)"]
        
        V1 --> V2
        V2 --> V3
        V3 --> V4
        V4 --> V5
        V5 --> V6
    end
    
    Q2 -.blocks.- V4
    V4 -.blocks.- Q1
```

**Purpose:** The shared lock prevents vacuum from marking tuples as deleted while they're being scanned. This ensures that tuples loaded into memory remain valid throughout the iteration.

**Sources:** [src/hnswscan.c:226-231](), [src/hnswscan.c:276-280](), [src/hnswvacuum.c:463-464]()

---

## Distance Normalization

For operator classes that require normalization (e.g., cosine distance), the query vector is normalized before searching:

```c
static Datum
GetScanValue(IndexScanDesc scan)
{
    HnswScanOpaque so = (HnswScanOpaque) scan->opaque;
    Datum value;

    if (scan->orderByData->sk_flags & SK_ISNULL)
        value = PointerGetDatum(NULL);
    else
    {
        value = scan->orderByData->sk_argument;

        /* Normalize if needed */
        if (so->support.normprocinfo != NULL)
            value = HnswNormValue(so->typeInfo, so->support.collation, value);
    }

    return value;
}
```

**Normalization Functions:**
- `l2_normalize` for cosine distance operator class
- `halfvec_l2_normalize` for halfvec cosine distance
- `sparsevec_l2_normalize` for sparsevec cosine distance

**Sources:** [src/hnswscan.c:90-112](), [src/hnswutils.c:163-167]()

---

## Performance Characteristics

### Configuration Impact

| Parameter | Effect on Query | Default | Range |
|-----------|----------------|---------|-------|
| `hnsw.ef_search` | Higher values increase accuracy but scan more tuples | 40 | 1-1000 |
| `hnsw.iterative_scan` | Enables automatic search expansion | off | off, relaxed_order, strict_order |
| `hnsw.max_scan_tuples` | Limits tuples visited in iterative scan | 20000 | 1-INT_MAX |
| `hnsw.scan_mem_multiplier` | Memory limit for iterative scan | 1.0 | 1.0-1000.0 |

**Sources:** [src/hnsw.c:92-108]()

### Tuple Counting

The algorithm counts tuples visited during the search for monitoring and limiting:

```c
// In HnswSearchLayer
if (tuples != NULL)
    (*tuples) += unvisitedLength;
```

This counter is used to:
1. Enforce `hnsw_max_scan_tuples` limit
2. Monitor query performance
3. Decide when to stop iterative expansion

**Sources:** [src/hnswutils.c:900-901](), [src/hnswscan.c:257]()

---

## Snapshot Requirements

HNSW queries require MVCC-compliant snapshots because the scan cannot maintain buffer pins during result sorting:

```c
/* Requires MVCC-compliant snapshot as not able to maintain a pin */
/* https://www.postgresql.org/docs/current/index-locking.html */
if (!IsMVCCSnapshot(scan->xs_snapshot))
    elog(ERROR, "non-MVCC snapshots are not supported with hnsw");
```

This is enforced during query execution and prevents issues with:
- Dirty reads
- Non-repeatable reads
- Phantom reads during multi-page scans

**Sources:** [src/hnswscan.c:214-217]()

---

## Summary

HNSW query execution follows a hierarchical greedy search algorithm that:

1. **Starts at the entry point** retrieved from the metapage
2. **Descends through layers** using single nearest neighbor search at upper layers
3. **Expands search at layer 0** using ef_search candidates
4. **Tracks visited nodes** to prevent cycles
5. **Optionally iterates** when filters reduce results
6. **Returns tuples** in distance order (with optional strict ordering)

The implementation balances accuracy and performance through configurable parameters and supports both in-memory and on-disk graph structures.

---

# Page: HNSW Configuration Parameters

# HNSW Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This document provides a complete reference for all configuration parameters that control the behavior of HNSW (Hierarchical Navigable Small World) indexes in pgvector. It covers both build-time parameters that are fixed when the index is created and runtime parameters that can be adjusted per-session to tune query performance.

For information about the HNSW algorithm and index structure, see [HNSW Overview and Structure](#5.1.1). For details on the build process, see [Building HNSW Indexes](#5.1.2). For query execution details, see [Querying HNSW Indexes](#5.1.3).

## Parameter Categories

HNSW parameters fall into three categories:

1. **Build-time parameters**: Set during `CREATE INDEX` and cannot be changed afterward
2. **Runtime query parameters**: Set per-session using `SET` commands to tune query behavior
3. **Memory parameters**: PostgreSQL settings that affect index build and query performance

```mermaid
graph TB
    subgraph "Build-Time Parameters"
        M["m<br/>(max connections per layer)"]
        EF_CONST["ef_construction<br/>(build quality)"]
    end
    
    subgraph "Runtime Query Parameters"
        EF_SEARCH["hnsw.ef_search<br/>(search quality)"]
        ITER_SCAN["hnsw.iterative_scan<br/>(scan mode)"]
        MAX_TUPLES["hnsw.max_scan_tuples<br/>(scan limit)"]
        MEM_MULT["hnsw.scan_mem_multiplier<br/>(memory limit)"]
    end
    
    subgraph "Memory Parameters"
        MWM["maintenance_work_mem<br/>(build memory)"]
        WM["work_mem<br/>(query memory)"]
    end
    
    M --> BUILD[Index Build Process]
    EF_CONST --> BUILD
    MWM --> BUILD
    
    BUILD --> INDEX[HNSW Index<br/>Multilayer Graph]
    
    INDEX --> QUERY[Query Execution]
    
    EF_SEARCH --> QUERY
    ITER_SCAN --> QUERY
    MAX_TUPLES --> QUERY
    MEM_MULT --> QUERY
    WM --> QUERY
    
    QUERY --> RESULTS[Query Results]
```

**Diagram: HNSW Parameter Flow and Impact**

Sources: [README.md:255-315](), [test/sql/hnsw_vector.sql:90-117]()

## Build-Time Parameters

Build-time parameters are specified using the `WITH` clause during `CREATE INDEX` and determine the structure and quality of the resulting HNSW graph. These parameters cannot be changed after index creation.

### m (Max Connections Per Layer)

**Parameter**: `m`  
**Type**: Build-time integer option  
**Default**: 16  
**Valid Range**: 2 to 100  
**Effect**: Controls the maximum number of bidirectional connections each vector has in each layer of the HNSW graph

#### Usage

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) WITH (m = 16);
```

#### Description

The `m` parameter determines the maximum degree (number of connections) of nodes in the HNSW graph. This is one of the most important parameters affecting both index quality and size.

**Impact on Index Characteristics**:

| Aspect | Lower m (e.g., 8) | Higher m (e.g., 32) |
|--------|-------------------|---------------------|
| Index Size | Smaller | Larger |
| Build Time | Faster | Slower |
| Query Recall | Lower | Higher |
| Query Speed | Faster | Slower |

**Tradeoff Analysis**: A higher `m` creates a more densely connected graph with more paths between nodes, improving recall at the cost of more memory and slower queries. The default of 16 provides a good balance for most use cases.

Sources: [README.md:259-264](), [test/expected/hnsw_vector.out:150-155]()

### ef_construction (Build Quality)

**Parameter**: `ef_construction`  
**Type**: Build-time integer option  
**Default**: 64  
**Valid Range**: 4 to 1000  
**Constraint**: Must be ≥ 2 × m  
**Effect**: Controls the size of the dynamic candidate list during graph construction

#### Usage

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) WITH (ef_construction = 64);
```

#### Description

The `ef_construction` parameter determines how thoroughly the algorithm searches for the best connections when inserting a new vector into the graph during index build. It represents the size of the dynamic candidate list maintained during construction.

**Impact on Index Build**:

| Aspect | Lower ef_construction (e.g., 32) | Higher ef_construction (e.g., 200) |
|--------|-----------------------------------|-------------------------------------|
| Build Time | Faster | Slower |
| Insert Speed | Faster | Slower |
| Graph Quality | Lower | Higher |
| Final Recall | Lower | Higher |

**Validation Rule**: The system enforces `ef_construction >= 2 * m` to ensure sufficient candidates are considered during construction relative to the number of connections being made.

```sql
-- This will fail validation
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 16, ef_construction = 31);
-- ERROR: ef_construction must be greater than or equal to 2 * m
```

Sources: [README.md:259-266](), [test/expected/hnsw_vector.out:156-163]()

### Build Parameter Validation

```mermaid
graph LR
    subgraph "Parameter Validation Flow"
        INPUT_M["User specifies m"]
        INPUT_EF["User specifies ef_construction"]
        
        CHECK_M_RANGE{"m in [2, 100]?"}
        CHECK_EF_RANGE{"ef_construction<br/>in [4, 1000]?"}
        CHECK_RELATION{"ef_construction<br/>>= 2 * m?"}
        
        ERROR_M["Error: m out of bounds"]
        ERROR_EF["Error: ef_construction<br/>out of bounds"]
        ERROR_REL["Error: ef_construction must<br/>be >= 2 * m"]
        SUCCESS["Index creation proceeds"]
    end
    
    INPUT_M --> CHECK_M_RANGE
    CHECK_M_RANGE -->|No| ERROR_M
    CHECK_M_RANGE -->|Yes| INPUT_EF
    
    INPUT_EF --> CHECK_EF_RANGE
    CHECK_EF_RANGE -->|No| ERROR_EF
    CHECK_EF_RANGE -->|Yes| CHECK_RELATION
    
    CHECK_RELATION -->|No| ERROR_REL
    CHECK_RELATION -->|Yes| SUCCESS
```

**Diagram: Build Parameter Validation Rules**

Sources: [test/expected/hnsw_vector.out:150-163]()

## Runtime Query Parameters

Runtime parameters can be set per-session using PostgreSQL's `SET` command. They control query execution behavior and can be adjusted to balance speed versus recall for different queries.

### hnsw.ef_search (Search Quality)

**Parameter**: `hnsw.ef_search`  
**Type**: Session-level GUC (Grand Unified Configuration) parameter  
**Default**: 40  
**Valid Range**: 1 to 1000  
**Effect**: Controls the size of the dynamic candidate list during search

#### Usage

```sql
-- Set for the entire session
SET hnsw.ef_search = 100;

-- Set for a single query using SET LOCAL in a transaction
BEGIN;
SET LOCAL hnsw.ef_search = 100;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;

-- Check current value
SHOW hnsw.ef_search;
```

#### Description

The `hnsw.ef_search` parameter is the primary tuning knob for the speed-recall tradeoff in HNSW queries. It determines how many candidates the search algorithm considers at each layer before selecting the top-k results.

**Performance Characteristics**:

| ef_search | Typical Recall | Relative Speed | Use Case |
|-----------|----------------|----------------|----------|
| 10 | ~85% | Very Fast | Low-precision applications |
| 40 (default) | ~95% | Fast | General purpose |
| 100 | ~98% | Medium | High-precision needs |
| 200+ | ~99%+ | Slow | Near-exact search |

**Important Notes**:
- Results are limited by `ef_search` even without filters
- With filtering, actual results may be fewer than `LIMIT` if `ef_search` is too low
- Use [iterative scanning](#hnsw.iterative_scan) to automatically expand search when needed

Sources: [README.md:268-285](), [test/expected/hnsw_vector.out:164-173]()

### hnsw.iterative_scan (Iterative Scanning Mode)

**Parameter**: `hnsw.iterative_scan`  
**Type**: Session-level GUC (enum) parameter  
**Default**: `off`  
**Valid Values**: `off`, `strict_order`, `relaxed_order`  
**Added**: Version 0.8.0  
**Effect**: Enables automatic search expansion when queries return too few results

#### Usage

```sql
-- Enable strict ordering (exact distance order)
SET hnsw.iterative_scan = strict_order;

-- Enable relaxed ordering (better recall, approximate order)
SET hnsw.iterative_scan = relaxed_order;

-- Disable iterative scanning
SET hnsw.iterative_scan = off;

-- Check current value
SHOW hnsw.iterative_scan;
```

#### Description

Iterative scanning automatically expands the search space when filtering reduces results below the requested `LIMIT`. This is crucial for queries with `WHERE` clauses that filter out many candidates.

**Mode Comparison**:

| Mode | Ordering Guarantee | Recall | Performance | Use Case |
|------|-------------------|--------|-------------|----------|
| `off` | N/A | May return fewer than LIMIT | Fastest | No filtering or filtering matches many rows |
| `strict_order` | Exact distance order | High | Slower | Require exact ordering, filtering present |
| `relaxed_order` | Approximate order | Highest | Medium | Filtering present, can re-rank results |

**Behavior Details**:

- **off**: Single-pass scan. May return fewer results than `LIMIT` if filtering is aggressive
- **strict_order**: Iteratively expands search until `LIMIT` results found or `max_scan_tuples` reached. Maintains exact distance ordering
- **relaxed_order**: Iteratively expands with discarded candidates heap. Better recall but approximate ordering

**Re-ranking Pattern** (for relaxed_order):

```sql
-- Get candidates with relaxed ordering, then re-rank
WITH relaxed_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    WHERE category_id = 123 
    ORDER BY distance 
    LIMIT 5
) 
SELECT * FROM relaxed_results ORDER BY distance + 0;
```

Sources: [README.md:452-508](), [test/expected/hnsw_vector.out:174-182](), [CHANGELOG.md:11-18]()

### hnsw.max_scan_tuples (Scan Tuple Limit)

**Parameter**: `hnsw.max_scan_tuples`  
**Type**: Session-level GUC (integer) parameter  
**Default**: 20000  
**Valid Range**: 1 to 2147483647 (INT_MAX)  
**Effect**: Limits the maximum number of tuples visited during iterative scans

#### Usage

```sql
-- Increase scan limit for better recall
SET hnsw.max_scan_tuples = 50000;

-- Check current value
SHOW hnsw.max_scan_tuples;
```

#### Description

When iterative scanning is enabled, `hnsw.max_scan_tuples` prevents unbounded index scanning by limiting how many tuples the algorithm will visit. This is an approximate limit and does not affect the initial scan.

**Important Notes**:
- Only applies when `hnsw.iterative_scan` is enabled (not `off`)
- The count is approximate due to implementation details
- Does not limit the initial scan performed with `ef_search`
- If recall is still low after increasing this, try increasing `hnsw.scan_mem_multiplier` instead

**Typical Settings**:

| Dataset Size | Recommended max_scan_tuples | Reasoning |
|--------------|---------------------------|-----------|
| < 100K rows | 20000 (default) | Sufficient for most filtering |
| 100K - 1M rows | 50000 | More aggressive filtering |
| > 1M rows | 100000+ | Heavy filtering scenarios |

Sources: [README.md:516-530](), [test/expected/hnsw_vector.out:183-190]()

### hnsw.scan_mem_multiplier (Memory Multiplier)

**Parameter**: `hnsw.scan_mem_multiplier`  
**Type**: Session-level GUC (integer) parameter  
**Default**: 1  
**Valid Range**: 1 to 1000  
**Effect**: Controls memory available for iterative scans as a multiple of `work_mem`

#### Usage

```sql
-- Allow more memory for iterative scans
SET hnsw.scan_mem_multiplier = 2;

-- Check current value
SHOW hnsw.scan_mem_multiplier;
```

#### Description

During iterative scanning, the algorithm maintains a heap of discarded candidates for potential re-examination. The `scan_mem_multiplier` parameter determines the total memory budget for this heap as a multiple of the `work_mem` PostgreSQL setting.

**Memory Calculation**:
```
Total scan memory = work_mem × hnsw.scan_mem_multiplier
```

**When to Increase**:
- Increasing `hnsw.max_scan_tuples` doesn't improve recall
- Working with high-dimensional vectors (more memory needed per tuple)
- Complex filtering that discards many candidates

**Example Configuration**:
```sql
-- If work_mem = 4MB and scan_mem_multiplier = 2
-- Total memory for iterative scan = 8MB
SET work_mem = '4MB';
SET hnsw.scan_mem_multiplier = 2;
```

Sources: [README.md:524-530](), [test/expected/hnsw_vector.out:191-200]()

## Memory Configuration

### maintenance_work_mem (Build Memory)

**Parameter**: `maintenance_work_mem`  
**Type**: PostgreSQL server configuration parameter  
**Scope**: Global, session, or transaction level  
**Default**: Varies by PostgreSQL installation (typically 64MB)  
**Effect**: Controls memory available for index build operations

#### Usage

```sql
-- Set for the session before building index
SET maintenance_work_mem = '8GB';
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- Or set at transaction level
BEGIN;
SET LOCAL maintenance_work_mem = '8GB';
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);
COMMIT;
```

#### Description

HNSW index builds are significantly faster when the entire graph fits into `maintenance_work_mem`. When the graph exceeds this limit, the build switches from in-memory to on-disk construction, which is substantially slower.

**Build Performance Impact**:

```mermaid
graph TB
    START["Start Index Build"]
    PHASE1["Phase 1: In-Memory Build<br/>(maintenance_work_mem)"]
    CHECK{"Graph size <<br/>maintenance_work_mem?"}
    CONTINUE_MEM["Continue in-memory<br/>(Fast)"]
    SWITCH["Switch to Phase 2:<br/>On-Disk Build<br/>(Slow)"]
    NOTICE["NOTICE: hnsw graph no<br/>longer fits into maintenance_work_mem<br/>after N tuples"]
    
    START --> PHASE1
    PHASE1 --> CHECK
    CHECK -->|Yes| CONTINUE_MEM
    CHECK -->|No| SWITCH
    SWITCH --> NOTICE
    CONTINUE_MEM --> CHECK
```

**Diagram: HNSW Build Memory Phases**

**Notice Message**:
```
NOTICE:  hnsw graph no longer fits into maintenance_work_mem after 100000 tuples
DETAIL:  Building will take significantly more time.
HINT:  Increase maintenance_work_mem to speed up builds.
```

**Sizing Guidelines**:

For a rough estimate of memory needed:
```
Graph memory ≈ rows × (dimensions × 4 + 8) × (m/2 + 1)
```

Where:
- `rows`: Number of vectors
- `dimensions`: Vector dimensionality
- `m`: The `m` parameter from index creation
- Factor `(m/2 + 1)`: Average number of connections across layers

**Example Calculations**:

| Rows | Dimensions | m | Estimated Memory | Recommended maintenance_work_mem |
|------|------------|---|------------------|----------------------------------|
| 100K | 384 | 16 | ~1.5 GB | 2 GB |
| 1M | 768 | 16 | ~16 GB | 20 GB |
| 10M | 1536 | 16 | ~320 GB | Not feasible (use on-disk) |

**Important Warnings**:
- Do not set `maintenance_work_mem` so high that it exhausts server memory
- Leave headroom for parallel workers (each uses `maintenance_work_mem`)
- Consider total memory = `maintenance_work_mem × (max_parallel_maintenance_workers + 1)`

Sources: [README.md:287-315]()

## Parameter Validation Rules

```mermaid
graph TB
    subgraph "Build Parameters"
        M_INPUT["m parameter"]
        EF_INPUT["ef_construction parameter"]
    end
    
    subgraph "Validation Rules"
        M_RANGE["2 <= m <= 100"]
        EF_RANGE["4 <= ef_construction <= 1000"]
        RELATION["ef_construction >= 2 * m"]
    end
    
    subgraph "Runtime Parameters"
        EF_SEARCH_INPUT["hnsw.ef_search"]
        ITER_INPUT["hnsw.iterative_scan"]
        TUPLES_INPUT["hnsw.max_scan_tuples"]
        MEM_INPUT["hnsw.scan_mem_multiplier"]
    end
    
    subgraph "Runtime Validation"
        EF_SEARCH_RANGE["1 <= ef_search <= 1000"]
        ITER_ENUM["Must be: off, strict_order,<br/>or relaxed_order"]
        TUPLES_RANGE["1 <= max_scan_tuples <= INT_MAX"]
        MEM_RANGE["1 <= scan_mem_multiplier <= 1000"]
    end
    
    M_INPUT --> M_RANGE
    EF_INPUT --> EF_RANGE
    M_INPUT --> RELATION
    EF_INPUT --> RELATION
    
    EF_SEARCH_INPUT --> EF_SEARCH_RANGE
    ITER_INPUT --> ITER_ENUM
    TUPLES_INPUT --> TUPLES_RANGE
    MEM_INPUT --> MEM_RANGE
```

**Diagram: Complete Parameter Validation Map**

### Validation Error Examples

**Build-Time Errors**:

```sql
-- m too low
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (m = 1);
-- ERROR: value 1 out of bounds for option "m"
-- DETAIL: Valid values are between "2" and "100".

-- m too high
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (m = 101);
-- ERROR: value 101 out of bounds for option "m"

-- ef_construction too low
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (ef_construction = 3);
-- ERROR: value 3 out of bounds for option "ef_construction"
-- DETAIL: Valid values are between "4" and "1000".

-- Violates relation constraint
CREATE INDEX ON t USING hnsw (val vector_l2_ops) WITH (m = 16, ef_construction = 31);
-- ERROR: ef_construction must be greater than or equal to 2 * m
```

**Runtime Errors**:

```sql
-- ef_search out of range
SET hnsw.ef_search = 0;
-- ERROR: 0 is outside the valid range for parameter "hnsw.ef_search" (1 .. 1000)

SET hnsw.ef_search = 1001;
-- ERROR: 1001 is outside the valid range for parameter "hnsw.ef_search" (1 .. 1000)

-- Invalid iterative_scan value
SET hnsw.iterative_scan = on;
-- ERROR: invalid value for parameter "hnsw.iterative_scan": "on"
-- HINT: Available values: off, relaxed_order, strict_order.

-- max_scan_tuples out of range
SET hnsw.max_scan_tuples = 0;
-- ERROR: 0 is outside the valid range for parameter "hnsw.max_scan_tuples" (1 .. 2147483647)

-- scan_mem_multiplier out of range
SET hnsw.scan_mem_multiplier = 0;
-- ERROR: 0 is outside the valid range for parameter "hnsw.scan_mem_multiplier" (1 .. 1000)
```

Sources: [test/expected/hnsw_vector.out:148-201](), [test/sql/hnsw_vector.sql:90-117]()

## Parameter Interaction and Best Practices

### Build vs. Query Parameter Relationship

```mermaid
graph LR
    subgraph "Index Creation"
        M_PARAM["m = 16"]
        EF_CONST["ef_construction = 64"]
    end
    
    subgraph "Index Structure"
        CONNECTIONS["Max connections<br/>per layer: 16"]
        QUALITY["Graph quality:<br/>determined by ef_construction"]
    end
    
    subgraph "Query Time"
        EF_SEARCH["hnsw.ef_search = 40"]
        ITER["hnsw.iterative_scan"]
    end
    
    subgraph "Query Results"
        RECALL["Recall Quality"]
        SPEED["Query Speed"]
    end
    
    M_PARAM --> CONNECTIONS
    EF_CONST --> QUALITY
    
    CONNECTIONS --> EF_SEARCH
    QUALITY --> RECALL
    
    EF_SEARCH --> RECALL
    EF_SEARCH --> SPEED
    ITER --> RECALL
```

**Diagram: Parameter Flow from Build to Query**

### Recommended Parameter Combinations

**Small Dataset (< 100K vectors)**:
```sql
-- Build: Fast build, good quality
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 16, ef_construction = 64);

-- Query: Default settings usually sufficient
SET hnsw.ef_search = 40;
SET hnsw.iterative_scan = strict_order;  -- If filtering is present
```

**Medium Dataset (100K - 1M vectors)**:
```sql
-- Build: Balanced for quality and build time
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 16, ef_construction = 128);

-- Query: Increase for better recall
SET hnsw.ef_search = 100;
SET hnsw.iterative_scan = relaxed_order;  -- If filtering is present
SET hnsw.max_scan_tuples = 50000;
```

**Large Dataset (> 1M vectors)**:
```sql
-- Build: Higher parameters for maintaining quality
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 24, ef_construction = 200);

-- Query: Aggressive settings for recall
SET hnsw.ef_search = 200;
SET hnsw.iterative_scan = relaxed_order;
SET hnsw.max_scan_tuples = 100000;
SET hnsw.scan_mem_multiplier = 2;
```

**High-Dimensional Vectors (> 1000 dimensions)**:
```sql
-- Build: Higher m for more connections
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WITH (m = 32, ef_construction = 256);

-- Query: Higher memory budget
SET hnsw.ef_search = 150;
SET hnsw.scan_mem_multiplier = 4;
```

### Tuning Workflow

```mermaid
graph TB
    START["Query performance issue"]
    CHECK_RECALL{"Low recall?"}
    CHECK_SPEED{"Too slow?"}
    
    INCREASE_EF["Increase hnsw.ef_search"]
    ENABLE_ITER["Enable iterative_scan"]
    INCREASE_TUPLES["Increase max_scan_tuples"]
    INCREASE_MEM["Increase scan_mem_multiplier"]
    
    DECREASE_EF["Decrease hnsw.ef_search"]
    REBUILD{"Can rebuild index?"}
    LOWER_M["Rebuild with lower m"]
    OPTIMIZE_FILTER["Optimize filter with<br/>B-tree index or partitioning"]
    
    START --> CHECK_RECALL
    CHECK_RECALL -->|Yes| INCREASE_EF
    INCREASE_EF --> ENABLE_ITER
    ENABLE_ITER --> INCREASE_TUPLES
    INCREASE_TUPLES --> INCREASE_MEM
    
    CHECK_RECALL -->|No| CHECK_SPEED
    CHECK_SPEED -->|Yes| DECREASE_EF
    DECREASE_EF --> REBUILD
    REBUILD -->|Yes| LOWER_M
    REBUILD -->|No| OPTIMIZE_FILTER
```

**Diagram: Parameter Tuning Decision Tree**

Sources: [README.md:255-315](), [README.md:420-540]()

## Summary Table

### Complete Parameter Reference

| Parameter | Type | Default | Range/Values | Effect | Can Change After Build? |
|-----------|------|---------|--------------|--------|-------------------------|
| `m` | Build option | 16 | 2-100 | Max connections per layer | No |
| `ef_construction` | Build option | 64 | 4-1000 (≥2×m) | Build search quality | No |
| `hnsw.ef_search` | GUC | 40 | 1-1000 | Query search quality | Yes (per session) |
| `hnsw.iterative_scan` | GUC | off | off, strict_order, relaxed_order | Automatic search expansion | Yes (per session) |
| `hnsw.max_scan_tuples` | GUC | 20000 | 1-2147483647 | Iterative scan limit | Yes (per session) |
| `hnsw.scan_mem_multiplier` | GUC | 1 | 1-1000 | Iterative scan memory | Yes (per session) |
| `maintenance_work_mem` | PG config | 64MB | System-dependent | Index build memory | Yes (per session) |

Sources: [README.md:255-315](), [test/expected/hnsw_vector.out:148-201]()

---

# Page: IVFFlat Index

# IVFFlat Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)

</details>



## Purpose and Scope

This document describes the IVFFlat (Inverted File with Flat compression) approximate nearest neighbor index implementation in pgvector. IVFFlat uses k-means clustering to partition the vector space into lists, enabling fast approximate similarity search by probing only the lists closest to a query vector.

For information about the HNSW index method, see [HNSW Index](#5.1). For detailed index structure implementations, see [IVFFlat Overview and Structure](#5.2.1). For the build process, see [Building IVFFlat Indexes](#5.2.2). For query execution, see [Querying IVFFlat Indexes](#5.2.3). For tuning parameters, see [IVFFlat Configuration Parameters](#5.2.4).

## Overview

IVFFlat is one of two approximate nearest neighbor (ANN) index methods provided by pgvector. It divides the vector space into a configurable number of partitions (called "lists") using k-means clustering. Each list has a centroid (center vector), and vectors are assigned to the list with the nearest centroid. During query execution, the index probes only the `k` lists with centroids closest to the query vector, significantly reducing the search space compared to a sequential scan.

### Key Characteristics

| Characteristic | IVFFlat | Notes |
|---|---|---|
| **Build Speed** | Fast | Faster than HNSW |
| **Memory Usage** | Low | Lower than HNSW |
| **Query Performance** | Good | Lower recall than HNSW at same speed |
| **Build Dependencies** | Requires data | Must have data before building |
| **Parallel Build** | Supported | Uses shared memory coordination |

Sources: [README.md:330-373](), [src/ivfflat.h:32-52]()

### Supported Vector Types

```mermaid
graph LR
    IVFFlat["IVFFlat Index"]
    
    Vector["vector<br/>up to 2000 dims"]
    Halfvec["halfvec<br/>up to 4000 dims"]
    Bit["bit<br/>up to 64000 dims"]
    
    Vector --> IVFFlat
    Halfvec --> IVFFlat
    Bit --> IVFFlat
    
    SparsevecNo["sparsevec<br/>NOT SUPPORTED"]
    
    style SparsevecNo fill:#f0f0f0
```

Sources: [README.md:368-373](), [src/ivfflat.h:32]()

### Supported Distance Metrics

IVFFlat supports a subset of the distance metrics available in pgvector:

| Operator | Distance Metric | Operator Class | Supported |
|---|---|---|---|
| `<->` | L2 (Euclidean) | vector_l2_ops, halfvec_l2_ops, bit_hamming_ops | ✓ |
| `<#>` | Inner Product | vector_ip_ops, halfvec_ip_ops | ✓ |
| `<=>` | Cosine | vector_cosine_ops, halfvec_cosine_ops | ✓ |
| `<~>` | Hamming | bit_hamming_ops | ✓ |
| `<+>` | L1 (Manhattan) | - | ✗ |
| `<%>` | Jaccard | - | ✗ |

Sources: [README.md:342-366](), [src/ivfflat.h:34-39]()

## Index Structure

### Physical Storage Layout

```mermaid
graph TB
    subgraph "IVFFlat Index Pages"
        Meta["Metapage<br/>(Block 0)<br/>IvfflatMetaPageData"]
        
        ListPages["List Pages<br/>(Block 1+)<br/>IvfflatListData[]"]
        
        DataPages1["Data Pages<br/>List 0<br/>IndexTuples"]
        DataPages2["Data Pages<br/>List 1<br/>IndexTuples"]
        DataPagesN["Data Pages<br/>List N-1<br/>IndexTuples"]
    end
    
    Meta --> ListPages
    ListPages --> DataPages1
    ListPages --> DataPages2
    ListPages --> DataPagesN
    
    Meta -.-> |"magicNumber: 0x14FF1A7<br/>version: 1<br/>dimensions<br/>lists"| MetaData["Metadata"]
    
    ListPages -.-> |"center: Vector<br/>startPage<br/>insertPage"| ListData["List Info"]
    
    DataPages1 -.-> |"IndexTuple[]<br/>sorted by list"| TupleData["Vector Tuples"]
```

Sources: [src/ivfflat.h:230-256](), [src/ivfbuild.c:458-530]()

### Core Data Structures

#### IvfflatMetaPageData

The metapage is stored at block 0 and contains global index metadata:

```c
typedef struct IvfflatMetaPageData
{
    uint32 magicNumber;   // IVFFLAT_MAGIC_NUMBER (0x14FF1A7)
    uint32 version;       // IVFFLAT_VERSION (1)
    uint16 dimensions;    // Vector dimensionality
    uint16 lists;         // Number of lists (clusters)
} IvfflatMetaPageData;
```

Sources: [src/ivfflat.h:230-236]()

#### IvfflatListData

Each list stores its centroid and page pointers:

```c
typedef struct IvfflatListData
{
    BlockNumber startPage;   // First page of this list's tuples
    BlockNumber insertPage;  // Current insertion page for this list
    Vector center;           // Centroid vector for this list
} IvfflatListData;
```

The `center` field stores the actual centroid vector computed during k-means clustering. The `startPage` and `insertPage` track the linked list of data pages containing vectors assigned to this list.

Sources: [src/ivfflat.h:249-254]()

#### IvfflatPageOpaqueData

Each page has an opaque section for linking:

```c
typedef struct IvfflatPageOpaqueData
{
    BlockNumber nextblkno;  // Next page in the linked list
    uint16 unused;
    uint16 page_id;         // IVFFLAT_PAGE_ID (0xFF84)
} IvfflatPageOpaqueData;
```

Sources: [src/ivfflat.h:240-245]()

### Memory Layout

| Page Type | Location | Contents |
|---|---|---|
| Metapage | Block 0 | `IvfflatMetaPageData` |
| List Pages | Block 1+ | Array of `IvfflatListData` structures |
| Data Pages | Variable | `IndexTuple` entries, linked via `nextblkno` |

Sources: [src/ivfflat.h:45-47](), [src/ivfbuild.c:458-530]()

## Build Process

### Build Phase Overview

```mermaid
graph TB
    Start["Index Build Start"]
    
    Sample["Phase 1: Sampling<br/>SampleRows()<br/>Target: lists × 50 samples"]
    
    Kmeans["Phase 2: K-Means<br/>ComputeCenters()<br/>ElkanKmeans()"]
    
    Assign["Phase 3: Assign Tuples<br/>BuildCallback()<br/>AddTupleToSort()"]
    
    Sort["Tuplesort<br/>Sort by list number"]
    
    Load["Phase 4: Load Pages<br/>CreateMetaPage()<br/>CreateListPages()<br/>InsertTuples()"]
    
    End["Index Build Complete"]
    
    Start --> Sample
    Sample --> Kmeans
    Kmeans --> Assign
    Assign --> Sort
    Sort --> Load
    Load --> End
    
    Sample -.-> |"reservoir sampling<br/>BlockSampler"| SampleImpl["ivfbuild.c:130-148"]
    Kmeans -.-> |"Elkan's algorithm<br/>k-means++"| KmeansImpl["ivfkmeans.c:260-495"]
    Assign -.-> |"find closest center<br/>create virtual tuple"| AssignImpl["ivfbuild.c:152-236"]
    Load -.-> |"write to disk<br/>organize by list"| LoadImpl["ivfbuild.c:260-323"]
```

Sources: [src/ivfbuild.c:938-1015](), [README.md:411-418]()

### Phase 1: Sampling

The build process begins by sampling vectors from the table to use for k-means clustering. The sampling strategy follows PostgreSQL's ANALYZE logic:

```mermaid
graph LR
    TableScan["Table Scan<br/>table_index_build_range_scan()"]
    
    BlockSampler["BlockSampler<br/>Random blocks"]
    
    Reservoir["Reservoir Sampling<br/>reservoir_get_next_S()"]
    
    Samples["samples: VectorArray<br/>Target: max(lists×50, 10000)"]
    
    TableScan --> BlockSampler
    BlockSampler --> Reservoir
    Reservoir --> Samples
```

Key parameters:
- Target samples: `lists * 50`, minimum 10,000
- Uses reservoir sampling for uniform random selection
- Normalizes samples if needed (for cosine/inner product)

Sources: [src/ivfbuild.c:130-148](), [src/ivfbuild.c:417-454]()

### Phase 2: K-Means Clustering

The core clustering algorithm uses Elkan's k-means with k-means++ initialization:

#### K-Means++ Initialization

```mermaid
graph TB
    Init["Initialize Centers"]
    
    Random["Choose first center<br/>uniformly at random"]
    
    Loop["For each remaining center"]
    
    CalcDist["Calculate distance to<br/>nearest existing center"]
    
    WeightedChoice["Choose new center<br/>with probability ∝ d(x)²"]
    
    Done["Centers initialized"]
    
    Init --> Random
    Random --> Loop
    Loop --> CalcDist
    CalcDist --> WeightedChoice
    WeightedChoice --> Loop
    Loop --> Done
```

Sources: [src/ivfkmeans.c:18-91]()

#### Elkan's Algorithm

Elkan's algorithm optimizes k-means by using the triangle inequality to avoid unnecessary distance calculations:

**Key Data Structures:**

| Array | Size | Purpose |
|---|---|---|
| `lowerBound` | samples × centers | Lower bound on distance to each center |
| `upperBound` | samples | Upper bound on distance to assigned center |
| `s` | centers | Distance to nearest different center |
| `halfcdist` | centers × centers | Half the distance between center pairs |

**Algorithm Steps:**

1. Compute distances between all center pairs
2. For each point, compute `s(c)` = distance to nearest different center
3. Use bounds to skip distance calculations when possible
4. Update centers as mean of assigned points
5. Update all bounds based on center movement
6. Repeat until convergence (max 500 iterations)

Sources: [src/ivfkmeans.c:252-495](), [src/ivfkmeans.c:260-278]()

### Phase 3: Assigning Tuples

After computing centroids, each vector in the table is assigned to its closest list:

```mermaid
graph LR
    Scan["Table Scan<br/>table_index_build_scan()"]
    
    FindClosest["Find Closest Center<br/>Min distance over all lists"]
    
    CreateTuple["Create Virtual Tuple<br/>(list, tid, vector)"]
    
    Tuplesort["tuplesort_puttupleslot()<br/>Sort by list number"]
    
    Scan --> FindClosest
    FindClosest --> CreateTuple
    CreateTuple --> Tuplesort
```

The virtual tuple format:
1. **list** (INT4): List number (0 to lists-1)
2. **tid** (TID): Heap tuple ID
3. **vector**: The actual vector data

Sources: [src/ivfbuild.c:152-211](), [src/ivfbuild.c:372-378]()

### Phase 4: Loading Pages

The final phase creates the physical index structure:

```mermaid
graph TB
    CreateMeta["CreateMetaPage()<br/>Block 0"]
    
    CreateLists["CreateListPages()<br/>Write all IvfflatListData"]
    
    StartSort["tuplesort_performsort()"]
    
    Loop["For each list"]
    
    GetTuples["GetNextTuple()<br/>Read sorted tuples"]
    
    AddPage["PageAddItem()<br/>Add to current page"]
    
    NewPage["IvfflatAppendPage()<br/>if page full"]
    
    UpdateList["IvfflatUpdateList()<br/>Update startPage/insertPage"]
    
    CreateMeta --> CreateLists
    CreateLists --> StartSort
    StartSort --> Loop
    Loop --> GetTuples
    GetTuples --> AddPage
    AddPage --> NewPage
    NewPage --> AddPage
    AddPage --> UpdateList
    UpdateList --> Loop
```

Sources: [src/ivfbuild.c:260-323](), [src/ivfbuild.c:458-530]()

### Parallel Build Support

IVFFlat supports parallel index builds using PostgreSQL's parallel infrastructure:

```mermaid
graph TB
    subgraph "Leader Process"
        Leader["IvfflatBeginParallel()"]
        CreateDSM["Create Shared Memory<br/>IvfflatShared"]
        ShareCenters["Share Centers<br/>via shm_toc"]
        LaunchWorkers["LaunchParallelWorkers()"]
        LeaderWork["IvfflatLeaderParticipateAsWorker()"]
        WaitDone["ParallelHeapScan()<br/>Wait for workers"]
    end
    
    subgraph "Worker Processes"
        Worker["IvfflatParallelBuildMain()"]
        WorkerScan["IvfflatParallelScanAndSort()"]
        WorkerSort["tuplesort_performsort()"]
        SignalDone["Signal completion"]
    end
    
    Leader --> CreateDSM
    CreateDSM --> ShareCenters
    ShareCenters --> LaunchWorkers
    LaunchWorkers --> Worker
    LaunchWorkers --> LeaderWork
    
    Worker --> WorkerScan
    WorkerScan --> WorkerSort
    WorkerSort --> SignalDone
    
    LeaderWork --> WaitDone
    SignalDone --> WaitDone
```

**Shared State (IvfflatShared):**

```c
typedef struct IvfflatShared
{
    Oid heaprelid;
    Oid indexrelid;
    bool isconcurrent;
    int scantuplesortstates;
    ConditionVariable workersdonecv;
    slock_t mutex;
    int nparticipantsdone;
    double reltuples;
    double indtuples;
} IvfflatShared;
```

**Coordination:**
- K-means runs serially in leader before launching workers
- Centers copied to shared memory
- Each worker scans portion of table, assigns tuples to lists
- Tuplesort coordinates merging of sorted output
- Workers signal completion via condition variable

Sources: [src/ivfbuild.c:689-763](), [src/ivfbuild.c:799-936](), [src/ivfflat.h:133-155]()

### Build State Tracking

PostgreSQL's progress reporting provides visibility during build:

| Phase | Subphase Constant | Description |
|---|---|---|
| 1 | `PROGRESS_CREATEIDX_SUBPHASE_INITIALIZE` | Initialization |
| 2 | `PROGRESS_IVFFLAT_PHASE_KMEANS` | K-means clustering |
| 3 | `PROGRESS_IVFFLAT_PHASE_ASSIGN` | Assigning tuples to lists |
| 4 | `PROGRESS_IVFFLAT_PHASE_LOAD` | Loading tuples into index |

Sources: [src/ivfflat.h:55-59](), [README.md:404-418]()

## Query Execution

### Query Flow

```mermaid
graph TB
    Start["Query Start<br/>ivfflatbeginscan()"]
    
    Rescan["ivfflatrescan()<br/>Initialize scan state"]
    
    GetLists["GetScanLists()<br/>Find nearest centroids"]
    
    HeapSort["Build min-heap<br/>of list distances"]
    
    ProbeLoop["For each probe"]
    
    GetItems["GetScanItems()<br/>Scan list pages"]
    
    Tuplesort["tuplesort_puttuplevalue()<br/>Collect & sort results"]
    
    GetTuple["ivfflatgettuple()<br/>Return next result"]
    
    IterCheck["Sufficient results?<br/>or max_probes reached?"]
    
    Done["Query Complete"]
    
    Start --> Rescan
    Rescan --> GetLists
    GetLists --> HeapSort
    HeapSort --> ProbeLoop
    ProbeLoop --> GetItems
    GetItems --> Tuplesort
    Tuplesort --> GetTuple
    GetTuple --> IterCheck
    IterCheck -->|No| ProbeLoop
    IterCheck -->|Yes| Done
```

Sources: [src/ivfscan.c:1-500]() (file not shown but referenced), [README.md:374-391]()

### List Selection

The query begins by finding the lists with centroids closest to the query vector:

1. **Load all list pages** from disk (starting at `IVFFLAT_HEAD_BLKNO`)
2. **Compute distance** from query vector to each centroid
3. **Build min-heap** (`pairingheap`) ordered by distance
4. **Pop `probes` lists** from the heap

Data structure used:
```c
typedef struct IvfflatScanList
{
    pairingheap_node ph_node;    // Heap node
    BlockNumber startPage;        // First data page for this list
    double distance;              // Distance to query vector
} IvfflatScanList;
```

Sources: [src/ivfflat.h:258-263](), [README.md:376-380]()

### List Scanning

For each selected list, scan all data pages and collect matching tuples:

```mermaid
graph LR
    StartPage["startPage from<br/>IvfflatListData"]
    
    ReadPage["Read page<br/>ReadBuffer()"]
    
    ScanTuples["For each IndexTuple<br/>on page"]
    
    CalcDist["Calculate distance<br/>to query vector"]
    
    AddToSort["tuplesort_puttuplevalue()<br/>Add (distance, tid)"]
    
    NextPage["Follow nextblkno<br/>IvfflatPageOpaque"]
    
    StartPage --> ReadPage
    ReadPage --> ScanTuples
    ScanTuples --> CalcDist
    CalcDist --> AddToSort
    AddToSort --> NextPage
    NextPage --> ReadPage
```

Sources: [README.md:376-391]()

### Result Sorting and Retrieval

All scanned tuples are collected into a tuplesort:

1. **tuplesort_puttuplevalue()**: Add each (distance, tid) pair
2. **tuplesort_performsort()**: Sort by distance after scanning
3. **tuplesort_gettupleslot()**: Retrieve results in order

The tuplesort spills to disk if it exceeds `work_mem`.

Sources: [src/ivfflat.h:275-279]()

### Iterative Scanning (0.8.0+)

Starting in version 0.8.0, IVFFlat supports iterative scanning to handle filtered queries:

```mermaid
graph TB
    Initial["Initial scan<br/>probes = ivfflat.probes"]
    
    Check["Check result count"]
    
    Sufficient["Sufficient results?<br/>Meets LIMIT"]
    
    Return["Return results"]
    
    MoreLists["More lists available?<br/>listIndex < maxProbes"]
    
    Probe["Probe next list<br/>listIndex++"]
    
    MaxReached["Reached ivfflat.max_probes"]
    
    Initial --> Check
    Check --> Sufficient
    Sufficient -->|Yes| Return
    Sufficient -->|No| MoreLists
    MoreLists -->|Yes| Probe
    Probe --> Check
    MoreLists -->|No| MaxReached
    MaxReached --> Return
```

**Key Characteristics:**
- Only supports `relaxed_order` mode (not `strict_order` like HNSW)
- Controlled by `ivfflat.iterative_scan` GUC
- Maximum probes limited by `ivfflat.max_probes`
- Helps queries with WHERE clauses that filter results

Sources: [README.md:470-541](), [src/ivfflat.h:92-100]()

## Configuration Parameters

### Build-Time Parameters

#### lists

The number of clusters (lists) to create during index build.

| Property | Value |
|---|---|
| **Parameter** | `WITH (lists = N)` |
| **Default** | 100 |
| **Range** | 1 to 32,768 |
| **When Set** | CREATE INDEX time |
| **Recommendation** | `rows / 1000` for ≤ 1M rows<br/>`sqrt(rows)` for > 1M rows |

**Example:**
```sql
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) 
    WITH (lists = 100);
```

**Impact:**
- **Fewer lists**: Faster build, slower queries, higher recall
- **More lists**: Slower build, faster queries, lower recall (if probes not increased)

Sources: [README.md:336-346](), [src/ivfflat.h:50-52]()

### Query-Time Parameters

#### ivfflat.probes

Number of lists to probe during each query.

| Property | Value |
|---|---|
| **GUC Name** | `ivfflat.probes` |
| **Default** | 1 |
| **Range** | 1 to lists |
| **Scope** | Session, transaction |
| **Recommendation** | `sqrt(lists)` |

**Example:**
```sql
SET ivfflat.probes = 10;

-- Or for a single query
BEGIN;
SET LOCAL ivfflat.probes = 10;
SELECT * FROM items ORDER BY embedding <-> '[1,2,3]' LIMIT 5;
COMMIT;
```

**Impact:**
- **Higher probes**: Better recall, slower queries
- **probes = lists**: Exact search (index not used by planner)

Sources: [README.md:374-391](), [src/ivfflat.h:92]()

#### ivfflat.iterative_scan

Enable iterative scanning for filtered queries (0.8.0+).

| Property | Value |
|---|---|
| **GUC Name** | `ivfflat.iterative_scan` |
| **Default** | off |
| **Options** | `off`, `relaxed_order` |
| **Added** | 0.8.0 |

**Example:**
```sql
SET ivfflat.iterative_scan = relaxed_order;
```

**Behavior:**
- Automatically probes additional lists when filtering reduces results
- Only supports relaxed ordering (results may be slightly out of order)
- Stops at `ivfflat.max_probes` or when sufficient results found

Sources: [README.md:470-487](), [src/ivfflat.h:96-100]()

#### ivfflat.max_probes

Maximum number of lists to probe during iterative scanning.

| Property | Value |
|---|---|
| **GUC Name** | `ivfflat.max_probes` |
| **Default** | (uses probes value if not set) |
| **Range** | probes to lists |
| **Purpose** | Limit iterative scan expansion |

**Example:**
```sql
SET ivfflat.max_probes = 100;
```

Sources: [README.md:534-541](), [src/ivfflat.h:94]()

### Performance Tuning Parameters

#### maintenance_work_mem

Controls memory available during index build.

**Impact:**
- K-means clustering memory allocation
- Determines if build stays in memory
- Does not affect query performance

Sources: [README.md:393-401]()

#### max_parallel_maintenance_workers

Number of parallel workers for index build.

**Example:**
```sql
SET max_parallel_maintenance_workers = 7; -- plus leader
CREATE INDEX CONCURRENTLY ON items USING ivfflat (embedding vector_l2_ops) 
    WITH (lists = 1000);
```

**Impact:**
- Speeds up table scan and tuple assignment phases
- K-means still runs serially
- May need to increase `max_parallel_workers` for many workers

Sources: [README.md:395-401](), [src/ivfbuild.c:944-955]()

#### work_mem

Controls memory for query-time tuplesort.

**Impact:**
- Affects sorting of scanned results
- Higher values reduce disk spilling during queries
- Separate from index build memory

Sources: [src/ivfflat.h:277-279]()

## Type-Specific Support

### Type Information Interface

IVFFlat uses a type information interface to support different vector types:

```c
typedef struct IvfflatTypeInfo
{
    int maxDimensions;                          // Maximum supported dimensions
    Datum (*normalize)(PG_FUNCTION_ARGS);       // Normalization function
    Size (*itemSize)(int dimensions);           // Calculate storage size
    void (*updateCenter)(Pointer v, int dimensions, float *x);  // Set centroid
    void (*sumCenter)(Pointer v, float *x);     // Accumulate for mean
} IvfflatTypeInfo;
```

Sources: [src/ivfflat.h:170-177]()

### Type Implementations

| Type | Max Dimensions | Item Size | Normalize Function | Support Proc |
|---|---|---|---|---|
| `vector` | 2,000 | `4 * dims + 8` | `l2_normalize` | (default) |
| `halfvec` | 4,000 | `2 * dims + 8` | `halfvec_l2_normalize` | `ivfflat_halfvec_support` |
| `bit` | 64,000 | `dims / 8 + 8` | NULL | `ivfflat_bit_support` |

**Vector Implementation:**
```c
static const IvfflatTypeInfo typeInfo = {
    .maxDimensions = IVFFLAT_MAX_DIM,        // 2000
    .normalize = l2_normalize,
    .itemSize = VectorItemSize,
    .updateCenter = VectorUpdateCenter,
    .sumCenter = VectorSumCenter
};
```

**Halfvec Implementation:**
```c
static const IvfflatTypeInfo typeInfo = {
    .maxDimensions = IVFFLAT_MAX_DIM * 2,    // 4000
    .normalize = halfvec_l2_normalize,
    .itemSize = HalfvecItemSize,
    .updateCenter = HalfvecUpdateCenter,
    .sumCenter = HalfvecSumCenter
};
```

**Bit Implementation:**
```c
static const IvfflatTypeInfo typeInfo = {
    .maxDimensions = IVFFLAT_MAX_DIM * 32,   // 64000
    .normalize = NULL,
    .itemSize = BitItemSize,
    .updateCenter = BitUpdateCenter,
    .sumCenter = BitSumCenter
};
```

Sources: [src/ivfutils.c:241-383](), [src/ivfflat.h:170-177]()

### Distance Function Support

IVFFlat uses different distance functions for k-means versus index scanning:

| Support Proc | Purpose | Used In |
|---|---|---|
| `IVFFLAT_DISTANCE_PROC` (1) | Index scan distance | Query execution, tuple assignment |
| `IVFFLAT_NORM_PROC` (2) | Normalization check | Insert, build (cosine/inner product) |
| `IVFFLAT_KMEANS_DISTANCE_PROC` (3) | K-means distance | Clustering algorithm |
| `IVFFLAT_KMEANS_NORM_PROC` (4) | K-means normalization | Spherical k-means |
| `IVFFLAT_TYPE_INFO_PROC` (5) | Type information | Get type-specific functions |

**Key Differences:**
- K-means uses unmodified distances (L2 not squared, angular for inner product/cosine)
- Index scan uses standard operator distances
- Normalization may differ between k-means and scanning

Sources: [src/ivfflat.h:34-39](), [src/ivfbuild.c:360-370]()

## Comparison with HNSW

### Characteristics Comparison

| Characteristic | IVFFlat | HNSW |
|---|---|---|
| **Build Speed** | Fast | Slow |
| **Build Memory** | Low | High |
| **Query Speed-Recall Tradeoff** | Good | Better |
| **Build Data Dependency** | Requires data | No dependency |
| **Insert Performance** | Fast | Slower |
| **Parallel Build** | Supported | Supported |
| **Iterative Scan Modes** | relaxed_order only | strict_order, relaxed_order |

Sources: [README.md:204-206](), [README.md:330-332]()

### When to Use Each Index

```mermaid
graph TB
    Decision{"Choosing Index Type"}
    
    BuildSpeed{"Build speed critical?"}
    Memory{"High memory available?"}
    Recall{"Need best recall?"}
    InsertRate{"High insert rate?"}
    
    Decision --> BuildSpeed
    BuildSpeed -->|Yes| IVF["IVFFlat"]
    BuildSpeed -->|No| Memory
    Memory -->|No| IVF
    Memory -->|Yes| Recall
    Recall -->|Yes| HNSW["HNSW"]
    Recall -->|No| InsertRate
    InsertRate -->|Yes| IVF
    InsertRate -->|No| HNSW
```

**Use IVFFlat when:**
- Index build time is critical
- Memory is limited
- Insert throughput is important
- Good recall is sufficient (not perfect recall needed)

**Use HNSW when:**
- Query recall is most important
- Memory for larger index is available
- Can tolerate slower builds and inserts
- Need strict ordering for filtered queries

Sources: [README.md:204-206](), [README.md:330-332]()

### Support Matrix

| Feature | IVFFlat | HNSW |
|---|---|---|
| vector type | ✓ | ✓ |
| halfvec type | ✓ | ✓ |
| bit type | ✓ | ✓ |
| sparsevec type | ✗ | ✓ |
| L2 distance | ✓ | ✓ |
| Inner product | ✓ | ✓ |
| Cosine distance | ✓ | ✓ |
| L1 distance | ✗ | ✓ |
| Hamming distance | ✓ | ✓ |
| Jaccard distance | ✗ | ✓ |

Sources: [README.md:248-254](), [README.md:368-373]()

---

# Page: IVFFlat Overview and Structure

# IVFFlat Overview and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)

</details>



This document provides a technical overview of the IVFFlat (Inverted File with Flat compression) index access method in pgvector. It covers the algorithm design, data structures, inverted list organization, and k-means clustering implementation.

For information on building IVFFlat indexes, see [Building IVFFlat Indexes](#5.2.2). For query processing details, see [Querying IVFFlat Indexes](#5.2.3). For configuration parameters, see [IVFFlat Configuration Parameters](#5.2.4).

## What is IVFFlat?

IVFFlat is an approximate nearest neighbor (ANN) index that partitions vectors into clusters (called "lists") using k-means clustering. At query time, it searches only the lists whose centroids are closest to the query vector, providing a speed/accuracy tradeoff.

**Key Characteristics:**
- **Faster build times** compared to HNSW - typically 2-10x faster on large datasets
- **Lower memory usage** during build and at runtime
- **Lower recall** at equivalent query speeds compared to HNSW
- **Requires data** at index creation time for k-means clustering (unlike HNSW)
- **Two-level search**: find closest lists, then scan those lists exhaustively

Sources: [README.md:330-348]()

## IVFFlat Algorithm Overview

```mermaid
graph TB
    subgraph "Index Build Process"
        SAMPLE["1. Sample Rows<br/>reservoir_sampling<br/>~50 samples per list"]
        KMEANS["2. K-means Clustering<br/>ElkanKmeans()<br/>Compute centroids"]
        ASSIGN["3. Assign Tuples<br/>AddTupleToSort()<br/>Assign to nearest centroid"]
        LOAD["4. Load Tuples<br/>InsertTuples()<br/>Write sorted tuples to pages"]
    end
    
    subgraph "Query Process"
        FIND["1. Find Closest Lists<br/>GetScanLists()<br/>Compare to centroids"]
        PROBE["2. Probe Lists<br/>GetScanItems()<br/>Exhaustive scan of lists"]
        SORT["3. Sort Results<br/>tuplesort<br/>Order by distance"]
    end
    
    subgraph "Insert Process"
        FINDLIST["FindInsertPage()<br/>Find closest centroid"]
        ADDTUPLE["InsertTuple()<br/>Add to list's pages"]
    end
    
    SAMPLE --> KMEANS
    KMEANS --> ASSIGN
    ASSIGN --> LOAD
    
    FIND --> PROBE
    PROBE --> SORT
    
    FINDLIST --> ADDTUPLE
    
    style KMEANS fill:#f9f9f9
    style PROBE fill:#f9f9f9
```

**IVFFlat Algorithm Flow**

The algorithm operates in three distinct phases: build, query, and insert. Each phase uses different code paths optimized for its specific requirements.

Sources: [src/ivfbuild.c:1-1000](), [src/ivfkmeans.c:1-584](), [README.md:330-419]()

## Core Data Structures

### Metapage Structure

The metapage stores global index metadata and is always located at block 0 (`IVFFLAT_METAPAGE_BLKNO`).

```mermaid
graph LR
    subgraph "IvfflatMetaPageData"
        MAGIC["magicNumber<br/>0x14FF1A7"]
        VERSION["version<br/>IVFFLAT_VERSION (1)"]
        DIM["dimensions<br/>uint16"]
        LISTS["lists<br/>uint16"]
    end
    
    MAGIC --> VERSION
    VERSION --> DIM
    DIM --> LISTS
```

**Metapage Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `magicNumber` | `uint32` | Magic number for validation (`0x14FF1A7`) |
| `version` | `uint32` | Index version (`IVFFLAT_VERSION = 1`) |
| `dimensions` | `uint16` | Number of dimensions in vectors |
| `lists` | `uint16` | Number of inverted lists |

Sources: [src/ivfflat.h:226-234](), [src/ivfbuild.c:448-471]()

### List Metadata Structure

Each inverted list has metadata describing its centroid and page locations.

```mermaid
graph TB
    subgraph "IvfflatListData"
        START["startPage<br/>BlockNumber<br/>First data page"]
        INSERT["insertPage<br/>BlockNumber<br/>Current insert page"]
        CENTER["center<br/>Vector<br/>Cluster centroid"]
    end
    
    START -.->|"points to"| DATAPAGE1["Data Page Chain"]
    INSERT -.->|"points to"| DATAPAGE2["Current insert point"]
    CENTER -.->|"compared with"| QUERY["Query vector"]
```

**List Metadata Components**

The `IvfflatListData` structure contains:
- `startPage`: First page in the chain of data pages for this list
- `insertPage`: Page where new tuples should be inserted (may differ from start during concurrent operations)
- `center`: The centroid vector for this cluster

Sources: [src/ivfflat.h:245-252](), [src/ivfutils.c:188-230]()

### Page Opaque Data

All IVFFlat index pages share a common opaque structure for chaining pages together.

```c
typedef struct IvfflatPageOpaqueData
{
    BlockNumber nextblkno;    // Next page in chain
    uint16      unused;       // Reserved
    uint16      page_id;      // IVFFLAT_PAGE_ID (0xFF84)
} IvfflatPageOpaqueData;
```

The `page_id` field is used to verify that a page belongs to an IVFFlat index. The `nextblkno` field creates linked lists of pages for list metadata and data pages.

Sources: [src/ivfflat.h:236-243]()

## Inverted List Structure

```mermaid
graph TB
    subgraph "Disk Layout"
        META["Block 0<br/>Metapage<br/>IvfflatMetaPageData"]
        
        subgraph "List Metadata Pages"
            LIST_PAGE1["Block 1<br/>List Page<br/>Multiple IvfflatList entries"]
            LIST_PAGE2["Block 2<br/>List Page<br/>(if needed)"]
        end
        
        subgraph "List 0 Data"
            L0_START["Block N<br/>Start Page<br/>Vector tuples"]
            L0_NEXT["Block N+1<br/>Next Page<br/>Vector tuples"]
            L0_INSERT["Block N+M<br/>Insert Page<br/>Vector tuples"]
        end
        
        subgraph "List 1 Data"
            L1_START["Block P<br/>Start Page"]
            L1_DOTS["..."]
        end
    end
    
    META --> LIST_PAGE1
    LIST_PAGE1 -->|"nextblkno"| LIST_PAGE2
    
    LIST_PAGE1 -.->|"list[0].startPage"| L0_START
    LIST_PAGE1 -.->|"list[0].insertPage"| L0_INSERT
    LIST_PAGE1 -.->|"list[1].startPage"| L1_START
    
    L0_START -->|"nextblkno"| L0_NEXT
    L0_NEXT -->|"nextblkno"| L0_INSERT
    
    L1_START -->|"nextblkno"| L1_DOTS
```

**IVFFlat On-Disk Structure**

The index consists of three types of pages:

1. **Metapage** (Block 0): Contains global metadata
2. **List Pages** (Starting at Block 1): Store `IvfflatList` entries with centroids and page pointers
3. **Data Pages**: Store actual index tuples, organized into chains per list

### List Organization

Each inverted list maintains:
- A **centroid vector** representing the cluster center
- A **page chain** containing all vectors assigned to this list
- **Insert tracking** to efficiently add new vectors

When vectors are added to the index, they are assigned to the list with the nearest centroid using the index's distance function.

Sources: [src/ivfflat.h:245-252](), [src/ivfbuild.c:254-314](), [src/ivfbuild.c:476-521]()

## K-means Clustering Implementation

IVFFlat uses Elkan's k-means algorithm for efficient clustering with triangle inequality bounds.

### Algorithm Selection

```mermaid
graph TD
    START["IvfflatKmeans()"]
    CHECK{{"samples.length == 0?"}}
    RANDOM["RandomCenters()<br/>Generate random centroids"]
    ELKAN["ElkanKmeans()<br/>Triangle inequality optimization"]
    CHECK_CENTERS["CheckCenters()<br/>Validate results"]
    END["Return centers"]
    
    START --> CHECK
    CHECK -->|"yes"| RANDOM
    CHECK -->|"no"| ELKAN
    RANDOM --> CHECK_CENTERS
    ELKAN --> CHECK_CENTERS
    CHECK_CENTERS --> END
```

**K-means Entry Point**

Sources: [src/ivfkmeans.c:566-583]()

### Elkan's K-means Algorithm

The implementation uses Elkan's algorithm, which leverages the triangle inequality to avoid unnecessary distance calculations. This is critical for performance when clustering high-dimensional vectors.

**Key Components:**

| Component | Function | Purpose |
|-----------|----------|---------|
| **Initialization** | `InitCenters()` | k-means++ initialization for better convergence |
| **Lower Bounds** | `lowerBound[j * numCenters + k]` | Lower bound on distance from sample j to center k |
| **Upper Bounds** | `upperBound[j]` | Upper bound on distance from sample j to closest center |
| **Center Distances** | `halfcdist[j * numCenters + k]` | Half the distance between centers j and k |
| **Assignment** | `closestCenters[j]` | Closest center for each sample |

### Triangle Inequality Optimization

Elkan's algorithm uses three key optimizations:

1. **Skip calculations** when `upperBound[j] <= s[c]` where `s[c]` is the minimum distance to other centers
2. **Avoid recomputation** when `upperBound[j] <= lowerBound[j * numCenters + k]`
3. **Use center distances** to prune: `upperBound[j] <= halfcdist[closestCenter[j] * numCenters + k]`

```mermaid
graph LR
    subgraph "Iteration Loop (max 500)"
        STEP1["Step 1: Compute<br/>Center-to-Center<br/>Distances"]
        STEP2["Step 2-3: Assign<br/>Samples to Centers<br/>Using Bounds"]
        STEP4["Step 4: Compute<br/>New Centers<br/>ComputeNewCenters()"]
        STEP5["Step 5-6: Update<br/>Bounds Based on<br/>Center Movement"]
        STEP7["Step 7: Replace<br/>Old Centers"]
        
        STEP1 --> STEP2
        STEP2 --> STEP4
        STEP4 --> STEP5
        STEP5 --> STEP7
        STEP7 -.->|"converged?"| END["Done"]
        STEP7 -.->|"continue"| STEP1
    end
```

**Elkan K-means Iteration Steps**

Sources: [src/ivfkmeans.c:263-498]()

### K-means++ Initialization

The algorithm uses k-means++ for intelligent center initialization, which provides provably better results than random initialization.

**Initialization Process:**

1. Choose first center uniformly at random
2. For each remaining center:
   - Compute distance squared from each sample to nearest existing center
   - Choose next center with probability proportional to distance squared
3. Build initial lower bounds during initialization

The implementation maintains a `weight` array storing the squared distance from each sample to its nearest center, which is updated incrementally as centers are added.

Sources: [src/ivfkmeans.c:20-93]()

### Spherical K-means for Inner Product

For distance functions based on inner product or cosine similarity, IVFFlat uses **spherical k-means** where centroids are normalized to unit length. This is controlled by the `IVFFLAT_KMEANS_NORM_PROC` support function.

The normalization is applied:
- During center initialization: `InitCenters()` → `NormCenters()`
- After each iteration: `ComputeNewCenters()` → `NormCenters()`

Sources: [src/ivfkmeans.c:95-121](), [src/ivfkmeans.c:196-252]()

## Build State and Memory Management

### Build State Structure

```mermaid
graph TB
    subgraph "IvfflatBuildState"
        INFO["Relations & Metadata<br/>heap, index, indexInfo<br/>typeInfo, dimensions, lists"]
        STATS["Statistics<br/>indtuples, reltuples"]
        FUNCS["Support Functions<br/>procinfo, normprocinfo<br/>kmeansnormprocinfo"]
        DATA["Vector Data<br/>samples, centers<br/>listInfo"]
        SORT["Sorting State<br/>sortstate, sortdesc<br/>slot"]
        PARALLEL["Parallel Build<br/>ivfleader"]
    end
    
    INFO --> STATS
    STATS --> FUNCS
    FUNCS --> DATA
    DATA --> SORT
    SORT --> PARALLEL
```

**IvfflatBuildState Components**

The `IvfflatBuildState` structure maintains all state during index construction:

| Category | Fields | Purpose |
|----------|--------|---------|
| Relations | `heap`, `index`, `indexInfo` | Access to base table and index |
| Type Info | `typeInfo`, `dimensions`, `lists` | Vector type and configuration |
| Functions | `procinfo`, `normprocinfo`, `kmeansnormprocinfo` | Distance and normalization functions |
| Clustering | `samples`, `centers`, `listInfo` | K-means data structures |
| Sorting | `sortstate`, `sortdesc`, `slot` | Tuple sorting for list assignment |
| Parallel | `ivfleader` | Parallel build coordination |

Sources: [src/ivfflat.h:175-224](), [src/ivfbuild.c:318-385]()

### Memory Requirements

The k-means clustering phase requires substantial memory, calculated as:

```
totalSize = samplesSize + centersSize + newCentersSize + 
            aggSize + centerCountsSize + closestCentersSize +
            lowerBoundSize + upperBoundSize + sSize + 
            halfcdistSize + newcdistSize
```

Where the dominant terms are:
- `lowerBoundSize = numSamples * numCenters * sizeof(float)` - O(samples × lists)
- `halfcdistSize = numCenters * numCenters * sizeof(float)` - O(lists²)

The implementation enforces that `totalSize <= maintenance_work_mem`, raising an error if exceeded.

Sources: [src/ivfkmeans.c:281-303]()

## Type-Specific Support

IVFFlat supports multiple vector types through the `IvfflatTypeInfo` abstraction:

| Type | Max Dimensions | Item Size | Update Function | Sum Function |
|------|---------------|-----------|-----------------|--------------|
| `vector` | 2,000 | `4 * dims + 8` | `VectorUpdateCenter` | `VectorSumCenter` |
| `halfvec` | 4,000 | `2 * dims + 8` | `HalfvecUpdateCenter` | `HalfvecSumCenter` |
| `bit` | 64,000 | `dims / 8 + 8` | `BitUpdateCenter` | `BitSumCenter` |

Each type provides:
- **itemSize()**: Calculate storage size for a center
- **updateCenter()**: Convert float array to type-specific format
- **sumCenter()**: Accumulate vector into float array for averaging
- **normalize()**: Optional normalization function for distance metrics

Sources: [src/ivfutils.c:236-377](), [src/ivfflat.h:28-29]()

## Configuration Limits

```c
#define IVFFLAT_MAX_DIM 2000
#define IVFFLAT_MIN_LISTS 1
#define IVFFLAT_MAX_LISTS 32768
#define IVFFLAT_DEFAULT_LISTS 100
#define IVFFLAT_DEFAULT_PROBES 1
```

**Index Constraints:**

- **Maximum dimensions**: 2,000 (or higher for `halfvec` and `bit` types)
- **List range**: 1 to 32,768 lists
- **Default configuration**: 100 lists, 1 probe
- **Recommended lists**: `rows / 1000` for up to 1M rows, `sqrt(rows)` for larger datasets

Sources: [src/ivfflat.h:28-49](), [README.md:332-347]()

---

# Page: Building IVFFlat Indexes

# Building IVFFlat Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This document describes the IVFFlat index build process, covering the four-phase pipeline that transforms table data into an inverted file index structure. This includes sampling, k-means clustering, tuple assignment, and index page creation, as well as parallel build coordination and memory management.

For information about querying IVFFlat indexes, see [Querying IVFFlat Indexes](#5.2.3). For configuration parameters that affect build behavior, see [IVFFlat Configuration Parameters](#5.2.4). For a high-level overview of IVFFlat structure, see [IVFFlat Overview and Structure](#5.2.1).

---

## Build Pipeline Overview

IVFFlat index builds follow a four-phase pipeline that partitions vectors into inverted lists using k-means clustering. The process is designed to handle large datasets efficiently, with support for parallel execution and careful memory management.

```mermaid
graph TB
    Start["Index Build Start"]
    Init["Initialize Build State<br/>InitBuildState"]
    
    Phase1["Phase 1: Sample Rows<br/>SampleRows<br/>Reservoir sampling"]
    Phase2["Phase 2: K-means Clustering<br/>IvfflatKmeans<br/>ElkanKmeans algorithm"]
    Phase3["Phase 3: Assign Tuples<br/>AssignTuples<br/>Sort by list number"]
    Phase4["Phase 4: Load Tuples<br/>InsertTuples<br/>Write to index pages"]
    
    Meta["Create Metapage<br/>CreateMetaPage"]
    Lists["Create List Pages<br/>CreateListPages"]
    Done["Index Build Complete"]
    
    Start --> Init
    Init --> Phase1
    Phase1 --> Phase2
    Phase2 --> Meta
    Meta --> Lists
    Lists --> Phase3
    Phase3 --> Phase4
    Phase4 --> Done
    
    style Phase1 fill:#f9f9f9
    style Phase2 fill:#f9f9f9
    style Phase3 fill:#f9f9f9
    style Phase4 fill:#f9f9f9
```

**Build Phases (PROGRESS_CREATEIDX_SUBPHASE values)**

| Phase | Name | Progress Constant | Description |
|-------|------|-------------------|-------------|
| 1 | Initializing | `PROGRESS_CREATEIDX_SUBPHASE_INITIALIZE` | Create build state structures |
| 2 | Performing k-means | `PROGRESS_IVFFLAT_PHASE_KMEANS` | Compute list centroids via clustering |
| 3 | Assigning tuples | `PROGRESS_IVFFLAT_PHASE_ASSIGN` | Sort tuples by nearest centroid |
| 4 | Loading tuples | `PROGRESS_IVFFLAT_PHASE_LOAD` | Write sorted tuples to index pages |

**Sources:** [src/ivfflat.h:51-55](), [src/ivfbuild.c:318-402](), [README.md:411-418]()

---

## Build State Structure

The `IvfflatBuildState` structure maintains all state required during index construction. This includes table and index references, dimension information, sample and centroid storage, sorting state, and parallel build coordination.

```mermaid
graph LR
    subgraph "IvfflatBuildState"
        Info["Relation Info<br/>heap, index<br/>indexInfo, tupdesc"]
        Settings["Settings<br/>dimensions<br/>lists"]
        Stats["Statistics<br/>indtuples<br/>reltuples"]
        
        Funcs["Support Functions<br/>procinfo<br/>normprocinfo<br/>kmeansnormprocinfo"]
        
        Data["Data Arrays<br/>samples: VectorArray<br/>centers: VectorArray<br/>listInfo: ListInfo[]"]
        
        Sort["Sorting State<br/>sortstate: Tuplesortstate<br/>sortdesc: TupleDesc<br/>slot: TupleTableSlot"]
        
        Parallel["Parallel Build<br/>ivfleader: IvfflatLeader"]
    end
    
    Info --> Settings
    Settings --> Stats
    Stats --> Funcs
    Funcs --> Data
    Data --> Sort
    Sort --> Parallel
```

**Key Fields:**

- **`samples`**: `VectorArray` holding reservoir-sampled vectors (50 per list, minimum 10,000)
- **`centers`**: `VectorArray` holding computed list centroids after k-means
- **`listInfo`**: Array of `ListInfo` structures tracking block number and offset for each list
- **`sortstate`**: Tuplesort instance for sorting tuples by list assignment
- **`ivfleader`**: Non-NULL when parallel build is active, coordinates worker processes

**Sources:** [src/ivfflat.h:175-224](), [src/ivfbuild.c:318-385]()

---

## Phase 1: Sampling Rows

The sampling phase uses reservoir sampling to collect a representative subset of table vectors. This approach ensures uniform sampling probability across the entire table without requiring multiple scans.

### Sampling Algorithm

```mermaid
graph TB
    Start["Start Sampling"]
    
    BlockSample["Initialize BlockSampler<br/>targsamples = lists * 50<br/>minimum 10,000"]
    
    Reservoir["Initialize ReservoirState<br/>reservoir_init_selection_state"]
    
    ScanBlock["Scan Random Block<br/>table_index_build_range_scan"]
    
    Check{{"More blocks?"}}
    
    Process["Process Tuple<br/>SampleCallback"]
    
    AddCheck{{"samples.length < targsamples?"}}
    
    DirectAdd["Add to samples array<br/>VectorArraySet"]
    
    SkipCheck{{"rowstoskip <= 0?"}}
    
    Replace["Replace random sample<br/>k = random(0, targsamples)<br/>VectorArraySet(k)"]
    
    UpdateSkip["Update rowstoskip<br/>reservoir_get_next_S"]
    
    Done["Sampling Complete"]
    
    Start --> BlockSample
    BlockSample --> Reservoir
    Reservoir --> ScanBlock
    ScanBlock --> Check
    Check -->|Yes| Process
    Process --> AddCheck
    AddCheck -->|Yes| DirectAdd
    AddCheck -->|No| SkipCheck
    SkipCheck -->|Yes| Replace
    SkipCheck -->|No| UpdateSkip
    Replace --> UpdateSkip
    DirectAdd --> ScanBlock
    UpdateSkip --> ScanBlock
    Check -->|No| Done
```

**Reservoir Sampling Implementation:**

The implementation follows standard reservoir sampling with Vitter's Algorithm L for efficiency:

1. **Initial Fill**: First `targsamples` vectors are added directly to the sample array
2. **Reservoir Phase**: Subsequent vectors replace existing samples with decreasing probability
3. **Skip Calculation**: `reservoir_get_next_S()` computes how many rows to skip before next replacement
4. **Random Replacement**: When replacement occurs, a random position `k` is selected

**Sources:** [src/ivfbuild.c:46-139]()

### Normalization for Spherical K-means

For distance functions that use spherical k-means (inner product, cosine), vectors are normalized during sampling if `kmeansnormprocinfo` is set. Zero-norm vectors are excluded.

```mermaid
graph LR
    Vector["Input Vector"]
    CheckProc{{"kmeansnormprocinfo<br/>!= NULL?"}}
    CheckNorm{{"norm > 0?"}}
    Normalize["Normalize Vector<br/>IvfflatNormValue"]
    Add["Add to samples"]
    Skip["Skip vector"]
    
    Vector --> CheckProc
    CheckProc -->|Yes| CheckNorm
    CheckProc -->|No| Add
    CheckNorm -->|Yes| Normalize
    CheckNorm -->|No| Skip
    Normalize --> Add
```

**Sources:** [src/ivfbuild.c:52-65]()

### Sample Size Calculation

```c
// Target 50 samples per list, with at least 10000 samples
numSamples = buildstate->lists * 50;
if (numSamples < 10000)
    numSamples = 10000;

// Skip samples for unlogged table
if (buildstate->heap == NULL)
    numSamples = 1;
```

**Low Data Warning**: If the final sample count is less than the number of lists, a NOTICE is issued warning of low recall.

**Sources:** [src/ivfbuild.c:408-437]()

---

## Phase 2: K-means Clustering

The k-means phase computes list centroids by clustering the sampled vectors. pgvector uses Elkan's algorithm for efficient k-means, which requires the distance function to satisfy the triangle inequality.

### Elkan's Algorithm Overview

Elkan's algorithm reduces distance calculations using the triangle inequality to maintain upper and lower bounds on distances, avoiding redundant computations.

```mermaid
graph TB
    Init["Initialize Centers<br/>InitCenters: k-means++"]
    
    Iter["Iteration Loop<br/>max 500 iterations"]
    
    Step1["Step 1: Compute Center-Center Distances<br/>halfcdist[i,j] = 0.5 * d(c[i], c[j])"]
    
    Step2["Step 2: Compute s(c)<br/>s[j] = min distance to other centers"]
    
    Step3["Step 3: Assign Points<br/>Use bounds to skip distance calculations"]
    
    Step4["Step 4: Update Centers<br/>ComputeNewCenters"]
    
    Step5["Step 5: Compute Center Movement<br/>newcdist[j] = d(old_c[j], new_c[j])"]
    
    Step6["Step 6: Update Lower Bounds<br/>lowerBound[x,k] -= newcdist[k]"]
    
    Step7["Step 7: Update Upper Bounds<br/>upperBound[x] += newcdist[c(x)]"]
    
    Converge{{"changes == 0?"}}
    
    Done["K-means Complete"]
    
    Init --> Iter
    Iter --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Converge
    Converge -->|Yes| Done
    Converge -->|No| Iter
```

**Sources:** [src/ivfkmeans.c:254-498]()

### K-means++ Initialization

The algorithm uses k-means++ to select initial centroids, which provides better clustering than random initialization:

1. **First Center**: Choose uniformly at random from samples
2. **Subsequent Centers**: For each remaining center position:
   - Compute distance from each sample to nearest existing center
   - Choose next center with probability proportional to distance squared
   - This spreads centers apart for better initial coverage

**Sources:** [src/ivfkmeans.c:20-93]()

### Data Structures for Elkan's Algorithm

| Array | Size | Purpose |
|-------|------|---------|
| `centers` | `lists × itemsize` | Current centroid positions |
| `newCenters` | `lists × itemsize` | Updated centroid positions |
| `lowerBound` | `samples × lists` | Lower bound on distance from sample[i] to center[j] |
| `upperBound` | `samples` | Upper bound on distance from sample[i] to assigned center |
| `halfcdist` | `lists × lists` | Half the distance between centers (for triangle inequality) |
| `s` | `lists` | Minimum distance from each center to any other center |
| `closestCenters` | `samples` | Assignment of each sample to nearest center |

**Sources:** [src/ivfkmeans.c:264-323]()

### Memory Requirements

The k-means algorithm requires all data structures to fit in `maintenance_work_mem`:

```c
// Calculate total memory needed
Size totalSize = samplesSize + centersSize + newCentersSize + 
                 aggSize + centerCountsSize + closestCentersSize + 
                 lowerBoundSize + upperBoundSize + 
                 sSize + halfcdistSize + newcdistSize;

if (totalSize > (Size) maintenance_work_mem * 1024L)
    ereport(ERROR,
            (errcode(ERRCODE_PROGRAM_LIMIT_EXCEEDED),
             errmsg("memory required is %zu MB, maintenance_work_mem is %d MB",
                    totalSize / (1024 * 1024) + 1, maintenance_work_mem / 1024)));
```

**Sources:** [src/ivfkmeans.c:281-303]()

### Distance Functions for K-means

Different distance metrics use different distance functions during k-means:

- **L2 distance**: Uses L2 distance (not L2 squared)
- **Inner product / Cosine**: Uses angular distance on normalized vectors (spherical k-means)

**Sources:** [src/ivfkmeans.c:254-261]()

---

## Phase 3: Tuple Assignment

After computing centroids, all table tuples are scanned and assigned to their nearest list. Tuples are added to a tuplesort instance sorted by list number, enabling efficient sequential writes in Phase 4.

### Assignment Process

```mermaid
graph TB
    Start["Start Assignment"]
    
    ParallelCheck{{"Parallel workers<br/>available?"}}
    
    ParallelStart["Initialize Parallel Build<br/>IvfflatBeginParallel"]
    
    InitSort["Initialize Tuplesort<br/>InitBuildSortState<br/>Sort by list number"]
    
    Scan["Table Scan<br/>table_index_build_scan<br/>BuildCallback per tuple"]
    
    FindList["Find Closest Center<br/>Loop over all centers<br/>Compute distance"]
    
    Normalize{{"normprocinfo<br/>!= NULL?"}}
    
    NormalizeVec["Normalize Vector<br/>IvfflatNormValue"]
    
    AddSort["Add to Tuplesort<br/>tuplesort_puttupleslot<br/>tuple: (list, tid, vector)"]
    
    PerformSort["Perform Sort<br/>tuplesort_performsort"]
    
    ParallelWait["Wait for Workers<br/>ParallelHeapScan"]
    
    Done["Assignment Complete"]
    
    Start --> ParallelCheck
    ParallelCheck -->|Yes| ParallelStart
    ParallelCheck -->|No| InitSort
    ParallelStart --> InitSort
    InitSort --> Scan
    Scan --> Normalize
    Normalize -->|Yes| NormalizeVec
    Normalize -->|No| FindList
    NormalizeVec --> FindList
    FindList --> AddSort
    AddSort --> Scan
    Scan --> PerformSort
    PerformSort --> ParallelWait
    ParallelWait --> Done
```

**Sources:** [src/ivfbuild.c:929-979]()

### Tuple Sort Schema

Each tuple added to the sort has three attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| list | INT4 | List number (0 to lists-1) for sorting |
| tid | TID | Original heap tuple identifier |
| vector | vector/halfvec/bit | Normalized vector data |

The tuplesort is configured to sort by the `list` attribute in ascending order, ensuring all tuples for list 0 come first, then list 1, etc.

**Sources:** [src/ivfbuild.c:363-369](), [src/ivfbuild.c:571-579]()

### FindClosestCenter Implementation

```c
// Find the list that minimizes the distance
for (int i = 0; i < centers->length; i++)
{
    distance = DatumGetFloat8(FunctionCall2Coll(buildstate->procinfo, 
                                                  buildstate->collation, 
                                                  value, 
                                                  PointerGetDatum(VectorArrayGet(centers, i))));
    
    if (distance < minDistance)
    {
        minDistance = distance;
        closestCenter = i;
    }
}
```

**Sources:** [src/ivfbuild.c:143-202]()

---

## Phase 4: Loading Index Pages

The final phase retrieves sorted tuples from the tuplesort and writes them to index pages. Each list gets its own chain of pages, and the metapage and list pages are created to track the index structure.

### Index Structure Creation

```mermaid
graph TB
    Start["Start Loading"]
    
    CreateMeta["Create Metapage<br/>CreateMetaPage<br/>Block 0"]
    
    CreateLists["Create List Pages<br/>CreateListPages<br/>Starting at Block 1"]
    
    LoopLists["For Each List<br/>0 to lists-1"]
    
    NewBuffer["Allocate Page<br/>IvfflatNewBuffer"]
    
    GetTuples["Get Sorted Tuples<br/>tuplesort_gettupleslot"]
    
    CheckSpace{{"Page has<br/>free space?"}}
    
    AppendPage["Append New Page<br/>IvfflatAppendPage"]
    
    AddItem["Add Item to Page<br/>PageAddItem"]
    
    UpdateList["Update List Info<br/>IvfflatUpdateList<br/>Set startPage, insertPage"]
    
    Done["Loading Complete"]
    
    Start --> CreateMeta
    CreateMeta --> CreateLists
    CreateLists --> LoopLists
    LoopLists --> NewBuffer
    NewBuffer --> GetTuples
    GetTuples --> CheckSpace
    CheckSpace -->|No| AppendPage
    CheckSpace -->|Yes| AddItem
    AppendPage --> AddItem
    AddItem --> GetTuples
    GetTuples --> UpdateList
    UpdateList --> LoopLists
    LoopLists --> Done
```

**Sources:** [src/ivfbuild.c:253-314](), [src/ivfbuild.c:448-521]()

### Metapage Structure

The metapage at block 0 contains index metadata:

```c
typedef struct IvfflatMetaPageData
{
    uint32    magicNumber;    // IVFFLAT_MAGIC_NUMBER (0x14FF1A7)
    uint32    version;        // IVFFLAT_VERSION (1)
    uint16    dimensions;     // Vector dimensions
    uint16    lists;          // Number of lists
} IvfflatMetaPageData;
```

**Sources:** [src/ivfflat.h:226-232](), [src/ivfbuild.c:448-471]()

### List Page Structure

List pages store the centroid and metadata for each list:

```c
typedef struct IvfflatListData
{
    BlockNumber startPage;    // First page of tuples for this list
    BlockNumber insertPage;   // Page for inserts (maintained during inserts)
    Vector      center;       // Centroid vector (variable size)
} IvfflatListData;
```

Each list consumes `MAXALIGN(IVFFLAT_LIST_SIZE(itemsize))` bytes. Multiple lists are packed into pages starting at block 1.

**Sources:** [src/ivfflat.h:245-250](), [src/ivfbuild.c:473-521]()

### Page Chain Management

Each list maintains a chain of pages connected by `nextblkno` pointers in the page opaque data:

```c
typedef struct IvfflatPageOpaqueData
{
    BlockNumber nextblkno;    // Next page in chain (InvalidBlockNumber if last)
    uint16      unused;
    uint16      page_id;      // IVFFLAT_PAGE_ID for identification
} IvfflatPageOpaqueData;
```

When a page fills during loading:
1. Allocate new page with `IvfflatNewBuffer()`
2. Set current page's `nextblkno` to new page number
3. Continue adding items to new page

**Sources:** [src/ivfflat.h:236-241](), [src/ivfbuild.c:254-314]()

---

## Parallel Build Architecture

IVFFlat supports parallel index builds where multiple worker processes collaborate to scan the heap and sort tuples. The leader process handles k-means clustering, then coordinates workers for the scanning and sorting phases.

### Parallel Build Coordination

```mermaid
graph TB
    Leader["Leader Process"]
    
    subgraph "Leader Activities"
        Sample["Phase 1: Sample Rows<br/>SampleRows"]
        Kmeans["Phase 2: K-means<br/>IvfflatKmeans"]
        ShareCenters["Share Centers<br/>Copy to shared memory"]
        LaunchWorkers["Launch Workers<br/>LaunchParallelWorkers"]
        LeaderScan["Participate as Worker<br/>IvfflatLeaderParticipateAsWorker"]
        WaitWorkers["Wait for Workers<br/>ParallelHeapScan"]
        MergeSort["Merge Sorted Results<br/>tuplesort_performsort"]
        Load["Phase 4: Load Tuples<br/>InsertTuples"]
    end
    
    subgraph "Worker Activities"
        WorkerSetup["Initialize Worker<br/>IvfflatParallelBuildMain"]
        WorkerScan["Scan Heap Partition<br/>table_index_build_scan"]
        WorkerSort["Sort Tuples<br/>tuplesort_performsort"]
        WorkerNotify["Notify Leader<br/>ConditionVariableSignal"]
    end
    
    Leader --> Sample
    Sample --> Kmeans
    Kmeans --> ShareCenters
    ShareCenters --> LaunchWorkers
    LaunchWorkers --> WorkerSetup
    LaunchWorkers --> LeaderScan
    
    WorkerSetup --> WorkerScan
    WorkerScan --> WorkerSort
    WorkerSort --> WorkerNotify
    
    LeaderScan --> WaitWorkers
    WorkerNotify --> WaitWorkers
    WaitWorkers --> MergeSort
    MergeSort --> Load
```

**Sources:** [src/ivfbuild.c:789-927](), [src/ivfbuild.c:680-738]()

### Shared State Structure

```c
typedef struct IvfflatShared
{
    // Immutable state
    Oid         heaprelid;
    Oid         indexrelid;
    bool        isconcurrent;
    int         scantuplesortstates;
    
    // Worker synchronization
    ConditionVariable workersdonecv;
    slock_t     mutex;
    
    // Mutable state (protected by mutex)
    int         nparticipantsdone;
    double      reltuples;
    double      indtuples;
} IvfflatShared;
```

**Shared Memory Segments:**

1. **IvfflatShared**: Coordination state and table scan descriptor
2. **Sharedsort**: Tuplesort shared state for merging results
3. **ivfcenters**: Computed centroid vectors (copied from leader)
4. **Query text**: Debug query string for worker reporting

**Sources:** [src/ivfflat.h:129-151](), [src/ivfbuild.c:823-895]()

### Parallel Heap Scan

Workers use parallel table scan to divide heap blocks among participants:

```c
// Each worker gets its own scan descriptor
scan = table_beginscan_parallel(heap, 
                                  ParallelTableScanFromIvfflatShared(ivfshared));

// Scan allocated blocks
reltuples = table_index_build_scan(heap, index, indexInfo,
                                    true, progress, BuildCallback,
                                    (void *) &buildstate, scan);
```

The `table_beginscan_parallel()` API coordinates block allocation so each worker processes a disjoint set of heap blocks.

**Sources:** [src/ivfbuild.c:620-674]()

### Memory Allocation for Parallel Builds

Each worker and the leader allocate `maintenance_work_mem / scantuplesortstates` for their tuplesort:

```c
sortmem = maintenance_work_mem / ivfleader->nparticipanttuplesorts;
```

Where `nparticipanttuplesorts = nworkers + 1` (leader also participates).

**Sources:** [src/ivfbuild.c:781-784](), [src/ivfbuild.c:958]()

---

## Memory Management

IVFFlat index builds are memory-intensive, particularly during k-means clustering. Several memory contexts and allocation strategies are used to manage memory efficiently.

### Memory Context Hierarchy

```mermaid
graph TB
    Current["CurrentMemoryContext"]
    
    Tmp["tmpCtx<br/>Ivfflat build temporary context<br/>Reset after each tuple"]
    
    Kmeans["kmeansCtx<br/>Ivfflat kmeans temporary context<br/>Deleted after k-means"]
    
    Norm["normCtx<br/>Ivfflat norm temporary context<br/>Reset per centroid normalization"]
    
    Current --> Tmp
    Current --> Kmeans
    Kmeans --> Norm
```

**Context Usage:**

- **tmpCtx**: Created in `InitBuildState()`, reset after each tuple callback to avoid accumulation
- **kmeansCtx**: Created for k-means duration, holds working arrays
- **normCtx**: Created during centroid normalization, reset per centroid

**Sources:** [src/ivfbuild.c:374-376](), [src/ivfkmeans.c:569-582](), [src/ivfkmeans.c:101-120]()

### Large Allocations

Several arrays use `palloc_extended()` with `MCXT_ALLOC_HUGE` to bypass the standard 1GB allocation limit:

```c
// Samples and centers
res->items = palloc_extended(maxlen * itemsize, MCXT_ALLOC_ZERO | MCXT_ALLOC_HUGE);

// K-means bounds arrays
lowerBound = palloc_extended(lowerBoundSize, MCXT_ALLOC_HUGE);
halfcdist = palloc_extended(halfcdistSize, MCXT_ALLOC_HUGE);
```

**Sources:** [src/ivfutils.c:15-29](), [src/ivfkmeans.c:319-322]()

### Maintenance Work Memory

The `maintenance_work_mem` setting controls:

1. **K-means memory limit**: Total k-means memory must fit in `maintenance_work_mem`
2. **Tuplesort memory**: Each tuplesort (leader + workers) gets `maintenance_work_mem / participants`

**Memory Check Example:**

```c
if (totalSize > (Size) maintenance_work_mem * 1024L)
    ereport(ERROR,
            (errcode(ERRCODE_PROGRAM_LIMIT_EXCEEDED),
             errmsg("memory required is %zu MB, maintenance_work_mem is %d MB",
                    totalSize / (1024 * 1024) + 1, maintenance_work_mem / 1024)));
```

**Sources:** [src/ivfkmeans.c:297-303]()

---

## Progress Reporting

PostgreSQL's `pg_stat_progress_create_index` view reports IVFFlat build progress through four phases.

### Progress Tracking Functions

```mermaid
graph LR
    Phase1["Phase 1: Sampling<br/>Not reported"]
    Phase2["Phase 2: K-means<br/>PROGRESS_IVFFLAT_PHASE_KMEANS<br/>No tuple count"]
    Phase3["Phase 3: Assignment<br/>PROGRESS_IVFFLAT_PHASE_ASSIGN<br/>No tuple count"]
    Phase4["Phase 4: Loading<br/>PROGRESS_IVFFLAT_PHASE_LOAD<br/>tuples_done updates"]
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
```

**Progress Updates:**

```c
// Phase 2: K-means
pgstat_progress_update_param(PROGRESS_CREATEIDX_SUBPHASE, PROGRESS_IVFFLAT_PHASE_KMEANS);

// Phase 3: Assignment  
pgstat_progress_update_param(PROGRESS_CREATEIDX_SUBPHASE, PROGRESS_IVFFLAT_PHASE_ASSIGN);

// Phase 4: Loading
pgstat_progress_update_param(PROGRESS_CREATEIDX_SUBPHASE, PROGRESS_IVFFLAT_PHASE_LOAD);
pgstat_progress_update_param(PROGRESS_CREATEIDX_TUPLES_TOTAL, buildstate->indtuples);
// ... during loading ...
pgstat_progress_update_param(PROGRESS_CREATEIDX_TUPLES_DONE, ++inserted);
```

**Querying Progress:**

```sql
SELECT phase, 
       round(100.0 * tuples_done / nullif(tuples_total, 0), 1) AS "%"
FROM pg_stat_progress_create_index;
```

**Note:** The percentage is only populated during the loading phase. K-means and assignment phases show phase name but no percentage.

**Sources:** [src/ivfbuild.c:264-266](), [src/ivfbuild.c:412](), [src/ivfbuild.c:938](), [README.md:405-418]()

---

## Build Entry Point

The complete build flow is orchestrated by the `ivfflatbuild()` access method function:

```mermaid
graph TB
    Entry["ivfflatbuild()"]
    
    InitState["InitBuildState<br/>Setup build structures"]
    
    ComputeCenters["ComputeCenters<br/>Phase 1 + 2: Sample and k-means"]
    
    CreateMeta["CreateMetaPage<br/>Write metapage"]
    
    CreateLists["CreateListPages<br/>Write list pages with centroids"]
    
    AssignTuples["AssignTuples<br/>Phase 3: Scan heap, assign, sort"]
    
    InsertTuples["InsertTuples<br/>Phase 4: Write sorted tuples"]
    
    FreeState["FreeBuildState<br/>Clean up"]
    
    Result["Return IndexBuildResult<br/>heap_tuples, index_tuples"]
    
    Entry --> InitState
    InitState --> ComputeCenters
    ComputeCenters --> CreateMeta
    CreateMeta --> CreateLists
    CreateLists --> AssignTuples
    AssignTuples --> InsertTuples
    InsertTuples --> FreeState
    FreeState --> Result
```

**Return Value:**

```c
IndexBuildResult *result = (IndexBuildResult *) palloc(sizeof(IndexBuildResult));
result->heap_tuples = buildstate.reltuples;
result->index_tuples = buildstate.indtuples;
```

The `heap_tuples` counts all scanned rows, while `index_tuples` counts non-null vectors added to the index.

**Sources:** [src/ivfbuild.c:980-1023]()

---

## Build for Empty Tables

For unlogged tables or when building on empty tables, a simplified build occurs:

1. **No sampling**: `numSamples = 1` set to skip sampling
2. **Random centers**: `RandomCenters()` generates random centroid values
3. **No tuple assignment**: No tuples to scan
4. **Structure only**: Only metapage and list pages created

This allows the index structure to exist even without data, enabling inserts to proceed.

**Sources:** [src/ivfbuild.c:420-422](), [src/ivfkmeans.c:123-149]()

---

# Page: Querying IVFFlat Indexes

# Querying IVFFlat Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.c](src/hnsw.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



This page documents the query execution process for IVFFlat indexes, including the two-phase search algorithm (list selection followed by within-list scanning), result sorting, and iterative scanning for filtered queries. For information about building IVFFlat indexes, see [5.2.2](#5.2.2). For runtime configuration parameters, see [5.2.4](#5.2.4).

## Query Algorithm Overview

The IVFFlat query algorithm performs approximate nearest neighbor search using a two-level approach:

1. **List Selection Phase**: Compare the query vector against all centroid vectors to identify the `ivfflat.probes` closest inverted lists
2. **Scanning Phase**: Perform exhaustive distance calculations within the selected lists
3. **Sorting Phase**: Sort all candidates by distance using PostgreSQL's tuplesort
4. **Result Retrieval**: Return results in distance order, optionally expanding the search with iterative scanning

This approach trades recall for speed by only scanning a subset of the total vectors. The `ivfflat.probes` parameter controls the recall/speed tradeoff.

**Sources**: [src/ivfscan.c:1-411](), [README.md:330-391]()

## Query Execution Flow

```mermaid
graph TB
    BEGIN["ivfflatbeginscan<br/>[ivfscan.c:242]"]
    RESCAN["ivfflatrescan<br/>[ivfscan.c:321]"]
    GETTUPLE["ivfflatgettuple<br/>[ivfscan.c:340]"]
    
    subgraph "First Call"
        GETVAL["GetScanValue<br/>[ivfscan.c:191]"]
        GETLISTS["GetScanLists<br/>[ivfscan.c:37]<br/>Select closest lists"]
        GETITEMS["GetScanItems<br/>[ivfscan.c:113]<br/>Scan lists + sort"]
    end
    
    subgraph "Subsequent Calls"
        TUPLESORT["tuplesort_gettupleslot<br/>Return next result"]
        ITERCHECK{"listIndex <<br/>maxProbes?"}
        ITERGET["GetScanItems again<br/>Probe more lists"]
    end
    
    ENDSCAN["ivfflatendscan<br/>[ivfscan.c:399]"]
    
    BEGIN --> RESCAN
    RESCAN --> GETTUPLE
    GETTUPLE --> GETVAL
    GETVAL --> GETLISTS
    GETLISTS --> GETITEMS
    GETITEMS --> TUPLESORT
    
    TUPLESORT -->|"No results"| ITERCHECK
    TUPLESORT -->|"Has result"| GETTUPLE
    
    ITERCHECK -->|"Yes"| ITERGET
    ITERCHECK -->|"No"| ENDSCAN
    ITERGET --> TUPLESORT
    
    GETTUPLE --> ENDSCAN
    
    style GETLISTS fill:#f9f9f9
    style GETITEMS fill:#f9f9f9
    style ITERGET fill:#f9f9f9
```

**Query Execution Flow Diagram**: Shows the complete lifecycle of an IVFFlat index scan from initialization through result retrieval and cleanup.

**Sources**: [src/ivfscan.c:242-411]()

## Scan Initialization

The scan begins with `ivfflatbeginscan`, which allocates and initializes the scan state:

| Component | Type | Purpose |
|-----------|------|---------|
| `IvfflatScanOpaque` | Scan state | Maintains all scan-related data structures |
| `tupdesc` | Tuple descriptor | Template for (distance, heaptid) tuples |
| `sortstate` | Tuplesortstate | Sorts results by distance |
| `vslot`, `mslot` | TupleTableSlot | Virtual and minimal tuple slots |
| `listQueue` | pairingheap | Min-heap for selecting closest lists |
| `listPages` | BlockNumber[] | Array of list start pages |
| `bas` | BufferAccessStrategy | Bulk read strategy |

The initialization logic at [src/ivfscan.c:242-314]() creates a temporary memory context for sorting and allocates arrays sized to `maxProbes`, which may be larger than `probes` if iterative scanning is enabled.

**Sources**: [src/ivfscan.c:242-314]()

## List Selection Phase

```mermaid
graph LR
    subgraph "GetScanLists Function"
        START["Start: nextblkno = IVFFLAT_HEAD_BLKNO"]
        READPAGE["Read list page"]
        SCAN["For each list on page"]
        CALCDIST["Calculate distance<br/>to centroid<br/>[ivfscan.c:63]"]
        
        HEAPCHECK{"listCount <<br/>maxProbes?"}
        HEAPADD["Add to pairingheap<br/>[ivfscan.c:75]"]
        
        DISTCHECK{"distance <<br/>maxDistance?"}
        HEAPREPLACE["Remove max, add new<br/>[ivfscan.c:86-91]"]
        
        NEXTPAGE{"More pages?"}
        EXTRACT["Extract lists from heap<br/>into listPages array<br/>[ivfscan.c:103-104]"]
    end
    
    START --> READPAGE
    READPAGE --> SCAN
    SCAN --> CALCDIST
    CALCDIST --> HEAPCHECK
    
    HEAPCHECK -->|"Yes"| HEAPADD
    HEAPCHECK -->|"No"| DISTCHECK
    HEAPADD --> NEXTPAGE
    
    DISTCHECK -->|"Yes"| HEAPREPLACE
    DISTCHECK -->|"No"| NEXTPAGE
    HEAPREPLACE --> NEXTPAGE
    
    NEXTPAGE -->|"Yes"| READPAGE
    NEXTPAGE -->|"No"| EXTRACT
    
    style CALCDIST fill:#f9f9f9
    style HEAPADD fill:#f9f9f9
    style HEAPREPLACE fill:#f9f9f9
```

**List Selection Algorithm Diagram**: Shows how `GetScanLists` uses a pairing heap to efficiently identify the closest inverted lists.

The `GetScanLists` function at [src/ivfscan.c:37-107]() implements the list selection phase:

1. **Scan all list pages**: Starting from `IVFFLAT_HEAD_BLKNO`, read each page containing list metadata
2. **Distance calculation**: For each list, compute the distance from the query vector to the list's centroid using the distance function from `procinfo`
3. **Heap maintenance**: Maintain a min-heap (pairing heap) of size `maxProbes` containing the closest lists encountered so far
4. **Result extraction**: After scanning all lists, extract the heap contents into `listPages` array in sorted order

The pairing heap comparison function is defined at [src/ivfscan.c:22-31](). The heap is configured as a min-heap, with the "first" element having the maximum distance, allowing efficient replacement when a closer list is found.

**Sources**: [src/ivfscan.c:37-107](), [src/ivfscan.c:22-31]()

## Within-List Scanning Phase

```mermaid
graph TB
    START["GetScanItems<br/>[ivfscan.c:113]"]
    RESET["tuplesort_reset<br/>Clear previous results"]
    
    subgraph "List Scanning Loop"
        CHECKBATCH{"listIndex <<br/>maxProbes<br/>AND<br/>batchProbes <=<br/>probes?"}
        GETPAGE["Get next list page<br/>from listPages[listIndex++]"]
        
        subgraph "Page Chain Traversal"
            READPAGE["ReadBufferExtended<br/>with BAS_BULKREAD"]
            SCANPAGE["For each tuple on page"]
            GETATTR["index_getattr<br/>Extract vector"]
            CALCDIST["distfunc<br/>Calculate distance"]
            ADDTUPLE["tuplesort_puttupleslot<br/>Add (distance, heaptid)"]
            NEXTPAGE{"More pages<br/>in chain?"}
        end
    end
    
    SORT["tuplesort_performsort<br/>Sort by distance"]
    
    START --> RESET
    RESET --> CHECKBATCH
    CHECKBATCH -->|"Yes"| GETPAGE
    CHECKBATCH -->|"No"| SORT
    
    GETPAGE --> READPAGE
    READPAGE --> SCANPAGE
    SCANPAGE --> GETATTR
    GETATTR --> CALCDIST
    CALCDIST --> ADDTUPLE
    ADDTUPLE --> NEXTPAGE
    
    NEXTPAGE -->|"Yes"| READPAGE
    NEXTPAGE -->|"No"| CHECKBATCH
    
    style CALCDIST fill:#f9f9f9
    style SORT fill:#f9f9f9
```

**Within-List Scanning Diagram**: Shows the exhaustive scanning process within selected inverted lists and result sorting.

The `GetScanItems` function at [src/ivfscan.c:113-176]() performs exhaustive scanning:

1. **Reset sort state**: Call `tuplesort_reset` to clear any previous results
2. **Batch probe control**: Scan up to `probes` lists per invocation (tracked by `batchProbes`)
3. **Page chain traversal**: For each selected list, follow the page chain starting from `listPages[listIndex]`
4. **Distance computation**: For every tuple on every page, compute the distance to the query vector
5. **Tuple accumulation**: Add virtual tuples containing (distance, heap TID) to the tuplesort
6. **Sorting**: After scanning all selected lists, perform the sort using `tuplesort_performsort`

The function uses a `BufferAccessStrategy` (`BAS_BULKREAD`) allocated at scan initialization to efficiently manage buffer pool usage during sequential list scanning.

**Sources**: [src/ivfscan.c:113-176](), [src/ivfscan.c:303]()

## Result Retrieval

The `ivfflatgettuple` function at [src/ivfscan.c:340-393]() orchestrates result retrieval:

| First Call | Subsequent Calls |
|------------|------------------|
| Count index scan for statistics | Return next tuple from tuplesort |
| Validate scan requirements | If tuplesort empty, check iterative scan conditions |
| Get scan value with `GetScanValue` | Probe more lists if enabled and limits not exceeded |
| Execute `GetScanLists` | Return false if no more results |
| Execute `GetScanItems` | |

On the first call, the function performs initialization and executes the two-phase search. On subsequent calls, it retrieves tuples from the sorted results using `tuplesort_gettupleslot` at [src/ivfscan.c:379]().

The scan enforces MVCC snapshot requirements at [src/ivfscan.c:369-370](), as the sorting phase cannot maintain buffer pins.

**Sources**: [src/ivfscan.c:340-393]()

## Iterative Scanning

```mermaid
graph TB
    GETTUPLE["tuplesort_gettupleslot"]
    EMPTY{"Results<br/>empty?"}
    
    subgraph "Iterative Scan Logic [ivfscan.c:379-385]"
        CHECKIDX{"listIndex ==<br/>maxProbes?"}
        MOREPROBES["GetScanItems again<br/>Probe next batch of lists"]
        CONTINUE["Continue to next<br/>tuplesort result"]
    end
    
    RETURN["Return result"]
    DONE["Return false<br/>(no more results)"]
    
    GETTUPLE --> EMPTY
    EMPTY -->|"No"| RETURN
    EMPTY -->|"Yes"| CHECKIDX
    
    CHECKIDX -->|"Yes"| DONE
    CHECKIDX -->|"No"| MOREPROBES
    MOREPROBES --> GETTUPLE
    CONTINUE --> GETTUPLE
    
    style MOREPROBES fill:#f9f9f9
```

**Iterative Scanning Flow Diagram**: Shows the automatic search expansion when filtered queries return insufficient results.

Iterative scanning (enabled in v0.8.0) automatically expands the search when results are exhausted:

### Configuration

The iterative scan mode is controlled by the `ivfflat.iterative_scan` parameter:

- `off`: Disabled (default behavior)
- `relaxed_order`: Enabled with relaxed distance ordering

The maximum probes limit is controlled by `ivfflat.max_probes` (defaults to the number of lists).

Configuration is checked during scan initialization at [src/ivfscan.c:257-266]():

```
if (ivfflat_iterative_scan != IVFFLAT_ITERATIVE_SCAN_OFF)
    maxProbes = Max(ivfflat_max_probes, probes);
else
    maxProbes = probes;
```

### Execution

When `tuplesort_gettupleslot` returns no results at [src/ivfscan.c:379](), the scan checks if additional lists can be probed:

1. If `listIndex < maxProbes`, call `GetScanItems` again to probe the next batch
2. This scans additional lists and adds their results to tuplesort
3. Continue returning results until `listIndex == maxProbes`

This allows queries with WHERE clauses to automatically expand the search until sufficient results are found or the maximum probe limit is reached.

**Sources**: [src/ivfscan.c:379-385](), [src/ivfscan.c:257-266](), [src/ivfflat.c:44-51]()

## Data Structures

### IvfflatScanOpaque

The main scan state structure maintains:

```
typeInfo        - Vector type information
procinfo        - Distance function (IVFFLAT_DISTANCE_PROC)
normprocinfo    - Optional normalization function
collation       - Collation for distance function
distfunc        - Function pointer (FunctionCall2Coll or ZeroDistance)
dimensions      - Vector dimensions
probes          - Number of lists to probe per batch
maxProbes       - Maximum total lists to probe (for iterative scan)
first           - True if first call to gettuple
value           - Query vector (normalized if needed)
```

Additional fields for list management and result sorting:

```
listQueue       - pairingheap for selecting closest lists
listPages       - Array of selected list start pages
listIndex       - Current position in listPages array
lists           - Array of IvfflatScanList structs
tupdesc         - Tuple descriptor for (distance, heaptid)
sortstate       - Tuplesortstate for sorting results
vslot, mslot    - Virtual and minimal tuple slots
bas             - BufferAccessStrategy for bulk reads
tmpCtx          - Temporary memory context
```

**Sources**: [src/ivfflat.h]() (structure definition implied from usage in [src/ivfscan.c:39-409]())

### IvfflatScanList

Each entry in the `lists` array represents a candidate inverted list:

```
startPage       - BlockNumber of first page in list chain
distance        - Distance from query vector to centroid
ph_node         - pairingheap_node for heap membership
```

The structure is used in the pairing heap during list selection at [src/ivfscan.c:67-95]().

**Sources**: [src/ivfscan.c:15-16](), [src/ivfscan.c:67-95]()

## Performance Characteristics

### Time Complexity

| Phase | Complexity | Notes |
|-------|-----------|-------|
| List selection | O(L) | L = total lists; uses heap of size P |
| Within-list scanning | O(P × N/L) | P = probes, N = total vectors |
| Sorting | O(M log M) | M = vectors scanned (P × N/L) |
| Total | O(L + P × N/L × log(P × N/L)) | Dominated by scanning and sorting |

### Memory Usage

- **Scan state**: Fixed overhead for `IvfflatScanOpaque` structure
- **List tracking**: `maxProbes * (sizeof(IvfflatScanList) + sizeof(BlockNumber))`
- **Sort state**: Uses `work_mem` for tuplesort operations
- **Buffer strategy**: Limits buffer pool impact with `BAS_BULKREAD`

The tuplesort is configured to use `work_mem` at [src/ivfscan.c:235](), which may spill to disk if the number of scanned vectors exceeds available memory.

### Recall vs Speed Tradeoff

The recall/speed tradeoff is primarily controlled by the `ivfflat.probes` parameter:

- **Low probes** (e.g., 1): Fastest queries, lowest recall
- **High probes** (e.g., √lists): Better recall, slower queries  
- **probes = lists**: Exact search (no advantage over sequential scan)

The README recommends starting with `probes = sqrt(lists)` for a balanced tradeoff.

**Sources**: [src/ivfscan.c:235](), [README.md:374-382]()

## Scan Value Handling

The `GetScanValue` function at [src/ivfscan.c:191-222]() prepares the query vector:

### NULL Handling

If the scan key has `SK_ISNULL` flag set, the function returns `NULL` and assigns `ZeroDistance` as the distance function. This ensures NULL query vectors don't cause crashes but return zero distance for all vectors.

### Normalization

For cosine distance, the query vector is normalized if a normalization procedure is configured:

```
if (so->normprocinfo != NULL)
    value = IvfflatNormValue(so->typeInfo, so->collation, value);
```

Normalization is performed in the temporary memory context to avoid leaks during rescans.

### Assertions

The function includes assertions at [src/ivfscan.c:207-208]() to verify the query vector is not compressed or extended (TOAST), as the distance functions expect direct access to vector data.

**Sources**: [src/ivfscan.c:191-222](), [src/ivfscan.c:181-185]()

## Cost Estimation

The cost estimation function `ivfflatcostestimate` at [src/ivfflat.c:81-146]() helps the PostgreSQL planner decide whether to use the index:

### Cost Model

1. **Base cost**: Uses `genericcostestimate` to calculate baseline index scan cost
2. **Ratio calculation**: `ratio = ivfflat_probes / lists` (proportion of index to scan)
3. **Sequential adjustment**: Reduces page cost from random to sequential for a portion of pages
4. **Startup cost**: `indexStartupCost = indexTotalCost * ratio`
5. **TOAST adjustment**: Accounts for out-of-line storage if startup pages exceed table size

The cost model assumes that scanning probes lists requires scanning approximately `ratio` of the total index pages.

### Infinite Cost for Non-Distance Queries

If the query lacks an `ORDER BY` distance operator (`path->indexorderbys == NIL`), the cost is set to infinity at [src/ivfflat.c:95-106](), preventing the planner from using the index.

**Sources**: [src/ivfflat.c:81-146]()

---

# Page: IVFFlat Configuration Parameters

# IVFFlat Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



This page provides a complete reference for all IVFFlat index configuration parameters. These parameters control both index build behavior and query-time performance characteristics.

For information about the IVFFlat algorithm and data structures, see [IVFFlat Overview and Structure](#5.2.1). For details on the build process, see [Building IVFFlat Indexes](#5.2.2). For query execution details, see [Querying IVFFlat Indexes](#5.2.3).

## Parameter Categories

IVFFlat parameters are divided into two categories:

1. **Build-time parameters** - specified during `CREATE INDEX` and cannot be changed after index creation
2. **Runtime parameters** - session-level GUC (Grand Unified Configuration) variables that can be modified at query time

## Build-Time Parameters

Build-time parameters are specified using the `WITH` clause during index creation and determine the index structure permanently.

### lists Parameter

The `lists` parameter specifies the number of inverted lists (centroids) created during k-means clustering. This is the most critical parameter affecting IVFFlat index performance.

**Syntax:**
```sql
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);
```

**Constraints:**

| Constraint | Value |
|------------|-------|
| Minimum | 1 |
| Maximum | 32768 |
| Default | None (must be specified) |

**Selection Guidelines:**

The optimal `lists` value depends on table size:

| Table Size | Recommended Formula | Example |
|------------|-------------------|---------|
| Up to 1M rows | `rows / 1000` | 100,000 rows → 100 lists |
| Over 1M rows | `sqrt(rows)` | 1,000,000 rows → 1,000 lists |
| Minimum data | At least 1 list | Always valid |

**Impact on Performance:**

```mermaid
graph LR
    subgraph "Trade-offs"
        FEWER["Fewer Lists<br/>(e.g., lists=10)"]
        MORE["More Lists<br/>(e.g., lists=1000)"]
    end
    
    subgraph "Consequences"
        RECALL_HIGH["Higher Recall<br/>Larger lists to scan"]
        RECALL_LOW["Lower Recall<br/>Smaller lists to scan"]
        SPEED_SLOW["Slower Queries<br/>More vectors per list"]
        SPEED_FAST["Faster Queries<br/>Fewer vectors per list"]
        BUILD_FAST["Faster Build<br/>Less k-means work"]
        BUILD_SLOW["Slower Build<br/>More k-means work"]
    end
    
    FEWER --> RECALL_HIGH
    FEWER --> SPEED_SLOW
    FEWER --> BUILD_FAST
    
    MORE --> RECALL_LOW
    MORE --> SPEED_FAST
    MORE --> BUILD_SLOW
```

**Validation:**

[test/sql/ivfflat_vector.sql:82-83]() demonstrates parameter validation:

```sql
CREATE INDEX ON t USING ivfflat (val vector_l2_ops) WITH (lists = 0);      -- ERROR
CREATE INDEX ON t USING ivfflat (val vector_l2_ops) WITH (lists = 32769);  -- ERROR
```

Sources: [README.md:330-346](), [test/sql/ivfflat_vector.sql:82-83](), [test/expected/ivfflat_vector.out:140-145]()

## Runtime Parameters

Runtime parameters are PostgreSQL GUC variables that control query behavior. They can be set at various scopes.

### ivfflat.probes

Controls the number of inverted lists to probe during a query. This is the primary query-time tuning parameter.

**Configuration:**

| Property | Value |
|----------|-------|
| Parameter Name | `ivfflat.probes` |
| Type | Integer |
| Scope | Session, Transaction, or Query |
| Minimum | 1 |
| Maximum | 32768 |
| Default | 1 |

**Usage Examples:**

```sql
-- Session-level setting
SET ivfflat.probes = 10;

-- Transaction-level setting
BEGIN;
SET LOCAL ivfflat.probes = 10;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;

-- Check current value
SHOW ivfflat.probes;
```

**Performance Characteristics:**

```mermaid
graph TB
    PROBES["ivfflat.probes Value"]
    
    subgraph "Effects"
        RECALL["Recall Quality"]
        SPEED["Query Speed"]
        SCANNED["Vectors Scanned"]
    end
    
    PROBES -->|"Increase"| RECALL
    PROBES -->|"Increase"| SCANNED
    SCANNED -->|"More vectors"| SPEED
    
    RECALL -.->|"Higher probes = Better recall"| HIGH_RECALL["Approaches Exact Search"]
    SPEED -.->|"More probes = Slower"| SLOW_QUERY["More Lists to Scan"]
```

**Recommended Values:**

| Scenario | Recommended Value | Rationale |
|----------|------------------|-----------|
| Development/Testing | `probes = sqrt(lists)` | Good balance |
| High recall required | `probes = lists / 2` or higher | More comprehensive search |
| Low latency required | `probes = 1` to `10` | Minimal overhead |
| Exact search | `probes = lists` | All lists scanned (planner may choose seq scan) |

**Important Note:** Setting `probes` equal to `lists` effectively performs exact search, at which point PostgreSQL's planner will likely choose a sequential scan instead of using the index.

Sources: [README.md:374-391](), [test/sql/ivfflat_vector.sql:85-88](), [test/expected/ivfflat_vector.out:146-155]()

### ivfflat.iterative_scan

Enables automatic expansion of search space when filtering conditions reduce result counts below the query's `LIMIT`.

**Configuration:**

| Property | Value |
|----------|-------|
| Parameter Name | `ivfflat.iterative_scan` |
| Type | Enum |
| Scope | Session, Transaction, or Query |
| Valid Values | `off`, `relaxed_order` |
| Default | `off` |

**Mode Descriptions:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `off` | No iterative scanning | Default behavior, fixed search scope |
| `relaxed_order` | Expands search by probing additional lists | Queries with WHERE filters |

**Usage Example:**

```sql
-- Enable iterative scanning
SET ivfflat.iterative_scan = relaxed_order;

-- Query with filter that may reduce results
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;

-- Disable for specific query
BEGIN;
SET LOCAL ivfflat.iterative_scan = off;
SELECT ...
COMMIT;
```

**Iterative Scan Behavior:**

```mermaid
graph TB
    START["Query Execution Starts"]
    PROBE["Probe ivfflat.probes Lists"]
    FILTER["Apply WHERE Filters"]
    CHECK{"Results >= LIMIT?"}
    DONE["Return Results"]
    EXPAND["Probe More Lists"]
    LIMIT_CHECK{"Reached max_probes?"}
    
    START --> PROBE
    PROBE --> FILTER
    FILTER --> CHECK
    CHECK -->|"Yes"| DONE
    CHECK -->|"No (iterative_scan=relaxed_order)"| LIMIT_CHECK
    LIMIT_CHECK -->|"No"| EXPAND
    LIMIT_CHECK -->|"Yes"| DONE
    EXPAND --> FILTER
```

**Relaxed Order Caveat:**

With `relaxed_order`, results may be slightly out of order by distance. To restore strict ordering, use a materialized CTE:

```sql
WITH relaxed_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    WHERE category_id = 123 
    ORDER BY distance 
    LIMIT 5
) SELECT * FROM relaxed_results ORDER BY distance + 0;
```

Note: The `+ 0` is required for PostgreSQL 17+ to prevent the optimizer from removing the outer sort.

Sources: [README.md:470-509](), [test/sql/ivfflat_vector.sql:89-60](), [test/expected/ivfflat_vector.out:85-124]()

### ivfflat.max_probes

Limits the maximum number of lists that can be probed during iterative scanning, preventing excessive index scanning.

**Configuration:**

| Property | Value |
|----------|-------|
| Parameter Name | `ivfflat.max_probes` |
| Type | Integer |
| Scope | Session, Transaction, or Query |
| Minimum | 1 |
| Maximum | 32768 |
| Default | 32768 (effectively unlimited) |

**Usage:**

```sql
-- Limit iterative expansion
SET ivfflat.max_probes = 100;

-- With iterative scanning
SET ivfflat.iterative_scan = relaxed_order;
SET ivfflat.probes = 10;
SET ivfflat.max_probes = 50;  -- Will probe at most 50 lists total
```

**Parameter Interaction:**

```mermaid
graph LR
    subgraph "Initial Scan"
        PROBES["ivfflat.probes<br/>(e.g., 10)"]
    end
    
    subgraph "Iterative Expansion"
        ITERATIVE["ivfflat.iterative_scan<br/>=relaxed_order"]
        MAX["ivfflat.max_probes<br/>(e.g., 50)"]
    end
    
    subgraph "Behavior"
        START["Start: Probe 10 lists"]
        EXPAND["Expand if needed"]
        STOP["Stop at 50 lists"]
    end
    
    PROBES --> START
    ITERATIVE --> EXPAND
    MAX --> STOP
    START --> EXPAND
    EXPAND --> STOP
```

**Important Note:** If `max_probes` is set lower than `probes`, the value of `probes` will be used as the effective minimum.

Sources: [README.md:532-540](), [test/sql/ivfflat_vector.sql:94-97](), [test/expected/ivfflat_vector.out:165-174]()

## Parameter Flow in IVFFlat Operations

This diagram maps configuration parameters to their implementation in the codebase:

```mermaid
graph TB
    subgraph "Index Creation (ivfbuild.c)"
        BUILD_START["BuildIndex Routine"]
        LISTS_PARAM["lists Parameter"]
        KMEANS["ComputeCenters<br/>K-means Clustering"]
        METAPAGE["Store in Metapage"]
    end
    
    subgraph "Query Execution (ivfscan.c)"
        QUERY_START["BeginScan Routine"]
        PROBES_GUC["ivfflat.probes GUC"]
        ITERATIVE_GUC["ivfflat.iterative_scan GUC"]
        MAX_PROBES_GUC["ivfflat.max_probes GUC"]
        
        GET_LISTS["GetScanLists<br/>Find closest lists"]
        GET_ITEMS["GetScanItems<br/>Scan vectors in lists"]
        EXPAND["ExpandScan<br/>Probe more lists"]
    end
    
    subgraph "Metapage Structure"
        META_LISTS["lists count<br/>(immutable)"]
        META_DIMS["dimensions<br/>(immutable)"]
    end
    
    BUILD_START --> LISTS_PARAM
    LISTS_PARAM --> KMEANS
    KMEANS --> META_LISTS
    META_LISTS --> METAPAGE
    
    QUERY_START --> PROBES_GUC
    QUERY_START --> ITERATIVE_GUC
    QUERY_START --> MAX_PROBES_GUC
    
    PROBES_GUC --> GET_LISTS
    GET_LISTS --> GET_ITEMS
    
    ITERATIVE_GUC -.->|"if enabled"| EXPAND
    MAX_PROBES_GUC -.->|"limits"| EXPAND
    EXPAND --> GET_LISTS
    
    META_LISTS -.->|"read at scan time"| GET_LISTS
```

Sources: [README.md:330-417](), [README.md:470-540]()

## Parameter Summary Table

| Parameter | Type | Scope | Default | Range | Modifiable After Index Creation |
|-----------|------|-------|---------|-------|-------------------------------|
| `lists` | Build-time | Index | Required | 1 - 32768 | No |
| `ivfflat.probes` | Runtime | Session | 1 | 1 - 32768 | Yes |
| `ivfflat.iterative_scan` | Runtime | Session | `off` | `off`, `relaxed_order` | Yes |
| `ivfflat.max_probes` | Runtime | Session | 32768 | 1 - 32768 | Yes |

## Validation and Error Handling

All IVFFlat parameters include validation with descriptive error messages:

**Build-Time Validation:**

```sql
-- Out of range lists value
CREATE INDEX ON t USING ivfflat (val vector_l2_ops) WITH (lists = 0);
-- ERROR: value 0 out of bounds for option "lists"
-- DETAIL: Valid values are between "1" and "32768".
```

**Runtime Validation:**

```sql
-- Out of range probes value
SET ivfflat.probes = 0;
-- ERROR: 0 is outside the valid range for parameter "ivfflat.probes" (1 .. 32768)

-- Invalid iterative_scan value
SET ivfflat.iterative_scan = on;
-- ERROR: invalid value for parameter "ivfflat.iterative_scan": "on"
-- HINT: Available values: off, relaxed_order.
```

Sources: [test/sql/ivfflat_vector.sql:82-97](), [test/expected/ivfflat_vector.out:140-175]()

## Best Practices

### Index Creation

1. **Always specify lists explicitly** - there is no default value
2. **Create index after loading data** - k-means requires sample data
3. **Use appropriate lists value** - follow the guidelines based on table size
4. **Monitor build progress** - use `pg_stat_progress_create_index` view

### Query Optimization

1. **Start with recommended probes** - `sqrt(lists)` is a good baseline
2. **Enable iterative scanning for filtered queries** - prevents low result counts
3. **Set max_probes conservatively** - prevents runaway iterative expansion
4. **Use transaction-local settings** - avoid affecting other sessions

### Common Pitfall: Insufficient Data

Creating an IVFFlat index with too little data results in a notice:

```
NOTICE: ivfflat index created with little data
DETAIL: This will cause low recall.
HINT: Drop the index until the table has more data.
```

This occurs when the table has fewer rows than can adequately populate the requested number of lists. The index will function but with degraded recall.

Sources: [README.md:330-417](), [test/expected/ivfflat_vector.out:29-31]()

## Performance Tuning Example

Complete example demonstrating parameter tuning for a typical workload:

```sql
-- Create table with 1 million vectors
CREATE TABLE embeddings (id bigserial PRIMARY KEY, embedding vector(384));

-- Load data...

-- Create index with appropriate lists count
-- 1M rows → sqrt(1000000) ≈ 1000 lists
CREATE INDEX ON embeddings USING ivfflat (embedding vector_l2_ops) 
WITH (lists = 1000);

-- Configure runtime parameters for queries
BEGIN;
-- Probe sqrt(1000) ≈ 32 lists initially
SET LOCAL ivfflat.probes = 32;

-- Enable iterative scanning for filtered queries
SET LOCAL ivfflat.iterative_scan = relaxed_order;

-- Limit expansion to 100 lists maximum
SET LOCAL ivfflat.max_probes = 100;

-- Execute query
SELECT * FROM embeddings 
WHERE category = 'products'
ORDER BY embedding <-> '[...]' 
LIMIT 10;

COMMIT;
```

Sources: [README.md:330-417](), [README.md:470-509]()

---

# Page: Index Performance and Comparison

# Index Performance and Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [test/t/005_ivfflat_query_recall.pl](test/t/005_ivfflat_query_recall.pl)

</details>



## Purpose and Scope

This document compares the performance characteristics, tradeoffs, and use cases of pgvector's two approximate nearest neighbor (ANN) index methods: HNSW and IVFFlat. It covers build performance, query performance, memory usage, and provides guidance on selecting the appropriate index type for different scenarios.

For detailed configuration of individual index types, see [HNSW Configuration Parameters](#5.1.4) and [IVFFlat Configuration Parameters](#5.2.4). For information about query optimization techniques that apply to both index types, see [Query Optimization](#6).

## Performance Characteristics Overview

The two index types represent different points on the speed-recall-resource tradeoff curve:

| Characteristic | HNSW | IVFFlat |
|---|---|---|
| **Query Performance** | Better (speed-recall tradeoff) | Lower (speed-recall tradeoff) |
| **Build Time** | Slower | Faster |
| **Memory Usage** | Higher | Lower |
| **Requires Training Data** | No | Yes (must create after table has data) |
| **Incremental Updates** | Efficient | Moderate (appends to lists) |
| **Parallel Build Support** | Yes (since 0.6.0) | Yes (since 0.5.0) |
| **Iterative Scan Modes** | strict_order, relaxed_order | relaxed_order only |

**Sources:** [README.md:204-418]()

```mermaid
graph LR
    subgraph "Performance Tradeoff Space"
        HNSW["HNSW<br/>High query performance<br/>High memory<br/>Slow build"]
        IVF["IVFFlat<br/>Lower query performance<br/>Lower memory<br/>Fast build"]
        EXACT["Exact Search<br/>Perfect recall<br/>Slowest queries<br/>No index overhead"]
    end
    
    EXACT -->|"Add IVFFlat index"| IVF
    IVF -->|"Switch to HNSW for<br/>better recall/speed"| HNSW
    
    style HNSW fill:#ffe1e1
    style IVF fill:#ffe1f5
    style EXACT fill:#f0f0f0
```

**Performance Tradeoff Relationships**

**Sources:** [README.md:204-207](), [README.md:330-333]()

## Dimension and Type Support Comparison

Both index types support different maximum dimensions based on vector type:

| Vector Type | HNSW Max Dimensions | IVFFlat Max Dimensions | Notes |
|---|---|---|---|
| `vector` | 2,000 | 2,000 | Single-precision (4 bytes/dim) |
| `halfvec` | 4,000 | 4,000 | Half-precision (2 bytes/dim) |
| `bit` | 64,000 | 64,000 | Binary (1 bit/dim) |
| `sparsevec` | 1,000 non-zero elements | Not supported | Sparse representation |

```mermaid
graph TB
    subgraph "HNSW Type Support"
        HNSW[HNSW Index]
        HNSW_V[vector<br/>up to 2k dims]
        HNSW_H[halfvec<br/>up to 4k dims]
        HNSW_B[bit<br/>up to 64k dims]
        HNSW_S[sparsevec<br/>up to 1k nnz]
        
        HNSW --> HNSW_V
        HNSW --> HNSW_H
        HNSW --> HNSW_B
        HNSW --> HNSW_S
    end
    
    subgraph "IVFFlat Type Support"
        IVF[IVFFlat Index]
        IVF_V[vector<br/>up to 2k dims]
        IVF_H[halfvec<br/>up to 4k dims]
        IVF_B[bit<br/>up to 64k dims]
        IVF_NS[sparsevec<br/>NOT SUPPORTED]
        
        IVF --> IVF_V
        IVF --> IVF_H
        IVF --> IVF_B
        IVF -.->|"No support"| IVF_NS
    end
```

**Vector Type Support by Index Method**

**Sources:** [README.md:248-254](), [README.md:368-373]()

## Distance Metric Support

| Distance Metric | HNSW | IVFFlat | Operator |
|---|---|---|---|
| L2 (Euclidean) | ✓ | ✓ | `<->` |
| Inner Product | ✓ | ✓ | `<#>` |
| Cosine Distance | ✓ | ✓ | `<=>` |
| L1 (Manhattan) | ✓ (0.7.0+) | ✗ | `<+>` |
| Hamming Distance | ✓ (0.7.0+) | ✓ (0.7.0+) | `<~>` |
| Jaccard Distance | ✓ (0.7.0+) | ✗ | `<%>` |

**Sources:** [README.md:204-246](), [README.md:330-366](), [CHANGELOG.md:42-56]()

## Build Performance

### Build Time Characteristics

```mermaid
graph TB
    subgraph "HNSW Build Process"
        HNSW_START["Index Build Start"]
        HNSW_MEM{"Graph fits in<br/>maintenance_work_mem?"}
        HNSW_FAST["Fast In-Memory Build<br/>Phase 1: Build graph in memory<br/>Phase 2: Write to disk"]
        HNSW_SLOW["Slow On-Disk Build<br/>Notice shown<br/>Significantly longer time"]
        HNSW_PARALLEL["Parallel Workers<br/>max_parallel_maintenance_workers"]
        
        HNSW_START --> HNSW_MEM
        HNSW_MEM -->|"Yes"| HNSW_FAST
        HNSW_MEM -->|"No"| HNSW_SLOW
        HNSW_FAST --> HNSW_PARALLEL
        HNSW_SLOW --> HNSW_PARALLEL
    end
    
    subgraph "IVFFlat Build Process"
        IVF_START["Index Build Start"]
        IVF_SAMPLE["Sample Data<br/>lists * 50 samples"]
        IVF_KMEANS["K-means Clustering<br/>Elkan's algorithm"]
        IVF_ASSIGN["Assign Tuples to Lists"]
        IVF_LOAD["Load and Sort Tuples"]
        IVF_PARALLEL["Parallel Workers<br/>Faster on large tables"]
        
        IVF_START --> IVF_SAMPLE
        IVF_SAMPLE --> IVF_KMEANS
        IVF_KMEANS --> IVF_ASSIGN
        IVF_ASSIGN --> IVF_LOAD
        IVF_LOAD --> IVF_PARALLEL
    end
```

**Index Build Process Comparison**

**Sources:** [README.md:287-316](), [README.md:393-402]()

### Memory Configuration for Build

**HNSW Build Memory:**
- Controlled by `maintenance_work_mem`
- Graph is built in memory until size exceeds `maintenance_work_mem`
- Notice displayed: `"hnsw graph no longer fits into maintenance_work_mem after 100000 tuples"`
- Best practice: Create index after loading initial data
- Do not set so high that it exhausts server memory

```sql
-- Configure for HNSW build
SET maintenance_work_mem = '8GB';
SET max_parallel_maintenance_workers = 7; -- plus leader
```

**IVFFlat Build Memory:**
- Lower memory requirements
- No specific memory threshold warnings
- Parallel workers provide faster builds on large tables

```sql
-- Configure for IVFFlat build
SET max_parallel_maintenance_workers = 7; -- plus leader
```

**Sources:** [README.md:287-316](), [README.md:393-402]()

### Build Progress Monitoring

Both index types integrate with PostgreSQL's progress reporting:

**HNSW Phases:**
1. `initializing`
2. `loading tuples`

**IVFFlat Phases:**
1. `initializing`
2. `performing k-means`
3. `assigning tuples`
4. `loading tuples` (only phase with % populated)

```sql
-- Monitor build progress
SELECT phase, 
       round(100.0 * blocks_done / nullif(blocks_total, 0), 1) AS "%" 
FROM pg_stat_progress_create_index;  -- HNSW

SELECT phase, 
       round(100.0 * tuples_done / nullif(tuples_total, 0), 1) AS "%" 
FROM pg_stat_progress_create_index;  -- IVFFlat
```

**Sources:** [README.md:317-323](), [README.md:403-419]()

## Query Performance

### Speed-Recall Tradeoff

```mermaid
graph LR
    subgraph "Query Performance Controls"
        direction TB
        
        subgraph "HNSW Query Tuning"
            HNSW_EF["hnsw.ef_search<br/>Default: 40<br/>Higher = better recall<br/>Higher = slower"]
            HNSW_ITER["hnsw.iterative_scan<br/>off / strict_order / relaxed_order<br/>Auto-expand search"]
            HNSW_MAX["hnsw.max_scan_tuples<br/>Default: 20,000<br/>Limits iterative expansion"]
        end
        
        subgraph "IVFFlat Query Tuning"
            IVF_PROBE["ivfflat.probes<br/>Default: 1<br/>Higher = better recall<br/>Higher = slower"]
            IVF_ITER["ivfflat.iterative_scan<br/>off / relaxed_order<br/>Auto-expand probes"]
            IVF_MAX["ivfflat.max_probes<br/>Limits iterative expansion"]
        end
    end
    
    HNSW_EF -.->|"Controls"| HNSW_ITER
    HNSW_ITER -.->|"Limited by"| HNSW_MAX
    
    IVF_PROBE -.->|"Controls"| IVF_ITER
    IVF_ITER -.->|"Limited by"| IVF_MAX
```

**Query Performance Tuning Parameters**

**Sources:** [README.md:268-286](), [README.md:374-391](), [README.md:470-541]()

### Iterative Scanning Comparison

Iterative index scans (introduced in 0.8.0) automatically expand the search when filtering reduces result counts:

**HNSW Iterative Modes:**
- `strict_order`: Results in exact order by distance
- `relaxed_order`: Results may be slightly out of order, but provides better recall

**IVFFlat Iterative Modes:**
- `relaxed_order` only (no strict ordering available)

```sql
-- HNSW with strict ordering
SET hnsw.iterative_scan = strict_order;
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;

-- HNSW or IVFFlat with relaxed ordering
SET hnsw.iterative_scan = relaxed_order;  -- or
SET ivfflat.iterative_scan = relaxed_order;
```

**Sources:** [README.md:470-541](), [CHANGELOG.md:11-19]()

### Query Plan Analysis

```mermaid
graph TB
    subgraph "Cost Estimation Functions"
        PLAN["PostgreSQL Query Planner"]
        HNSW_COST["hnswcostestimate<br/>Estimates HNSW scan cost"]
        IVF_COST["ivfflatcostestimate<br/>Estimates IVFFlat scan cost"]
        SEQ_COST["Sequential Scan Cost<br/>Baseline comparison"]
    end
    
    subgraph "Index Selection"
        CHOOSE["Cost Comparison"]
        USE_HNSW["Use HNSW Index<br/>Higher accuracy needs"]
        USE_IVF["Use IVFFlat Index<br/>Speed prioritized"]
        USE_SEQ["Sequential Scan<br/>Small tables or<br/>high selectivity"]
    end
    
    PLAN --> HNSW_COST
    PLAN --> IVF_COST
    PLAN --> SEQ_COST
    
    HNSW_COST --> CHOOSE
    IVF_COST --> CHOOSE
    SEQ_COST --> CHOOSE
    
    CHOOSE --> USE_HNSW
    CHOOSE --> USE_IVF
    CHOOSE --> USE_SEQ
```

**Query Planner Cost Estimation**

**Sources:** [README.md:698-703]()

Use `EXPLAIN (ANALYZE, BUFFERS)` to debug query performance and understand index selection:

```sql
EXPLAIN (ANALYZE, BUFFERS) 
SELECT * FROM items 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

**Sources:** [README.md:698-703]()

## Memory and Storage Requirements

### Index Size Comparison

```mermaid
graph LR
    subgraph "HNSW Storage"
        HNSW_META["HnswMetaPage<br/>magicNumber, m, efConstruction<br/>entryPoint"]
        HNSW_ELEM["HnswElementTuple<br/>level, heaptids<br/>neighbor connections<br/>vector data"]
        HNSW_NEIGHBOR["HnswNeighborTuple<br/>Per-layer connections<br/>Higher memory usage"]
        
        HNSW_META --> HNSW_ELEM
        HNSW_ELEM --> HNSW_NEIGHBOR
    end
    
    subgraph "IVFFlat Storage"
        IVF_META["IvfflatMetaPage<br/>lists count, dimensions"]
        IVF_CENTER["Centroid Vectors<br/>One per list"]
        IVF_TUPLES["Index Tuples<br/>Organized by list<br/>Lower memory usage"]
        
        IVF_META --> IVF_CENTER
        IVF_CENTER --> IVF_TUPLES
    end
```

**Index Storage Structure Comparison**

**Sources:** Diagram 5 in system architecture

Check index size with:

```sql
SELECT pg_size_pretty(pg_relation_size('index_name'));
```

**Memory Requirements:**
- HNSW uses more memory due to multi-layer graph structure
- HNSW parameter `m` (connections per layer) significantly impacts memory usage
- IVFFlat has lower memory footprint with flat inverted list structure
- IVFFlat memory scales with number of lists and vectors per list

**Sources:** [README.md:874-879]()

### Storage Optimization Strategies

| Optimization | Vector Type | Size Reduction | Supported By |
|---|---|---|---|
| Half-precision | `halfvec` | 50% | HNSW, IVFFlat |
| Binary quantization | `bit` | ~97% (32x) | HNSW, IVFFlat |
| Sparse vectors | `sparsevec` | Varies by sparsity | HNSW only |
| Half-precision indexing | Cast to `halfvec` | 50% index size | HNSW, IVFFlat |

```sql
-- Half-precision indexing
CREATE INDEX ON items USING hnsw ((embedding::halfvec(3)) halfvec_l2_ops);

-- Binary quantization with re-ranking
CREATE INDEX ON items USING hnsw ((binary_quantize(embedding)::bit(3)) bit_hamming_ops);
SELECT * FROM (
    SELECT * FROM items 
    ORDER BY binary_quantize(embedding)::bit(3) <~> binary_quantize('[1,-2,3]') 
    LIMIT 20
) ORDER BY embedding <=> '[1,-2,3]' LIMIT 5;
```

**Sources:** [README.md:542-656]()

## Recall Testing and Validation

### Testing Methodology

Monitor recall by comparing approximate search results with exact search:

```sql
-- Disable approximate indexes to get exact results
BEGIN;
SET LOCAL enable_indexscan = off;  -- use exact search
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;

-- Compare with approximate index results
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
```

**Sources:** [README.md:751-758]()

### Automated Recall Testing

The codebase includes automated recall tests for IVFFlat that verify 100% recall for exact nearest neighbor queries:

```perl
# Test 100% recall
for (1 .. 20) {
    my $id = int(rand() * 100000);
    my $query = $node->safe_psql("postgres", "SELECT v FROM tst WHERE i = $id;");
    my $res = $node->safe_psql("postgres", qq(
        SET enable_seqscan = off;
        SELECT v FROM tst ORDER BY v <-> '$query' LIMIT 1;
    ));
    is($res, $query);
}
```

**Sources:** [test/t/005_ivfflat_query_recall.pl:22-32]()

### Recall Factors

**HNSW Recall Factors:**
- `ef_construction`: Higher values improve graph quality during build
- `ef_search`: Higher values improve query recall
- `m`: More connections per node improve recall but increase memory
- `hnsw.iterative_scan`: Improves recall with filtering

**IVFFlat Recall Factors:**
- `lists`: More lists may reduce recall per query if probes is too low
- `probes`: Higher values improve recall by searching more lists
- Data distribution: Works best with appropriate number of lists for dataset size
- `ivfflat.iterative_scan`: Improves recall with filtering

**Sources:** [README.md:256-286](), [README.md:330-391]()

## Decision Guide: Choosing an Index Type

```mermaid
graph TB
    START["Choose Index Type"]
    
    SPARSE{"Sparse vectors?"}
    USE_HNSW_SPARSE["HNSW only<br/>sparsevec support"]
    
    METRIC{"Distance metric?"}
    USE_HNSW_L1["HNSW only<br/>L1/Jaccard support"]
    
    PRIORITY{"Primary goal?"}
    BEST_RECALL["Best Recall<br/>& Query Speed"]
    FAST_BUILD["Fast Build<br/>& Lower Memory"]
    
    MEMORY{"Sufficient memory<br/>for HNSW?"}
    
    DATA{"Have training data?"}
    
    USE_HNSW["Use HNSW"]
    USE_IVF["Use IVFFlat"]
    USE_EXACT["Use Exact Search<br/>No index"]
    
    START --> SPARSE
    SPARSE -->|"Yes"| USE_HNSW_SPARSE
    SPARSE -->|"No"| METRIC
    
    METRIC -->|"L1 or Jaccard"| USE_HNSW_L1
    METRIC -->|"L2/IP/Cosine/Hamming"| PRIORITY
    
    PRIORITY -->|"Best recall"| MEMORY
    PRIORITY -->|"Fast build"| DATA
    
    MEMORY -->|"Yes"| USE_HNSW
    MEMORY -->|"No"| USE_IVF
    
    DATA -->|"Yes"| USE_IVF
    DATA -->|"No (empty table)"| USE_HNSW
    DATA -->|"Very small table"| USE_EXACT
    
    USE_HNSW_SPARSE --> USE_HNSW
    USE_HNSW_L1 --> USE_HNSW
```

**Index Type Selection Decision Tree**

**Sources:** [README.md:204-419]()

### Use HNSW When:

1. **Query performance is critical** - Better speed-recall tradeoff
2. **Working with sparse vectors** - Only index type that supports `sparsevec`
3. **Need L1 or Jaccard distance** - Only index type supporting these metrics
4. **Building index on empty table** - No training data required
5. **Sufficient memory available** - Can allocate `maintenance_work_mem` for graph
6. **Strict ordering required** - Supports `strict_order` iterative mode
7. **Incremental updates common** - Efficient insert performance

### Use IVFFlat When:

1. **Build time is critical** - Much faster index construction
2. **Memory is constrained** - Lower memory footprint
3. **Have sufficient training data** - Need data for k-means clustering
4. **Working with L2/IP/cosine distance** - Supported metrics
5. **Large batch operations** - Rebuild index after bulk inserts
6. **Simple tuning preferred** - Fewer parameters to configure

### Recommended Starting Parameters

**HNSW:**
```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
WITH (m = 16, ef_construction = 64);  -- Defaults

SET hnsw.ef_search = 40;  -- Default, increase for better recall
```

**IVFFlat:**
```sql
-- For tables with data
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) 
WITH (lists = 1000);  -- rows/1000 for up to 1M rows, sqrt(rows) for larger

SET ivfflat.probes = 10;  -- sqrt(lists) recommended
```

**Sources:** [README.md:256-267](), [README.md:330-391]()

## Performance Tuning Guidelines

### General Best Practices

1. **Load data before creating indexes** - Both index types benefit
2. **Use `COPY` for bulk loading** - Much faster than individual inserts
3. **Create indexes concurrently in production** - Avoid blocking writes
4. **Monitor with `pg_stat_statements`** - Track query performance
5. **Use `EXPLAIN (ANALYZE, BUFFERS)`** - Debug performance issues
6. **Test recall regularly** - Compare approximate vs exact search

```sql
-- Concurrent index creation
CREATE INDEX CONCURRENTLY ON items USING hnsw (embedding vector_l2_ops);

-- Monitor query performance
SELECT query, calls, 
       ROUND((total_plan_time + total_exec_time) / calls) AS avg_time_ms
FROM pg_stat_statements 
ORDER BY total_plan_time + total_exec_time DESC 
LIMIT 20;
```

**Sources:** [README.md:658-749]()

### Filtering Performance

Both index types apply filters **after** the index scan, which can reduce result counts:

**Without Iterative Scanning:**
- HNSW: Limited by `hnsw.ef_search` (default 40)
- IVFFlat: Limited by `ivfflat.probes` (default 1)

**With Iterative Scanning (0.8.0+):**
- Automatically expands search when filters reduce results
- HNSW: Limited by `hnsw.max_scan_tuples` (default 20,000)
- IVFFlat: Limited by `ivfflat.max_probes`

```sql
-- Enable iterative scanning for filtered queries
SET hnsw.iterative_scan = relaxed_order;  -- or strict_order
SET ivfflat.iterative_scan = relaxed_order;

SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

**Sources:** [README.md:420-541]()

### Alternative Strategies for Heavy Filtering

For queries that filter many rows, consider:

1. **B-tree index on filter column** - Fast exact search in many cases
2. **Partial indexes** - Index specific filter values
3. **Partitioning** - Separate data by filter values
4. **Subvector indexing** - Index partial dimensions, re-rank with full vectors

```sql
-- B-tree on filter column
CREATE INDEX ON items (category_id);

-- Partial index for specific values
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
WHERE (category_id = 123);

-- Partitioning by filter column
CREATE TABLE items (embedding vector(3), category_id int) 
PARTITION BY LIST(category_id);
```

**Sources:** [README.md:420-469]()

## Troubleshooting Performance Issues

### HNSW-Specific Issues

**Fewer results than expected:**
- Limited by `hnsw.ef_search` (default 40)
- Dead tuples reduce results
- `NULL` vectors not indexed
- Solution: Increase `ef_search` or enable iterative scanning

**Slow index builds:**
- Graph doesn't fit in `maintenance_work_mem`
- Solution: Increase `maintenance_work_mem` (watch total memory)
- Solution: Use parallel workers

**High memory usage:**
- Parameter `m` too high
- Large vector dimensions
- Solution: Use `halfvec` or binary quantization
- Solution: Reduce `m` value (with recall tradeoff)

**Sources:** [README.md:924-929]()

### IVFFlat-Specific Issues

**Fewer results than expected:**
- Index created with too little data for number of lists
- Limited by `ivfflat.probes` (default 1)
- `NULL` vectors not indexed
- Solution: Drop and recreate index after loading more data
- Solution: Increase `probes` or enable iterative scanning

**Poor recall:**
- Too many lists for dataset size
- Too few probes
- Solution: Use recommended formula (rows/1000 or sqrt(rows))
- Solution: Increase probes to sqrt(lists)

**Sources:** [README.md:930-940]()

### General Performance Issues

**Index not being used:**
- Query missing `ORDER BY` and `LIMIT`
- Table too small (sequential scan faster)
- Solution: Use `SET LOCAL enable_seqscan = off;` to test
- Solution: Check query pattern matches index usage requirements

**Parallel scan not used:**
- Out-of-line storage not considered in cost estimates
- Solution: Set `min_parallel_table_scan_size = 1`
- Solution: Or use `ALTER TABLE ... ALTER COLUMN embedding SET STORAGE PLAIN`

**Sources:** [README.md:883-923]()

---

# Page: Query Optimization

# Query Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of query optimization techniques in pgvector, covering how PostgreSQL's query planner selects and executes vector similarity searches, and the optimization strategies available to improve query performance. This includes index selection, cost estimation, query-time tuning parameters, filtering strategies, and re-ranking techniques.

For detailed information on specific topics, see:
- Query planning and cost estimation internals: [6.1](#6.1)
- Iterative scanning mechanics: [6.2](#6.2)
- Filtering strategies and patterns: [6.3](#6.3)
- Re-ranking implementation details: [6.4](#6.4)

For information about the index methods themselves (HNSW and IVFFlat), see [5](#5). For distance function implementations, see [4](#4).

## Overview of Query Optimization in pgvector

pgvector integrates with PostgreSQL's native query planner to optimize vector similarity searches. The planner evaluates multiple execution strategies and selects the most efficient approach based on cost estimation, table statistics, and available indexes. Query optimization in pgvector operates at several levels:

1. **Planning-time optimization**: The planner chooses between sequential scan, HNSW index scan, or IVFFlat index scan based on cost estimates
2. **Index configuration**: Build-time parameters (`m`, `ef_construction`, `lists`) control index structure and accuracy
3. **Query-time tuning**: Runtime parameters (`ef_search`, `probes`) adjust the accuracy-speed tradeoff
4. **Iterative scanning**: Automatic expansion of search when filtering reduces results (since version 0.8.0)
5. **Re-ranking strategies**: Two-phase search using quantization or subvectors for improved recall

The query optimization system is designed to provide flexible control over the recall-speed-memory tradeoff while maintaining compatibility with PostgreSQL's ACID guarantees and existing query patterns.

**Sources:** [README.md:128-158](), [README.md:420-469](), [README.md:697-733](), [CHANGELOG.md:11-18]()

## Query Execution Architecture

```mermaid
graph TB
    subgraph "SQL Query"
        Q["SELECT * FROM items<br/>WHERE category = 'X'<br/>ORDER BY embedding &lt;-&gt; '[3,1,2]'<br/>LIMIT 5"]
    end
    
    subgraph "PostgreSQL Planner"
        P["Planner"]
        CE["Cost Estimation"]
        HNSW_COST["hnswcostestimate"]
        IVF_COST["ivfflatcostestimate"]
    end
    
    subgraph "Index Selection"
        HNSW_IDX["HNSW Index"]
        IVF_IDX["IVFFlat Index"]
        SEQ["Sequential Scan"]
    end
    
    subgraph "Execution Path"
        HNSW_EXEC["HNSW Scan<br/>hnsw.ef_search<br/>hnsw.iterative_scan<br/>hnsw.max_scan_tuples"]
        IVF_EXEC["IVFFlat Scan<br/>ivfflat.probes<br/>ivfflat.iterative_scan<br/>ivfflat.max_probes"]
        SEQ_EXEC["Table Scan<br/>max_parallel_workers_per_gather"]
    end
    
    subgraph "Result Processing"
        FILTER["Apply WHERE Filters"]
        ITER["Iterative Expansion<br/>strict_order / relaxed_order"]
        LIMIT["Apply LIMIT"]
        RESULT["Return Results"]
    end
    
    Q --> P
    P --> CE
    CE --> HNSW_COST
    CE --> IVF_COST
    
    HNSW_COST --> HNSW_IDX
    IVF_COST --> IVF_IDX
    CE --> SEQ
    
    HNSW_IDX --> HNSW_EXEC
    IVF_IDX --> IVF_EXEC
    SEQ --> SEQ_EXEC
    
    HNSW_EXEC --> FILTER
    IVF_EXEC --> FILTER
    SEQ_EXEC --> FILTER
    
    FILTER --> ITER
    ITER --> LIMIT
    LIMIT --> RESULT
```

**Query Execution Architecture**

The diagram above shows the complete query execution flow. PostgreSQL's planner invokes cost estimation functions (`hnswcostestimate` and `ivfflatcostestimate`) to evaluate the cost of each index scan versus sequential scan. The selected execution path applies filters after index scanning (for approximate indexes), with optional iterative expansion to ensure sufficient results are returned.

**Sources:** [README.md:128-158](), [README.md:420-469](), [README.md:470-509]()

## Index Selection and Cost Estimation

The PostgreSQL query planner uses cost estimation to choose between execution strategies. For vector queries with `ORDER BY` and `LIMIT` clauses, the planner evaluates:

| Execution Strategy | When Used | Cost Factors |
|-------------------|-----------|--------------|
| Sequential Scan | Small tables, no index, or high selectivity filters | Table size, parallel workers |
| HNSW Index Scan | General approximate search, best recall-speed tradeoff | `ef_search`, index size, selectivity |
| IVFFlat Index Scan | Fast approximate search, large datasets | `probes`, number of lists, selectivity |

The cost estimation functions consider:
- **Startup cost**: Time to initialize the scan (find entry point for HNSW, select lists for IVFFlat)
- **Run cost**: Time to process candidates and apply filters
- **Selectivity**: Estimated percentage of rows matching WHERE conditions
- **Index quality**: Parameters affecting accuracy (`m`, `ef_construction`, `lists`)

Starting with version 0.8.0, cost estimation was improved to better account for filtering, making the planner more likely to choose approximate indexes when appropriate.

```mermaid
graph LR
    subgraph "Cost Estimation Inputs"
        STATS["Table Statistics<br/>pg_stats"]
        IDX_META["Index Metadata<br/>m, ef_construction, lists"]
        GUC["GUC Parameters<br/>ef_search, probes"]
        FILTER["Filter Selectivity"]
    end
    
    subgraph "Cost Functions"
        HNSW_COST_FUNC["hnswcostestimate<br/>Estimates HNSW scan cost"]
        IVF_COST_FUNC["ivfflatcostestimate<br/>Estimates IVFFlat scan cost"]
        SEQ_COST["Sequential scan cost"]
    end
    
    subgraph "Planner Decision"
        COMPARE["Compare Costs"]
        SELECT["Select Best Path"]
    end
    
    STATS --> HNSW_COST_FUNC
    IDX_META --> HNSW_COST_FUNC
    GUC --> HNSW_COST_FUNC
    FILTER --> HNSW_COST_FUNC
    
    STATS --> IVF_COST_FUNC
    IDX_META --> IVF_COST_FUNC
    GUC --> IVF_COST_FUNC
    FILTER --> IVF_COST_FUNC
    
    HNSW_COST_FUNC --> COMPARE
    IVF_COST_FUNC --> COMPARE
    SEQ_COST --> COMPARE
    
    COMPARE --> SELECT
```

**Cost Estimation Process**

You can view the planner's decision using `EXPLAIN`:

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM items 
    WHERE category_id = 123 
    ORDER BY embedding <-> '[3,1,2]' 
    LIMIT 5;
```

To force index usage for testing, you can disable sequential scans:

```sql
SET LOCAL enable_seqscan = off;
```

**Sources:** [README.md:697-704](), [README.md:883-905](), [CHANGELOG.md:14-15]()

## Query-Time Parameters

pgvector provides several GUC (Grand Unified Configuration) parameters to control query behavior at runtime. These parameters allow fine-tuning the accuracy-speed tradeoff without rebuilding indexes.

### HNSW Query Parameters

| Parameter | Default | Description | Impact |
|-----------|---------|-------------|--------|
| `hnsw.ef_search` | 40 | Dynamic candidate list size for search | Higher = better recall, slower |
| `hnsw.iterative_scan` | off | Enable automatic search expansion | `strict_order` or `relaxed_order` |
| `hnsw.max_scan_tuples` | 20,000 | Maximum tuples to visit during iterative scan | Controls scan termination |
| `hnsw.scan_mem_multiplier` | 1 | Memory limit as multiple of `work_mem` | Controls memory usage |

### IVFFlat Query Parameters

| Parameter | Default | Description | Impact |
|-----------|---------|-------------|--------|
| `ivfflat.probes` | 1 | Number of lists to search | Higher = better recall, slower |
| `ivfflat.iterative_scan` | off | Enable automatic list expansion | `relaxed_order` only |
| `ivfflat.max_probes` | (none) | Maximum probes during iterative scan | Controls scan termination |

**Setting Parameters:**

Global setting (affects all queries in session):
```sql
SET hnsw.ef_search = 100;
SET ivfflat.probes = 10;
```

Local setting (affects single query):
```sql
BEGIN;
SET LOCAL hnsw.ef_search = 100;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;
```

**Sources:** [README.md:268-285](), [README.md:374-391](), [README.md:510-540]()

## Iterative Index Scans

Starting with version 0.8.0, pgvector supports iterative index scans that automatically expand the search when filtering reduces results below the requested `LIMIT`. This addresses a common challenge with approximate indexes: filtering happens *after* the index scan, so if a filter matches only a small percentage of rows, the initial scan may return too few results.

### How Iterative Scans Work

```mermaid
graph TB
    START["Start Query<br/>LIMIT = 5"]
    INITIAL["Initial Scan<br/>HNSW: ef_search candidates<br/>IVFFlat: probes lists"]
    FILTER["Apply WHERE Filter"]
    CHECK["Results >= LIMIT?"]
    EXPAND["Expand Search<br/>HNSW: increase candidates<br/>IVFFlat: probe more lists"]
    MAX_CHECK["Reached max_scan_tuples<br/>or max_probes?"]
    RETURN["Return Results"]
    
    START --> INITIAL
    INITIAL --> FILTER
    FILTER --> CHECK
    CHECK -->|Yes| RETURN
    CHECK -->|No| MAX_CHECK
    MAX_CHECK -->|No| EXPAND
    MAX_CHECK -->|Yes| RETURN
    EXPAND --> FILTER
```

**Iterative Scan Flow**

### Ordering Modes

**Strict Order** (HNSW only):
```sql
SET hnsw.iterative_scan = strict_order;
```
- Ensures results are in exact order by distance
- May visit more tuples to maintain ordering guarantees
- Best for queries requiring precise ordering

**Relaxed Order**:
```sql
SET hnsw.iterative_scan = relaxed_order;
-- or
SET ivfflat.iterative_scan = relaxed_order;
```
- Allows results to be slightly out of order by distance
- Provides better recall with fewer tuple visits
- Recommended for most use cases

For queries requiring strict ordering with relaxed scans, use a materialized CTE:

```sql
WITH relaxed_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    WHERE category_id = 123 
    ORDER BY distance 
    LIMIT 5
) SELECT * FROM relaxed_results ORDER BY distance + 0;
```

The `+ 0` forces re-sorting in PostgreSQL 17+.

### Controlling Scan Limits

To prevent expensive scans on large indexes:

```sql
-- HNSW: limit tuples visited (approximate)
SET hnsw.max_scan_tuples = 20000;

-- HNSW: limit memory usage
SET hnsw.scan_mem_multiplier = 2;

-- IVFFlat: limit probes
SET ivfflat.max_probes = 100;
```

**Sources:** [README.md:470-509](), [README.md:510-540](), [CHANGELOG.md:13]()

## Filtering with Vector Indexes

Combining vector similarity search with filtering (`WHERE` clauses) requires careful optimization. Unlike exact indexes, approximate vector indexes scan first and filter afterward, which can significantly impact result quality.

### Filtering Strategies

```mermaid
graph TB
    subgraph "Strategy Selection"
        Q["Query with Filter"]
        LOW_SEL["Low Selectivity<br/>&lt;1% of rows"]
        MED_SEL["Medium Selectivity<br/>1-20% of rows"]
        HIGH_SEL["High Selectivity<br/>&gt;20% of rows"]
    end
    
    subgraph "Approach 1: Exact Index on Filter"
        BTREE["B-tree Index<br/>CREATE INDEX ON items (category_id)"]
        BTREE_SCAN["Index Scan + SeqScan<br/>Fast exact search"]
    end
    
    subgraph "Approach 2: Approximate + Iterative"
        VEC_IDX["Vector Index<br/>HNSW or IVFFlat"]
        ITER_ON["Enable iterative_scan"]
        EXPAND["Auto-expand search"]
    end
    
    subgraph "Approach 3: Partial Index"
        PARTIAL["Partial Vector Index<br/>WHERE category_id = 123"]
        PARTIAL_SCAN["Dedicated index per value"]
    end
    
    subgraph "Approach 4: Partitioning"
        PART["Partitioned Table<br/>PARTITION BY category_id"]
        PART_SCAN["Separate index per partition"]
    end
    
    Q --> LOW_SEL
    Q --> MED_SEL
    Q --> HIGH_SEL
    
    LOW_SEL --> BTREE
    BTREE --> BTREE_SCAN
    
    MED_SEL --> VEC_IDX
    VEC_IDX --> ITER_ON
    ITER_ON --> EXPAND
    
    MED_SEL --> PARTIAL
    PARTIAL --> PARTIAL_SCAN
    
    HIGH_SEL --> PART
    PART --> PART_SCAN
```

**Filtering Strategy Decision Tree**

### Strategy 1: Exact Index on Filter Column

Best for low-selectivity filters (matching <1% of rows):

```sql
CREATE INDEX ON items (category_id);

SELECT * FROM items 
    WHERE category_id = 123 
    ORDER BY embedding <-> '[3,1,2]' 
    LIMIT 5;
```

PostgreSQL will use the B-tree index to filter rows, then perform exact nearest neighbor search on the small result set.

### Strategy 2: Vector Index with Iterative Scanning

Best for medium-selectivity filters (1-20% of rows):

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);
SET hnsw.iterative_scan = relaxed_order;

SELECT * FROM items 
    WHERE category_id = 123 
    ORDER BY embedding <-> '[3,1,2]' 
    LIMIT 5;
```

The iterative scan will automatically expand the search until sufficient results are found.

### Strategy 3: Partial Indexing

Best for filtering by a few distinct values:

```sql
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WHERE (category_id = 123);

CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
    WHERE (category_id = 456);
```

Each partial index is optimized for queries with specific filter values.

### Strategy 4: Partitioning

Best for filtering by many distinct values (>100):

```sql
CREATE TABLE items (
    embedding vector(3), 
    category_id int
) PARTITION BY LIST(category_id);

CREATE TABLE items_cat_1 PARTITION OF items FOR VALUES IN (1);
CREATE TABLE items_cat_2 PARTITION OF items FOR VALUES IN (2);

CREATE INDEX ON items_cat_1 USING hnsw (embedding vector_l2_ops);
CREATE INDEX ON items_cat_2 USING hnsw (embedding vector_l2_ops);
```

Each partition has its own index, and the planner automatically selects the relevant partition.

### Multicolumn Filtering

For multiple filter columns, use a multicolumn index:

```sql
CREATE INDEX ON items (location_id, category_id);

SELECT * FROM items 
    WHERE location_id = 10 AND category_id = 123 
    ORDER BY embedding <-> '[3,1,2]' 
    LIMIT 5;
```

**Sources:** [README.md:420-469](), [README.md:447-456]()

## Re-ranking Techniques

Re-ranking is a two-phase search strategy that improves recall by using a fast approximate search in the first phase, then re-ranking results with a more accurate method in the second phase. This provides better accuracy than single-phase approximate search at lower cost than exact search.

### Binary Quantization with Re-ranking

Binary quantization converts vectors to 1-bit per dimension, achieving 32× compression for float32 vectors. Use expression indexing to create a binary quantized index:

```sql
-- Create binary quantized index
CREATE INDEX ON items USING hnsw (
    (binary_quantize(embedding)::bit(384)) bit_hamming_ops
);

-- Phase 1: Fast search with binary vectors (retrieve 20 candidates)
-- Phase 2: Re-rank with full vectors (return top 5)
SELECT * FROM (
    SELECT * FROM items 
    ORDER BY binary_quantize(embedding)::bit(384) <~> binary_quantize('[1,2,3,...]')
    LIMIT 20
) ORDER BY embedding <=> '[1,2,3,...]' 
LIMIT 5;
```

The `binary_quantize()` function is defined in the codebase and converts float vectors to binary by thresholding at zero.

**Re-ranking ratio**: The ratio of candidates retrieved in phase 1 to final results (20:5 = 4×) controls the recall-speed tradeoff. Higher ratios provide better recall but slower queries.

```mermaid
graph LR
    subgraph "Phase 1: Binary Search"
        Q["Query Vector"]
        BQ["binary_quantize()"]
        B_VEC["bit(384)"]
        B_IDX["HNSW bit_hamming_ops"]
        CAND["20 Candidates"]
    end
    
    subgraph "Phase 2: Re-ranking"
        FULL["Full Vector Comparison"]
        DIST["Compute Exact Distances"]
        TOP["Top 5 Results"]
    end
    
    Q --> BQ
    BQ --> B_VEC
    B_VEC --> B_IDX
    B_IDX --> CAND
    CAND --> FULL
    FULL --> DIST
    DIST --> TOP
```

**Binary Quantization Re-ranking Flow**

### Subvector Indexing with Re-ranking

For very high-dimensional vectors, index a subset of dimensions (subvector) for fast search, then re-rank with full vectors:

```sql
-- Create subvector index (first 128 of 1536 dimensions)
CREATE INDEX ON items USING hnsw (
    (subvector(embedding, 1, 128)::vector(128)) vector_cosine_ops
);

-- Phase 1: Search with subvector (retrieve 20 candidates)
-- Phase 2: Re-rank with full vector (return top 5)
SELECT * FROM (
    SELECT * FROM items 
    ORDER BY subvector(embedding, 1, 128)::vector(128) <=> 
             subvector('[1,2,3,...]'::vector, 1, 128)
    LIMIT 20
) ORDER BY embedding <=> '[1,2,3,...]' 
LIMIT 5;
```

The `subvector()` function extracts dimensions from start position to end position (1-indexed like SQL arrays).

**Subvector selection**: Choose dimensions that capture the most variance in your data. For models that support it, you can use principal component analysis (PCA) or similar techniques to identify the most important dimensions.

```mermaid
graph LR
    subgraph "Phase 1: Subvector Search"
        FULL_Q["Query Vector<br/>1536 dimensions"]
        SUB_Q["subvector(1, 128)<br/>128 dimensions"]
        SUB_IDX["HNSW vector_cosine_ops<br/>128-dim index"]
        CAND["20 Candidates"]
    end
    
    subgraph "Phase 2: Full Re-ranking"
        FULL_VEC["Full Vector Comparison<br/>1536 dimensions"]
        EXACT["Exact Cosine Distance"]
        TOP["Top 5 Results"]
    end
    
    FULL_Q --> SUB_Q
    SUB_Q --> SUB_IDX
    SUB_IDX --> CAND
    CAND --> FULL_VEC
    FULL_VEC --> EXACT
    EXACT --> TOP
```

**Subvector Re-ranking Flow**

### Comparison of Re-ranking Techniques

| Technique | Index Size | Phase 1 Speed | Recall | Best For |
|-----------|-----------|---------------|--------|----------|
| Binary Quantization | 3% of full | Fastest | Good with high re-rank ratio | General purpose, memory-constrained |
| Subvector (25%) | 25% of full | Fast | Very good | High-dimensional vectors |
| Subvector (50%) | 50% of full | Medium | Excellent | Moderate dimensions |
| No Re-ranking | 100% of full | Baseline | Baseline | Small datasets, high accuracy needs |

**Sources:** [README.md:581-601](), [README.md:636-656]()

## Performance Monitoring and Debugging

### Using EXPLAIN

The `EXPLAIN` command shows the query plan and execution statistics:

```sql
EXPLAIN (ANALYZE, BUFFERS) 
SELECT * FROM items 
    WHERE category_id = 123 
    ORDER BY embedding <-> '[3,1,2]' 
    LIMIT 5;
```

Key metrics to examine:
- **Scan type**: `Index Scan using <index_name>` indicates index usage
- **Rows removed by filter**: Shows how many candidates were filtered out
- **Buffers**: Shows disk I/O (shared hit = cache, shared read = disk)
- **Planning time**: Time spent by the planner
- **Execution time**: Actual query execution time

For PostgreSQL 18+, the output includes `Index Searches` showing the number of iterative expansions.

### Forcing Index Usage

To test if an index would improve performance:

```sql
BEGIN;
SET LOCAL enable_seqscan = off;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;
```

### Forcing Sequential Scan

To test exact search performance or recall:

```sql
BEGIN;
SET LOCAL enable_indexscan = off;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;
```

### Monitoring with pg_stat_statements

Install and use `pg_stat_statements` to track query performance over time:

```sql
CREATE EXTENSION pg_stat_statements;

-- View slowest queries
SELECT query, calls, 
       ROUND((total_plan_time + total_exec_time) / calls) AS avg_time_ms,
       ROUND((total_plan_time + total_exec_time) / 60000) AS total_time_min
FROM pg_stat_statements 
ORDER BY total_plan_time + total_exec_time DESC 
LIMIT 20;
```

### Recall Testing

Compare approximate search results with exact search to measure recall:

```sql
-- Approximate search
SELECT id FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 10;

-- Exact search (disable indexes)
BEGIN;
SET LOCAL enable_indexscan = off;
SELECT id FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 10;
COMMIT;

-- Calculate recall: (approximate ∩ exact) / exact
```

**Sources:** [README.md:697-704](), [README.md:735-758]()

## Optimization Best Practices

### Index Build Time

1. **Create indexes after bulk loading**: Indexes build faster when created on populated tables
2. **Increase `maintenance_work_mem`**: Allows HNSW to build more of the graph in memory
3. **Enable parallel workers**: Use `max_parallel_maintenance_workers` for faster builds
4. **Use CONCURRENTLY for production**: Avoid blocking writes during index creation

```sql
SET maintenance_work_mem = '8GB';
SET max_parallel_maintenance_workers = 7;
CREATE INDEX CONCURRENTLY ON items USING hnsw (embedding vector_l2_ops);
```

### Query Time

1. **Start with default parameters**: Test with `ef_search=40` and `probes=1` before tuning
2. **Increase parameters gradually**: Double values until recall is acceptable
3. **Enable iterative scans**: Use `relaxed_order` for queries with filters
4. **Use EXPLAIN**: Verify the planner is choosing the expected execution path
5. **Consider re-ranking**: Use binary quantization or subvectors for large datasets

### Storage and Memory

1. **Use `halfvec` for large datasets**: 50% size reduction with minimal accuracy loss
2. **Use binary quantization**: 97% size reduction for memory-constrained systems
3. **Monitor index sizes**: Use `pg_relation_size()` to track index growth
4. **Consider partitioning**: Split large tables to improve manageability

### Filtering

1. **Low selectivity (<1%)**: Create B-tree index on filter column
2. **Medium selectivity (1-20%)**: Use vector index with iterative scanning
3. **Few distinct values**: Use partial indexes
4. **Many distinct values**: Use partitioning

**Sources:** [README.md:658-733](), [README.md:287-316](), [README.md:393-419]()

---

# Page: Query Planning and Cost Estimation

# Query Planning and Cost Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/hnsw.c](src/hnsw.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)

</details>



This document explains how pgvector integrates with PostgreSQL's query planner to estimate the cost of index scans and choose between different access methods. Understanding cost estimation is crucial for ensuring that the planner makes optimal decisions when executing vector similarity queries.

For information about iterative scanning behavior that expands searches when filters reduce results, see [Iterative Scanning](#6.2). For details on how queries are actually executed after planning, see [HNSW Querying](#5.1.3) and [IVFFlat Querying](#5.2.3).

## Purpose and Scope

Query planning and cost estimation determines whether PostgreSQL uses an index scan, sequential scan, or other access method for a given query. This page covers:

- How pgvector implements cost estimation functions for HNSW and IVFFlat indexes
- The mathematical models used to estimate scan costs
- Integration with PostgreSQL's generic cost estimation framework
- Factors that influence planner decisions
- How to debug and influence planner behavior

## PostgreSQL Query Planning Integration

Both HNSW and IVFFlat indexes register custom cost estimation functions with PostgreSQL through the `IndexAmRoutine` interface. These functions are called during query planning to help the planner choose the most efficient access method.

```mermaid
graph TB
    subgraph "Query Planning Phase"
        PARSER["Query Parser<br/>SELECT * FROM items<br/>ORDER BY embedding &lt;-&gt; target LIMIT 10"]
        PLANNER["PostgreSQL Planner<br/>generate_index_paths()"]
        GENERIC["genericcostestimate()<br/>PostgreSQL core function"]
    end
    
    subgraph "pgvector Cost Estimation"
        HNSW_COST["hnswcostestimate()<br/>src/hnsw.c:128-226"]
        IVF_COST["ivfflatcostestimate()<br/>src/ivfflat.c:81-146"]
    end
    
    subgraph "Cost Components"
        STARTUP["indexStartupCost<br/>Cost before first row"]
        TOTAL["indexTotalCost<br/>Total scan cost"]
        SELECT["indexSelectivity<br/>Fraction of tuples"]
        CORR["indexCorrelation<br/>Heap correlation"]
        PAGES["indexPages<br/>Number of pages"]
    end
    
    subgraph "Planner Decision"
        COMPARE["Cost Comparison<br/>Index vs Sequential"]
        DECISION{"Choose<br/>Access Method"}
        INDEX_PATH["Index Scan Path"]
        SEQ_PATH["Sequential Scan Path"]
    end
    
    PARSER --> PLANNER
    PLANNER --> GENERIC
    GENERIC --> HNSW_COST
    GENERIC --> IVF_COST
    
    HNSW_COST --> STARTUP
    HNSW_COST --> TOTAL
    HNSW_COST --> SELECT
    HNSW_COST --> CORR
    HNSW_COST --> PAGES
    
    IVF_COST --> STARTUP
    IVF_COST --> TOTAL
    IVF_COST --> SELECT
    IVF_COST --> CORR
    IVF_COST --> PAGES
    
    STARTUP --> COMPARE
    TOTAL --> COMPARE
    COMPARE --> DECISION
    DECISION --> INDEX_PATH
    DECISION --> SEQ_PATH
```

**Sources:** [src/hnsw.c:128-226](), [src/ivfflat.c:81-146]()

## Prerequisites for Index Use

Both index types require specific query conditions to be considered by the planner. Without these conditions, the cost estimation functions set the index cost to infinity, effectively disabling index usage.

**Required Conditions:**

| Condition | Description | Code Reference |
|-----------|-------------|----------------|
| ORDER BY clause | Query must include ordering by distance | [src/hnsw.c:141-153](), [src/ivfflat.c:95-107]() |
| Distance operator | ORDER BY must use a distance operator (`<->`, `<#>`, `<=>`, `<+>`, `<~>`, `<%>`) | Checked in scan key |
| Ascending order | Results must be ordered in ascending distance order | Implicit in operator semantics |
| LIMIT clause | While not strictly required, typically present for NN queries | Improves cost estimates |

When these conditions are not met, the cost estimation functions return:

```
*indexStartupCost = get_float8_infinity();
*indexTotalCost = get_float8_infinity();
*indexSelectivity = 0;
*indexCorrelation = 0;
*indexPages = 0;
```

This ensures the planner will never choose the index for queries that cannot benefit from it.

**Sources:** [src/hnsw.c:141-153](), [src/ivfflat.c:95-107]()

## Cost Estimation Components

Both index methods use PostgreSQL's `genericcostestimate()` function as a foundation, then apply index-specific adjustments. The generic estimator provides baseline costs that account for:

- Index size and page count
- Estimated number of tuples to scan
- Random and sequential page access costs
- CPU costs for tuple processing

The custom cost estimation functions then modify these values based on index-specific behavior.

### Cost Output Values

| Output Parameter | Description | Units |
|-----------------|-------------|-------|
| `indexStartupCost` | Cost incurred before returning the first row | Cost units |
| `indexTotalCost` | Total cost to complete the entire scan | Cost units |
| `indexSelectivity` | Estimated fraction of heap tuples that will match | 0.0 to 1.0 |
| `indexCorrelation` | Correlation between index order and heap order | -1.0 to 1.0 |
| `indexPages` | Estimated number of index pages to scan | Page count |

**Sources:** [src/hnsw.c:128-226](), [src/ivfflat.c:81-146]()

## HNSW Cost Estimation

The HNSW cost estimation uses a mathematical model that accounts for the hierarchical graph structure and the ef_search parameter. The model estimates how many tuples will be visited during the graph traversal.

```mermaid
graph TB
    subgraph "HNSW Cost Model"
        META["Read Metapage<br/>Get m, entryPoint"]
        GENERIC["genericcostestimate()<br/>Base costs from PostgreSQL"]
    end
    
    subgraph "Tuple Estimation Formula"
        ENTRY["Entry Level Tuples<br/>entryLevel = log(tuples) * HnswGetMl(m)<br/>tuplesAtEntry = entryLevel * m"]
        LAYER0["Layer 0 Tuples<br/>layer0Max = HnswGetLayerM(m,0) * ef_search<br/>layer0Selectivity = scalingFactor * log(tuples) / (log(m) * (1+log(ef_search)))<br/>layer0Tuples = layer0Max * layer0Selectivity"]
        TOTAL_TUPLES["Total Tuple Estimate<br/>numIndexTuples = entryLevel*m + layer0Max*layer0Selectivity"]
        RATIO["Scan Ratio<br/>ratio = numIndexTuples / totalTuples<br/>(capped at 1.0)"]
    end
    
    subgraph "Cost Adjustments"
        STARTUP_ADJ["Startup Cost<br/>indexStartupCost = indexTotalCost * ratio"]
        TOAST_ADJ["TOAST Adjustment<br/>if startupPages > heapPages && ratio < 0.5:<br/>  - Convert random to sequential page cost<br/>  - Remove cost of extra pages"]
    end
    
    META --> GENERIC
    GENERIC --> ENTRY
    ENTRY --> LAYER0
    LAYER0 --> TOTAL_TUPLES
    TOTAL_TUPLES --> RATIO
    RATIO --> STARTUP_ADJ
    STARTUP_ADJ --> TOAST_ADJ
```

### Formula Components

The HNSW cost model uses the following formula to estimate the number of index tuples that will be scanned:

```
numIndexTuples = entryLevel * m + layer0TuplesMax * layer0Selectivity
```

Where:

**Entry Level Component:**
- `entryLevel = floor(log(totalTuples) * HnswGetMl(m))` - Maximum level in the graph
- `entryLevel * m` - Tuples scanned navigating from top to layer 0

**Layer 0 Component:**
- `layer0TuplesMax = HnswGetLayerM(m, 0) * hnsw_ef_search` - Max candidates if no deduplication
- `scalingFactor = 0.55` - Empirical factor (hardcoded)
- `layer0Selectivity = scalingFactor * log(totalTuples) / (log(m) * (1 + log(hnsw_ef_search)))` - Accounts for deduplication
- `layer0TuplesMax * layer0Selectivity` - Actual unique tuples scanned at layer 0

The `ratio` is then calculated as `numIndexTuples / totalTuples` and capped at 1.0.

**Sources:** [src/hnsw.c:190-203]()

### TOAST Adjustment

When index startup pages exceed the heap table size and the ratio is less than 0.5, additional adjustments are made to account for TOAST storage:

1. Convert page costs from random to sequential: `costs.indexStartupCost -= startupPages * (costs.spc_random_page_cost - spc_seq_page_cost)`
2. Remove cost of extra pages: `costs.indexStartupCost -= (startupPages - path->indexinfo->rel->pages) * spc_seq_page_cost`

This adjustment is necessary because PostgreSQL's sequential scan cost estimation does not include out-of-line TOAST storage, but index scans must access it.

**Sources:** [src/hnsw.c:210-219]()

## IVFFlat Cost Estimation

The IVFFlat cost estimation is simpler than HNSW, based on the fraction of inverted lists that will be probed. The model assumes that each probed list requires approximately equal cost.

```mermaid
graph TB
    subgraph "IVFFlat Cost Model"
        META["Read Metapage<br/>Get lists count"]
        GENERIC["genericcostestimate()<br/>Base costs from PostgreSQL"]
    end
    
    subgraph "Ratio Calculation"
        PROBE_RATIO["Probe Ratio<br/>ratio = ivfflat_probes / lists<br/>(capped at 1.0)"]
        SEQUENTIAL_ADJ["Sequential Adjustment<br/>sequentialRatio = 0.5<br/>indexTotalCost -= sequentialRatio * numPages *<br/>  (random_page_cost - seq_page_cost)"]
    end
    
    subgraph "Cost Calculation"
        STARTUP["Startup Cost<br/>indexStartupCost = indexTotalCost * ratio"]
        TOAST_CHECK["TOAST Adjustment<br/>startupPages = numIndexPages * ratio<br/>if startupPages > heapPages && ratio < 0.5:<br/>  Apply adjustments"]
    end
    
    META --> GENERIC
    GENERIC --> PROBE_RATIO
    PROBE_RATIO --> SEQUENTIAL_ADJ
    SEQUENTIAL_ADJ --> STARTUP
    STARTUP --> TOAST_CHECK
```

### Calculation Steps

1. **Calculate probe ratio:** `ratio = ivfflat_probes / lists` (capped at 1.0)
2. **Apply sequential page cost adjustment:** Assumes that 50% of pages are accessed sequentially rather than randomly:
   ```
   costs.indexTotalCost -= 0.5 * costs.numIndexPages * (costs.spc_random_page_cost - spc_seq_page_cost)
   ```
3. **Calculate startup cost:** `costs.indexStartupCost = costs.indexTotalCost * ratio`
4. **Apply TOAST adjustment:** Similar logic to HNSW when startup pages exceed heap pages

The sequential ratio adjustment (50%) accounts for the fact that once a list is selected, its vectors are stored sequentially in page chains, allowing more efficient sequential I/O patterns.

**Sources:** [src/ivfflat.c:117-139]()

## Configuration Parameters Affecting Cost Estimation

The following runtime parameters directly influence cost estimation calculations:

### HNSW Parameters

| Parameter | Default | Impact on Cost | Reference |
|-----------|---------|----------------|-----------|
| `hnsw.ef_search` | 40 | Higher values increase `layer0TuplesMax` | [src/hnsw.c:28]() |
| `m` (build time) | 16 | Affects entry level and layer 0 calculations | [src/hnsw.c:82-83]() |

### IVFFlat Parameters

| Parameter | Default | Impact on Cost | Reference |
|-----------|---------|----------------|-----------|
| `ivfflat.probes` | 1 | Directly determines scan ratio | [src/ivfflat.c:19]() |
| `lists` (build time) | varies | Denominator in ratio calculation | [src/ivfflat.c:37-38]() |

**Sources:** [src/hnsw.c:28](), [src/hnsw.c:82-83](), [src/ivfflat.c:19](), [src/ivfflat.c:37-38]()

## Planner Decision Process

PostgreSQL's query planner compares costs from all available access methods and chooses the one with the lowest total cost. The comparison process works as follows:

```mermaid
graph TB
    subgraph "Available Paths"
        SEQ_SCAN["Sequential Scan<br/>No index, scan entire table<br/>Cost = baserel->pages * seq_page_cost"]
        HNSW_SCAN["HNSW Index Scan<br/>Uses hnswcostestimate()<br/>Cost depends on m, ef_search"]
        IVF_SCAN["IVFFlat Index Scan<br/>Uses ivfflatcostestimate()<br/>Cost depends on probes, lists"]
    end
    
    subgraph "Cost Comparison Factors"
        TABLE_SIZE["Table Size<br/>Small tables favor seq scan"]
        INDEX_SELECTIVITY["Index Selectivity<br/>How many tuples match"]
        LIMIT_CLAUSE["LIMIT Clause<br/>Reduces effective cost"]
        WHERE_FILTERS["WHERE Filters<br/>Applied after index scan"]
    end
    
    subgraph "Planner Decision"
        COMPARE["Cost Comparator<br/>Choose min(costs)"]
        FINAL_PLAN["Final Query Plan"]
        EXPLAIN["EXPLAIN output<br/>Shows chosen path and cost"]
    end
    
    SEQ_SCAN --> COMPARE
    HNSW_SCAN --> COMPARE
    IVF_SCAN --> COMPARE
    
    TABLE_SIZE --> COMPARE
    INDEX_SELECTIVITY --> COMPARE
    LIMIT_CLAUSE --> COMPARE
    WHERE_FILTERS --> COMPARE
    
    COMPARE --> FINAL_PLAN
    FINAL_PLAN --> EXPLAIN
```

### When Sequential Scan is Chosen

The planner may choose a sequential scan over an index scan in several scenarios:

1. **Small tables:** When the table is small enough that scanning all rows is faster than index overhead
2. **High selectivity:** When most rows need to be returned (e.g., large LIMIT value)
3. **Disabled index scans:** When `enable_indexscan = off` or index costs are artificially high
4. **Missing ORDER BY:** Queries without proper distance ordering cannot use indexes

### Debugging Planner Decisions

Use `EXPLAIN (ANALYZE, BUFFERS)` to see the planner's cost estimates and actual execution statistics:

```sql
EXPLAIN (ANALYZE, BUFFERS) 
SELECT * FROM items 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

Key output fields:
- **Startup Cost:** First number in `cost=X..Y`
- **Total Cost:** Second number in `cost=X..Y`
- **Buffers:** Shows actual page accesses (shared hits/reads)
- **Index Searches:** For Postgres 18+, shows number of searches performed

**Sources:** [README.md:698-703]()

## Influencing Planner Behavior

### Forcing Index Usage

To encourage the planner to use an index even when it prefers a sequential scan:

```sql
BEGIN;
SET LOCAL enable_seqscan = off;
SELECT * FROM items ORDER BY embedding <-> '[3,1,2]' LIMIT 5;
COMMIT;
```

**Note:** This is primarily useful for debugging and understanding query behavior. In production, investigate why the planner prefers sequential scan (table may be too small, statistics may be outdated, etc.).

**Sources:** [README.md:893-900]()

### Adjusting Table Statistics

Ensure PostgreSQL has accurate statistics about the table:

```sql
ANALYZE items;
```

Outdated statistics can lead to poor cost estimates and suboptimal plans.

### Improving Cost Estimates with Filters

When using WHERE filters with vector similarity queries, the improved cost estimation in v0.8.0+ helps the planner better understand the expected selectivity. The cost model accounts for filters reducing the result set, making index scans more attractive relative to sequential scans.

**Sources:** [CHANGELOG.md:15]()

## Cost Model Limitations and Considerations

### Current Limitations

1. **Hardcoded scaling factor:** HNSW uses `scalingFactor = 0.55`, which may not be optimal for all data distributions
2. **No data distribution awareness:** Cost models assume uniform data distribution
3. **Static ef_search costs:** Does not account for iterative scanning behavior
4. **Filter selectivity:** Limited ability to estimate how filters affect ANN recall

### Future Improvements

The cost estimation models could be enhanced with:
- Configurable scaling factors based on data characteristics
- Statistics on vector clustering and distribution
- Awareness of iterative scan behavior and max_scan_tuples
- Better integration with filter selectivity estimates

**Sources:** [src/hnsw.c:164-189]()

## Summary

Query planning and cost estimation in pgvector bridges PostgreSQL's generic cost framework with vector-specific index characteristics. The key principles are:

- **HNSW:** Uses logarithmic models based on graph hierarchy and ef_search
- **IVFFlat:** Uses simple ratio-based models based on list probing
- **TOAST adjustments:** Both methods account for out-of-line storage costs
- **Startup vs total:** Costs are split between startup (first row) and total (all rows)
- **Planner integration:** Costs are compared against sequential scan to choose optimal path

Understanding these cost models helps explain planner decisions and enables effective query optimization strategies.

**Sources:** [src/hnsw.c:128-226](), [src/ivfflat.c:81-146]()

---

# Page: Iterative Scanning

# Iterative Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [test/expected/hnsw_vector.out](test/expected/hnsw_vector.out)
- [test/expected/ivfflat_vector.out](test/expected/ivfflat_vector.out)
- [test/sql/hnsw_vector.sql](test/sql/hnsw_vector.sql)
- [test/sql/ivfflat_vector.sql](test/sql/ivfflat_vector.sql)

</details>



## Purpose and Scope

This document describes pgvector's iterative index scanning feature introduced in version 0.8.0. Iterative scanning addresses the challenge of getting sufficient results when combining approximate nearest neighbor (ANN) search with filtering conditions. This page covers the problem iterative scanning solves, how it operates, configuration parameters, and usage patterns for both HNSW and IVFFlat indexes.

For information about HNSW index structure and search algorithms, see [HNSW Configuration Parameters](#5.1.4). For IVFFlat index configuration, see [IVFFlat Configuration Parameters](#5.2.4). For general filtering strategies, see [Filtering Strategies](#6.3).

## The Problem: Post-Scan Filtering

With approximate indexes, pgvector applies filtering conditions (`WHERE` clauses) *after* the index scan completes. This creates a problem: if the index scan retrieves 40 candidates (for HNSW with default `ef_search=40`) but the filter eliminates 36 of them, the query returns only 4 results even if `LIMIT 10` was requested.

**Example Scenario:**
```sql
-- Table has 1000 vectors, but only 10% match category_id = 123
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 10;
```

Without iterative scanning, this query might return fewer than 10 results because:
1. Index scan retrieves 40 candidates based on `ef_search`
2. Filter (`category_id = 123`) eliminates ~90% of candidates
3. Only ~4 results pass through to the user

Sources: [README.md:420-469]()

## How Iterative Scanning Works

Iterative scanning automatically expands the index search when the initial scan returns insufficient results. The process repeats until one of these conditions is met:

1. **Target reached**: Enough results satisfy both the distance ordering and filter conditions
2. **Scan limit reached**: Maximum scan tuples/probes configured by user
3. **Index exhausted**: No more candidates available in the index

```mermaid
graph TB
    Start["Query with ORDER BY and LIMIT"]
    InitScan["Initial Index Scan<br/>(ef_search or probes)"]
    Filter["Apply WHERE Filters"]
    CheckCount{"Sufficient<br/>Results?"}
    CheckLimit{"Reached<br/>Max Limit?"}
    Expand["Expand Search<br/>(increase ef_search or probes)"]
    Return["Return Results"]
    
    Start --> InitScan
    InitScan --> Filter
    Filter --> CheckCount
    CheckCount -->|Yes| Return
    CheckCount -->|No| CheckLimit
    CheckLimit -->|Yes| Return
    CheckLimit -->|No| Expand
    Expand --> InitScan
    
    style Start fill:#f9f9f9
    style Return fill:#f9f9f9
    style Expand fill:#e8e8e8
```

**Diagram: Iterative Scan Loop**

Sources: [README.md:470-508]()

## Operating Modes

Iterative scanning supports two ordering modes that trade off between result accuracy and recall:

| Mode | HNSW Support | IVFFlat Support | Ordering Guarantee | Recall |
|------|--------------|-----------------|-------------------|--------|
| `off` | ✓ | ✓ | Exact (no iteration) | Standard |
| `strict_order` | ✓ | ✗ | Exact distance ordering | Lower |
| `relaxed_order` | ✓ | ✓ | Slightly out of order | Higher |

### Strict Order Mode

**HNSW only.** Ensures results are returned in exact distance order from the query vector. Each iteration extends the search frontier while maintaining strict ordering guarantees.

```sql
SET hnsw.iterative_scan = strict_order;
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 10;
```

Use when: Exact ordering is critical and you can accept potentially lower recall.

Sources: [README.md:476-480](), [test/sql/hnsw_vector.sql:66-68]()

### Relaxed Order Mode

**HNSW and IVFFlat.** Allows results to be slightly out of order by distance, but achieves better recall by exploring more of the index space during each iteration.

```sql
-- HNSW
SET hnsw.iterative_scan = relaxed_order;

-- IVFFlat
SET ivfflat.iterative_scan = relaxed_order;

SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 10;
```

Use when: Recall is more important than perfect ordering, especially with selective filters.

**Re-establishing Strict Ordering:**

If you need strict ordering from relaxed results, use a materialized CTE:

```sql
WITH relaxed_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    WHERE category_id = 123 
    ORDER BY distance 
    LIMIT 10
) 
SELECT * FROM relaxed_results ORDER BY distance + 0;
```

Sources: [README.md:482-496](), [test/sql/hnsw_vector.sql:70-71]()

## HNSW Iterative Scanning

HNSW iterative scanning progressively explores the graph hierarchy, expanding the candidate set at each layer until sufficient results are found.

```mermaid
graph TB
    subgraph "HNSW Iterative Scan Flow"
        Entry["HnswGetScan()"]
        InitEf["Initialize ef_search<br/>from hnsw.ef_search"]
        Search["HnswSearchLayer()<br/>Graph traversal"]
        CheckResults{"Results >=<br/>LIMIT?"}
        CheckMax{"Visited >=<br/>max_scan_tuples?"}
        IncreaseEf["Increase ef_search<br/>Continue from last state"]
        Done["Complete Scan"]
        
        Entry --> InitEf
        InitEf --> Search
        Search --> CheckResults
        CheckResults -->|Yes| Done
        CheckResults -->|No| CheckMax
        CheckMax -->|Yes| Done
        CheckMax -->|No| IncreaseEf
        IncreaseEf --> Search
    end
    
    style Entry fill:#f9f9f9
    style Done fill:#f9f9f9
    style IncreaseEf fill:#e8e8e8
```

**Diagram: HNSW Iterative Scan Implementation**

### Configuration Parameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `hnsw.iterative_scan` | `off` | `off`, `strict_order`, `relaxed_order` | Enable and configure iterative scanning mode |
| `hnsw.max_scan_tuples` | 20000 | 1 to 2147483647 | Maximum tuples to visit (approximate) |
| `hnsw.scan_mem_multiplier` | 1 | 1 to 1000 | Memory limit as multiple of `work_mem` |

**Setting Parameters:**

```sql
-- Enable strict ordering
SET hnsw.iterative_scan = strict_order;

-- Control scan limits
SET hnsw.max_scan_tuples = 50000;
SET hnsw.scan_mem_multiplier = 2;

-- Use within transaction for single query
BEGIN;
SET LOCAL hnsw.iterative_scan = relaxed_order;
SET LOCAL hnsw.max_scan_tuples = 100000;
SELECT * FROM items WHERE category_id = 123 ORDER BY embedding <-> '[3,1,2]' LIMIT 20;
COMMIT;
```

**Important Notes:**

- `hnsw.max_scan_tuples` is approximate and does not affect the initial scan (governed by `hnsw.ef_search`)
- If increasing `hnsw.max_scan_tuples` doesn't improve recall, try increasing `hnsw.scan_mem_multiplier` to allow more in-memory state
- The initial scan still uses `hnsw.ef_search` parameter

Sources: [README.md:514-530](), [test/expected/hnsw_vector.out:164-200]()

## IVFFlat Iterative Scanning

IVFFlat iterative scanning progressively probes additional inverted lists, starting from the lists closest to the query vector.

```mermaid
graph TB
    subgraph "IVFFlat Iterative Scan Flow"
        Entry["GetScanLists()"]
        InitProbes["Initialize probes<br/>from ivfflat.probes"]
        ScanLists["GetScanItems()<br/>Scan selected lists"]
        Sort["Sort candidates<br/>by distance"]
        CheckResults{"Results >=<br/>LIMIT?"}
        CheckMax{"Probes >=<br/>max_probes?"}
        AddLists["Add more lists<br/>to probe set"]
        Done["Complete Scan"]
        
        Entry --> InitProbes
        InitProbes --> ScanLists
        ScanLists --> Sort
        Sort --> CheckResults
        CheckResults -->|Yes| Done
        CheckResults -->|No| CheckMax
        CheckMax -->|Yes| Done
        CheckMax -->|No| AddLists
        AddLists --> ScanLists
    end
    
    style Entry fill:#f9f9f9
    style Done fill:#f9f9f9
    style AddLists fill:#e8e8e8
```

**Diagram: IVFFlat Iterative Scan Implementation**

### Configuration Parameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `ivfflat.iterative_scan` | `off` | `off`, `relaxed_order` | Enable iterative scanning (relaxed order only) |
| `ivfflat.max_probes` | 32768 | 1 to 32768 | Maximum lists to probe |

**Setting Parameters:**

```sql
-- Enable iterative scanning
SET ivfflat.iterative_scan = relaxed_order;

-- Control maximum probes
SET ivfflat.max_probes = 100;

-- If max_probes < ivfflat.probes, ivfflat.probes is used
SET ivfflat.probes = 10;
SET ivfflat.max_probes = 5;  -- Effectively uses 10
```

**Important Notes:**

- IVFFlat only supports `relaxed_order` mode, not `strict_order`
- If `ivfflat.max_probes` is lower than `ivfflat.probes`, the higher `ivfflat.probes` value will be used
- Initial scan still uses `ivfflat.probes` parameter

Sources: [README.md:532-540](), [test/sql/ivfflat_vector.sql:53-60](), [test/expected/ivfflat_vector.out:156-174]()

## Code Entity Mapping

The following diagram maps user-facing SQL settings to internal implementation concepts:

```mermaid
graph LR
    subgraph "SQL Configuration Space"
        HNSW_SQL["SET hnsw.iterative_scan"]
        IVF_SQL["SET ivfflat.iterative_scan"]
        HNSW_MAX["SET hnsw.max_scan_tuples"]
        IVF_MAX["SET ivfflat.max_probes"]
        HNSW_MEM["SET hnsw.scan_mem_multiplier"]
        HNSW_EF["SET hnsw.ef_search"]
        IVF_PROBES["SET ivfflat.probes"]
    end
    
    subgraph "Implementation Layer"
        HnswGetScan["HnswGetScan()"]
        HnswSearchLayer["HnswSearchLayer()"]
        GetScanLists["GetScanLists()"]
        GetScanItems["GetScanItems()"]
    end
    
    HNSW_SQL --> HnswGetScan
    HNSW_MAX --> HnswGetScan
    HNSW_MEM --> HnswGetScan
    HNSW_EF --> HnswSearchLayer
    
    IVF_SQL --> GetScanLists
    IVF_MAX --> GetScanLists
    IVF_PROBES --> GetScanLists
    
    HnswGetScan --> HnswSearchLayer
    GetScanLists --> GetScanItems
```

**Diagram: SQL Parameters to Implementation Functions**

Sources: [README.md:271-284](), [README.md:376-390]()

## Usage Patterns and Best Practices

### When to Enable Iterative Scanning

Enable iterative scanning when:

1. **Selective filters**: Your `WHERE` conditions match < 50% of rows
2. **High LIMIT values**: You need many results (LIMIT > 10)
3. **Inconsistent result counts**: Queries sometimes return fewer results than requested

Don't enable for:

1. **No filtering**: Queries without `WHERE` clauses don't benefit
2. **Low selectivity**: Filters matching > 90% of rows
3. **Performance-critical paths**: Adds overhead for expanding search

### Combining with Other Optimizations

**With Binary Quantization:**

```sql
-- First-pass approximate search with iterative scanning
SET hnsw.iterative_scan = relaxed_order;

-- Re-rank for accuracy
SELECT * FROM (
    SELECT * FROM items 
    WHERE category_id = 123
    ORDER BY binary_quantize(embedding)::bit(768) <~> binary_quantize('[1,-2,3]') 
    LIMIT 100
) 
ORDER BY embedding <=> '[1,-2,3]' 
LIMIT 10;
```

**With Distance Filters:**

Use a materialized CTE and place distance filters outside for best performance:

```sql
WITH nearest_results AS MATERIALIZED (
    SELECT id, embedding <-> '[1,2,3]' AS distance 
    FROM items 
    ORDER BY distance 
    LIMIT 20
) 
SELECT * FROM nearest_results 
WHERE distance < 5 
ORDER BY distance;
```

Sources: [README.md:500-508](), [README.md:581-601]()

## Performance Considerations

### Memory Usage

Iterative scanning maintains search state across iterations:

- **HNSW**: Keeps candidate heap and visited set in memory (limited by `work_mem * hnsw.scan_mem_multiplier`)
- **IVFFlat**: Accumulates and sorts candidates from multiple lists

Monitor memory usage:

```sql
-- Check work_mem setting
SHOW work_mem;

-- Adjust multiplier for HNSW
SET hnsw.scan_mem_multiplier = 2;
```

### Cost Estimation

The query planner may underestimate costs for iterative scans with highly selective filters. Use `EXPLAIN ANALYZE` to verify:

```sql
EXPLAIN (ANALYZE, BUFFERS) 
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 10;
```

Look for "Index Searches" in the output showing multiple iterations.

### Comparison: Modes and Index Types

| Aspect | HNSW strict_order | HNSW relaxed_order | IVFFlat relaxed_order |
|--------|-------------------|-------------------|----------------------|
| Ordering guarantee | Exact | Approximate | Approximate |
| Typical recall | Lower | Higher | Higher |
| Iteration overhead | Moderate | Lower | Lower |
| Memory per iteration | Low | Low | Moderate (sorting) |
| Best for | Critical ordering | General filtering | Heavy filtering |

Sources: [README.md:698-702](), [CHANGELOG.md:11-13]()

## Testing Iterative Scanning

### Verify Behavior

```sql
-- Create test table with category filter
CREATE TABLE test_items (
    id serial PRIMARY KEY,
    category_id int,
    embedding vector(3)
);

-- Insert data with 10% matching category
INSERT INTO test_items (category_id, embedding)
SELECT 
    CASE WHEN random() < 0.1 THEN 123 ELSE 456 END,
    ARRAY[random(), random(), random()]::vector(3)
FROM generate_series(1, 1000);

-- Create index
CREATE INDEX ON test_items USING hnsw (embedding vector_l2_ops);

-- Test without iterative scan
SET hnsw.iterative_scan = off;
SET hnsw.ef_search = 10;
SELECT COUNT(*) FROM test_items 
WHERE category_id = 123 
ORDER BY embedding <-> '[0.5,0.5,0.5]' 
LIMIT 20;
-- May return < 20 results

-- Test with iterative scan
SET hnsw.iterative_scan = relaxed_order;
SELECT COUNT(*) FROM test_items 
WHERE category_id = 123 
ORDER BY embedding <-> '[0.5,0.5,0.5]' 
LIMIT 20;
-- Should return closer to 20 results
```

Sources: [test/sql/hnsw_vector.sql:60-78](), [test/sql/ivfflat_vector.sql:47-67]()

### Debug Output

Check that iterative scanning is active:

```sql
-- HNSW
SHOW hnsw.iterative_scan;

-- IVFFlat  
SHOW ivfflat.iterative_scan;

-- Verify max scan limits
SHOW hnsw.max_scan_tuples;
SHOW ivfflat.max_probes;
```

Sources: [test/expected/hnsw_vector.out:174-196](), [test/expected/ivfflat_vector.out:156-174]()

---

# Page: Filtering Strategies

# Filtering Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents strategies for combining vector similarity search with WHERE clause filters in pgvector queries. Filtering is a common requirement when searching for nearest neighbors within a specific subset of data (e.g., "find similar items in category X"). This page covers four primary filtering strategies, their tradeoffs, and guidance for selecting the appropriate approach based on query patterns.

For information about iterative index scans that automatically expand search when filters reduce results, see [Iterative Scanning](#6.2). For re-ranking techniques that combine filtering with multiple retrieval stages, see [Re-ranking Patterns](#6.4).

---

## The Filtering Challenge

Vector similarity queries with filters present a fundamental challenge: filters reduce the candidate set, but approximate nearest neighbor (ANN) indexes scan a fixed number of candidates. When a filter matches only a small percentage of rows, the index may return fewer results than requested.

### Query Pattern

```sql
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

### Post-Filtering Behavior

With approximate vector indexes (HNSW and IVFFlat), filtering is applied **after** the index is scanned, not before. This means:

1. The index scans a fixed number of candidates based on its parameters
2. PostgreSQL applies the WHERE clause to these candidates
3. Only matching candidates are returned

If `hnsw.ef_search = 40` and the filter matches 10% of rows, only ~4 results will match on average, even if `LIMIT 5` is requested.

```mermaid
graph TB
    subgraph "Approximate Index Query Flow"
        Q["Query:<br/>WHERE category_id = 123<br/>ORDER BY distance<br/>LIMIT 5"]
        
        SCAN["Vector Index Scan<br/>(HNSW or IVFFlat)"]
        CANDIDATES["Scanned Candidates<br/>(e.g., 40 tuples)"]
        
        FILTER["Apply WHERE Filter<br/>(category_id = 123)"]
        FILTERED["Filtered Results<br/>(e.g., 4 matching)"]
        
        SORT["Sort by Distance"]
        LIMIT["Apply LIMIT 5"]
        RESULT["Return Results<br/>(only 4 available)"]
    end
    
    Q --> SCAN
    SCAN --> CANDIDATES
    CANDIDATES --> FILTER
    FILTER --> FILTERED
    FILTERED --> SORT
    SORT --> LIMIT
    LIMIT --> RESULT
    
    style CANDIDATES fill:#ffe1e1
    style FILTERED fill:#fff4e1
    style RESULT fill:#e1ffe1
```

**Diagram: Post-Filtering Query Flow**

Sources: [README.md:420-469]()

---

## Strategy 1: Exact Indexes on Filter Columns

The simplest and often most effective strategy is creating a standard PostgreSQL index on the filter column(s). This enables fast, exact nearest neighbor search when the filter matches a small percentage of rows.

### Single-Column Index

```sql
CREATE INDEX ON items (category_id);
```

For this query:
```sql
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

PostgreSQL can:
1. Use the B-tree index to quickly find all rows with `category_id = 123`
2. Scan these rows and compute exact distances
3. Return the top 5 results with perfect recall

### Multi-Column Indexes

For queries filtering on multiple columns, use multicolumn indexes:

```sql
CREATE INDEX ON items (location_id, category_id);
```

Query:
```sql
SELECT * FROM items 
WHERE location_id = 456 AND category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

### Index Types Available

PostgreSQL provides several index types for filter columns:

| Index Type | Use Case | Example |
|------------|----------|---------|
| B-tree (default) | Ordered data, range queries | `CREATE INDEX ON items (category_id)` |
| Hash | Equality comparisons only | `CREATE INDEX ON items USING hash (category_id)` |
| GIN | Array, JSONB, full-text | `CREATE INDEX ON items USING gin (tags)` |
| BRIN | Very large tables, correlated data | `CREATE INDEX ON items USING brin (created_at)` |

### When to Use Exact Indexes

This strategy works best when:
- Filter conditions match a **low percentage** of total rows (typically < 10%)
- You need **perfect recall** (exact nearest neighbor search)
- The filtered subset is small enough for sequential distance computation
- Index maintenance cost is acceptable

```mermaid
graph LR
    subgraph "Exact Index Strategy Flow"
        Q["Query with Filter"]
        
        BTREE["B-tree Index Scan<br/>on category_id"]
        ROWS["Matching Rows<br/>(small subset)"]
        
        DIST["Compute Exact Distances<br/>for all matching rows"]
        SORT["Sort by Distance"]
        RESULT["Top K Results<br/>(perfect recall)"]
    end
    
    Q --> BTREE
    BTREE --> ROWS
    ROWS --> DIST
    DIST --> SORT
    SORT --> RESULT
    
    style ROWS fill:#e1f5ff
    style RESULT fill:#e1ffe1
```

**Diagram: Exact Index Strategy Data Flow**

Sources: [README.md:428-438]()

---

## Strategy 2: Vector Indexes with Post-Filtering

When filter conditions match a **higher percentage** of rows (e.g., > 10%), approximate vector indexes can provide better performance than exact search, even with post-filtering.

### Creating a Vector Index

```sql
-- HNSW index (better recall, slower build)
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- IVFFlat index (faster build, lower recall)
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);
```

### Tuning for Post-Filtering

#### HNSW: Adjust ef_search

The `hnsw.ef_search` parameter controls how many candidates are scanned. Increase it when filters reduce results:

```sql
-- Default: scans ~40 candidates
SET hnsw.ef_search = 40;

-- For 10% filter selectivity and LIMIT 5: 40 * 0.1 = 4 results
-- Increase to scan more candidates:
SET hnsw.ef_search = 200;  -- Now: 200 * 0.1 = 20 results
```

#### IVFFlat: Adjust probes

The `ivfflat.probes` parameter controls how many inverted lists are searched:

```sql
-- Default: searches 1 list
SET ivfflat.probes = 1;

-- Increase for better recall with filters:
SET ivfflat.probes = 10;
```

### Using Iterative Scans (0.8.0+)

Starting with version 0.8.0, iterative index scans automatically expand the search when filters reduce results below the requested limit:

```sql
-- Strict ordering (exact order by distance)
SET hnsw.iterative_scan = strict_order;

-- Relaxed ordering (better recall, slightly out of order)
SET hnsw.iterative_scan = relaxed_order;
SET ivfflat.iterative_scan = relaxed_order;
```

See [Iterative Scanning](#6.2) for detailed documentation.

```mermaid
graph TB
    subgraph "Vector Index with Post-Filtering"
        Q["Query: LIMIT 5<br/>Filter: category_id = 123"]
        
        IDX["HNSW/IVFFlat Index"]
        SCAN1["Initial Scan<br/>(ef_search candidates)"]
        
        FILT1["Apply Filter"]
        COUNT1{"Enough<br/>results?"}
        
        EXPAND["Iterative Scan:<br/>Expand search<br/>(scan more candidates)"]
        
        FILT2["Apply Filter Again"]
        COUNT2{"Enough<br/>results?"}
        
        RESULT["Return Results"]
    end
    
    Q --> IDX
    IDX --> SCAN1
    SCAN1 --> FILT1
    FILT1 --> COUNT1
    COUNT1 -->|No, and iterative_scan enabled| EXPAND
    COUNT1 -->|Yes| RESULT
    EXPAND --> FILT2
    FILT2 --> COUNT2
    COUNT2 -->|No| EXPAND
    COUNT2 -->|Yes| RESULT
    
    style SCAN1 fill:#ffe1e1
    style EXPAND fill:#fff4e1
    style RESULT fill:#e1ffe1
```

**Diagram: Iterative Scan with Post-Filtering**

### When to Use Vector Indexes with Post-Filtering

This strategy works best when:
- Filter conditions match a **moderate to high percentage** of rows (> 10%)
- You can accept **approximate recall** for better performance
- Iterative scanning (0.8.0+) is enabled to handle filter selectivity
- Query latency is more important than perfect accuracy

Sources: [README.md:440-456](), [CHANGELOG.md:11-18]()

---

## Strategy 3: Partial Indexes

Partial indexes are specialized indexes that only cover rows matching a specific filter condition. They are ideal when queries consistently filter by a **small number of distinct values**.

### Creating Partial Indexes

```sql
-- Partial HNSW index for a specific category
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
WHERE (category_id = 123);

-- Partial IVFFlat index for multiple categories
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) 
WHERE (category_id IN (1, 2, 3));
```

### Advantages

1. **Smaller index size**: Only indexes relevant rows
2. **Faster queries**: Index contains only filtered subset
3. **Better cache efficiency**: Smaller index fits in memory
4. **Perfect for category-specific searches**: Each category has its own optimized index

### Query Requirements

PostgreSQL will only use a partial index when the query's WHERE clause matches the index predicate:

```sql
-- Uses the partial index
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;

-- Does NOT use the partial index (different category)
SELECT * FROM items 
WHERE category_id = 456 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

### When to Use Partial Indexes

This strategy works best when:
- Filtering by **only a few distinct values** (e.g., 3-10 categories)
- Each filtered subset is large enough to benefit from indexing
- Query patterns are predictable and consistently filter by these values
- You want to optimize for specific high-value query patterns

```mermaid
graph TB
    subgraph "Partial Index Strategy"
        DATA["Full Table<br/>(all categories)"]
        
        P1["Partial Index 1<br/>category_id = 123<br/>(HNSW on embedding)"]
        P2["Partial Index 2<br/>category_id = 456<br/>(HNSW on embedding)"]
        P3["Partial Index 3<br/>category_id = 789<br/>(HNSW on embedding)"]
        
        Q1["Query:<br/>WHERE category_id = 123"]
        Q2["Query:<br/>WHERE category_id = 456"]
        Q3["Query:<br/>WHERE category_id = 789"]
        
        R1["Fast Search<br/>(small, focused index)"]
        R2["Fast Search<br/>(small, focused index)"]
        R3["Fast Search<br/>(small, focused index)"]
    end
    
    DATA --> P1
    DATA --> P2
    DATA --> P3
    
    Q1 --> P1
    P1 --> R1
    
    Q2 --> P2
    P2 --> R2
    
    Q3 --> P3
    P3 --> R3
    
    style DATA fill:#f0f0f0
    style P1 fill:#ffe1e1
    style P2 fill:#ffe1e1
    style P3 fill:#ffe1e1
```

**Diagram: Multiple Partial Indexes by Category**

Sources: [README.md:458-462]()

---

## Strategy 4: Table Partitioning

When filtering by **many different values** (e.g., hundreds or thousands of categories), table partitioning divides the table into separate physical partitions, each with its own indexes.

### Creating Partitioned Tables

```sql
-- Create partitioned table
CREATE TABLE items (
    id bigserial,
    embedding vector(384),
    category_id int,
    content text
) PARTITION BY LIST(category_id);

-- Create partitions for specific categories
CREATE TABLE items_cat_1 PARTITION OF items FOR VALUES IN (1);
CREATE TABLE items_cat_2 PARTITION OF items FOR VALUES IN (2);
CREATE TABLE items_cat_3 PARTITION OF items FOR VALUES IN (3);
-- ... more partitions
```

### Creating Indexes on Partitions

Each partition can have its own vector index:

```sql
-- Indexes are automatically created on each partition
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops);

-- Or create indexes on individual partitions
CREATE INDEX ON items_cat_1 USING hnsw (embedding vector_l2_ops);
CREATE INDEX ON items_cat_2 USING hnsw (embedding vector_l2_ops);
```

### Query Behavior

PostgreSQL automatically routes queries to the appropriate partition(s):

```sql
-- Only scans items_cat_1 partition
SELECT * FROM items 
WHERE category_id = 1 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;

-- Scans multiple partitions if filter matches multiple values
SELECT * FROM items 
WHERE category_id IN (1, 2, 3) 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

### Advantages

1. **Partition pruning**: PostgreSQL skips irrelevant partitions
2. **Smaller indexes**: Each partition's index is smaller and faster
3. **Independent maintenance**: Rebuild/vacuum partitions individually
4. **Scalability**: Add new partitions as data grows

### When to Use Partitioning

This strategy works best when:
- Filtering by **many distinct values** (e.g., thousands of categories)
- Data naturally divides into logical segments
- You need to manage large tables (> millions of rows)
- Different partitions have different access patterns or maintenance schedules

```mermaid
graph TB
    subgraph "Partitioned Table Architecture"
        Q["Query:<br/>WHERE category_id IN (1, 2)"]
        
        PARENT["Partitioned Table: items"]
        
        P1["Partition: items_cat_1<br/>HNSW Index"]
        P2["Partition: items_cat_2<br/>HNSW Index"]
        P3["Partition: items_cat_3<br/>HNSW Index"]
        PMORE["... more partitions ..."]
        
        PRUNE["Partition Pruning<br/>(skip cat_3, cat_4, ...)"]
        
        SCAN1["Scan items_cat_1<br/>with HNSW"]
        SCAN2["Scan items_cat_2<br/>with HNSW"]
        
        MERGE["Merge Results"]
        RESULT["Top K Results"]
    end
    
    Q --> PARENT
    PARENT --> PRUNE
    
    PARENT -.->|"has partition"| P1
    PARENT -.->|"has partition"| P2
    PARENT -.->|"has partition"| P3
    PARENT -.->|"has partition"| PMORE
    
    PRUNE -->|"scan"| P1
    PRUNE -->|"scan"| P2
    PRUNE -.->|"skip"| P3
    PRUNE -.->|"skip"| PMORE
    
    P1 --> SCAN1
    P2 --> SCAN2
    
    SCAN1 --> MERGE
    SCAN2 --> MERGE
    MERGE --> RESULT
    
    style PRUNE fill:#fff4e1
    style MERGE fill:#e1ffe1
    style P3 fill:#f0f0f0
    style PMORE fill:#f0f0f0
```

**Diagram: Partitioned Table with Partition Pruning**

Sources: [README.md:464-468]()

---

## Choosing the Right Strategy

The optimal filtering strategy depends on query patterns, data distribution, and performance requirements:

### Decision Matrix

| Filter Selectivity | Distinct Values | Recommended Strategy | Notes |
|-------------------|-----------------|---------------------|--------|
| < 1% | Any | Exact index on filter column | Sequential scan of filtered rows is fast |
| 1-10% | Any | Exact index or vector index + iterative scan | Balance recall vs. performance |
| 10-50% | Any | Vector index with post-filtering | Enable iterative scan for better results |
| > 50% | Any | Vector index only | Filter has minimal impact |
| Any | 1-10 | Partial indexes | One index per common filter value |
| Any | 100-1000+ | Table partitioning | Physical data separation |

### Combined Strategies

Multiple strategies can be used together:

```sql
-- Partitioned table with partial indexes
CREATE TABLE items (embedding vector(384), category_id int, subcategory_id int) 
PARTITION BY LIST(category_id);

-- Each partition can have partial indexes
CREATE TABLE items_cat_1 PARTITION OF items FOR VALUES IN (1);
CREATE INDEX ON items_cat_1 USING hnsw (embedding vector_l2_ops) 
WHERE subcategory_id = 10;
```

### Cost-Based Selection

PostgreSQL's query planner uses cost estimation to choose between available indexes. Key factors:

1. **Estimated selectivity**: How many rows match the filter
2. **Index size**: Smaller indexes have lower scan costs
3. **Statistics**: `ANALYZE` keeps filter column statistics current
4. **Configuration**: `work_mem`, `random_page_cost` affect cost calculations

```sql
-- Update statistics for better query planning
ANALYZE items;

-- View query plan and cost estimates
EXPLAIN (ANALYZE, BUFFERS) 
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;
```

Sources: [README.md:420-469]()

---

## Implementation Details

### Filter Application Order

PostgreSQL applies filters after vector index scans, implemented in the scan handlers:

**HNSW Scan Flow:**
1. `hnswhandler` registers scan callbacks
2. `hnswbeginscan` initializes scan state
3. `hnswgettuple` retrieves candidates from graph traversal
4. PostgreSQL executor applies WHERE clause to each candidate
5. Results are sorted and limited

**IVFFlat Scan Flow:**
1. `ivfflathandler` registers scan callbacks  
2. `ivfflatbeginscan` determines which inverted lists to probe
3. `ivfflatgettuple` returns tuples from selected lists
4. PostgreSQL executor applies WHERE clause to each candidate
5. Results are sorted and limited

### Iterative Scan Integration

When iterative scans are enabled (0.8.0+), the scan functions automatically expand search:

**HNSW:**
- Tracks tuples scanned via `hnsw.max_scan_tuples` limit
- Expands `ef_search` dynamically when insufficient results
- Uses `hnsw.scan_mem_multiplier` to control memory usage

**IVFFlat:**
- Tracks probes used
- Expands number of probes up to `ivfflat.max_probes`
- Re-probes additional lists when insufficient results

### Memory Management

Filter evaluation during index scans uses:
- `work_mem`: Controls memory for sorting and result buffering
- `maintenance_work_mem`: Not used during queries (only index builds)
- Scan-specific allocations in per-query memory context

Sources: [README.md:470-541](), High-level system diagrams

---

## Performance Considerations

### Statistics and Planning

Accurate statistics are critical for the query planner to choose the right strategy:

```sql
-- Update statistics after significant data changes
ANALYZE items;

-- View filter selectivity estimates
SELECT * FROM pg_stats 
WHERE tablename = 'items' AND attname = 'category_id';
```

### Index Maintenance

Different strategies have different maintenance costs:

| Strategy | Build Time | Maintenance | Disk Space |
|----------|-----------|-------------|------------|
| Exact index (B-tree) | Fast | Low (autovacuum) | Minimal |
| Vector index (HNSW) | Slow | High (VACUUM) | High |
| Vector index (IVFFlat) | Medium | Medium | Medium |
| Partial index | Fast (smaller subset) | Low | Low per index |
| Partitioned | Parallel (per partition) | Per partition | Similar to full |

### Query-Time vs. Build-Time Tradeoffs

```sql
-- Fast queries, slow builds
CREATE INDEX ON items USING hnsw (embedding vector_l2_ops) 
WITH (m = 32, ef_construction = 128);

-- Slower queries, fast builds  
CREATE INDEX ON items USING ivfflat (embedding vector_l2_ops) 
WITH (lists = 1000);
```

### Monitoring Filter Effectiveness

```sql
-- Check how many results are filtered out
EXPLAIN (ANALYZE, BUFFERS) 
SELECT * FROM items 
WHERE category_id = 123 
ORDER BY embedding <-> '[3,1,2]' 
LIMIT 5;

-- Look for:
-- - "Rows Removed by Filter" (high = poor selectivity)
-- - "Index Scans" or "Probes" (indicates iterative scan iterations)
```

Sources: [README.md:698-709]()

---

# Page: Re-ranking Patterns

# Working with Large Vectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page covers strategies for handling high-dimensional vectors in pgvector, including dimension limits, sparse representations, and memory optimization techniques. For basic vector operations and indexing, see [Basic Vector Operations](#5.1) and [Indexing Methods](#4).

## Understanding Dimension Limits

pgvector supports different maximum dimensions depending on the vector type, each optimized for different use cases and memory constraints.

### Dimension Constraints by Type

| Vector Type | Maximum Dimensions | Element Size | Use Case |
|-------------|-------------------|--------------|-----------|
| `vector` | 16,000 | 32-bit float | Standard dense vectors |
| `halfvec` | 16,000 | 16-bit float | Memory-optimized dense vectors |
| `sparsevec` | 1,000,000,000 | 32-bit float | High-dimensional sparse data |
| `bit` | 64,000 | 1 bit | Binary quantized vectors |

The dimension limits are enforced at multiple levels in the codebase:

```mermaid
graph TD
    Input["Vector Input"]
    TypeCheck["Type-Specific Validation"]
    VectorCheck["CheckDim(dim) < 16000"]
    HalfCheck["CheckDim(dim) < 16000"]
    SparseCheck["CheckDim(dim) < 1B"]
    StorageOpt["Storage Optimization"]
    
    Input --> TypeCheck
    TypeCheck --> VectorCheck
    TypeCheck --> HalfCheck  
    TypeCheck --> SparseCheck
    VectorCheck --> StorageOpt
    HalfCheck --> StorageOpt
    SparseCheck --> StorageOpt
    
    VectorCheck -.-> VectorConst["VECTOR_MAX_DIM = 16000"]
    HalfCheck -.-> HalfConst["HALFVEC_MAX_DIM = 16000"]
    SparseCheck -.-> SparseConst["SPARSEVEC_MAX_DIM = 1B"]
```

**Sources:** [src/vector.h:4](), [src/halfvec.h:53](), [src/sparsevec.h:4](), [src/sparsevec.c:54-65]()

## Sparse Vector Architecture for Large Dimensions

For vectors with dimensions exceeding 16,000 or with many zero values, `sparsevec` provides an efficient compressed representation that stores only non-zero elements.

### Internal Memory Layout

```mermaid
graph LR
    subgraph Dense["Dense Vector Memory Layout"]
        DHeader["vl_len_, dim, unused"]
        DValues["x[0] x[1] x[2] ... x[15999]"]
        DHeader --> DValues
    end
    
    subgraph Sparse["Sparse Vector Memory Layout"]
        SHeader["vl_len_, dim, nnz, unused"]
        SIndices["indices[0] indices[1] ... indices[nnz-1]"]
        SValues["values[0] values[1] ... values[nnz-1]"]
        SHeader --> SIndices
        SIndices --> SValues
    end
    
    subgraph Example["Example: {2:1.5, 4:3.5}/5"]
        EHeader["dim=5, nnz=2"]
        EIndices["indices=[1,3]"]
        EValues["values=[1.5,3.5]"]
        EHeader --> EIndices
        EIndices --> EValues
    end
```

**Sources:** [src/sparsevec.h:15-22](), [src/sparsevec.h:26-36]()

### Sparse Vector Creation and Validation

The sparse vector implementation includes comprehensive validation to maintain data integrity:

```mermaid
graph TD
    Input["Sparse Vector Input '{2:1.5,4:3.5}/5'"]
    Parse["sparsevec_in()"]
    ValidateFormat["Parse Format Validation"]
    ValidateDim["CheckDim(dim)"]
    ValidateNnz["CheckNnz(nnz, dim)"]
    ValidateIndices["CheckIndex() for each"]
    ValidateValues["CheckElement() for each"]
    Sort["qsort(CompareIndices)"]
    Create["InitSparseVector()"]
    
    Input --> Parse
    Parse --> ValidateFormat
    ValidateFormat --> ValidateDim
    ValidateDim --> ValidateNnz
    ValidateNnz --> ValidateIndices
    ValidateIndices --> ValidateValues
    ValidateValues --> Sort
    Sort --> Create
    
    ValidateDim -.-> DimCheck["1 ≤ dim ≤ 1B"]
    ValidateNnz -.-> NnzCheck["0 ≤ nnz ≤ 16000 ∧ nnz ≤ dim"]
    ValidateIndices -.-> IdxCheck["Sorted, unique, 0-based"]
    ValidateValues -.-> ValCheck["Finite, non-zero"]
```

**Sources:** [src/sparsevec.c:54-87](), [src/sparsevec.c:92-116](), [src/sparsevec.c:187-389]()

## Memory Optimization Strategies

### Dense vs Sparse Memory Usage

The choice between dense and sparse representations depends on the sparsity ratio and dimension count:

| Scenario | Dense Memory | Sparse Memory | Recommendation |
|----------|-------------|---------------|----------------|
| 1000D, 5% sparse | 4KB | ~200B + overhead | Use `sparsevec` |
| 1000D, 50% sparse | 4KB | ~2KB + overhead | Use `vector` |
| 100,000D, 1% sparse | 400KB | ~4KB + overhead | Use `sparsevec` |
| 100,000D, 20% sparse | 400KB | ~80KB + overhead | Use `sparsevec` |

### Half-Precision Optimization

For dense vectors where memory is constrained, `halfvec` provides 50% memory reduction:

```mermaid
graph LR
    subgraph MemComp["Memory Comparison (1000D vector)"]
        Vector["vector: 4KB\n(32-bit × 1000)"]
        HalfVec["halfvec: 2KB\n(16-bit × 1000)"]
        Sparse50["sparsevec (5%): ~200B\n(indices + values)"]
        Sparse500["sparsevec (50%): ~2KB\n(indices + values)"]
    end
    
    Vector -.-> HalfVec
    HalfVec -.-> Sparse50
    Sparse50 -.-> Sparse500
```

**Sources:** [src/halfvec.h:55](), [src/vector.h:6](), [src/sparsevec.h:26-30]()

## Vector Type Selection Logic

### Decision Tree for Large Vectors

```mermaid
graph TD
    Start["High-Dimensional Vector"]
    CheckDim{"Dimensions > 16,000?"}
    CheckSparsity{"Sparsity < 20%?"}
    CheckMemory{"Memory constrained?"}
    CheckPrecision{"Need full precision?"}
    
    UseSparse["Use sparsevec"]
    UseVector["Use vector"]
    UseHalfvec["Use halfvec"]
    Error["Not supported\n(use sparsevec)"]
    
    Start --> CheckDim
    CheckDim -->|Yes| CheckSparsity
    CheckDim -->|No| CheckMemory
    CheckSparsity -->|Yes| UseSparse
    CheckSparsity -->|No| Error
    CheckMemory -->|Yes| CheckPrecision
    CheckMemory -->|No| UseVector
    CheckPrecision -->|Yes| UseVector
    CheckPrecision -->|No| UseHalfvec
```

**Sources:** [src/sparsevec.c:598-605](), [src/sparsevec.c:641-648]()

## Conversion Between Vector Types

pgvector provides seamless conversion between vector types to optimize for different use cases:

### Conversion Function Mapping

```mermaid
graph LR
    subgraph Conversions["Type Conversion Functions"]
        ArrayToVector["array_to_vector()"]
        VectorToSparse["vector_to_sparsevec()"]
        HalfToSparse["halfvec_to_sparsevec()"] 
        ArrayToSparse["array_to_sparsevec()"]
        VectorToHalf["vector_to_halfvec()"]
        HalfToVector["halfvec_to_vector()"]
    end
    
    subgraph Types["Vector Types"]
        Array["PostgreSQL Array"]
        Vector["vector"]
        HalfVec["halfvec"] 
        SparseVec["sparsevec"]
    end
    
    Array --> ArrayToVector
    Array --> ArrayToSparse
    Vector --> VectorToSparse
    Vector --> VectorToHalf
    HalfVec --> HalfToSparse
    HalfVec --> HalfToVector
    
    ArrayToVector --> Vector
    VectorToSparse --> SparseVec
    HalfToSparse --> SparseVec
    ArrayToSparse --> SparseVec
    VectorToHalf --> HalfVec
    HalfToVector --> Vector
```

**Sources:** [src/sparsevec.c:586-624](), [src/sparsevec.c:629-667](), [src/sparsevec.c:672-798]()

## Performance Characteristics

### Distance Computation Complexity

The sparse vector implementation optimizes distance calculations by leveraging the sorted index structure:

| Operation | Dense O(n) | Sparse O(nnz₁ + nnz₂) | Optimization |
|-----------|------------|------------------------|---------------|
| L2 Distance | O(n) | O(nnz₁ + nnz₂) | Skip zero comparisons |
| Inner Product | O(n) | O(min(nnz₁, nnz₂)) | Early termination |
| Cosine Distance | O(n) | O(nnz₁ + nnz₂) | Separate norm calculation |

### Sparse Distance Algorithm Structure

```mermaid
graph TD
    Start["SparsevecL2SquaredDistance()"]
    InitLoop["for i in a->nnz"]
    FindMatch["Search b for a->indices[i]"]
    UpdatePos["Update bpos for next search"]
    CalcDiff["Calculate difference"]
    AddRemaining["Add remaining b values"]
    
    Start --> InitLoop
    InitLoop --> FindMatch
    FindMatch --> UpdatePos
    UpdatePos --> CalcDiff
    CalcDiff --> InitLoop
    InitLoop --> AddRemaining
    
    FindMatch -.-> OptimizationNote["Optimization: Start search\nfrom bpos (sorted indices)"]
```

**Sources:** [src/sparsevec.c:804-846](), [src/sparsevec.c:882-913]()

## Best Practices for Large Vectors

### 1. Choose Appropriate Type Based on Use Case

- **Embeddings from neural networks (≤16K dims)**: Use `vector` for full precision or `halfvec` for memory optimization
- **TF-IDF or BoW vectors (>16K dims, sparse)**: Use `sparsevec` 
- **Binary features or quantized embeddings**: Use `bit` vectors

### 2. Leverage Sparse Vector Features

- Store only non-zero elements to minimize memory usage
- Take advantage of optimized distance functions that skip zero computations
- Use array-to-sparse conversion for preprocessing: `array_to_sparsevec()`

### 3. Index Strategy for Large Vectors

For sparse vectors exceeding typical index limits, consider:
- Using HNSW indexes with appropriate `ef_construction` and `m` parameters
- IVFFlat may be less effective for very high-dimensional sparse data
- Sequential scans may be competitive for small result sets

**Sources:** [src/sparsevec.c:138-151](), [test/sql/cast.sql:41-82](), [test/expected/cast.out:143-278]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page covers advanced technical topics for pgvector including parallel index building with shared memory, VACUUM operations and graph repair, binary quantization for compression, CPU optimization with runtime dispatch, and memory management strategies. For basic index configuration, see [Index Methods](#5). For query optimization techniques, see [Query Optimization](#6).

---

## Parallel Index Building

Parallel index building allows multiple PostgreSQL worker processes to collaborate on constructing HNSW and IVFFlat indexes. This significantly reduces build time for large datasets by distributing heap scanning and graph construction across workers.

### Parallel Build Architecture

```mermaid
graph TB
    subgraph "Leader Process"
        LEADER[Leader Process<br/>hnswbuild / ivfflatbuild]
        LEADER_CTX[HnswLeader struct<br/>coordinates workers]
        WAIT[ParallelHeapScan<br/>wait for workers]
    end
    
    subgraph "Shared Memory Area"
        SHARED[HnswShared struct<br/>hnswshared]
        GRAPH[HnswGraph graphData<br/>lock, head, entryPoint<br/>allocatorLock]
        PARALLEL_SCAN[ParallelTableScanDesc<br/>heap scan coordination]
        AREA[hnswarea<br/>contiguous memory block<br/>relative pointers]
    end
    
    subgraph "Worker Process 1"
        WORKER1[HnswParallelBuildMain]
        WORKER1_STATE[HnswBuildState<br/>private state]
    end
    
    subgraph "Worker Process 2"
        WORKER2[HnswParallelBuildMain]
        WORKER2_STATE[HnswBuildState<br/>private state]
    end
    
    subgraph "Graph Structure"
        ELEMENTS[HnswElement nodes<br/>with LWLock per element]
        NEIGHBORS[HnswNeighborArray<br/>neighbor connections]
        RELPTR[Relative Pointers<br/>offsets from hnswarea]
    end
    
    LEADER --> LEADER_CTX
    LEADER_CTX --> SHARED
    SHARED --> GRAPH
    SHARED --> PARALLEL_SCAN
    GRAPH --> AREA
    
    WORKER1 --> WORKER1_STATE
    WORKER2 --> WORKER2_STATE
    WORKER1_STATE --> SHARED
    WORKER2_STATE --> SHARED
    
    AREA --> ELEMENTS
    ELEMENTS --> NEIGHBORS
    ELEMENTS --> RELPTR
    
    PARALLEL_SCAN --> WORKER1
    PARALLEL_SCAN --> WORKER2
    
    LEADER --> WAIT
    WAIT -.->|workersdonecv| WORKER1
    WAIT -.->|workersdonecv| WORKER2
```

**Sources:** [src/hnswbuild.c:1-836](), [src/hnsw.h:210-240]()

### Shared Memory Layout

The parallel build uses a large contiguous shared memory area to hold the graph during construction. All pointers within the graph are stored as relative pointers (offsets from the base address) to work correctly across different process address spaces.

| Component | Type | Purpose |
|-----------|------|---------|
| `HnswShared` | Fixed struct | Coordination data, heap/index OIDs, worker status |
| `ParallelTableScanDesc` | Scan state | Coordinates heap scanning across workers |
| `hnswarea` | Memory block | Actual graph data with relative pointers |
| `HnswGraph` | Graph metadata | Entry point, memory tracking, locks |

**Key Functions:**
- `_hnswbuild()` [src/hnswbuild.c:836-1033]() - Main build entry point
- `BeginParallelHnswBuild()` [src/hnswbuild.c:1058-1173]() - Setup parallel context
- `HnswParallelBuildMain()` [src/hnswbuild.c:811-873]() - Worker main function
- `InitGraph()` [src/hnswbuild.c:601-618]() - Initialize graph structures

**Sources:** [src/hnswbuild.c:210-240](), [src/hnsw.h:188-245]()

### Relative Pointer System

To support shared memory that maps to different addresses in each worker process, pgvector uses relative pointers stored as offsets:

```mermaid
graph LR
    subgraph "Worker Process 1"
        BASE1["hnswarea base:<br/>0x7f1234000000"]
        PTR1["element->value<br/>offset: 0x1000"]
        ACCESS1["HnswPtrAccess<br/>base + offset"]
    end
    
    subgraph "Worker Process 2"
        BASE2["hnswarea base:<br/>0x7f5678000000"]
        PTR2["element->value<br/>offset: 0x1000"]
        ACCESS2["HnswPtrAccess<br/>base + offset"]
    end
    
    subgraph "Shared Memory"
        DATA["Actual data at<br/>offset 0x1000"]
    end
    
    BASE1 --> ACCESS1
    PTR1 --> ACCESS1
    ACCESS1 --> DATA
    
    BASE2 --> ACCESS2
    PTR2 --> ACCESS2
    ACCESS2 --> DATA
```

**Pointer Macros:**
- `HnswPtrStore(base, hp, value)` - Store pointer as offset [src/hnsw.h:102]()
- `HnswPtrAccess(base, hp)` - Access pointer from offset [src/hnsw.h:101]()
- `HnswPtrIsNull(base, hp)` - Check if pointer is null [src/hnsw.h:103]()

**Sources:** [src/hnsw.h:100-108](), [src/hnswbuild.c:1-36]()

### Element Locking Strategy

Each `HnswElement` in the graph has its own `LWLock` to allow concurrent access during parallel builds. Workers acquire element locks when reading or modifying neighbors or heap TIDs.

**Lock Types:**
- **Element Lock** (`element->lock`) - Protects neighbors and heaptids [src/hnsw.h:153]()
- **Entry Lock** (`graph->entryLock`) - Protects entry point updates [src/hnsw.h:196]()
- **Entry Wait Lock** (`graph->entryWaitLock`) - Serializes entry point updates [src/hnsw.h:197]()
- **Allocator Lock** (`graph->allocatorLock`) - Protects memory allocation [src/hnsw.h:201]()
- **Flush Lock** (`graph->flushLock`) - Coordinates transition to on-disk phase [src/hnsw.h:206]()

**Sources:** [src/hnswbuild.c:429-471](), [src/hnsw.h:138-154]()

### Memory Allocator

The parallel build uses a custom allocator that tracks memory usage and triggers the switch from in-memory to on-disk phase when `maintenance_work_mem` is exceeded.

**Allocator Functions:**
- `HnswMemoryContextAlloc()` [src/hnswbuild.c:633-642]() - Non-parallel builds
- `HnswSharedMemoryAlloc()` [src/hnswbuild.c:647-655]() - Parallel builds

The allocator increments `graph->memoryUsed` and when it reaches `graph->memoryTotal`, the leader process flushes the graph to disk:

```mermaid
graph TB
    INSERT[InsertTuple]
    CHECK{memoryUsed >= memoryTotal?}
    ACQUIRE[Acquire allocatorLock]
    ELEMENT[Allocate HnswElement]
    VALUE[Allocate value data]
    RELEASE[Release allocatorLock]
    FLUSH[FlushPages]
    ONDISK[HnswInsertTupleOnDisk]
    
    INSERT --> ACQUIRE
    ACQUIRE --> CHECK
    CHECK -->|No| ELEMENT
    ELEMENT --> VALUE
    VALUE --> RELEASE
    CHECK -->|Yes| FLUSH
    FLUSH --> ONDISK
```

**Sources:** [src/hnswbuild.c:476-564](), [src/hnswbuild.c:294-307]()

---

## Index Maintenance and VACUUM

pgvector implements custom VACUUM operations for both HNSW and IVFFlat indexes to reclaim space from deleted tuples while maintaining index integrity.

### HNSW Three-Pass Vacuum Algorithm

HNSW uses a sophisticated three-pass algorithm to safely delete elements while repairing the graph structure:

```mermaid
graph TB
    START[hnswbulkdelete]
    
    subgraph "Pass 1: RemoveHeapTids"
        SCAN1[Scan all pages]
        CHECK1{callback returns true?}
        REMOVE1[Remove heap TID]
        MARK1[Mark element for deletion<br/>if no heap TIDs remain]
        HASH1[Add to deleted hash table]
        TRACK1[Track highest non-entry point]
    end
    
    subgraph "Pass 2: RepairGraph"
        WAIT[Wait for in-flight inserts<br/>HNSW_UPDATE_LOCK]
        ENTRY[RepairGraphEntryPoint]
        SCAN2[Scan all pages]
        CHECK2{NeedsUpdated?}
        REPAIR[RepairGraphElement<br/>HnswFindElementNeighbors]
        UPDATE2[HnswUpdateNeighborsOnDisk]
    end
    
    subgraph "Pass 3: MarkDeleted"
        WAIT2[Wait for index scans<br/>HNSW_SCAN_LOCK]
        SCAN3[Scan all pages]
        CHECK3{heaptids empty?}
        OVERWRITE[Overwrite element<br/>etup->deleted = 1]
        CLEAR[Clear neighbor connections]
        VERSION[Increment version]
    end
    
    START --> SCAN1
    SCAN1 --> CHECK1
    CHECK1 -->|Yes| REMOVE1
    REMOVE1 --> MARK1
    MARK1 --> HASH1
    HASH1 --> TRACK1
    CHECK1 -->|No| SCAN1
    
    TRACK1 --> WAIT
    WAIT --> ENTRY
    ENTRY --> SCAN2
    SCAN2 --> CHECK2
    CHECK2 -->|Yes| REPAIR
    REPAIR --> UPDATE2
    UPDATE2 --> SCAN2
    CHECK2 -->|No| SCAN2
    
    SCAN2 --> WAIT2
    WAIT2 --> SCAN3
    SCAN3 --> CHECK3
    CHECK3 -->|Yes| OVERWRITE
    OVERWRITE --> CLEAR
    CLEAR --> VERSION
    VERSION --> SCAN3
    CHECK3 -->|No| SCAN3
```

**Sources:** [src/hnswvacuum.c:621-641]()

### Pass 1: Remove Heap TIDs

The first pass removes deleted heap TIDs from element tuples and builds a hash table of elements that need to be deleted.

**Key Operations:**
- Iterate through all pages starting from `HNSW_HEAD_BLKNO` [src/hnswvacuum.c:51]()
- For each element tuple, call `callback()` on each heap TID [src/hnswvacuum.c:87]()
- Remove heap TIDs where callback returns true [src/hnswvacuum.c:88-91]()
- Add elements with no remaining heap TIDs to `deleted` hash table [src/hnswvacuum.c:116-119]()
- Track the highest level non-entry point element [src/hnswvacuum.c:121-128]()

**Data Structure:**
```c
typedef struct HnswVacuumState {
    Relation index;
    IndexBulkDeleteResult *stats;
    IndexBulkDeleteCallback callback;
    void *callback_state;
    int m;
    int efConstruction;
    HnswSupport support;
    struct tidhash_hash *deleted;  // Hash table of deleted elements
    BufferAccessStrategy bas;
    HnswNeighborTuple ntup;
    HnswElementData highestPoint;  // Highest non-entry point
    MemoryContext tmpCtx;
} HnswVacuumState;
```

**Sources:** [src/hnswvacuum.c:34-140](), [src/hnsw.h:385-408]()

### Pass 2: Repair Graph

The second pass repairs the graph structure by finding new neighbors for elements that have connections to deleted nodes.

**Entry Point Repair:**
1. Acquire `HNSW_UPDATE_LOCK` to prevent concurrent inserts [src/hnswvacuum.c:278]()
2. Check if entry point is deleted [src/hnswvacuum.c:289]()
3. If deleted, replace with highest point [src/hnswvacuum.c:296]()
4. Otherwise, repair entry point with highest point as temporary entry [src/hnswvacuum.c:308-314]()

**Element Repair:**
1. Scan all pages and load elements into memory [src/hnswvacuum.c:360-384]()
2. For each element, check if any neighbors point to deleted elements [src/hnswvacuum.c:145-186]()
3. If repairs needed, call `HnswFindElementNeighbors()` to find new neighbors [src/hnswvacuum.c:215]()
4. Update neighbor tuples on disk [src/hnswvacuum.c:221-236]()
5. Update bidirectional connections with `HnswUpdateNeighborsOnDisk()` [src/hnswvacuum.c:239]()

**Sources:** [src/hnswvacuum.c:189-439]()

### Pass 3: Mark Deleted

The final pass marks elements as deleted after ensuring no in-flight index scans can see them.

**Safety Mechanism:**
- Acquire `HNSW_SCAN_LOCK` in exclusive mode [src/hnswvacuum.c:457]()
- This ensures all index scans started before this point have completed
- Index scans started after this point will not see deleted elements

**Deletion Process:**
1. Use `LockBufferForCleanup()` to ensure no other backends pin the page [src/hnswvacuum.c:478]()
2. Set `etup->deleted = 1` [src/hnswvacuum.c:531]()
3. Zero out element data [src/hnswvacuum.c:532]()
4. Clear all neighbor connections [src/hnswvacuum.c:535-536]()
5. Increment version number to detect stale reads [src/hnswvacuum.c:541-544]()

**Sources:** [src/hnswvacuum.c:444-573]()

### IVFFlat Vacuum

IVFFlat uses a simpler single-pass vacuum since it doesn't maintain a graph structure:

```mermaid
graph TB
    START[ivfflatbulkdelete]
    LISTS[Iterate over list pages]
    ENTRIES[Iterate over entry pages]
    CHECK{callback<br/>returns true?}
    DELETE[Add to deletable array]
    MULTI[PageIndexMultiDelete]
    UPDATE[IvfflatUpdateList<br/>set insertPage]
    
    START --> LISTS
    LISTS --> ENTRIES
    ENTRIES --> CHECK
    CHECK -->|Yes| DELETE
    DELETE --> MULTI
    MULTI --> UPDATE
    CHECK -->|No| ENTRIES
```

**Key Differences:**
- No graph repair needed - entries are independent [src/ivfvacuum.c:88-102]()
- Uses `PageIndexMultiDelete()` to remove tuples [src/ivfvacuum.c:114]()
- Updates list metadata to point to first page with free space [src/ivfvacuum.c:129-133]()

**Sources:** [src/ivfvacuum.c:15-161]()

---

## Binary Quantization

Binary quantization converts floating-point vectors to binary (1-bit) representation, reducing storage by up to 32x while maintaining reasonable recall for some workloads.

### Quantization Process

```mermaid
graph LR
    subgraph "Input"
        VECTOR["vector: [1.5, -2.3, 0.8, -0.5]<br/>4 * 4 bytes = 16 bytes"]
    end
    
    subgraph "binary_quantize Function"
        SIGN["Sign extraction<br/>value >= 0 ? 1 : 0"]
    end
    
    subgraph "Output"
        BIT["bit: 1010<br/>4 bits = 0.5 bytes"]
    end
    
    VECTOR --> SIGN
    SIGN --> BIT
```

The `binary_quantize()` function converts each element to a single bit based on its sign:
- Positive or zero values → 1
- Negative values → 0

**Function Signature:**
```sql
binary_quantize(vector) → bit
binary_quantize(halfvec) → bit
```

**Usage Example from README:**
```sql
-- Create index with binary quantization
CREATE INDEX ON items USING hnsw ((binary_quantize(embedding)::bit(3)) bit_hamming_ops);

-- Query with Hamming distance
SELECT * FROM items 
ORDER BY binary_quantize(embedding)::bit(3) <~> binary_quantize('[1,-2,3]') 
LIMIT 5;
```

**Sources:** [README.md:581-601](), [src/hnsw.h:15-16]()

### Re-ranking Strategy

Binary quantization trades recall for speed. To improve recall, use a two-stage approach:

1. **First Stage:** Query binary index to get candidate set (e.g., LIMIT 20)
2. **Second Stage:** Re-rank candidates using original vectors (LIMIT 5)

```mermaid
graph TB
    QUERY[Query vector<br/>'[1,-2,3]']
    QUANTIZE[binary_quantize]
    BIT_QUERY[Binary query<br/>bit '101']
    
    subgraph "Stage 1: Binary Index Scan"
        INDEX[HNSW binary index]
        HAMMING[Hamming distance<br/><~> operator]
        CANDIDATES[Top 20 candidates]
    end
    
    subgraph "Stage 2: Re-ranking"
        ORIGINAL[Original vectors]
        COSINE[Cosine distance<br/><=> operator]
        FINAL[Top 5 results]
    end
    
    QUERY --> QUANTIZE
    QUANTIZE --> BIT_QUERY
    BIT_QUERY --> INDEX
    INDEX --> HAMMING
    HAMMING --> CANDIDATES
    CANDIDATES --> ORIGINAL
    ORIGINAL --> COSINE
    COSINE --> FINAL
```

**SQL Pattern:**
```sql
SELECT * FROM (
    SELECT * FROM items 
    ORDER BY binary_quantize(embedding)::bit(3) <~> binary_quantize('[1,-2,3]') 
    LIMIT 20
) ORDER BY embedding <=> '[1,-2,3]' LIMIT 5;
```

**Sources:** [README.md:596-601]()

### Storage Comparison

| Type | Dimensions | Storage per Vector | Example |
|------|------------|-------------------|---------|
| `vector(1536)` | 1536 | 6,152 bytes | OpenAI embeddings |
| `halfvec(1536)` | 1536 | 3,080 bytes | 50% reduction |
| `bit(1536)` | 1536 | 200 bytes | 97% reduction |

**Calculation:**
- `vector`: 4 bytes/dimension + 8 bytes overhead = 1536 * 4 + 8 = 6,152 bytes
- `halfvec`: 2 bytes/dimension + 8 bytes overhead = 1536 * 2 + 8 = 3,080 bytes
- `bit`: 1 bit/dimension + 8 bytes overhead = 1536 / 8 + 8 = 200 bytes

**Sources:** [README.md:949-1044]()

---

## CPU Optimization and Dispatching

pgvector uses runtime CPU feature detection and function dispatching to leverage SIMD instructions when available, significantly improving distance calculation performance.

### Runtime Dispatch Architecture

```mermaid
graph TB
    subgraph "Initialization"
        INIT[_PG_init hook]
        DETECT[CheckCpuFeatures]
        CPUID[CPUID instruction<br/>or /proc/cpuinfo]
        FLAGS[Set feature flags<br/>sse2, avx, avx512]
    end
    
    subgraph "Distance Function Selection"
        CALL[l2_distance call]
        DISPATCH{CPU features?}
        AVX512["vector_l2_distance_avx512"]
        AVX["vector_l2_distance_avx"]
        SSE2["vector_l2_distance_sse2"]
        GENERIC["vector_l2_distance_generic"]
    end
    
    subgraph "SIMD Implementation"
        LOAD[Load vectors into<br/>SIMD registers]
        COMPUTE[Parallel computation<br/>4-16 elements at once]
        REDUCE[Horizontal sum]
    end
    
    INIT --> DETECT
    DETECT --> CPUID
    CPUID --> FLAGS
    
    CALL --> DISPATCH
    DISPATCH -->|AVX-512| AVX512
    DISPATCH -->|AVX| AVX
    DISPATCH -->|SSE2| SSE2
    DISPATCH -->|None| GENERIC
    
    AVX512 --> LOAD
    AVX --> LOAD
    SSE2 --> LOAD
    LOAD --> COMPUTE
    COMPUTE --> REDUCE
```

**Feature Detection:**
- On Linux x86-64: CPU feature detection at module load [CHANGELOG.md:54]()
- Features checked: SSE2, AVX, AVX-512
- Falls back to generic implementation if features unavailable

**Sources:** [CHANGELOG.md:54](), [README.md:1112-1119]()

### Compilation Flags

Different optimization strategies for different deployment scenarios:

**Development/Native Build:**
```bash
make
# Uses -march=native for maximum performance
# Compiles code optimized for the build machine's CPU
```

**Portable Build:**
```bash
make OPTFLAGS=""
# Removes CPU-specific optimizations
# Produces portable binary that works on any x86-64 CPU
```

**Docker Build:**
- Uses `OPTFLAGS=""` by default [README.md:1118]()
- Ensures images work across different CPU architectures
- Runtime dispatch provides optimization without build-time CPU detection

**Sources:** [README.md:1111-1119](), [src/hnswbuild.c:1-36]()

### Performance Impact

SIMD optimizations significantly improve distance calculation performance:

| Operation | CPU Features | Relative Performance |
|-----------|--------------|---------------------|
| L2 Distance | Generic | 1.0x baseline |
| L2 Distance | SSE2 | ~2-3x faster |
| L2 Distance | AVX | ~4-5x faster |
| L2 Distance | AVX-512 | ~8-10x faster |

**Impact on Index Operations:**
- **Build Time:** Distance calculations dominate HNSW build time, so SIMD provides significant speedup
- **Query Time:** Each query requires multiple distance calculations during graph traversal
- **Insert Performance:** Similar to queries, inserts benefit from faster distance calculations

**Sources:** [CHANGELOG.md:54]()

---

## Memory Management

pgvector employs several memory management strategies to handle large indexes efficiently while staying within PostgreSQL's memory limits.

### Maintenance Work Memory

The `maintenance_work_mem` parameter controls memory available for index builds:

```mermaid
graph TB
    subgraph "Memory Phases"
        START[Start index build]
        INMEM[In-Memory Phase<br/>Graph in maintenance_work_mem]
        CHECK{Memory<br/>exceeded?}
        NOTICE[Show notice to user]
        FLUSH[FlushPages to disk]
        ONDISK[On-Disk Phase<br/>Insert one-by-one]
    end
    
    subgraph "Memory Tracking"
        GRAPH[HnswGraph]
        TRACK[memoryUsed vs memoryTotal]
        ALLOC[HnswAllocator]
        INCREMENT[Increment on each allocation]
    end
    
    START --> INMEM
    INMEM --> CHECK
    CHECK -->|Yes| NOTICE
    NOTICE --> FLUSH
    FLUSH --> ONDISK
    CHECK -->|No| INMEM
    
    GRAPH --> TRACK
    TRACK --> ALLOC
    ALLOC --> INCREMENT
    INCREMENT --> CHECK
```

**Configuration:**
```sql
-- Set before index build
SET maintenance_work_mem = '8GB';

-- Check current value
SHOW maintenance_work_mem;
```

**Memory Usage Tracking:**
- Non-parallel: `MemoryContextMemAllocated()` [src/hnswbuild.c:639]()
- Parallel: Manual tracking in `graph->memoryUsed` [src/hnswbuild.c:653]()
- Threshold: `graph->memoryTotal` = `maintenance_work_mem * 1024` [src/hnswbuild.c:701]()

**Sources:** [README.md:288-304](), [src/hnswbuild.c:476-537]()

### Memory Context Strategy

pgvector uses multiple memory contexts to organize allocations and enable efficient cleanup:

**Build Phase Contexts:**

| Context | Type | Purpose | Lifespan |
|---------|------|---------|----------|
| `graphCtx` | Generation | Holds entire graph during in-memory phase | Until flush or build end |
| `tmpCtx` | AllocSet | Temporary allocations per tuple | Reset after each tuple |
| `updateCtx` | Generation | Neighbor update operations during insert | Reset after each neighbor update |

**Generation Context:**
- Used for graph and update contexts [src/hnswbuild.c:706-711]()
- Efficient for many small allocations
- Better memory reuse than AllocSet for this workload

**AllocSet Context:**
- Used for temporary context [src/hnswbuild.c:712-714]()
- Frequent resets to prevent memory bloat
- Holds intermediate calculations

**Sources:** [src/hnswbuild.c:706-721](), [src/hnswinsert.c:549-554]()

### TOAST Storage

PostgreSQL's TOAST (The Oversized-Attribute Storage Technique) mechanism handles large vectors:

**Storage Modes:**
- **EXTERNAL** (default): Vectors stored out-of-line, compressed [README.md:73]()
- **PLAIN**: Vectors stored inline, no compression [README.md:918-920]()

**Impact on Query Planning:**
```sql
-- Default behavior (EXTERNAL)
-- Sequential scans may appear slower due to TOAST overhead

-- Force inline storage
ALTER TABLE items ALTER COLUMN embedding SET STORAGE PLAIN;

-- This helps parallel scans by improving cost estimation
SET min_parallel_table_scan_size = 1;
SET parallel_setup_cost = 1;
```

**Planner Consideration:**
- PostgreSQL planner doesn't account for TOAST in cost estimates [README.md:906]()
- This can make serial scans appear cheaper than parallel scans
- Setting storage to PLAIN helps, but uses more space

**Sources:** [README.md:904-920](), [CHANGELOG.md:73]()

### Scan Memory Management

For iterative index scans, memory usage is controlled by configuration parameters:

**HNSW Parameters:**
```sql
-- Maximum tuples to visit (approximate)
SET hnsw.max_scan_tuples = 20000;

-- Memory multiplier for discarded heap
SET hnsw.scan_mem_multiplier = 2;  -- Multiple of work_mem
```

**IVFFlat Parameters:**
```sql
-- Maximum lists to probe
SET ivfflat.max_probes = 100;
```

**Memory Usage:**
- Visited hash table: Stores visited element IDs [src/hnswutils.c:666-674]()
- Discarded heap: Stores candidates not returned in first iteration [src/hnswutils.c:843-844]()
- Size controlled by `work_mem * hnsw.scan_mem_multiplier` [README.md:524-530]()

**Sources:** [README.md:516-540](), [src/hnsw.h:110-114]()

### Buffer Access Strategy

VACUUM operations use a dedicated buffer access strategy to avoid polluting the buffer cache:

```c
BufferAccessStrategy bas = GetAccessStrategy(BAS_BULKREAD);
buf = ReadBufferExtended(index, MAIN_FORKNUM, blkno, RBM_NORMAL, bas);
```

**Purpose:**
- Prevents VACUUM from evicting useful pages from shared buffers
- Uses ring buffer strategy to limit cache impact
- Essential for large indexes where VACUUM would otherwise flush entire buffer cache

**Sources:** [src/hnswvacuum.c:40](), [src/hnswvacuum.c:591](), [src/ivfvacuum.c:21]()

---

# Page: Parallel Index Building

# Parallel Index Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)

</details>



This document details the parallel build mechanisms for both HNSW and IVFFlat indexes in pgvector. Parallel builds allow the index creation process to leverage multiple worker processes to reduce build time for large datasets. For information about the sequential build process, see sections [5.1.2](#5.1.2) and [5.2.2](#5.2.2). For general index building configuration, see [7.5](#7.5).

## Overview

Both HNSW and IVFFlat indexes support parallel builds using PostgreSQL's parallel table scan infrastructure. The build process divides the work of reading and processing table rows across multiple worker processes. Each index type has different parallelization strategies:

- **HNSW**: Workers collaborate to build a single in-memory graph in shared memory, with fine-grained locking per element
- **IVFFlat**: Workers independently scan and sort tuples, then the leader merges the results

Parallel builds are controlled by PostgreSQL's `max_parallel_maintenance_workers` setting and are automatically enabled when beneficial based on table size.

Sources: [src/hnswbuild.c:1-36](), [src/ivfbuild.c:47-50]()

## Shared Memory Architecture

### Shared State Structures

Both index types maintain shared state accessible to all workers. The key data structures differ based on the index algorithm:

**HNSW Shared State:**

```c
HnswShared {
  - heaprelid, indexrelid: Relation identifiers
  - isconcurrent: Concurrent build flag
  - workersdonecv: Condition variable for coordination
  - mutex: Spinlock for mutable state
  - nparticipantsdone: Worker completion counter
  - reltuples: Total tuples processed
  - graphData: HnswGraph structure
}

HnswGraph {
  - lock: Spinlock for graph state
  - head: Linked list of elements
  - indtuples: Index tuple count
  - entryLock: Lock for entry point access
  - entryWaitLock: Wait lock for entry point updates
  - entryPoint: Graph entry point
  - allocatorLock: Lock for memory allocation
  - memoryUsed/memoryTotal: Memory tracking
  - flushLock: Lock for graph flushing
  - flushed: Flush status flag
}
```

**IVFFlat Shared State:**

```c
IvfflatShared {
  - heaprelid, indexrelid: Relation identifiers
  - isconcurrent: Concurrent build flag
  - scantuplesortstates: Number of sort states
  - workersdonecv: Condition variable for coordination
  - mutex: Spinlock for mutable state
  - nparticipantsdone: Worker completion counter
  - reltuples: Total tuples processed
  - indtuples: Index tuples processed
}
```

Sources: [src/hnsw.h:216-233](), [src/hnsw.h:194-214](), [src/ivfflat.h:133-155]()

### Memory Layout

```mermaid
graph TB
    subgraph "HNSW Parallel Memory Layout"
        DSM_H["DSM Segment"]
        SHARED_H["HnswShared<br/>(Fixed size)"]
        PTSCAN_H["ParallelTableScan<br/>(Variable size)"]
        AREA_H["Graph Area<br/>(Large shared region)"]
        QUERY_H["Query Text<br/>(Variable size)"]
        
        DSM_H --> SHARED_H
        DSM_H --> PTSCAN_H
        DSM_H --> AREA_H
        DSM_H --> QUERY_H
    end
    
    subgraph "IVFFlat Parallel Memory Layout"
        DSM_I["DSM Segment"]
        SHARED_I["IvfflatShared<br/>(Fixed size)"]
        PTSCAN_I["ParallelTableScan<br/>(Variable size)"]
        TUPLESORT_I["Sharedsort<br/>(Tuplesort shared state)"]
        CENTERS_I["Centers Array<br/>(K-means results)"]
        QUERY_I["Query Text<br/>(Variable size)"]
        
        DSM_I --> SHARED_I
        DSM_I --> PTSCAN_I
        DSM_I --> TUPLESORT_I
        DSM_I --> CENTERS_I
        DSM_I --> QUERY_I
    end
    
    subgraph "Key Constants"
        K1["PARALLEL_KEY_HNSW_SHARED = 0xA000000000000001"]
        K2["PARALLEL_KEY_HNSW_AREA = 0xA000000000000002"]
        K3["PARALLEL_KEY_QUERY_TEXT = 0xA000000000000003"]
        K4["PARALLEL_KEY_IVFFLAT_SHARED = 0xA000000000000001"]
        K5["PARALLEL_KEY_TUPLESORT = 0xA000000000000002"]
        K6["PARALLEL_KEY_IVFFLAT_CENTERS = 0xA000000000000003"]
    end
```

Sources: [src/hnswbuild.c:76-78](), [src/ivfbuild.c:47-50](), [src/hnsw.h:235-236](), [src/ivfflat.h:157-158]()

## HNSW Parallel Build Process

### Build Phases Overview

The HNSW parallel build operates in two distinct phases with different memory management strategies:

**Phase 1: In-Memory Graph Construction**
- Graph held entirely in shared memory (size limited by `maintenance_work_mem`)
- All workers insert elements concurrently into the shared graph
- Uses relative pointers (offsets from `hnswarea` base address)
- Each element protected by its own LWLock for fine-grained concurrency

**Phase 2: On-Disk Insertion**
- Triggered when memory limit exceeded
- Graph flushed to disk once
- Remaining tuples inserted like normal INSERT operations
- No further parallel coordination

Sources: [src/hnswbuild.c:1-36]()

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Leader
    participant DSM as "DSM Segment"
    participant Workers
    participant Heap as "Table Heap"
    
    Leader->>Leader: InitBuildState()
    Leader->>Leader: Allocate HnswLeader
    Leader->>DSM: CreateParallelContext()
    Leader->>DSM: Estimate shared memory size
    Leader->>DSM: InitializeParallelDSM()
    Leader->>DSM: Allocate HnswShared
    Leader->>DSM: Allocate graph area
    Leader->>DSM: Initialize HnswGraph
    Leader->>DSM: Setup ParallelTableScan
    Leader->>Workers: Launch worker processes
    Leader->>Leader: HnswLeaderParticipateAsWorker()
    Workers->>Heap: table_beginscan_parallel()
    Leader->>Heap: table_index_build_scan()
    Note over Workers,Heap: All scan and insert concurrently
    Workers->>Leader: Signal workersdonecv
    Leader->>Leader: ParallelHeapScan() waits
    Leader->>Workers: WaitForParallelWorkersToFinish()
    Leader->>DSM: Cleanup and destroy
```

Sources: [src/hnswbuild.c:720-850]()

### Worker Process Flow

```mermaid
graph TB
    START["Worker Process Start"]
    LOOKUP["Look up shared state<br/>from DSM"]
    OPEN["Open relations<br/>with appropriate locks"]
    INIT["Initialize worker<br/>HnswBuildState"]
    SCAN["table_index_build_scan()<br/>with BuildCallback"]
    INSERT["InsertTuple()<br/>into shared graph"]
    LOCK_CHECK{"Graph flushed?"}
    MEMORY{"Memory<br/>available?"}
    ALLOC["Allocate element<br/>in shared area"]
    FIND["HnswFindElementNeighbors()"]
    UPDATE["UpdateGraphInMemory()"]
    DISK["HnswInsertTupleOnDisk()"]
    SIGNAL["Signal workersdonecv"]
    END["Worker End"]
    
    START --> LOOKUP
    LOOKUP --> OPEN
    OPEN --> INIT
    INIT --> SCAN
    SCAN --> INSERT
    INSERT --> LOCK_CHECK
    LOCK_CHECK -->|No| MEMORY
    LOCK_CHECK -->|Yes| DISK
    MEMORY -->|Yes| ALLOC
    MEMORY -->|No| DISK
    ALLOC --> FIND
    FIND --> UPDATE
    UPDATE --> SCAN
    DISK --> SCAN
    SCAN --> SIGNAL
    SIGNAL --> END
```

Sources: [src/hnswbuild.c:909-988](), [src/hnswbuild.c:480-568]()

### Synchronization Mechanisms

The HNSW parallel build uses multiple synchronization primitives to coordinate worker access:

| Lock | Purpose | Scope | Acquisition Pattern |
|------|---------|-------|-------------------|
| `HnswGraph.lock` | Protect graph metadata (head, indtuples) | Spinlock | Brief, during list updates |
| `HnswGraph.entryLock` | Guard entry point access | LWLock | Shared for reads, exclusive for updates |
| `HnswGraph.entryWaitLock` | Serialize entry point updates | LWLock | Exclusive during entry point changes |
| `HnswGraph.allocatorLock` | Coordinate memory allocation | LWLock | Exclusive during allocation |
| `HnswGraph.flushLock` | Protect flush state | LWLock | Shared normally, exclusive during flush |
| `HnswElement.lock` | Protect element neighbors | LWLock | Shared for reads, exclusive for updates |

**Lock Acquisition Order:**
1. `entryWaitLock` (if updating entry point)
2. `entryLock` (shared or exclusive)
3. Individual `HnswElement.lock` (during neighbor updates)
4. `allocatorLock` (during allocation)
5. `flushLock` (checked at various points)

Sources: [src/hnswbuild.c:432-475](), [src/hnsw.h:194-214](), [src/hnsw.h:144-160]()

### Relative Pointer System

To support shared memory that may be mapped at different addresses in each worker process, HNSW uses a relative pointer abstraction:

```c
// Pointer macros from hnsw.h:106-114
HnswPtrAccess(base, hp)  // Dereference: base == NULL ? hp.ptr : relptr_access(base, hp.relptr)
HnswPtrStore(base, hp, value)  // Store: base == NULL ? hp.ptr = value : relptr_store(base, hp.relptr, value)
HnswPtrIsNull(base, hp)  // Check null
HnswPtrEqual(base, hp1, hp2)  // Compare

// In parallel builds:
// - base = buildstate->hnswarea (different per worker)
// - All graph pointers stored as offsets
// - Non-parallel builds: base = NULL, uses regular pointers
```

Sources: [src/hnsw.h:106-114](), [src/hnswbuild.c:16-18]()

### Memory Allocation Strategy

```mermaid
graph TB
    ALLOC_REQ["Allocation Request<br/>from worker"]
    LOCK["Acquire allocatorLock<br/>(exclusive)"]
    CHECK{"memoryUsed <<br/>memoryTotal?"}
    FLUSH_CHECK{"Already<br/>flushed?"}
    RELEASE_ALLOC["Release allocatorLock"]
    FLUSH_LOCK["Acquire flushLock<br/>(exclusive)"]
    FLUSH["FlushPages()<br/>Write graph to disk"]
    RELEASE_FLUSH["Release flushLock"]
    DISK_INSERT["Insert on disk"]
    ALLOCATE["Allocate from shared area<br/>Update memoryUsed"]
    CONTINUE["Continue with element"]
    
    ALLOC_REQ --> LOCK
    LOCK --> CHECK
    CHECK -->|No| RELEASE_ALLOC
    RELEASE_ALLOC --> FLUSH_CHECK
    FLUSH_CHECK -->|No| FLUSH_LOCK
    FLUSH_LOCK --> FLUSH
    FLUSH --> RELEASE_FLUSH
    FLUSH_CHECK -->|Yes| DISK_INSERT
    RELEASE_FLUSH --> DISK_INSERT
    CHECK -->|Yes| ALLOCATE
    ALLOCATE --> CONTINUE
```

The allocator uses `HnswSharedMemoryAlloc()` which bumps a pointer in the shared area. Once memory is exhausted, the graph is flushed to disk and all subsequent inserts proceed on-disk without parallelism benefits.

Sources: [src/hnswbuild.c:515-541](), [src/hnswbuild.c:649-659]()

### Entry Point Coordination

Special handling ensures entry point updates don't conflict:

```mermaid
stateDiagram-v2
    [*] --> AcquireEntryWaitLock: Worker needs entry point
    AcquireEntryWaitLock --> ReleaseEntryWaitLock: Check complete
    ReleaseEntryWaitLock --> AcquireEntryLockShared: Normal case
    
    AcquireEntryLockShared --> FindNeighbors: Read entry point
    FindNeighbors --> ReleaseEntryLock: Done
    ReleaseEntryLock --> [*]
    
    AcquireEntryLockShared --> NeedUpdate: Element level > entry level
    NeedUpdate --> ReleaseShared: Release shared lock
    ReleaseShared --> AcquireWaitExclusive: Block other workers
    AcquireWaitExclusive --> AcquireEntryExclusive: Get exclusive lock
    AcquireEntryExclusive --> ReleaseWait: Allow others to queue
    ReleaseWait --> CheckAgain: Re-read entry point
    CheckAgain --> UpdateIfNeeded: Still higher level
    UpdateIfNeeded --> ReleaseEntryLock
```

Sources: [src/hnswbuild.c:444-474]()

## IVFFlat Parallel Build Process

### Build Phases Overview

IVFFlat parallel builds have a different architecture than HNSW:

1. **K-means Phase (Leader Only)**: Sample and compute cluster centers
2. **Scan and Sort Phase (Parallel)**: Workers scan table, assign tuples to lists, and sort
3. **Merge and Insert Phase (Leader Only)**: Merge sorted results and write to index

Sources: [src/ivfbuild.c:416-454]()

### Initialization and Phase Execution

```mermaid
sequenceDiagram
    participant Leader
    participant DSM as "DSM Segment"
    participant Workers
    participant Heap
    
    Leader->>Leader: InitBuildState()
    Leader->>Leader: SampleRows()
    Leader->>Leader: IvfflatKmeans()<br/>Compute centers
    Leader->>DSM: IvfflatBeginParallel()
    Leader->>DSM: Allocate IvfflatShared
    Leader->>DSM: Allocate Sharedsort
    Leader->>DSM: Copy centers to shared memory
    Leader->>DSM: Setup ParallelTableScan
    Leader->>Workers: Launch workers
    
    par Parallel Scan and Sort
        Leader->>Leader: IvfflatLeaderParticipateAsWorker()
        Workers->>DSM: Attach to Sharedsort
        Workers->>Heap: table_beginscan_parallel()
        Workers->>Workers: For each tuple:<br/>find closest center
        Workers->>Workers: tuplesort_puttupleslot()
        Workers->>Workers: tuplesort_performsort()
        Workers->>DSM: Update shared stats
        Workers->>DSM: Signal workersdonecv
    end
    
    Leader->>Leader: ParallelHeapScan()<br/>Wait for completion
    Leader->>Leader: tuplesort_performsort()<br/>Merge results
    Leader->>Leader: InsertTuples()<br/>Write to index
    Leader->>Workers: WaitForParallelWorkersToFinish()
    Leader->>DSM: IvfflatEndParallel()
```

Sources: [src/ivfbuild.c:799-862](), [src/ivfbuild.c:629-683]()

### Worker Scan and Sort Logic

```mermaid
graph TB
    START["Worker Start"]
    COORD["Initialize SortCoordinate<br/>coordinate->isWorker = true"]
    ATTACH["tuplesort_attach_shared()"]
    INIT_SORT["InitBuildSortState()"]
    SCAN_START["table_beginscan_parallel()"]
    CALLBACK["BuildCallback()<br/>for each tuple"]
    DETOAST["Detoast vector"]
    NORMALIZE{"Normalize<br/>needed?"}
    NORM["Apply normalization"]
    FIND["Find closest center<br/>by distance"]
    TUPLE["Create virtual tuple<br/>(list, tid, vector)"]
    PUT["tuplesort_puttupleslot()"]
    MORE{"More<br/>tuples?"}
    PERFORM["tuplesort_performsort()"]
    STATS["Update shared stats<br/>(mutex protected)"]
    SIGNAL["ConditionVariableSignal()"]
    END["tuplesort_end()"]
    
    START --> COORD
    COORD --> ATTACH
    ATTACH --> INIT_SORT
    INIT_SORT --> SCAN_START
    SCAN_START --> CALLBACK
    CALLBACK --> DETOAST
    DETOAST --> NORMALIZE
    NORMALIZE -->|Yes| NORM
    NORMALIZE -->|No| FIND
    NORM --> FIND
    FIND --> TUPLE
    TUPLE --> PUT
    PUT --> MORE
    MORE -->|Yes| CALLBACK
    MORE -->|No| PERFORM
    PERFORM --> STATS
    STATS --> SIGNAL
    SIGNAL --> END
```

Sources: [src/ivfbuild.c:629-683](), [src/ivfbuild.c:216-236]()

### Tuplesort Coordination

IVFFlat uses PostgreSQL's shared tuplesort infrastructure to coordinate parallel sorting:

| Component | Purpose | Details |
|-----------|---------|---------|
| `Sharedsort` | Shared sort state | Allocated in DSM, coordinates parallel sorts |
| `SortCoordinate` | Per-worker state | Links worker to shared state, sets `isWorker = true` |
| Sort key | List number | Tuples sorted by assigned list (INT4) |
| Merge | Leader responsibility | Leader performs final merge of sorted runs |

The sort process:
1. Each worker creates a local `Tuplesortstate` linked to `Sharedsort`
2. Workers independently put tuples: `(list_id, heaptid, vector)`
3. Each worker calls `tuplesort_performsort()` on its portion
4. Leader doesn't participate in final merge during parallel phase
5. After workers finish, leader processes sorted results

Sources: [src/ivfbuild.c:580-589](), [src/ivfbuild.c:638-659]()

### Synchronization for IVFFlat

IVFFlat uses simpler synchronization than HNSW:

| Primitive | Purpose | Location |
|-----------|---------|----------|
| `IvfflatShared.mutex` | Protect mutable shared state | Updates to counters |
| `IvfflatShared.workersdonecv` | Signal worker completion | Workers signal, leader waits |
| Tuplesort internal locks | Coordinate parallel sort | Managed by tuplesort |

No fine-grained locking is needed because:
- Workers don't write to shared index during parallel phase
- Each worker operates on independent tuplesort state
- Leader waits for all workers before proceeding to insertion

Sources: [src/ivfflat.h:133-155](), [src/ivfbuild.c:662-678]()

## Configuration and Tuning

### Enabling Parallel Builds

Parallel builds are controlled by standard PostgreSQL settings:

```sql
-- Number of parallel workers for index builds
SET max_parallel_maintenance_workers = 4;

-- Minimum table size to consider parallel build (default 8MB)
SET min_parallel_table_scan_size = '8MB';

-- Memory per worker (total = maintenance_work_mem / workers)
SET maintenance_work_mem = '1GB';
```

The build planner automatically decides whether to use parallel builds based on:
- Table size relative to `min_parallel_table_scan_size`
- Available workers from `max_parallel_maintenance_workers`
- Cost estimates for parallel vs. sequential

Sources: [src/hnswbuild.c:720-850](), [src/ivfbuild.c:824-870]()

### Memory Considerations

**HNSW Memory Usage:**
```
Total Memory = sizeof(HnswShared) 
             + table_parallelscan_estimate()
             + graph_area_size  // Largest component
             + query_string_size
```

The graph area size is limited by `maintenance_work_mem`. When exceeded, the build transitions to on-disk mode.

**IVFFlat Memory Usage:**
```
Total Memory = sizeof(IvfflatShared)
             + table_parallelscan_estimate()
             + tuplesort_estimate_shared(workers)
             + centers_array_size
             + query_string_size
```

Each worker gets approximately `maintenance_work_mem / workers` for its tuplesort state.

Sources: [src/hnswbuild.c:836-846](), [src/ivfbuild.c:832-839]()

### Parallel Build Performance

Factors affecting parallel build performance:

| Factor | HNSW Impact | IVFFlat Impact |
|--------|-------------|----------------|
| Worker count | High impact in memory phase, none in disk phase | High impact throughout |
| Memory limit | Critical - determines phase transition | Moderate - affects sort memory |
| Lock contention | Significant with many workers | Minimal - mostly independent |
| Entry point updates | Serialization point for high-level elements | N/A |
| I/O during flush | Single-threaded disk write | Single-threaded insertion |

**HNSW Parallelism Limitations:**
- Entry point updates require exclusive locks
- Graph flush is single-threaded
- On-disk phase loses parallel benefits

**IVFFlat Parallelism Limitations:**
- K-means is single-threaded
- Final tuple insertion is single-threaded
- Parallel benefit only in scan/sort phase

Sources: [src/hnswbuild.c:1-36](), [src/ivfbuild.c:416-454]()

## Implementation Details

### Function Call Hierarchy

**HNSW Parallel Build:**
```
hnswbuild()
  └─> HnswBeginParallel()
      ├─> CreateParallelContext("HnswParallelBuildMain")
      ├─> Allocate DSM segments
      ├─> InitGraph() in shared memory
      └─> LaunchParallelWorkers()
  └─> HnswLeaderParticipateAsWorker()
      └─> table_index_build_scan(BuildCallback)
          └─> InsertTuple()
              ├─> Check graph.flushed with flushLock
              ├─> Allocate with allocatorLock
              ├─> InsertTupleInMemory()
              │   ├─> Acquire entryLock
              │   ├─> HnswFindElementNeighbors()
              │   └─> UpdateGraphInMemory()
              │       └─> UpdateNeighborsInMemory()
              └─> Or HnswInsertTupleOnDisk()
  └─> ParallelHeapScan()  // Wait for workers
  └─> FlushPages() if needed
  └─> HnswEndParallel()
```

**Worker Process:**
```
HnswParallelBuildMain()
  ├─> Open relations
  ├─> Initialize worker HnswBuildState
  ├─> table_beginscan_parallel()
  ├─> table_index_build_scan(BuildCallback)
  ├─> Update shared statistics
  └─> Signal workersdonecv
```

Sources: [src/hnswbuild.c:720-988]()

**IVFFlat Parallel Build:**
```
ivfflatbuild()
  └─> InitBuildState()
  └─> ComputeCenters()
      ├─> SampleRows()
      └─> IvfflatKmeans()  // Sequential Elkan's k-means
  └─> IvfflatBeginParallel()
      ├─> CreateParallelContext("IvfflatParallelBuildMain")
      ├─> Allocate DSM segments
      ├─> Copy centers to shared memory
      └─> LaunchParallelWorkers()
  └─> IvfflatLeaderParticipateAsWorker()
      └─> IvfflatParallelScanAndSort()
          ├─> InitBuildSortState() with SortCoordinate
          ├─> table_index_build_scan(BuildCallback)
          │   └─> AddTupleToSort()
          │       ├─> Find closest center
          │       └─> tuplesort_puttupleslot()
          ├─> tuplesort_performsort()
          └─> Update shared statistics
  └─> ParallelHeapScan()  // Wait for workers
  └─> tuplesort_performsort()  // Leader merge
  └─> InsertTuples()  // Write to index pages
  └─> IvfflatEndParallel()
```

**Worker Process:**
```
IvfflatParallelBuildMain()
  ├─> Open relations
  ├─> Initialize worker IvfflatBuildState
  ├─> Copy centers from shared memory
  ├─> tuplesort_attach_shared()
  ├─> IvfflatParallelScanAndSort()
  ├─> Update shared statistics
  └─> Signal workersdonecv
```

Sources: [src/ivfbuild.c:689-747](), [src/ivfbuild.c:629-683]()

### Key Data Structures

**HNSW Element in Shared Memory:**
```c
HnswElementData {
  next: HnswElementPtr          // Relative pointer to next element
  heaptids: [10]ItemPointerData // Heap tuple IDs (deduplication)
  heaptidsLength: uint8         // Number of valid heap TIDs
  level: uint8                  // HNSW layer level
  deleted: uint8                // Deletion flag
  version: uint8                // Version for concurrency
  hash: uint32                  // Precomputed hash
  neighbors: HnswNeighborsPtr   // Relative pointer to neighbor arrays
  blkno, offno: BlockNumber     // Disk location (after flush)
  neighborOffno, neighborPage   // Neighbor tuple location
  value: DatumPtr               // Relative pointer to vector data
  lock: LWLock                  // Per-element lock
}
```

Sources: [src/hnsw.h:144-160]()

**Allocator State:**
```c
HnswAllocator {
  alloc: function pointer       // Allocation function
  state: void*                  // State (HnswBuildState)
}

// Parallel: HnswSharedMemoryAlloc (bumps pointer in shared area)
// Sequential: HnswMemoryContextAlloc (uses memory context)
```

Sources: [src/hnswbuild.c:627-659](), [src/hnsw.h:247-251]()

### Debugging and Observability

Progress reporting during parallel builds:

```sql
-- Monitor parallel index build progress
SELECT 
  phase,
  tuples_total,
  tuples_done,
  workers_launched,
  workers_total
FROM pg_stat_progress_create_index
WHERE command = 'CREATE INDEX';
```

Progress phases:
- **HNSW**: `PROGRESS_HNSW_PHASE_LOAD` (value 2)
- **IVFFlat**: `PROGRESS_IVFFLAT_PHASE_KMEANS` (2), `PROGRESS_IVFFLAT_PHASE_ASSIGN` (3), `PROGRESS_IVFFLAT_PHASE_LOAD` (4)

Sources: [src/hnswbuild.c:593-594](), [src/ivfbuild.c:56-59]()

## Limitations and Trade-offs

### HNSW Limitations

1. **Memory Exhaustion**: Once `maintenance_work_mem` exceeded, build becomes sequential
2. **Entry Point Contention**: High-level element insertions serialize on entry point lock
3. **Graph Flush Overhead**: Single-threaded write of entire graph to disk
4. **No Disk Phase Parallelism**: After flush, inserts proceed sequentially

### IVFFlat Limitations

1. **K-means Sequential**: Cluster center computation is single-threaded
2. **Insertion Sequential**: Final index page writes are single-threaded
3. **Memory Per Worker**: Each worker needs tuplesort memory from `maintenance_work_mem`
4. **Limited to Scan/Sort**: Only table scan and sort phases are parallelized

### Comparison Table

| Aspect | HNSW | IVFFlat |
|--------|------|---------|
| Parallel phases | Memory build only | Scan and sort only |
| Shared state size | Large (graph data) | Small (stats + centers) |
| Lock granularity | Per-element | Coarse-grained |
| Memory pressure | Transitions to disk | Limits worker count |
| Scalability | Limited by contention | Good for large tables |
| Complexity | High (graph coordination) | Moderate (sort coordination) |

Sources: [src/hnswbuild.c:1-36](), [src/ivfbuild.c:416-454]()

---

# Page: Index Maintenance and VACUUM

# Index Maintenance and VACUUM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)

</details>



## Purpose and Scope

This document explains VACUUM operations on pgvector indexes, focusing on the three-pass deletion algorithm used by HNSW indexes. It covers how deleted tuples are removed while maintaining graph connectivity, the simpler IVFFlat vacuum process, and coordination mechanisms that allow VACUUM to run concurrently with queries and inserts.

For index building, see page 5.1.2 and 5.2.2. For query optimization with indexes, see page 6.

## Overview of VACUUM Operations

PostgreSQL's VACUUM process removes dead tuples from tables and indexes. For pgvector, VACUUM must handle the unique challenges of maintaining graph-based approximate nearest neighbor (ANN) indexes while preserving search quality.

### Index Types and Vacuum Behavior

| Index Type | Vacuum Strategy | Complexity | Key Challenge |
|------------|----------------|------------|---------------|
| HNSW | 3-pass process | High | Maintaining graph connectivity |
| IVFFlat | Bulk delete | Medium | Cleaning inverted lists |

**Sources:** [src/hnswvacuum.c:1-659](), [README.md:726-733]()

## HNSW Vacuum: 3-Pass Process

HNSW indexes use a multi-layer graph structure where elements are connected by edges. Deleting an element requires carefully repairing these connections to maintain search quality. The vacuum process uses three distinct passes to achieve this safely.

```mermaid
graph TB
    START["VACUUM START"]
    
    subgraph Pass1["Pass 1: Remove Heap TIDs"]
        P1["RemoveHeapTids()"]
        P1A["Scan all pages"]
        P1B["Mark tuples for deletion"]
        P1C["Build deleted hash table"]
        P1D["Track highest non-entry point"]
        
        P1 --> P1A
        P1A --> P1B
        P1B --> P1C
        P1C --> P1D
    end
    
    subgraph Pass2["Pass 2: Repair Graph"]
        P2["RepairGraph()"]
        P2A["RepairGraphEntryPoint()"]
        P2B["Wait for in-flight inserts"]
        P2C["Scan all elements"]
        P2D["RepairGraphElement()"]
        P2E["HnswFindElementNeighbors()"]
        P2F["HnswUpdateNeighborsOnDisk()"]
        
        P2 --> P2A
        P2A --> P2B
        P2B --> P2C
        P2C --> P2D
        P2D --> P2E
        P2E --> P2F
    end
    
    subgraph Pass3["Pass 3: Mark Deleted"]
        P3["MarkDeleted()"]
        P3A["Wait for in-flight scans"]
        P3B["Scan all pages"]
        P3C["Overwrite element data"]
        P3D["Invalidate neighbor connections"]
        P3E["Increment version number"]
        P3F["Update insertPage"]
        
        P3 --> P3A
        P3A --> P3B
        P3B --> P3C
        P3C --> P3D
        P3D --> P3E
        P3E --> P3F
    end
    
    START --> P1
    P1D --> P2
    P2F --> P3
    P3F --> END["VACUUM END"]
```

**Sources:** [src/hnswvacuum.c:621-641]()

### Pass 1: Remove Heap TIDs

The first pass identifies which index entries reference deleted heap tuples and prepares data structures for the repair process.

**Function:** `RemoveHeapTids()` at [src/hnswvacuum.c:35-140]()

**Process:**
1. Scans all element pages starting from `HNSW_HEAD_BLKNO`
2. For each element tuple, iterates through its heap TIDs (up to `HNSW_HEAPTIDS` per element)
3. Invokes the callback function to check if each heap TID should be deleted
4. Removes deleted heap TIDs and compacts the array
5. Builds a hash table (`tidhash`) of all deleted elements using their index TIDs
6. Tracks the highest-level non-entry point element for later use

**Key Data Structures:**
- `HnswVacuumState.deleted`: Hash table storing ItemPointerData for all deleted elements
- `HnswVacuumState.highestPoint`: The highest-level element that isn't the entry point
- `HnswElementTuple.heaptids[HNSW_HEAPTIDS]`: Array storing up to 10 heap TIDs per element

```c
// From HnswVacuumState structure
struct HnswVacuumState {
    tidhash_hash *deleted;          // Hash of deleted element TIDs
    HnswElementData highestPoint;   // Highest non-entry element
    // ... other fields
}
```

**Sources:** [src/hnswvacuum.c:35-140](), [src/hnsw.h:385-408]()

### Pass 2: Repair Graph

The second pass repairs the graph structure by finding new neighbors for elements that had connections to deleted elements. This is the most complex and time-consuming pass.

**Function:** `RepairGraph()` at [src/hnswvacuum.c:335-444]()

**Locking Strategy:**
1. Acquires and immediately releases `HNSW_UPDATE_LOCK` in exclusive mode to wait for in-flight inserts
2. This ensures inserts before this point may have neighbors about to be deleted
3. Inserts after this point will not reference deleted elements

**Entry Point Repair:** `RepairGraphEntryPoint()` at [src/hnswvacuum.c:252-330]()

The entry point requires special handling:
- If the entry point is deleted, replace it with `highestPoint` 
- If the entry point needs repair, use `highestPoint` as the search starting point
- Uses `HNSW_UPDATE_ENTRY_ALWAYS` to force entry point update if necessary

**Element Repair:** `RepairGraphElement()` at [src/hnswvacuum.c:197-246]()

For each element needing repair:
1. Calls `HnswFindElementNeighbors()` to find new neighbors, skipping the element itself
2. Creates a new `HnswNeighborTuple` with repaired connections
3. Overwrites the old neighbor tuple using `PageIndexTupleOverwrite()`
4. Calls `HnswUpdateNeighborsOnDisk()` to update bidirectional connections

**Neighbor Update Process:**

```mermaid
graph LR
    ELEMENT["Element needing repair"]
    CHECK["NeedsUpdated()"]
    LOAD["Load element data"]
    FIND["HnswFindElementNeighbors()"]
    SET["HnswSetNeighborTuple()"]
    WRITE["PageIndexTupleOverwrite()"]
    UPDATE["HnswUpdateNeighborsOnDisk()"]
    
    ELEMENT --> CHECK
    CHECK -->|"Has deleted<br/>neighbors"| LOAD
    LOAD --> FIND
    FIND --> SET
    SET --> WRITE
    WRITE --> UPDATE
```

**Determining if Repair is Needed:** `NeedsUpdated()` at [src/hnswvacuum.c:146-192]()

An element needs repair if:
- Any of its neighbors are in the `deleted` hash table
- Layer 0 is not full (indicating candidates were deleted during insert)

**Sources:** [src/hnswvacuum.c:146-444](), [src/hnswinsert.c:544-579]()

### Pass 3: Mark Deleted

The final pass marks elements as deleted and reclaims their space for future inserts. This pass must wait for all in-flight scans to complete to avoid returning deleted tuples.

**Function:** `MarkDeleted()` at [src/hnswvacuum.c:450-579]()

**Locking Strategy:**
1. Acquires and releases `HNSW_SCAN_LOCK` in exclusive mode
2. Ensures scans before this point may contain tuples about to be deleted
3. Scans after this point will not see deleted elements (graph already repaired)

**Deletion Process:**
1. Scans all pages from `HNSW_HEAD_BLKNO`
2. For each element with no valid heap TIDs:
   - Sets `etup->deleted = 1`
   - Zeroes the vector data: `MemSet(&etup->data, 0, VARSIZE_ANY(&etup->data))`
   - Invalidates all neighbor connections
   - Increments the version number (wraps at 15)
3. Tracks the first page with free space for `insertPage` 
4. Updates metapage with new `insertPage` for future inserts

**Version Numbering:**

The version field prevents incorrect reads during iterative scans:
- Stored in both `HnswElementTuple.version` and `HnswNeighborTuple.version`
- Incremented on deletion: `etup->version++`
- Wraps at 15 to reserve bits for future use
- Used by `HnswLoadNeighborTids()` to detect stale reads

```c
// Version check in HnswLoadNeighborTids
if (ntup->version != element->version || ntup->count != expected)
    return false;  // Tuple changed, abort
```

**Sources:** [src/hnswvacuum.c:445-573](), [src/hnswutils.c:754-784]()

## Vacuum Entry Points

The vacuum process is initiated through PostgreSQL's standard vacuum interface:

**`hnswbulkdelete()`** at [src/hnswvacuum.c:628-648]()
- Called during VACUUM to delete tuples
- Initializes `HnswVacuumState` via `InitVacuumState()` at [src/hnswvacuum.c:579-604]()
- Executes all three passes in sequence
- Returns `IndexBulkDeleteResult` with statistics

**`hnswvacuumcleanup()`** at [src/hnswvacuum.c:653-669]()
- Called after bulk delete to finalize cleanup
- Updates `num_pages` statistic with `RelationGetNumberOfBlocks()`
- Returns NULL if no changes (ambulkdelete not called)

**Sources:** [src/hnswvacuum.c:584-669]()

## IVFFlat Vacuum Process

IVFFlat uses a simpler vacuum approach since it doesn't maintain a complex graph structure. Elements are organized into inverted lists based on k-means clustering, and lists are independent of each other.

**Bulk Delete:** `ivfflatbulkdelete()` at [src/ivfvacuum.c:18-143]()

The IVFFlat vacuum process:
1. Scans all list pages starting from `IVFFLAT_HEAD_BLKNO`
2. For each inverted list, iterates through entry pages
3. Uses `callback()` to check if each heap TID should be deleted
4. Calls `PageIndexMultiDelete()` to remove deleted tuples
5. Updates list metadata with `IvfflatUpdateList()` if any deletions occurred
6. No graph repair needed since lists are independent

**Key difference from HNSW:** No multi-pass process required because deleting from one list doesn't affect other lists.

**Cleanup:** `ivfflatvacuumcleanup()` at [src/ivfvacuum.c:148-164]()
- Updates `num_pages` statistic with `RelationGetNumberOfBlocks()`
- Returns NULL if no changes made

**Sources:** [src/ivfvacuum.c:1-165]()

## Vacuum Performance Considerations

### VACUUM vs REINDEX

For HNSW indexes, VACUUM can be slow because it must repair graph connections. The README recommends reindexing first:

```sql
REINDEX INDEX CONCURRENTLY index_name;
VACUUM table_name;
```

**Why REINDEX First:**
- REINDEX rebuilds the entire index from scratch
- New index has no deleted tuples, so VACUUM completes quickly
- `CONCURRENTLY` option allows queries to continue during rebuild
- Combined approach is faster for heavily deleted indexes

**When to Use Each:**

| Operation | Use When | Speed | Downtime |
|-----------|----------|-------|----------|
| VACUUM alone | Few deletions (< 10%) | Slow | None |
| REINDEX CONCURRENTLY | Many deletions (> 20%) | Fast | None |
| REINDEX | Maintenance window available | Fastest | Yes |

**Sources:** [README.md:726-733]()

### Memory and Buffer Strategy

The vacuum process uses several memory optimization techniques:

**Buffer Access Strategy:**
```c
vacuumstate->bas = GetAccessStrategy(BAS_BULKREAD);
```
- Uses `BAS_BULKREAD` strategy from [src/hnswvacuum.c:598]()
- Prevents vacuum from polluting the shared buffer cache
- Defined in `HnswVacuumState.bas` at [src/hnsw.h:402]()

**Memory Context:**
```c
vacuumstate->tmpCtx = AllocSetContextCreate(
    CurrentMemoryContext,
    "Hnsw vacuum temporary context",
    ALLOCSET_DEFAULT_SIZES
);
```
- Separate context for temporary allocations
- Reset after processing each page to prevent memory growth
- Used in Pass 2 repair at [src/hnswvacuum.c:364-443]()

**Delay Points:**
```c
vacuum_delay_point();
```
- Called between page operations to throttle I/O
- Respects `vacuum_cost_delay` and related settings
- Prevents vacuum from overwhelming the I/O system

**Sources:** [src/hnswvacuum.c:584-623](), [src/hnsw.h:391-414]()

### Parallel VACUUM

PostgreSQL supports parallel vacuum for certain operations. For HNSW:
- Pass 1 (RemoveHeapTids) can use parallel workers for scanning
- Pass 2 (RepairGraph) is inherently sequential due to dependencies
- Pass 3 (MarkDeleted) requires exclusive locks, limiting parallelism

**Sources:** Inferred from vacuum structure and PostgreSQL parallel vacuum patterns

## Locking and Concurrency

HNSW vacuum uses page-level locks to coordinate with inserts and scans without blocking them unnecessarily.

### Lock Types and Purposes

```mermaid
graph TB
    subgraph LockPages["Lock Pages"]
        UPDATE["HNSW_UPDATE_LOCK<br/>(Page 0)"]
        SCAN["HNSW_SCAN_LOCK<br/>(Page 1)"]
    end
    
    subgraph Operations["Operations"]
        INSERT["Inserts"]
        IDXSCAN["Index Scans"]
        VACUUM["VACUUM Process"]
    end
    
    subgraph Pass1["Pass 1"]
        P1["RemoveHeapTids()"]
    end
    
    subgraph Pass2["Pass 2"]
        P2START["Wait for inserts"]
        P2REPAIR["RepairGraph()"]
    end
    
    subgraph Pass3["Pass 3"]
        P3START["Wait for scans"]
        P3MARK["MarkDeleted()"]
    end
    
    INSERT -->|"ShareLock/<br/>ExclusiveLock"| UPDATE
    IDXSCAN -->|"ShareLock"| SCAN
    
    P1 -.->|"No locks"| VACUUM
    
    P2START -->|"Acquire+Release<br/>ExclusiveLock"| UPDATE
    P2REPAIR --> VACUUM
    
    P3START -->|"Acquire+Release<br/>ExclusiveLock"| SCAN
    P3MARK --> VACUUM
```

**Lock Purposes:**

| Lock | Page | Purpose | Used By |
|------|------|---------|---------|
| `HNSW_UPDATE_LOCK` | 0 | Coordinates inserts and entry point updates | Inserts, Pass 2 |
| `HNSW_SCAN_LOCK` | 1 | Coordinates scans with tuple deletion | Scans, Pass 3 |

**Why Page Locks:**
- Uses `LockPage()` and `UnlockPage()` with page numbers 0 and 1
- Page locks don't interfere with buffer locks or regular reads
- Allows fine-grained coordination without blocking most operations

**Sources:** [src/hnswvacuum.c:269-325](), [src/hnswvacuum.c:345-347](), [src/hnswvacuum.c:462-464](), [src/hnswinsert.c:709-740]()

### Insert Coordination (Pass 2)

Before repairing the graph, vacuum must ensure no inserts are in progress that might create connections to elements about to be deleted:

```c
// Wait for in-flight inserts to complete
LockPage(index, HNSW_UPDATE_LOCK, ExclusiveLock);
UnlockPage(index, HNSW_UPDATE_LOCK, ExclusiveLock);
```

**Timeline:**
1. Inserts acquire `HNSW_UPDATE_LOCK` in ShareLock or ExclusiveLock mode
2. Pass 2 acquires ExclusiveLock, waiting for all inserts to finish
3. Pass 2 immediately releases lock
4. New inserts after this point won't reference deleted elements (Pass 1 complete)

**Sources:** [src/hnswvacuum.c:345-347](), [src/hnswinsert.c:709]()

### Scan Coordination (Pass 3)

Before marking tuples as deleted, vacuum must wait for scans to complete to avoid returning deleted data:

```c
// Wait for index scans to complete
LockPage(index, HNSW_SCAN_LOCK, ExclusiveLock);
UnlockPage(index, HNSW_SCAN_LOCK, ExclusiveLock);
```

**Timeline:**
1. Scans acquire `HNSW_SCAN_LOCK` in ShareLock mode
2. Pass 3 acquires ExclusiveLock, waiting for scans to finish
3. Pass 3 immediately releases lock
4. New scans after this point won't see deleted tuples (Pass 2 repaired graph)

**Sources:** [src/hnswvacuum.c:462-464]()

### Buffer-Level Locking

In addition to page locks, vacuum uses buffer locks during page modifications:

**Pass 1 (RemoveHeapTids):**
```c
LockBuffer(buf, BUFFER_LOCK_EXCLUSIVE);
// Modify heap TID array
GenericXLogFinish(state);
```

**Pass 3 (MarkDeleted):**
```c
LockBufferForCleanup(buf);  // Stronger than EXCLUSIVE
// Mark tuples as deleted
GenericXLogFinish(state);
```

`LockBufferForCleanup()` provides the strongest lock level, required for ambulkdelete operations that reclaim space. It ensures no other backends have the page pinned.

**Sources:** [src/hnswvacuum.c:64](), [src/hnswvacuum.c:484]()

## Monitoring and Statistics

After vacuum completes, statistics are available through `IndexBulkDeleteResult`:

**Key Statistics:**

| Field | Description | Set In |
|-------|-------------|--------|
| `num_pages` | Total pages in index | hnswvacuumcleanup |
| `tuples_removed` | Heap TIDs deleted | Pass 1 |
| `num_index_tuples` | Remaining index tuples | Pass 1 |

**Accessing Statistics:**

The vacuum process updates these counters during execution:
```c
stats->tuples_removed++;      // When heap TID deleted
stats->num_index_tuples++;    // When heap TID kept
```

**Sources:** [src/hnswvacuum.c:88-98](), [src/hnswvacuum.c:666]()

## Best Practices

### When to Run VACUUM

**Run VACUUM when:**
- Many rows have been deleted (> 10% of table)
- After bulk DELETE operations
- Table bloat is detected
- Query performance degrades

**Skip VACUUM and use REINDEX when:**
- Heavy deletion (> 20% of table)
- Index corruption suspected  
- Major version upgrade
- Significant schema changes

### VACUUM Configuration

**Autovacuum Settings:**

PostgreSQL's autovacuum will handle routine maintenance, but for large pgvector indexes, consider:

```sql
-- Increase autovacuum threshold for large tables
ALTER TABLE items SET (
    autovacuum_vacuum_scale_factor = 0.1,
    autovacuum_vacuum_threshold = 10000
);
```

**Manual VACUUM:**

For more control during maintenance windows:

```sql
-- Standard vacuum
VACUUM VERBOSE table_name;

-- Vacuum specific index (via table)
VACUUM (VERBOSE, INDEX_CLEANUP ON) table_name;

-- Full vacuum (more aggressive, requires lock)
VACUUM FULL table_name;
```

**Sources:** PostgreSQL documentation patterns and [README.md:726-733]()

### Space Reclamation

Deleted tuples are marked but space isn't immediately reclaimed. The `insertPage` pointer tracks the first page with free space:

**Reuse Strategy:**
1. Pass 3 tracks first page with deleted tuples
2. Updates `metap->insertPage` in metapage
3. Future inserts check this page first via `GetInsertPage()`
4. Deleted space reused through `HnswFreeOffset()`

**Manual Space Reclamation:**

If space reuse is insufficient:
```sql
-- Rebuild index to reclaim all space
REINDEX INDEX CONCURRENTLY index_name;
```

**Sources:** [src/hnswvacuum.c:498-554](), [src/hnswinsert.c:15-33](), [src/hnswinsert.c:38-110]()

---

# Page: Binary Quantization

# Binary Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/halfvec.c](src/halfvec.c)
- [src/vector.c](src/vector.c)

</details>



Binary quantization converts floating-point vectors to bit vectors by thresholding each dimension at zero. Each dimension becomes a single bit: 1 if the value is positive, 0 otherwise. This reduces storage from 4 bytes per dimension (for `vector` type) or 2 bytes per dimension (for `halfvec` type) to 1 bit per dimension, enabling indexing of vectors up to 64,000 dimensions using the `bit` type.

The quantization is performed by the `binary_quantize()` SQL function, which accepts `vector` or `halfvec` inputs and returns a `bit` type. The quantized vectors are indexed using HNSW with `bit_hamming_ops` or `bit_jaccard_ops` operator classes.

Related pages: [bit Type](#3.4), [Distance Metrics Overview](#4.1), [HNSW Index](#5.1).

---

## Storage and Performance Characteristics

Binary quantization provides the following characteristics:

**Storage Reduction**: A `vector(n)` occupies `4 * n + 8` bytes. A `bit(n)` occupies `⌈n / 8⌉ + 8` bytes. For 1024 dimensions: 4104 bytes reduces to 136 bytes (30x reduction).

**Dimension Limits**: HNSW indexes support up to 2,000 dimensions for `vector`, 4,000 for `halfvec`, and 64,000 for `bit`. Binary quantization enables indexing of higher-dimensional vectors by converting them to the `bit` type.

**Distance Computation**: Hamming distance is computed as `popcount(XOR(a, b))`, which uses CPU-native bitwise operations. Jaccard distance is computed as `1 - popcount(AND(a, b)) / popcount(OR(a, b))`.

**Recall Tradeoff**: Quantization introduces information loss. Each dimension is reduced from a continuous value to a single bit, which decreases recall compared to full-precision distance computations. This is addressed through two-stage retrieval patterns.

Sources: [README.md:581-601](), [README.md:252](), [README.md:949](), [README.md:1024-1026]()

---

## Quantization Algorithm

The `binary_quantize()` function converts each dimension to a bit using the threshold function `(x[i] > 0)`. The function has two implementations: one for `vector` type ([src/vector.c:946-972]()) and one for `halfvec` type ([src/halfvec.c:902-928]()).

**Function Signatures (C)**:
```c
Datum binary_quantize(PG_FUNCTION_ARGS)       // vector → bit
Datum halfvec_binary_quantize(PG_FUNCTION_ARGS)  // halfvec → bit
```

**Threshold Function**: Each dimension `x[i]` is converted to bit value `(x[i] > 0) ? 1 : 0`.

**Processing Strategy**: The function processes dimensions in 8-element chunks to construct bytes directly:

```
For i = 0 to (dim/8)*8 step 8:
  result_byte = 0
  For j = 0 to 7:
    result_byte |= (x[i+j] > 0) << (7-j)
  Store result_byte at output[i/8]

For remaining dimensions (if dim % 8 != 0):
  Set individual bits using: output[i/8] |= (x[i] > 0) << (7 - (i%8))
```

The output is a PostgreSQL `VarBit` structure with header size 8 bytes plus `⌈dim / 8⌉` data bytes.

**Example**:
- Input: `vector(5)` = `[1.5, -2.3, 0.8, -0.1, 3.2]`
- Output: `bit(5)` = `'10101'`
- Storage: 28 bytes → 9 bytes

Sources: [src/vector.c:946-972](), [src/halfvec.c:902-928]()

---

## Expression Indexing Usage

Binary quantization uses PostgreSQL's expression indexing feature. The index stores `binary_quantize(column)` results while the table stores the original `vector` or `halfvec` data.

**Index Creation with Expression Indexing**:

```mermaid
graph TB
    TABLE["Table: items<br/>Column: embedding vector(1024)<br/>Storage: 4104 bytes/row"]
    
    INDEX["HNSW Index<br/>Expression: binary_quantize(embedding)::bit(1024)<br/>Operator Class: bit_hamming_ops<br/>Storage: 136 bytes/entry"]
    
    TABLE -->|"binary_quantize() applied during index build"| INDEX
    
    QUERY["Query Pattern<br/>ORDER BY binary_quantize(embedding)::bit(1024)<br/><~> binary_quantize('[...]')"]
    
    SCAN["hnswhandler index scan<br/>Hamming distance on bit vectors"]
    
    HEAPTUPLE["Heap tuple fetch<br/>Original vector retrieval"]
    
    QUERY --> SCAN
    SCAN --> INDEX
    SCAN --> HEAPTUPLE
    HEAPTUPLE --> TABLE
```

**SQL Syntax**:

```sql
-- Create index using expression and cast
CREATE INDEX ON items USING hnsw (
    (binary_quantize(embedding)::bit(1024)) bit_hamming_ops
);

-- Query must use identical expression
SELECT * FROM items 
ORDER BY binary_quantize(embedding)::bit(1024) <~> binary_quantize('[...]') 
LIMIT 5;
```

**Requirements for Index Matching**:
1. Query expression must exactly match index expression: `binary_quantize(embedding)::bit(1024)`
2. Both table column and query constant must be quantized
3. Operator must match operator class: `<~>` for `bit_hamming_ops`, `<%>` for `bit_jaccard_ops`
4. Cast to `bit(n)` is required to specify bit length

**Index Handler**: The `hnswhandler` processes these indexes through the standard HNSW access method interface, treating the quantized expression as the indexed column.

Sources: [README.md:584-593]()

---

## Distance Metrics

Binary vectors use specialized distance metrics that operate on bit strings using bitwise operations.

### Hamming Distance

The Hamming distance counts the number of bit positions where two vectors differ.

**Computation**: `popcount(XOR(a, b))` - count the number of 1-bits in the XOR result.

**SQL Operator**: `<~>` (also available as function `hamming_distance(bit, bit)`)

**Example**:
```sql
SELECT '101'::bit(3) <~> '111'::bit(3);  -- Returns 1 (one bit differs)
```

**Operator Class**: `bit_hamming_ops` for HNSW indexes

### Jaccard Distance

The Jaccard distance measures dissimilarity based on set operations.

**Computation**: `1 - popcount(AND(a, b)) / popcount(OR(a, b))`

**SQL Operator**: `<%>` (also available as function `jaccard_distance(bit, bit)`)

**Example**:
```sql
SELECT '101'::bit(3) <%> '111'::bit(3);  -- Returns 1 - (2/3) = 0.333...
```

**Operator Class**: `bit_jaccard_ops` for HNSW indexes

**Use Cases**:
- Hamming distance: General-purpose binary similarity when all positions are equally important
- Jaccard distance: Set-based similarity when vectors represent presence/absence of features

Sources: [README.md:136-144](), [README.md:573-579](), [README.md:1029-1042]()

---

## Re-ranking for Improved Recall

Binary quantization typically reduces recall compared to full-precision search. The standard mitigation is a two-stage approach: use binary quantization for fast candidate retrieval, then re-rank candidates using the original vectors.

```mermaid
graph TB
    subgraph "Stage 1: Fast Filtering"
        QUERY["Query Vector<br/>[1.5, -2.3, 0.8, ...]"]
        QUANTIZE["binary_quantize()<br/>Convert to bits"]
        BIT_QUERY["bit(n) query"]
        INDEX["HNSW Index Scan<br/>Return top 20<br/>by Hamming distance"]
        CANDIDATES["20 candidate rows"]
    end
    
    subgraph "Stage 2: Precise Re-ranking"
        FETCH["Fetch original vectors<br/>from table"]
        RERANK["Compute exact distances<br/>L2, cosine, etc."]
        FINAL["Final top 5 results"]
    end
    
    QUERY --> QUANTIZE
    QUANTIZE --> BIT_QUERY
    BIT_QUERY --> INDEX
    INDEX --> CANDIDATES
    CANDIDATES --> FETCH
    FETCH --> RERANK
    RERANK --> FINAL
```

**Implementation Pattern**:

```sql
-- Retrieve more candidates than needed
SELECT * FROM (
    SELECT * FROM items 
    ORDER BY binary_quantize(embedding)::bit(n) <~> binary_quantize('[...]') 
    LIMIT 20
) 
-- Re-rank with original vectors
ORDER BY embedding <=> '[...]' 
LIMIT 5;
```

**Parameter Selection**:
- **Oversampling Factor**: Retrieve 3-5x more candidates than the final LIMIT
- **Stage 1 Distance**: Hamming distance for balanced filtering
- **Stage 2 Distance**: Match the distance metric of your use case (cosine, L2, etc.)

The outer `ORDER BY` must use `embedding` (not the quantized expression) to compute precise distances. This pattern trades some query latency for significantly better recall.

Sources: [README.md:596-601](), [README.md:650-656]()

---

## Dimension Limits and Type Support

Binary quantization expands the dimension limits available for indexing:

| Vector Type | HNSW Limit | Binary Quantized Limit |
|-------------|------------|------------------------|
| `vector` | 2,000 dims | 64,000 dims |
| `halfvec` | 4,000 dims | 64,000 dims |

**Type Compatibility**: The `binary_quantize()` function accepts both `vector` and `halfvec` inputs:

```sql
-- From vector
CREATE INDEX ON items USING hnsw 
  ((binary_quantize(embedding)::bit(3000)) bit_hamming_ops);

-- From halfvec
CREATE INDEX ON items USING hnsw 
  ((binary_quantize(embedding)::bit(3000)) bit_hamming_ops);
```

The 64,000 dimension limit comes from the PostgreSQL `bit` type's maximum length, not from any pgvector-specific restriction.

Sources: [README.md:248-254](), [README.md:368-373](), [README.md:949]()

---

## Implementation Details

### Implementation Details

The `binary_quantize()` function is implemented separately for `vector` and `halfvec` types, but both use the same algorithm.

**C Function Names**:
- `binary_quantize` in [src/vector.c:946-972]() for `vector` input
- `halfvec_binary_quantize` in [src/halfvec.c:902-928]() for `halfvec` input

**Internal Implementation**:
```c
// Pseudocode from src/vector.c:946-972
VarBit *result = InitBitVector(dim);
unsigned char *rx = VARBITS(result);
int count = (dim / 8) * 8;

// Process 8 dimensions at a time
for (i = 0; i < count; i += 8) {
    unsigned char result_byte = 0;
    for (j = 0; j < 8; j++)
        result_byte |= (ax[i + j] > 0) << (7 - j);
    rx[i / 8] = result_byte;
}

// Process remaining dimensions
for (; i < dim; i++)
    rx[i / 8] |= (ax[i] > 0) << (7 - (i % 8));
```

**Performance Optimizations**:
- Loop auto-vectorization on supported architectures
- No conditional branching in inner loop (bit arithmetic only)
- Byte-aligned memory access
- Fixed output size known at function start

**Storage Format**: The function returns a PostgreSQL `VarBit` type:
- Header: 8 bytes (includes VARSIZE and bit length)
- Data: `⌈dimensions / 8⌉` bytes

**Example Storage Calculation** (1024 dimensions):
- Input `vector(1024)`: 4104 bytes
- Output `bit(1024)`: 136 bytes (128 data + 8 header)
- Compression: 30.2x

Sources: [src/vector.c:946-972](), [src/halfvec.c:902-928](), [README.md:1024-1026]()

---

## Query Planning

The PostgreSQL query planner uses cost estimation to determine when to use the binary quantized index.

**Expression Index Matching**: The planner matches queries to expression indexes by comparing the query's ORDER BY expression to the indexed expression. For binary quantization, this requires exact string matching of `binary_quantize(column)::bit(n)`.

**Cost Estimation Factors**:
- Index size (bit vectors are ~30x smaller than vector)
- Number of tuples to scan (controlled by LIMIT)
- Distance operator cost (Hamming distance via popcount is faster than floating-point distance)
- Heap tuple fetch cost (if original vectors are needed)

**Index Scan vs Sequential Scan**: The cost estimator function `hnswcostestimate` compares index scan cost to sequential scan cost. Binary quantized indexes are favored when:
- Index fits in cache (smaller size helps)
- LIMIT is small relative to table size
- No complex filtering conditions

**Re-ranking Queries**: For two-stage queries with a subquery, the planner treats the inner and outer queries separately:
- Inner query: Index scan on quantized expression
- Outer query: Sequential scan on subquery result (typically small result set)

The subquery materialization barrier prevents the planner from pushing the outer ORDER BY into the inner query.

Sources: [README.md:584-601](), [README.md:698-702]()

---

## Common Usage Patterns

### Pattern 1: Direct Index Query

For applications where binary precision is acceptable:

```sql
CREATE INDEX ON embeddings USING hnsw 
  ((binary_quantize(vec)::bit(768)) bit_hamming_ops);

SELECT id FROM embeddings 
ORDER BY binary_quantize(vec)::bit(768) <~> binary_quantize('[...]') 
LIMIT 10;
```

### Pattern 2: Re-ranking for High Recall

For applications requiring precision:

```sql
SELECT * FROM (
    SELECT * FROM embeddings 
    ORDER BY binary_quantize(vec)::bit(768) <~> binary_quantize('[...]') 
    LIMIT 50
) ORDER BY vec <=> '[...]' LIMIT 10;
```

### Pattern 3: High-Dimensional Embeddings

For dimensions exceeding standard limits:

```sql
-- 4096 dimensions not possible with regular vector indexing
CREATE INDEX ON docs USING hnsw 
  ((binary_quantize(embedding)::bit(4096)) bit_hamming_ops);
```

### Pattern 4: Hybrid with Filtering

Combined with WHERE clauses:

```sql
SELECT * FROM (
    SELECT * FROM items 
    WHERE category = 'electronics'
    ORDER BY binary_quantize(embedding)::bit(512) <~> binary_quantize('[...]') 
    LIMIT 100
) ORDER BY embedding <=> '[...]' LIMIT 20;
```

Sources: [README.md:581-601](), [README.md:636-656]()

---

## Performance Considerations

### Index Build Time

Binary quantized indexes build faster than full-precision indexes:
- Smaller index size reduces I/O during construction
- Simpler distance computations during graph building
- Same parallelization options apply (`max_parallel_maintenance_workers`)

### Query Performance

**Advantages**:
- Faster distance computation (bitwise operations)
- Better cache utilization (smaller index pages)
- Can scan more candidates in the same time

**Disadvantages**:
- Re-ranking requires additional table lookups
- Two-stage queries have higher latency than single-stage
- Recall is lower without re-ranking

### Memory Usage

Binary quantization significantly reduces memory requirements:
- 32x smaller than `vector` type per dimension
- Enables keeping larger indexes in `shared_buffers`
- Reduces `maintenance_work_mem` requirements for index builds

**Example Memory Comparison** (1M vectors, 1024 dims):

| Type | Per Vector | Total Index Size |
|------|-----------|-----------------|
| `vector` | ~4 KB | ~4 GB |
| `bit` | ~128 B | ~128 MB |

Sources: [README.md:949](), [README.md:289-315]()

---

## Version History

Binary quantization support was introduced in version 0.7.0 with subsequent performance improvements:

| Version | Change |
|---------|--------|
| 0.7.0 | Initial `binary_quantize()` function and `bit` type indexing |
| 0.8.1 | Performance improvements to `binary_quantize()` function |

Sources: [CHANGELOG.md:48](), [CHANGELOG.md:9]()

---

# Page: CPU Optimization and Dispatching

# CPU Optimization and Dispatching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [src/bitvec.c](src/bitvec.c)
- [src/halfutils.c](src/halfutils.c)
- [src/halfutils.h](src/halfutils.h)
- [vector.control](vector.control)

</details>



## Purpose and Scope

This document describes how pgvector leverages modern CPU features to optimize vector distance calculations through runtime CPU feature detection and automatic code dispatching. The system selects the most efficient implementation based on available CPU instructions at extension initialization time.

For information about parallel index building, see page 7.1 (Parallel Index Building). For compiler optimization flags used during the build process, see page 8 (Development and Building).

## Overview

pgvector employs two complementary strategies to optimize performance on different CPU architectures:

1. **Runtime Dispatching**: For half-precision (`halfvec`) and bit vector operations, the system detects CPU features at initialization and selects optimized implementations using function pointers
2. **Compile-time Multi-versioning**: For full-precision (`vector`) operations, GCC's `target_clones` attribute generates multiple versions of functions that are automatically dispatched by the compiler

The following CPU instruction set extensions are leveraged:

| Extension | Purpose | Vector Types | Operations |
|-----------|---------|--------------|------------|
| **F16C** | Half-precision conversion | `halfvec` | Convert between FP16 and FP32 formats |
| **FMA** | Fused multiply-add | `vector`, `halfvec` | Optimize dot products and L2 distance |
| **AVX** | 256-bit SIMD | `halfvec` | Process 8 half-precision values simultaneously |
| **AVX512F** | 512-bit SIMD | `bit` | Process 64 bytes (512 bits) simultaneously |
| **AVX512VPOPCNTDQ** | Population count | `bit` | Fast Hamming distance calculation |
| **POPCNT** | Population count | `bit` | Fast bit counting (fallback) |

Sources: [src/halfutils.c:1-299](), [src/bitutils.c:1-223](), [src/vector.c:32-36]()

## Dispatching Architecture

```mermaid
graph TB
    subgraph "Extension Initialization"
        INIT["_PG_init()<br/>(vector.c:48-55)"]
        INIT --> BITVEC["BitvecInit()<br/>(bitutils.c:206)"]
        INIT --> HALFVEC["HalfvecInit()<br/>(halfutils.c:277)"]
    end
    
    subgraph "Runtime Dispatching (Function Pointers)"
        BITVEC --> BIT_DETECT["SupportsAvx512Popcount()<br/>CPUID detection"]
        BIT_DETECT --> BIT_DEFAULT["BitHammingDistanceDefault<br/>BitJaccardDistanceDefault"]
        BIT_DETECT --> BIT_AVX512["BitHammingDistanceAvx512Popcount<br/>BitJaccardDistanceAvx512Popcount"]
        
        HALFVEC --> HALF_DETECT["SupportsCpuFeature()<br/>Check AVX+F16C+FMA"]
        HALF_DETECT --> HALF_DEFAULT["HalfvecL2SquaredDistanceDefault<br/>HalfvecInnerProductDefault<br/>HalfvecCosineSimilarityDefault<br/>HalfvecL1DistanceDefault"]
        HALF_DETECT --> HALF_F16C["HalfvecL2SquaredDistanceF16c<br/>HalfvecInnerProductF16c<br/>HalfvecCosineSimilarityF16c<br/>HalfvecL1DistanceF16c"]
    end
    
    subgraph "Compile-time Multi-versioning (target_clones)"
        VEC_FUNC["VectorL2SquaredDistance<br/>VectorInnerProduct<br/>VectorCosineSimilarity<br/>VectorL1Distance"]
        VEC_FUNC --> VEC_DEFAULT["default version<br/>(no FMA)"]
        VEC_FUNC --> VEC_FMA["fma version<br/>(with FMA)"]
    end
    
    BIT_DEFAULT -.assigned to.-> BIT_PTR["BitHammingDistance(*)<br/>BitJaccardDistance(*)"]
    BIT_AVX512 -.assigned to.-> BIT_PTR
    HALF_DEFAULT -.assigned to.-> HALF_PTR["HalfvecL2SquaredDistance(*)<br/>HalfvecInnerProduct(*)<br/>HalfvecCosineSimilarity(*)<br/>HalfvecL1Distance(*)"]
    HALF_F16C -.assigned to.-> HALF_PTR
```

Sources: [src/vector.c:48-55](), [src/halfutils.c:277-298](), [src/bitutils.c:206-222]()

## Runtime Dispatching: Half Vector Operations

### CPU Feature Detection

Half vector operations use runtime CPU feature detection to select optimized implementations. The detection checks for AVX, F16C, and FMA support:

```mermaid
graph TB
    START["HalfvecInit()"] --> CPUID["Execute CPUID instruction<br/>(function 1)"]
    CPUID --> CHECK_XSAVE{"OSXSAVE bit set?"}
    CHECK_XSAVE -->|No| USE_DEFAULT["Use default implementations"]
    CHECK_XSAVE -->|Yes| CHECK_XGETBV["_xgetbv(0) & 6 == 6?<br/>(Check XMM/YMM enabled)"]
    CHECK_XGETBV -->|No| USE_DEFAULT
    CHECK_XGETBV -->|Yes| CHECK_FEATURES{"AVX & F16C & FMA<br/>all supported?"}
    CHECK_FEATURES -->|No| USE_DEFAULT
    CHECK_FEATURES -->|Yes| USE_F16C["Use F16C implementations"]
    
    USE_DEFAULT --> ASSIGN_DEFAULT["HalfvecL2SquaredDistance = Default<br/>HalfvecInnerProduct = Default<br/>HalfvecCosineSimilarity = Default<br/>HalfvecL1Distance = Default"]
    USE_F16C --> ASSIGN_F16C["HalfvecL2SquaredDistance = F16c<br/>HalfvecInnerProduct = F16c<br/>HalfvecCosineSimilarity = F16c<br/>HalfvecL1Distance = F16c"]
```

Sources: [src/halfutils.c:252-298](), [src/halfutils.h:13-16]()

### Function Pointer Declarations

The system uses global function pointers that are assigned during initialization:

| Function Pointer | Signature | Purpose |
|------------------|-----------|---------|
| `HalfvecL2SquaredDistance` | `float (*)(int dim, half *ax, half *bx)` | Squared Euclidean distance |
| `HalfvecInnerProduct` | `float (*)(int dim, half *ax, half *bx)` | Dot product |
| `HalfvecCosineSimilarity` | `double (*)(int dim, half *ax, half *bx)` | Cosine similarity |
| `HalfvecL1Distance` | `float (*)(int dim, half *ax, half *bx)` | Manhattan distance |

Sources: [src/halfutils.h:13-16](), [src/halfutils.c:22-25]()

### F16C SIMD Implementation

The F16C-optimized implementations use AVX intrinsics to process 8 half-precision values simultaneously:

**Key operations:**
- `_mm_loadu_si128()`: Load 128 bits (8 half values) unaligned
- `_mm256_cvtph_ps()`: Convert 8 FP16 to 8 FP32 using F16C
- `_mm256_fmadd_ps()`: Fused multiply-add on 8 FP32 values
- `_mm256_storeu_ps()`: Store results for horizontal reduction

**Example L2 Distance computation** (processes 8 dimensions per iteration):

```
for (i = 0; i < count; i += 8)
{
    Load 8 half values from ax[i:i+8]
    Load 8 half values from bx[i:i+8]
    Convert both to 8 float32 values
    diff = ax_float - bx_float
    distance += diff * diff  (using FMA)
}
Horizontal sum of 8 accumulated values
Process remaining dimensions with scalar code
```

Sources: [src/halfutils.c:44-76](), [src/halfutils.c:92-119](), [src/halfutils.c:145-192]()

### Conditional Compilation Directives

The F16C implementations are conditionally compiled based on:

| Macro | Condition | Source |
|-------|-----------|--------|
| `HALFVEC_DISPATCH` | Defined when runtime dispatching is enabled | Build system |
| `TARGET_F16C` | `__attribute__((target("avx,f16c,fma")))` on GCC/Clang, empty on MSVC | [src/halfutils.c:16-19]() |
| `TARGET_XSAVE` | `__attribute__((target("xsave")))` for XGETBV access | [src/halfutils.c:248-250]() |

Sources: [src/halfutils.c:6-20](), [src/halfutils.c:240-274]()

## Runtime Dispatching: Bit Vector Operations

### AVX512 Detection

Bit vector operations detect AVX512F and AVX512VPOPCNTDQ support:

```mermaid
graph TB
    START["BitvecInit()"] --> CPUID1["CPUID function 1"]
    CPUID1 --> CHECK_OSXSAVE{"OSXSAVE bit set?"}
    CHECK_OSXSAVE -->|No| USE_DEFAULT["Use default implementations"]
    CHECK_OSXSAVE -->|Yes| CHECK_XMM_YMM_ZMM["_xgetbv(0) & 0xe6 == 0xe6?<br/>(XMM, YMM, ZMM enabled)"]
    CHECK_XMM_YMM_ZMM -->|No| USE_DEFAULT
    CHECK_XMM_YMM_ZMM -->|Yes| CPUID7["CPUID function 7, subfunction 0"]
    CPUID7 --> CHECK_AVX512F{"AVX512F supported?"}
    CHECK_AVX512F -->|No| USE_DEFAULT
    CHECK_AVX512F -->|Yes| CHECK_VPOPCNTDQ{"AVX512VPOPCNTDQ<br/>supported?"}
    CHECK_VPOPCNTDQ -->|No| USE_DEFAULT
    CHECK_VPOPCNTDQ -->|Yes| USE_AVX512["Use AVX512 implementations"]
    
    USE_DEFAULT --> ASSIGN_DEFAULT["BitHammingDistance = Default<br/>BitJaccardDistance = Default"]
    USE_AVX512 --> ASSIGN_AVX512["BitHammingDistance = Avx512Popcount<br/>BitJaccardDistance = Avx512Popcount"]
```

Sources: [src/bitutils.c:171-222]()

### Function Pointer Declarations

| Function Pointer | Signature | Purpose |
|------------------|-----------|---------|
| `BitHammingDistance` | `uint64 (*)(uint32 bytes, unsigned char *ax, unsigned char *bx, uint64 distance)` | XOR + population count |
| `BitJaccardDistance` | `double (*)(uint32 bytes, unsigned char *ax, unsigned char *bx, uint64 ab, uint64 aa, uint64 bb)` | Jaccard distance calculation |

Sources: [src/bitutils.h:11-12](), [src/bitutils.c:44-45]()

### AVX512 SIMD Implementation

The AVX512 implementations process 64 bytes (512 bits) per iteration:

**Key operations:**
- `_mm512_loadu_si512()`: Load 512 bits unaligned
- `_mm512_xor_si512()`: XOR two 512-bit vectors
- `_mm512_popcnt_epi64()`: Population count on 8×64-bit lanes
- `_mm512_reduce_add_epi64()`: Horizontal sum of 8 64-bit values

**Hamming distance computation:**

```
for each 64-byte chunk:
    Load 512 bits from ax
    Load 512 bits from bx
    XOR the vectors
    POPCNT each 64-bit lane (8 counts)
    Accumulate 8 counts
Horizontal sum
Process remaining bytes with default implementation
```

Sources: [src/bitutils.c:74-93](), [src/bitutils.c:132-157]()

### Target Clones for POPCNT

The default bit implementations use GCC's `target_clones` attribute to generate optimized versions when the POPCNT instruction is not guaranteed at compile time:

```
// From bitutils.c:28-32
#if defined(USE_TARGET_CLONES) && !defined(__POPCNT__) && !defined(__llvm__)
#define BIT_TARGET_CLONES __attribute__((target_clones("default", "popcnt")))
#else
#define BIT_TARGET_CLONES
#endif
```

When enabled, this generates two versions of `BitHammingDistanceDefault` and `BitJaccardDistanceDefault`:

| Version | Implementation | Performance |
|---------|----------------|-------------|
| **default** | Uses `pg_number_of_ones[]` lookup table | ~10 cycles per byte |
| **popcnt** | Uses hardware POPCNT instruction | ~3 cycles per 64-bit word |

The compiler's IFUNC resolver automatically selects the appropriate version at program load time based on CPU capabilities. Note that LLVM is excluded due to bitcode generation issues.

**Implementation strategy:**
```
#ifdef popcount64
    // Use built-in __builtin_popcountl/ll or pg_popcount64
    for (bytes >= sizeof(uint64); ...)
        distance += popcount64(axs ^ bxs);
#endif
    // Fallback: byte-by-byte with lookup table
    for (i = 0; i < bytes; i++)
        distance += pg_number_of_ones[ax[i] ^ bx[i]];
```

Sources: [src/bitutils.c:28-32](), [src/bitutils.c:34-42](), [src/bitutils.c:47-71]()

## Compile-time Multi-versioning: Vector Operations

### Target Clones Attribute

Full-precision vector operations use GCC's `target_clones` to generate multiple function versions:

```c
#if defined(USE_TARGET_CLONES) && !defined(__FMA__)
#define VECTOR_TARGET_CLONES __attribute__((target_clones("default", "fma")))
#else
#define VECTOR_TARGET_CLONES
#endif
```

The attribute is applied to distance functions:

| Function | Lines | Purpose |
|----------|-------|---------|
| `VectorL2SquaredDistance` | [src/vector.c:549-563]() | L2 squared distance |
| `VectorInnerProduct` | [src/vector.c:596-606]() | Dot product |
| `VectorCosineSimilarity` | [src/vector.c:638-655]() | Cosine similarity |
| `VectorL1Distance` | [src/vector.c:714-724]() | Manhattan distance |

Sources: [src/vector.c:32-36](), [src/vector.c:549-724]()

### FMA Optimization

The FMA (Fused Multiply-Add) instruction combines multiplication and addition in a single operation with higher precision and throughput:

**Without FMA:**
```
for (i = 0; i < dim; i++)
    distance += ax[i] * bx[i];  // Two operations: mul, add
```

**With FMA:**
```
for (i = 0; i < dim; i++)
    distance = fma(ax[i], bx[i], distance);  // Single FMA operation
```

The compiler automatically vectorizes these loops and selects the appropriate version at runtime based on CPU capabilities.

Sources: [src/vector.c:549-606]()

### Auto-vectorization Comments

The code includes `/* Auto-vectorized */` comments to indicate loops that GCC/Clang optimize into SIMD instructions:

```c
VECTOR_TARGET_CLONES static float
VectorL2SquaredDistance(int dim, float *ax, float *bx)
{
    float distance = 0.0;
    
    /* Auto-vectorized */
    for (int i = 0; i < dim; i++)
    {
        float diff = ax[i] - bx[i];
        distance += diff * diff;
    }
    
    return distance;
}
```

Sources: [src/vector.c:549-563](), [src/halfvec.c:696-702]()

## Half-Precision Conversion Optimization

### Inline Conversion Functions

The `HalfToFloat4()` and `Float4ToHalf()` functions are critical hot paths with multiple implementation strategies:

```mermaid
graph TB
    CONVERT["HalfToFloat4(half num)"] --> CHECK_F16C{"F16C_SUPPORT<br/>defined?"}
    CHECK_F16C -->|Yes| USE_CVTSH["_cvtsh_ss(num)<br/>(single instruction)"]
    CHECK_F16C -->|No| CHECK_FLT16{"FLT16_SUPPORT<br/>defined?"}
    CHECK_FLT16 -->|Yes| USE_CAST["(float) num<br/>(native cast)"]
    CHECK_FLT16 -->|No| USE_SOFTWARE["Software conversion<br/>(bit manipulation)"]
    
    USE_CVTSH --> RETURN["Return float value"]
    USE_CAST --> RETURN
    USE_SOFTWARE --> EXTRACT["Extract sign, exponent, mantissa"]
    EXTRACT --> HANDLE_SPECIAL["Handle special values<br/>(inf, nan, subnormal)"]
    HANDLE_SPECIAL --> ASSEMBLE["Assemble float32 bits"]
    ASSEMBLE --> RETURN
```

Sources: [src/halfutils.h:62-141](), [src/halfutils.h:146-261]()

### Conversion Implementation Comparison

| Implementation | Condition | Performance | Code Location |
|----------------|-----------|-------------|---------------|
| **F16C Intrinsic** | `F16C_SUPPORT` defined | Fastest (1 instruction) | [src/halfutils.h:65-66](), [src/halfutils.h:149-150]() |
| **Native Cast** | `FLT16_SUPPORT` defined | Fast (compiler-generated) | [src/halfutils.h:67-68](), [src/halfutils.h:151-152]() |
| **Software** | Neither defined | Slower (50+ instructions) | [src/halfutils.h:69-140](), [src/halfutils.h:153-238]() |

The software implementation handles:
- Sign bit extraction and positioning
- Exponent bias conversion (FP16: -15, FP32: -127)
- Mantissa scaling
- Special cases: infinity, NaN, subnormal numbers
- Rounding for FP32→FP16 conversion

Sources: [src/halfutils.h:59-263]()

## Build-time Feature Detection

### Conditional Compilation Macros

The build system defines macros to enable/disable optimizations:

| Macro | Purpose | Set By |
|-------|---------|--------|
| `USE_DISPATCH` | Enable runtime dispatching on x86_64 | [Makefile]() |
| `USE_TARGET_CLONES` | Enable GCC target_clones | [Makefile]() |
| `F16C_SUPPORT` | F16C intrinsics available at compile time | [Makefile]() |
| `FLT16_SUPPORT` | Native `_Float16` type available | Compiler detection |
| `HALFVEC_DISPATCH` | Runtime half vector dispatching | [src/halfutils.c:6]() |
| `BIT_DISPATCH` | Runtime bit vector dispatching | [src/bitutils.c:7-9]() |

Sources: [src/halfutils.c:6-20](), [src/bitutils.c:7-9](), [src/vector.c:32-36]()

### Platform-specific Compilation

**CPUID Access:**
- GCC/Clang: `__get_cpuid()` from `<cpuid.h>` when `USE__GET_CPUID` defined
- MSVC: `__cpuid()` from `<intrin.h>`

**Target Attributes:**
- GCC/Clang: `__attribute__((target(...)))`
- MSVC: Empty macro (MSVC allows intrinsics without attributes)

Sources: [src/halfutils.c:9-13](), [src/bitutils.c:14-18]()

## Performance Characteristics

### Speedup from Optimizations

The dispatched implementations provide significant performance improvements over default code:

| Operation | Type | Default Implementation | Optimized Implementation | Typical Speedup |
|-----------|------|------------------------|--------------------------|-----------------|
| **L2 Distance** | `halfvec` | Scalar loop with `HalfToFloat4()` | F16C + FMA (8-wide SIMD) | ~6-8× |
| **Inner Product** | `halfvec` | Scalar multiply-accumulate | F16C + FMA (8-wide SIMD) | ~6-8× |
| **Cosine Similarity** | `halfvec` | Scalar 3-accumulator loop | F16C + FMA (8-wide SIMD) | ~6-8× |
| **L1 Distance** | `halfvec` | Scalar absolute difference | F16C + AVX abs (8-wide) | ~5-7× |
| **Hamming Distance** | `bit` | POPCNT or lookup table | AVX512 POPCNT (64-byte) | ~4-6× over POPCNT<br/>~8-12× over lookup |
| **Jaccard Distance** | `bit` | POPCNT or lookup table | AVX512 POPCNT (64-byte) | ~4-6× over POPCNT<br/>~8-12× over lookup |
| **L2/IP/Cosine/L1** | `vector` | Scalar or auto-vectorized | FMA (compiler vectorized) | ~1.5-2× |

Actual speedups depend on:
- Vector dimensionality (higher dimensions benefit more from SIMD)
- CPU microarchitecture (execution units, cache hierarchy)
- Memory access patterns (alignment, prefetching)

Sources: [src/halfutils.c:27-238](), [src/bitutils.c:47-157]()

### Throughput Analysis

**Half Vector Operations with F16C (8-wide processing):**
- Loads 128 bits (8 half-precision values) per iteration
- Converts 8 FP16 → 8 FP32 using `_mm256_cvtph_ps()` (single instruction)
- Processes with FMA: `_mm256_fmadd_ps()` (one FMA per 8 elements)
- Horizontal reduction: 8 partial sums accumulated, then summed
- Remainder: dimensions % 8 processed with scalar code

**Example loop structure:**
```
count = (dim / 8) * 8;          // Process 8 at a time
for (i = 0; i < count; i += 8)   // Main vectorized loop
    // 128-bit load + convert + FMA
for (; i < dim; i++)             // Remainder loop
    // Scalar processing
```

**Bit Vector Operations with AVX512 (512-bit processing):**
- Loads 512 bits (64 bytes, 512 bits) per iteration
- XOR/AND operations: `_mm512_xor_si512()`, `_mm512_and_si512()`
- POPCNT: `_mm512_popcnt_epi64()` on 8 lanes simultaneously
- Horizontal reduction: `_mm512_reduce_add_epi64()` sums 8×64-bit counts
- Remainder: handled by default implementation (POPCNT or lookup)

**Processing efficiency:**
- F16C: 8 half floats → 8×(load + convert + fma) = ~3-4 cycles/8 elements
- AVX512: 512 bits → 512×(xor + popcnt) = ~4-6 cycles/512 bits
- Memory bandwidth often the limiting factor for large vectors

Sources: [src/halfutils.c:44-76](), [src/halfutils.c:92-119](), [src/bitutils.c:74-93]()

## Extension Initialization Flow

```mermaid
sequenceDiagram
    participant PG as PostgreSQL
    participant Init as _PG_init()
    participant Bit as BitvecInit()
    participant Half as HalfvecInit()
    participant CPU as CPU Feature Detection
    
    PG->>Init: Load extension
    Init->>Bit: Initialize bit operations
    Bit->>CPU: SupportsAvx512Popcount()
    CPU-->>Bit: Feature flags
    alt AVX512F + AVX512VPOPCNTDQ available
        Bit->>Bit: Assign AVX512 implementations
    else Not available
        Bit->>Bit: Assign default implementations
    end
    
    Init->>Half: Initialize halfvec operations
    Half->>CPU: SupportsCpuFeature(AVX|F16C|FMA)
    CPU-->>Half: Feature flags
    alt All features available
        Half->>Half: Assign F16C implementations
    else Not available
        Half->>Half: Assign default implementations
    end
    
    Init-->>PG: Initialization complete
    
    Note over Init,Half: Function pointers now point to<br/>optimal implementations for this CPU
```

Sources: [src/vector.c:48-55](), [src/halfutils.c:277-298](), [src/bitutils.c:206-222]()

## Code Organization

### Key Source Files

| File | Lines | Purpose |
|------|-------|---------|
| [src/vector.c:32-36]() | 5 | `VECTOR_TARGET_CLONES` macro definition |
| [src/vector.c:549-724]() | 175 | Vector distance functions with target_clones |
| [src/halfutils.h:1-264]() | 264 | Half conversion inline functions and declarations |
| [src/halfutils.c:1-299]() | 299 | Half vector runtime dispatching and F16C implementations |
| [src/bitutils.h:1-17]() | 17 | Bit operation function pointer declarations |
| [src/bitutils.c:1-223]() | 223 | Bit vector runtime dispatching and AVX512 implementations |

Sources: [src/vector.c:1-1322](), [src/halfutils.c:1-299](), [src/halfutils.h:1-264](), [src/bitutils.c:1-223](), [src/bitutils.h:1-17]()

### Function Naming Conventions

**Runtime Dispatched Functions:**
- `{Type}{Operation}Default`: Portable C implementation
- `{Type}{Operation}F16c`: F16C/AVX optimized implementation
- `{Type}{Operation}Avx512Popcount`: AVX512 optimized implementation

Examples:
- `HalfvecL2SquaredDistanceDefault` vs `HalfvecL2SquaredDistanceF16c`
- `BitHammingDistanceDefault` vs `BitHammingDistanceAvx512Popcount`

**Target Clones Functions:**
- Standard function name (e.g., `VectorL2SquaredDistance`)
- Compiler generates `{name}.default` and `{name}.fma` variants
- IFUNC resolver selects at runtime

Sources: [src/halfutils.c:27-238](), [src/bitutils.c:47-157](), [src/vector.c:549-724]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)

</details>



Memory management in pgvector is critical for performance and scalability. The system uses different memory allocation strategies depending on the phase of operation (index building vs querying), the degree of parallelism (serial vs parallel builds), and the index method (HNSW vs IVFFlat). This page documents the memory allocation mechanisms, memory contexts, shared memory structures, and storage strategies used throughout pgvector.

For information about parallel index building mechanics, see [Parallel Index Building](#7.1). For information about index maintenance operations, see [Index Maintenance and VACUUM](#7.2).

---

## Build-Time Memory Management

pgvector's index build process uses different memory strategies depending on whether the graph fits into available memory and whether the build is parallel or serial.

### HNSW Two-Phase Build Strategy

HNSW builds occur in two distinct phases with different memory characteristics:

**Phase 1: In-Memory Phase**

The graph is held completely in memory using either backend-private memory (serial builds) or shared memory (parallel builds). Building continues in this phase until either:
- The graph is fully built (all tuples processed)
- Memory usage exceeds `maintenance_work_mem`

When the memory limit is reached, a notice is emitted and the system flushes the graph to disk:

```
NOTICE: hnsw graph no longer fits into maintenance_work_mem after 100000 tuples
DETAIL: Building will take significantly more time.
HINT: Increase maintenance_work_mem to speed up builds.
```

**Phase 2: On-Disk Phase**

After flushing, remaining tuples are inserted one-by-one directly to disk, similar to regular INSERT operations. This phase is significantly slower than the in-memory phase.

**Memory Management Diagram**

```mermaid
graph TB
    subgraph "HNSW Build Memory Flow"
        START["BuildCallback<br/>(table_index_build_scan)"]
        CHECK_MEM{"memoryUsed >= memoryTotal?"}
        IN_MEM["In-Memory Insert<br/>InsertTupleInMemory"]
        FLUSH["FlushPages<br/>CreateMetaPage<br/>CreateGraphPages<br/>WriteNeighborTuples"]
        ON_DISK["On-Disk Insert<br/>HnswInsertTupleOnDisk"]
        
        START --> CHECK_MEM
        CHECK_MEM -->|No| IN_MEM
        CHECK_MEM -->|Yes| FLUSH
        FLUSH --> ON_DISK
        IN_MEM --> CHECK_MEM
        ON_DISK --> CHECK_MEM
    end
    
    subgraph "Memory Tracking"
        GRAPH_MEM["HnswGraph.memoryUsed<br/>HnswGraph.memoryTotal"]
        ALLOC_LOCK["allocatorLock<br/>(LWLock)"]
        FLUSH_LOCK["flushLock<br/>(LWLock)"]
        
        GRAPH_MEM --> ALLOC_LOCK
        ALLOC_LOCK --> CHECK_MEM
        FLUSH_LOCK --> FLUSH
    end
    
    subgraph "Memory Limit"
        MWM["maintenance_work_mem<br/>(PostgreSQL GUC)"]
        MWM --> GRAPH_MEM
    end
```

Sources: [src/hnswbuild.c:476-564](), [src/hnswbuild.c:292-307]()

### IVFFlat Build Memory

IVFFlat has simpler memory requirements than HNSW. The k-means clustering phase uses temporary memory for centroids and sample data, but the bulk of the data is processed in a streaming fashion during the tuple assignment phase. Parallel builds coordinate through shared memory but do not hold the entire index structure in memory.

Sources: [README.md:393-401]()

---

## Memory Allocators

pgvector implements a pluggable allocator system to support different memory allocation strategies for serial and parallel builds.

### Allocator Architecture

```mermaid
graph TB
    subgraph "HnswAllocator Structure"
        ALLOC_STRUCT["HnswAllocator<br/>typedef struct"]
        ALLOC_FN["(*alloc)<br/>(Size size, void *state)"]
        STATE["void *state"]
        
        ALLOC_STRUCT --> ALLOC_FN
        ALLOC_STRUCT --> STATE
    end
    
    subgraph "Allocation Paths"
        HNSW_ALLOC["HnswAlloc<br/>(wrapper function)"]
        
        SERIAL_ALLOC["HnswMemoryContextAlloc<br/>(serial builds)"]
        PARALLEL_ALLOC["HnswSharedMemoryAlloc<br/>(parallel builds)"]
        
        HNSW_ALLOC -->|"allocator == NULL"| PALLOC["palloc<br/>(fallback)"]
        HNSW_ALLOC -->|"(*allocator->alloc)"| SERIAL_ALLOC
        HNSW_ALLOC -->|"(*allocator->alloc)"| PARALLEL_ALLOC
    end
    
    subgraph "Memory Tracking"
        SERIAL_ALLOC --> GRAPH_CTX["graphCtx<br/>MemoryContextMemAllocated"]
        PARALLEL_ALLOC --> MEMORY_USED["graph->memoryUsed<br/>(atomic increment)"]
    end
```

The allocator is initialized differently for serial and parallel builds:

**Serial Builds:**
```c
InitAllocator(&buildstate->allocator, &HnswMemoryContextAlloc, buildstate);
```

**Parallel Builds:**
```c
InitAllocator(&buildstate.allocator, &HnswSharedMemoryAlloc, &buildstate);
```

Sources: [src/hnswbuild.c:621-655](), [src/hnswutils.c:230-237](), [src/hnsw.h:241-245]()

### Serial Build Allocator

For serial builds, `HnswMemoryContextAlloc` allocates memory from the `graphCtx` memory context (a `GenerationContext`). Memory tracking is automatic via `MemoryContextMemAllocated`.

**Key Characteristics:**
- Uses `GenerationContext` optimized for append-only allocation patterns
- Memory is tracked via PostgreSQL's memory context system
- All allocations are automatically freed when context is deleted
- Graph uses regular C pointers

Sources: [src/hnswbuild.c:630-642](), [src/hnswbuild.c:706-711]()

### Parallel Build Allocator

For parallel builds, `HnswSharedMemoryAlloc` allocates from a large contiguous shared memory region (`hnswarea`). All graph pointers are stored as relative pointers (offsets from `hnswarea`) so they work across different process address spaces.

**Key Characteristics:**
- Allocates from pre-allocated shared memory segment
- Uses relative pointers (`relptr`) for cross-process access
- Manual memory tracking via `graph->memoryUsed`
- Requires `allocatorLock` for coordination

Sources: [src/hnswbuild.c:644-655](), [src/hnswbuild.c:509-548]()

---

## Shared Memory for Parallel Builds

Parallel HNSW builds allocate a large shared memory area to hold the entire graph structure. All worker processes map this area into their address space and use relative pointers to access elements.

### Shared Memory Layout

```mermaid
graph TB
    subgraph "Shared Memory Segments"
        DSM["dsm_segment<br/>(Dynamic Shared Memory)"]
        TOC["shm_toc<br/>(Table of Contents)"]
        
        DSM --> TOC
    end
    
    subgraph "TOC Entries"
        SHARED["PARALLEL_KEY_HNSW_SHARED<br/>HnswShared structure"]
        AREA["PARALLEL_KEY_HNSW_AREA<br/>hnswarea (graph memory)"]
        QUERY["PARALLEL_KEY_QUERY_TEXT<br/>debug_query_string"]
        TABLESCAN["ParallelTableScanDescData"]
        
        TOC --> SHARED
        TOC --> AREA
        TOC --> QUERY
        TOC --> TABLESCAN
    end
    
    subgraph "HnswShared Contents"
        METADATA["Immutable Metadata<br/>heaprelid, indexrelid<br/>isconcurrent"]
        WORKERS["Worker Coordination<br/>workersdonecv<br/>nparticipantsdone"]
        GRAPH_DATA["HnswGraph graphData<br/>(graph state)"]
        
        SHARED --> METADATA
        SHARED --> WORKERS
        SHARED --> GRAPH_DATA
    end
    
    subgraph "HnswGraph State"
        LOCKS["Locks<br/>lock (spinlock)<br/>entryLock (LWLock)<br/>allocatorLock (LWLock)<br/>flushLock (LWLock)"]
        PTRS["Graph Pointers<br/>head (relptr)<br/>entryPoint (relptr)"]
        MEM["Memory Tracking<br/>memoryUsed<br/>memoryTotal"]
        
        GRAPH_DATA --> LOCKS
        GRAPH_DATA --> PTRS
        GRAPH_DATA --> MEM
    end
    
    subgraph "hnswarea Memory"
        ELEMENTS["HnswElement structs<br/>(relative pointers)"]
        NEIGHBORS["HnswNeighborArray arrays"]
        VALUES["Vector values<br/>(detoasted)"]
        
        AREA --> ELEMENTS
        AREA --> NEIGHBORS
        AREA --> VALUES
    end
```

Sources: [src/hnswbuild.c:72-74](), [src/hnswbuild.c:210-227](), [src/hnsw.h:188-227]()

### Relative Pointers

The graph structure uses a union type that can hold either a regular pointer (serial builds) or a relative pointer (parallel builds):

**Pointer Macros:**

| Macro | Purpose |
|-------|---------|
| `HnswPtrAccess(base, hp)` | Dereference pointer (handles both types) |
| `HnswPtrStore(base, hp, value)` | Store pointer (handles both types) |
| `HnswPtrIsNull(base, hp)` | Check if pointer is NULL |
| `HnswPtrEqual(base, hp1, hp2)` | Compare two pointers |

When `base` is `NULL` (serial builds), regular pointers are used. When `base` points to `hnswarea` (parallel builds), relative pointers are used.

**Example Usage:**
```c
// Access element value
Datum value = HnswGetValue(base, element);
// Expands to: PointerGetDatum(HnswPtrAccess(base, (element)->value))

// Store neighbor list
HnswPtrStore(base, element->neighbors, neighborList);
```

Sources: [src/hnsw.h:101-108](), [src/hnswbuild.c:11-19]()

---

## Memory Contexts

pgvector uses PostgreSQL's memory context system to manage temporary allocations and prevent memory leaks.

### Memory Context Hierarchy

```mermaid
graph TB
    CURRENT["CurrentMemoryContext"]
    
    subgraph "Build Contexts"
        GRAPH_CTX["graphCtx<br/>GenerationContext<br/>1MB block size"]
        TMP_CTX["tmpCtx<br/>AllocSetContext<br/>Default sizes"]
        
        CURRENT --> GRAPH_CTX
        CURRENT --> TMP_CTX
    end
    
    subgraph "Insert Contexts"
        INSERT_CTX["insertCtx<br/>AllocSetContext<br/>Per-insert temporary"]
        UPDATE_CTX["updateCtx<br/>GenerationContext<br/>128KB blocks<br/>For neighbor updates"]
        
        CURRENT --> INSERT_CTX
        CURRENT --> UPDATE_CTX
    end
    
    subgraph "Vacuum Contexts"
        VACUUM_TMP["tmpCtx<br/>AllocSetContext<br/>Reset per page"]
        
        CURRENT --> VACUUM_TMP
    end
    
    subgraph "Scan Contexts"
        SCAN_TMP["tmpCtx<br/>AllocSetContext<br/>Reset per tuple"]
        
        CURRENT --> SCAN_TMP
    end
    
    subgraph "Usage Patterns"
        GRAPH_CTX --> GRAPH_DATA["Graph elements<br/>Neighbor arrays<br/>Vector values"]
        TMP_CTX --> BUILD_TEMP["Search candidates<br/>Temporary lists<br/>Reset frequently"]
        INSERT_CTX --> INSERT_TEMP["Datum copies<br/>Element structures"]
        UPDATE_CTX --> UPDATE_TEMP["Neighbor loading<br/>Reset per layer"]
    end
```

**Context Types and Purposes:**

| Context | Type | Purpose | Reset Frequency |
|---------|------|---------|-----------------|
| `graphCtx` | GenerationContext | Holds entire graph during in-memory build | Once (on flush) |
| `tmpCtx` (build) | AllocSetContext | Temporary allocations during BuildCallback | Per tuple |
| `insertCtx` | AllocSetContext | Temporary allocations during insert | Per insert |
| `updateCtx` | GenerationContext | Neighbor loading during update operations | Per layer |
| `tmpCtx` (vacuum) | AllocSetContext | Element loading during vacuum | Per page |
| `tmpCtx` (scan) | AllocSetContext | Search state during index scan | Per tuple batch |

**GenerationContext vs AllocSetContext:**

- **GenerationContext**: Optimized for append-only workloads. Used when memory grows monotonically until bulk reset. More efficient for graph building.
- **AllocSetContext**: General-purpose allocator with better behavior for variable-sized allocations and individual frees. Used for temporary work.

Sources: [src/hnswbuild.c:706-714](), [src/hnswinsert.c:547-554](), [src/hnswvacuum.c:593-595]()

---

## Query-Time Memory Management

Query operations use a different set of memory management strategies focused on controlling peak memory usage during search operations.

### Scan Memory Configuration

```mermaid
graph TB
    subgraph "Memory Parameters"
        WORK_MEM["work_mem<br/>(PostgreSQL GUC)"]
        SCAN_MEM_MULT["hnsw.scan_mem_multiplier<br/>(default: 1)"]
        MAX_MEM["maxMemory = work_mem * scan_mem_multiplier"]
        
        WORK_MEM --> MAX_MEM
        SCAN_MEM_MULT --> MAX_MEM
    end
    
    subgraph "Scan State"
        SCAN_OPAQUE["HnswScanOpaque"]
        W_LIST["w (result list)"]
        V_HASH["v (visited hash)"]
        DISCARDED["discarded<br/>(pairingheap)"]
        TMP_CTX["tmpCtx<br/>(reset per tuple)"]
        
        SCAN_OPAQUE --> W_LIST
        SCAN_OPAQUE --> V_HASH
        SCAN_OPAQUE --> DISCARDED
        SCAN_OPAQUE --> TMP_CTX
        SCAN_OPAQUE --> MAX_MEM
    end
    
    subgraph "Memory Growth"
        INITIAL["Initial search<br/>ef_search candidates"]
        ITERATIVE{"Iterative scan<br/>enabled?"}
        EXPAND["Expand search<br/>Add from discarded heap"]
        LIMIT_CHECK{"Exceeds<br/>maxMemory?"}
        STOP["Stop expanding"]
        
        INITIAL --> ITERATIVE
        ITERATIVE -->|Yes| EXPAND
        EXPAND --> LIMIT_CHECK
        LIMIT_CHECK -->|No| EXPAND
        LIMIT_CHECK -->|Yes| STOP
        ITERATIVE -->|No| STOP
    end
    
    MAX_MEM --> LIMIT_CHECK
```

**Key Memory Structures:**

| Structure | Purpose | Size |
|-----------|---------|------|
| `w` (List) | Result candidates | O(k) where k is LIMIT |
| `v` (Hash) | Visited elements tracking | O(ef_search * m * iterations) |
| `discarded` (Heap) | Pruned candidates for iterative scan | O(pruned elements) |
| Search candidates | HnswSearchCandidate structures | ~40 bytes each |

The `discarded` heap is only allocated when iterative scanning is enabled and grows as the search expands beyond the initial `ef_search` candidates.

Sources: [src/hnsw.h:365-383](), [src/hnswscan.c:1-500]() (full scan implementation), [README.md:524-530]()

### Iterative Scan Memory Control

When iterative scanning is enabled, memory can grow as additional candidates are explored. The `hnsw.scan_mem_multiplier` parameter controls the maximum memory allowed:

```sql
-- Allow up to 2x work_mem for iterative scans
SET hnsw.scan_mem_multiplier = 2;
```

If the memory limit is reached before finding enough results, the scan stops expanding. Increasing `hnsw.max_scan_tuples` may require increasing `scan_mem_multiplier` to be effective.

Sources: [README.md:524-530](), [src/hnsw.h:111-114]()

---

## TOAST Storage

PostgreSQL's TOAST (The Oversized-Attribute Storage Technique) mechanism automatically moves large values out-of-line when they don't fit on a page. Vector columns use the `external` storage strategy by default.

### TOAST Behavior

**Default Storage (external):**
- Values are automatically moved to TOAST tables when they exceed ~2KB
- Out-of-line values are detoasted on access
- Query planner may underestimate costs due to out-of-line storage

**Forcing Inline Storage (plain):**
```sql
ALTER TABLE items ALTER COLUMN embedding SET STORAGE PLAIN;
```

This forces vectors to be stored inline with the main table, which can:
- Improve query planning accuracy
- Enable better parallel scan cost estimation
- Increase page space usage

**Impact on Parallelism:**

The planner doesn't account for TOAST fetch costs in parallel scan estimates. For tables with TOASTed vectors, you may need to manually encourage parallel scans:

```sql
BEGIN;
SET LOCAL min_parallel_table_scan_size = 1;
SET LOCAL parallel_setup_cost = 1;
SELECT ...
COMMIT;
```

Sources: [README.md:904-920](), [CHANGELOG.md:73]()

---

## Memory Configuration Parameters

### PostgreSQL GUCs

| Parameter | Scope | Default | Purpose |
|-----------|-------|---------|---------|
| `maintenance_work_mem` | Build | 64MB | Maximum memory for in-memory HNSW graph |
| `work_mem` | Query | 4MB | Base memory for query operations |
| `shared_buffers` | Global | 128MB | Buffer cache (affects disk I/O) |

### pgvector-Specific Parameters

| Parameter | Scope | Default | Purpose |
|-----------|-------|---------|---------|
| `hnsw.scan_mem_multiplier` | Query | 1.0 | Multiplier for work_mem during iterative scans |
| `hnsw.max_scan_tuples` | Query | 20000 | Maximum tuples to visit in iterative scan |
| `max_parallel_maintenance_workers` | Build | 2 | Worker processes for parallel build (plus leader) |

### Sizing Guidelines

**For Builds:**

The entire in-memory graph size is approximately:
```
graph_size = num_elements * (element_size + neighbor_overhead + vector_size)
           ≈ num_elements * (200 + 8*m*(level+1) + vector_bytes)
```

For best performance, set `maintenance_work_mem` large enough to hold the entire graph:
```sql
-- For 1M vectors, 768 dimensions (3KB each), m=16, avg level ~3
-- ~1M * (200 + 8*16*4 + 3000) ≈ 3.7GB
SET maintenance_work_mem = '4GB';
```

**For Queries:**

Default `work_mem` is usually sufficient. Increase `scan_mem_multiplier` if iterative scans are hitting memory limits:
```sql
-- Allow more memory for complex filtered queries
SET hnsw.scan_mem_multiplier = 2;
```

Sources: [README.md:287-303](), [README.md:524-530](), [README.md:660-674]()

---

## Memory Deallocation and Cleanup

pgvector relies on PostgreSQL's memory context system for automatic cleanup. When a memory context is deleted, all allocations within it are freed automatically, preventing memory leaks.

**Build Cleanup:**
```c
static void
FreeBuildState(HnswBuildState * buildstate)
{
    MemoryContextDelete(buildstate->graphCtx);
    MemoryContextDelete(buildstate->tmpCtx);
}
```

**Insert Cleanup:**
```c
/* Delete memory context */
MemoryContextSwitchTo(oldCtx);
MemoryContextDelete(insertCtx);
```

For long-running operations that allocate repeatedly, temporary contexts are reset rather than deleted:
```c
/* Reset memory context */
MemoryContextSwitchTo(oldCtx);
MemoryContextReset(buildstate->tmpCtx);
```

Shared memory for parallel builds is managed by PostgreSQL's dynamic shared memory (DSM) system and is automatically cleaned up when workers exit.

Sources: [src/hnswbuild.c:726-731](), [src/hnswinsert.c:790-793](), [src/hnswbuild.c:593-596]()

---

# Page: Development and Building

# Development and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [vector.control](vector.control)

</details>



This page provides an overview of pgvector's build system, compilation process, testing infrastructure, and continuous integration pipeline. It covers the tools and processes used to transform source code into distributable artifacts across multiple platforms and PostgreSQL versions.

For detailed instructions on compiling from source, see [Building from Source](#8.1). For platform-specific build considerations, see [Platform-Specific Builds](#8.2). For Docker-related deployment, see [Docker Deployment](#8.3). For information about the test suite, see [Testing Infrastructure](#8.4). For details about the automated build pipeline, see [CI/CD Pipeline](#8.5).

## Build System Architecture

pgvector uses PostgreSQL's PGXS (PostgreSQL Extension Build Infrastructure) as its build framework, with platform-specific Makefiles that handle compilation, installation, and testing across Unix-like systems and Windows.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        CONTROL["vector.control<br/>Extension metadata"]
        META["META.json<br/>PGXN package info"]
        MAKEFILE["Makefile<br/>Unix/Linux/macOS"]
        MAKEFILEWIN["Makefile.win<br/>Windows MSVC"]
    end
    
    subgraph "Source Files"
        C_SRC["C Source Files<br/>src/*.c<br/>19 object files"]
        SQL_SRC["sql/vector.sql<br/>Base SQL script"]
        HEADERS["Header Files<br/>src/*.h<br/>vector.h, halfvec.h, sparsevec.h"]
        MIGRATIONS["sql/vector--*--*.sql<br/>Upgrade scripts"]
    end
    
    subgraph "PostgreSQL PGXS"
        PG_CONFIG["pg_config<br/>PostgreSQL configuration"]
        PGXS["PGXS Framework<br/>$(shell $(PG_CONFIG) --pgxs)"]
    end
    
    subgraph "Compilation"
        DETECT["Platform Detection<br/>uname -s, uname -m, uname -p"]
        OPTFLAGS["Optimization Flags<br/>-march=native (x86-64)<br/>default (ARM/PPC/RISC-V)"]
        VECTORIZE["Auto-vectorization<br/>-ftree-vectorize<br/>-fassociative-math"]
        CC["Compiler<br/>GCC/Clang/MSVC"]
    end
    
    subgraph "Build Artifacts"
        OBJS["Object Files<br/>src/*.o or src/*.obj"]
        SHLIB["Shared Library<br/>vector.so or vector.dll"]
        SQL_BUILT["sql/vector--0.8.1.sql<br/>Versioned SQL"]
    end
    
    subgraph "Installation"
        PKGLIBDIR["$(PKGLIBDIR)<br/>Shared library location"]
        SHAREDIR["$(SHAREDIR)/extension<br/>SQL scripts and control"]
        INCLUDEDIR["$(INCLUDEDIR_SERVER)/extension/vector<br/>Header files"]
    end
    
    CONTROL --> PGXS
    META --> PGXS
    MAKEFILE --> PGXS
    MAKEFILEWIN --> PG_CONFIG
    
    C_SRC --> CC
    SQL_SRC --> SQL_BUILT
    
    PG_CONFIG --> PGXS
    PGXS --> DETECT
    DETECT --> OPTFLAGS
    OPTFLAGS --> VECTORIZE
    VECTORIZE --> CC
    
    CC --> OBJS
    OBJS --> SHLIB
    
    SHLIB --> PKGLIBDIR
    SQL_BUILT --> SHAREDIR
    MIGRATIONS --> SHAREDIR
    CONTROL --> SHAREDIR
    HEADERS --> INCLUDEDIR
```

**Sources:** [Makefile:1-90](), [Makefile.win:1-78](), [vector.control:1-5](), [META.json:1-49]()

### PGXS Integration

The build system integrates with PostgreSQL's extension framework through PGXS, which provides standard build targets and installation paths:

| Target | Description | Command |
|--------|-------------|---------|
| `all` | Build shared library and SQL scripts | `make` |
| `install` | Install extension files | `make install` |
| `installcheck` | Run SQL regression tests | `make installcheck` |
| `prove_installcheck` | Run Perl TAP tests | `make prove_installcheck` |
| `clean` | Remove build artifacts | `make clean` |
| `dist` | Create distribution archive | `make dist` |

The Makefile declares the extension through PGXS variables:

```
EXTENSION = vector
MODULE_big = vector
DATA = migration scripts
DATA_built = versioned SQL
OBJS = compiled object files
```

**Sources:** [Makefile:1-8](), [Makefile:51-53]()

## Compilation Process

### Source to Object Compilation

The compilation process transforms 19 C source files into object files, which are then linked into a shared library:

```mermaid
graph LR
    subgraph "Vector Type Sources"
        VECTOR_C["src/vector.c"]
        HALFVEC_C["src/halfvec.c"]
        SPARSEVEC_C["src/sparsevec.c"]
        BITVEC_C["src/bitvec.c"]
    end
    
    subgraph "HNSW Index Sources"
        HNSW_C["src/hnsw.c"]
        HNSWBUILD_C["src/hnswbuild.c"]
        HNSWINSERT_C["src/hnswinsert.c"]
        HNSWSCAN_C["src/hnswscan.c"]
        HNSWUTILS_C["src/hnswutils.c"]
        HNSWVACUUM_C["src/hnswvacuum.c"]
    end
    
    subgraph "IVFFlat Index Sources"
        IVFFLAT_C["src/ivfflat.c"]
        IVFBUILD_C["src/ivfbuild.c"]
        IVFINSERT_C["src/ivfinsert.c"]
        IVFSCAN_C["src/ivfscan.c"]
        IVFKMEANS_C["src/ivfkmeans.c"]
        IVFUTILS_C["src/ivfutils.c"]
        IVFVACUUM_C["src/ivfvacuum.c"]
    end
    
    subgraph "Utility Sources"
        HALFUTILS_C["src/halfutils.c"]
        BITUTILS_C["src/bitutils.c"]
    end
    
    subgraph "Object Files"
        OBJ["19 .o files<br/>(Unix/Linux/macOS)<br/>or .obj files (Windows)"]
    end
    
    subgraph "Shared Library"
        SHLIB["vector.so<br/>(Unix/Linux/macOS)<br/>or vector.dll (Windows)"]
    end
    
    VECTOR_C --> OBJ
    HALFVEC_C --> OBJ
    SPARSEVEC_C --> OBJ
    BITVEC_C --> OBJ
    HNSW_C --> OBJ
    HNSWBUILD_C --> OBJ
    HNSWINSERT_C --> OBJ
    HNSWSCAN_C --> OBJ
    HNSWUTILS_C --> OBJ
    HNSWVACUUM_C --> OBJ
    IVFFLAT_C --> OBJ
    IVFBUILD_C --> OBJ
    IVFINSERT_C --> OBJ
    IVFSCAN_C --> OBJ
    IVFKMEANS_C --> OBJ
    IVFUTILS_C --> OBJ
    IVFVACUUM_C --> OBJ
    HALFUTILS_C --> OBJ
    BITUTILS_C --> OBJ
    
    OBJ --> SHLIB
```

**Sources:** [Makefile:7](), [Makefile.win:5]()

### Platform-Specific Optimization Detection

The build system detects the target platform and sets appropriate optimization flags:

```mermaid
graph TB
    START["Build Invocation<br/>make or nmake"]
    
    DETECT_OS["Platform Detection<br/>uname -s"]
    
    LINUX["Linux<br/>OPTFLAGS = -march=native"]
    DARWIN["Darwin (macOS)<br/>Check processor"]
    WINDOWS["Windows<br/>OPTFLAGS = (none)"]
    
    ARM_CHECK["uname -p = arm?"]
    ARM_MAC["Mac ARM<br/>OPTFLAGS = (none)"]
    INTEL_MAC["Mac Intel<br/>OPTFLAGS = -march=native"]
    
    ARCH_CHECK["Check uname -m"]
    PPC["PowerPC<br/>ppc64*<br/>OPTFLAGS = (none)"]
    RISCV["RISC-V64<br/>riscv64<br/>OPTFLAGS = (none)"]
    X86["x86-64<br/>OPTFLAGS = -march=native"]
    
    VECTORIZE["Add Vectorization Flags<br/>Unix: -ftree-vectorize -fassociative-math<br/>-fno-signed-zeros -fno-trapping-math<br/>Windows: /O2 /fp:fast"]
    
    COMPILE["Compile with PG_CFLAGS"]
    
    START --> DETECT_OS
    DETECT_OS --> LINUX
    DETECT_OS --> DARWIN
    DETECT_OS --> WINDOWS
    
    DARWIN --> ARM_CHECK
    ARM_CHECK -->|Yes| ARM_MAC
    ARM_CHECK -->|No| INTEL_MAC
    
    LINUX --> ARCH_CHECK
    ARCH_CHECK --> PPC
    ARCH_CHECK --> RISCV
    ARCH_CHECK --> X86
    
    LINUX --> VECTORIZE
    ARM_MAC --> VECTORIZE
    INTEL_MAC --> VECTORIZE
    PPC --> VECTORIZE
    RISCV --> VECTORIZE
    X86 --> VECTORIZE
    WINDOWS --> VECTORIZE
    
    VECTORIZE --> COMPILE
```

**Sources:** [Makefile:14-38](), [Makefile.win:11-17]()

The Makefile implements this detection logic:

- **Mac ARM**: Detected via `uname -s = Darwin` and `uname -p = arm`, no `-march=native` [Makefile:18-23]()
- **PowerPC**: Detected via `ppc64*` in `uname -m`, no `-march=native` [Makefile:25-28]()
- **RISC-V64**: Detected via `uname -m = riscv64`, no `-march=native` [Makefile:30-33]()
- **x86-64 and others**: Use `-march=native` to enable CPU-specific optimizations [Makefile:15]()

### Compiler Optimization Flags

The build system applies aggressive optimization flags to enable auto-vectorization:

| Platform | Flags | Purpose |
|----------|-------|---------|
| GCC/Clang | `-ftree-vectorize` | Enable auto-vectorization |
| GCC/Clang | `-fassociative-math` | Allow floating-point reordering |
| GCC/Clang | `-fno-signed-zeros` | Treat +0 and -0 as equal |
| GCC/Clang | `-fno-trapping-math` | Assume no FP traps |
| GCC/Clang | `-march=native` | Use CPU-specific instructions |
| MSVC | `/O2` | Full optimization |
| MSVC | `/fp:fast` | Fast floating-point model |

**Sources:** [Makefile:38](), [Makefile.win:17]()

## SQL Script Generation

The build process generates versioned SQL scripts from the base SQL file:

```mermaid
graph LR
    BASE["sql/vector.sql<br/>Base SQL definitions"]
    VERSION["EXTVERSION = 0.8.1<br/>Makefile variable"]
    BUILT["sql/vector--0.8.1.sql<br/>Versioned script"]
    MIGRATIONS["sql/vector--*--*.sql<br/>Migration scripts"]
    
    BASE --> BUILT
    VERSION --> BUILT
    BUILT --> INSTALL["Installation<br/>$(SHAREDIR)/extension"]
    MIGRATIONS --> INSTALL
```

The target `sql/$(EXTENSION)--$(EXTVERSION).sql` simply copies the base SQL file to create a versioned script.

**Sources:** [Makefile:46-49](), [Makefile.win:53-54]()

## Testing Infrastructure Overview

pgvector includes two types of tests:

### SQL Regression Tests

SQL regression tests verify extension functionality through SQL queries. The test framework uses PostgreSQL's `pg_regress` utility:

```mermaid
graph TB
    TEST_SQL["test/sql/*.sql<br/>Test input scripts"]
    EXPECTED["test/expected/*.out<br/>Expected output"]
    
    PG_REGRESS["pg_regress<br/>PostgreSQL test runner"]
    
    ACTUAL["results/*.out<br/>Actual output"]
    
    DIFF["regression.diffs<br/>Differences (if any)"]
    
    TEST_SQL --> PG_REGRESS
    PG_REGRESS --> ACTUAL
    EXPECTED --> DIFF
    ACTUAL --> DIFF
```

Test files include:
- `test/sql/bit.sql` - Binary vector tests
- `test/sql/btree.sql` - B-tree index tests
- `test/sql/cast.sql` - Type casting tests
- `test/sql/copy.sql` - COPY command tests
- `test/sql/halfvec.sql` - Half-precision vector tests
- `test/sql/hnsw_*.sql` - HNSW index tests
- `test/sql/ivfflat_*.sql` - IVFFlat index tests
- `test/sql/sparsevec.sql` - Sparse vector tests
- `test/sql/vector_type.sql` - Vector type tests

**Sources:** [Makefile:10-12](), [Makefile.win:8-9]()

### Perl TAP Tests

Perl TAP (Test Anything Protocol) tests provide more advanced testing capabilities through the `prove` utility:

```mermaid
graph TB
    TAP_TESTS["test/t/*.pl<br/>Perl test scripts"]
    PERL_LIB["test/perl/<br/>Test helper modules"]
    PG_PERL["PostgreSQL Perl modules<br/>PostgreSQL::Test::*"]
    
    PROVE["prove<br/>TAP test runner"]
    
    TMP["tmp_check/<br/>Temporary test database"]
    
    TAP_TESTS --> PROVE
    PERL_LIB --> PROVE
    PG_PERL --> PROVE
    PROVE --> TMP
```

The `prove_installcheck` target runs TAP tests with appropriate Perl module paths.

**Sources:** [Makefile:56-65](), [.github/workflows/build.yml:43]()

## CI/CD Pipeline Overview

The GitHub Actions CI/CD pipeline tests pgvector across multiple platforms and PostgreSQL versions:

```mermaid
graph TB
    TRIGGER["Push/Pull Request<br/>GitHub trigger"]
    
    subgraph "Test Matrix"
        UBUNTU["ubuntu job<br/>7 configurations<br/>PG 13-19<br/>Ubuntu 22.04/24.04<br/>x86-64 and ARM64"]
        MAC["mac job<br/>2 configurations<br/>PG 14, 18<br/>macOS 15/26<br/>Intel and Apple Silicon"]
        WINDOWS["windows job<br/>2 configurations<br/>PG 14, 17<br/>Windows 2022/2025"]
        I386["i386 job<br/>1 configuration<br/>PG 15<br/>Debian 12 i386"]
        VALGRIND["valgrind job<br/>1 configuration<br/>PG 18<br/>Memory leak detection"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v6"]
        SETUP["ankane/setup-postgres@v1<br/>or ankane/setup-postgres-valgrind@v1"]
        MAKE["make<br/>with PG_CFLAGS"]
        INSTALL["make install"]
        REGRESSION["make installcheck"]
        TAP["make prove_installcheck"]
    end
    
    subgraph "Analysis"
        SCAN["scan-build<br/>Static analysis (macOS)"]
        VALGRIND_RUN["Valgrind<br/>Memory leak check"]
    end
    
    TRIGGER --> UBUNTU
    TRIGGER --> MAC
    TRIGGER --> WINDOWS
    TRIGGER --> I386
    TRIGGER --> VALGRIND
    
    UBUNTU --> CHECKOUT
    MAC --> CHECKOUT
    WINDOWS --> CHECKOUT
    I386 --> CHECKOUT
    VALGRIND --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> MAKE
    MAKE --> INSTALL
    INSTALL --> REGRESSION
    REGRESSION --> TAP
    
    MAC --> SCAN
    VALGRIND --> VALGRIND_RUN
```

**Sources:** [.github/workflows/build.yml:1-144]()

### Platform Coverage

| Platform | PostgreSQL Versions | Runner | Architecture |
|----------|---------------------|--------|--------------|
| Ubuntu 24.04 | 17, 18, 19 | ubuntu-24.04 | x86-64 |
| Ubuntu 24.04 ARM | 16 | ubuntu-24.04-arm | ARM64 |
| Ubuntu 22.04 | 13, 15 | ubuntu-22.04 | x86-64 |
| Ubuntu 22.04 ARM | 14 | ubuntu-22.04-arm | ARM64 |
| macOS 26 | 18 | macos-26 | Apple Silicon |
| macOS 15 Intel | 14 | macos-15-intel | x86-64 |
| Windows 2025 | 17 | windows-2025 | x86-64 |
| Windows 2022 | 14 | windows-2022 | x86-64 |
| Debian 12 i386 | 15 | ubuntu-latest + container | i386 |
| Valgrind | 18 | ubuntu-latest | x86-64 |

**Sources:** [.github/workflows/build.yml:4-144]()

### Build Configuration

The CI pipeline compiles with strict warning flags to catch potential issues:

**Unix/Linux/macOS:**
```
PG_CFLAGS = -DUSE_ASSERT_CHECKING -Wall -Wextra -Werror 
            -Wno-unused-parameter -Wno-sign-compare
            -Wno-missing-field-initializers (PG >= 18)
```

**Windows:**
MSVC uses default flags with `/O2 /fp:fast` optimization.

**Sources:** [.github/workflows/build.yml:33](), [.github/workflows/build.yml:62]()

## Distribution Channels

pgvector is distributed through multiple channels:

### Docker Images

Docker images are built for multiple platforms using `docker buildx`:

```mermaid
graph TB
    DOCKERFILE["Dockerfile<br/>Multi-stage build"]
    BASE["postgres:$PG_MAJOR-$DEBIAN_CODENAME<br/>Base image"]
    
    CLONE["Clone pgvector v0.8.1"]
    BUILD["Install build dependencies<br/>build-essential, postgresql-server-dev"]
    COMPILE["make clean && make OPTFLAGS=<br/>Portable build"]
    INSTALL["make install"]
    CLEANUP["Remove build dependencies<br/>Minimize image size"]
    
    DOCKER_SINGLE["docker build<br/>Single platform"]
    DOCKER_MULTI["docker buildx build<br/>--platform linux/amd64,linux/arm64"]
    
    REGISTRY["Docker Hub<br/>pgvector/pgvector:pg$PG_MAJOR<br/>pgvector/pgvector:$VERSION-pg$PG_MAJOR"]
    
    DOCKERFILE --> BASE
    BASE --> CLONE
    CLONE --> BUILD
    BUILD --> COMPILE
    COMPILE --> INSTALL
    INSTALL --> CLEANUP
    
    CLEANUP --> DOCKER_SINGLE
    CLEANUP --> DOCKER_MULTI
    
    DOCKER_MULTI --> REGISTRY
```

The Makefile provides targets:
- `make docker PG_MAJOR=17` - Build local image
- `make docker-release PG_MAJOR=17` - Build and push multi-platform (bookworm)
- `make docker-release-trixie PG_MAJOR=17` - Build and push multi-platform (trixie)

**Sources:** [Dockerfile:1-24](), [Makefile:74-90]()

### Package Managers

pgvector is available through various package managers:
- **Homebrew** (macOS/Linux)
- **APT** (Debian/Ubuntu)
- **Yum/DNF** (RHEL/CentOS/Fedora)
- **pkg** (FreeBSD)
- **APK** (Alpine Linux)
- **conda** (Anaconda/Miniconda)

### PGXN Repository

pgvector is registered in the PostgreSQL Extension Network (PGXN) using the metadata in `META.json`:

```json
{
  "name": "vector",
  "version": "0.8.1",
  "provides": {
    "vector": {
      "file": "sql/vector.sql",
      "version": "0.8.1"
    }
  }
}
```

**Sources:** [META.json:1-49]()

## Build Variables and Customization

Developers can customize the build process through environment variables and Make variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `PG_CONFIG` | Path to pg_config | `pg_config` (in PATH) |
| `OPTFLAGS` | Optimization flags | `-march=native` (platform-dependent) |
| `PG_CFLAGS` | Additional compiler flags | Auto-generated |
| `PGROOT` | PostgreSQL root (Windows) | Must be set |
| `PG_MAJOR` | PostgreSQL major version (Docker) | 17 |
| `DEBIAN_CODENAME` | Debian version (Docker) | bookworm |

To compile for portability without CPU-specific optimizations:
```bash
make OPTFLAGS=""
```

To use a specific PostgreSQL installation:
```bash
make PG_CONFIG=/path/to/pg_config
```

**Sources:** [Makefile:14](), [Makefile:51](), [Makefile:74](), [Dockerfile:3-4](), [Makefile.win:24-26]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [README.md](README.md)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [vector.control](vector.control)

</details>



This document provides instructions for compiling pgvector from source code on different platforms. It covers the build prerequisites, platform-specific build processes, configuration options, and installation steps.

For instructions on using pre-built packages or Docker images, see [Installation](#2.1). For platform-specific build optimizations and compiler flags, see [Platform-Specific Builds](#8.2). For information about the CI/CD testing infrastructure, see [CI/CD Pipeline](#8.5).

## Overview

pgvector uses PostgreSQL's extension build infrastructure (PGXS) on Unix-like systems and a custom nmake-based build system on Windows. The build process compiles 19 C source files into a shared library that PostgreSQL can load as an extension.

### Build Output Artifacts

| Artifact | Unix | Windows | Purpose |
|----------|------|---------|---------|
| Shared Library | `vector.so` | `vector.dll` | Extension binary |
| SQL Scripts | `sql/vector--*.sql` | `sql\vector--*.sql` | Installation and upgrade definitions |
| Control File | `vector.control` | `vector.control` | Extension metadata |
| Header Files | `src/*.h` | `src\*.h` | Type definitions for C integration |

Sources: [Makefile:4-8](), [Makefile.win:1-6](), [vector.control:1-5]()

## Build Process Flow

This diagram shows how the build system transforms source code into installed extension artifacts through specific Makefile targets and rules.

```mermaid
graph TB
    subgraph "Prerequisites"
        pg_config["pg_config<br/>PG_CONFIG variable"]
        PGXS["PGXS build system<br/>$(shell pg_config --pgxs)"]
        compiler["C Compiler<br/>CC from PGXS"]
    end
    
    subgraph "Source Files [Makefile:7-8]"
        OBJS["OBJS = 19 .o files<br/>src/vector.o<br/>src/hnsw*.o (6 files)<br/>src/ivf*.o (7 files)<br/>src/halfvec.o src/sparsevec.o<br/>src/bitvec.o src/bitutils.o<br/>src/halfutils.o"]
        SQL_SRC["sql/vector.sql"]
        HEADERS["HEADERS = 3 files<br/>src/vector.h<br/>src/halfvec.h<br/>src/sparsevec.h"]
    end
    
    subgraph "Build Targets [Makefile:46-53]"
        all_target["all target<br/>(default)"]
        sql_built["DATA_built =<br/>sql/vector--0.8.1.sql"]
        install_target["install target<br/>(PGXS)"]
    end
    
    subgraph "Configuration [Makefile:15-38]"
        OPTFLAGS["OPTFLAGS = -march=native<br/>(cleared on ARM/PowerPC/RISC-V)"]
        PG_CFLAGS["PG_CFLAGS +=<br/>-ftree-vectorize<br/>-fassociative-math<br/>-fno-signed-zeros<br/>-fno-trapping-math"]
    end
    
    subgraph "Compilation [PGXS implicit rules]"
        compile_step["Compile: .c → .o<br/>$(CC) $(CFLAGS) $(PG_CFLAGS)"]
        link_step["Link: $(OBJS) → vector.so<br/>MODULE_big = vector"]
    end
    
    subgraph "Installation Paths [PGXS variables]"
        pkglibdir["$(pkglibdir)/vector.so"]
        sharedir["$(datadir)/extension/<br/>vector.control<br/>vector--*.sql"]
        includedir["$(includedir_server)/<br/>extension/vector/*.h"]
    end
    
    pg_config --> PGXS
    PGXS --> all_target
    compiler --> compile_step
    
    SQL_SRC --> sql_built
    sql_built --> all_target
    
    OBJS --> compile_step
    HEADERS --> compile_step
    
    OPTFLAGS --> PG_CFLAGS
    PG_CFLAGS --> compile_step
    
    compile_step --> link_step
    link_step --> install_target
    
    install_target --> pkglibdir
    install_target --> sharedir
    install_target --> includedir
```

Sources: [Makefile:1-53](), [Makefile.win:1-62](), [.github/workflows/build.yml:31-36]()

## Prerequisites

### PostgreSQL Development Files

The build process requires PostgreSQL server development files, including:

- `pg_config` binary for locating PostgreSQL installation paths
- PostgreSQL server header files (`server/*.h`)
- PGXS build infrastructure (`$(shell $(PG_CONFIG) --pgxs)`)

**Supported PostgreSQL Versions:** 13, 14, 15, 16, 17, 18, 19

Sources: [META.json:14-17](), [.github/workflows/build.yml:10-24]()

### C Compiler

| Platform | Compiler | Required |
|----------|----------|----------|
| Linux | GCC 4.9+ or Clang 3.4+ | Yes |
| macOS | Clang (Xcode Command Line Tools) | Yes |
| Windows | MSVC 2022 or later | Yes |

Sources: [.github/workflows/build.yml:100-106](), [Makefile:31-39](), [Makefile.win:11-21]()

### Build Tools

- **Unix/Linux/macOS:** GNU Make (invoked via PGXS)
- **Windows:** nmake (part of Visual Studio)

Sources: [Makefile:46-48](), [Makefile.win:45-51]()

## Unix/Linux Build Process

### Basic Build Steps

1. **Clone or extract the source code:**
   ```bash
   git clone https://github.com/pgvector/pgvector.git
   cd pgvector
   ```

2. **Compile the extension:**
   ```bash
   make
   ```
   This invokes [Makefile:41-44]() to build `sql/vector--0.8.1.sql` and then includes PGXS to compile all object files.

3. **Install the extension:**
   ```bash
   sudo make install
   ```
   This copies artifacts to PostgreSQL's extension directories.

Sources: [.github/workflows/build.yml:31-36](), [Makefile:46-48]()

### Specifying PostgreSQL Location

If you have multiple PostgreSQL installations or `pg_config` is not in your PATH:

```bash
make PG_CONFIG=/path/to/pg_config
sudo make PG_CONFIG=/path/to/pg_config install
```

The `PG_CONFIG` variable is defined at [Makefile:46]() and used by PGXS to locate all PostgreSQL paths.

Sources: [Makefile:46](), [.github/workflows/build.yml:35]()

### Compilation Details and Object Files

The build process compiles 19 C source files into object files, organized by functional subsystem. The complete list is defined at [Makefile:7]().

**Compilation Phases by Subsystem:**

```mermaid
graph TB
    subgraph "Type System [Makefile:7]"
        vector_c["src/vector.c<br/>→ vector.o"]
        halfvec_c["src/halfvec.c<br/>→ halfvec.o"]
        halfutils_c["src/halfutils.c<br/>→ halfutils.o"]
        sparsevec_c["src/sparsevec.c<br/>→ sparsevec.o"]
        bitvec_c["src/bitvec.c<br/>→ bitvec.o"]
        bitutils_c["src/bitutils.c<br/>→ bitutils.o"]
    end
    
    subgraph "HNSW Index [Makefile:7]"
        hnsw_c["src/hnsw.c<br/>→ hnsw.o"]
        hnswbuild_c["src/hnswbuild.c<br/>→ hnswbuild.o"]
        hnswinsert_c["src/hnswinsert.c<br/>→ hnswinsert.o"]
        hnswscan_c["src/hnswscan.c<br/>→ hnswscan.o"]
        hnswutils_c["src/hnswutils.c<br/>→ hnswutils.o"]
        hnswvacuum_c["src/hnswvacuum.c<br/>→ hnswvacuum.o"]
    end
    
    subgraph "IVFFlat Index [Makefile:7]"
        ivfflat_c["src/ivfflat.c<br/>→ ivfflat.o"]
        ivfbuild_c["src/ivfbuild.c<br/>→ ivfbuild.o"]
        ivfinsert_c["src/ivfinsert.c<br/>→ ivfinsert.o"]
        ivfscan_c["src/ivfscan.c<br/>→ ivfscan.o"]
        ivfkmeans_c["src/ivfkmeans.c<br/>→ ivfkmeans.o"]
        ivfutils_c["src/ivfutils.c<br/>→ ivfutils.o"]
        ivfvacuum_c["src/ivfvacuum.c<br/>→ ivfvacuum.o"]
    end
    
    subgraph "Linking Phase [Makefile:4]"
        MODULE_big["MODULE_big = vector<br/>Links all .o files into<br/>vector.so / vector.dll"]
    end
    
    vector_c --> MODULE_big
    halfvec_c --> MODULE_big
    halfutils_c --> MODULE_big
    sparsevec_c --> MODULE_big
    bitvec_c --> MODULE_big
    bitutils_c --> MODULE_big
    
    hnsw_c --> MODULE_big
    hnswbuild_c --> MODULE_big
    hnswinsert_c --> MODULE_big
    hnswscan_c --> MODULE_big
    hnswutils_c --> MODULE_big
    hnswvacuum_c --> MODULE_big
    
    ivfflat_c --> MODULE_big
    ivfbuild_c --> MODULE_big
    ivfinsert_c --> MODULE_big
    ivfscan_c --> MODULE_big
    ivfkmeans_c --> MODULE_big
    ivfutils_c --> MODULE_big
    ivfvacuum_c --> MODULE_big
```

**Object File List** (from [Makefile:7]()):
```
OBJS = src/bitutils.o src/bitvec.o src/halfutils.o src/halfvec.o src/hnsw.o 
       src/hnswbuild.o src/hnswinsert.o src/hnswscan.o src/hnswutils.o 
       src/hnswvacuum.o src/ivfbuild.o src/ivfflat.o src/ivfinsert.o 
       src/ivfkmeans.o src/ivfscan.o src/ivfutils.o src/ivfvacuum.o 
       src/sparsevec.o src/vector.o
```

See [Internal Architecture](#9) for details on what each source file implements.

Sources: [Makefile:4-7]()

## Windows Build Process

### Build Steps

1. **Open Visual Studio Developer Command Prompt** (x64 Native Tools Command Prompt)

2. **Set PGROOT environment variable:**
   ```cmd
   set PGROOT=C:\Program Files\PostgreSQL\17
   ```

3. **Compile and install:**
   ```cmd
   nmake /F Makefile.win
   nmake /F Makefile.win install
   ```

Sources: [.github/workflows/build.yml:99-106](), [Makefile.win:24-26]()

### Windows Makefile Structure

The Windows build uses a custom makefile at [Makefile.win:1-78]() that:

1. Compiles each `.c` file to `.obj` using the rule at [Makefile.win:47-48]()
2. Links all object files into `vector.dll` at [Makefile.win:50-51]()
3. Copies the SQL script at [Makefile.win:53-54]()
4. Installs all artifacts at [Makefile.win:56-61]()

The Windows build requires `PGROOT` to be set because it doesn't use `pg_config`:

| Path Variable | Windows Default | Purpose |
|---------------|----------------|---------|
| `BINDIR` | `$(PGROOT)\bin` | PostgreSQL binaries |
| `INCLUDEDIR` | `$(PGROOT)\include` | Public headers |
| `INCLUDEDIR_SERVER` | `$(PGROOT)\include\server` | Server headers |
| `LIBDIR` | `$(PGROOT)\lib` | Import libraries |
| `PKGLIBDIR` | `$(PGROOT)\lib` | Extension libraries |
| `SHAREDIR` | `$(PGROOT)\share` | Extension SQL/control files |

Sources: [Makefile.win:24-35]()

## Build Configuration Options

### OPTFLAGS: CPU Architecture Optimization

The `OPTFLAGS` variable at [Makefile:15]() controls CPU-specific optimizations. The Makefile automatically adjusts this based on the detected platform.

**Architecture Detection Flow:**

```mermaid
graph TB
    start["OPTFLAGS = -march=native<br/>[Makefile:15]"]
    
    check_darwin{"uname -s == Darwin?<br/>[Makefile:18]"}
    check_arm{"uname -p == arm?<br/>[Makefile:19]"}
    darwin_clear["OPTFLAGS =<br/>(cleared for macOS ARM)<br/>[Makefile:21]"]
    
    check_ppc{"uname -m matches ppc64*?<br/>[Makefile:26]"}
    ppc_clear["OPTFLAGS =<br/>(cleared for PowerPC)<br/>[Makefile:27]"]
    
    check_riscv{"uname -m == riscv64?<br/>[Makefile:31]"}
    riscv_clear["OPTFLAGS =<br/>(cleared for RISC-V)<br/>[Makefile:32]"]
    
    keep_native["Keep OPTFLAGS = -march=native<br/>(x86-64 Linux/macOS)"]
    
    add_to_cflags["PG_CFLAGS += $(OPTFLAGS)<br/>[Makefile:38]"]
    
    start --> check_darwin
    check_darwin -->|Yes| check_arm
    check_arm -->|Yes| darwin_clear
    check_arm -->|No| check_ppc
    check_darwin -->|No| check_ppc
    
    darwin_clear --> add_to_cflags
    
    check_ppc -->|Yes| ppc_clear
    check_ppc -->|No| check_riscv
    ppc_clear --> add_to_cflags
    
    check_riscv -->|Yes| riscv_clear
    check_riscv -->|No| keep_native
    riscv_clear --> add_to_cflags
    keep_native --> add_to_cflags
```

**Manual Override for Portability:**

To compile for distribution or Docker images, clear `OPTFLAGS`:
```bash
make OPTFLAGS=""
```

This is used in:
- [Dockerfile:15]() for multi-platform Docker images
- [.github/workflows/build.yml:141]() for Valgrind testing
- [README.md:1120]() for portability documentation

**Behavior by Platform:**

| Platform | Detection | OPTFLAGS Value | Reason |
|----------|-----------|----------------|--------|
| x86-64 Linux | Default | `-march=native` | Enables CPU-specific SIMD instructions |
| x86-64 macOS (Intel) | `Darwin` + `!arm` | `-march=native` | Enables AVX/F16C on supported CPUs |
| ARM64 macOS | `Darwin` + `arm` | ` ` (empty) | `-march=native` not beneficial on ARM |
| PowerPC | `ppc64*` | ` ` (empty) | `-march=native` not supported |
| RISC-V 64 | `riscv64` | ` ` (empty) | `-march=native` not supported |

Sources: [Makefile:14-33](), [Dockerfile:15](), [.github/workflows/build.yml:141](), [README.md:1114-1121]()

### PG_CFLAGS: Compiler Flags

The `PG_CFLAGS` variable controls compiler optimizations, particularly for SIMD auto-vectorization of distance calculations.

**Unix/Linux/macOS Flags** at [Makefile:38]():
```makefile
PG_CFLAGS += $(OPTFLAGS) -ftree-vectorize -fassociative-math -fno-signed-zeros -fno-trapping-math
```

**Windows Flags** at [Makefile.win:17]():
```makefile
PG_CFLAGS = $(PG_CFLAGS) $(OPTFLAGS) /O2 /fp:fast
```

**Flag Details:**

| Flag | Platform | Purpose |
|------|----------|---------|
| `$(OPTFLAGS)` | All | CPU-specific optimizations (see above) |
| `-ftree-vectorize` | GCC/Clang | Enable loop auto-vectorization |
| `-fassociative-math` | GCC/Clang | Allow floating-point reassociation for vectorization |
| `-fno-signed-zeros` | GCC/Clang | Treat -0.0 as +0.0 for optimization |
| `-fno-trapping-math` | GCC/Clang | Assume no FP exceptions |
| `/O2` | MSVC | Maximum optimization |
| `/fp:fast` | MSVC | Fast floating-point model (enables vectorization) |

See [CPU Optimization and Dispatching](#7.4) for details on how these flags enable SIMD distance calculations.

**Debug Vectorization (Optional):**

To see which loops are vectorized during compilation, add one of these flags:

**GCC** at [Makefile:41]():
```makefile
PG_CFLAGS += -fopt-info-vec
```

**Clang** at [Makefile:44]():
```makefile
PG_CFLAGS += -Rpass=loop-vectorize -Rpass-analysis=loop-vectorize
```

**MSVC** at [Makefile.win:21]():
```makefile
PG_CFLAGS = $(PG_CFLAGS) /Qvec-report:2
```

Sources: [Makefile:35-44](), [Makefile.win:15-21]()

### Custom PG_CFLAGS for CI Testing

The CI pipeline adds additional flags for stricter error checking at [.github/workflows/build.yml:33]():

```yaml
PG_CFLAGS: -DUSE_ASSERT_CHECKING -Wall -Wextra -Werror -Wno-unused-parameter -Wno-sign-compare
```

| Flag | Purpose |
|------|---------|
| `-DUSE_ASSERT_CHECKING` | Enable PostgreSQL assertions |
| `-Wall -Wextra` | Enable comprehensive warnings |
| `-Werror` | Treat warnings as errors |
| `-Wno-unused-parameter` | Suppress unused parameter warnings |
| `-Wno-sign-compare` | Suppress sign comparison warnings |

Sources: [.github/workflows/build.yml:33](), [.github/workflows/build.yml:62]()

## Installation Paths

After running `make install`, files are installed to PostgreSQL's extension directories:

### Unix Installation Targets

The PGXS system installs to paths determined by `pg_config`:

| File Type | Install Path | Example |
|-----------|--------------|---------|
| Shared library | `$(pg_config --pkglibdir)/vector.so` | `/usr/lib/postgresql/17/lib/vector.so` |
| SQL scripts | `$(pg_config --sharedir)/extension/vector--*.sql` | `/usr/share/postgresql/17/extension/vector--0.8.1.sql` |
| Control file | `$(pg_config --sharedir)/extension/vector.control` | `/usr/share/postgresql/17/extension/vector.control` |
| Header files | `$(pg_config --includedir-server)/extension/vector/*.h` | `/usr/include/postgresql/17/server/extension/vector/vector.h` |

Sources: [Makefile:48]()

### Windows Installation Targets

Windows installation at [Makefile.win:56-61]() copies files to:

```cmd
copy vector.dll "$(PKGLIBDIR)"
copy vector.control "$(SHAREDIR)\extension"
copy sql\vector--*.sql "$(SHAREDIR)\extension"
mkdir "$(INCLUDEDIR_SERVER)\extension\vector"
copy src\*.h "$(INCLUDEDIR_SERVER)\extension\vector"
```

Sources: [Makefile.win:56-61]()

## Build Verification

### Running Regression Tests

After installation, verify the build using the regression test suite. The test framework uses PostgreSQL's `pg_regress` to run SQL test scripts.

**Test Configuration** at [Makefile:10-12]():
```makefile
TESTS = $(wildcard test/sql/*.sql)
REGRESS = $(patsubst test/sql/%.sql,%,$(TESTS))
REGRESS_OPTS = --inputdir=test --load-extension=$(EXTENSION)
```

**Unix/Linux/macOS:**
```bash
make installcheck
```

**Windows:**
```cmd
nmake /F Makefile.win installcheck
```

**Test Files Executed:**

The `installcheck` target runs these SQL test files from `test/sql/`:

| Test File | Purpose |
|-----------|---------|
| `vector_type.sql` | vector type I/O, validation, operations |
| `halfvec.sql` | halfvec type functionality |
| `sparsevec.sql` | sparsevec type functionality |
| `bit.sql` | bit type for binary vectors |
| `copy.sql` | COPY BINARY protocol |
| `cast.sql` | Type casting between vector types |
| `btree.sql` | B-tree indexing for equality |
| `hnsw_vector.sql` | HNSW index for vector |
| `hnsw_halfvec.sql` | HNSW index for halfvec |
| `hnsw_sparsevec.sql` | HNSW index for sparsevec |
| `hnsw_bit.sql` | HNSW index for bit |
| `ivfflat_vector.sql` | IVFFlat index for vector |
| `ivfflat_halfvec.sql` | IVFFlat index for halfvec |
| `ivfflat_bit.sql` | IVFFlat index for bit |

Expected outputs are in `test/expected/*.out`. See [Testing Infrastructure](#8.4) for more details.

Sources: [Makefile:10-12](), [Makefile.win:8-9](), [.github/workflows/build.yml:37-39]()

### Running TAP Tests

The Test Anything Protocol (TAP) tests provide deeper testing including build/cleanup cycles and index corruption checks.

**Run TAP Tests:**
```bash
make prove_installcheck
```

**TAP Test Implementation** at [Makefile:63-65]():
```makefile
prove_installcheck:
	rm -rf $(CURDIR)/tmp_check
	cd $(srcdir) && TESTDIR='$(CURDIR)' PATH="$(bindir):$$PATH" \
	  PGPORT='6$(DEF_PGPORT)' PG_REGRESS='$(top_builddir)/src/test/regress/pg_regress' \
	  $(PROVE) $(PG_PROVE_FLAGS) $(PROVE_FLAGS) $(if $(PROVE_TESTS),$(PROVE_TESTS),test/t/*.pl)
```

**Prerequisites by Platform:**

| Platform | Requirement | Installation |
|----------|-------------|--------------|
| Ubuntu/Debian | `libipc-run-perl` | `sudo apt-get install libipc-run-perl` |
| macOS | `IPC::Run` module | `cpanm --notest IPC::Run` |
| Windows | Not supported | N/A (TAP tests not run in CI) |

**PROVE_FLAGS** at [Makefile:61]():
```makefile
PROVE_FLAGS += -I ./test/perl
```

This includes Perl test libraries for PostgreSQL compatibility. On macOS, additional paths may be needed (see [.github/workflows/build.yml:76]()).

See [Testing Infrastructure](#8.4) for details on what the TAP tests verify.

Sources: [Makefile:55-65](), [.github/workflows/build.yml:40-43](), [.github/workflows/build.yml:68-78]()

### Test Failure Debugging

If tests fail, examine the differences file:

```bash
cat regression.diffs
```

This file shows the differences between expected and actual test output.

Sources: [.github/workflows/build.yml:38-39]()

## Build Targets Reference

### Standard Targets

The Makefile provides standard targets for building, testing, and cleaning:

| Target | Command | Description |
|--------|---------|-------------|
| `all` | `make` | Build extension (default target at [Makefile:46]()) |
| `install` | `make install` | Install to PostgreSQL directories (PGXS target) |
| `installcheck` | `make installcheck` | Run regression tests (PGXS target) |
| `prove_installcheck` | `make prove_installcheck` | Run TAP tests (at [Makefile:63]()) |
| `clean` | `make clean` | Remove build artifacts (PGXS target) |
| `uninstall` | `make uninstall` | Remove installed files (Windows only at [Makefile.win:66]()) |

### Docker Build Targets

For building Docker images, additional targets are defined:

**Single-Platform Build** at [Makefile:78-79]():
```makefile
docker:
	docker build --pull --no-cache --build-arg PG_MAJOR=$(PG_MAJOR) \
	  -t pgvector/pgvector:pg$(PG_MAJOR) \
	  -t pgvector/pgvector:$(EXTVERSION)-pg$(PG_MAJOR) .
```

**Multi-Platform Release** at [Makefile:84]():
```makefile
docker-release:
	docker buildx build --push --pull --no-cache \
	  --platform linux/amd64,linux/arm64 \
	  --build-arg PG_MAJOR=$(PG_MAJOR) \
	  --build-arg DEBIAN_CODENAME=bookworm \
	  -t pgvector/pgvector:pg$(PG_MAJOR) ...
```

See [Docker Deployment](#8.3) for more information.

### Cleaning Build Artifacts

**Unix/Linux/macOS:**
```bash
make clean
```

**Windows** at [Makefile.win:73-77]():
```cmd
nmake /F Makefile.win clean
```

**Files Removed:**
- Object files: `src/*.o` or `src/*.obj`
- Shared library: `vector.so` or `vector.dll` 
- Import library (Windows): `vector.lib`, `vector.exp`
- Generated SQL: `sql/vector--0.8.1.sql`
- Test artifacts: `results/`, `regression.diffs`, `regression.out`, `tmp_check/`, `log/`, `output_iso/`

Sources: [Makefile:46-53](), [Makefile.win:66-77](), [Makefile:78-89]()

## Uninstallation

**Windows only** provides an explicit uninstall target at [Makefile.win:66-71]():

```cmd
nmake /F Makefile.win uninstall
```

This removes all installed files from the PostgreSQL installation.

On Unix systems, use PostgreSQL's `DROP EXTENSION vector CASCADE` followed by manual removal of library files if needed.

Sources: [Makefile.win:66-71](), [.github/workflows/build.yml:104-105]()

## Common Build Issues

### Missing pg_config

**Symptom:** `pg_config: command not found`

**Solution:** Add PostgreSQL's bin directory to PATH or specify PG_CONFIG:
```bash
export PATH=/usr/lib/postgresql/17/bin:$PATH
# or
make PG_CONFIG=/usr/lib/postgresql/17/bin/pg_config
```

### Windows: PGROOT Not Set

**Symptom:** `PGROOT is not set`

**Solution:** Set the PGROOT environment variable before building:
```cmd
set PGROOT=C:\Program Files\PostgreSQL\17
```

Sources: [Makefile.win:24-26]()

### Compiler Optimization Conflicts

**Symptom:** Build fails with architecture-specific errors

**Solution:** Build with portable flags:
```bash
make OPTFLAGS=""
```

This is required for Docker images and cross-platform distribution.

Sources: [Dockerfile:15](), [.github/workflows/build.yml:141]()

---

# Page: Platform-Specific Builds

# Platform-Specific Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [vector.control](vector.control)

</details>



This page documents platform-specific build considerations, compiler configurations, and architecture-specific optimizations for pgvector. It covers how the build system detects different platforms and adjusts compilation flags accordingly.

For general build instructions, see [Building from Source](#8.1). For Docker deployment specifics, see [Docker Deployment](#8.3). For the complete CI/CD testing matrix, see [CI/CD Pipeline](#8.5).

## Overview of Platform Support

pgvector supports multiple platforms and architectures through two separate build systems:

- **Unix-like systems** (Linux, macOS, BSD): Use `Makefile` with PostgreSQL's PGXS framework
- **Windows**: Use `Makefile.win` with MSVC compiler and nmake

The build system automatically detects the platform and CPU architecture at compile time and adjusts optimization flags to maximize performance while maintaining portability.

**Platform Detection Flow**

```mermaid
graph TB
    START["Build Invoked"]
    DETECT_OS["Detect Operating System<br/>uname -s"]
    DETECT_ARCH["Detect Architecture<br/>uname -m / uname -p"]
    
    UNIX["Unix-like System<br/>Use Makefile + PGXS"]
    WINDOWS["Windows System<br/>Use Makefile.win + nmake"]
    
    X86["x86-64 Architecture<br/>Apply -march=native"]
    ARM["ARM Architecture<br/>Check if Mac ARM"]
    PPC["PowerPC Architecture<br/>Disable -march=native"]
    RISCV["RISC-V64 Architecture<br/>Disable -march=native"]
    I386["i386 (32-bit)<br/>Standard flags"]
    
    MAC_ARM["macOS ARM<br/>Disable -march=native"]
    ARM_LINUX["Linux ARM<br/>Apply -march=native"]
    
    COMPILE["Compile with<br/>Platform-Specific Flags"]
    
    START --> DETECT_OS
    DETECT_OS --> UNIX
    DETECT_OS --> WINDOWS
    
    UNIX --> DETECT_ARCH
    
    DETECT_ARCH --> X86
    DETECT_ARCH --> ARM
    DETECT_ARCH --> PPC
    DETECT_ARCH --> RISCV
    DETECT_ARCH --> I386
    
    ARM --> MAC_ARM
    ARM --> ARM_LINUX
    
    X86 --> COMPILE
    MAC_ARM --> COMPILE
    ARM_LINUX --> COMPILE
    PPC --> COMPILE
    RISCV --> COMPILE
    I386 --> COMPILE
    WINDOWS --> COMPILE
```

Sources: [Makefile:14-33](), [Makefile.win:11-17]()

## Linux Builds

Linux is the primary development and deployment platform for pgvector, supporting both x86-64 and ARM architectures.

### x86-64 Linux

The default configuration enables aggressive optimizations for x86-64 processors:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `OPTFLAGS` | `-march=native` | Enable all CPU instructions available on build machine |
| Auto-vectorization | `-ftree-vectorize` | Enable SIMD auto-vectorization |
| Math optimizations | `-fassociative-math -fno-signed-zeros -fno-trapping-math` | Allow aggressive floating-point optimizations |

The `-march=native` flag enables hardware support for:
- **F16C**: Half-precision floating-point conversion (for `halfvec` type)
- **AVX/AVX2**: Advanced vector extensions
- **FMA**: Fused multiply-add instructions

For portable builds that run on older CPUs, compile with:
```bash
make OPTFLAGS=""
```

**Compiler Flag Configuration**

```mermaid
graph LR
    OPTFLAGS["OPTFLAGS<br/>Default: -march=native"]
    VEC_FLAGS["Vectorization Flags<br/>-ftree-vectorize"]
    MATH_FLAGS["Math Flags<br/>-fassociative-math<br/>-fno-signed-zeros<br/>-fno-trapping-math"]
    
    PG_CFLAGS["PG_CFLAGS<br/>Final Compiler Flags"]
    
    OPTFLAGS --> PG_CFLAGS
    VEC_FLAGS --> PG_CFLAGS
    MATH_FLAGS --> PG_CFLAGS
    
    GCC_VEC["GCC Auto-Vectorization<br/>Requires -ftree-vectorize OR -O3"]
    CLANG_VEC["Clang Auto-Vectorization<br/>Automatic with -O2"]
    
    PG_CFLAGS --> GCC_VEC
    PG_CFLAGS --> CLANG_VEC
```

Sources: [Makefile:14-15](), [Makefile:35-38]()

### ARM Linux

ARM Linux systems (including ARM64 servers) use the default `-march=native` flag, which enables architecture-specific optimizations like NEON SIMD instructions.

The CI/CD pipeline tests ARM builds on:
- Ubuntu 22.04 ARM with PostgreSQL 14
- Ubuntu 24.04 ARM with PostgreSQL 16

Sources: [.github/workflows/build.yml:18-19](), [.github/workflows/build.yml:22-23]()

### i386 (32-bit) Linux

The build system supports 32-bit x86 Linux for legacy systems. The i386 build uses a Debian 12 container with the `--platform linux/386` flag.

**i386 Build Configuration:**
- Runs in Docker container with Debian 12 base image
- Tests with PostgreSQL 15
- Uses standard compiler flags without `-march=native`
- Includes both SQL regression tests and Perl TAP tests

```mermaid
graph TB
    CONTAINER["Docker Container<br/>debian:12<br/>--platform linux/386"]
    
    DEPS["Install Dependencies<br/>build-essential<br/>postgresql-15<br/>postgresql-server-dev-15<br/>libipc-run-perl"]
    
    CLONE["Clone Repository<br/>git clone + fetch"]
    
    BUILD["Build Steps<br/>make<br/>make install"]
    
    TEST["Test Steps<br/>make installcheck<br/>make prove_installcheck"]
    
    CONTAINER --> DEPS
    DEPS --> CLONE
    CLONE --> BUILD
    BUILD --> TEST
```

Sources: [.github/workflows/build.yml:109-131]()

## macOS Builds

macOS builds have special handling due to differences between Intel and Apple Silicon architectures.

### macOS Intel (x86-64)

Intel-based Macs use the default x86-64 configuration with `-march=native`. The CI/CD pipeline tests on:
- macOS 15 Intel with PostgreSQL 14

### macOS ARM (Apple Silicon)

Apple Silicon Macs (M1, M2, M3, etc.) have special architecture detection that disables `-march=native` because it doesn't always work correctly with the ARM architecture.

**Architecture Detection Logic:**

```bash
ifeq ($(shell uname -s), Darwin)
    ifeq ($(shell uname -p), arm)
        OPTFLAGS =
    endif
endif
```

The comment in the Makefile notes: "no difference with -march=armv8.5-a", indicating that specifying the architecture explicitly provides no performance benefit over the default compilation flags.

The CI/CD pipeline tests on:
- macOS 26 with PostgreSQL 18

**macOS-Specific Features:**
- Uses `prove` from Homebrew (with fallback to system prove)
- Requires manual download of PostgreSQL source for TAP tests (Homebrew Postgres doesn't enable TAP tests)
- Includes Clang static analyzer (`scan-build`) checks with LLVM 18 or 20

Sources: [Makefile:17-23](), [.github/workflows/build.yml:44-82]()

## Windows Builds

Windows builds use a completely separate build system with Microsoft Visual C++ compiler (MSVC) and nmake.

### Build System Differences

| Aspect | Unix (Makefile) | Windows (Makefile.win) |
|--------|----------------|------------------------|
| Build tool | make / PGXS | nmake |
| Compiler | gcc / clang | MSVC (cl.exe) |
| Object extension | `.o` | `.obj` |
| Shared library | `.so` | `.dll` |
| Optimization flag | `-march=native` | `/arch` (empty by default) |
| Auto-vectorization | `-ftree-vectorize` | `/O2 /fp:fast` |
| Paths | PGXS variables | `PGROOT` environment variable |

### MSVC Compiler Configuration

The Windows build enables auto-vectorization through MSVC-specific flags:

```
PG_CFLAGS = $(PG_CFLAGS) $(OPTFLAGS) /O2 /fp:fast
```

- `/O2`: Optimize for speed
- `/fp:fast`: Enable fast floating-point model (allows aggressive optimizations)

For debugging vectorization, add `/Qvec-report:2` to see vectorization diagnostics.

### Path Configuration

Windows builds require the `PGROOT` environment variable to locate PostgreSQL:

```
BINDIR = $(PGROOT)\bin
INCLUDEDIR = $(PGROOT)\include
INCLUDEDIR_SERVER = $(PGROOT)\include\server
LIBDIR = $(PGROOT)\lib
PKGLIBDIR = $(PGROOT)\lib
SHAREDIR = $(PGROOT)\share
```

### Windows CI/CD Testing

The CI/CD pipeline tests Windows builds on:
- Windows 2022 with PostgreSQL 14
- Windows 2025 with PostgreSQL 17

**Windows Build Steps:**

```mermaid
graph TB
    SETUP["Setup MSVC Environment<br/>vcvars64.bat"]
    
    BUILD["nmake /F Makefile.win"]
    INSTALL["nmake /F Makefile.win install"]
    TEST["nmake /F Makefile.win installcheck"]
    CLEAN["nmake /F Makefile.win clean"]
    UNINSTALL["nmake /F Makefile.win uninstall"]
    
    SETUP --> BUILD
    BUILD --> INSTALL
    INSTALL --> TEST
    TEST --> CLEAN
    CLEAN --> UNINSTALL
```

Sources: [Makefile.win:1-78](), [.github/workflows/build.yml:83-108]()

## PowerPC Architecture

PowerPC systems do not support the `-march=native` compiler flag. The build system detects PowerPC architecture and disables optimization flags:

```bash
ifneq ($(filter ppc64%, $(shell uname -m)), )
    OPTFLAGS =
endif
```

This detection matches any architecture string starting with `ppc64` (including `ppc64le` for little-endian PowerPC).

Sources: [Makefile:25-28]()

## RISC-V Architecture

RISC-V 64-bit systems also lack support for `-march=native`. The build system explicitly checks for `riscv64`:

```bash
ifeq ($(shell uname -m), riscv64)
    OPTFLAGS =
endif
```

Sources: [Makefile:30-33]()

## Platform-Specific Optimization Summary

**Optimization Flags by Platform**

```mermaid
graph TB
    subgraph "Aggressive Optimization"
        X86_LINUX["x86-64 Linux<br/>-march=native<br/>-ftree-vectorize<br/>F16C, AVX, FMA"]
        X86_MAC["x86-64 macOS Intel<br/>-march=native<br/>-ftree-vectorize"]
        ARM_LINUX["ARM64 Linux<br/>-march=native<br/>NEON SIMD"]
    end
    
    subgraph "Conservative Optimization"
        MAC_ARM["macOS ARM (M1/M2/M3)<br/>Default flags only"]
        PPC["PowerPC<br/>Default flags only"]
        RISCV["RISC-V64<br/>Default flags only"]
        I386["i386 (32-bit)<br/>Default flags only"]
    end
    
    subgraph "Windows MSVC"
        WIN["Windows x86-64<br/>/O2 /fp:fast<br/>MSVC auto-vectorization"]
    end
    
    subgraph "Portable Builds"
        PORTABLE["All Platforms<br/>make OPTFLAGS=''<br/>No architecture-specific code"]
    end
```

Sources: [Makefile:14-38](), [Makefile.win:11-17]()

## CI/CD Platform Matrix

The GitHub Actions workflow tests pgvector across a comprehensive matrix of platforms and PostgreSQL versions:

| Platform | OS | PostgreSQL Versions | Architecture |
|----------|----|--------------------|--------------|
| Ubuntu | ubuntu-22.04 | 13, 15, 20 | x86-64 |
| Ubuntu | ubuntu-24.04 | 17, 18, 19 | x86-64 |
| Ubuntu ARM | ubuntu-22.04-arm | 14 | ARM64 |
| Ubuntu ARM | ubuntu-24.04-arm | 16 | ARM64 |
| macOS Intel | macos-15-intel | 14 | x86-64 |
| macOS ARM | macos-26 | 18 | ARM64 (Apple Silicon) |
| Windows | windows-2022 | 14 | x86-64 |
| Windows | windows-2025 | 17 | x86-64 |
| Debian i386 | debian:12 (container) | 15 | i386 (32-bit) |
| Valgrind | ubuntu-latest | 18 | x86-64 (memory check) |

**Total Test Coverage:** 10 platform configurations × multiple PostgreSQL versions = comprehensive compatibility testing

**Platform-Specific Test Features:**

```mermaid
graph TB
    subgraph "Ubuntu Tests"
        U_BUILD["Compile with<br/>strict warnings"]
        U_INSTALL["make installcheck<br/>SQL regression tests"]
        U_PROVE["make prove_installcheck<br/>Perl TAP tests"]
    end
    
    subgraph "macOS Tests"
        M_BUILD["Compile with<br/>strict warnings"]
        M_INSTALL["make installcheck<br/>SQL tests"]
        M_PROVE["Custom prove setup<br/>Download PG source for TAP"]
        M_SCAN["scan-build<br/>Clang static analysis"]
    end
    
    subgraph "Windows Tests"
        W_BUILD["nmake build<br/>MSVC compiler"]
        W_INSTALL["nmake installcheck<br/>pg_regress"]
        W_CLEAN["Full clean + uninstall<br/>Verify cleanup"]
    end
    
    subgraph "i386 Tests"
        I_CONTAINER["Docker container<br/>--platform linux/386"]
        I_BUILD["Standard build<br/>32-bit arch"]
        I_FULL["Full test suite<br/>installcheck + prove"]
    end
    
    subgraph "Valgrind Tests"
        V_BUILD["OPTFLAGS=''<br/>No optimizations"]
        V_MEM["Memory check<br/>Leak detection"]
        V_UB["Undefined behavior<br/>check-ub: yes"]
    end
```

Sources: [.github/workflows/build.yml:1-144]()

## Docker Multi-Platform Builds

The Docker build system supports multi-platform releases for AMD64 and ARM64 architectures simultaneously using Docker Buildx.

**Docker Build Targets:**

```mermaid
graph LR
    SOURCE["Dockerfile<br/>Base: postgres:PG_MAJOR"]
    
    BUILD_AMD64["AMD64 Build<br/>x86-64 instructions"]
    BUILD_ARM64["ARM64 Build<br/>NEON SIMD"]
    
    IMAGE_BOOKWORM["pgvector/pgvector:pgX<br/>pgvector/pgvector:pgX-bookworm<br/>Debian 12 Bookworm"]
    
    IMAGE_TRIXIE["pgvector/pgvector:pgX-trixie<br/>Debian 13 Trixie"]
    
    SOURCE --> BUILD_AMD64
    SOURCE --> BUILD_ARM64
    
    BUILD_AMD64 --> IMAGE_BOOKWORM
    BUILD_ARM64 --> IMAGE_BOOKWORM
    
    BUILD_AMD64 --> IMAGE_TRIXIE
    BUILD_ARM64 --> IMAGE_TRIXIE
```

**Docker Build Configuration:**
- Uses `OPTFLAGS=""` to ensure portability across all CPUs within each architecture
- Supports PostgreSQL major versions 13-18 (configurable via `PG_MAJOR` build arg)
- Multi-platform builds target `linux/amd64,linux/arm64`
- Two Debian base options: Bookworm (default) and Trixie

**Build Commands:**
- Local single-platform: `make docker PG_MAJOR=17`
- Multi-platform release: `make docker-release PG_MAJOR=17`
- Trixie variant: `make docker-release-trixie PG_MAJOR=17`

Sources: [Dockerfile:1-24](), [Makefile:73-89]()

## PostgreSQL Version Compatibility

pgvector requires PostgreSQL 13.0.0 or higher. The build system uses PGXS, which automatically adapts to the installed PostgreSQL version's build environment.

**Version-Specific Considerations:**

- **PostgreSQL < 15**: Requires additional `PROVE_FLAGS += -I ./test/perl` for TAP tests
- **PostgreSQL < 17 (Windows)**: Uses `$(PGROOT)\bin\pg_regress` instead of `$(LIBDIR)\pgxs\src\test\regress\pg_regress`
- **PostgreSQL >= 18**: May require `-Wno-missing-field-initializers` to suppress warnings

Sources: [META.json:12-18](), [Makefile:60-61](), [Makefile.win:34-35](), [.github/workflows/build.yml:33](), [.github/workflows/build.yml:62]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [README.md](README.md)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [vector.control](vector.control)

</details>



This page documents the Docker image build process for pgvector, including the Dockerfile structure, build targets, multi-platform support, and image distribution strategy. For general installation instructions, see [Installation](#2.1). For platform-specific compilation details, see [Platform-Specific Builds](#8.2). For the CI/CD integration, see [CI/CD Pipeline](#8.5).

## Overview

pgvector provides official Docker images based on the upstream `postgres` Docker image. Images are multi-platform (AMD64 and ARM64) and support multiple PostgreSQL versions and Debian distributions. The build system uses Docker Buildx for cross-platform compilation and publishes images to Docker Hub at `pgvector/pgvector`.

The Docker deployment approach prioritizes:
- **Portability**: Compiled with `OPTFLAGS=""` to ensure compatibility across CPU architectures
- **Size efficiency**: Build dependencies removed after compilation
- **Multi-platform support**: Native builds for AMD64 and ARM64
- **Version flexibility**: Support for PostgreSQL 13-19 and multiple Debian releases

## Dockerfile Structure

The Dockerfile follows a single-stage build pattern that extends the official PostgreSQL image:

```mermaid
graph TB
    BASE["Base Image<br/>postgres:$PG_MAJOR-$DEBIAN_CODENAME"]
    CLONE["Clone Source<br/>ADD pgvector v0.8.1"]
    DEPS["Install Dependencies<br/>build-essential<br/>postgresql-server-dev"]
    BUILD["Build Extension<br/>make clean<br/>make OPTFLAGS=<br/>make install"]
    DOCS["Copy Documentation<br/>LICENSE, README.md"]
    CLEANUP["Remove Dependencies<br/>apt-get remove<br/>apt-get autoremove"]
    FINAL["Final Image<br/>pgvector/pgvector"]
    
    BASE --> CLONE
    CLONE --> DEPS
    DEPS --> BUILD
    BUILD --> DOCS
    DOCS --> CLEANUP
    CLEANUP --> FINAL
```

**Build Arguments**

The Dockerfile accepts two build arguments ([Dockerfile:3-4]()):
- `PG_MAJOR`: PostgreSQL major version (default: 17)
- `DEBIAN_CODENAME`: Debian distribution codename (default: bookworm)

**Source Acquisition**

The source code is fetched directly from GitHub at build time ([Dockerfile:8]()):
```dockerfile
ADD https://github.com/pgvector/pgvector.git#v0.8.1 /tmp/pgvector
```

This uses Docker's `ADD` directive with Git URL syntax to clone a specific tag.

**Build Process**

The compilation phase installs dependencies, builds with portable flags, and cleans up ([Dockerfile:10-23]()):
1. Install `build-essential` and `postgresql-server-dev-$PG_MAJOR`
2. Navigate to `/tmp/pgvector`
3. Execute `make clean && make OPTFLAGS="" && make install`
4. Copy documentation to `/usr/share/doc/pgvector`
5. Remove build dependencies
6. Clean up APT cache

The critical compilation flag is `OPTFLAGS=""`, which disables architecture-specific optimizations like `-march=native` ([Dockerfile:15]()). This ensures the compiled shared library runs on any CPU within the target architecture family (AMD64 or ARM64), avoiding `Illegal instruction` errors on different processors.

**Sources**: [Dockerfile:1-24](), [README.md:1143-1152]()

## Build Targets

The Makefile provides three Docker-related targets for different build scenarios:

```mermaid
graph LR
    LOCAL["make docker<br/>Single platform<br/>Local testing"]
    RELEASE_BW["make docker-release<br/>Multi-platform<br/>bookworm"]
    RELEASE_TX["make docker-release-trixie<br/>Multi-platform<br/>trixie"]
    
    LOCAL -->|"Tags"| TAG1["pgvector/pgvector:pg{N}<br/>pgvector/pgvector:{VER}-pg{N}"]
    RELEASE_BW -->|"Tags"| TAG2["pgvector/pgvector:pg{N}<br/>pgvector/pgvector:pg{N}-bookworm<br/>pgvector/pgvector:{VER}-pg{N}<br/>pgvector/pgvector:{VER}-pg{N}-bookworm"]
    RELEASE_TX -->|"Tags"| TAG3["pgvector/pgvector:pg{N}-trixie<br/>pgvector/pgvector:{VER}-pg{N}-trixie"]
```

### Local Development Build

The `docker` target builds for the host platform ([Makefile:78-79]()):
```make
docker:
	docker build --pull --no-cache --build-arg PG_MAJOR=$(PG_MAJOR) -t pgvector/pgvector:pg$(PG_MAJOR) -t pgvector/pgvector:$(EXTVERSION)-pg$(PG_MAJOR) .
```

Usage:
```bash
make docker PG_MAJOR=18
```

This creates:
- `pgvector/pgvector:pg18`
- `pgvector/pgvector:0.8.1-pg18`

Default `PG_MAJOR` is 17 ([Makefile:74]()).

### Multi-Platform Release Build (Bookworm)

The `docker-release` target builds for both AMD64 and ARM64 using Docker Buildx ([Makefile:83-84]()):
```make
docker-release:
	docker buildx build --push --pull --no-cache --platform linux/amd64,linux/arm64 --build-arg PG_MAJOR=$(PG_MAJOR) --build-arg DEBIAN_CODENAME=bookworm -t pgvector/pgvector:pg$(PG_MAJOR) -t pgvector/pgvector:pg$(PG_MAJOR)-bookworm -t pgvector/pgvector:$(EXTVERSION)-pg$(PG_MAJOR) -t pgvector/pgvector:$(EXTVERSION)-pg$(PG_MAJOR)-bookworm .
```

This target:
- Uses `docker buildx build` for multi-architecture builds
- Pushes directly to Docker Hub (`--push`)
- Builds for `linux/amd64` and `linux/arm64`
- Creates four tags per PostgreSQL version

### Multi-Platform Release Build (Trixie)

The `docker-release-trixie` target builds for Debian Trixie ([Makefile:88-89]()):
```make
docker-release-trixie:
	docker buildx build --push --pull --no-cache --platform linux/amd64,linux/arm64 --build-arg PG_MAJOR=$(PG_MAJOR) --build-arg DEBIAN_CODENAME=trixie -t pgvector/pgvector:pg$(PG_MAJOR)-trixie -t pgvector/pgvector:$(EXTVERSION)-pg$(PG_MAJOR)-trixie .
```

This creates Trixie-specific tags for users who need the newer Debian release.

**Sources**: [Makefile:73-89]()

## Image Tagging Strategy

pgvector follows a structured tagging convention to support multiple PostgreSQL versions and Debian distributions:

| Tag Pattern | Example | Description |
|-------------|---------|-------------|
| `pg{MAJOR}` | `pg18` | Latest pgvector for PostgreSQL 18 (bookworm) |
| `pg{MAJOR}-{CODENAME}` | `pg18-bookworm` | Explicit Debian codename |
| `{VERSION}-pg{MAJOR}` | `0.8.1-pg18` | Specific pgvector version (bookworm) |
| `{VERSION}-pg{MAJOR}-{CODENAME}` | `0.8.1-pg18-bookworm` | Fully versioned with explicit Debian |
| `pg{MAJOR}-trixie` | `pg18-trixie` | Debian Trixie distribution |
| `{VERSION}-pg{MAJOR}-trixie` | `0.8.1-pg18-trixie` | Versioned Trixie build |

The version number comes from `EXTVERSION` in the Makefile ([Makefile:2]()).

**Supported PostgreSQL Versions**

As documented in README.md ([README.md:1154-1157]()), pgvector provides images for PostgreSQL 13 through 19, with various Debian codenames.

**Sources**: [Makefile:2](), [Makefile:78-89](), [README.md:1143-1157]()

## Multi-Platform Build Process

Docker Buildx enables native compilation for multiple architectures in a single build command:

```mermaid
graph TB
    subgraph "Build Controller"
        BUILDX["docker buildx build<br/>--platform linux/amd64,linux/arm64"]
    end
    
    subgraph "AMD64 Build"
        AMD64_BASE["postgres:18-bookworm<br/>amd64"]
        AMD64_COMPILE["make OPTFLAGS=<br/>x86-64 compilation"]
        AMD64_IMG["pgvector/pgvector:pg18<br/>linux/amd64"]
        
        AMD64_BASE --> AMD64_COMPILE
        AMD64_COMPILE --> AMD64_IMG
    end
    
    subgraph "ARM64 Build"
        ARM64_BASE["postgres:18-bookworm<br/>arm64"]
        ARM64_COMPILE["make OPTFLAGS=<br/>ARM64 compilation"]
        ARM64_IMG["pgvector/pgvector:pg18<br/>linux/arm64"]
        
        ARM64_BASE --> ARM64_COMPILE
        ARM64_COMPILE --> ARM64_IMG
    end
    
    subgraph "Docker Registry"
        MANIFEST["Multi-arch Manifest<br/>pgvector/pgvector:pg18"]
    end
    
    BUILDX --> AMD64_BASE
    BUILDX --> ARM64_BASE
    AMD64_IMG --> MANIFEST
    ARM64_IMG --> MANIFEST
```

**Buildx Configuration**

The multi-platform build uses several Buildx flags ([Makefile:84]()):
- `--push`: Upload images directly to Docker Hub
- `--pull`: Always fetch latest base image
- `--no-cache`: Force fresh build (no layer caching)
- `--platform linux/amd64,linux/arm64`: Target architectures

**Platform Detection**

When users pull an image, Docker automatically selects the appropriate architecture based on the host platform. The manifest list contains references to both architecture-specific images.

**Portable Compilation**

The `OPTFLAGS=""` parameter ([Dockerfile:15]()) is critical for multi-platform images. Without it, the Makefile would add `-march=native` on x86-64 ([Makefile:15]()), which optimizes for the build machine's specific CPU features (AVX, FMA, etc.). This would cause the AMD64 image to fail on older CPUs.

By clearing `OPTFLAGS`, the build produces binaries compatible with any processor in the architecture family, trading some performance for portability. This is acceptable for container deployments where CPU compatibility is more important than micro-optimizations.

**Sources**: [Makefile:83-89](), [Dockerfile:15](), [Makefile:14-38]()

## Build Dependencies

The Docker build process manages PostgreSQL development dependencies:

```mermaid
graph LR
    subgraph "Build Phase"
        INSTALL["apt-get install<br/>build-essential<br/>postgresql-server-dev-$PG_MAJOR"]
        COMPILE["make && make install"]
        
        INSTALL --> COMPILE
    end
    
    subgraph "Cleanup Phase"
        REMOVE["apt-get remove<br/>build-essential<br/>postgresql-server-dev"]
        AUTO["apt-get autoremove"]
        CACHE["rm -rf /var/lib/apt/lists/*"]
        
        REMOVE --> AUTO
        AUTO --> CACHE
    end
    
    COMPILE --> REMOVE
    
    subgraph "Final Image"
        RUNTIME["Only runtime files:<br/>vector.so<br/>vector.control<br/>vector--*.sql"]
    end
    
    CACHE --> RUNTIME
```

**Build Dependencies** ([Dockerfile:12]()):
- `build-essential`: GCC compiler, make, standard C libraries
- `postgresql-server-dev-$PG_MAJOR`: PostgreSQL headers and PGXS build framework

**Runtime Dependencies**

The base `postgres` image already contains all necessary runtime dependencies. The pgvector shared library (`vector.so`) links against `libpq` and PostgreSQL server libraries that are part of the base image.

**Size Optimization**

Removing build dependencies after compilation ([Dockerfile:20-23]()) reduces the final image size significantly. The build tools and development headers add approximately 300-400 MB that are not needed at runtime.

**Sources**: [Dockerfile:10-23]()

## Using Docker Images

**Pulling Images**

The recommended tag format specifies both PostgreSQL version and Debian codename ([README.md:1148]()):
```bash
docker pull pgvector/pgvector:pg18-trixie
```

For the default Debian bookworm distribution:
```bash
docker pull pgvector/pgvector:pg18
```

**Running Containers**

The pgvector images are used exactly like the official PostgreSQL images ([README.md:1152]()):
```bash
docker run --name pgvector-db -e POSTGRES_PASSWORD=mysecretpassword -d pgvector/pgvector:pg18
```

**Enabling the Extension**

After connecting to the database:
```sql
CREATE EXTENSION vector;
```

**Port Mapping and Volumes**

Standard PostgreSQL Docker practices apply:
```bash
docker run -d \
  --name pgvector-db \
  -e POSTGRES_PASSWORD=mysecretpassword \
  -p 5432:5432 \
  -v /my/data/dir:/var/lib/postgresql/data \
  pgvector/pgvector:pg18
```

**Sources**: [README.md:1143-1152]()

## Integration with Build System

The Docker build process integrates with pgvector's broader build infrastructure:

```mermaid
graph TB
    subgraph "Source Repository"
        GIT["Git Tag<br/>v0.8.1"]
        MAKEFILE["Makefile<br/>EXTVERSION=0.8.1"]
        DOCKERFILE["Dockerfile<br/>Base configuration"]
    end
    
    subgraph "Build Orchestration"
        MAKE_DOCKER["make docker<br/>Local testing"]
        MAKE_RELEASE["make docker-release<br/>Production AMD64/ARM64"]
    end
    
    subgraph "Build Execution"
        CLONE["Clone from Git"]
        COMPILE["Standard build:<br/>make clean<br/>make OPTFLAGS=<br/>make install"]
    end
    
    subgraph "Distribution"
        HUB["Docker Hub<br/>pgvector/pgvector"]
        USERS["Users:<br/>docker pull"]
    end
    
    GIT --> DOCKERFILE
    MAKEFILE --> MAKE_DOCKER
    MAKEFILE --> MAKE_RELEASE
    
    MAKE_DOCKER --> CLONE
    MAKE_RELEASE --> CLONE
    
    CLONE --> COMPILE
    COMPILE --> HUB
    HUB --> USERS
```

**Version Synchronization**

The Docker build references the same version tag used throughout the build system:
- Makefile `EXTVERSION` variable ([Makefile:2]())
- Docker image tags ([Makefile:79]())
- Git repository tag ([Dockerfile:8]())

**Shared Build Process**

The Docker compilation ([Dockerfile:14-15]()) uses the same Makefile targets as manual builds:
- `make clean`: Remove previous build artifacts
- `make OPTFLAGS=""`: Compile with portable flags
- `make install`: Install to PostgreSQL extension directory

This ensures consistency between Docker images and other installation methods.

**Documentation Distribution**

The Docker image includes documentation files ([Dockerfile:17-18]()):
- `LICENSE`: PostgreSQL License text
- `README.md`: Usage documentation

These are copied to `/usr/share/doc/pgvector` in the image.

**Sources**: [Makefile:1-2](), [Makefile:73-89](), [Dockerfile:8-18]()

## Docker Deployment in CI/CD

The GitHub Actions workflow validates Docker deployment as part of the CI/CD pipeline. While the workflow doesn't explicitly build Docker images (those are built manually for releases), it tests the compilation process that Docker images use:

**Test Coverage**

The CI pipeline validates the build process on:
- Ubuntu 22.04 and 24.04 (matching Debian bookworm/trixie)
- Multiple PostgreSQL versions (13-19)
- Both AMD64 and ARM64 architectures ([.github/workflows/build.yml:18](), [.github/workflows/build.yml:22]())

**Compilation Flags**

The workflow tests with `PG_CFLAGS` including assertions and warnings ([.github/workflows/build.yml:33]()), but Docker builds use only `OPTFLAGS=""` for maximum portability.

**Platform Testing**

ARM64 compilation is validated on `ubuntu-24.04-arm` and `ubuntu-22.04-arm` runners ([.github/workflows/build.yml:18](), [.github/workflows/build.yml:22]()), ensuring the multi-platform Docker images will build correctly.

**Sources**: [.github/workflows/build.yml:4-43]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/vector--0.3.2--0.4.0.sql](sql/vector--0.3.2--0.4.0.sql)
- [sql/vector--0.4.4--0.5.0.sql](sql/vector--0.4.4--0.5.0.sql)
- [test/t/005_ivfflat_query_recall.pl](test/t/005_ivfflat_query_recall.pl)

</details>



## Purpose and Scope

This document describes pgvector's testing infrastructure, including SQL regression tests, Perl TAP tests, test organization, and execution mechanisms. The testing infrastructure validates correctness across vector types, distance functions, index methods, and PostgreSQL versions.

For information about the CI/CD pipeline that runs these tests across platforms, see [CI/CD Pipeline](#8.5). For build configuration details, see [Building from Source](#8.1).

---

## Test Suite Overview

pgvector employs two primary testing methodologies: SQL regression tests for functional correctness and Perl TAP tests for integration and recall testing. The test suite validates all vector types ([vector](#3.1), [halfvec](#3.2), [sparsevec](#3.3), [bit](#3.4)), distance functions ([Distance Functions](#4)), and index methods ([HNSW](#5.1), [IVFFlat](#5.2)).

### Test Architecture

```mermaid
graph TB
    subgraph "Test Organization"
        SQL_TESTS["SQL Regression Tests<br/>sql/*.sql<br/>expected/*.out"]
        TAP_TESTS["Perl TAP Tests<br/>test/t/*.pl"]
        UPGRADE_TESTS["Upgrade Tests<br/>sql/vector--X--Y.sql"]
    end
    
    subgraph "Test Execution Framework"
        PGXS_REG["pg_regress<br/>PGXS regression framework"]
        TAP_FRAME["PostgreSQL::Test::Cluster<br/>PostgreSQL::Test::Utils<br/>Test::More"]
    end
    
    subgraph "Test Categories"
        FUNC_TESTS["Functional Tests<br/>Type operations<br/>Distance calculations<br/>Index creation"]
        RECALL_TESTS["Recall Tests<br/>Index accuracy<br/>Query correctness<br/>100% recall validation"]
        PERF_TESTS["Performance Tests<br/>Build time<br/>Query speed"]
        UPGRADE_PATH["Upgrade Path Tests<br/>Migration scripts<br/>Version compatibility"]
    end
    
    subgraph "Test Targets"
        VECTOR_OPS["Vector Type Operations"]
        DISTANCE["Distance Functions"]
        HNSW["HNSW Index"]
        IVFFLAT["IVFFlat Index"]
        OPERATORS["SQL Operators"]
    end
    
    SQL_TESTS --> PGXS_REG
    TAP_TESTS --> TAP_FRAME
    UPGRADE_TESTS --> PGXS_REG
    
    PGXS_REG --> FUNC_TESTS
    PGXS_REG --> UPGRADE_PATH
    TAP_FRAME --> RECALL_TESTS
    TAP_FRAME --> PERF_TESTS
    
    FUNC_TESTS --> VECTOR_OPS
    FUNC_TESTS --> DISTANCE
    FUNC_TESTS --> HNSW
    FUNC_TESTS --> IVFFLAT
    FUNC_TESTS --> OPERATORS
    
    RECALL_TESTS --> HNSW
    RECALL_TESTS --> IVFFLAT
```

**Sources**: [test/t/005_ivfflat_query_recall.pl:1-35]()

---

## SQL Regression Tests

SQL regression tests validate functional correctness by executing SQL scripts and comparing output against expected results. These tests use PostgreSQL's `pg_regress` framework via PGXS.

### Test File Organization

```mermaid
graph LR
    subgraph "Test Inputs"
        SQL_DIR["sql/ directory"]
        TEST_FILES["Test SQL files<br/>*.sql"]
    end
    
    subgraph "Expected Outputs"
        EXPECTED_DIR["expected/ directory"]
        EXPECTED_FILES["Expected output files<br/>*.out"]
    end
    
    subgraph "Execution"
        PG_REGRESS["pg_regress"]
        RESULTS_DIR["results/ directory<br/>Generated at runtime"]
    end
    
    subgraph "Validation"
        DIFF["diff comparison"]
        PASS["PASS: output matches"]
        FAIL["FAIL: output differs"]
    end
    
    SQL_DIR --> TEST_FILES
    TEST_FILES --> PG_REGRESS
    
    EXPECTED_DIR --> EXPECTED_FILES
    EXPECTED_FILES --> DIFF
    
    PG_REGRESS --> RESULTS_DIR
    RESULTS_DIR --> DIFF
    
    DIFF --> PASS
    DIFF --> FAIL
```

SQL regression tests cover:

| Test Category | Purpose | Example Tests |
|--------------|---------|---------------|
| Type I/O | Vector parsing and serialization | Text format, binary format, array conversions |
| Operators | Distance operators and arithmetic | `<->`, `<#>`, `<=>`, `+`, `-`, `*` |
| Functions | Built-in functions | `l2_distance()`, `inner_product()`, `cosine_distance()` |
| Aggregates | Vector aggregation | `avg()`, `sum()` |
| Index Creation | Index building and validation | HNSW and IVFFlat index creation |
| Index Queries | Query execution with indexes | ORDER BY with distance operators |
| Type Conversions | Casting between types | vector ↔ halfvec ↔ sparsevec |

**Sources**: Test framework structure inferred from standard PostgreSQL extension testing patterns

---

## Perl TAP Tests

Perl TAP (Test Anything Protocol) tests provide integration and recall testing using PostgreSQL's test infrastructure. These tests validate index accuracy and complex query scenarios.

### TAP Test Framework

```mermaid
graph TB
    subgraph "Test Script Structure"
        TEST_INIT["Test Initialization<br/>PostgreSQL::Test::Cluster->new()<br/>$node->init()<br/>$node->start()"]
        TEST_SETUP["Test Setup<br/>CREATE EXTENSION vector<br/>CREATE TABLE<br/>INSERT data"]
        TEST_EXEC["Test Execution<br/>CREATE INDEX<br/>Run queries<br/>Collect results"]
        TEST_VERIFY["Verification<br/>Compare results<br/>is() assertions<br/>done_testing()"]
    end
    
    subgraph "Test Modules"
        CLUSTER["PostgreSQL::Test::Cluster<br/>Node lifecycle management"]
        UTILS["PostgreSQL::Test::Utils<br/>Helper functions"]
        TEST_MORE["Test::More<br/>Assertion framework"]
    end
    
    subgraph "Test Categories"
        RECALL["Recall Tests<br/>005_ivfflat_query_recall.pl<br/>Index accuracy validation"]
        INTEGRATION["Integration Tests<br/>Cross-feature validation"]
    end
    
    TEST_INIT --> TEST_SETUP
    TEST_SETUP --> TEST_EXEC
    TEST_EXEC --> TEST_VERIFY
    
    CLUSTER --> TEST_INIT
    UTILS --> TEST_SETUP
    TEST_MORE --> TEST_VERIFY
    
    TEST_VERIFY --> RECALL
    TEST_VERIFY --> INTEGRATION
```

### IVFFlat Recall Test Example

The IVFFlat recall test validates 100% recall for exact nearest neighbor queries:

```mermaid
graph TB
    subgraph "Test Setup Phase"
        NODE_INIT["Initialize test cluster<br/>PostgreSQL::Test::Cluster->new('node')"]
        NODE_START["Start PostgreSQL<br/>$node->init()<br/>$node->start()"]
        CREATE_EXT["Create extension<br/>CREATE EXTENSION vector"]
        CREATE_TBL["Create test table<br/>CREATE TABLE tst (i int4 primary key, v vector(3))"]
        INSERT_DATA["Insert 100,000 vectors<br/>ARRAY[random(), random(), random()]"]
    end
    
    subgraph "Index Creation Phase"
        BUILD_INDEX["Build IVFFlat index<br/>CREATE INDEX USING ivfflat<br/>(v vector_l2_ops)"]
    end
    
    subgraph "Recall Test Phase"
        SELECT_QUERY["Select random vector<br/>SELECT v FROM tst WHERE i = random_id"]
        DISABLE_SEQSCAN["Force index usage<br/>SET enable_seqscan = off"]
        RUN_KNN["Run k-NN query<br/>ORDER BY v <-> query LIMIT 1"]
        VERIFY["Verify exact match<br/>is($result, $expected)"]
    end
    
    subgraph "Test Loop"
        ITERATE["Repeat 20 times<br/>for (1 .. 20)"]
    end
    
    NODE_INIT --> NODE_START
    NODE_START --> CREATE_EXT
    CREATE_EXT --> CREATE_TBL
    CREATE_TBL --> INSERT_DATA
    INSERT_DATA --> BUILD_INDEX
    
    BUILD_INDEX --> ITERATE
    ITERATE --> SELECT_QUERY
    SELECT_QUERY --> DISABLE_SEQSCAN
    DISABLE_SEQSCAN --> RUN_KNN
    RUN_KNN --> VERIFY
    VERIFY --> ITERATE
```

The test implementation uses PostgreSQL's test cluster infrastructure:

- **Cluster Management**: `PostgreSQL::Test::Cluster->new('node')` creates an isolated test instance [test/t/005_ivfflat_query_recall.pl:8]()
- **Node Lifecycle**: `$node->init()` and `$node->start()` initialize and start PostgreSQL [test/t/005_ivfflat_query_recall.pl:9-10]()
- **SQL Execution**: `$node->safe_psql("postgres", $sql)` executes SQL commands safely [test/t/005_ivfflat_query_recall.pl:13-20]()
- **Recall Validation**: Loop tests 20 random vectors, verifying each query returns the exact vector searched [test/t/005_ivfflat_query_recall.pl:23-32]()

**Sources**: [test/t/005_ivfflat_query_recall.pl:1-35]()

---

## Upgrade Path Testing

Upgrade path tests validate migration scripts between pgvector versions, ensuring data compatibility and feature preservation across upgrades.

### Migration Script Structure

```mermaid
graph LR
    subgraph "Version Sequence"
        V032["version 0.3.2"]
        V040["version 0.4.0"]
        V044["version 0.4.4"]
        V050["version 0.5.0"]
    end
    
    subgraph "Migration Scripts"
        M_040["vector--0.3.2--0.4.0.sql<br/>Add avg() aggregate<br/>Change vector STORAGE"]
        M_050["vector--0.4.4--0.5.0.sql<br/>Add l1_distance()<br/>Add HNSW index method<br/>Add operator classes"]
    end
    
    subgraph "Test Validation"
        TEST_AVG["Test avg() aggregate<br/>after 0.4.0 upgrade"]
        TEST_HNSW["Test HNSW indexes<br/>after 0.5.0 upgrade"]
    end
    
    V032 --> M_040
    M_040 --> V040
    V040 --> V044
    V044 --> M_050
    M_050 --> V050
    
    M_040 --> TEST_AVG
    M_050 --> TEST_HNSW
```

Migration scripts use standard PostgreSQL extension upgrade mechanisms:

- **Version Check**: Scripts prevent direct execution via psql [sql/vector--0.3.2--0.4.0.sql:2]()
- **ALTER TYPE Commands**: Modify storage strategy (e.g., `ALTER TYPE vector SET (STORAGE = extended)`) [sql/vector--0.3.2--0.4.0.sql:5]()
- **Function Definitions**: Add new functions with `MODULE_PATHNAME` placeholder [sql/vector--0.3.2--0.4.0.sql:7-14]()
- **Aggregate Creation**: Define aggregates with state functions and combiners [sql/vector--0.3.2--0.4.0.sql:16-23]()
- **Access Method Registration**: Create new index methods and operator classes [sql/vector--0.4.4--0.5.0.sql:22-44]()

### Key Upgrade Features by Version

| Version | New Features | Migration Script |
|---------|--------------|------------------|
| 0.4.0 | `avg()` aggregate, `STORAGE = extended` | vector--0.3.2--0.4.0.sql |
| 0.5.0 | L1 distance, HNSW index, vector multiplication | vector--0.4.4--0.5.0.sql |

**Sources**: [sql/vector--0.3.2--0.4.0.sql:1-24](), [sql/vector--0.4.4--0.5.0.sql:1-44]()

---

## Test Execution

### Running Tests via PGXS

Tests execute through PostgreSQL's PGXS build system:

```
make installcheck    # Run all SQL regression tests
make prove_installcheck    # Run Perl TAP tests
```

### Test Execution Flow

```mermaid
graph TB
    subgraph "Make Target"
        INSTALLCHECK["make installcheck"]
        PROVE["make prove_installcheck"]
    end
    
    subgraph "PGXS Framework"
        REGRESS["pg_regress<br/>--inputdir=sql<br/>--bindir=PostgreSQL/bin"]
        PROVE_CMD["prove<br/>PostgreSQL test runner"]
    end
    
    subgraph "Test Execution"
        SQL_RUN["Execute SQL tests<br/>Create temp database<br/>Run test scripts<br/>Capture output"]
        TAP_RUN["Execute TAP tests<br/>Start test clusters<br/>Run Perl scripts<br/>Collect assertions"]
    end
    
    subgraph "Result Processing"
        COMPARE["Compare outputs<br/>results/*.out vs expected/*.out"]
        TAP_REPORT["TAP output<br/>ok/not ok per test"]
        SUCCESS["All tests pass"]
        FAILURE["Test failures reported"]
    end
    
    INSTALLCHECK --> REGRESS
    PROVE --> PROVE_CMD
    
    REGRESS --> SQL_RUN
    PROVE_CMD --> TAP_RUN
    
    SQL_RUN --> COMPARE
    TAP_RUN --> TAP_REPORT
    
    COMPARE --> SUCCESS
    COMPARE --> FAILURE
    TAP_REPORT --> SUCCESS
    TAP_REPORT --> FAILURE
```

The test execution integrates with PostgreSQL's standard testing infrastructure:

- **SQL Regression**: Uses `pg_regress` to run SQL scripts and diff outputs
- **TAP Tests**: Uses `prove` command to execute Perl test scripts
- **Test Isolation**: Each test runs in a separate database or cluster
- **Parallel Execution**: Tests can run in parallel for faster validation

**Sources**: Test execution framework follows standard PGXS patterns

---

## Test Data Generation

### Recall Test Data Generation

The IVFFlat recall test generates randomized test data:

```mermaid
graph LR
    subgraph "Data Generation"
        GEN_SERIES["generate_series(1, 100000)"]
        RANDOM_VEC["ARRAY[random(), random(), random()]"]
        INSERT["INSERT INTO tst<br/>SELECT i, vector"]
    end
    
    subgraph "Data Characteristics"
        COUNT["100,000 vectors"]
        DIMS["3 dimensions"]
        RANGE["[0.0, 1.0) per dimension"]
    end
    
    subgraph "Test Queries"
        RAND_ID["Random ID selection<br/>int(rand() * 100000)"]
        FETCH_VEC["SELECT v FROM tst<br/>WHERE i = random_id"]
        KNN_SEARCH["ORDER BY v <-> vector<br/>LIMIT 1"]
    end
    
    GEN_SERIES --> RANDOM_VEC
    RANDOM_VEC --> INSERT
    
    INSERT --> COUNT
    INSERT --> DIMS
    INSERT --> RANGE
    
    COUNT --> RAND_ID
    RAND_ID --> FETCH_VEC
    FETCH_VEC --> KNN_SEARCH
```

The test generates 100,000 three-dimensional vectors with random values in [0.0, 1.0) range [test/t/005_ivfflat_query_recall.pl:15-17](). This dataset size ensures adequate coverage for recall validation while maintaining reasonable test execution time.

**Sources**: [test/t/005_ivfflat_query_recall.pl:15-17]()

---

## Test Coverage

### Coverage Areas

The test suite validates:

| Component | Test Type | Coverage |
|-----------|-----------|----------|
| **Vector Types** | SQL Regression | I/O, conversions, operations |
| **Distance Functions** | SQL Regression + TAP | All six metrics, accuracy |
| **HNSW Index** | SQL Regression + TAP | Build, query, recall |
| **IVFFlat Index** | SQL Regression + TAP | Build, query, recall |
| **Operators** | SQL Regression | All distance operators |
| **Aggregates** | SQL Regression | avg(), sum() |
| **Upgrades** | SQL Regression | Migration paths |
| **Platform Compatibility** | CI/CD | Linux, macOS, Windows, ARM, i386 |
| **PostgreSQL Versions** | CI/CD | PG 13-19 |

### Test Execution Matrix

The CI/CD pipeline (see [CI/CD Pipeline](#8.5)) executes the test suite across:

- **5 Operating Systems**: Ubuntu 22.04/24.04, macOS 15/26, Windows 2022/2025
- **13+ PostgreSQL Versions**: 13, 14, 15, 16, 17, 18, 19
- **3 Architectures**: x86-64, ARM64, i386
- **Memory Testing**: Valgrind on PostgreSQL 18

**Sources**: Test coverage inferred from test file structure and CI/CD configuration

---

## Summary

pgvector's testing infrastructure provides comprehensive validation through:

1. **SQL Regression Tests**: Functional correctness validation using `pg_regress`
2. **Perl TAP Tests**: Integration and recall testing using `PostgreSQL::Test::Cluster`
3. **Upgrade Path Tests**: Migration script validation across versions
4. **CI/CD Integration**: Automated testing across platforms and PostgreSQL versions

The test suite ensures correctness for all vector types, distance functions, and index methods across diverse deployment scenarios. Test execution follows PostgreSQL's standard PGXS framework for consistency with core PostgreSQL testing practices.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [META.json](META.json)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [sql/vector--0.1.8--0.2.0.sql](sql/vector--0.1.8--0.2.0.sql)
- [sql/vector--0.8.0--0.8.1.sql](sql/vector--0.8.0--0.8.1.sql)
- [vector.control](vector.control)

</details>



## Purpose and Scope

This page documents the GitHub Actions CI/CD pipeline that automatically tests pgvector across multiple platforms, PostgreSQL versions, and architectures. The pipeline ensures code quality and compatibility through comprehensive testing on each push and pull request.

For build system details, see [Building from Source](#8.1). For platform-specific compilation differences, see [Platform-Specific Builds](#8.2). For test suite structure and content, see [Testing Infrastructure](#8.4).

Sources: [.github/workflows/build.yml:1-144](), [Makefile:1-90](), [Makefile.win:1-78]()

---

## Workflow Overview

The CI pipeline is defined in a single GitHub Actions workflow file that orchestrates five distinct job types across multiple platform and PostgreSQL version combinations.

```mermaid
graph TB
    TRIGGER["Workflow Trigger<br/>push or pull_request"]
    
    subgraph "Job Types"
        UBUNTU["ubuntu job<br/>PG 13-19<br/>x86_64 + ARM64"]
        MAC["mac job<br/>PG 14, 18<br/>Intel + Apple Silicon"]
        WINDOWS["windows job<br/>PG 14, 17<br/>x86_64"]
        I386["i386 job<br/>PG 15<br/>32-bit x86"]
        VALGRIND["valgrind job<br/>PG 18<br/>Memory checks"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v5"]
        SETUP_PG["ankane/setup-postgres@v1"]
        MAKE_BUILD["make or nmake"]
        MAKE_INSTALL["make install"]
    end
    
    subgraph "Test Steps"
        INSTALLCHECK["make installcheck<br/>Regression tests"]
        PROVE["make prove_installcheck<br/>TAP tests"]
        SCAN_BUILD["scan-build<br/>Static analysis (Mac only)"]
    end
    
    subgraph "Conditional Logic"
        BRANCH_CHECK["Branch name checks<br/>!startsWith mac/windows"]
        FAILURE_CHECK["if: failure()<br/>cat regression.diffs"]
    end
    
    TRIGGER --> BRANCH_CHECK
    BRANCH_CHECK --> UBUNTU
    BRANCH_CHECK --> MAC
    BRANCH_CHECK --> WINDOWS
    BRANCH_CHECK --> I386
    BRANCH_CHECK --> VALGRIND
    
    UBUNTU --> CHECKOUT
    MAC --> CHECKOUT
    WINDOWS --> CHECKOUT
    I386 --> CHECKOUT
    VALGRIND --> CHECKOUT
    
    CHECKOUT --> SETUP_PG
    SETUP_PG --> MAKE_BUILD
    MAKE_BUILD --> MAKE_INSTALL
    MAKE_INSTALL --> INSTALLCHECK
    INSTALLCHECK --> FAILURE_CHECK
    INSTALLCHECK --> PROVE
    MAC --> SCAN_BUILD
    
    style VALGRIND fill:#f9f9f9
    style SCAN_BUILD fill:#f9f9f9
```

**CI Workflow Structure and Job Dependencies**

The workflow uses conditional execution based on branch names to allow selective testing. Jobs run in parallel and independently, with no inter-job dependencies. The workflow name is `build` and triggers on `push` and `pull_request` events.

Sources: [.github/workflows/build.yml:1-2](), [.github/workflows/build.yml:4-24](), [Makefile:63-65]()

---

## Test Matrix

The CI pipeline tests against a comprehensive matrix of platforms, operating systems, and PostgreSQL versions to ensure broad compatibility.

### Platform Coverage

| Job Type | PostgreSQL Versions | Operating Systems | Architectures | Purpose |
|----------|---------------------|-------------------|---------------|---------|
| `ubuntu` | 13, 14, 15, 16, 17, 18, 19 | Ubuntu 22.04, 24.04 | x86_64, ARM64 | Primary Linux testing |
| `mac` | 14, 18 | macOS 15 Intel, macOS 26 | x86_64, Apple Silicon | macOS compatibility |
| `windows` | 14, 17 | Windows 2022, 2025 | x86_64 | Windows/MSVC testing |
| `i386` | 15 | Debian 12 (container) | 32-bit x86 | 32-bit architecture |
| `valgrind` | 18 | Ubuntu Latest | x86_64 | Memory leak detection |

### Version Strategy

The matrix is structured to:
- **Test all supported PostgreSQL versions** (13-19) on Ubuntu
- **Test oldest and newest** versions on macOS and Windows
- **Test ARM architectures** on Ubuntu 16 and 22.04
- **Use latest stable** versions for specialized testing (Valgrind, i386)

Sources: [.github/workflows/build.yml:10-24](), [.github/workflows/build.yml:50-54](), [.github/workflows/build.yml:89-93]()

---

## Ubuntu Job

The Ubuntu job is the primary CI workhorse, testing the most combinations of PostgreSQL versions and architectures.

```mermaid
graph LR
    subgraph "Matrix Strategy"
        PG19["PG 19<br/>ubuntu-24.04<br/>x86_64"]
        PG18["PG 18<br/>ubuntu-24.04<br/>x86_64"]
        PG17["PG 17<br/>ubuntu-24.04<br/>x86_64"]
        PG16["PG 16<br/>ubuntu-24.04-arm<br/>ARM64"]
        PG15["PG 15<br/>ubuntu-22.04<br/>x86_64"]
        PG14["PG 14<br/>ubuntu-22.04-arm<br/>ARM64"]
        PG13["PG 13<br/>ubuntu-22.04<br/>x86_64"]
    end
    
    subgraph "Build Process"
        SETUP["ankane/setup-postgres@v1<br/>postgres-version + dev-files"]
        COMPILE["make<br/>PG_CFLAGS with assertions"]
        INSTALL["sudo make install<br/>with PG_CONFIG"]
    end
    
    subgraph "Test Execution"
        REGRESS["make installcheck<br/>SQL regression tests"]
        DEPS["apt-get install<br/>libipc-run-perl"]
        TAP["make prove_installcheck<br/>Perl TAP tests"]
        DIFFS["cat regression.diffs<br/>if failure()"]
    end
    
    PG19 --> SETUP
    PG18 --> SETUP
    PG17 --> SETUP
    PG16 --> SETUP
    PG15 --> SETUP
    PG14 --> SETUP
    PG13 --> SETUP
    
    SETUP --> COMPILE
    COMPILE --> INSTALL
    INSTALL --> REGRESS
    REGRESS --> DIFFS
    REGRESS --> DEPS
    DEPS --> TAP
```

**Ubuntu Job Build and Test Flow**

### Build Configuration

The Ubuntu job uses strict compiler flags for quality assurance:

```
PG_CFLAGS: -DUSE_ASSERT_CHECKING -Wall -Wextra -Werror 
           -Wno-unused-parameter -Wno-sign-compare
           -Wno-missing-field-initializers (PG 18+)
```

- **`-DUSE_ASSERT_CHECKING`**: Enables PostgreSQL's internal assertion checks
- **`-Wall -Wextra -Werror`**: Enable all warnings and treat them as errors
- **Version-specific flags**: PG 18+ adds `-Wno-missing-field-initializers` to suppress false positives

### Branch Filtering

The job includes conditional execution:
```yaml
if: ${{ !startsWith(github.ref_name, 'mac') && !startsWith(github.ref_name, 'windows') }}
```

This allows developers to push branches prefixed with `mac` or `windows` to skip Ubuntu testing and reduce CI time during platform-specific debugging.

Sources: [.github/workflows/build.yml:4-43](), [.github/workflows/build.yml:26-37]()

---

## Mac Job

The Mac job tests macOS compatibility using Homebrew PostgreSQL installations on both Intel and Apple Silicon architectures.

### Key Characteristics

| Aspect | Configuration |
|--------|---------------|
| PostgreSQL versions | 14 (Intel), 18 (Apple Silicon) |
| Operating systems | `macos-15-intel`, `macos-26` |
| Setup action | `ankane/setup-postgres@v1` |
| Compilation | Native `make` (no sudo required) |
| Special features | Static analysis with `scan-build` |

### Compiler Flags

```
PG_CFLAGS: -DUSE_ASSERT_CHECKING -Wall -Wextra -Werror 
           -Wno-unused-parameter -Wno-unknown-warning-option
           -Wno-missing-field-initializers (PG 18+)
```

The `-Wno-unknown-warning-option` flag is macOS-specific to handle Clang/GCC differences.

### TAP Test Setup

Homebrew PostgreSQL doesn't include TAP test infrastructure, so the job downloads it from the PostgreSQL source repository:

```yaml
- run: |
    brew install cpanm
    cpanm --notest IPC::Run
    wget -q https://github.com/postgres/postgres/archive/refs/tags/$TAG.tar.gz
    tar xf $TAG.tar.gz
    mv postgres-$TAG postgres
```

The TAP tests then use custom `PROVE_FLAGS` to include the downloaded test infrastructure:
```
PROVE_FLAGS="-I ./postgres/src/test/perl -I ./test/perl"
```

### Static Analysis

The Mac job performs static analysis using LLVM's `scan-build`:

```yaml
- run: make clean && $(brew --prefix llvm@$LLVM_VERSION)/bin/scan-build --status-bugs make
  env:
    LLVM_VERSION: ${{ matrix.os == 'macos-26' && 20 || 18 }}
    PG_CFLAGS: -DUSE_ASSERT_CHECKING
```

This runs the Clang static analyzer over the codebase and fails if bugs are detected.

Sources: [.github/workflows/build.yml:44-82](), [.github/workflows/build.yml:62-63](), [.github/workflows/build.yml:68-78]()

---

## Windows Job

The Windows job tests MSVC compilation and ensures Windows compatibility using the native build system.

```mermaid
graph TB
    subgraph "Windows Build Environment"
        VS["Visual Studio 2022<br/>vcvars64.bat"]
        NMAKE["nmake /NOLOGO /F Makefile.win"]
    end
    
    subgraph "Build Commands"
        BUILD["nmake<br/>Compile with MSVC"]
        INSTALL["nmake install<br/>Copy to PGROOT"]
        TEST["nmake installcheck<br/>Run regression tests"]
        CLEAN["nmake clean<br/>Remove artifacts"]
        UNINSTALL["nmake uninstall<br/>Remove installed files"]
    end
    
    subgraph "Version-Specific"
        PG17_REGRESS["PG 17: Use built-in pg_regress"]
        PG14_REGRESS["PG 14: Use PGROOT\\bin\\pg_regress<br/>PG_REGRESS override"]
    end
    
    VS --> NMAKE
    NMAKE --> BUILD
    BUILD --> INSTALL
    INSTALL --> TEST
    TEST --> PG17_REGRESS
    TEST --> PG14_REGRESS
    TEST --> CLEAN
    CLEAN --> UNINSTALL
```

**Windows Build and Test Sequence**

### Build System Integration

The Windows job uses `Makefile.win` with the Microsoft Visual C++ compiler. All commands are executed in a single step to preserve environment variables set by `vcvars64.bat`:

```cmd
call "C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Auxiliary\Build\vcvars64.bat" && ^
nmake /NOLOGO /F Makefile.win && ^
nmake /NOLOGO /F Makefile.win install && ^
nmake /NOLOGO /F Makefile.win installcheck && ^
nmake /NOLOGO /F Makefile.win clean && ^
nmake /NOLOGO /F Makefile.win uninstall
```

### PostgreSQL Version Handling

For PostgreSQL 14 and earlier, `pg_regress` is located in a different path, requiring an override:
```
PG_REGRESS=$(PGROOT)\bin\pg_regress
```

PostgreSQL 17+ includes `pg_regress` in the expected location, so no override is needed.

### Compiler Configuration

Windows builds use MSVC optimization flags defined in `Makefile.win`:
- **`/O2`**: Maximum optimization
- **`/fp:fast`**: Fast floating-point mode for auto-vectorization
- **`OPTFLAGS`**: Empty by default (no CPU-specific flags)

Sources: [.github/workflows/build.yml:83-108](), [Makefile.win:13-17](), [Makefile.win:34-35]()

---

## i386 Job

The i386 job tests 32-bit x86 compatibility using a Debian container with platform emulation.

### Container Configuration

```yaml
container:
  image: debian:12
  options: --platform linux/386
```

This configuration uses Docker's platform emulation to run a 32-bit environment on a 64-bit host.

### Manual Dependency Installation

Unlike other jobs that use pre-configured actions, the i386 job manually installs all dependencies:

```yaml
- run: apt-get update && apt-get install -y 
    build-essential git libipc-run-perl 
    postgresql-15 postgresql-server-dev-15 sudo
- run: service postgresql start
```

### Manual Repository Checkout

The job performs a manual git clone instead of using `actions/checkout`:

```yaml
- run: |
    git clone https://github.com/${{ github.repository }}.git pgvector
    cd pgvector
    git fetch origin ${{ github.ref }}
    git reset --hard FETCH_HEAD
```

This approach is necessary because the checkout action may have compatibility issues with the 32-bit container environment.

### User Permissions

After building and installing, ownership is transferred to the postgres user for testing:

```yaml
chown -R postgres .
sudo -u postgres make installcheck
sudo -u postgres make prove_installcheck
```

Sources: [.github/workflows/build.yml:109-131](), [.github/workflows/build.yml:112-114](), [.github/workflows/build.yml:118-127]()

---

## Valgrind Job

The Valgrind job performs memory leak detection and undefined behavior checking using PostgreSQL's Valgrind test infrastructure.

### Purpose

This job detects:
- **Memory leaks**: Allocations not properly freed
- **Invalid memory access**: Buffer overruns, use-after-free
- **Undefined behavior**: Uninitialized variables, invalid operations

### Configuration

```yaml
- uses: ankane/setup-postgres-valgrind@v1
  with:
    postgres-version: 18
    check-ub: yes
```

The specialized `setup-postgres-valgrind` action installs PostgreSQL with Valgrind suppressions and support.

### Compilation Without Optimization

```yaml
- run: make OPTFLAGS=""
```

The job builds with `OPTFLAGS=""` to disable CPU-specific optimizations and `-march=native`. This ensures:
- **Valgrind compatibility**: Some optimizations confuse Valgrind's analysis
- **Reproducible results**: Consistent behavior across different CI runners
- **Clearer stack traces**: Optimization can inline functions and complicate debugging

### PostgreSQL Version

The job only runs on PostgreSQL 18, which is the current development version and has the most up-to-date Valgrind integration and suppression rules.

Sources: [.github/workflows/build.yml:132-143](), [.github/workflows/build.yml:137-140](), [Makefile:14-15]()

---

## Build Steps

All jobs follow a similar build sequence with platform-specific variations.

```mermaid
graph TB
    subgraph "Source Preparation"
        CHECKOUT["actions/checkout@v5<br/>Clone repository"]
        SETUP["Setup PostgreSQL<br/>ankane/setup-postgres"]
    end
    
    subgraph "Compilation (Unix)"
        MAKE_COMPILE["make<br/>Invoke src/*.o targets"]
        OPTFLAGS["OPTFLAGS=-march=native<br/>CPU-specific optimization"]
        PG_CFLAGS["PG_CFLAGS assertions<br/>-DUSE_ASSERT_CHECKING"]
        VECTORIZE["-ftree-vectorize<br/>Auto-vectorization"]
    end
    
    subgraph "Compilation (Windows)"
        NMAKE_COMPILE["nmake /F Makefile.win<br/>Invoke src/*.obj targets"]
        MSVC_FLAGS["/O2 /fp:fast<br/>MSVC optimization"]
        VCVARS["vcvars64.bat<br/>Environment setup"]
    end
    
    subgraph "Installation"
        UNIX_INSTALL["sudo make install<br/>Copy to pg_config --pkglibdir"]
        WIN_INSTALL["nmake install<br/>Copy to PGROOT"]
    end
    
    subgraph "Shared Library"
        SO["vector.so<br/>Unix shared library"]
        DLL["vector.dll<br/>Windows DLL"]
        SQL_SCRIPTS["SQL scripts<br/>Extension definition"]
    end
    
    CHECKOUT --> SETUP
    SETUP --> MAKE_COMPILE
    SETUP --> NMAKE_COMPILE
    
    MAKE_COMPILE --> OPTFLAGS
    MAKE_COMPILE --> PG_CFLAGS
    MAKE_COMPILE --> VECTORIZE
    OPTFLAGS --> SO
    PG_CFLAGS --> SO
    VECTORIZE --> SO
    
    NMAKE_COMPILE --> VCVARS
    NMAKE_COMPILE --> MSVC_FLAGS
    VCVARS --> DLL
    MSVC_FLAGS --> DLL
    
    SO --> UNIX_INSTALL
    DLL --> WIN_INSTALL
    UNIX_INSTALL --> SQL_SCRIPTS
    WIN_INSTALL --> SQL_SCRIPTS
```

**Build Process Flow Across Platforms**

### Common Build Sequence

1. **Checkout**: Clone the repository at the current commit
2. **Setup**: Install PostgreSQL binaries and development headers
3. **Compile**: Build C source files into object files
4. **Link**: Create shared library (`vector.so` or `vector.dll`)
5. **SQL Generation**: Copy `sql/vector.sql` to versioned filename
6. **Install**: Copy artifacts to PostgreSQL directories

### Platform-Specific Differences

| Aspect | Unix/Mac | Windows |
|--------|----------|---------|
| Build tool | `make` with PGXS | `nmake` with custom rules |
| Compiler | GCC/Clang | MSVC |
| Privileges | `sudo` required for install | Admin privileges via Visual Studio shell |
| Environment | Automatic from `pg_config` | Manual `PGROOT` and `vcvars64.bat` |
| Optimization | `-march=native -ftree-vectorize` | `/O2 /fp:fast` |

Sources: [.github/workflows/build.yml:26-36](), [.github/workflows/build.yml:99-105](), [Makefile:14-33](), [Makefile.win:13-17]()

---

## Test Execution

Each job runs two test suites: regression tests and TAP tests.

### Regression Tests

Regression tests use PostgreSQL's `pg_regress` framework to run SQL scripts and compare output to expected results:

```yaml
- run: make installcheck
```

This invokes the `installcheck` target defined in the Makefile:

```makefile
TESTS = $(wildcard test/sql/*.sql)
REGRESS = $(patsubst test/sql/%.sql,%,$(TESTS))
REGRESS_OPTS = --inputdir=test --load-extension=$(EXTENSION)
```

The test discovers all `.sql` files in `test/sql/`, runs them, and compares output against `test/expected/`.

### TAP Tests

TAP (Test Anything Protocol) tests use Perl scripts for more complex testing scenarios:

```yaml
- run: make prove_installcheck
```

This invokes the `prove_installcheck` target:

```makefile
prove_installcheck:
    rm -rf $(CURDIR)/tmp_check
    cd $(srcdir) && TESTDIR='$(CURDIR)' PATH="$(bindir):$$PATH" \
    PGPORT='6$(DEF_PGPORT)' \
    PG_REGRESS='$(top_builddir)/src/test/regress/pg_regress' \
    $(PROVE) $(PG_PROVE_FLAGS) $(PROVE_FLAGS) \
    $(if $(PROVE_TESTS),$(PROVE_TESTS),test/t/*.pl)
```

TAP tests can:
- Start/stop PostgreSQL servers
- Run complex multi-step scenarios
- Validate build recall quality
- Test parallel operations

### Test Output on Failure

If tests fail, the workflow outputs the diff for debugging:

```yaml
- if: ${{ failure() }}
  run: cat regression.diffs
```

This file contains the differences between expected and actual output from regression tests.

Sources: [.github/workflows/build.yml:37-43](), [Makefile:10-12](), [Makefile:58-60](), [.github/workflows/build.yml:38-39]()

---

## Compilation Flags

The CI pipeline uses different compiler flags depending on the platform and job type.

### Standard CI Flags (Ubuntu, Mac)

```
PG_CFLAGS = -DUSE_ASSERT_CHECKING 
            -Wall -Wextra -Werror 
            -Wno-unused-parameter -Wno-sign-compare
```

| Flag | Purpose |
|------|---------|
| `-DUSE_ASSERT_CHECKING` | Enable PostgreSQL's internal assertions for catching bugs |
| `-Wall -Wextra` | Enable comprehensive warning sets |
| `-Werror` | Treat all warnings as errors (enforce clean builds) |
| `-Wno-unused-parameter` | Suppress unused parameter warnings (common in PostgreSQL callbacks) |
| `-Wno-sign-compare` | Suppress signed/unsigned comparison warnings |
| `-Wno-unknown-warning-option` | Mac-only: handle Clang/GCC flag differences |
| `-Wno-missing-field-initializers` | PG 18+: suppress false positives in struct initialization |

### Optimization Flags (Makefile)

The base `Makefile` includes aggressive optimization:

```makefile
OPTFLAGS = -march=native
PG_CFLAGS += $(OPTFLAGS) -ftree-vectorize -fassociative-math 
             -fno-signed-zeros -fno-trapping-math
```

However, **CI jobs override `PG_CFLAGS`** and don't use these optimizations by default (except for the optimization flags which are part of the Makefile).

### Valgrind Build Flags

```
make OPTFLAGS=""
```

Disables `-march=native` for Valgrind compatibility and portable binaries.

### Windows Flags (Makefile.win)

```
PG_CFLAGS = $(OPTFLAGS) /O2 /fp:fast
```

- **`/O2`**: Maximum speed optimization
- **`/fp:fast`**: Fast floating-point mode enabling auto-vectorization

Sources: [.github/workflows/build.yml:32-33](), [Makefile:14-33](), [Makefile.win:13-17](), [.github/workflows/build.yml:141]()

---

## Branch-Based Conditional Execution

The workflow includes conditional execution logic to allow developers to selectively run jobs.

### Branch Name Filtering

```yaml
ubuntu:
  if: ${{ !startsWith(github.ref_name, 'mac') && !startsWith(github.ref_name, 'windows') }}

mac:
  if: ${{ !startsWith(github.ref_name, 'windows') }}

windows:
  if: ${{ !startsWith(github.ref_name, 'mac') }}
```

This enables:
- **`mac-*` branches**: Only run Mac and i386/Valgrind jobs (skip Ubuntu and Windows)
- **`windows-*` branches**: Only run Windows and i386/Valgrind jobs (skip Ubuntu and Mac)
- **Other branches**: Run all jobs

### Rationale

- **Faster feedback**: When debugging platform-specific issues, developers don't need to wait for unrelated platform tests
- **Resource efficiency**: Reduces CI minutes consumed during iterative debugging
- **Parallel development**: Multiple developers can work on platform-specific issues without blocking each other

Sources: [.github/workflows/build.yml:6](), [.github/workflows/build.yml:46](), [.github/workflows/build.yml:85](), [.github/workflows/build.yml:110](), [.github/workflows/build.yml:133]()

---

## Summary of CI Coverage

The pgvector CI pipeline provides comprehensive validation across:

| Dimension | Coverage |
|-----------|----------|
| **PostgreSQL versions** | 13, 14, 15, 16, 17, 18, 19 (7 versions) |
| **Operating systems** | Ubuntu 22.04, 24.04, macOS 15-26, Windows 2022/2025, Debian 12 |
| **Architectures** | x86_64, ARM64 (Apple Silicon and Linux), 32-bit x86 |
| **Compilers** | GCC, Clang (including LLVM scan-build), MSVC |
| **Test suites** | Regression tests (SQL), TAP tests (Perl) |
| **Special validation** | Memory leak detection (Valgrind), static analysis (scan-build) |

All jobs run on every push and pull request, ensuring that changes are validated before merging. The comprehensive matrix catches platform-specific issues, version-specific compatibility problems, and memory safety violations.

Sources: [.github/workflows/build.yml:1-144](), [Makefile:1-85](), [Makefile.win:1-78]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/halfvec.h](src/halfvec.h)
- [src/sparsevec.h](src/sparsevec.h)
- [src/vector.h](src/vector.h)

</details>



This document provides a deep dive into pgvector's internal implementation details, including how it integrates with PostgreSQL's extension system, the memory layout of data structures, and the architectural patterns used throughout the codebase. 

This page serves as an overview of the internal architecture. For detailed information about specific subsystems, see:
- Data structure memory layouts: [Data Structure Layout](#9.1)
- PostgreSQL extension integration details: [PostgreSQL Extension Integration](#9.2)
- Index access method interface implementation: [Index Access Method Interface](#9.3)
- Vector type implementation details: [Type System Implementation](#9.4)

## System Overview

pgvector is implemented as a PostgreSQL extension that follows PostgreSQL's standard extension architecture. The system consists of several key layers that integrate with PostgreSQL's core functionality.

```mermaid
graph TB
    subgraph "PostgreSQL Core"
        PGCORE["PostgreSQL Core<br/>Backend"]
        FMGR["Function Manager<br/>fmgr"]
        TYPMGR["Type Manager"]
        IDXMGR["Index Manager"]
        VARLENA["Varlena TOAST<br/>Storage"]
        WAL["Write-Ahead Log<br/>GenericXLog API"]
    end
    
    subgraph "pgvector Extension - SQL Layer"
        SQL_INIT["vector.sql<br/>CREATE TYPE<br/>CREATE OPERATOR<br/>CREATE FUNCTION"]
        OPCLASS["Operator Classes<br/>vector_l2_ops<br/>vector_ip_ops<br/>etc"]
    end
    
    subgraph "pgvector Extension - C Layer"
        INIT["_PG_init()<br/>Extension initialization"]
        TYPES["Type I/O Functions<br/>vector_in()<br/>vector_out()<br/>vector_recv()<br/>vector_send()"]
        OPS["Operator Functions<br/>l2_distance()<br/>inner_product()<br/>cosine_distance()"]
        AMHANDLER["Index AM Handlers<br/>hnswhandler()<br/>ivfflathandler()"]
        AMBUILD["Index Build Functions<br/>hnswbuild()<br/>ivfflatbuild()"]
        AMSCAN["Index Scan Functions<br/>hnswgettuple()<br/>ivfflatgetbitmap()"]
    end
    
    PGCORE --> FMGR
    PGCORE --> TYPMGR
    PGCORE --> IDXMGR
    
    SQL_INIT --> FMGR
    SQL_INIT --> TYPMGR
    SQL_INIT --> IDXMGR
    
    FMGR --> INIT
    FMGR --> TYPES
    FMGR --> OPS
    
    TYPMGR --> TYPES
    IDXMGR --> AMHANDLER
    
    AMHANDLER --> AMBUILD
    AMHANDLER --> AMSCAN
    
    TYPES --> VARLENA
    AMBUILD --> WAL
    AMBUILD --> VARLENA
```

**Sources:** Overall architecture inferred from diagram context and PostgreSQL extension patterns

## Code Organization

The pgvector codebase is organized into several logical components, each implemented in dedicated source files.

| Component | Files | Description |
|-----------|-------|-------------|
| **Core Vector Types** | `vector.c`, `vector.h`<br/>`halfvec.c`, `halfvec.h`<br/>`sparsevec.c`, `sparsevec.h`<br/>`bit.c` | Type definitions, I/O functions, and basic operations |
| **Distance Functions** | `vector.c` (L2, IP, cosine, L1)<br/>`halfvec.c` (L2, IP, cosine, L1)<br/>`sparsevec.c` (L2, IP, cosine, L1)<br/>`bit.c` (Hamming, Jaccard) | Distance calculation implementations with SIMD optimizations |
| **HNSW Index** | `hnsw.c`, `hnsw.h`<br/>`hnswbuild.c`<br/>`hnswinsert.c`<br/>`hnswscan.c`<br/>`hnswutils.c`<br/>`hnswvacuum.c` | Hierarchical Navigable Small World index implementation |
| **IVFFlat Index** | `ivfflat.c`, `ivfflat.h`<br/>`ivfbuild.c`<br/>`ivfinsert.c`<br/>`ivfscan.c`<br/>`ivfutils.c`<br/>`ivfkmeans.c` | Inverted File with Flat Compression index implementation |
| **Common Infrastructure** | `ivfutils.c` (iterative scan)<br/>`hnsw.c` (pointer abstractions) | Shared utilities and abstractions |
| **SQL Interface** | `vector--*.sql` | SQL-level type, operator, and function definitions |

```mermaid
graph LR
    subgraph "Type Layer - src/"
        VECTOR_H["vector.h<br/>Vector struct"]
        HALFVEC_H["halfvec.h<br/>HalfVector struct<br/>CPU dispatch"]
        SPARSEVEC_H["sparsevec.h<br/>SparseVector struct"]
        BIT_H["bit.c<br/>Bit vector ops"]
        
        VECTOR_C["vector.c<br/>I/O functions<br/>Distance ops"]
        HALFVEC_C["halfvec.c<br/>I/O functions<br/>Distance ops"]
        SPARSEVEC_C["sparsevec.c<br/>I/O functions<br/>Distance ops"]
    end
    
    subgraph "HNSW Layer - src/"
        HNSW_H["hnsw.h<br/>HnswMetaPage<br/>HnswElementTuple"]
        HNSW_C["hnsw.c<br/>hnswhandler()"]
        HNSW_BUILD["hnswbuild.c<br/>hnswbuild()"]
        HNSW_INSERT["hnswinsert.c<br/>hnswinsert()"]
        HNSW_SCAN["hnswscan.c<br/>hnswgettuple()"]
        HNSW_VACUUM["hnswvacuum.c<br/>hnswvacuumcleanup()"]
    end
    
    subgraph "IVFFlat Layer - src/"
        IVF_H["ivfflat.h<br/>IvfflatMetaPage<br/>IvfflatList"]
        IVF_C["ivfflat.c<br/>ivfflathandler()"]
        IVF_BUILD["ivfbuild.c<br/>ivfflatbuild()"]
        IVF_INSERT["ivfinsert.c<br/>ivfflatinsert()"]
        IVF_SCAN["ivfscan.c<br/>ivfflatgetbitmap()"]
        IVF_KMEANS["ivfkmeans.c<br/>IvfflatKmeans()"]
    end
    
    VECTOR_H --> VECTOR_C
    HALFVEC_H --> HALFVEC_C
    SPARSEVEC_H --> SPARSEVEC_C
    
    VECTOR_C --> HNSW_C
    HALFVEC_C --> HNSW_C
    SPARSEVEC_C --> HNSW_C
    BIT_H --> HNSW_C
    
    VECTOR_C --> IVF_C
    HALFVEC_C --> IVF_C
    BIT_H --> IVF_C
    
    HNSW_H --> HNSW_C
    HNSW_C --> HNSW_BUILD
    HNSW_C --> HNSW_INSERT
    HNSW_C --> HNSW_SCAN
    HNSW_C --> HNSW_VACUUM
    
    IVF_H --> IVF_C
    IVF_C --> IVF_BUILD
    IVF_C --> IVF_INSERT
    IVF_C --> IVF_SCAN
    IVF_BUILD --> IVF_KMEANS
```

**Sources:** File organization patterns from provided diagrams

## Extension Initialization

pgvector follows PostgreSQL's standard extension initialization pattern. When the extension is loaded, PostgreSQL calls the `_PG_init()` function, which performs any necessary initialization.

The extension registers its components through SQL scripts that are executed when `CREATE EXTENSION vector` is run. These scripts define:

1. **Types**: `vector`, `halfvec`, `sparsevec`, `bit` with their input/output functions
2. **Operators**: Distance operators (`<->`, `<#>`, `<=>`, etc.)
3. **Operator Classes**: Bindings between operators and index methods
4. **Functions**: Distance functions, utility functions, and index handler functions
5. **Access Methods**: `hnsw` and `ivfflat` index access methods

```mermaid
sequenceDiagram
    participant User
    participant PG as "PostgreSQL"
    participant SQL as "vector.sql"
    participant C as "vector.so"
    
    User->>PG: CREATE EXTENSION vector
    PG->>SQL: Execute vector--0.8.0.sql
    SQL->>PG: CREATE TYPE vector
    PG->>C: Register vector_in(), vector_out()
    SQL->>PG: CREATE OPERATOR <-> FOR TYPE vector
    PG->>C: Register l2_distance()
    SQL->>PG: CREATE OPERATOR CLASS vector_l2_ops
    SQL->>PG: CREATE ACCESS METHOD hnsw
    PG->>C: Register hnswhandler()
    SQL->>PG: CREATE OPERATOR CLASS vector_l2_ops FOR hnsw
    PG-->>User: Extension created
```

**Sources:** Extension initialization pattern from PostgreSQL extension architecture

## Vector Type Architecture

All vector types in pgvector use PostgreSQL's varlena (variable-length) storage format, which allows efficient storage of variable-sized data with automatic TOAST (The Oversized-Attribute Storage Technique) support.

### Vector Type Memory Layout

Each vector type follows a similar memory layout pattern:

**Vector (float32) - 4 bytes per dimension:**
```mermaid
graph LR
    V["Vector"] --> VL["vl_len_<br/>int32<br/>4 bytes"]
    V --> DIM["dim<br/>int16<br/>2 bytes"]
    V --> UNUSED["unused<br/>int16<br/>2 bytes"]
    V --> DATA["x[]<br/>float<br/>4×dim bytes"]
```

**HalfVector (float16) - 2 bytes per dimension:**
```mermaid
graph LR
    H["HalfVector"] --> VL["vl_len_<br/>int32<br/>4 bytes"]
    H --> DIM["dim<br/>int16<br/>2 bytes"]
    H --> UNUSED["unused<br/>int16<br/>2 bytes"]
    H --> DATA["x[]<br/>half<br/>2×dim bytes"]
```

**SparseVector - 8 bytes per non-zero:**
```mermaid
graph LR
    S["SparseVector"] --> VL["vl_len_<br/>int32<br/>4 bytes"]
    S --> DIM["dim<br/>int32<br/>4 bytes"]
    S --> NNZ["nnz<br/>int32<br/>4 bytes"]
    S --> UNUSED["unused<br/>int32<br/>4 bytes"]
    S --> IDX["indices[]<br/>int32<br/>4×nnz bytes"]
    S --> VAL["values[]<br/>float<br/>4×nnz bytes"]
```

**Sources:**
- [src/vector.h:11-17]()
- [src/halfvec.h:60-66]()
- [src/sparsevec.h:15-22]()

### Type System Implementation Details

The vector types implement several key functions required by PostgreSQL's type system:

| Function Category | Purpose | Examples |
|------------------|---------|----------|
| **Input/Output** | Text format conversion | `vector_in()`, `vector_out()` |
| **Binary I/O** | Binary protocol support | `vector_recv()`, `vector_send()` |
| **Type Casting** | Conversions between types | `vector_to_halfvec()`, `halfvec_to_vector()` |
| **Comparison** | Equality and ordering | `vector_eq()`, `vector_cmp()` |
| **Validation** | Dimension and value checks | Called during input |

Each type also defines macros for size calculation and datum conversion:

**Vector type macros:**
- `VECTOR_SIZE(_dim)`: Calculates total size for given dimensions
- `DatumGetVector(x)`: Extracts Vector from PostgreSQL Datum
- `PG_GETARG_VECTOR_P(x)`: Gets function argument as Vector pointer

**Sources:**
- [src/vector.h:6-9]()
- [src/halfvec.h:55-58]()
- [src/sparsevec.h:26-36]()

## CPU Optimization Architecture

pgvector implements a sophisticated CPU feature detection and dispatch mechanism to utilize SIMD instructions and specialized hardware support where available.

### Dispatch Mechanism

The halfvec type includes conditional compilation and runtime dispatch to utilize hardware acceleration:

```mermaid
graph TB
    COMPILE["Compile Time<br/>Detection"]
    
    COMPILE --> F16C_CHECK{"__F16C__<br/>defined?"}
    COMPILE --> FLT16_CHECK{"__FLT16_MAX__<br/>defined?"}
    
    F16C_CHECK -->|Yes| F16C["F16C_SUPPORT<br/>Hardware float16<br/>conversion"]
    
    FLT16_CHECK -->|Yes| FLT16["FLT16_SUPPORT<br/>_Float16 type<br/>support"]
    
    F16C_CHECK -->|No| CHECK_DISPATCH
    FLT16_CHECK -->|No| CHECK_DISPATCH
    
    CHECK_DISPATCH{"Dispatch<br/>available?"}
    
    CHECK_DISPATCH -->|x86-64 + GCC 9+| USE_DISPATCH["USE_DISPATCH<br/>HALFVEC_DISPATCH"]
    CHECK_DISPATCH -->|x86-64 + Clang 7+| USE_DISPATCH
    CHECK_DISPATCH -->|Windows + MSVC| USE_DISPATCH
    
    USE_DISPATCH --> TARGET_CLONES{"glibc +<br/>target_clones?"}
    USE_DISPATCH --> CPUID{"CPUID<br/>detection?"}
    
    TARGET_CLONES -->|Yes| CLONES["USE_TARGET_CLONES<br/>Multi-version functions"]
    CPUID -->|Yes| DISPATCH_RUNTIME["USE__GET_CPUID<br/>Runtime detection"]
    
    CHECK_DISPATCH -->|Fallback| UINT16["uint16 fallback<br/>Software emulation"]
```

The dispatch mechanism supports three strategies:

1. **F16C Intrinsics**: Hardware float16 conversion (best performance on x86-64)
2. **Native _Float16**: Compiler native float16 support
3. **Software Fallback**: uint16 storage with conversion routines

**Sources:**
- [src/halfvec.h:8-51]()

### Compiler Optimization Flags

The build system detects CPU architecture and enables appropriate optimizations:

| Architecture | Optimizations | Description |
|-------------|---------------|-------------|
| **x86-64** | `-march=native`, `-mfma`, `-mf16c`, `-mavx2` | SIMD vectorization, FMA, F16C |
| **ARM64** | Default compiler flags | Compiler auto-vectorization |
| **PowerPC** | Default compiler flags | Compiler auto-vectorization |
| **RISC-V** | Default compiler flags | Compiler auto-vectorization |

All builds use `-ftree-vectorize` to enable auto-vectorization of distance calculations.

**Sources:** Build system configuration from provided diagrams

## Index Access Method Architecture

pgvector implements two index access methods (HNSW and IVFFlat) using PostgreSQL's `IndexAmRoutine` interface. Each index provides a handler function that returns a populated `IndexAmRoutine` structure.

```mermaid
graph TB
    subgraph "PostgreSQL Index Manager"
        IDXMGR["Index Manager"]
        AMROUTINE["IndexAmRoutine<br/>struct"]
    end
    
    subgraph "HNSW Index Implementation"
        HNSW_HANDLER["hnswhandler()<br/>src/hnsw.c"]
        HNSW_ROUTINE["IndexAmRoutine<br/>instance"]
        
        HNSW_BUILD["ambuild:<br/>hnswbuild()"]
        HNSW_INSERT["aminsert:<br/>hnswinsert()"]
        HNSW_SCAN_BEGIN["ambeginscan:<br/>hnswbeginscan()"]
        HNSW_GETTUPLE["amgettuple:<br/>hnswgettuple()"]
        HNSW_RESCAN["amrescan:<br/>hnswrescan()"]
        HNSW_END["amendscan:<br/>hnswendscan()"]
        HNSW_COST["amcostestimate:<br/>hnswcostestimate()"]
        HNSW_VACUUM["ambulkdelete:<br/>hnswbulkdelete()<br/>amvacuumcleanup:<br/>hnswvacuumcleanup()"]
    end
    
    subgraph "IVFFlat Index Implementation"
        IVF_HANDLER["ivfflathandler()<br/>src/ivfflat.c"]
        IVF_ROUTINE["IndexAmRoutine<br/>instance"]
        
        IVF_BUILD["ambuild:<br/>ivfflatbuild()"]
        IVF_INSERT["aminsert:<br/>ivfflatinsert()"]
        IVF_SCAN_BEGIN["ambeginscan:<br/>ivfflatbeginscan()"]
        IVF_GETBITMAP["amgetbitmap:<br/>ivfflatgetbitmap()"]
        IVF_RESCAN["amrescan:<br/>ivfflatrescan()"]
        IVF_END["amendscan:<br/>ivfflatendscan()"]
        IVF_COST["amcostestimate:<br/>ivfflatcostestimate()"]
        IVF_PARALLEL["amestimate:<br/>ivfflatbuildcallback()<br/>amestimateparallelscan:<br/>ParallelTableScanEstimate()"]
    end
    
    IDXMGR --> HNSW_HANDLER
    IDXMGR --> IVF_HANDLER
    
    HNSW_HANDLER --> HNSW_ROUTINE
    IVF_HANDLER --> IVF_ROUTINE
    
    HNSW_ROUTINE --> HNSW_BUILD
    HNSW_ROUTINE --> HNSW_INSERT
    HNSW_ROUTINE --> HNSW_SCAN_BEGIN
    HNSW_ROUTINE --> HNSW_GETTUPLE
    HNSW_ROUTINE --> HNSW_RESCAN
    HNSW_ROUTINE --> HNSW_END
    HNSW_ROUTINE --> HNSW_COST
    HNSW_ROUTINE --> HNSW_VACUUM
    
    IVF_ROUTINE --> IVF_BUILD
    IVF_ROUTINE --> IVF_INSERT
    IVF_ROUTINE --> IVF_SCAN_BEGIN
    IVF_ROUTINE --> IVF_GETBITMAP
    IVF_ROUTINE --> IVF_RESCAN
    IVF_ROUTINE --> IVF_END
    IVF_ROUTINE --> IVF_COST
    IVF_ROUTINE --> IVF_PARALLEL
```

**Sources:** Index access method pattern from PostgreSQL documentation and provided diagrams

### Index Metadata Pages

Both index types store metadata in a special "metapage" at block 0:

**HNSW Metapage Structure:**
- Magic number for validation
- Index parameters (`m`, `efConstruction`)
- Entry point location (block, offset)
- Insert metadata (current block)

**IVFFlat Metapage Structure:**
- Magic number for validation
- Version information
- Dimensions
- Number of lists
- List metadata (start page, insert page, center vectors)

**Sources:** Metadata structure from provided diagrams

## Distance Function Architecture

Distance functions are implemented as C functions that are callable from SQL through PostgreSQL's function manager. The functions follow a consistent pattern:

```mermaid
graph LR
    subgraph "SQL Layer"
        SQL_OP["SQL Operator<br/>&lt;-&gt; L2<br/>&lt;#&gt; Inner Product<br/>&lt;=&gt; Cosine"]
    end
    
    subgraph "Operator Class Binding"
        OPCLASS["Operator Class<br/>vector_l2_ops<br/>vector_ip_ops<br/>vector_cosine_ops"]
    end
    
    subgraph "C Function Implementation"
        FUNC["Distance Functions<br/>l2_distance(PG_FUNCTION_ARGS)<br/>inner_product(PG_FUNCTION_ARGS)<br/>cosine_distance(PG_FUNCTION_ARGS)"]
        
        EXTRACT["Extract Arguments<br/>PG_GETARG_VECTOR_P(0)<br/>PG_GETARG_VECTOR_P(1)"]
        
        VALIDATE["Validate<br/>CheckExpectedDim()"]
        
        COMPUTE["Compute Distance<br/>SIMD optimized<br/>Auto-vectorized loops"]
        
        RETURN["Return Result<br/>PG_RETURN_FLOAT8()"]
    end
    
    SQL_OP --> OPCLASS
    OPCLASS --> FUNC
    FUNC --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE --> COMPUTE
    COMPUTE --> RETURN
```

Distance functions implement optimizations including:

1. **SIMD Auto-vectorization**: Compiler vectorizes loops with `-ftree-vectorize`
2. **FMA Instructions**: Fused multiply-add for dot products
3. **Cache-friendly Access**: Sequential memory access patterns
4. **Inline Functions**: Small functions inlined for performance

**Sources:** Distance function patterns from provided diagrams

## Memory Management

pgvector uses PostgreSQL's memory management system, which provides automatic cleanup and prevents memory leaks.

### Memory Contexts

All allocations use PostgreSQL memory contexts:

- **Per-tuple context**: Short-lived allocations during tuple processing
- **Per-query context**: Allocations that persist for a query
- **Index build context**: Large allocations during index building (within `maintenance_work_mem`)
- **Scan context**: Allocations during index scans (within `work_mem`)

### TOAST Storage

Vector types use TOAST for large values:

- **Storage Strategy**: `EXTERNAL` for vector, halfvec, sparsevec (no compression)
- **Storage Strategy**: `PLAIN` for bit (stored inline)
- **Automatic Detoasting**: `PG_DETOAST_DATUM()` macros handle TOAST transparently

```mermaid
graph TB
    INSERT["INSERT INTO table<br/>VALUES (vector)"]
    
    CHECK{"Size ><br/>TOAST threshold?"}
    
    INLINE["Store inline<br/>in tuple"]
    
    TOAST["Store in<br/>TOAST table"]
    
    SELECT["SELECT vector<br/>FROM table"]
    
    DETOAST["Automatic<br/>detoasting"]
    
    RESULT["Full vector<br/>data"]
    
    INSERT --> CHECK
    CHECK -->|Small| INLINE
    CHECK -->|Large| TOAST
    
    INLINE --> SELECT
    TOAST --> SELECT
    
    SELECT --> DETOAST
    DETOAST --> RESULT
```

**Sources:** TOAST configuration from provided diagrams

## Write-Ahead Logging (WAL)

Both index types use PostgreSQL's Generic WAL interface for crash recovery:

1. **Begin Generic WAL**: `GenericXLogStart(index_relation)`
2. **Register Pages**: `GenericXLogRegisterBuffer()` for each modified page
3. **Modify Pages**: Make changes to registered buffers
4. **Finish Generic WAL**: `GenericXLogFinish()` - atomic commit

This ensures that index modifications are recoverable after crashes and properly replicated to standby servers.

```mermaid
sequenceDiagram
    participant Txn as "Transaction"
    participant Index as "Index Build/Insert"
    participant GenWAL as "Generic WAL"
    participant Buffer as "Buffer Manager"
    participant WAL as "WAL Writer"
    
    Txn->>Index: Insert tuple
    Index->>GenWAL: GenericXLogStart()
    Index->>GenWAL: GenericXLogRegisterBuffer(buffer1)
    Index->>GenWAL: GenericXLogRegisterBuffer(buffer2)
    Index->>Buffer: Modify buffers
    Index->>GenWAL: GenericXLogFinish()
    GenWAL->>WAL: Write WAL record
    WAL-->>Index: Acknowledged
    Index-->>Txn: Complete
```

**Sources:** WAL integration from provided diagrams

## Summary

pgvector's internal architecture demonstrates careful integration with PostgreSQL's extension system while implementing sophisticated algorithms for vector similarity search. Key architectural decisions include:

1. **Standard Extension Pattern**: Follows PostgreSQL conventions for types, operators, and access methods
2. **Varlena Storage**: Leverages PostgreSQL's variable-length storage with automatic TOAST support
3. **CPU Optimization**: Multi-level dispatch mechanism for SIMD and hardware acceleration
4. **Memory Management**: Uses PostgreSQL memory contexts for automatic cleanup
5. **Crash Recovery**: Generic WAL ensures index durability and recoverability
6. **Modular Design**: Clear separation between types, distance functions, and index implementations

This architecture enables pgvector to provide high-performance vector operations while maintaining full ACID compliance and integration with PostgreSQL's query planner and optimizer.

---

# Page: Data Structure Layout

# Data Structure Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/halfvec.h](src/halfvec.h)
- [src/hnsw.h](src/hnsw.h)
- [src/hnswbuild.c](src/hnswbuild.c)
- [src/hnswinsert.c](src/hnswinsert.c)
- [src/hnswutils.c](src/hnswutils.c)
- [src/hnswvacuum.c](src/hnswvacuum.c)
- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)
- [src/ivfvacuum.c](src/ivfvacuum.c)
- [src/sparsevec.h](src/sparsevec.h)
- [src/vector.h](src/vector.h)

</details>



This page documents the precise memory and disk layouts of all data structures used in pgvector. Understanding these layouts is essential for working with the internal implementation, debugging, or contributing to the codebase.

**Scope:** This page covers the byte-level structure of vector types and index data structures. For information about how these structures are used during indexing operations, see [Index Methods](#5). For information about the type system implementation, see [Type System Implementation](#9.4).

## Vector Type Layouts

pgvector supports four vector data types, each with a specific memory layout optimized for different use cases. All vector types follow PostgreSQL's varlena convention with a 4-byte header.

### vector Type

The `vector` type stores single-precision floating-point vectors. It is the standard representation for dense vectors.

```mermaid
graph LR
    subgraph Vector["Vector Structure (vector.h)"]
        VL["vl_len_<br/>int32<br/>4 bytes"]
        DIM["dim<br/>int16<br/>2 bytes"]
        UNUSED1["unused<br/>int16<br/>2 bytes"]
        X["x[0]<br/>float<br/>4 bytes"]
        X1["x[1]<br/>float<br/>4 bytes"]
        XDOTS["..."]
        XN["x[dim-1]<br/>float<br/>4 bytes"]
    end
    
    VL --> DIM
    DIM --> UNUSED1
    UNUSED1 --> X
    X --> X1
    X1 --> XDOTS
    XDOTS --> XN
```

**Layout Details:**
- **Total Size:** `VECTOR_SIZE(dim)` = `offsetof(Vector, x) + sizeof(float) * dim`
- **Storage:** 4 bytes per dimension plus 8-byte header
- **Maximum Dimensions:** 16,000 (defined as `VECTOR_MAX_DIM`)
- **Alignment:** Structure is naturally aligned; TOAST storage used for large vectors

The `Vector` struct is defined at [src/vector.h:11-17]() with size macro at [src/vector.h:6]().

Sources: [src/vector.h:1-31]()

### halfvec Type

The `halfvec` type uses half-precision (16-bit) floating-point values, reducing memory usage by 50% compared to `vector`.

```mermaid
graph LR
    subgraph HalfVector["HalfVector Structure (halfvec.h)"]
        HVL["vl_len_<br/>int32<br/>4 bytes"]
        HDIM["dim<br/>int16<br/>2 bytes"]
        HUNUSED["unused<br/>int16<br/>2 bytes"]
        HX["x[0]<br/>half<br/>2 bytes"]
        HX1["x[1]<br/>half<br/>2 bytes"]
        HXDOTS["..."]
        HXN["x[dim-1]<br/>half<br/>2 bytes"]
    end
    
    HVL --> HDIM
    HDIM --> HUNUSED
    HUNUSED --> HX
    HX --> HX1
    HX1 --> HXDOTS
    HXDOTS --> HXN
```

**Layout Details:**
- **Total Size:** `HALFVEC_SIZE(dim)` = `offsetof(HalfVector, x) + sizeof(half) * dim`
- **Storage:** 2 bytes per dimension plus 8-byte header
- **Maximum Dimensions:** 16,000 (defined as `HALFVEC_MAX_DIM`)
- **Half Type:** Uses `_Float16` when available (FLT16_SUPPORT) or `uint16` fallback
- **CPU Optimization:** Hardware F16C support detected and used when available

The `half` type is conditionally defined at [src/halfvec.h:45-50]() based on CPU capabilities. The struct is at [src/halfvec.h:60-66]().

Sources: [src/halfvec.h:1-71]()

### sparsevec Type

The `sparsevec` type stores sparse vectors using compressed sparse row (CSR) format, storing only non-zero elements.

```mermaid
graph TB
    subgraph SparseVector["SparseVector Structure (sparsevec.h)"]
        SVL["vl_len_ (int32, 4 bytes)"]
        SDIM["dim (int32, 4 bytes)"]
        SNNZ["nnz (int32, 4 bytes)"]
        SUNUSED["unused (int32, 4 bytes)"]
        SIDX["indices array<br/>int32[nnz]<br/>4*nnz bytes"]
        SVAL["values array<br/>float[nnz]<br/>4*nnz bytes"]
    end
    
    SVL --> SDIM
    SDIM --> SNNZ
    SNNZ --> SUNUSED
    SUNUSED --> SIDX
    SIDX --> SVAL
```

**Layout Details:**
- **Total Size:** `SPARSEVEC_SIZE(nnz)` = `offsetof(SparseVector, indices) + nnz * sizeof(int32) + nnz * sizeof(float)`
- **Storage:** 8 bytes per non-zero element (4 for index, 4 for value) plus 16-byte header
- **Maximum Dimensions:** 1,000,000,000 (defined as `SPARSEVEC_MAX_DIM`)
- **Maximum Non-Zero:** 16,000 for HNSW indexes, general max is `SPARSEVEC_MAX_NNZ`
- **Index Format:** 0-based, always sorted in ascending order
- **Values Location:** Accessed via `SPARSEVEC_VALUES()` macro, comes after indices array

The struct is defined at [src/sparsevec.h:15-22]() with helper macros at [src/sparsevec.h:26-36]().

Sources: [src/sparsevec.h:1-41]()

### bit Type

The `bit` type represents binary vectors for Hamming and Jaccard distance calculations. It uses PostgreSQL's native `varbit` type.

```mermaid
graph LR
    subgraph VarBit["VarBit Structure (PostgreSQL Native)"]
        BVL["vl_len_<br/>int32<br/>4 bytes"]
        BLEN["bitlen<br/>int32<br/>4 bytes"]
        BBITS["bits<br/>packed bytes<br/>⌈dim/8⌉ bytes"]
    end
    
    BVL --> BLEN
    BLEN --> BBITS
```

**Layout Details:**
- **Total Size:** `VARBITTOTALLEN(dim)` = header + `⌈dim/8⌉` bytes
- **Storage:** 1 bit per dimension, packed into bytes
- **Maximum Dimensions:** 32,000 for HNSW indexes (HNSW_MAX_DIM * 32)
- **Bit Packing:** MSB first within each byte
- **Creation:** Typically generated via `binary_quantize()` function from dense vectors

Sources: Referenced in [src/hnsw.h:21](), [src/ivfflat.h:32](), used in [src/ivfutils.c:285-298]()

## HNSW Index Structures

HNSW (Hierarchical Navigable Small World) indexes use a multi-layer graph structure with distinct in-memory and on-disk representations.

### HNSW In-Memory Structures

During index build, the graph is held in memory using pointer-based structures. In parallel builds, these use relative pointers from a shared memory base.

```mermaid
graph TB
    subgraph HnswElementData["HnswElementData (in-memory element)"]
        NEXT["next: HnswElementPtr"]
        HEAPTIDS["heaptids[10]: ItemPointerData<br/>60 bytes"]
        HTLEN["heaptidsLength: uint8"]
        LEVEL["level: uint8"]
        DELETED["deleted: uint8"]
        VERSION["version: uint8"]
        HASH["hash: uint32"]
        NEIGHBORS["neighbors: HnswNeighborsPtr"]
        BLKNO["blkno: BlockNumber"]
        OFFNO["offno: OffsetNumber"]
        NOFFNO["neighborOffno: OffsetNumber"]
        NPAGE["neighborPage: BlockNumber"]
        VALUE["value: DatumPtr"]
        LOCK["lock: LWLock"]
    end
```

**HnswElementData Details:**
- **Purpose:** Represents a single vector in the HNSW graph during build
- **Heap TIDs:** Stores up to 10 heap tuple pointers (HNSW_HEAPTIDS) for duplicate handling
- **Level:** The highest layer this element participates in
- **Neighbors:** Pointer to array of neighbor array pointers (one per layer)
- **Version:** Incremented on updates for optimistic concurrency
- **Lock:** Per-element LWLock for parallel builds

The struct is defined at [src/hnsw.h:144-160]().

```mermaid
graph TB
    subgraph HnswNeighborArray["HnswNeighborArray"]
        LEN["length: int"]
        CLOSER["closerSet: bool"]
        ITEMS["items[]: HnswCandidate<br/>array size depends on layer"]
    end
    
    subgraph HnswCandidate["HnswCandidate"]
        ELEM["element: HnswElementPtr"]
        DIST["distance: float"]
        CLO["closer: bool"]
    end
```

**HnswNeighborArray Details:**
- **Size:** `HNSW_NEIGHBOR_ARRAY_SIZE(lm)` = `offsetof(HnswNeighborArray, items) + sizeof(HnswCandidate) * lm`
- **Layer M:** Number of connections varies by layer: 2M for layer 0, M for higher layers
- **CloserSet:** Cache flag for neighbor selection optimization

Sources: [src/hnsw.h:164-176](), [src/hnsw.h:72](), [src/hnswutils.c:204-212]()

### HNSW Pointer Abstraction

HNSW uses a pointer abstraction that works with both absolute pointers (non-parallel builds) and relative pointers (parallel builds).

```mermaid
graph LR
    subgraph PointerTypes["HnswElementPtr Union"]
        PTR["ptr: HnswElement*<br/>(non-parallel)"]
        RELPTR["relptr: HnswElementRelptr<br/>(parallel, offset-based)"]
    end
    
    subgraph Macros["Access Macros"]
        ACCESS["HnswPtrAccess(base, hp)<br/>Returns pointer"]
        STORE["HnswPtrStore(base, hp, value)<br/>Stores pointer"]
        ISNULL["HnswPtrIsNull(base, hp)<br/>Checks null"]
        EQUAL["HnswPtrEqual(base, hp1, hp2)<br/>Compares"]
    end
```

**Pointer Abstraction Details:**
- **Base Pointer:** NULL for non-parallel (absolute pointers), hnswarea for parallel (relative)
- **Implementation:** Uses relptr_declare macro to create union types
- **Types Declared:** HnswElementPtr, HnswNeighborArrayPtr, HnswNeighborsPtr, DatumPtr

The macros are defined at [src/hnsw.h:107-114]() with type declarations at [src/hnsw.h:133-142]().

Sources: [src/hnsw.h:102-142]()

### HNSW On-Disk Structures

When flushed to disk, the HNSW graph uses a different representation optimized for storage.

#### HNSW Meta Page

```mermaid
graph TB
    subgraph HnswMetaPageData["HnswMetaPageData (page 0)"]
        MAGIC["magicNumber: uint32<br/>0xA953A953"]
        VER["version: uint32<br/>1"]
        DIM["dimensions: uint32"]
        M["m: uint16"]
        EFC["efConstruction: uint16"]
        EBLK["entryBlkno: BlockNumber"]
        EOFF["entryOffno: OffsetNumber"]
        ELVL["entryLevel: int16"]
        INS["insertPage: BlockNumber"]
    end
```

**Meta Page Details:**
- **Location:** Always at block 0 (HNSW_METAPAGE_BLKNO)
- **Magic Number:** 0xA953A953 for validation (HNSW_MAGIC_NUMBER)
- **Entry Point:** Block and offset of the graph's entry point element
- **Insert Page:** Hint for where to insert new tuples

Defined at [src/hnsw.h:310-321](), validated at [src/hnswutils.c:310]().

Sources: [src/hnsw.h:310-321](), [src/hnswutils.c:296-328]()

#### HNSW Element Tuple

```mermaid
graph TB
    subgraph HnswElementTuple["HnswElementTupleData (on-disk element)"]
        TYPE["type: uint8<br/>value=1"]
        TLEVEL["level: uint8"]
        TDEL["deleted: uint8"]
        TVER["version: uint8"]
        THEAPS["heaptids[10]: ItemPointerData<br/>60 bytes"]
        NTID["neighbortid: ItemPointerData<br/>6 bytes"]
        TUNUS["unused: uint16"]
        DATA["data: Vector<br/>variable size"]
    end
```

**Element Tuple Details:**
- **Type Field:** Always HNSW_ELEMENT_TUPLE_TYPE (1) to distinguish from neighbor tuples
- **Size:** `HNSW_ELEMENT_TUPLE_SIZE(size)` = `MAXALIGN(offsetof(HnswElementTupleData, data) + size)`
- **Neighbor TID:** Points to the associated neighbor tuple (may be on different page)
- **Data:** Actual vector data (vector, halfvec, sparsevec, or bit type)
- **Maximum Size:** Must fit in HNSW_MAX_SIZE (page size minus overhead)

Defined at [src/hnsw.h:334-344](), size macro at [src/hnsw.h:69]().

Sources: [src/hnsw.h:334-344](), [src/hnswutils.c:430-450]()

#### HNSW Neighbor Tuple

```mermaid
graph TB
    subgraph HnswNeighborTuple["HnswNeighborTupleData (on-disk neighbors)"]
        NTYPE["type: uint8<br/>value=2"]
        NVER["version: uint8"]
        CNT["count: uint16"]
        TIDS["indextids[]: ItemPointerData<br/>6 * count bytes"]
    end
```

**Neighbor Tuple Details:**
- **Type Field:** Always HNSW_NEIGHBOR_TUPLE_TYPE (2)
- **Size:** `HNSW_NEIGHBOR_TUPLE_SIZE(level, m)` = `MAXALIGN(offsetof(HnswNeighborTupleData, indextids) + (level + 2) * m * sizeof(ItemPointerData))`
- **Count:** Total number of neighbor slots = (level + 2) * m
- **Organization:** Neighbors stored from highest layer to layer 0
- **Layer Layout:** For each layer, stores M neighbors (2M for layer 0)

Defined at [src/hnsw.h:348-354](), size macro at [src/hnsw.h:70]().

Sources: [src/hnsw.h:348-354](), [src/hnswutils.c:453-485]()

### HNSW Page Layout

```mermaid
graph TB
    subgraph Page["HNSW Page (8KB typical)"]
        HEADER["PageHeaderData<br/>(PostgreSQL standard)"]
        ITEMS["Item Array<br/>(element & neighbor tuples)"]
        FREE["Free Space"]
        OPAQUE["HnswPageOpaqueData"]
    end
    
    subgraph HnswPageOpaqueData["HnswPageOpaqueData"]
        NEXTBLK["nextblkno: BlockNumber"]
        UNUSED["unused: uint16"]
        PAGEID["page_id: uint16<br/>value=0xFF90"]
    end
    
    HEADER --> ITEMS
    ITEMS --> FREE
    FREE --> OPAQUE
```

**Page Organization:**
- **Page ID:** 0xFF90 (HNSW_PAGE_ID) for HNSW index identification
- **Next Block:** Forms linked list of pages for sequential scans
- **Tuple Placement:** Element and neighbor tuples kept on same page when possible
- **Item IDs:** Standard PostgreSQL line pointers in page header

Sources: [src/hnsw.h:325-332](), [src/hnswbuild.c:117-140]()

## IVFFlat Index Structures

IVFFlat (Inverted File Flat) indexes use k-means clustering to partition vectors into lists.

### IVFFlat In-Memory Structures

During index build, IVFFlat uses array-based structures for efficient access.

```mermaid
graph TB
    subgraph VectorArrayData["VectorArrayData (in-memory)"]
        VLEN["length: int<br/>current count"]
        VMAX["maxlen: int<br/>capacity"]
        VDIM["dim: int<br/>dimensions"]
        VITEM["itemsize: Size<br/>bytes per item"]
        VITEMS["items: char*<br/>pointer to array"]
    end
```

**VectorArray Details:**
- **Purpose:** Holds samples during k-means and centers after clustering
- **Size Calculation:** `VECTOR_ARRAY_SIZE(length, size)` = `sizeof(VectorArrayData) + length * MAXALIGN(size)`
- **Item Access:** `VectorArrayGet(arr, offset)` returns pointer to item at offset
- **Alignment:** Items are MAXALIGN'd to prevent undefined behavior
- **Allocation:** Uses MCXT_ALLOC_HUGE flag for large arrays

Defined at [src/ivfflat.h:102-109]() with macros at [src/ivfflat.h:297-311]().

Sources: [src/ivfflat.h:102-111](), [src/ivfutils.c:21-35]()

### IVFFlat On-Disk Structures

#### IVFFlat Meta Page

```mermaid
graph TB
    subgraph IvfflatMetaPageData["IvfflatMetaPageData (page 0)"]
        IMAGIC["magicNumber: uint32<br/>0x14FF1A7"]
        IVER["version: uint32<br/>1"]
        IDIM["dimensions: uint16"]
        ILISTS["lists: uint16"]
    end
```

**Meta Page Details:**
- **Location:** Always at block 0 (IVFFLAT_METAPAGE_BLKNO)
- **Magic Number:** 0x14FF1A7 for validation (IVFFLAT_MAGIC_NUMBER)
- **Dimensions:** Number of dimensions in indexed vectors
- **Lists:** Number of clusters/inverted lists

Defined at [src/ivfflat.h:230-236](), validated at [src/ivfutils.c:179]().

Sources: [src/ivfflat.h:230-236](), [src/ivfutils.c:167-189]()

#### IVFFlat List Data

```mermaid
graph TB
    subgraph IvfflatListData["IvfflatListData (cluster center)"]
        START["startPage: BlockNumber"]
        INSERT["insertPage: BlockNumber"]
        CENTER["center: Vector<br/>variable size"]
    end
```

**List Data Details:**
- **Location:** Stored on list pages starting at block 1 (IVFFLAT_HEAD_BLKNO)
- **Size:** `IVFFLAT_LIST_SIZE(size)` = `offsetof(IvfflatListData, center) + size`
- **Start Page:** First page of tuples in this list
- **Insert Page:** Page where new tuples should be added
- **Center:** Cluster centroid as a vector (type matches indexed column)

Defined at [src/ivfflat.h:249-254](), size macro at [src/ivfflat.h:61]().

Sources: [src/ivfflat.h:249-254](), [src/ivfbuild.c:484-530]()

#### IVFFlat Page Layout

```mermaid
graph TB
    subgraph IvfPage["IVFFlat Page"]
        IHEADER["PageHeaderData"]
        IITEMS["Index Tuples<br/>(standard PostgreSQL format)"]
        IFREE["Free Space"]
        IOPAQUE["IvfflatPageOpaqueData"]
    end
    
    subgraph IvfflatPageOpaqueData["IvfflatPageOpaqueData"]
        INEXT["nextblkno: BlockNumber"]
        IUNUSED["unused: uint16"]
        IPAGEID["page_id: uint16<br/>value=0xFF84"]
    end
    
    IHEADER --> IITEMS
    IITEMS --> IFREE
    IFREE --> IOPAQUE
```

**Page Organization:**
- **Page ID:** 0xFF84 (IVFFLAT_PAGE_ID) for IVFFlat index identification
- **Tuple Format:** Standard PostgreSQL IndexTuple format
- **List Pages:** Multiple pages per list, linked via nextblkno
- **Entry Pages:** Store actual index tuples with heap TIDs

Sources: [src/ivfflat.h:240-247](), [src/ivfutils.c:106-112]()

## Storage and Alignment

### Size Constraints

| Structure | Maximum Size | Constraint |
|-----------|--------------|------------|
| Vector dimensions | 16,000 | `VECTOR_MAX_DIM` |
| Halfvec dimensions | 16,000 | `HALFVEC_MAX_DIM` |
| Sparsevec dimensions | 1,000,000,000 | `SPARSEVEC_MAX_DIM` |
| Sparsevec nnz (general) | 16,000 | `SPARSEVEC_MAX_NNZ` |
| Sparsevec nnz (HNSW) | 1,000 | `HNSW_MAX_NNZ` |
| Bit dimensions (HNSW) | 64,000 | `HNSW_MAX_DIM * 32` |
| Bit dimensions (IVFFlat) | 64,000 | `IVFFLAT_MAX_DIM * 32` |
| HNSW m parameter | 100 | `HNSW_MAX_M` |
| IVFFlat lists | 32,768 | `IVFFLAT_MAX_LISTS` |
| HNSW tuple | ~8KB | `HNSW_MAX_SIZE` |
| HNSW heap TIDs per element | 10 | `HNSW_HEAPTIDS` |

Sources: [src/vector.h:4](), [src/halfvec.h:53](), [src/sparsevec.h:4-5](), [src/hnsw.h:21-22](), [src/hnsw.h:43-44](), [src/hnsw.h:57](), [src/ivfflat.h:32](), [src/ivfflat.h:51-52](), [src/hnsw.h:66]()

### TOAST Storage

Large vectors automatically use PostgreSQL's TOAST (The Oversized-Attribute Storage Technique) mechanism:

- **Threshold:** Tuples exceeding page size use TOAST
- **Strategy:** EXTERNAL storage (no compression) for vector data
- **Access:** `PG_DETOAST_DATUM()` transparently handles TOAST pointers
- **Alignment:** All vector types use MAXALIGN for proper alignment

Sources: Referenced throughout via `PG_DETOAST_DATUM` calls, e.g., [src/hnswutils.c:410](), [src/ivfbuild.c:62]()

### Memory Contexts

pgvector uses PostgreSQL's memory context system for allocation management:

```mermaid
graph TB
    subgraph MemoryContexts["Memory Context Hierarchy"]
        CURRENT["CurrentMemoryContext"]
        GRAPH["graphCtx<br/>(GenerationContext)<br/>HNSW build"]
        TMP["tmpCtx<br/>(AllocSetContext)<br/>temporary allocations"]
        KMEANS["kmeansCtx<br/>(AllocSetContext)<br/>IVFFlat k-means"]
    end
    
    CURRENT --> GRAPH
    CURRENT --> TMP
    CURRENT --> KMEANS
```

**Context Usage:**
- **graphCtx:** Long-lived allocations during HNSW build, reset on flush
- **tmpCtx:** Short-lived per-tuple allocations, reset after each operation
- **kmeansCtx:** Temporary allocations during k-means clustering
- **Allocator Abstraction:** HnswAllocator struct provides function pointer for memory/shared memory

Sources: [src/hnswbuild.c:710-718](), [src/ivfbuild.c:383-385](), [src/ivfkmeans.c:99-101](), [src/hnsw.h:247-251]()

## Build State Structures

### HNSW Build State

```mermaid
graph TB
    subgraph HnswBuildState["HnswBuildState"]
        HEAP["heap: Relation"]
        INDEX["index: Relation"]
        INDEXINFO["indexInfo: IndexInfo*"]
        FORKNUM["forkNum: ForkNumber"]
        TYPEINFO["typeInfo: HnswTypeInfo*"]
        DIM["dimensions: int"]
        HM["m: int"]
        HEFCON["efConstruction: int"]
        INDTUP["indtuples: double"]
        RELTUP["reltuples: double"]
        SUPPORT["support: HnswSupport"]
        GRAPHDATA["graphData: HnswGraph"]
        GRAPH["graph: HnswGraph*"]
        ML["ml: double"]
        MAXLVL["maxLevel: int"]
        GCTX["graphCtx: MemoryContext"]
        TMPCTX["tmpCtx: MemoryContext"]
        ALLOC["allocator: HnswAllocator"]
        LEADER["hnswleader: HnswLeader*"]
        SHARED["hnswshared: HnswShared*"]
        AREA["hnswarea: char*"]
    end
```

**HnswBuildState Details:**
- **Graph Pointers:** graphData for non-parallel, hnswshared->graphData for parallel
- **Area Pointer:** NULL for non-parallel, shared memory base for parallel
- **ML Value:** 1/log(m) for probabilistic level assignment
- **Max Level:** Calculated to fit neighbor tuple on page

Defined at [src/hnsw.h:272-308]().

Sources: [src/hnsw.h:272-308](), [src/hnswbuild.c:664-723]()

### IVFFlat Build State

```mermaid
graph TB
    subgraph IvfflatBuildState["IvfflatBuildState"]
        IHEAP["heap: Relation"]
        IINDEX["index: Relation"]
        IINDEXINFO["indexInfo: IndexInfo*"]
        ITYPEINFO["typeInfo: IvfflatTypeInfo*"]
        ITUPDESC["tupdesc: TupleDesc"]
        IDIM["dimensions: int"]
        ILISTS["lists: int"]
        IINDTUP["indtuples: double"]
        IRELTUP["reltuples: double"]
        IPROC["procinfo: FmgrInfo*"]
        INORM["normprocinfo: FmgrInfo*"]
        IKNORM["kmeansnormprocinfo: FmgrInfo*"]
        ICOLL["collation: Oid"]
        SAMPLES["samples: VectorArray"]
        CENTERS["centers: VectorArray"]
        LISTINFO["listInfo: ListInfo*"]
        BS["bs: BlockSamplerData"]
        RSTATE["rstate: ReservoirStateData"]
        ROWSKIP["rowstoskip: int"]
        SORTSTATE["sortstate: Tuplesortstate*"]
        SORTDESC["sortdesc: TupleDesc"]
        SLOT["slot: TupleTableSlot*"]
        ITMPCTX["tmpCtx: MemoryContext"]
        ILEADER["ivfleader: IvfflatLeader*"]
    end
```

**IvfflatBuildState Details:**
- **Samples:** Reservoir sampled vectors for k-means
- **Centers:** Computed cluster centroids
- **Sort State:** Tuplesort for assigning tuples to lists
- **Proc Info:** Three distance procs - index distance, norm, and k-means distance

Defined at [src/ivfflat.h:179-228]().

Sources: [src/ivfflat.h:179-228](), [src/ivfbuild.c:329-394]()

## Summary of Key Structures

| Structure | File | Purpose | Size Formula |
|-----------|------|---------|--------------|
| Vector | vector.h | Dense float32 vectors | 8 + 4*dim |
| HalfVector | halfvec.h | Dense float16 vectors | 8 + 2*dim |
| SparseVector | sparsevec.h | Sparse vectors (CSR) | 16 + 8*nnz |
| VarBit | PostgreSQL | Binary vectors | 8 + ⌈dim/8⌉ |
| HnswElementData | hnsw.h | In-memory HNSW element | ~160 bytes + neighbors |
| HnswElementTupleData | hnsw.h | On-disk HNSW element | 72 + vector size |
| HnswNeighborTupleData | hnsw.h | On-disk HNSW neighbors | 4 + 6*(level+2)*m |
| HnswMetaPageData | hnsw.h | HNSW index metadata | 32 bytes |
| VectorArrayData | ivfflat.h | In-memory vector array | 24 + items size |
| IvfflatListData | ivfflat.h | IVFFlat cluster center | 8 + vector size |
| IvfflatMetaPageData | ivfflat.h | IVFFlat index metadata | 12 bytes |

Sources: All header files referenced in table

---

# Page: PostgreSQL Extension Integration

# PostgreSQL Extension Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/vector--0.6.2--0.7.0.sql](sql/vector--0.6.2--0.7.0.sql)
- [sql/vector.sql](sql/vector.sql)
- [src/hnsw.c](src/hnsw.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)

</details>



## Purpose and Scope

This document explains how pgvector integrates with PostgreSQL's extension framework and type system. It covers the mechanics of extension registration, initialization, and the connection between SQL-level objects (types, functions, operators) and C implementations.

For detailed information about the internal memory layout of types, see [Data Structure Layout](#9.1). For the index access method interface implementation, see [Index Access Method Interface](#9.3). For deeper type system implementation details, see [Type System Implementation](#9.4).

---

## Extension Metadata and Module Registration

### Module Magic Declaration

pgvector declares itself as a PostgreSQL extension using the `PG_MODULE_MAGIC` macro, which provides version compatibility information.

[src/vector.c:38-42]()

```c
#if PG_VERSION_NUM >= 180000
PG_MODULE_MAGIC_EXT(.name = "vector",.version = "0.8.1");
#else
PG_MODULE_MAGIC;
#endif
```

For PostgreSQL 18+, the extended form includes the extension name and version. This macro expands to a structure that PostgreSQL checks during shared library loading to ensure compatibility.

### Extension Control File

The extension is registered in the PostgreSQL system through a control file (`vector.control`) that specifies metadata such as:
- Extension name
- Default version
- Schema
- Module pathname
- Comment

### Extension SQL Script Structure

The extension is defined through SQL scripts that create database objects. The main script [sql/vector.sql]() defines all types, functions, operators, and operator classes. Upgrade scripts like [sql/vector--0.6.2--0.7.0.sql]() handle schema evolution between versions.

**Sources:** [src/vector.c:38-42](), [sql/vector.sql:1-2]()

---

## Module Initialization

### The _PG_init Hook

PostgreSQL calls the `_PG_init` function when loading the extension's shared library. This function initializes all subsystems.

```mermaid
graph LR
    START["PostgreSQL Server Startup<br/>or LOAD Command"]
    LOAD["dlopen() shared library<br/>vector.so / vector.dll"]
    MAGIC["Verify PG_MODULE_MAGIC"]
    INIT["Call _PG_init()"]
    BITVEC["BitvecInit()"]
    HALFVEC["HalfvecInit()"]
    HNSW["HnswInit()"]
    IVFFLAT["IvfflatInit()"]
    READY["Extension Ready"]
    
    START --> LOAD
    LOAD --> MAGIC
    MAGIC --> INIT
    INIT --> BITVEC
    INIT --> HALFVEC
    INIT --> HNSW
    INIT --> IVFFLAT
    BITVEC --> READY
    HALFVEC --> READY
    HNSW --> READY
    IVFFLAT --> READY
```

**Initialization Function Implementation**

[src/vector.c:47-55]()

The function initializes four subsystems:
- **BitvecInit()**: Binary vector support initialization
- **HalfvecInit()**: Half-precision vector support initialization  
- **HnswInit()**: HNSW index method configuration
- **IvfflatInit()**: IVFFlat index method configuration

Each init function typically registers custom GUC (Grand Unified Configuration) variables for the respective subsystem.

**Sources:** [src/vector.c:47-55]()

---

## Function Registration System

### Function Registration Mechanism

PostgreSQL extensions register C functions using the `PG_FUNCTION_INFO_V1` macro. This creates a function information structure that PostgreSQL uses to call the C function.

```mermaid
graph TB
    subgraph "SQL Layer"
        SQL_CREATE["CREATE FUNCTION<br/>vector_in(cstring, oid, integer)<br/>AS 'MODULE_PATHNAME'"]
        SQL_CALL["SELECT vector_in('[1,2,3]', 0, -1)"]
    end
    
    subgraph "Function Manager (fmgr)"
        LOOKUP["fmgr_info()<br/>Look up function"]
        INFO["pg_function_info_vector_in<br/>(generated by macro)"]
    end
    
    subgraph "C Implementation"
        MACRO["PG_FUNCTION_INFO_V1(vector_in)"]
        IMPL["Datum vector_in(PG_FUNCTION_ARGS)"]
    end
    
    SQL_CREATE -->|"Stores OID mapping"| LOOKUP
    SQL_CALL --> LOOKUP
    LOOKUP --> INFO
    INFO -->|"Returns function pointer"| IMPL
    MACRO -->|"Creates"| INFO
```

**Function Registration Pattern**

Each exported function follows this pattern in C:

[src/vector.c:165-166]()

```c
FUNCTION_PREFIX PG_FUNCTION_INFO_V1(vector_in);
Datum vector_in(PG_FUNCTION_ARGS)
```

- **FUNCTION_PREFIX**: Controls symbol visibility (typically `__attribute__((visibility("default")))` or `PGDLLEXPORT` on Windows)
- **PG_FUNCTION_INFO_V1**: Macro that creates the info structure
- **Datum return type**: Universal return type for PostgreSQL functions
- **PG_FUNCTION_ARGS**: Macro expanding to `FunctionCallInfo fcinfo`

### Function Argument and Return Macros

Functions use standardized macros to access arguments and return values:

```c
// Get arguments
PG_GETARG_CSTRING(0)      // Get C string
PG_GETARG_INT32(1)        // Get 32-bit integer
PG_GETARG_VECTOR_P(0)     // Get vector (custom macro)
PG_GETARG_ARRAYTYPE_P(0)  // Get array

// Return values
PG_RETURN_POINTER(result)
PG_RETURN_FLOAT8(value)
PG_RETURN_INT32(value)
PG_RETURN_NULL()
```

**Sources:** [src/vector.c:165-270]()

---

## Type System Integration

### SQL Type Definition Structure

PostgreSQL types are defined through a two-phase process: declaring the type shell, then creating it with I/O functions.

```mermaid
graph TD
    SHELL["CREATE TYPE vector;<br/>(Shell type declaration)"]
    
    subgraph "Required Functions"
        INPUT["vector_in()<br/>Text to internal"]
        OUTPUT["vector_out()<br/>Internal to text"]
        RECV["vector_recv()<br/>Binary to internal"]
        SEND["vector_send()<br/>Internal to binary"]
        TYPMOD["vector_typmod_in()<br/>Parse type modifier"]
    end
    
    CREATE["CREATE TYPE vector<br/>INPUT = vector_in<br/>OUTPUT = vector_out<br/>TYPMOD_IN = vector_typmod_in<br/>RECEIVE = vector_recv<br/>SEND = vector_send<br/>STORAGE = external"]
    
    SHELL --> INPUT
    SHELL --> OUTPUT
    SHELL --> RECV
    SHELL --> SEND
    SHELL --> TYPMOD
    
    INPUT --> CREATE
    OUTPUT --> CREATE
    RECV --> CREATE
    SEND --> CREATE
    TYPMOD --> CREATE
```

**SQL Type Creation**

[sql/vector.sql:6-30]()

```sql
CREATE TYPE vector;

CREATE FUNCTION vector_in(cstring, oid, integer) RETURNS vector
    AS 'MODULE_PATHNAME' LANGUAGE C IMMUTABLE STRICT PARALLEL SAFE;

CREATE FUNCTION vector_out(vector) RETURNS cstring
    AS 'MODULE_PATHNAME' LANGUAGE C IMMUTABLE STRICT PARALLEL SAFE;
    
-- ... other functions ...

CREATE TYPE vector (
    INPUT     = vector_in,
    OUTPUT    = vector_out,
    TYPMOD_IN = vector_typmod_in,
    RECEIVE   = vector_recv,
    SEND      = vector_send,
    STORAGE   = external
);
```

### Type I/O Function Implementation

**Input Function (Text Format)**

[src/vector.c:165-270]()

The `vector_in` function:
1. Parses text representation `[1.0, 2.0, 3.0]`
2. Validates dimensions and values (NaN, infinity checks)
3. Checks type modifier constraints
4. Allocates and initializes `Vector` structure

**Output Function (Text Format)**

[src/vector.c:278-315]()

The `vector_out` function:
1. Converts internal `Vector` to text format
2. Uses `float_to_shortest_decimal_bufn` for optimal representation
3. Builds string with format `[elem1,elem2,...]`

**Binary Protocol Functions**

[src/vector.c:363-411]()

- **vector_recv**: Reads binary protocol format (dimension count + float array)
- **vector_send**: Writes binary protocol format using `pq_sendint`, `pq_sendfloat4`

### Type Modifier Support

[src/vector.c:332-358]()

The `vector_typmod_in` function processes type declarations like `vector(128)`:
1. Validates dimension specification
2. Returns typmod value (dimension count)
3. Used during type checking: [src/vector.c:72-79]()

**Sources:** [sql/vector.sql:6-30](), [src/vector.c:165-411]()

---

## Cast System Integration

### Cast Function Definitions

pgvector provides extensive casting between types. Casts are classified as:
- **IMPLICIT**: Automatic conversion (e.g., `vector` → `halfvec`)
- **ASSIGNMENT**: Conversion in assignment context (e.g., `float4[]` → `vector`)

```mermaid
graph LR
    subgraph "Native PostgreSQL Types"
        INT4["integer[]"]
        FLOAT4["real[]"]
        FLOAT8["double precision[]"]
        NUMERIC["numeric[]"]
    end
    
    subgraph "pgvector Types"
        VECTOR["vector"]
        HALFVEC["halfvec"]
        SPARSEVEC["sparsevec"]
    end
    
    INT4 -->|"ASSIGNMENT<br/>array_to_vector"| VECTOR
    FLOAT4 -->|"ASSIGNMENT<br/>array_to_vector"| VECTOR
    FLOAT8 -->|"ASSIGNMENT<br/>array_to_vector"| VECTOR
    NUMERIC -->|"ASSIGNMENT<br/>array_to_vector"| VECTOR
    
    VECTOR -->|"IMPLICIT<br/>vector_to_halfvec"| HALFVEC
    HALFVEC -->|"ASSIGNMENT<br/>halfvec_to_vector"| VECTOR
    
    VECTOR -->|"IMPLICIT<br/>vector_to_sparsevec"| SPARSEVEC
    SPARSEVEC -->|"ASSIGNMENT<br/>sparsevec_to_vector"| VECTOR
```

**SQL Cast Declarations**

[sql/vector.sql:154-171]()

```sql
CREATE CAST (vector AS vector)
    WITH FUNCTION vector(vector, integer, boolean) AS IMPLICIT;

CREATE CAST (vector AS real[])
    WITH FUNCTION vector_to_float4(vector, integer, boolean) AS IMPLICIT;

CREATE CAST (integer[] AS vector)
    WITH FUNCTION array_to_vector(integer[], integer, boolean) AS ASSIGNMENT;
```

**Cast Function Implementation Pattern**

[src/vector.c:432-501]()

Cast functions receive three arguments:
1. Source value
2. Target typmod (for dimension validation)
3. Boolean `isExplicit` (unused in current implementation)

**Sources:** [sql/vector.sql:154-171](), [src/vector.c:432-501]()

---

## Operator System Integration

### Operator Definition

Operators are defined by linking operator symbols to procedure functions.

```mermaid
graph TB
    subgraph "SQL Operator Definition"
        OP_DEF["CREATE OPERATOR &lt;-&gt;<br/>LEFTARG = vector<br/>RIGHTARG = vector<br/>PROCEDURE = l2_distance<br/>COMMUTATOR = '&lt;-&gt;'"]
    end
    
    subgraph "Procedure Function"
        FUNC_DEF["CREATE FUNCTION<br/>l2_distance(vector, vector)<br/>RETURNS float8"]
        IMPL["Datum l2_distance()<br/>C implementation"]
    end
    
    subgraph "Usage"
        QUERY["SELECT * FROM items<br/>ORDER BY embedding &lt;-&gt; target"]
    end
    
    OP_DEF --> FUNC_DEF
    FUNC_DEF --> IMPL
    QUERY --> OP_DEF
```

**Operator Registration Example**

[sql/vector.sql:174-193]()

```sql
CREATE OPERATOR <-> (
    LEFTARG = vector, RIGHTARG = vector, PROCEDURE = l2_distance,
    COMMUTATOR = '<->'
);

CREATE OPERATOR <#> (
    LEFTARG = vector, RIGHTARG = vector, PROCEDURE = vector_negative_inner_product,
    COMMUTATOR = '<#>'
);

CREATE OPERATOR <=> (
    LEFTARG = vector, RIGHTARG = vector, PROCEDURE = cosine_distance,
    COMMUTATOR = '<=>'
);
```

### Comparison Operators for B-tree

Standard comparison operators enable B-tree indexing and sorting:

[sql/vector.sql:212-246]()

| Operator | Procedure | Function |
|----------|-----------|----------|
| `<` | `vector_lt` | Less than |
| `<=` | `vector_le` | Less than or equal |
| `=` | `vector_eq` | Equal |
| `<>` | `vector_ne` | Not equal |
| `>=` | `vector_ge` | Greater than or equal |
| `>` | `vector_gt` | Greater than |

**Sources:** [sql/vector.sql:174-246]()

---

## Operator Class System

### Operator Class Structure

Operator classes define how types work with index access methods. Each operator class specifies:
- Operators for ordering
- Support functions for the access method
- Strategy numbers for operators

```mermaid
graph TB
    subgraph "B-tree Operator Class"
        BTREE_OPS["vector_ops (DEFAULT)<br/>FOR TYPE vector USING btree"]
        BTREE_OP1["OPERATOR 1 &lt;"]
        BTREE_OP3["OPERATOR 3 ="]
        BTREE_OP5["OPERATOR 5 &gt;"]
        BTREE_FUNC["FUNCTION 1 vector_cmp"]
    end
    
    subgraph "HNSW Operator Classes"
        HNSW_L2["vector_l2_ops<br/>USING hnsw"]
        HNSW_L2_OP["OPERATOR 1 &lt;-&gt;<br/>FOR ORDER BY float_ops"]
        HNSW_L2_F1["FUNCTION 1<br/>vector_l2_squared_distance"]
        
        HNSW_IP["vector_ip_ops<br/>USING hnsw"]
        HNSW_COS["vector_cosine_ops<br/>USING hnsw"]
    end
    
    subgraph "IVFFlat Operator Classes"
        IVF_L2["vector_l2_ops (DEFAULT)<br/>USING ivfflat"]
        IVF_L2_OP["OPERATOR 1 &lt;-&gt;<br/>FOR ORDER BY float_ops"]
        IVF_L2_F1["FUNCTION 1<br/>vector_l2_squared_distance"]
        IVF_L2_F3["FUNCTION 3<br/>l2_distance"]
    end
    
    BTREE_OPS --> BTREE_OP1
    BTREE_OPS --> BTREE_OP3
    BTREE_OPS --> BTREE_OP5
    BTREE_OPS --> BTREE_FUNC
    
    HNSW_L2 --> HNSW_L2_OP
    HNSW_L2 --> HNSW_L2_F1
    
    IVF_L2 --> IVF_L2_OP
    IVF_L2 --> IVF_L2_F1
    IVF_L2 --> IVF_L2_F3
```

### B-tree Operator Class

[sql/vector.sql:283-290]()

```sql
CREATE OPERATOR CLASS vector_ops
    DEFAULT FOR TYPE vector USING btree AS
    OPERATOR 1 < ,
    OPERATOR 2 <= ,
    OPERATOR 3 = ,
    OPERATOR 4 >= ,
    OPERATOR 5 > ,
    FUNCTION 1 vector_cmp(vector, vector);
```

The strategy numbers (1-5) correspond to PostgreSQL's standard ordering:
1. Less than
2. Less than or equal
3. Equal
4. Greater than or equal
5. Greater than

### Index Access Method Operator Classes

**HNSW Operator Class Example**

[sql/vector.sql:313-317]()

```sql
CREATE OPERATOR CLASS vector_l2_ops
    FOR TYPE vector USING hnsw AS
    OPERATOR 1 <-> (vector, vector) FOR ORDER BY float_ops,
    FUNCTION 1 vector_l2_squared_distance(vector, vector);
```

**IVFFlat Operator Class Example**

[sql/vector.sql:292-296]()

```sql
CREATE OPERATOR CLASS vector_l2_ops
    DEFAULT FOR TYPE vector USING ivfflat AS
    OPERATOR 1 <-> (vector, vector) FOR ORDER BY float_ops,
    FUNCTION 1 vector_l2_squared_distance(vector, vector),
    FUNCTION 3 l2_distance(vector, vector);
```

### Support Function Numbers

Different index methods use different support function numbers:

| Function # | IVFFlat | HNSW |
|------------|---------|------|
| 1 | Distance function (for sorting) | Distance function |
| 2 | Norm function (for cosine) | Norm function (for cosine) |
| 3 | Clustering distance function | Support function for type-specific handling |
| 4 | Norm function (alternative) | - |
| 5 | Support function hook | - |

**Support Function Hooks**

For `halfvec` and `bit` types with index methods, special support functions enable type-specific optimizations:

[sql/vector.sql:266-280]()

```sql
CREATE FUNCTION ivfflat_halfvec_support(internal) RETURNS internal
    AS 'MODULE_PATHNAME' LANGUAGE C;

CREATE FUNCTION hnsw_halfvec_support(internal) RETURNS internal
    AS 'MODULE_PATHNAME' LANGUAGE C;
```

**Sources:** [sql/vector.sql:283-333]()

---

## Access Method Handler Registration

### Access Method Handler System

PostgreSQL allows custom index access methods through handler functions that return an `index_am_handler` structure containing function pointers.

```mermaid
graph TB
    subgraph "SQL Access Method Registration"
        HANDLER_FUNC["CREATE FUNCTION<br/>ivfflathandler(internal)<br/>RETURNS index_am_handler"]
        CREATE_AM["CREATE ACCESS METHOD<br/>ivfflat TYPE INDEX<br/>HANDLER ivfflathandler"]
    end
    
    subgraph "C Handler Implementation"
        HANDLER["Datum ivfflathandler()<br/>PG_FUNCTION_ARGS"]
        AMROUTINE["IndexAmRoutine *amroutine"]
    end
    
    subgraph "Access Method Routines"
        AMBUILD["ambuild:<br/>ivfflatbuild"]
        AMBUILDEMPTY["ambuildempty:<br/>ivfflatbuildempty"]
        AMINSERT["aminsert:<br/>ivfflatinsert"]
        AMBULKDELETE["ambulkdelete:<br/>ivfflatbulkdelete"]
        AMVACUUMCLEANUP["amvacuumcleanup:<br/>ivfflatvacuumcleanup"]
        AMCOSTESTIMATE["amcostestimate:<br/>ivfflatcostestimate"]
        AMOPTIONS["amoptions:<br/>ivfflatoptions"]
        AMBEGINSCAN["ambeginscan:<br/>ivfflatbeginscan"]
        AMGETTUPLE["amgettuple:<br/>ivfflatgettuple"]
    end
    
    HANDLER_FUNC --> CREATE_AM
    CREATE_AM --> HANDLER
    HANDLER --> AMROUTINE
    AMROUTINE --> AMBUILD
    AMROUTINE --> AMBUILDEMPTY
    AMROUTINE --> AMINSERT
    AMROUTINE --> AMBULKDELETE
    AMROUTINE --> AMVACUUMCLEANUP
    AMROUTINE --> AMCOSTESTIMATE
    AMROUTINE --> AMOPTIONS
    AMROUTINE --> AMBEGINSCAN
    AMROUTINE --> AMGETTUPLE
```

**SQL Handler Registration**

[sql/vector.sql:250-262]()

```sql
CREATE FUNCTION ivfflathandler(internal) RETURNS index_am_handler
    AS 'MODULE_PATHNAME' LANGUAGE C;

CREATE ACCESS METHOD ivfflat TYPE INDEX HANDLER ivfflathandler;

COMMENT ON ACCESS METHOD ivfflat IS 'ivfflat index access method';

CREATE FUNCTION hnswhandler(internal) RETURNS index_am_handler
    AS 'MODULE_PATHNAME' LANGUAGE C;

CREATE ACCESS METHOD hnsw TYPE INDEX HANDLER hnswhandler;

COMMENT ON ACCESS METHOD hnsw IS 'hnsw index access method';
```

The handler functions are implemented in the respective index method source files (not shown in provided sources but referenced in the SQL). The handler returns an `IndexAmRoutine` structure populated with function pointers for all index operations.

**Sources:** [sql/vector.sql:250-262]()

---

## Aggregate Function Integration

### Aggregate Definition Structure

PostgreSQL aggregates are defined by specifying state transition and finalization functions.

```mermaid
graph LR
    subgraph "Aggregate Components"
        SFUNC["State Function<br/>vector_accum"]
        STYPE["State Type<br/>double precision[]"]
        FINALFUNC["Final Function<br/>vector_avg"]
        COMBINEFUNC["Combine Function<br/>vector_combine"]
        INITCOND["Initial Condition<br/>'{0}'"]
    end
    
    subgraph "Execution Flow"
        INIT["Initialize state<br/>[0]"]
        ROW1["Row 1: vector_accum(state, vec1)"]
        ROW2["Row 2: vector_accum(state, vec2)"]
        ROWN["Row N: vector_accum(state, vecN)"]
        FINAL["vector_avg(final_state)"]
        RESULT["Result: vector"]
    end
    
    INITCOND --> INIT
    INIT --> ROW1
    ROW1 --> ROW2
    ROW2 --> ROWN
    ROWN --> FINAL
    FINAL --> RESULT
```

**Aggregate Registration**

[sql/vector.sql:116-130]()

```sql
CREATE AGGREGATE avg(vector) (
    SFUNC = vector_accum,
    STYPE = double precision[],
    FINALFUNC = vector_avg,
    COMBINEFUNC = vector_combine,
    INITCOND = '{0}',
    PARALLEL = SAFE
);

CREATE AGGREGATE sum(vector) (
    SFUNC = vector_add,
    STYPE = vector,
    COMBINEFUNC = vector_add,
    PARALLEL = SAFE
);
```

**State Transition Function**

[src/vector.c:1137-1193]()

The `vector_accum` function:
1. Receives current state array `[count, sum1, sum2, ..., sumN]`
2. Adds new vector values to running sums
3. Increments count
4. Returns updated state array

**Final Function**

[src/vector.c:1269-1298]()

The `vector_avg` function:
1. Receives final state array
2. Divides each sum by count
3. Returns resulting vector

**Combine Function for Parallel Aggregation**

[src/vector.c:1198-1264]()

The `vector_combine` function merges states from different parallel workers.

**Sources:** [sql/vector.sql:116-130](), [src/vector.c:1137-1298]()

---

## Function Attribute Specifications

### Function Volatility and Safety

PostgreSQL function declarations include attributes that affect query optimization:

| Attribute | Meaning |
|-----------|---------|
| `IMMUTABLE` | Function always returns same output for same input; allows aggressive optimization |
| `STRICT` | Function returns NULL if any argument is NULL; skips function call |
| `PARALLEL SAFE` | Function can safely run in parallel workers |

**Example from SQL Definitions**

[sql/vector.sql:8-12]()

```sql
CREATE FUNCTION vector_in(cstring, oid, integer) RETURNS vector
    AS 'MODULE_PATHNAME' LANGUAGE C IMMUTABLE STRICT PARALLEL SAFE;

CREATE FUNCTION vector_out(vector) RETURNS cstring
    AS 'MODULE_PATHNAME' LANGUAGE C IMMUTABLE STRICT PARALLEL SAFE;
```

These attributes enable:
- Query planner to inline or pre-compute immutable functions
- Skip NULL checks when STRICT is specified
- Distribute work across parallel workers

**Sources:** [sql/vector.sql:8-56]()

---

## Multi-Type Support Pattern

### Consistent Function Naming Across Types

pgvector supports multiple vector types (`vector`, `halfvec`, `sparsevec`, `bit`) with parallel implementations.

```mermaid
graph TB
    subgraph "Type: vector"
        V_IN["vector_in"]
        V_OUT["vector_out"]
        V_L2["l2_distance(vector, vector)"]
        V_ADD["vector_add"]
    end
    
    subgraph "Type: halfvec"
        H_IN["halfvec_in"]
        H_OUT["halfvec_out"]
        H_L2["l2_distance(halfvec, halfvec)<br/>→ halfvec_l2_distance"]
        H_ADD["halfvec_add"]
    end
    
    subgraph "Type: sparsevec"
        S_IN["sparsevec_in"]
        S_OUT["sparsevec_out"]
        S_L2["l2_distance(sparsevec, sparsevec)<br/>→ sparsevec_l2_distance"]
    end
    
    subgraph "SQL Function Overloading"
        SQL_L2["l2_distance()<br/>Multiple signatures"]
    end
    
    SQL_L2 --> V_L2
    SQL_L2 --> H_L2
    SQL_L2 --> S_L2
```

**Overloaded Function Example**

[sql/vector.sql:34-44]()

```sql
-- Overloaded for vector
CREATE FUNCTION l2_distance(vector, vector) RETURNS float8
    AS 'MODULE_PATHNAME' LANGUAGE C IMMUTABLE STRICT PARALLEL SAFE;

-- Overloaded for halfvec
CREATE FUNCTION l2_distance(halfvec, halfvec) RETURNS float8
    AS 'MODULE_PATHNAME', 'halfvec_l2_distance' LANGUAGE C IMMUTABLE STRICT PARALLEL SAFE;

-- Overloaded for sparsevec
CREATE FUNCTION l2_distance(sparsevec, sparsevec) RETURNS float8
    AS 'MODULE_PATHNAME', 'sparsevec_l2_distance' LANGUAGE C IMMUTABLE STRICT PARALLEL SAFE;
```

The SQL function name `l2_distance` is overloaded, but maps to different C implementations based on argument types. When the C function name differs, it's specified after the module pathname.

**Sources:** [sql/vector.sql:34-44](), [sql/vector.sql:364-375](), [sql/vector.sql:721-732]()

---

## Extension Upgrade Mechanism

### Version Migration Scripts

Extensions support in-place upgrades through SQL migration scripts that transform the schema from one version to another.

**Upgrade Script Naming Convention**

```
vector--<old_version>--<new_version>.sql
```

**Examples:**
- [sql/vector--0.3.2--0.4.0.sql]() - Added aggregate functions
- [sql/vector--0.4.4--0.5.0.sql]() - Added HNSW support and L1 distance
- [sql/vector--0.6.2--0.7.0.sql]() - Added halfvec, sparsevec, bit types

**Upgrade Script Structure**

[sql/vector--0.6.2--0.7.0.sql:1-44]()

Upgrade scripts typically:
1. Add new functions
2. Create new types
3. Define new operators
4. Create new operator classes
5. Preserve existing data

The PostgreSQL extension system automatically determines the upgrade path and applies scripts sequentially when users run:
```sql
ALTER EXTENSION vector UPDATE TO '0.7.0';
```

**Sources:** [sql/vector--0.3.2--0.4.0.sql](), [sql/vector--0.4.4--0.5.0.sql](), [sql/vector--0.6.2--0.7.0.sql]()

---

## Summary: SQL-to-C Mapping

### Complete Integration Flow

```mermaid
graph TB
    subgraph "Extension Installation"
        CONTROL["vector.control<br/>metadata"]
        SQL_SCRIPT["sql/vector.sql<br/>DDL statements"]
        SO["vector.so<br/>compiled C code"]
    end
    
    subgraph "PostgreSQL Catalog"
        PG_TYPE["pg_type<br/>Type metadata"]
        PG_PROC["pg_proc<br/>Function metadata"]
        PG_OPERATOR["pg_operator<br/>Operator metadata"]
        PG_OPCLASS["pg_opclass<br/>Operator class metadata"]
        PG_AM["pg_am<br/>Access method metadata"]
    end
    
    subgraph "Runtime"
        QUERY["User Query:<br/>SELECT * FROM items<br/>ORDER BY vec &lt;-&gt; target<br/>LIMIT 10"]
        PLANNER["Query Planner"]
        EXECUTOR["Query Executor"]
        FMGR["Function Manager"]
        C_FUNC["C Function<br/>Execution"]
    end
    
    CONTROL --> SQL_SCRIPT
    SQL_SCRIPT --> PG_TYPE
    SQL_SCRIPT --> PG_PROC
    SQL_SCRIPT --> PG_OPERATOR
    SQL_SCRIPT --> PG_OPCLASS
    SQL_SCRIPT --> PG_AM
    
    QUERY --> PLANNER
    PLANNER --> PG_TYPE
    PLANNER --> PG_OPERATOR
    PLANNER --> PG_OPCLASS
    PLANNER --> PG_AM
    PLANNER --> EXECUTOR
    EXECUTOR --> FMGR
    FMGR --> SO
    SO --> C_FUNC
```

**Key Integration Points:**

| Layer | SQL Construct | C Implementation | Connection |
|-------|---------------|------------------|------------|
| Type System | `CREATE TYPE vector` | `Vector` struct | I/O functions |
| Functions | `CREATE FUNCTION vector_in` | `Datum vector_in()` | PG_FUNCTION_INFO_V1 |
| Operators | `CREATE OPERATOR <->` | `l2_distance()` | PROCEDURE clause |
| Operator Classes | `CREATE OPERATOR CLASS` | Support functions | FUNCTION clauses |
| Access Methods | `CREATE ACCESS METHOD` | Handler function | Returns IndexAmRoutine |
| Aggregates | `CREATE AGGREGATE avg` | State/final functions | SFUNC/FINALFUNC |

**Sources:** [sql/vector.sql](), [src/vector.c](), [src/halfvec.c]()

---

# Page: Index Access Method Interface

# Index Access Method Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hnsw.c](src/hnsw.c)
- [src/hnswscan.c](src/hnswscan.c)
- [src/ivfflat.c](src/ivfflat.c)
- [src/ivfscan.c](src/ivfscan.c)

</details>



## Purpose and Scope

This document describes how pgvector implements PostgreSQL's Index Access Method (AM) interface to provide custom indexing capabilities for vector similarity search. The Index Access Method interface is PostgreSQL's standard mechanism for extending the database with new index types.

For details on the internal data structures used by the indexes, see [Data Structure Layout](#9.1). For information on how vector types integrate with the system, see [Type System Implementation](#9.4). For details on building and scanning HNSW indexes specifically, see [HNSW Index](#5.1). For IVFFlat specifics, see [IVFFlat Index](#5.2).

## Overview

PostgreSQL requires each index access method to define a handler function that returns an `IndexAmRoutine` structure. This structure contains function pointers for all operations the index must support, along with capability flags that declare what features the index provides.

pgvector implements two index access methods:
- **HNSW** (Hierarchical Navigable Small World) - defined in `hnswhandler()`
- **IVFFlat** (Inverted File with Flat vectors) - defined in `ivfflathandler()`

Both implementations follow PostgreSQL's Index Access Method API documented at https://www.postgresql.org/docs/current/index-api.html.

Sources: [src/hnsw.c:260-401](), [src/ivfflat.c:179-319]()

## IndexAmRoutine Structure

The `IndexAmRoutine` structure defines the complete interface for an index access method. It contains approximately 40 fields divided into three categories:

1. **Capability flags** - Boolean fields declaring index features
2. **Function pointers** - Required and optional operation implementations
3. **Metadata fields** - Configuration like strategy/support function counts

```mermaid
graph TB
    subgraph "IndexAmRoutine Structure"
        CAPS["Capability Flags<br/>amcanorderbyop=true<br/>amcanbackward=false<br/>amcanunique=false<br/>amcanbuildparallel=true<br/>..."]
        META["Metadata<br/>amstrategies=0<br/>amsupport=3 or 5<br/>amkeytype=InvalidOid"]
        FUNCS["Function Pointers<br/>ambuild, aminsert<br/>ambeginscan, amgettuple<br/>amcostestimate, ..."]
    end
    
    HANDLER["hnswhandler() or<br/>ivfflathandler()"]
    ROUTINE["IndexAmRoutine<br/>instance"]
    
    HANDLER -->|"returns"| ROUTINE
    ROUTINE -->|"contains"| CAPS
    ROUTINE -->|"contains"| META
    ROUTINE -->|"contains"| FUNCS
    
    PG_CORE["PostgreSQL Core<br/>Executor/Planner"]
    PG_CORE -->|"calls"| HANDLER
    PG_CORE -->|"uses"| ROUTINE
```

Sources: [src/hnsw.c:270-323](), [src/ivfflat.c:188-241]()

### Key Capability Flags

Both HNSW and IVFFlat set these capability flags identically:

| Flag | Value | Meaning |
|------|-------|---------|
| `amcanorderbyop` | `true` | Can return tuples in distance order |
| `amcanorder` | `false` | Cannot order by indexed column values |
| `amcanbackward` | `false` | Cannot scan backward |
| `amcanunique` | `false` | Cannot enforce uniqueness |
| `amcanmulticol` | `false` | Single column indexes only |
| `amoptionalkey` | `true` | Supports scans without search keys |
| `amsearcharray` | `false` | No array search support |
| `amsearchnulls` | `false` | Cannot search for NULL values |
| `amcanbuildparallel` | `true` | Supports parallel index builds (PG 17+) |
| `amcanparallel` | `false` | No parallel scans |

The critical flag is `amcanorderbyop=true`, which enables ORDER BY with distance operators (`<->`, `<#>`, etc.). This is what allows vector similarity search queries.

Sources: [src/hnsw.c:275-295](), [src/ivfflat.c:193-213]()

### Support Function Counts

The `amsupport` field specifies how many support functions the index requires from operator classes:

- **HNSW**: `amsupport = 3`
  - Proc 1: Distance function
  - Proc 2: (Optional) Normalization function  
  - Proc 3: Distance function for centroids (used in build)

- **IVFFlat**: `amsupport = 5`
  - Proc 1: Distance function
  - Proc 2: (Optional) Normalization function
  - Proc 3: Distance function for centroids
  - Proc 4: K-means distance function
  - Proc 5: K-means distance function for centroids

Sources: [src/hnsw.c:273](), [src/ivfflat.c:191]()

## Handler Functions

### Handler Function Signatures

Both index types define a handler function following PostgreSQL's convention:

```c
// HNSW handler
FUNCTION_PREFIX PG_FUNCTION_INFO_V1(hnswhandler);
Datum hnswhandler(PG_FUNCTION_ARGS)

// IVFFlat handler  
FUNCTION_PREFIX PG_FUNCTION_INFO_V1(ivfflathandler);
Datum ivfflathandler(PG_FUNCTION_ARGS)
```

These handlers are registered in SQL as access method handler functions and are called by PostgreSQL when the index is created or used.

Sources: [src/hnsw.c:265-267](), [src/ivfflat.c:183-185]()

### Version-Specific Implementation

The handlers use conditional compilation to support PostgreSQL versions 13-19. PostgreSQL 19.0+ uses a static const structure, while earlier versions dynamically allocate:

```mermaid
graph LR
    HANDLER["Handler Function<br/>hnswhandler() or<br/>ivfflathandler()"]
    
    PG19["PG_VERSION_NUM >= 190000"]
    OLDER["PG_VERSION_NUM < 190000"]
    
    STATIC["Return pointer to<br/>static const IndexAmRoutine"]
    DYNAMIC["Allocate IndexAmRoutine<br/>with makeNode()<br/>Populate fields<br/>Return pointer"]
    
    HANDLER --> PG19
    HANDLER --> OLDER
    PG19 --> STATIC
    OLDER --> DYNAMIC
```

Sources: [src/hnsw.c:269-401](), [src/ivfflat.c:187-319]()

## Core Interface Functions

### Build Functions

The build functions create and populate an index:

| Function | HNSW | IVFFlat | Purpose |
|----------|------|---------|---------|
| `ambuild` | `hnswbuild` | `ivfflatbuild` | Build index from scratch |
| `ambuildempty` | `hnswbuildempty` | `ivfflatbuildempty` | Build empty index shell |
| `aminsert` | `hnswinsert` | `ivfflatinsert` | Insert single tuple |
| `aminsertcleanup` | `NULL` | `NULL` | Post-insert cleanup (unused) |

```mermaid
graph TB
    CREATE["CREATE INDEX<br/>command"]
    
    BUILD["ambuild()<br/>hnswbuild() or<br/>ivfflatbuild()"]
    
    PHASES["Build Phases"]
    
    HNSW_P1["HNSW Phase 1:<br/>In-memory graph<br/>if fits in maintenance_work_mem"]
    HNSW_P2["HNSW Phase 2:<br/>On-disk insertion"]
    
    IVF_P1["IVFFlat Phase 1:<br/>Sample & K-means<br/>clustering"]
    IVF_P2["IVFFlat Phase 2:<br/>Assign tuples<br/>to lists"]
    IVF_P3["IVFFlat Phase 3:<br/>Sort and load<br/>tuples"]
    
    RESULT["Index pages<br/>written to disk"]
    
    CREATE --> BUILD
    BUILD --> PHASES
    
    PHASES --> HNSW_P1
    HNSW_P1 --> HNSW_P2
    HNSW_P2 --> RESULT
    
    PHASES --> IVF_P1
    IVF_P1 --> IVF_P2
    IVF_P2 --> IVF_P3
    IVF_P3 --> RESULT
    
    PROGRESS["ambuildphasename()<br/>Reports progress<br/>to pg_stat_progress"]
    BUILD --> PROGRESS
```

Sources: [src/hnsw.c:297-298,308-309](), [src/ivfflat.c:215-216,226-227]()

### Scan Functions

Scan functions implement the index scan lifecycle:

| Function | HNSW | IVFFlat | Purpose |
|----------|------|---------|---------|
| `ambeginscan` | `hnswbeginscan` | `ivfflatbeginscan` | Initialize scan state |
| `amrescan` | `hnswrescan` | `ivfflatrescan` | Restart/reset scan |
| `amgettuple` | `hnswgettuple` | `ivfflatgettuple` | Fetch next tuple |
| `amendscan` | `hnswendscan` | `ivfflatendscan` | Clean up scan |

```mermaid
sequenceDiagram
    participant Exec as PostgreSQL Executor
    participant Begin as ambeginscan()
    participant Rescan as amrescan()
    participant Get as amgettuple()
    participant End as amendscan()
    
    Exec->>Begin: Initialize scan
    Note over Begin: Allocate scan opaque<br/>Create memory contexts<br/>Set up distance functions
    Begin-->>Exec: IndexScanDesc
    
    Exec->>Rescan: Start scan with keys
    Note over Rescan: Reset scan state<br/>Copy scan keys
    
    loop For each result tuple
        Exec->>Get: Fetch next tuple
        Note over Get: Search graph (HNSW) or<br/>Scan lists (IVFFlat)
        Get-->>Exec: ItemPointer (TID)
    end
    
    Exec->>End: Finish scan
    Note over End: Free memory contexts<br/>Release resources
```

Sources: [src/hnswscan.c:128-158,164-182,187-328,334-343](), [src/ivfscan.c:252-325,331-345,350-404,409-421]()

### Maintenance Functions

Maintenance functions handle VACUUM and index cleanup:

| Function | HNSW | IVFFlat | Purpose |
|----------|------|---------|---------|
| `ambulkdelete` | `hnswbulkdelete` | `ivfflatbulkdelete` | Mark tuples deleted |
| `amvacuumcleanup` | `hnswvacuumcleanup` | `ivfflatvacuumcleanup` | Final cleanup |

HNSW performs a three-pass vacuum that repairs the graph structure by removing deleted elements and updating neighbor connections. IVFFlat's vacuum is simpler, just updating statistics.

Sources: [src/hnsw.c:301-302](), [src/ivfflat.c:219-220]()

## Scan Operation Details

### Scan Opaque Structures

Both index types store per-scan state in "opaque" structures attached to `IndexScanDesc->opaque`:

**HNSW** (`HnswScanOpaque`):
- `typeInfo` - Vector type metadata
- `support` - Distance and normalization functions
- `tmpCtx` - Memory context for temporary allocations
- `w` - Working list of search candidates
- `v` - Visited set to avoid duplicate scans
- `discarded` - Heap of candidates for iterative scanning
- `first` - Flag for first call to `amgettuple`

**IVFFlat** (`IvfflatScanOpaque`):
- `typeInfo` - Vector type metadata
- `procinfo` - Distance function info
- `normprocinfo` - Normalization function info
- `tupdesc` - Tuple descriptor for sorting
- `sortstate` - Tuplesort state for ordering results
- `listQueue` - Pairing heap for list selection
- `listPages` - Array of list start pages to scan
- `probes` - Number of lists to scan per batch

Sources: [src/hnswscan.c:128-158](), [src/ivfscan.c:252-325]()

### Iterative Scanning

Both indexes support iterative scanning (introduced in version 0.8.0), which automatically expands the search when filters reduce result counts:

```mermaid
graph TB
    START["amgettuple() called"]
    
    FIRST{"First call?"}
    INIT["Get scan value<br/>Acquire HNSW_SCAN_LOCK<br/>GetScanItems() or GetScanLists()"]
    
    HAVE_RESULTS{"Have results?"}
    RETURN["Return next tuple<br/>xs_heaptid"]
    
    CHECK_MODE{"Iterative scan<br/>enabled?"}
    
    CHECK_LIMIT{"Reached max tuples<br/>or memory limit?"}
    
    EXPAND["Expand search:<br/>HNSW: ResumeScanItems()<br/>IVFFlat: GetScanItems()"]
    
    DONE["Return false<br/>(no more results)"]
    
    START --> FIRST
    FIRST -->|Yes| INIT
    FIRST -->|No| HAVE_RESULTS
    INIT --> HAVE_RESULTS
    
    HAVE_RESULTS -->|Yes| RETURN
    HAVE_RESULTS -->|No| CHECK_MODE
    
    CHECK_MODE -->|Off| DONE
    CHECK_MODE -->|On| CHECK_LIMIT
    
    CHECK_LIMIT -->|Yes| DONE
    CHECK_LIMIT -->|No| EXPAND
    
    EXPAND --> HAVE_RESULTS
```

**HNSW** supports two iterative modes via `hnsw_iterative_scan`:
- `relaxed_order` - May return results out of order
- `strict_order` - Ensures distance ordering (checks `previousDistance`)

**IVFFlat** supports one mode via `ivfflat_iterative_scan`:
- `relaxed_order` - Scans additional lists progressively

Sources: [src/hnswscan.c:240-289](), [src/ivfscan.c:390-396]()

## Cost Estimation

Both indexes implement `amcostestimate` to help PostgreSQL's query planner choose between index types and sequential scans:

### Cost Estimation Functions

```mermaid
graph TB
    PLANNER["Query Planner<br/>genericcostestimate()"]
    
    HNSW_COST["hnswcostestimate()"]
    IVF_COST["ivfflatcostestimate()"]
    
    HNSW_CALC["Calculate ratio:<br/>entryLevel * m +<br/>layer0TuplesMax * layer0Selectivity<br/>divided by total tuples"]
    
    IVF_CALC["Calculate ratio:<br/>ivfflat_probes / lists"]
    
    ADJUST["Adjust for:<br/>- Startup cost<br/>- Sequential vs random I/O<br/>- TOAST overhead"]
    
    COSTS["Return:<br/>indexStartupCost<br/>indexTotalCost<br/>indexSelectivity"]
    
    PLANNER --> HNSW_COST
    PLANNER --> IVF_COST
    
    HNSW_COST --> HNSW_CALC
    IVF_COST --> IVF_CALC
    
    HNSW_CALC --> ADJUST
    IVF_CALC --> ADJUST
    
    ADJUST --> COSTS
```

**HNSW Cost Model** [src/hnsw.c:133-232]():
- Considers hierarchical graph traversal
- Accounts for `m` (connections per layer) and `hnsw_ef_search`
- Formula: `ratio = (entryLevel * m + layer0TuplesMax * layer0Selectivity) / tuples`
- Uses scaling factor of 0.55 to adjust for real-world data distribution

**IVFFlat Cost Model** [src/ivfflat.c:86-151]():
- Based on number of lists to scan
- Formula: `ratio = ivfflat_probes / lists`
- Simpler than HNSW due to flat structure within each list

Both models adjust for sequential vs. random I/O and account for TOAST storage overhead.

Sources: [src/hnsw.c:133-232](), [src/ivfflat.c:86-151]()

## Options and Configuration

### Index Options (Reloptions)

Both indexes define storage parameters that can be set at index creation time:

**HNSW Options** (`HnswOptions`):
```c
static const relopt_parse_elt tab[] = {
    {"m", RELOPT_TYPE_INT, offsetof(HnswOptions, m)},
    {"ef_construction", RELOPT_TYPE_INT, offsetof(HnswOptions, efConstruction)}
};
```

**IVFFlat Options** (`IvfflatOptions`):
```c
static const relopt_parse_elt tab[] = {
    {"lists", RELOPT_TYPE_INT, offsetof(IvfflatOptions, lists)}
};
```

These are parsed by `hnswoptions()` and `ivfflatoptions()` functions and stored with the index relation.

Sources: [src/hnsw.c:237-249](), [src/ivfflat.c:156-167]()

### GUC Variables

Both indexes register custom GUC (Grand Unified Configuration) variables for runtime parameters:

**HNSW GUCs** [src/hnsw.c:82-110]():

| Variable | Type | Default | Range | Purpose |
|----------|------|---------|-------|---------|
| `hnsw.ef_search` | int | 40 | 1-1000 | Search candidate list size |
| `hnsw.iterative_scan` | enum | off | off/relaxed_order/strict_order | Iterative scan mode |
| `hnsw.max_scan_tuples` | int | 20000 | 1-INT_MAX | Max tuples for iterative scans |
| `hnsw.scan_mem_multiplier` | real | 1.0 | 1-1000 | work_mem multiplier for scans |

**IVFFlat GUCs** [src/ivfflat.c:39-59]():

| Variable | Type | Default | Range | Purpose |
|----------|------|---------|-------|---------|
| `ivfflat.probes` | int | 1 | 1-lists | Number of lists to scan |
| `ivfflat.iterative_scan` | enum | off | off/relaxed_order | Iterative scan mode |
| `ivfflat.max_probes` | int | IVFFLAT_MAX_LISTS | 1-lists | Max probes for iterative scans |

GUC variables are initialized in `HnswInit()` and `IvfflatInit()` functions called at extension load time.

Sources: [src/hnsw.c:81-111](), [src/ivfflat.c:38-59]()

### Initialization Flow

```mermaid
graph TB
    LOAD["Extension Load<br/>_PG_init()"]
    
    HNSW_INIT["HnswInit()"]
    IVF_INIT["IvfflatInit()"]
    
    RELOPT["Register reloption kind<br/>add_reloption_kind()"]
    ADD_OPTS["Add index options<br/>add_int_reloption()"]
    
    GUCS["Register GUC variables<br/>DefineCustomIntVariable()<br/>DefineCustomEnumVariable()"]
    
    MARK["Mark GUC prefix reserved<br/>MarkGUCPrefixReserved()"]
    
    LOCK["Initialize lock tranche<br/>HnswInitLockTranche()"]
    
    LOAD --> HNSW_INIT
    LOAD --> IVF_INIT
    
    HNSW_INIT --> LOCK
    HNSW_INIT --> RELOPT
    IVF_INIT --> RELOPT
    
    RELOPT --> ADD_OPTS
    ADD_OPTS --> GUCS
    GUCS --> MARK
```

Sources: [src/hnsw.c:50-111](), [src/ivfflat.c:38-59]()

## Validation and Progress Reporting

### Operator Class Validation

Both indexes implement `amvalidate` to validate operator class definitions. Currently, both return `true` without performing checks, relying on SQL definitions to be correct:

```c
static bool hnswvalidate(Oid opclassoid)
{
    return true;
}

static bool ivfflatvalidate(Oid opclassoid)  
{
    return true;
}
```

Sources: [src/hnsw.c:254-258](), [src/ivfflat.c:172-176]()

### Build Phase Reporting

Both indexes implement `ambuildphasename` to report progress during index builds:

**HNSW Phases**:
- `PROGRESS_CREATEIDX_SUBPHASE_INITIALIZE` → "initializing"
- `PROGRESS_HNSW_PHASE_LOAD` → "loading tuples"

**IVFFlat Phases**:
- `PROGRESS_CREATEIDX_SUBPHASE_INITIALIZE` → "initializing"
- `PROGRESS_IVFFLAT_PHASE_KMEANS` → "performing k-means"
- `PROGRESS_IVFFLAT_PHASE_ASSIGN` → "assigning tuples"
- `PROGRESS_IVFFLAT_PHASE_LOAD` → "loading tuples"

These phase names appear in the `pg_stat_progress_create_index` view during index creation.

Sources: [src/hnsw.c:116-128](), [src/ivfflat.c:64-80]()

## Unsupported Features

Both indexes leave several function pointers as `NULL` for features they don't support:

| Function | Value | Reason |
|----------|-------|--------|
| `aminsertcleanup` | NULL | No post-insert cleanup needed |
| `amcanreturn` | NULL | Cannot return indexed tuples directly |
| `amgetbitmap` | NULL | No bitmap scan support |
| `ammarkpos`/`amrestrpos` | NULL | No cursor positioning support |
| `amestimateparallelscan` | NULL | No parallel scan support |
| `aminitparallelscan` | NULL | No parallel scan support |
| `amparallelrescan` | NULL | No parallel scan support |
| `amadjustmembers` | NULL | No member adjustment needed |
| `amproperty` | NULL | No property queries (could report AMPROP_DISTANCE_ORDERABLE) |
| `amtranslatestrategy` | NULL | No strategy translation |
| `amtranslatecmptype` | NULL | No comparison type translation |

The `amcanbuildparallel=true` flag indicates parallel **builds** are supported (PostgreSQL 17+), but parallel **scans** during queries are not.

Sources: [src/hnsw.c:300,303,314-322](), [src/ivfflat.c:218,221,232-240]()

---

# Page: Type System Implementation

# Type System Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/halfvec.c](src/halfvec.c)
- [src/halfvec.h](src/halfvec.h)
- [src/sparsevec.h](src/sparsevec.h)
- [src/vector.c](src/vector.c)
- [src/vector.h](src/vector.h)

</details>



This document describes the low-level implementation of pgvector's type system, focusing on I/O functions, type modifier (typmod) handling, and casting mechanisms. For information about the memory layout of vector types, see [Data Structure Layout](#9.1). For how types integrate with PostgreSQL's extension framework, see [PostgreSQL Extension Integration](#9.2).

## Overview

The type system implementation provides the foundation for pgvector's four vector types (`vector`, `halfvec`, `sparsevec`, `bit`) to integrate with PostgreSQL's type system. Each type implements a set of standard PostgreSQL type functions:

| Function Category | Purpose | Examples |
|------------------|---------|----------|
| Text I/O | Parse and format text representations | `vector_in`, `vector_out` |
| Binary I/O | Handle binary protocol for client communication | `vector_recv`, `vector_send` |
| Type Modifier | Validate dimension constraints | `vector_typmod_in`, `CheckExpectedDim` |
| Casting | Convert between vector types and arrays | `array_to_vector`, `halfvec_to_vector` |
| Validation | Ensure data integrity | `CheckDim`, `CheckElement` |

## Text I/O Functions

### Input Functions (text → internal)

Each vector type implements an input function to parse text representations into the internal C structure.

**Vector Type** ([src/vector.c:165-270]()):

The `vector_in` function parses the text format `[1,2,3]`:

```mermaid
graph TB
    Input["Text Input<br/>'[1,2,3]'"]
    Parse["Parse Loop<br/>vector_in()"]
    Validate["Validation<br/>CheckDim()<br/>CheckElement()"]
    Typmod["Type Modifier Check<br/>CheckExpectedDim()"]
    Alloc["Allocate Vector<br/>InitVector()"]
    Result["Internal Vector<br/>dim=3, x[]={1,2,3}"]
    
    Input --> Parse
    Parse --> Validate
    Validate --> Typmod
    Typmod --> Alloc
    Alloc --> Result
    
    Parse --> |"strtof()"| Parse
    Validate --> |"isnan(), isinf()"| Validate
```

Key implementation details:

1. **Whitespace handling**: Custom `vector_isspace` function checks for space, tab, newline, carriage return, vertical tab, and form feed ([src/vector.c:135-146]())

2. **Number parsing**: Uses `strtof()` to avoid double-rounding problems that would occur with `strtod()` ([src/vector.c:216-218]())

3. **Dimension limits**: Enforces `VECTOR_MAX_DIM` (16000) during parsing to prevent excessive memory allocation ([src/vector.c:200-203]())

4. **Element validation**: Each parsed value is checked for NaN and infinity ([src/vector.c:231]())

**Sparse Vector Type** ([src/sparsevec.c:187-389]()):

The `sparsevec_in` function parses the format `{1:1.5,3:3.5}/5` (indices are 1-based in text format):

```mermaid
graph TB
    Input["Text Input<br/>'{2:1.5,4:3.5}/5'"]
    CountCommas["Estimate Max Elements<br/>Count commas"]
    ParsePairs["Parse Index:Value Pairs<br/>strtol(), strtof()"]
    Sort["Sort by Index<br/>qsort()"]
    Validate["Validate<br/>CheckIndex()<br/>CheckElement()"]
    Result["SparseVector<br/>dim=5, nnz=2<br/>indices[]={1,3}<br/>values[]={1.5,3.5}"]
    
    Input --> CountCommas
    CountCommas --> ParsePairs
    ParsePairs --> Sort
    Sort --> Validate
    Validate --> Result
    
    ParsePairs --> |"Skip zeros"| ParsePairs
```

Special handling for sparse vectors:

1. **Index conversion**: Converts 1-based text indices to 0-based C indices ([src/sparsevec.c:309]())

2. **Zero values skipped**: Non-zero values are not stored in the sparse representation ([src/sparsevec.c:305-312]())

3. **Sorting**: Indices are sorted using `qsort` to ensure ascending order ([src/sparsevec.c:376]())

4. **Duplicate detection**: `CheckIndex` ensures no duplicate indices exist ([src/sparsevec.c:111-114]())

Sources: [src/vector.c:165-270](), [src/sparsevec.c:187-389]()

### Output Functions (internal → text)

Output functions convert internal representations to text format for display.

**Efficient Output Strategy** ([src/vector.c:278-315]()):

The output functions use an efficient approach:

1. **Pre-allocated buffer**: Calculates exact buffer size needed: `FLOAT_SHORTEST_DECIMAL_LEN * dim + 2` bytes ([src/vector.c:297]())

2. **Shortest decimal representation**: Uses `float_to_shortest_decimal_bufn()` to generate the shortest decimal string that round-trips correctly ([src/vector.c:273]())

3. **No intermediate allocations**: Builds the string directly in the output buffer using macros:
   - `AppendChar(ptr, c)` - append single character
   - `AppendFloat(ptr, f)` - append float and advance pointer

Example output: `[1,2,3]` for vector, `{1:1.5,3:3.5}/5` for sparsevec

**Sparse Vector Output** ([src/sparsevec.c:408-456]()):

Sparse vector output requires more space due to index formatting:

```
Buffer size = (11 + FLOAT_SHORTEST_DECIMAL_LEN) * nnz + 13 bytes
```

Index values are converted from 0-based (C) to 1-based (SQL) during output ([src/sparsevec.c:444]()).

Sources: [src/vector.c:278-315](), [src/sparsevec.c:408-456]()

## Binary Protocol Functions

Binary I/O functions enable efficient client-server communication using PostgreSQL's binary protocol.

### Binary Format Structure

```mermaid
graph LR
    subgraph "Vector Binary Format"
        Dim["dim<br/>(int16)"]
        Unused["unused<br/>(int16)"]
        Values["values<br/>(float4[dim])"]
    end
    
    subgraph "SparseVector Binary Format"
        SDim["dim<br/>(int32)"]
        Nnz["nnz<br/>(int32)"]
        SUnused["unused<br/>(int32)"]
        Indices["indices<br/>(int32[nnz])"]
        SValues["values<br/>(float4[nnz])"]
    end
    
    Dim --> Unused
    Unused --> Values
    
    SDim --> Nnz
    Nnz --> SUnused
    SUnused --> Indices
    Indices --> SValues
```

**Vector Binary Protocol** ([src/vector.c:363-411]()):

Receive function (`vector_recv`):
1. Read dimension as `int16` ([src/vector.c:373]())
2. Read unused field (must be 0) ([src/vector.c:374]())
3. Read values using `pq_getmsgfloat4()` ([src/vector.c:387]())
4. Validate each element for NaN/infinity

Send function (`vector_send`):
1. Write dimension and unused field ([src/vector.c:405-406]())
2. Write all float values ([src/vector.c:407-408]())

**Sparse Vector Binary Protocol** ([src/sparsevec.c:492-565]()):

Key difference: Uses 0-based indices in binary format (unlike text format which is 1-based) ([src/sparsevec.c:520]()).

Binary format explicitly prohibits zero values to maintain sparsity ([src/sparsevec.c:532-535]()).

Sources: [src/vector.c:363-411](), [src/sparsevec.c:492-565]()

## Type Modifier (typmod) Handling

Type modifiers allow dimension constraints like `vector(3)` to be specified at column definition time.

### Typmod Input Processing

```mermaid
graph TB
    SQL["SQL: vector(1000)"]
    Parse["ArrayGetIntegerTypmods()"]
    Validate["Validate Parameter Count<br/>n == 1"]
    Range["Check Range<br/>1 <= dim <= MAX_DIM"]
    Store["Return int32 typmod"]
    
    SQL --> Parse
    Parse --> Validate
    Validate --> Range
    Range --> Store
    
    Validate --> |"n != 1"| Error1["ERROR: invalid type modifier"]
    Range --> |"< 1"| Error2["ERROR: must be at least 1"]
    Range --> |"> MAX_DIM"| Error3["ERROR: cannot exceed MAX_DIM"]
```

**Vector Typmod Implementation** ([src/vector.c:332-358]()):

```c
// vector_typmod_in accepts single integer parameter
tl = ArrayGetIntegerTypmods(ta, &n);

if (n != 1)
    ereport(ERROR, "invalid type modifier");

if (*tl < 1)
    ereport(ERROR, "dimensions for type vector must be at least 1");

if (*tl > VECTOR_MAX_DIM)
    ereport(ERROR, "dimensions for type vector cannot exceed 16000");

PG_RETURN_INT32(*tl);
```

### Dimension Validation

The `CheckExpectedDim` function enforces typmod constraints at runtime:

**Vector Dimension Check** ([src/vector.c:72-79]()):
```c
static inline void
CheckExpectedDim(int32 typmod, int dim)
{
    if (typmod != -1 && typmod != dim)
        ereport(ERROR,
                (errcode(ERRCODE_DATA_EXCEPTION),
                 errmsg("expected %d dimensions, not %d", typmod, dim)));
}
```

This function is called:
- During input parsing (`vector_in`) ([src/vector.c:263]())
- During binary receive (`vector_recv`) ([src/vector.c:377]())
- During casting operations ([src/vector.c:424](), [src/vector.c:539]())

**Sparse Vector Dimension Check** ([src/sparsevec.c:42-48]()):

Identical pattern but with "sparsevec" in error messages.

### Type Modifier Constants

| Type | Constant | Value | File |
|------|----------|-------|------|
| vector | `VECTOR_MAX_DIM` | 16000 | src/vector.h |
| halfvec | `HALFVEC_MAX_DIM` | 16000 | src/halfvec.h |
| sparsevec | `SPARSEVEC_MAX_DIM` | 1000000000 | src/sparsevec.h |
| sparsevec | `SPARSEVEC_MAX_NNZ` | 16000 | src/sparsevec.h |
| bit | `BIT_MAX_DIM` | 64000 | src/bitvec.h |

Sources: [src/vector.c:332-358](), [src/vector.c:72-79](), [src/sparsevec.c:42-48]()

## Casting System

pgvector implements a comprehensive casting system to convert between vector types and PostgreSQL native arrays.

### Cast Hierarchy

```mermaid
graph TB
    subgraph "PostgreSQL Native Types"
        INT4["int4[]<br/>integer[]"]
        FLOAT4["float4[]<br/>real[]"]
        FLOAT8["float8[]<br/>double precision[]"]
        NUMERIC["numeric[]"]
    end
    
    subgraph "pgvector Types"
        VECTOR["vector"]
        HALFVEC["halfvec"]
        SPARSEVEC["sparsevec"]
        BIT["bit"]
    end
    
    INT4 --> |"array_to_vector<br/>ASSIGNMENT"| VECTOR
    FLOAT4 --> |"array_to_vector<br/>ASSIGNMENT"| VECTOR
    FLOAT8 --> |"array_to_vector<br/>ASSIGNMENT"| VECTOR
    NUMERIC --> |"array_to_vector<br/>ASSIGNMENT"| VECTOR
    
    VECTOR --> |"vector_to_float4<br/>EXPLICIT"| FLOAT4
    
    VECTOR --> |"IMPLICIT"| HALFVEC
    HALFVEC --> |"halfvec_to_vector<br/>ASSIGNMENT"| VECTOR
    
    VECTOR --> |"vector_to_sparsevec<br/>IMPLICIT"| SPARSEVEC
    SPARSEVEC --> |"sparsevec_to_vector<br/>ASSIGNMENT"| VECTOR
    
    HALFVEC --> |"halfvec_to_sparsevec<br/>IMPLICIT"| SPARSEVEC
    
    VECTOR --> |"binary_quantize<br/>EXPLICIT"| BIT
    HALFVEC --> |"binary_quantize<br/>EXPLICIT"| BIT
    
    FLOAT4 --> |"ASSIGNMENT"| SPARSEVEC
    FLOAT4 --> |"ASSIGNMENT"| HALFVEC
```

### Cast Context Types

PostgreSQL defines three cast contexts that determine when casts can be applied automatically:

| Context | Keyword | When Applied | Example |
|---------|---------|--------------|---------|
| Implicit | `IMPLICIT` | Any context, including expressions | `SELECT col + '[1,2,3]'::vector` |
| Assignment | `ASSIGNMENT` | Column assignment and explicit casts | `INSERT INTO t VALUES ('{1,2,3}')` |
| Explicit | `EXPLICIT` | Only with explicit CAST or :: syntax | `SELECT binary_quantize('[1,2,3]')` |

### Array to Vector Conversion

**Core Conversion Function** ([src/vector.c:432-501]()):

The `array_to_vector` function handles conversion from PostgreSQL arrays:

```mermaid
graph TB
    Input["Array Input<br/>int4[], float4[], float8[], numeric[]"]
    Validate["Validate Array<br/>1-D, no NULLs"]
    Deconstruct["Deconstruct Array<br/>get_typlenbyvalalign()"]
    TypeSwitch["Switch on Element Type"]
    Convert["Convert Elements to float4"]
    Check["CheckElement() for each"]
    Result["Vector Result"]
    
    Input --> Validate
    Validate --> Deconstruct
    Deconstruct --> TypeSwitch
    TypeSwitch --> Convert
    Convert --> Check
    Check --> Result
    
    Validate --> |"NDIM > 1"| Error1["ERROR: array must be 1-D"]
    Validate --> |"has NULLs"| Error2["ERROR: must not contain nulls"]
    TypeSwitch --> |"unsupported"| Error3["ERROR: unsupported array type"]
```

Supported array types and their conversion logic:

1. **INT4OID**: Direct conversion `(float)int32_value` ([src/vector.c:463-467]())
2. **FLOAT4OID**: Direct assignment, already float4 ([src/vector.c:473-477]())
3. **FLOAT8OID**: Downcast from float8 to float4 ([src/vector.c:468-472]())
4. **NUMERICOID**: Convert via `numeric_float4()` function ([src/vector.c:478-482]())

Special validation:
- NaN and infinity checks applied after all conversions ([src/vector.c:497-498]())
- Range errors caught during numeric conversion

Sources: [src/vector.c:432-501]()

### Array to Sparse Vector Conversion

**Sparse Array Conversion** ([src/sparsevec.c:672-798]()):

Converting arrays to sparse vectors requires two passes:

**Pass 1: Count non-zero elements** ([src/sparsevec.c:711-736]()):
```c
#ifdef _MSC_VER
#define IS_NOT_ZERO(v) (isnan((float)(v)) || isinf((float)(v)) || ((float)(v)) != 0)
#else
#define IS_NOT_ZERO(v) (((float)(v)) != 0)
#endif
```

MSVC requires special handling because `/fp:fast` may not propagate NaN and infinity correctly.

**Pass 2: Store non-zero elements** ([src/sparsevec.c:754-779]()):

Uses a macro to process each array element:
```c
#define PROCESS_ARRAY_ELEM(elem) \
    do { \
        float v = (float)(elem); \
        if (IS_NOT_ZERO(v)) { \
            result->indices[j] = i; \
            values[j] = v; \
            j++; \
        } \
    } while (0)
```

Sources: [src/sparsevec.c:672-798]()

### Inter-Vector Type Conversions

**Vector ↔ Halfvec** ([src/vector.c:530-547]()):

Conversion from `halfvec` to `vector` uses the `HalfToFloat4` function to convert each 16-bit float to 32-bit:

```c
for (int i = 0; i < vec->dim; i++)
    result->x[i] = HalfToFloat4(vec->x[i]);
```

Reverse conversion (vector → halfvec) checks for overflow and underflow at each element.

**Vector ↔ Sparsevec** ([src/vector.c:586-624](), [src/vector.c:1303-1321]()):

Dense to sparse conversion:
1. Count non-zero elements
2. Allocate sparse vector with exact `nnz`
3. Copy indices and values for non-zero elements

Sparse to dense conversion:
1. Allocate dense vector (all zeros via `palloc0`)
2. Set values at specified indices
3. Result has many zeros for sparse data

**Halfvec ↔ Sparsevec** ([src/sparsevec.c:629-667]()):

Uses `HalfIsZero()` to detect zero values in half-precision format, since `-0.0` must also be considered zero.

Sources: [src/vector.c:530-547](), [src/vector.c:586-624](), [src/vector.c:1303-1321](), [src/sparsevec.c:629-667]()

### Cast Registration

Casts are registered in SQL upgrade scripts. Example from [sql/vector--0.2.0--0.2.1.sql:9-19]():

```sql
CREATE CAST (integer[] AS vector)
    WITH FUNCTION array_to_vector(integer[], integer, boolean) AS ASSIGNMENT;

CREATE CAST (real[] AS vector)
    WITH FUNCTION array_to_vector(real[], integer, boolean) AS ASSIGNMENT;
```

The `AS ASSIGNMENT` clause allows these casts to be applied automatically during INSERT/UPDATE operations.

Sources: [sql/vector--0.2.0--0.2.1.sql]()

## Validation System

The validation system ensures data integrity through multiple validation functions called at appropriate points.

### Validation Function Hierarchy

```mermaid
graph TB
    subgraph "Dimension Validation"
        CheckDim["CheckDim(dim)<br/>Validate dimension range"]
        CheckExpectedDim["CheckExpectedDim(typmod, dim)<br/>Match typmod constraint"]
        CheckDims["CheckDims(a, b)<br/>Ensure same dimensions"]
    end
    
    subgraph "Value Validation"
        CheckElement["CheckElement(value)<br/>No NaN, no infinity"]
    end
    
    subgraph "Sparse Vector Validation"
        CheckNnz["CheckNnz(nnz, dim)<br/>Validate non-zero count"]
        CheckIndex["CheckIndex(indices, i, dim)<br/>Validate index bounds<br/>ascending order, no duplicates"]
    end
    
    Input["Input Operation"] --> CheckDim
    Input --> CheckExpectedDim
    CheckDim --> CheckElement
    
    BinaryOp["Binary Operation"] --> CheckDims
    
    SparseInput["Sparse Input"] --> CheckNnz
    CheckNnz --> CheckIndex
    CheckIndex --> CheckElement
```

### Element Validation

**CheckElement Implementation** ([src/vector.c:101-113]()):

```c
static inline void
CheckElement(float value)
{
    if (isnan(value))
        ereport(ERROR,
                (errcode(ERRCODE_DATA_EXCEPTION),
                 errmsg("NaN not allowed in vector")));

    if (isinf(value))
        ereport(ERROR,
                (errcode(ERRCODE_DATA_EXCEPTION),
                 errmsg("infinite value not allowed in vector")));
}
```

This validation is applied:
- After parsing each element in `vector_in` ([src/vector.c:231]())
- After receiving each element in `vector_recv` ([src/vector.c:388]())
- After computing normalized values ([src/vector.c:800-804]())
- After array conversions ([src/vector.c:497-498]())

### Dimension Validation

**CheckDim Implementation** ([src/vector.c:84-96]()):

```c
static inline void
CheckDim(int dim)
{
    if (dim < 1)
        ereport(ERROR,
                (errcode(ERRCODE_DATA_EXCEPTION),
                 errmsg("vector must have at least 1 dimension")));

    if (dim > VECTOR_MAX_DIM)
        ereport(ERROR,
                (errcode(ERRCODE_PROGRAM_LIMIT_EXCEEDED),
                 errmsg("vector cannot have more than %d dimensions", VECTOR_MAX_DIM)));
}
```

Note the different error codes:
- `ERRCODE_DATA_EXCEPTION` for zero/negative dimensions (data problem)
- `ERRCODE_PROGRAM_LIMIT_EXCEEDED` for exceeding limits (resource constraint)

### Sparse Vector Index Validation

**CheckIndex Implementation** ([src/sparsevec.c:92-116]()):

This function performs three validations:

1. **Bounds check**: Index must be in range `[0, dim)` ([src/sparsevec.c:97-102]())
2. **Ascending order**: Current index must be greater than previous ([src/sparsevec.c:106-109]())
3. **No duplicates**: Current index must not equal previous ([src/sparsevec.c:111-114]())

The ascending order check enables efficient sparse vector operations using a single-pass merge algorithm.

Sources: [src/vector.c:84-113](), [src/sparsevec.c:92-116]()

## Type Coercion Functions

Beyond explicit casts, pgvector implements coercion functions that validate type modifiers while preserving the input value.

### Self-Cast Functions

**Vector Self-Cast** ([src/vector.c:417-427]()):

```c
Datum
vector(PG_FUNCTION_ARGS)
{
    Vector *vec = PG_GETARG_VECTOR_P(0);
    int32 typmod = PG_GETARG_INT32(1);

    CheckExpectedDim(typmod, vec->dim);

    PG_RETURN_POINTER(vec);
}
```

This function enables:
```sql
SELECT '[1,2,3]'::vector::vector(3);  -- OK, matches dimension
SELECT '[1,2,3]'::vector::vector(2);  -- ERROR: expected 2 dimensions, not 3
```

The function simply validates the typmod and returns the input unchanged (no copy).

**Sparse Vector Self-Cast** ([src/sparsevec.c:571-581]()):

Identical pattern for `sparsevec` type.

Sources: [src/vector.c:417-427](), [src/sparsevec.c:571-581]()

## Testing and Examples

The casting system is extensively tested in [test/sql/cast.sql]() with expected outputs in [test/expected/cast.out]().

### Test Coverage

Key test scenarios:

1. **Array to vector conversions** ([test/sql/cast.sql:1-17]()):
   - Integer arrays
   - Float arrays (float4, float8)
   - Numeric arrays

2. **Error cases** ([test/sql/cast.sql:12-17]()):
   - NULL values in arrays
   - NaN values
   - Infinity values
   - Empty arrays
   - Multi-dimensional arrays

3. **Type modifier validation** ([test/sql/cast.sql:9-11]()):
   ```sql
   SELECT '{1,2,3}'::real[]::vector(3);  -- OK
   SELECT '{1,2,3}'::real[]::vector(2);  -- ERROR
   ```

4. **Inter-vector type conversions** ([test/sql/cast.sql:25-59]()):
   - vector ↔ halfvec
   - vector ↔ sparsevec
   - halfvec ↔ sparsevec
   - Range checks for halfvec overflow

5. **Dimension limit enforcement** ([test/sql/cast.sql:77-78]()):
   ```sql
   SELECT array_agg(n)::vector FROM generate_series(1, 16001) n;
   -- ERROR: vector cannot have more than 16000 dimensions
   ```

Sources: [test/sql/cast.sql](), [test/expected/cast.out]()

## Summary of Key Functions

| Function | Type | Purpose | File:Line |
|----------|------|---------|-----------|
| `vector_in` | vector | Parse text input | [src/vector.c:165-270]() |
| `vector_out` | vector | Format text output | [src/vector.c:278-315]() |
| `vector_recv` | vector | Binary input | [src/vector.c:363-392]() |
| `vector_send` | vector | Binary output | [src/vector.c:397-411]() |
| `vector_typmod_in` | vector | Parse typmod | [src/vector.c:332-358]() |
| `array_to_vector` | vector | Array cast | [src/vector.c:432-501]() |
| `vector_to_float4` | vector | To array | [src/vector.c:506-525]() |
| `halfvec_to_vector` | halfvec | Type conversion | [src/vector.c:530-547]() |
| `vector_to_sparsevec` | vector | To sparse | [src/vector.c:586-624]() |
| `sparsevec_to_vector` | sparsevec | To dense | [src/vector.c:1303-1321]() |
| `CheckDim` | validation | Dimension range | [src/vector.c:84-96]() |
| `CheckElement` | validation | NaN/infinity | [src/vector.c:101-113]() |
| `CheckExpectedDim` | validation | Typmod match | [src/vector.c:72-79]() |
| `sparsevec_in` | sparsevec | Parse text input | [src/sparsevec.c:187-389]() |
| `sparsevec_out` | sparsevec | Format text output | [src/sparsevec.c:408-456]() |
| `sparsevec_recv` | sparsevec | Binary input | [src/sparsevec.c:492-539]() |
| `sparsevec_send` | sparsevec | Binary output | [src/sparsevec.c:544-565]() |
| `CheckIndex` | validation | Index validation | [src/sparsevec.c:92-116]() |
| `CheckNnz` | validation | Non-zero count | [src/sparsevec.c:70-87]() |

Sources: [src/vector.c](), [src/sparsevec.c]()