<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 2 Core Data Structures · fetched 2026-11-19 -->

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/find_validity_mismatch.rs](crates/polars-compute/src/find_validity_mismatch.rs)
- [crates/polars-compute/src/propagate_nulls.rs](crates/polars-compute/src/propagate_nulls.rs)
- [crates/polars-core/src/chunked_array/array/mod.rs](crates/polars-core/src/chunked_array/array/mod.rs)
- [crates/polars-core/src/chunked_array/from.rs](crates/polars-core/src/chunked_array/from.rs)
- [crates/polars-core/src/chunked_array/list/mod.rs](crates/polars-core/src/chunked_array/list/mod.rs)
- [crates/polars-core/src/chunked_array/mod.rs](crates/polars-core/src/chunked_array/mod.rs)
- [crates/polars-core/src/chunked_array/ops/append.rs](crates/polars-core/src/chunked_array/ops/append.rs)
- [crates/polars-core/src/chunked_array/ops/apply.rs](crates/polars-core/src/chunked_array/ops/apply.rs)
- [crates/polars-core/src/chunked_array/ops/arity.rs](crates/polars-core/src/chunked_array/ops/arity.rs)
- [crates/polars-core/src/chunked_array/ops/chunkops.rs](crates/polars-core/src/chunked_array/ops/chunkops.rs)
- [crates/polars-core/src/chunked_array/ops/downcast.rs](crates/polars-core/src/chunked_array/ops/downcast.rs)
- [crates/polars-core/src/chunked_array/ops/full.rs](crates/polars-core/src/chunked_array/ops/full.rs)
- [crates/polars-core/src/chunked_array/ops/nesting_utils.rs](crates/polars-core/src/chunked_array/ops/nesting_utils.rs)
- [crates/polars-core/src/chunked_array/struct_/mod.rs](crates/polars-core/src/chunked_array/struct_/mod.rs)
- [crates/polars-core/src/datatypes/dtype.rs](crates/polars-core/src/datatypes/dtype.rs)
- [crates/polars-core/src/datatypes/field.rs](crates/polars-core/src/datatypes/field.rs)
- [crates/polars-core/src/datatypes/mod.rs](crates/polars-core/src/datatypes/mod.rs)
- [crates/polars-core/src/frame/column/mod.rs](crates/polars-core/src/frame/column/mod.rs)
- [crates/polars-core/src/frame/mod.rs](crates/polars-core/src/frame/mod.rs)
- [crates/polars-core/src/series/from.rs](crates/polars-core/src/series/from.rs)
- [crates/polars-core/src/series/implementations/map.rs](crates/polars-core/src/series/implementations/map.rs)
- [crates/polars-core/src/series/mod.rs](crates/polars-core/src/series/mod.rs)
- [crates/polars-core/src/series/ops/canonicalize_maps.rs](crates/polars-core/src/series/ops/canonicalize_maps.rs)
- [crates/polars-core/src/utils/mod.rs](crates/polars-core/src/utils/mod.rs)
- [crates/polars-core/src/utils/series.rs](crates/polars-core/src/utils/series.rs)
- [crates/polars-expr/src/expressions/eval.rs](crates/polars-expr/src/expressions/eval.rs)
- [crates/polars-ops/src/series/ops/rank.rs](crates/polars-ops/src/series/ops/rank.rs)
- [py-polars/src/polars/convert/general.py](py-polars/src/polars/convert/general.py)
- [py-polars/tests/unit/constructors/test_constructors.py](py-polars/tests/unit/constructors/test_constructors.py)
- [py-polars/tests/unit/datatypes/test_array.py](py-polars/tests/unit/datatypes/test_array.py)
- [py-polars/tests/unit/interop/test_interop.py](py-polars/tests/unit/interop/test_interop.py)
- [py-polars/tests/unit/operations/namespaces/list/test_eval.py](py-polars/tests/unit/operations/namespaces/list/test_eval.py)

</details>



This page documents the foundational data structures of Polars: `DataFrame`, `Series`, `ChunkedArray`, `Column`, `LazyFrame`, and `Expr`. These structures define how data is represented, stored in memory, and transformed in both eager and lazy execution workflows. 

