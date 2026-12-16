<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/find_validity_mismatch.rs](crates/polars-compute/src/find_validity_mismatch.rs)
- [crates/polars-compute/src/propagate_nulls.rs](crates/polars-compute/src/propagate_nulls.rs)
- [crates/polars-core/src/chunked_array/array/mod.rs](crates/polars-core/src/chunked_array/array/mod.rs)
- [crates/polars-core/src/chunked_array/list/mod.rs](crates/polars-core/src/chunked_array/list/mod.rs)
- [crates/polars-core/src/chunked_array/ops/nesting_utils.rs](crates/polars-core/src/chunked_array/ops/nesting_utils.rs)
- [crates/polars-core/src/chunked_array/struct_/mod.rs](crates/polars-core/src/chunked_array/struct_/mod.rs)
- [crates/polars-core/src/datatypes/dtype.rs](crates/polars-core/src/datatypes/dtype.rs)
- [crates/polars-core/src/datatypes/field.rs](crates/polars-core/src/datatypes/field.rs)
- [crates/polars-core/src/frame/column/mod.rs](crates/polars-core/src/frame/column/mod.rs)
- [crates/polars-core/src/frame/mod.rs](crates/polars-core/src/frame/mod.rs)
- [crates/polars-core/src/series/from.rs](crates/polars-core/src/series/from.rs)
- [crates/polars-core/src/series/implementations/map.rs](crates/polars-core/src/series/implementations/map.rs)
- [crates/polars-core/src/series/mod.rs](crates/polars-core/src/series/mod.rs)
- [crates/polars-core/src/series/ops/canonicalize_maps.rs](crates/polars-core/src/series/ops/canonicalize_maps.rs)
- [crates/polars-core/src/utils/series.rs](crates/polars-core/src/utils/series.rs)
- [crates/polars-lazy/src/frame/mod.rs](crates/polars-lazy/src/frame/mod.rs)
- [crates/polars-plan/dsl-schema-hashes.json](crates/polars-plan/dsl-schema-hashes.json)
- [crates/polars-plan/src/dsl/builder_dsl.rs](crates/polars-plan/src/dsl/builder_dsl.rs)
- [crates/polars-plan/src/dsl/join.rs](crates/polars-plan/src/dsl/join.rs)
- [crates/polars-plan/src/dsl/plan.rs](crates/polars-plan/src/dsl/plan.rs)
- [crates/polars-plan/src/dsl/serializable_plan.rs](crates/polars-plan/src/dsl/serializable_plan.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs)
- [crates/polars-python/src/conversion/mod.rs](crates/polars-python/src/conversion/mod.rs)
- [crates/polars-python/src/lazyframe/general.rs](crates/polars-python/src/lazyframe/general.rs)
- [crates/polars-stream/Cargo.toml](crates/polars-stream/Cargo.toml)
- [crates/polars-stream/src/nodes/mod.rs](crates/polars-stream/src/nodes/mod.rs)
- [crates/polars-stream/src/physical_plan/fmt.rs](crates/polars-stream/src/physical_plan/fmt.rs)
- [crates/polars-stream/src/physical_plan/lower_expr.rs](crates/polars-stream/src/physical_plan/lower_expr.rs)
- [crates/polars-stream/src/physical_plan/lower_group_by.rs](crates/polars-stream/src/physical_plan/lower_group_by.rs)
- [crates/polars-stream/src/physical_plan/lower_ir.rs](crates/polars-stream/src/physical_plan/lower_ir.rs)
- [crates/polars-stream/src/physical_plan/mod.rs](crates/polars-stream/src/physical_plan/mod.rs)
- [crates/polars-stream/src/physical_plan/to_graph.rs](crates/polars-stream/src/physical_plan/to_graph.rs)
- [py-polars/src/polars/_plr.pyi](py-polars/src/polars/_plr.pyi)
- [py-polars/src/polars/_typing.py](py-polars/src/polars/_typing.py)
- [py-polars/src/polars/convert/general.py](py-polars/src/polars/convert/general.py)
- [py-polars/src/polars/dataframe/frame.py](py-polars/src/polars/dataframe/frame.py)
- [py-polars/src/polars/expr/expr.py](py-polars/src/polars/expr/expr.py)
- [py-polars/src/polars/functions/lazy.py](py-polars/src/polars/functions/lazy.py)
- [py-polars/src/polars/lazyframe/frame.py](py-polars/src/polars/lazyframe/frame.py)
- [py-polars/src/polars/series/series.py](py-polars/src/polars/series/series.py)
- [py-polars/tests/unit/constructors/test_constructors.py](py-polars/tests/unit/constructors/test_constructors.py)
- [py-polars/tests/unit/datatypes/test_array.py](py-polars/tests/unit/datatypes/test_array.py)
- [py-polars/tests/unit/interop/test_interop.py](py-polars/tests/unit/interop/test_interop.py)
- [py-polars/tests/unit/operations/test_drop.py](py-polars/tests/unit/operations/test_drop.py)

