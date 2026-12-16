<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 9 Query Optimization · fetched 2026-11-19 -->

# Query Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_enum_util.py](scripts/generate_enum_util.py)
- [src/common/enum_util.cpp](src/common/enum_util.cpp)
- [src/common/enums/optimizer_type.cpp](src/common/enums/optimizer_type.cpp)
- [src/include/duckdb/common/enum_util.hpp](src/include/duckdb/common/enum_util.hpp)
- [src/include/duckdb/common/enums/checkpoint_abort.hpp](src/include/duckdb/common/enums/checkpoint_abort.hpp)
- [src/include/duckdb/common/enums/metric_type.hpp](src/include/duckdb/common/enums/metric_type.hpp)
- [src/include/duckdb/common/enums/optimizer_type.hpp](src/include/duckdb/common/enums/optimizer_type.hpp)
- [src/include/duckdb/execution/operator/join/join_filter_pushdown.hpp](src/include/duckdb/execution/operator/join/join_filter_pushdown.hpp)
- [src/include/duckdb/optimizer/join_filter_pushdown_optimizer.hpp](src/include/duckdb/optimizer/join_filter_pushdown_optimizer.hpp)
- [src/include/duckdb/optimizer/rule/list.hpp](src/include/duckdb/optimizer/rule/list.hpp)
- [src/optimizer/CMakeLists.txt](src/optimizer/CMakeLists.txt)
- [src/optimizer/join_filter_pushdown_optimizer.cpp](src/optimizer/join_filter_pushdown_optimizer.cpp)
- [src/optimizer/optimizer.cpp](src/optimizer/optimizer.cpp)
- [src/optimizer/rule/CMakeLists.txt](src/optimizer/rule/CMakeLists.txt)
- [test/optimizer/pushdown/join_filter_pushdown_right_anti.test](test/optimizer/pushdown/join_filter_pushdown_right_anti.test)
- [test/sql/optimizer/secure_view_join_filter_pushdown.test](test/sql/optimizer/secure_view_join_filter_pushdown.test)
- [test/sql/pragma/profiling/test_all_profiling_settings.test](test/sql/pragma/profiling/test_all_profiling_settings.test)
- [test/sql/pragma/profiling/test_custom_profiling_optimizer_settings.test](test/sql/pragma/profiling/test_custom_profiling_optimizer_settings.test)
- [test/sql/pragma/profiling/test_custom_profiling_using_groups.test](test/sql/pragma/profiling/test_custom_profiling_using_groups.test)
- [test/sql/pragma/profiling/test_default_profiling_settings.test](test/sql/pragma/profiling/test_default_profiling_settings.test)
- [test/sql/storage/attach/attach_autocheckpoint_in_memory.test](test/sql/storage/attach/attach_autocheckpoint_in_memory.test)
- [test/sql/storage/attach/attach_autocheckpoint_propagation.test](test/sql/storage/attach/attach_autocheckpoint_propagation.test)
- [test/sql/storage/attach/attach_invalidation.test](test/sql/storage/attach/attach_invalidation.test)
- [test/sql/storage/attach/attach_invalidation_sibling_commit.test](test/sql/storage/attach/attach_invalidation_sibling_commit.test)
- [test/sql/storage/attach/attach_invalidation_sibling_rollback.test](test/sql/storage/attach/attach_invalidation_sibling_rollback.test)
- [test/sql/storage/checkpoint/initial_database_autocheckpoint_failure.test](test/sql/storage/checkpoint/initial_database_autocheckpoint_failure.test)

</details>



## Purpose and Scope

DuckDB’s query optimizer applies transformations to logical plans before physical planning and execution. This parent page maps the main optimization areas to their code entities and summarizes how they fit together; it does not document individual pass implementations. [src/optimizer/optimizer.cpp:70-73]()

The `Optimizer` class provides pass-level orchestration. It can skip passes according to optimizer settings, profile a pass when profiling is enabled, and verify the logical plan after a pass runs. [src/optimizer/optimizer.cpp:79-114]()

Sources: [src/optimizer/optimizer.cpp:70-73](), [src/optimizer/optimizer.cpp:79-114]()

## Subsystem Overview and Code Mapping

Optimization combines plan rewrites, predicate movement, join planning, and statistics propagation. The optimizer’s dependencies include implementations for filter pushdown, join-order optimization, and statistics propagation; the optimizer build also includes expression rewriting and related subsystems. [src/optimizer/optimizer.cpp:20-48](), [src/optimizer/CMakeLists.txt:37-64]()

**Optimizer Concepts and Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NC1["Optimizer pipeline"]
        NC2["Filter pushdown"]
        NC3["Join order optimization"]
        NC4["Statistics propagation and rewrites"]
    end

    subgraph "CodeEntitySpace"
        CC1["Optimizer"]
        CC2["FilterPushdown"]
        CC3["JoinOrderOptimizer"]
        CC4["StatisticsPropagator"]
    end

    NC1 -.-> CC1
    NC2 -.-> CC2
    NC3 -.-> CC3
    NC4 -.-> CC4
