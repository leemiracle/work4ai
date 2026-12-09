<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 9 Developer Guide · fetched 2026-11-28 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/core/metric_types.py](src/evidently/core/metric_types.py)
- [src/evidently/metrics/column_statistics.py](src/evidently/metrics/column_statistics.py)
- [src/evidently/metrics/row_test_summary.py](src/evidently/metrics/row_test_summary.py)
- [src/evidently/presets/dataset_stats.py](src/evidently/presets/dataset_stats.py)
- [src/evidently/pydantic_utils.py](src/evidently/pydantic_utils.py)
- [tests/ui/test_dashboards.py](tests/ui/test_dashboards.py)
- [tests/utils/test_pydantic_utils.py](tests/utils/test_pydantic_utils.py)

</details>



This guide covers advanced topics for extending Evidently, including creating custom metrics, tests, and descriptors, understanding the core architecture, and integrating with Evidently's extensibility mechanisms. It is designed for developers who want to build custom components or contribute to the library.

For basic usage patterns, see [Core Concepts](#3). For creating and running reports and test suites, see [Reports](#3.2) and [Test Suites](#3.3).

## Core Architecture and Extensibility

### PolymorphicModel System
Evidently's extensibility is built on a polymorphic model system that enables type-safe serialization and dynamic class loading. This system allows the framework to reconstruct complex metric and test hierarchies from JSON snapshots.

**Core PolymorphicModel Architecture**
```mermaid
graph TD
    subgraph "Base Classes [src/evidently/pydantic_utils.py]"
        PolymorphicModel["PolymorphicModel"]
        EvidentlyBaseModel["EvidentlyBaseModel"]
        FrozenBaseModel["FrozenBaseModel"]
    end
    
    subgraph "Type Registration [src/evidently/pydantic_utils.py]"
        TYPE_ALIASES["TYPE_ALIASES"]
        LOADED_TYPE_ALIASES["LOADED_TYPE_ALIASES"]
        register_type_alias["register_type_alias()"]
        autoregister["@autoregister"]
    end
    
    subgraph "Extensible Components [src/evidently/core/metric_types.py]"
        Metric["Metric"]
        MetricResult["MetricResult"]
        MetricCalculation["MetricCalculationBase"]
    end
    
    PolymorphicModel -->|"extends"| EvidentlyBaseModel
    FrozenBaseModel -->|"extends"| EvidentlyBaseModel
    
    EvidentlyBaseModel -->|"extended by"| Metric
    EvidentlyBaseModel -->|"extended by"| MetricResult
    
    register_type_alias -->|"populates"| TYPE_ALIASES
    autoregister -->|"calls"| register_type_alias
    TYPE_ALIASES -->|"loaded into"| LOADED_TYPE_ALIASES
```

**Type Registration and Loading Process**
```mermaid
graph LR
    subgraph "Registration [src/evidently/pydantic_utils.py]"
        ClassDef["Class Definition"] 
        AutoRegister["@autoregister decorator"]
        TypeAlias["Config.type_alias"]
    end
    
    subgraph "Runtime Loading [src/evidently/_pydantic_compat.py]"
        JSONData["JSON with 'type' field"]
        parse_obj_as["parse_obj_as()"]
        ImportString["import_string()"]
        ClassInstance["Class Instance"]
    end
    
    ClassDef -->|"has"| TypeAlias
    ClassDef -->|"decorated with"| AutoRegister
    AutoRegister -->|"calls"| register_type_alias
    
    JSONData -->|"triggers"| parse_obj_as
    parse_obj_as -->|"calls"| ImportString
    ImportString -->|"creates"| ClassInstance
```

Sources: [src/evidently/pydantic_utils.py:81-122](), [src/evidently/pydantic_utils.py:132-180](), [src/evidently/pydantic_utils.py:197-210]()

### Execution Engine Architecture
Evidently uses a decoupled architecture where `Metric` classes define *what* to calculate (parameters), and `MetricCalculation` classes define *how* to calculate it.

**Calculation Pattern**
```mermaid
graph TD
    subgraph "Metric Definition [src/evidently/core/metric_types.py]"
        Metric["Metric[TResult]"]
        MetricConfig["MetricConfig"]
    end
    
    subgraph "Calculation Logic [src/evidently/core/metric_types.py]"
        MetricCalculation["MetricCalculationBase"]
        calculate_method["calculate()"]
    end
    
    subgraph "Data Context [src/evidently/core/report.py]"
        Context["Context"]
        Dataset["Dataset"]
    end
    
    Metric -->|"instantiates"| MetricCalculation
    MetricCalculation -->|"executes"| calculate_method
    calculate_method -->|"uses"| Dataset
    calculate_method -->|"stores results in"| Context
```

Sources: [src/evidently/core/metric_types.py:65-75](), [src/evidently/core/metric_types.py:335-375](), [src/evidently/core/metric_types.py:440-475]()

## Creating Custom Metrics and Tests

Custom metrics must properly integrate with Evidently's polymorphic type system and the Metric/Calculation/Result pattern. For a deep dive into implementation details, see [Creating Custom Metrics and Tests](#9.1).

### Metric Implementation Patterns

Evidently supports different metric types based on the expected output:
*   `SingleValueMetric`: Returns a single numeric or string value.
*   `ByLabelMetric`: Returns values mapped to specific labels (e.g., class-wise metrics).
*   `ColumnMetric`: Metrics scoped to a specific data column.

**Implementation Example: MinValue**
The `MinValue` metric follows the `SingleValueMetric` pattern.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Metric** | `MinValue` | Holds parameters like `column`. [src/evidently/metrics/column_statistics.py:130-138]() |
| **Calculation** | `MinValueCalculation` | Logic using `column.data.min()`. [src/evidently/metrics/column_statistics.py:141-146]() |
| **Result** | `SingleValue` | Standard result type for numeric outputs. [src/evidently/core/metric_types.py:204-212]() |

### Metric Containers and Presets
`MetricContainer` classes like `ValueStats` or `RowTestSummary` allow grouping multiple metrics into a single logical unit. They implement `generate_metrics()` to dynamically produce a list of metrics based on the data context.

Sources: [src/evidently/presets/dataset_stats.py:52-59](), [src/evidently/metrics/row_test_summary.py:20-26]()

## Core Internals

The core of Evidently handles data processing, Pydantic compatibility, and the transition between legacy and next-generation APIs. For details, see [Core Architecture and Internals](#9.2).

### Fingerprinting and Caching
The fingerprinting system enables efficient caching. Every `EvidentlyBaseModel` can generate a unique `Fingerprint` based on its parameters. If two metrics have the same fingerprint, Evidently can reuse previously calculated results.

Sources: [src/evidently/pydantic_utils.py:189-191](), [src/evidently/core/metric_types.py:446-449]()

### Data Handling with Dataset and DataDefinition
The `Dataset` class wraps underlying data (like Pandas or Spark) and provides a unified interface for metrics to access columns and metadata defined in the `DataDefinition`.

Sources: [src/evidently/core/datasets.py:1-50](), [src/evidently/core/metric_types.py:55-55]()

### Pydantic Compatibility Layer
Evidently maintains a compatibility layer (`evidently._pydantic_compat`) to support both Pydantic v1 and v2, ensuring that the library remains functional across different user environments while leveraging modern validation features.

Sources: [src/evidently/pydantic_utils.py:32-39]()

## Summary of Child Pages

*   **[Creating Custom Metrics and Tests](#9.1)**: Building custom metrics, tests, and descriptors with proper inheritance and registration. Covers the Metric/MetricCalculation/MetricResult pattern and the type alias registry.
*   **[Core Architecture and Internals](#9.2)**: Deep dive into execution engines, data processing pipeline, Pydantic utilities, serialization system, and internal APIs for advanced customization.

---

