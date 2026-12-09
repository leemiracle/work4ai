<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 6 Next-Generation APIs · fetched 2026-11-28 -->

# Next-Generation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/future_examples/future_dashboads.ipynb](examples/future_examples/future_dashboads.ipynb)
- [examples/future_examples/list_metrics.ipynb](examples/future_examples/list_metrics.ipynb)
- [examples/future_examples/metric_workbench.ipynb](examples/future_examples/metric_workbench.ipynb)
- [src/evidently/future/__init__.py](src/evidently/future/__init__.py)
- [src/evidently/future/datasets.py](src/evidently/future/datasets.py)
- [src/evidently/future/descriptors/__init__.py](src/evidently/future/descriptors/__init__.py)
- [src/evidently/future/generators/__init__.py](src/evidently/future/generators/__init__.py)
- [src/evidently/future/metric_types.py](src/evidently/future/metric_types.py)
- [src/evidently/future/metrics/__init__.py](src/evidently/future/metrics/__init__.py)
- [src/evidently/future/presets/__init__.py](src/evidently/future/presets/__init__.py)
- [src/evidently/future/report.py](src/evidently/future/report.py)
- [src/evidently/future/tests/__init__.py](src/evidently/future/tests/__init__.py)
- [tests/future/test_data_definition.py](tests/future/test_data_definition.py)

</details>



This document covers Evidently's next-generation API design, which provides improved type safety, better composability, and enhanced testing integration compared to the legacy APIs. The future APIs are designed to be more intuitive and offer better developer experience while maintaining backward compatibility.

