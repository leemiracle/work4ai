<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 5 Index Methods · fetched 2026-11-19 -->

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

