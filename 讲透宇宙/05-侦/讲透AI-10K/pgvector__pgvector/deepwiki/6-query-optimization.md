<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 6 Query Optimization · fetched 2026-11-19 -->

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