```

Sources: [src/optimizer/optimizer.cpp:20-48](), [src/optimizer/CMakeLists.txt:37-64]()

## 9.1. Optimizer Pipeline

The optimizer organizes transformations as passes, with `OptimizerType` identifying pass categories such as `EXPRESSION_REWRITER`, `FILTER_PUSHDOWN`, `JOIN_ORDER`, and `STATISTICS_PROPAGATION`. The `Optimizer`’s `RunOptimizer` wrapper checks whether a pass is disabled, starts a profiler timer when profiling is enabled, runs the callback, and verifies the plan when one is available. [src/include/duckdb/common/enums/optimizer_type.hpp:16-33](), [src/optimizer/optimizer.cpp:79-114]()

The optimizer’s registered pass names include column lifetime analysis, unused-column removal, top-N optimization, late materialization, and compressed materialization. For their sequencing and implementation details, see [Optimizer Pipeline](#9.1). [src/common/enums/optimizer_type.cpp:15-46](), [src/optimizer/CMakeLists.txt:20-68]()

**Pass Control and Profiling Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Pass execution"]
        NL2["Pass selection and naming"]
    end

    subgraph "CodeEntitySpace"
        CE1["Optimizer::RunOptimizer"]
        CE2["OptimizerType"]
        CE3["Optimizer::StartProfiler"]
    end

    NL1 -.-> CE1
    NL1 -.-> CE3
    NL2 -.-> CE2
```

Sources: [src/optimizer/optimizer.cpp:79-114](), [src/include/duckdb/common/enums/optimizer_type.hpp:16-33](), [src/common/enums/optimizer_type.cpp:15-46]()

## 9.2. Filter Pushdown and Filter Combiner

Filter optimization moves applicable predicates toward data sources, while the optimizer also includes filter pull-up, filter combination, and join-filter pushdown components. The build lists `filter_pushdown.cpp`, `filter_combiner.cpp`, and `join_filter_pushdown_optimizer.cpp` as optimizer components. [src/optimizer/CMakeLists.txt:39-47]()

Join-filter pushdown is a related mechanism: its interfaces describe scan targets and pushed columns, and distinguish filters that can reconstruct an expression from filters safe only in the storage domain. For details on these components and remote pushdown, see [Filter Pushdown and Filter Combiner](#9.2). [src/include/duckdb/execution/operator/join/join_filter_pushdown.hpp:30-63](), [src/optimizer/optimizer.cpp:65-68]()

Sources: [src/optimizer/CMakeLists.txt:39-47](), [src/include/duckdb/execution/operator/join/join_filter_pushdown.hpp:30-63](), [src/optimizer/optimizer.cpp:65-68]()

## 9.3. Join Order Optimization

Join planning is a distinct optimizer subsystem: `Optimizer` includes the join-order optimizer, and the optimizer build has a dedicated `join_order` subdirectory. The optimizer pass registry identifies this pass as `join_order` / `OptimizerType::JOIN_ORDER`. [src/optimizer/optimizer.cpp:25-28](), [src/optimizer/CMakeLists.txt:1-3](), [src/common/enums/optimizer_type.cpp:15-24]()

The join-order subsystem works alongside other join-related optimization components, including join-filter pushdown and build/probe-side optimization. For details on the join-order algorithm, estimates, and cost model, see [Join Order Optimization](#9.3). [src/optimizer/optimizer.cpp:9-10](), [src/optimizer/optimizer.cpp:25-28]()

Sources: [src/optimizer/optimizer.cpp:9-10](), [src/optimizer/optimizer.cpp:25-28](), [src/optimizer/CMakeLists.txt:1-3](), [src/common/enums/optimizer_type.cpp:15-24]()

## 9.4. Statistics Propagation and Rewrite Rules

Statistics propagation and expression rewriting are separate optimizer components that contribute to plan refinement. The optimizer includes `StatisticsPropagator` and `ExpressionRewriter` dependencies, and the build lists their implementation files. [src/optimizer/optimizer.cpp:41-42](), [src/optimizer/CMakeLists.txt:37-64]()

The pass registry names `statistics_propagation` and `expression_rewriter` among the optimizer categories. For details on the statistics model, rewrite rules, and unnest rewriting, see [Statistics Propagation and Rewrite Rules](#9.4). [src/common/enums/optimizer_type.cpp:15-28]()

Sources: [src/optimizer/optimizer.cpp:41-42](), [src/optimizer/CMakeLists.txt:37-68](), [src/common/enums/optimizer_type.cpp:15-28]()

---

