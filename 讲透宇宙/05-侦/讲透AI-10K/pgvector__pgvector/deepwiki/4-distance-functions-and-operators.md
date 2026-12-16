<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · page 4 Distance Functions and Operators · fetched 2026-11-19 -->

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