For detailed information, see the child pages:
- For DataFrame, Series, Column, AnyValue, and ChunkedArray implementations, see [DataFrame and Series](#2.1).
- For the Expression DSL and namespace accessors, see [Expressions](#2.2).
- For lazy evaluation and query planning, see [LazyFrame](#2.3).

---

## 2.1. DataFrame and Series

The eager execution model revolves around `DataFrame` (a tabular collection of columns) and `Series` (a single columnar array). In the Rust core, a `DataFrame` manages columns via a `Vec<Column>` [crates/polars-core/src/frame/mod.rs:89-91](), where each `Column` can be backed either by a materialized `Series` or a repeated `ScalarColumn` [crates/polars-core/src/frame/column/mod.rs:42-45]().

A `Series` wraps an `Arc<dyn SeriesTrait>` [crates/polars-core/src/series/mod.rs:149-151]() which dispatches operations to typed `ChunkedArray<T>` instances [crates/polars-core/src/chunked_array/mod.rs:139-148](). `ChunkedArray<T>` uses Apache Arrow memory layouts (`Vec<ArrayRef>`) [crates/polars-core/src/chunked_array/mod.rs:140-141]() to support zero-copy slicing and chunked appends without full-array reallocations [crates/polars-core/src/chunked_array/mod.rs:115-120]().

Title: "DataFrame to ChunkedArray Code Entity Architecture"
```mermaid
graph TB
    subsimilar["Natural Language Space"]
    subcode["Code Entity Space"]

    subgraph "Code Entity Space"
        DataFrame["DataFrame<br/>crates/polars-core/src/frame/mod.rs"]
        Column["Column<br/>crates/polars-core/src/frame/column/mod.rs"]
        Series["Series<br/>crates/polars-core/src/series/mod.rs"]
        ChunkedArray["ChunkedArray<T><br/>crates/polars-core/src/chunked_array/mod.rs"]
        ArrayRef["ArrayRef<br/>polars_arrow::array::Array"]
    end

    DataFrame -->|"columns: Vec<Column>"| Column
    Column -->|"Series(SeriesColumn)"| Series
    Series -->|"Arc<dyn SeriesTrait>"| ChunkedArray
    ChunkedArray -->|"chunks: Vec<ArrayRef>"| ArrayRef
```

For detailed APIs, construction methods, interop conversions, and internal validities, see [DataFrame and Series](#2.1).

Sources: [crates/polars-core/src/frame/mod.rs:87-111](), [crates/polars-core/src/frame/column/mod.rs:42-45](), [crates/polars-core/src/series/mod.rs:149-151](), [crates/polars-core/src/chunked_array/mod.rs:139-148]()

---

## 2.2. Expressions

Transformations in Polars are expressed using the Expression Domain Specific Language (`Expr`). Expressions represent computations as abstract syntax trees rather than executing immediately against concrete buffers.

Expressions support rich chaining, method calls, and specialized namespace accessors (such as `.str`, `.dt`, and `.list`) to manipulate data elements column-wise or row-wise. They are parsed and optimized by the query engine before evaluation.

Title: "Expression DSL to Physical Evaluation Flow"
```mermaid
graph TB
    subgraph "Code Entity Space"
        Expr["Expr<br/>polars-plan"]
        AExpr["AExpr (Arena Expr)<br/>polars-plan"]
        IR["DslPlan / IR<br/>polars-plan"]
        PhysNode["PhysNode<br/>polars-compute"]
    end

    Expr -->|"lowering"| AExpr
    AExpr -->|"query planning"| IR
    IR -->|"physical planning"| PhysNode
```

For details on expression construction, methods, and namespace accessors, see [Expressions](#2.2).

Sources: [crates/polars-plan/src/dsl/mod.rs:2-10]()

---

## 2.3. LazyFrame

A `LazyFrame` provides deferred execution for query workflows. Instead of performing computations immediately upon invocation, operations build a logical query plan consisting of nodes like projections, filters, and joins. 

This deferred model allows the optimizer to execute passes such as predicate pushdown, projection pushdown, and common subplan elimination before allocating memory or scanning files.

For details on lazy execution, optimizations, and the relationship between `DslPlan` and `IR`, see [LazyFrame](#2.3).

Sources: [crates/polars-plan/src/dsl/mod.rs:2-10]()

---

