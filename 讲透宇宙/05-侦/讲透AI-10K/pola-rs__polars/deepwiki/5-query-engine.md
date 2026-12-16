<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 5 Query Engine · fetched 2026-11-19 -->

# Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-plan/src/frame/opt_state.rs](crates/polars-plan/src/frame/opt_state.rs)
- [crates/polars-plan/src/plans/expr_ir.rs](crates/polars-plan/src/plans/expr_ir.rs)
- [crates/polars-plan/src/plans/optimizer/mod.rs](crates/polars-plan/src/plans/optimizer/mod.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/utils.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/utils.rs)
- [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs](crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs)
- [crates/polars-plan/src/plans/optimizer/slice_pushdown_expr.rs](crates/polars-plan/src/plans/optimizer/slice_pushdown_expr.rs)
- [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs](crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs)
- [crates/polars-python/src/lazyframe/optflags.rs](crates/polars-python/src/lazyframe/optflags.rs)
- [crates/polars-stream/src/nodes/multiplexer.rs](crates/polars-stream/src/nodes/multiplexer.rs)
- [crates/polars-stream/src/nodes/negative_slice.rs](crates/polars-stream/src/nodes/negative_slice.rs)
- [py-polars/src/polars/lazyframe/opt_flags.py](py-polars/src/polars/lazyframe/opt_flags.py)
- [py-polars/tests/unit/lazyframe/test_optimizations.py](py-polars/tests/unit/lazyframe/test_optimizations.py)
- [py-polars/tests/unit/lazyframe/test_projections.py](py-polars/tests/unit/lazyframe/test_projections.py)
- [py-polars/tests/unit/operations/test_slice.py](py-polars/tests/unit/operations/test_slice.py)

</details>



The query engine is responsible for planning, optimizing, and executing queries in Polars. It transforms user-facing logical plans (`DslPlan`) into optimized intermediate representations (`IR`), generates physical execution plans, and dispatches execution to either the in-memory or streaming engine.

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:101-112]()

---

## 5.1. Query Planning and Optimization

Query planning and optimization involve converting high-level user queries into optimized execution graphs. The optimization framework operates on the Intermediate Representation (`IR`) via a `StackOptimizer` driven by `OptFlags` [crates/polars-plan/src/plans/optimizer/mod.rs:104-117, crates/polars-plan/src/frame/opt_state.rs:14-57](). Core passes include predicate pushdown, projection pushdown, slice pushdown, common subplan and subexpression elimination (CSE/CSPE), and join reordering [crates/polars-plan/src/plans/optimizer/mod.rs:13-24, crates/polars-plan/src/frame/opt_state.rs:14-57]().

For details on DslPlan to IR conversion, optimization passes, and optimization flags, see [Query Planning and Optimization](#5.1).

```mermaid
graph TD
    subgraph "Optimization Passes [crates/polars-plan/src/plans/optimizer/mod.rs]"
        Opt["optimize() [crates/polars-plan/src/plans/optimizer/mod.rs:104]"] --> PP["PredicatePushDown [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23]"]
        PP --> PrP["ProjectionPushDown [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40]"]
        PrP --> SP["SlicePushDown [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12]"]
        SP --> CSE["CommonSubExprOptimizer [crates/polars-plan/src/plans/optimizer/cse/]"]
    end
```
Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:104-117](), [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23-39](), [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40-42](), [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12-20](), [crates/polars-frame/src/opt_state.rs:14-57]()

---

## 5.2. Streaming Engine

The streaming execution engine provides morsel-based, out-of-core processing designed to handle datasets that exceed available RAM [crates/polars-stream/src/nodes/multiplexer.rs:4-13](). It constructs a dataflow graph of `ComputeNode` instances connected by typed channels, managing concurrency via `TaskScope` and supporting spilling intermediate states to disk [crates/polars-stream/src/nodes/multiplexer.rs:101-108]().

For details on morsel-based processing, streaming nodes, and out-of-core spilling, see [Streaming Engine](#5.2).

```mermaid
graph TD
    subgraph "Streaming Architecture [crates/polars-stream/src/]"
        Multiplexer["MultiplexerNode [crates/polars-stream/src/nodes/multiplexer.rs:24]"] --> Compute["ComputeNode [crates/polars-stream/src/nodes/multiplexer.rs:36]"]
        Compute --> Spill["SpillFrame [crates/polars-stream/src/nodes/multiplexer.rs:4]"]
    end
```
Sources: [crates/polars-stream/src/nodes/multiplexer.rs:4-40](), [crates/polars-stream/src/nodes/multiplexer.rs:101-108]()

---

## 5.3. Memory Engine

The in-memory execution engine materializes entire query results within RAM, offering simpler scheduling and lower overhead for datasets that fit comfortably in memory. It lowers the optimized `IR` plan into physical executors and node visitors, executing operations directly on `ChunkedArray`, `Series`, and `DataFrame` structures.

For details on the in-memory IR planner, executors, node visitors, and engine fallback mechanics, see [Memory Engine](#5.3).

```mermaid
graph TD
    subgraph "Memory Engine Pipeline"
        IRNode["Optimized IR"] --> Planner["IR Planner"]
        Planner --> Executors["Physical Executors"]
        Executors --> Materialize["DataFrame Result"]
    end
```
Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:101-112]()

---

