<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 3 Core Concepts · fetched 2026-11-28 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/evidently/core/datasets.py](src/evidently/core/datasets.py)
- [src/evidently/core/report.py](src/evidently/core/report.py)
- [src/evidently/ui/__init__.py](src/evidently/ui/__init__.py)
- [src/evidently/ui/service/demo_projects/reviews.py](src/evidently/ui/service/demo_projects/reviews.py)
- [src/evidently/ui/workspace.py](src/evidently/ui/workspace.py)
- [tests/future/test_ui/test_workspace/test_local.py](tests/future/test_ui/test_workspace/test_local.py)

</details>



This page explains the fundamental concepts that form the backbone of Evidently, providing a solid foundation for users to understand how the system works. We cover the core data structures, components, and workflows that enable evaluation, testing, and monitoring of ML and LLM systems.

For installation instructions, see [Installation and Setup](#2). For more detailed explanations of specific concepts, refer to the child pages linked throughout this document.

## Data Input and Structure

Evidently's data model centers around the `Dataset` class and `DataDefinition` for specifying data structure and column roles.

### Core Data Classes

```mermaid
classDiagram
    class Dataset {
        +from_pandas(dataframe, data_definition, descriptors)
        +as_dataframe()
        +column(column_name)
        +add_descriptor(descriptor)
        +data_definition: DataDefinition
    }
    
    class DataDefinition {
        +numerical_columns: List[str]
        +categorical_columns: List[str] 
        +text_columns: List[str]
        +datetime_columns: List[str]
        +id_column: str
        +timestamp: str
        +classification: List[Classification]
        +regression: List[Regression]
        +get_column_type(column_name)
    }
    
    class Descriptor {
        +alias: str
        +generate_data(dataset, options)
        +list_input_columns()
        +list_output_columns()
    }
    
    class PandasDataset {
        +_data: DataFrame
        +_data_definition: DataDefinition
        +stats()
        +subdataset(column_name, label)
    }
    
    Dataset <|-- PandasDataset
    Dataset --> DataDefinition : "contains"
    Dataset --> "*" Descriptor : "enriched_with"
```

### Dataset Creation and Column Roles

The `Dataset.from_pandas()` method creates datasets from pandas DataFrames, using explicit `DataDefinition` to assign semantic roles via the `ColumnRole` enum.

- **ColumnRole**: Defines the purpose of a column, such as `Feature`, `Target`, `Output`, `UserId`, or `Descriptor` [[src/evidently/core/datasets.py:45-72]]().
- **Task Configurations**: `DataDefinition` supports specific ML task mappings like `BinaryClassification` and `MulticlassClassification` [[src/evidently/core/datasets.py:85-206]]().

### Descriptors for Row-Level Analysis

`Descriptor` classes compute additional features for each data row, particularly useful for text and LLM evaluation:

```python
# Example from README showing descriptor usage
from evidently.descriptors import Sentiment, TextLength, Contains

eval_dataset = Dataset.from_pandas(
    eval_df,
    data_definition=DataDefinition(),
    descriptors=[
        Sentiment("answer", alias="Sentiment"),
        TextLength("answer", alias="Length"), 
        Contains("answer", items=['sorry', 'apologize'], mode="any", alias="Denials")
    ]
)
```

Sources: [src/evidently/core/datasets.py:45-72](), [src/evidently/core/datasets.py:85-206](), [src/evidently/core/datasets.py:583-647](), [README.md:92-119]()

## Reports and Metrics System

Evidently's evaluation system is built around `Report`, `Metric`, and a shared `Context` that manages the execution lifecycle.

### Report Execution Architecture

```mermaid
classDiagram
    class Report {
        +metrics: List[MetricOrContainer]
        +run(current_data, reference_data) Snapshot
        +include_tests: bool
    }
    
    class Snapshot {
        +_metrics: Dict[MetricId, MetricResult]
        +_widgets: List[BaseWidgetInfo]
        +json()
        +save_html(filename)
    }
    
    class Context {
        +_input_data: Tuple[Dataset, Optional[Dataset]]
        +calculate_metric(calc) MetricResult
        +column(column_name) ContextColumnData
    }
    
    class Metric {
        +to_calculation() MetricCalculation
    }
    
    class MetricCalculation {
        +calculate(context, current_data, reference_data) MetricResult
    }
    
    class MetricResult {
        +display_name: str
        +widget: List[BaseWidgetInfo]
        +tests: List[MetricTestResult]
    }
    
    Report --> Snapshot : "generates"
    Report --> Context : "uses"
    Context --> "MetricCalculation" : "executes via calculate_metric()"
    Metric --> MetricCalculation : "defines calculation logic"
    MetricCalculation --> MetricResult : "produces"
```

### Context and Caching

The `Context` object manages the state during `Report.run()`. It provides access to datasets and handles metric dependencies by caching results, ensuring that if multiple metrics depend on the same calculation, it is only performed once [[src/evidently/core/report.py:123-163]](), [[src/evidently/core/report.py:191-228]]().

### Report Creation and Execution

Reports execute through this workflow:

1. **Setup**: `Report` initializes with metrics or presets [[src/evidently/core/report.py:456-526]]().
2. **Context Creation**: `Context` is initialized with `current_data` and optional `reference_data` [[src/evidently/core/report.py:164-179]]().
3. **Metric Calculation**: The engine triggers `MetricCalculation.calculate()` [[src/evidently/core/report.py:191-228]]().
4. **Result Aggregation**: A `Snapshot` is generated, containing the results and visual widgets [[src/evidently/core/report.py:882-944]]().

Sources: [src/evidently/core/report.py:123-228](), [src/evidently/core/report.py:456-526](), [src/evidently/core/report.py:882-944](), [README.md:161-179]()

## Metrics and Presets

Evidently provides individual metrics and preset collections for common evaluation scenarios.

### Metric Container Architecture

`MetricContainer` objects allow grouping multiple metrics. Presets like `DataDriftPreset` or `TextEvals` are containers that dynamically generate metrics based on the dataset structure [[src/evidently/core/container.py:16-43]]().

```mermaid
classDiagram
    class MetricContainer {
        +generate_metrics(context) List[MetricOrContainer]
    }
    
    class DataDriftPreset {
        +columns: List[str]
        +method: str
    }
    
    class TextEvals {
        +descriptors: List[Descriptor]
    }
    
    MetricContainer <|-- DataDriftPreset
    MetricContainer <|-- TextEvals
```

### Preset Collections

Presets simplify the configuration for standard tasks:
- `DataDriftPreset`: Analyzes distribution shifts between current and reference data [[README.md:154-169]]().
- `TextEvals`: Automatically computes row-level text descriptors and their distributions [[src/evidently/ui/service/demo_projects/reviews.py:124-129]]().

Sources: [src/evidently/core/container.py:16-43](), [src/evidently/ui/service/demo_projects/reviews.py:107-129](), [README.md:130-138]()

## Project and Workspace Management

For long-term monitoring, Evidently uses `Workspace` and `Project` entities to organize and persist snapshots.

### System Entity Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        WS["Workspace Class"]
        PRJ["Project Class"]
        SNP["Snapshot Class"]
    end
    
    subgraph "Natural Language / UI Space"
        UI_WS["Workspace (Directory/API)"]
        UI_PRJ["Project (Dashboard Group)"]
        UI_RUN["Run (Single Evaluation)"]
    end
    
    WS -- "manages" --> UI_WS
    PRJ -- "represents" --> UI_PRJ
    SNP -- "represents" --> UI_RUN
    
    WS -- "add_project()" --> PRJ
    PRJ -- "add_run()" --> SNP
```

### Workspace Types
- **Local Workspace**: Uses the local filesystem to store snapshots in a directory structure [[src/evidently/ui/workspace.py:24-26]]().
- **Remote Workspace**: Connects to a remote Evidently UI service via API [[src/evidently/ui/__init__.py:3-6]]().

### Dashboard Configuration
A `Project` contains a `ProjectDashboard` which manages `DashboardPanelPlot` objects. These panels visualize metrics from snapshots over time [[src/evidently/ui/workspace.py:59-125]]().

Sources: [src/evidently/ui/workspace.py:59-125](), [src/evidently/ui/workspace.py:146-162](), [src/evidently/ui/__init__.py:1-28]()

## Summary

Evidently's core concepts work together to provide a comprehensive framework for ML and LLM evaluation:

1. **Data Input**: Managed via `Dataset` and `DataDefinition` with semantic `ColumnRole`.
2. **Evaluation**: Performed by `Metric` objects within a `Report` execution `Context`.
3. **Persistence**: `Snapshot` objects are stored in a `Workspace` under a specific `Project`.
4. **Visualization**: Interactive HTML reports and time-series monitoring dashboards.

For more detailed information on specific concepts, refer to the following pages:
- [Data Input and Column Mapping](#3.1)
- [Reports](#3.2)
- [Test Suites](#3.3)
- [Metrics and Presets](#3.4)
- [Statistical Tests](#3.5)

Sources: [README.md:25-37]()

---

