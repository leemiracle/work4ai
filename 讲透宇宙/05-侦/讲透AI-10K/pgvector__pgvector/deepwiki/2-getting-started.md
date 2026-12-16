<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 2 Getting Started · fetched 2026-11-19 -->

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