</details>



## Purpose and Scope

This glossary defines fundamental terms, abbreviations, jargon, and domain-specific concepts used across the Polars codebase. It serves as a technical reference to bridge high-level architectural concepts with their concrete implementations in Rust (`polars-core`, `polars-plan`, `polars-stream`, `polars-lazy`) and Python bindings (`py-polars`).

---

## Core Data Structures

The foundational data layout elements in Polars range from user-facing tables down to zero-copy memory buffers.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DataFrame** | A two-dimensional tabular data structure consisting of named columns (`Column`/`Series`). | [crates/polars-core/src/frame/dataframe.rs:1-1]() |
| **Series** | A type-agnostic one-column data structure wrapping a `ChunkedArray` via `SeriesTrait`. | [crates/polars-core/src/series/mod.rs:149-152]() |
| **ChunkedArray** | The underlying typed storage for a `Series`, composed of one or more Arrow arrays ("chunks") to enable efficient zero-copy concatenations and appends. | [crates/polars-core/src/chunked_array/mod.rs:1-1]() |
| **AnyValue** | A zero-copy dynamic enum representing a single scalar value of any Polars-supported type. | [crates/polars-core/src/datatypes/any_value.rs:1-1]() |
| **Schema** | An ordered mapping of column names (`PlSmallStr`) to their respective `DataType`. | [crates/polars-core/src/schema/mod.rs:1-1]() |

### Data Structure Hierarchy Diagram

This diagram illustrates how a `DataFrame` is composed of columns, series, chunked arrays, and Arrow memory buffers.

**Title: "DataEntityHierarchy"**
```mermaid
graph TD
    DF["DataFrame"] -->|"columns: Vec<Column>"| COL["Column"]
    COL -->|"as_materialized_series()"| S["Series"]
    S -->|"Arc<dyn SeriesTrait>"| ST["SeriesTrait"]
    ST -->|"ChunkedArray<T>"| CA["ChunkedArray"]
    CA -->|"chunks: Vec<ArrayRef>"| AR["ArrayRef(Arrow)"]
```
Sources: [crates/polars-core/src/frame/dataframe.rs:1-1](), [crates/polars-core/src/series/mod.rs:149-152]()

---

## Query Engine and Planning Terminology

Polars transforms declarative lazy queries through multiple compilation and optimization phases.

### Plan Types and Representations
*   **DslPlan (Logical Plan):** The initial unoptimized logical plan representation generated directly from the user's Lazy API method calls. [crates/polars-plan/src/dsl/plan.rs:1-1]()
*   **IR (Intermediate Representation):** An optimized logical plan structure where nodes are stored inside an `Arena` to ensure efficient traversal, deduplication, and optimization passes. Also historically referred to as ALP (Arena Logical Plan). [crates/polars-plan/src/plans/mod.rs:1-1]()
*   **PhysNode (Physical Plan Node):** A node in the physical execution graph, specifying concrete algorithms (e.g., `HashJoin` vs `MergeJoin`) for execution engines. [crates/polars-stream/src/physical_plan/mod.rs:73-81]()