For detailed information about the new metrics architecture, see [Future Metrics System](#6.1). For information about the current stable APIs and core concepts, see [Core Concepts](#3). For details about creating custom metrics and extensions using these APIs, see [Creating Custom Metrics and Tests](#9.1).

## API Architecture Overview

The next-generation APIs are organized around three core modules that provide enhanced versions of Evidently's fundamental components. These modules act as wrappers or updated interfaces for the core logic:

```mermaid
graph TD
    subgraph "Future API Modules"
        A["evidently.future.datasets"] --> B["evidently.core.datasets"]
        C["evidently.future.metric_types"] --> D["evidently.core.metric_types"]
        E["evidently.future.report"] --> F["evidently.core.report"]
    end
    
    subgraph "Core Entities"
        B --> G["Dataset"]
        B --> H["DataDefinition"]
        B --> I["Descriptor"]
        D --> J["Metric"]
        D --> K["SingleValueMetric"]
        D --> L["MetricResult"]
        F --> M["Report"]
        F --> N["Context"]
    end
    
    subgraph "System Logic"
        O["Type Safety"]
        P["Test Integration"]
        Q["Better Composability"]
        R["Automatic Inference"]
    end
    
    G --> O
    H --> R
    J --> P
    K --> Q
```

**Next-Gen API Component Mapping**

Sources: [src/evidently/future/datasets.py:1-2](), [src/evidently/future/metric_types.py:1-2](), [src/evidently/future/report.py:1-2]()

## Enhanced Dataset System

The next-generation dataset system provides improved data handling with automatic type inference, better column mapping, and support for descriptors that can generate derived features.

### Dataset Creation and Data Definition

The `Dataset.from_pandas()` method [src/evidently/core/datasets.py:137-137]() with `DataDefinition` [src/evidently/core/datasets.py:10-10]() provides a more structured approach to data handling. It replaces the legacy `ColumnMapping` with a more robust definition of numerical, categorical, and text columns, as well as task-specific configurations like `BinaryClassification`.

```mermaid
graph LR
    subgraph "Input Layer"
        A["pandas.DataFrame"]
        B["DataDefinition"]
        C["Descriptor List"]
    end
    
    subgraph "Core Logic (evidently.core.datasets)"
        D["infer_column_type()"]
        E["ServiceColumns"]
        F["Dataset.from_pandas()"]
    end
    
    subgraph "Result Space"
        G["Dataset Object"]
        H["Dataset.as_dataframe()"]
        I["dataset.data_definition"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
    G --> I
```

**Dataset Creation Pipeline**

The system supports automatic column type inference via `infer_column_type` [src/evidently/core/datasets.py:13-13]():

| Data Pattern | Inferred Type | Example |
|--------------|---------------|---------|
| Continuous numeric values | `ColumnType.Numerical` | `[0.1, 0.2, 0.3]` |
| Large integer sequences | `ColumnType.Numerical` | `[0, 1, 2, ... 10]` |
| Small unique integer sets | `ColumnType.Categorical` | `[0, 1, 0, 1]` |
| Boolean values | `ColumnType.Categorical` | `[True, False]` |
| Datetime objects | `ColumnType.Datetime` | `pd.to_datetime(...)` |
| Long unique strings | `ColumnType.Text` | Sentences or IDs |

Sources: [tests/future/test_data_definition.py:17-34](), [examples/future_examples/list_metrics.ipynb:47-61]()

### Descriptors and Feature Generation

Descriptors enable automatic feature generation from existing columns during dataset initialization. The system supports both built-in descriptors like `TextLength` and custom ones via `CustomColumnDescriptor` [examples/future_examples/metric_workbench.ipynb:122-124]().

Sources: [examples/future_examples/list_metrics.ipynb:57-61](), [examples/future_examples/metric_workbench.ipynb:49-57](), [examples/future_examples/metric_workbench.ipynb:134-142]()

## Next-Generation Metrics System

The enhanced metrics system provides better type safety and integrated testing through a redesigned class hierarchy. For a deep dive into the separation of metrics and calculations, see [Future Metrics System](#6.1).

### Metric Class Hierarchy

The new system separates the definition of a metric from its calculation logic:
- `Metric`: Defines what to calculate [src/evidently/core/metric_types.py:22-22]().
- `SingleValueCalculation`: Contains the logic for metrics that return a single scalar [src/evidently/core/metric_types.py:26-26]().
- `MetricResult`: The structured output of a calculation [src/evidently/core/metric_types.py:24-24]().

### Integrated Testing Framework

The new metrics system includes built-in test support. Metrics can define `_default_tests()` or be wrapped in `BoundTest` objects to associate them with conditions like `lte` (less than or equal) [examples/future_examples/list_metrics.ipynb:220-220]().

Sources: [examples/future_examples/metric_workbench.ipynb:13-29](), [examples/future_examples/list_metrics.ipynb:240-263]()

## Enhanced Report System

The next-generation report system provides improved execution with better context management and enhanced snapshot handling.

### Report Execution Flow

Reports are now run by passing a `Dataset` object to the `Report.run()` method. This process initializes a `Context` [src/evidently/core/report.py:197-199]() which manages dataset access and calculation caching.

```mermaid
graph TD
    subgraph "Report Setup"
        A["Report([MetricList])"]
    end
    
    subgraph "Execution (Report.run)"
        B["Context.init_dataset()"]
        C["Metric.call(context)"]
        D["MetricCalculation.calculate()"]
    end
    
    subgraph "Artifacts"
        E["Snapshot"]
        F["snapshot_v2_to_v1()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Next-Gen Report Execution**

Sources: [examples/future_examples/list_metrics.ipynb:146-152](), [examples/future_examples/list_metrics.ipynb:197-204](), [examples/future_examples/future_dashboads.ipynb:46-49]()

## Migration Path and Compatibility

The future APIs maintain backward compatibility while providing a clear migration path. A key utility for integration with existing monitoring dashboards is `snapshot_v2_to_v1`, which converts the new snapshot format into the legacy format used by the current `Workspace` and `Project` UI [examples/future_examples/future_dashboads.ipynb:27-28](), [examples/future_examples/future_dashboads.ipynb:49-49]().

| Legacy API | Future API | Enhancement |
|------------|------------|-------------|
| `ColumnMapping` | `DataDefinition` | Better type safety, automatic inference |
| Manual test definition | Integrated tests | Built-in test support on metrics |
| Basic metric classes | `SingleValueMetric` | Improved inheritance, better structure |
| Static snapshots | Snapshot V2 | Improved serialization and UI compatibility |

Sources: [src/evidently/future/metric_types.py:1-2](), [src/evidently/future/report.py:1-2](), [src/evidently/future/datasets.py:1-2](), [examples/future_examples/future_dashboads.ipynb:46-54]()

---

