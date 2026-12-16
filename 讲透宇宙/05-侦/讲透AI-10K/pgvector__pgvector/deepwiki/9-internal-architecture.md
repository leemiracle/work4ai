<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 9 Internal Architecture · fetched 2026-11-19 -->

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

