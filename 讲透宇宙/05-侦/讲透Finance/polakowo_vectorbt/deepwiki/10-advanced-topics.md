<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 10 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/indicators/factory.py](vectorbt/indicators/factory.py)
- [vectorbt/portfolio/base.py](vectorbt/portfolio/base.py)

</details>



This document covers advanced techniques for extending and optimizing vectorbt. It provides an overview of the main extensibility points and performance optimization strategies available to users who need to go beyond the built-in functionality.

For basic usage of indicators, signals, and portfolio simulation, see [Indicators](#3), [Signals](#4), and [Portfolio Simulation](#5). This page focuses on customizing and extending these systems.

## Purpose and Scope

This page introduces the five primary areas of customization in vectorbt:

1.  **Custom Indicators**: Building technical indicators beyond the built-in set
2.  **Custom Signals**: Creating signal generators with custom logic
3.  **Custom Order Functions**: Implementing complex, state-dependent trading logic
4.  **Custom Records and Metrics**: Extending the analysis framework
5.  **Performance Optimization**: Strategies for maximizing computational efficiency

Each topic is covered in detail in the corresponding sub-page. This overview explains how these extensibility points fit into the overall architecture and when to use each approach.

## Extensibility Architecture Overview

vectorbt provides multiple levels of customization, each suited to different use cases. The following diagram maps the main extensibility points to their corresponding code entities:

### Extensibility Points and Code Entities

**Mapping user extension patterns to core framework classes and integration points**

```mermaid
graph TB
    subgraph "User-Defined Extensions"
        CustomInd["apply_func_nb / custom_func\nIndicatorFactory.from_apply_func\nIndicatorFactory.from_custom_func"]
        CustomSig["entry_choice_func / exit_choice_func\nSignalFactory.from_choice_func"]
        CustomOrder["order_func_nb\nPortfolio.from_order_func"]
        CustomRec["Custom record_dt\nCustom Records subclass\nStatsBuilderMixin.metrics"]
        PerfTech["run_unique / cache_func\nflex_2d / flex_select_auto_nb\n@cached_method / @cached_property"]
    end

    subgraph "Core Framework Classes"
        IndFactory["IndicatorFactory\n[vectorbt/indicators/factory.py]()"]
        SigFactory["SignalFactory\n[vectorbt/signals/factory.py]()"]
        SimEngine["simulate_nb\n[vectorbt/portfolio/nb.py]()"]
        RecordsBase["Records\n[vectorbt/records/base.py]()"]
        CacheSys["@cached_method / @cached_property\n[vectorbt/utils/decorators.py]()"]
    end

    subgraph "Internal Integration Points"
        RunPipeline["run_pipeline\nparam broadcasting + caching\n[vectorbt/indicators/factory.py]()"]
        OrderExec["execute_order_nb\n[vectorbt/portfolio/nb.py]()"]
        FieldConfig["field_config\n@attach_fields\n[vectorbt/records/decorators.py]()"]
        FlexSelect["flex_select_auto_nb\n[vectorbt/base/reshape_fns.py]()"]
    end

    CustomInd --> IndFactory
    IndFactory --> RunPipeline
    RunPipeline --> FlexSelect

    CustomSig --> SigFactory
    SigFactory --> RunPipeline

    CustomOrder --> SimEngine
    SimEngine --> OrderExec
    OrderExec --> FlexSelect

    CustomRec --> RecordsBase
    RecordsBase --> FieldConfig

    PerfTech --> CacheSys
    PerfTech --> FlexSelect
```

Sources: [vectorbt/indicators/factory.py:1-176](), [vectorbt/signals/factory.py](), [vectorbt/portfolio/nb.py](), [vectorbt/records/base.py](), [vectorbt/records/decorators.py](), [vectorbt/utils/decorators.py]()

### Extension Method Selection Guide

| Requirement | Extension Method | Key Classes/Functions |
|---|---|---|
| Custom technical indicator with parameters | Custom Indicator | `IndicatorFactory.from_apply_func`, `from_custom_func` |
| Shared expensive sub-computation across params | Indicator Caching | `cache_func` in `from_apply_func` |
| Signal generation with custom logic | Custom Signal | `SignalFactory.from_choice_func` + `entry_choice_func` |
| State-dependent, event-driven order placement | Custom Order Function | `Portfolio.from_order_func` + `order_func_nb` |
| Track intermediate simulation data | Custom Records | Custom `record_dt` + `Records` subclass |
| Add domain-specific performance metrics | Custom Metrics | `StatsBuilderMixin` + `metrics` property |
| Add custom visualization subplots | Custom Plots | `PlotsBuilderMixin` + `subplots` property |
| Reduce repeated parameter computation | Deduplication | `run_unique=True` |
| Reduce memory for large parameter grids | Flexible Indexing | `pass_flex_2d=True` + `flex_select_auto_nb` |

Sources: [vectorbt/indicators/factory.py:1-176](), [vectorbt/portfolio/base.py:1-144](), [vectorbt/records/base.py]()

## Custom Indicators

The `IndicatorFactory` class enables creation of custom technical indicators that integrate seamlessly with vectorbt's parameter broadcasting and caching systems.

### Key Concepts

-   **Apply Function Pattern**: Use `from_apply_func` for indicators with a two-phase cache/apply pattern.
-   **Custom Function Pattern**: Use `from_custom_func` for indicators requiring full control over execution.
-   **Parameter Broadcasting**: Automatic broadcasting of parameters across time series data.
-   **Flexible Indexing**: Memory-efficient parameter handling with `flex_2d`.

### Code Entry Points

**Custom indicator creation flow via `IndicatorFactory`**

```mermaid
graph LR
    User["User Code"] --> FromApply["IndicatorFactory.from_apply_func"]
    User --> FromCustom["IndicatorFactory.from_custom_func"]
    User --> FromTalib["IndicatorFactory.from_talib"]

    FromApply --> RunPipe["run_pipeline\n[vectorbt/indicators/factory.py]()"]
    FromCustom --> RunPipe
    FromTalib --> FromApply

    RunPipe --> CacheFunc["cache_func\n(Numba-compiled)\ncalled once before apply"]
    RunPipe --> ApplyFunc["apply_func_nb\n(Numba-compiled)\ncalled per parameter combo"]

    CacheFunc --> CacheDict["cache_dict\npassed to apply_func_nb"]
    ApplyFunc --> Results["Indicator output arrays\nwrapped in pandas via ArrayWrapper"]
```

Key parameter options confirmed in `from_apply_func`:

| Parameter | Purpose |
|---|---|
| `cache_func` | Called once before apply loop; results passed to `apply_func_nb` |
| `param_settings` | Per-parameter config: `is_array_like`, `bc_to_input`, `per_column` |
| `in_output_names` | Names of arrays modified in-place by the apply function |
| `in_output_settings` | Per-in-output config: `dtype` |
| `attr_settings` | Custom plot/stats definitions |
| `run_unique` | Deduplicate parameter combos before running |
| `pass_flex_2d` | Pass `flex_2d` flag for memory-efficient parameter selection |

Sources: [vectorbt/indicators/factory.py:1-176]()

### When to Use Custom Indicators

-   Implement proprietary technical indicators.
-   Combine multiple indicators into a single calculation.
-   Optimize indicator calculation with Numba.
-   Integrate indicators from external libraries.

**Detailed coverage**: For details, see [Creating Custom Indicators](#10.1).

Sources: [vectorbt/indicators/factory.py:4-120]()

## Custom Signals

`SignalFactory` extends the indicator factory pattern to generate entry/exit signals with custom decision logic. It is the signal-specialized counterpart of `IndicatorFactory`.

### Key Concepts

-   **Signal Generation**: Produce boolean arrays indicating entry/exit points.
-   **Choice Functions**: Numba-compiled functions (`entry_choice_func`, `exit_choice_func`) that return arrays of selected indices.
-   **Ranking and Filtering**: Built-in methods for signal post-processing.
-   **Stop Integration**: Automatic integration with stop loss/take profit mechanisms.

### Code Entry Points

**Signal generation flow via `SignalFactory.from_choice_func`**

```mermaid
graph TB
    User["User Code"] --> SigFactory["SignalFactory"]

    SigFactory --> FromChoice["SignalFactory.from_choice_func"]

    FromChoice --> EntryCF["entry_choice_func\n@njit decorated\nreturns row indices"]
    FromChoice --> ExitCF["exit_choice_func\n@njit decorated\nreturns row indices"]

    EntryCF --> GenerateNb["generate_nb\n[vectorbt/signals/nb.py]()"]
    ExitCF --> GenerateNb

    GenerateNb --> BoolArrays["entries: bool ndarray\nexits: bool ndarray"]

    BoolArrays --> Portfolio["Portfolio.from_signals\n[vectorbt/portfolio/base.py]()"]
```

The `entry_kwargs` and `exit_kwargs` dicts (with keys like `wait`) are forwarded to the respective choice functions at each iteration.

### When to Use Custom Signals

-   Implement complex entry/exit criteria.
-   Combine multiple signal sources.
-   Create parameterized signal strategies.
-   Integrate with custom indicators.

**Detailed coverage**: For details, see [Creating Custom Signals](#10.2).

Sources: [vectorbt/signals/factory.py](), [vectorbt/signals/nb.py]()

## Custom Order Functions

The `Portfolio.from_order_func` method provides maximum flexibility by allowing fully custom order generation logic using Numba callbacks.

### Key Concepts

-   **Event-Driven Simulation**: Process orders as data arrives (bar-by-bar).
-   **Callback Functions**: Multiple callback types for different simulation phases.
-   **Context Objects**: Access to current portfolio state and market data.
-   **Flexible Orders**: Support for multiple orders per bar.

### Callback Structure

```mermaid
graph TB
    Start["simulate_nb begins<br/>[vectorbt/portfolio/nb.py]()"] --> PreSim["pre_sim_func_nb<br/>Initialize simulation state"]

    PreSim --> GroupLoop["For each group"]
    GroupLoop --> PreGroup["pre_group_func_nb<br/>Pre-process group"]

    PreGroup --> RowLoop["For each row/timestamp"]
    RowLoop --> PreSeg["pre_segment_func_nb<br/>Pre-process row segment"]

    PreSeg --> ColLoop["For each column"]
    ColLoop --> OrderFunc["order_func_nb<br/>Generate Order"]

    OrderFunc --> ExecOrder["execute_order_nb<br/>[vectorbt/portfolio/nb.py]()"]
    ExecOrder --> PostOrder["post_order_func_nb<br/>Post-process order"]

    PostOrder --> ColLoop
    ColLoop --> PostSeg["post_segment_func_nb<br/>Post-process segment"]
    PostSeg --> RowLoop

    RowLoop --> PostGroup["post_group_func_nb<br/>Post-process group"]
    PostGroup --> GroupLoop

    GroupLoop --> PostSim["post_sim_func_nb<br/>Finalize simulation"]
    PostSim --> Return["Return Portfolio"]
```

Sources: [vectorbt/portfolio/nb.py](), [vectorbt/portfolio/base.py:142-144]()

### Order Context

The `order_func_nb` receives an `OrderContext` object providing access to:

| Field | Description | Code Reference |
|-------|-------------|----------------|
| `c.i` | Current timestamp index | [vectorbt/portfolio/enums.py]() |
| `c.col` | Current column index | [vectorbt/portfolio/enums.py]() |
| `c.close[c.i, c.col]` | Current closing price | [vectorbt/portfolio/nb.py]() |
| `c.cash_now` | Current cash balance | [vectorbt/portfolio/enums.py]() |
| `c.position_now` | Current position | [vectorbt/portfolio/enums.py]() |
| `c.val_price_now` | Current valuation price | [vectorbt/portfolio/enums.py]() |
| `c.value_now` | Current portfolio value | [vectorbt/portfolio/enums.py]() |

Sources: [vectorbt/portfolio/enums.py]()

### When to Use Custom Order Functions

-   Implement complex state-dependent strategies.
-   Track custom metrics during simulation.
-   Generate multiple orders per timestamp.
-   Implement custom order sizing logic.

**Detailed coverage**: For details, see [Custom Order Logic with order_func_nb](#10.3).

Sources: [vectorbt/portfolio/base.py:142-144](), [vectorbt/portfolio/nb.py]()

## Custom Records and Metrics

vectorbt's records system can be extended to track custom simulation data and define custom performance metrics.

### Records Extension

**Custom records flow: from dtype definition to accessor methods**

```mermaid
graph LR
    CustomDT["Custom record_dt\nnp.dtype definition"] --> FillFunc["Numba fill function\nPopulates structured array\nduring simulation"]

    FillFunc --> RecArray["Structured NumPy array\nrecords_arr"]

    RecArray --> CustomRec["Custom Records subclass\nextends Records\n[vectorbt/records/base.py]()"]

    CustomRec --> AttachFields["@attach_fields\n[vectorbt/records/decorators.py]()"]
    CustomRec --> FieldConf["@override_field_config\n[vectorbt/records/decorators.py]()"]

    AttachFields --> Methods["Field accessor methods:\n.map_field(), .reduce()\nMappedArray results"]
    FieldConf --> Methods
```

Sources: [vectorbt/records/base.py](), [vectorbt/records/decorators.py](), [vectorbt/portfolio/logs.py]()

### Metrics and Plots Extension

Custom metrics are defined by adding entries to the `metrics` property, and custom subplots via the `subplots` property. Both are enabled through `StatsBuilderMixin` and `PlotsBuilderMixin`.

| Field | Purpose | Example |
|---|---|---|
| `calc_func` | Metric calculation logic | `lambda self, group_by: self.total_return(group_by=group_by)` |
| `agg_func` | Aggregation across columns | `np.mean`, `np.max` |
| `tags` | Metric categorization for filtering | `['returns', 'performance']` |
| `title` | Display name in `stats()` output | `'Total Return [%]'` |
| `check_is_not_grouped` | Conditional inclusion flag | Omit metric when grouped |

Sources: [vectorbt/portfolio/base.py](), [vectorbt/generic/stats_builder.py](), [vectorbt/generic/plots_builder.py]()

### When to Use Custom Records/Metrics

-   Track intermediate simulation state.
-   Record custom order information.
-   Implement domain-specific metrics.
-   Extend statistics reporting.

**Detailed coverage**: For details, see [Extending Records and Metrics](#10.4).

Sources: [vectorbt/records/base.py](), [vectorbt/portfolio/logs.py]()

## Performance Optimization

vectorbt provides several mechanisms for optimizing computational performance, particularly important when backtesting large parameter grids or high-frequency data.

### Optimization Strategies

```mermaid
graph TB
    subgraph "Compilation"
        Numba["Numba @njit<br/>JIT compilation to native code"]
        FastMath["fastmath=True<br/>Relaxed floating-point"]
        Parallel["parallel=True<br/>Auto-parallelization"]
    end

    subgraph "Memory Management"
        FlexIdx["flex_2d parameter<br/>Avoid array broadcasting"]
        FlexSel["flex_select_auto_nb<br/>[vectorbt/base/reshape_fns.py]()"]
        InPlace["In-place outputs<br/>Pre-allocated arrays"]
    end

    subgraph "Caching"
        CacheDec["@cached_method<br/>@cached_property"]
        CacheCond["CacheCondition<br/>[vectorbt/utils/decorators.py]()"]
        CacheConf["settings.caching<br/>[vectorbt/_settings.py]()"]
    end

    subgraph "Vectorization"
        BroadParam["Parameter broadcasting<br/>Single execution"]
        ApplyComb["apply_and_concat<br/>Batch processing"]
    end

    Numba --> FastCode["Fast Execution"]
    FlexIdx --> FastCode
    CacheDec --> FastCode
    BroadParam --> FastCode
```

Sources: [vectorbt/portfolio/nb.py](), [vectorbt/indicators/factory.py:1-176](), [vectorbt/_settings.py]()

### Performance Best Practices

| Technique | Use Case | Performance Impact |
|-----------|----------|-------------------|
| Numba compilation | Loops, numerical computation | 10-100x speedup |
| Flexible indexing | Large parameter grids | Reduced memory usage |
| Caching | Repeated calculations | Avoid recomputation |
| Parameter broadcasting | Multiple strategy variants | Single simulation pass |
| In-place outputs | Large result arrays | Lower memory footprint |
| Ray parallelization | Independent parameter sets | Linear scaling with cores |

Sources: [vectorbt/portfolio/nb.py](), [vectorbt/portfolio/base.py:1-144]()

### When to Optimize

-   Parameter grids with >100 combinations.
-   High-frequency data (tick/minute bars).
-   Complex custom indicators or order functions.
-   Large-scale portfolio optimization.
-   Memory-constrained environments.

**Detailed coverage**: For details, see [Performance Optimization Techniques](#10.5).

Sources: [vectorbt/portfolio/base.py:1-144]()

## Extension Workflow

The following diagram shows how the different extension points work together in a typical custom strategy implementation:

### End-to-End Custom Strategy Flow

```mermaid
graph TB
    Data["Price Data<br/>OHLCV DataFrame"] --> CustomInd["Custom Indicator<br/>IndicatorFactory.from_apply_func"]

    CustomInd --> IndOutput["Indicator Outputs<br/>e.g., custom_signal"]

    IndOutput --> CustomSig["Custom Signal Generator<br/>SignalFactory + choice_func_nb"]

    CustomSig --> Signals["Entry/Exit Signals<br/>Boolean arrays"]

    Signals --> Decision{"Need complex<br/>order logic?"}

    Decision -->|No| FromSig["Portfolio.from_signals<br/>[vectorbt/portfolio/base.py]()"]
    Decision -->|Yes| CustomFunc["Portfolio.from_order_func<br/>[vectorbt/portfolio/base.py]()"]

    CustomFunc --> OrderFunc["order_func_nb<br/>Custom order generation"]

    FromSig --> Portfolio["Portfolio object"]
    OrderFunc --> Portfolio

    Portfolio --> Analysis["Standard Analysis<br/>.orders, .trades, .stats()"]
    Portfolio --> CustomRec["Custom Records<br/>Track additional data"]
    Portfolio --> CustomMetric["Custom Metrics<br/>Domain-specific KPIs"]

    CustomRec --> Enhanced["Enhanced Analysis"]
    CustomMetric --> Enhanced
```

Sources: [vectorbt/indicators/factory.py:1-176](), [vectorbt/portfolio/base.py:1-144]()

This workflow demonstrates how custom components integrate with vectorbt's core systems. The flexibility of the extension points allows users to start with simple customizations and progressively add complexity as needed.

## Summary

vectorbt's extensibility architecture provides multiple levels of customization:

1.  **Indicators**: Extend via `IndicatorFactory` for custom technical calculations.
2.  **Signals**: Extend via `SignalFactory` for custom entry/exit logic.
3.  **Orders**: Extend via `order_func_nb` for complex state-dependent strategies.
4.  **Records**: Extend via custom `record_dt` for additional tracking.
5.  **Metrics**: Extend via `metrics` property for custom analysis.

Each extension point is documented in detail in the corresponding sub-page. For most use cases, the recommended progression is:

1.  Start with custom indicators if needed (For details, see [Creating Custom Indicators](#10.1)).
2.  Add custom signals if the built-in signal methods are insufficient (For details, see [Creating Custom Signals](#10.2)).
3.  Use custom order functions only when signals cannot express the strategy (For details, see [Custom Order Logic with order_func_nb](#10.3)).
4.  Extend records and metrics to enhance analysis (For details, see [Extending Records and Metrics](#10.4)).
5.  Apply performance optimizations as needed (For details, see [Performance Optimization Techniques](#10.5)).

Sources: [vectorbt/indicators/factory.py:4-24](), [vectorbt/portfolio/base.py:33-64](), [vectorbt/portfolio/nb.py]()

---