### Optimization and Execution Concepts
*   **OptFlags:** Bitflags representing enabled/disabled query optimizations (e.g., projection pushdown, predicate pushdown, common subplan elimination). [crates/polars-lazy/src/frame/mod.rs:40-40]()
*   **Pushdown:** An optimization strategy that moves filters (`Predicate Pushdown`) or column selections (`Projection Pushdown`) down the execution tree closer to the data source to minimize memory footprint. [crates/polars-lazy/src/frame/mod.rs:150-174]()
*   **Arena:** An arena memory allocator (`Arena<T>`) used to store syntax trees, expressions (`AExpr`), and logical IR nodes compactly, avoiding pointer chasing and stack overflow. [polars-utils/src/arena.rs:1-1]()
*   **Morsel:** A small, fixed-size batch of rows (typically around 10k rows) processed as the fundamental unit of work across the streaming engine's thread pool. [crates/polars-stream/src/morsel.rs:34-34]()
*   **Hive Partitioning:** A directory-based dataset partitioning scheme where directory path key-values (e.g., `/year=2024/month=05/`) are automatically extracted and injected as columns during scans. [crates/polars-plan/src/plans/hive.rs:1-1]()

### Query Compilation Flow Diagram

This diagram maps natural language query building to internal Rust query compilation entities.

**Title: "QueryCompilationFlow"**
```mermaid
graph LR
    User["LazyFrame"] -->|"lazy()"| DSL["DslPlan"]
    DSL -->|"to_alp()"| IR["IR(Arena-based)"]
    IR -->|"OptimizationPasses"| OIR["OptimizedIR"]
    OIR -->|"lower_ir()"| PN["PhysNode"]
    PN -->|"physical_plan_to_graph()"| G["Graph(Executable)"]
```
Sources: [crates/polars-lazy/src/frame/mod.rs:52-61](), [crates/polars-stream/src/physical_plan/lower_ir.rs:165-175](), [crates/polars-stream/src/physical_plan/to_graph.rs:79-83]()

---

## Expression System

The Expression DSL allows users to construct composable column transformations.

*   **Expr:** The user-facing expression enum representing operations like `col("a").sum()`. [crates/polars-plan/src/dsl/expr.rs:1-1]()
*   **AExpr (Arena Expression):** The internal, arena-allocated representation of an expression used during planning and optimization. [crates/polars-plan/src/plans/aexpr/mod.rs:1-1]()
*   **Elementwise:** An expression or operation that can be executed independently on each row without requiring context from neighboring rows (e.g., `abs`, `cast`). [crates/polars-stream/src/physical_plan/lower_expr.rs:105-141]()
*   **Type Coercion:** The automatic casting of operands to a common supertype during expression evaluation (e.g., combining `Int32` and `Float64` yields `Float64`). [crates/polars-core/src/utils/supertype.rs:1-1]()

---

## Type System

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DataType** | The central enum defining all supported Polars data types (Primitives, Temporal, Nested, Categorical, etc.). | [crates/polars-core/src/datatypes/dtype.rs:92-151]() |
| **Field** | A metadata record binding a column name (`PlSmallStr`) to a `DataType`. | [crates/polars-core/src/datatypes/field.rs:1-1]() |
| **Supertype** | The narrowest common data type to which two distinct types can be safely cast without loss of general representation. | [crates/polars-core/src/utils/supertype.rs:1-1]() |
| **Logical Type** | High-level types that share a primitive physical layout in memory (e.g., `Date` is physically stored as an `Int32` number of days since epoch). | [crates/polars-core/src/datatypes/dtype.rs:117-126]() |

Sources: [crates/polars-core/src/datatypes/dtype.rs:92-151](), [crates/polars-core/src/datatypes/field.rs:1-1]()

---

## Internal Abbreviations and Jargon

*   **ALP:** Arena Logical Plan (synonymous with `IR`). [crates/polars-lazy/src/frame/mod.rs:214-214]()
*   **CSE:** Common Subexpression Elimination (an optimization pass that identifies and deduplicates identical sub-expressions or subplans). [crates/polars-lazy/src/frame/mod.rs:193-205]()
*   **FFI:** Foreign Function Interface, used for zero-copy data interchange via the Arrow PyCapsule protocol between Python, Rust, and external libraries. [crates/polars-ffi/src/lib.rs:1-1]()
*   **UDF:** User-Defined Function, allowing custom Python or Rust code to be executed on Series or DataFrames. [crates/polars-plan/src/plans/mod.rs:18-18]()
*   **IDX_DTYPE:** The default integer data type used for internal indexing and grouping (configured as either `UInt32` or `UInt64` depending on compilation features like `bigidx`). [crates/polars-core/src/datatypes/dtype.rs:1-1]()

Sources: [crates/polars-lazy/src/frame/mod.rs:193-205](), [crates/polars-core/src/datatypes/dtype.rs:1-1]()